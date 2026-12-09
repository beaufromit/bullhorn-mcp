# PRD: Bullhorn MCP Server — Record Management Expansion

## 1. Overview

The existing Bullhorn MCP server provides read-only access to Bullhorn CRM data (jobs, candidates, placements, and generic entity search/query). This expansion adds record creation, updating, duplicate detection, note management, field metadata resolution, hosted HTTP access, authenticated-user owner stamping, first-class JobOrder create/update workflows, and JobSubmission (shortlist) write tools.

Subsequent change requests extended the scope to include: candidate creation and CV parsing (FR-15, with CV files delivered through single-use upload tickets rather than base64 per the FR-15 Amendment), note reading and full-text search (FR-16), email/UserMessage search (FR-17), single-record and pipeline read tools — `get_company`, `get_contact`, `get_job_submissions` (FR-18), a paginated-envelope response format across all list/search/query tools (FR-19), Candidate record updates via `update_record` (FR-20), tearsheet (hotlist) management tools (FR-21), a read-only external people search via Perplexity for sourcing candidates not yet in Bullhorn (FR-22), reviewed CV parsing that writes work history, education and skills (FR-15 Amendment 2), candidate duplicate detection by weighted evidence (FR-23), attaching uploaded files that are not CVs to records, with file text previewed and fetched in full on demand (FR-24), and a job start date that defaults to today and is stored the way the Bullhorn UI stores it (FR-13 Amendment).

The MCP serves two classes of consumer:

- **Automated agents** (e.g. Twin.so) that discover hiring signals and push companies and contacts into Bullhorn in bulk.
- **Human users** working through a chat agent (e.g. Claude) who review, update, and enrich the records those agents create.

## 2. Problem Statement

Recruitment consultancies using Bullhorn CRM need to continuously discover and capture new business opportunities — companies showing hiring signals and their key contacts. Today, this discovery happens externally (via tools like Twin.so), but getting the results into Bullhorn is manual: consultants copy-paste records, risk creating duplicates, and lose time on data entry rather than relationship-building.

The existing open-source Bullhorn MCP server is read-only, so AI agents and chat-based workflows cannot write back to the CRM. There is no automated path from "opportunity discovered" to "record exists in Bullhorn, ready to work."

Until these records are in Bullhorn, downstream tools cannot act on them. Automated email sequences, Bullhorn Automation workflows, and other follow-up processes all depend on the contact and company existing in the CRM with correct ownership and data. The gap between discovery and CRM entry is the bottleneck this expansion removes.

## 3. Goals

- Enable automated agents to create ClientCorporation and ClientContact records in Bullhorn without human intervention.
- Enable consultants and AI-assisted workflows to create and update JobOrder records with explicit, documented tools.
- Prevent duplicate records through fuzzy matching with confidence-scored results.
- Allow consultants to review, update, and enrich records through a chat agent without opening the Bullhorn UI.
- Ensure all newly discovered opportunities are captured in Bullhorn so downstream automation tools (email sequences, Bullhorn Automation workflows, etc.) can trigger follow-up.
- Ensure consultant ownership on every new contact/company record, either from an explicit owner supplied by the caller or by resolving the authenticated user to a Bullhorn CorporateUser.
- Resolve field names between API names and user-facing labels so agents and users can work naturally.
- Preserve all existing read-only MCP functionality.

## 4. Non-Goals

- Deleting, merging, or archiving records.
- Reassigning contacts between companies.
- Building the Twin.so agent or the chat agent that calls the MCP (those are separate projects).
- Creating new Bullhorn field types, custom objects, or note action types.
- Real-time sync or webhook-based triggers.
- Candidate deletion, merging, or archiving (creation and CV parsing are now in scope — see FR-15).
- JobOrder duplicate detection, bulk job import, deletion, merging, or archiving.

## 5. Context and Workflow

1. A Twin.so agent runs weekly, identifying companies showing signs of hiring and finding relevant contacts at those companies.
2. The agent sends companies and contacts to this MCP to be checked against existing Bullhorn records and added if missing.
3. A consultant within the business is alerted to new opportunities and works through a chat agent to review the new records, update fields (including custom fields), and add notes.

## 6. Functional Requirements

### FR-1: Create ClientCorporation Records

The MCP shall provide a tool to create a new ClientCorporation entity in Bullhorn. The tool accepts standard Bullhorn fields (name, status, phone, address, industry, etc.) and any custom fields. All mandatory Bullhorn fields that lack defaults must be provided by the caller. An owner may be provided explicitly; if omitted, the MCP resolves the authenticated user to a Bullhorn CorporateUser and auto-populates the owner. The tool returns the created record including its new Bullhorn ID.

### FR-2: Create ClientContact Records

The MCP shall provide a tool to create a new ClientContact entity in Bullhorn, linked to an existing ClientCorporation. The tool accepts standard Bullhorn fields (firstName, lastName, name, email, phone, occupation, etc.) and any custom fields. The caller must provide:

- A valid ClientCorporation ID to associate the contact with.
- An owner may be provided as either a Bullhorn user ID or a consultant name. If omitted, the MCP resolves the authenticated user to a Bullhorn CorporateUser and auto-populates the owner. If a name is provided, the MCP resolves it to a Bullhorn CorporateUser ID internally by searching the CorporateUser entity. If the name resolves to multiple users, the MCP returns all matches with disambiguation information (email and available identity fields) and does not create the record until the caller specifies which user.
- Owner names containing an apostrophe (e.g. "Conor O'Reilly") shall resolve like any other name. The MCP escapes the apostrophe in the CorporateUser lookup rather than rejecting the name. Delivered (CR39).

Before creating, the tool checks for existing contacts with the same name at the same company. Exact, likely, or possible matches are returned for review instead of creating a duplicate unless the caller explicitly sets a force/bypass option. The tool returns the created record including its new Bullhorn ID when creation proceeds.

### FR-3: Duplicate Detection — Company

The MCP shall provide a tool to check whether a company already exists in Bullhorn before creation. The tool:

- Accepts a company name (and optionally other identifying fields such as website or phone).
- Searches existing ClientCorporation records using broad search terms.
- Applies fuzzy string matching locally to compare results against the input, handling abbreviations (e.g. "BNY" vs "Bank of New York Mellon"), common suffixes (Ltd/Limited, Inc/Incorporated), and minor spelling variations.
- Returns results categorised by confidence: **exact match**, **likely match**, or **possible match**, each with a numeric confidence score.
- Returns the matched Bullhorn record IDs and key fields so the caller can decide whether to proceed with creation.

### FR-4: Duplicate Detection — Contact

The MCP shall provide a tool to check whether a contact already exists at a given company in Bullhorn. The tool:

- Accepts first name, last name, and a ClientCorporation ID (or company name).
- Searches existing ClientContact records at that company.
- Applies fuzzy matching on name fields.
- Returns results categorised by confidence (exact/likely/possible) with scores.
- Flags partial matches (e.g. same name but different email) for user review.

### FR-5: Bulk Import Workflow

The MCP shall provide a tool that accepts a batch of companies and contacts and processes them in sequence:

1. **Companies first**: For each company in the batch, run duplicate detection. If an exact match exists, use the existing record. If no match, create the company. If a likely/possible match exists, flag it and include it in the results for user review.
2. **Contacts second**: For each contact, resolve its company reference to a Bullhorn ClientCorporation ID (from step 1 results or by searching Bullhorn). If the referenced company does not exist in Bullhorn or in the batch, create the company with whatever information is available. Then run contact duplicate detection. If no match, create the contact linked to the resolved company. If a match exists, flag it.
3. **Error handling**: If a create operation fails, skip that record and continue. If 3 or more consecutive create errors occur, halt the batch and return results so far, with an explanation that consecutive errors suggest a systemic issue.
4. **Return a summary**: counts of created, skipped (duplicate), flagged (partial match), and failed records, plus detail for each record processed.

### FR-6: Update Records

The MCP shall provide a tool, `update_record`, to update fields on an existing record of any Bullhorn entity type, for example ClientCorporation, ClientContact or Candidate (wording corrected by CR53). The tool:

- Accepts an entity type, entity ID, and a dictionary of field names to new values.
- Supports standard fields and custom fields.
- Resolves field labels to API field names (see FR-8) if the caller provides labels instead of API names.
- **Explicitly does not support** changing a ClientContact's associated ClientCorporation (company reassignment).
- Returns the full updated record after the change has been applied, confirming the new values.

### FR-7: Add Notes

The MCP shall provide a tool to add a Note entity associated with a ClientContact or ClientCorporation. The tool:

- Accepts the target entity type and ID, a note body (comments), and an action string.
- The action string must correspond to a valid note action that exists in the Bullhorn instance.
- Associates the note using `personReference` (for contacts) or `clientCorporation` association, and sets `commentingPerson` to automate the NoteEntity association.
- Returns the created Note record including its ID.

### FR-8: Field Metadata and Label Resolution

The MCP shall provide a tool to query Bullhorn's entity metadata and resolve between API field names and user-facing display labels. The tool:

- Accepts an entity type (e.g. ClientContact, ClientCorporation).
- Returns the field list with both the API name and the display label for each field.
- Supports resolution in both directions: given a label, return the API name; given an API name, return the label.
- This enables calling agents and users to reference fields by either name. For example, the user-facing "Consultant" field resolves to the API field `recruiterUserID`.
- Metadata responses are cached within a session to avoid repeated round-trips for the same entity type.

### FR-9: Convenience Tools — List Contacts and Companies

The MCP shall provide convenience tools (`list_contacts` and `list_companies`) that mirror the existing `list_jobs` and `list_candidates` patterns:

- Accept optional query, status filter, limit, and fields parameters.
- Default to sensible field sets for each entity.
- Sort by dateAdded descending by default.

### FR-10: Preserve Existing Functionality

All existing read-only tools (`list_jobs`, `list_candidates`, `get_job`, `get_candidate`, `search_entities`, `query_entities`) must continue to work without modification.

### FR-11: HTTP Transport Mode for Remote Hosting

The MCP server shall support an HTTP transport mode (`streamable-http`) in addition to the existing stdio transport, so that it can be deployed on remote infrastructure and accessed by web-based AI clients (Claude.ai, ChatGPT, etc.) via a public HTTPS endpoint.

- The active transport shall be selectable via a `MCP_TRANSPORT` environment variable (`stdio` or `http`). The default shall remain `stdio` to preserve backward compatibility for all existing local deployments.
- The HTTP listening port shall be configurable via a `PORT` environment variable (default: `8000`).
- The HTTP bind host shall default to `0.0.0.0` in HTTP mode to allow external connections.
- The server shall log the active transport and port on startup.
- `uvicorn` (required by the MCP SDK's HTTP transport) shall be listed as a project dependency.
- `.env.example` shall document the new variables.
- `README.md` shall include a Hosted Deployment section.

### FR-12: Authenticated User Identity Resolution

For hosted HTTP deployments, the MCP shall authenticate users with Microsoft Entra OIDC and resolve the authenticated user's email claim to a Bullhorn CorporateUser record. Resolved identities shall be cached per authenticated user, not globally, so a shared HTTP server can safely serve multiple consultants. Identity resolution failures shall return clear errors when an operation needs the caller identity and no explicit owner was supplied.

Email claims containing an apostrophe (valid in email addresses) shall resolve like any other email. The MCP escapes the apostrophe in the CorporateUser lookup rather than rejecting the claim. Delivered (CR39).

### FR-13: First-class JobOrder Create and Update Tools

The MCP shall provide first-class tools for creating and updating JobOrder records:

- `create_job` shall create a Bullhorn JobOrder using explicit business inputs including `clientCorporation`, `clientContact`, `title`, `source`, `grade`, `fee`, `salary`, `website_sector_range`, `website_salary_range`, and `website_location`.
- `create_job` shall default `status` to `"Accepting Candidates"`, `isOpen` to `true`, `customText12` to `0`, and owner to the authenticated Bullhorn CorporateUser when owner is omitted.
- `create_job` shall validate required relationships (`clientCorporation` and `clientContact` objects with IDs) and reject unknown structured fields before calling Bullhorn.
- `update_job` shall update an existing JobOrder using only caller-supplied fields after metadata/alias resolution.
- JobOrder aliases shall include `"published description"` and `"public description"` resolving to `publicDescription`, and `"publish on website"` resolving to `customText12`.
- `update_job` shall not strip or block the `title` field; `title` is valid on JobOrder.

### FR-13 Amendment: Job Start Date (CR49)

- `create_job` shall set the JobOrder start date to today's date when none is given, so a job is never created without one. "Today" is the date in the consultants' time zone (Ireland), not the server's or Bullhorn's.
- A start date, whether given or defaulted, shall be stored the way the Bullhorn UI stores it (midnight America/New_York on that date), so the UI shows the same date that was given.
- `create_job` and `update_job` shall accept the start date as a `YYYY-MM-DD` date or as epoch milliseconds, and shall refuse any other value with a clear error. On `update_job`, a start date that is explicitly empty is set to today, and an update that does not mention the start date leaves the existing one unchanged.

### FR-14: JobSubmission (Shortlist) Create Tools

The MCP shall provide tools for shortlisting candidates to jobs by creating `JobSubmission` records in Bullhorn:

- `shortlist_candidate` shall create a `JobSubmission` linking a candidate to a job at a configured status (default: `"Shortlisted"`, overridable via `BULLHORN_SHORTLIST_STATUS` env var or per-call `status=` parameter).
- `shortlist_candidate` shall auto-stamp `sendingUser` ("Added By") from the authenticated MCP user via the identity-resolution flow; if identity resolution is unavailable (stdio mode), fall through to the API service account with a logged warning.
- `shortlist_candidate` shall query for an existing `JobSubmission` on the same `(candidate, job)` pair before creation. If one exists, it shall return the existing record with a `duplicate: true` flag and shall not create a second record.
- `shortlist_candidates` shall accept a list of candidate IDs for the same job and apply the same logic per candidate, returning a structured response with per-candidate `status: "created" | "duplicate" | "error"` and a summary count.
- Both tools shall accept an optional `fields` dict for additional `JobSubmission` fields, with labels resolved via the metadata module.
- The server shall validate `BULLHORN_SHORTLIST_STATUS` against the JobSubmission status picklist on first use and log a warning (not error) if the configured value is absent.

### FR-7 Amendment: Add Notes — Extended Entity Support

The original FR-7 covers ClientContact and ClientCorporation. The `add_note` tool has since been extended (CR20) to support seven entity types: Candidate, ClientContact, ClientCorporation, JobOrder, Placement, Lead, and Opportunity. CR40 later removed ClientCorporation as a target (FR-7 Amendment 2), leaving six. The note author (`commentingPerson`) is stamped automatically from the resolved caller (the logged-in consultant, FR-12); the tool has no author parameter. The valid note action list is validated against the Bullhorn Note picklist on first use and cached for the session.

### FR-7 Amendment 2: Add Notes, Person Reference and Supported Targets

Bullhorn rejects any Note without a `personReference` (a Person: Candidate, ClientContact, Lead or CorporateUser) with `400 missing required property: personReference`. The `/meta/Note` required flag does not show this; it is enforced at persist time. The `add_note` tool shall therefore always send a `personReference`, as follows:

- **Candidate, ClientContact, Lead**: the record itself. The Candidate and ClientContact payloads are unchanged from FR-7.
- **JobOrder, Placement, Opportunity**: the logged-in consultant (the same CorporateUser stamped as `commentingPerson`). The note is linked to the record through the matching TO_MANY field (`jobOrders`, `placements`, `opportunities`) in the create body, so it appears in that record's notes. It is never attached to the record's client contact or candidate implicitly, so job notes do not accumulate on a contact's timeline.
- If the caller's identity cannot be resolved, the record's `owner` is used instead. If there is no owner either, the tool returns a `no_linked_person` error and writes nothing.
- An optional `person_id` argument lets the caller attach a JobOrder, Placement or Opportunity note to a specific person instead of the consultant.
- **ClientCorporation is not a note target.** Bullhorn has no company-level Note; the Note entity has no company field, and the notes shown on a company are the notes of its contacts. `add_note` on a ClientCorporation shall return a `company_notes_live_on_contacts` error that lists the company's active (non-archived) contacts, write nothing, and point to `update_record` for the company's "Company Comments" field.
- Bullhorn's `ATTEMPT_TO_SET_TO_MANY` warning in the create response is expected and shall not be treated as a failure.

### FR-15: Candidate Creation and CV Parsing

The MCP shall provide tools for creating Candidate records and processing CVs:

- `create_candidate` shall create a new Candidate entity in Bullhorn with the fields supplied by the caller. Required fields are configurable per deployment via the `BULLHORN_CANDIDATE_REQUIRED` environment variable. The `source` field is auto-stamped from `BULLHORN_MCP_SOURCE` (default `"Claude"`) when the caller omits it. `name` is auto-computed from `firstName`/`lastName` — any caller-supplied `name` value is stripped and replaced. The Candidate `title` field is invalid (unlike ClientContact where it is a salutation); `occupation` is the correct field for job title.
- `find_duplicate_candidates` shall check for existing Candidates matching first/last name or email, returning matches with confidence categories.
- `parse_cv` shall accept an uploaded CV file (PDF/DOC/DOCX/TXT, referenced by `upload_id`, see FR-15 Amendment) and return structured candidate field suggestions extracted by Bullhorn's CV-parsing endpoint, without writing any records. (Originally a base64-encoded file argument; withdrawn by CR41.)
- `parse_cv_text` shall accept raw CV text (as a string) and return the same structured field suggestions.
- `create_candidate_from_cv` shall parse a CV and create a Candidate in one operation, applying the same field-injection rules as `create_candidate`.
- `attach_cv` shall attach a CV file to an existing Candidate record and update it from the parsed CV. The first call attaches the file and writes the additions at once (new work history, education and skills, and fields that are empty on the record), and returns any field that already holds a different value in `pending_overwrites`, unchanged. A second call with `overwrite=[the accepted fields]` (or `overwrite=["all"]` for automation) writes only those fields; the rest are returned under `kept`. An optional `fields_to_update` list limits which fields are considered (CR43, CR48; the original preview-then-`force_all` pattern was removed by CR43).
- CV parsing shall populate the parsed Candidate description with the CV: rendered as HTML for an uploaded file, and in the input's own form (plain text or HTML) for pasted text (CR42). Every CV tool path (`parse_cv`, `parse_cv_text`, `create_candidate_from_cv` in both modes, `attach_cv`) shall parse successfully against the live tenant.

### FR-15 Amendment: CV File Intake Without Base64 (CR41)

CV files shall reach the server out of band, never as file contents in a tool argument:

- `request_file_upload(filename, entity?, entity_id?)` (named `request_cv_upload(filename, candidate_id?)` before CR45) shall issue a single-use upload ticket for the logged-in user and return an `upload_id`, an upload URL on the server's public base URL, an expiry time, and ordered next steps for the agent. `filename` is the name the user attached the file under; the file is stored in Bullhorn under that name, whatever name the upload itself carries.
- `POST /upload/{token}` shall accept the file bytes (multipart) against a valid ticket. It shall only store the file; it shall never write to Bullhorn. All Bullhorn writes stay in MCP tools, where the caller's identity is known.
- `get_file_upload(upload_id)` (named `get_cv_upload` before CR45) shall report the upload's status: `pending`, `received`, `attached` or `expired`.
- `parse_cv`, `create_candidate_from_cv` and `attach_cv` shall take an `upload_id` in place of base64 content. The `file_b64` parameter is removed. `create_candidate_from_cv` keeps its text mode (`content`).
- The primary route is the agent sending an attached file itself (for example `curl` from a Cowork session). An upload box shown in the same chat shall be the fallback when the agent cannot send the file. It is offered whatever the client advertises (CR50 F1: Cowork renders MCP Apps without advertising them). There is no separate browser upload page and no paste-the-text fallback in this flow.
- The `POST /upload-cv` endpoint (CR27) and the `UPLOAD_SECRET` variable are withdrawn.

### FR-15 Amendment 2: Reviewed CV Parsing and Candidate Child Records (CR43)

- `parse_cv` shall keep the parse with the upload for its lifetime, so the write uses exactly the parse Claude reviewed.
- `create_candidate_from_cv` and `attach_cv` shall accept corrected Candidate fields, work history, education, free-text skills and matched skill ids, which replace the parsed values; the description comes from the parse.
- Creating a new Candidate (from a CV or from supplied details) shall write immediately and return a full account of what was written.
- Updating an existing Candidate from a CV shall apply additions (the file, new work history, education and skills, empty fields) immediately, and shall replace an existing value only when the caller names that field as confirmed. The consultant accepts or rejects each proposed overwrite separately; a rejected field is left as it is and reported as kept. A caller with no consultant present may confirm every overwrite up front (CR48).
- `create_candidate` shall accept optional work history, education and skills.
- Candidate duplicate detection shall be one shared function used by `find_duplicate_candidates` and all create paths.
- After a Candidate has been created, a later failure shall never hide its id.
- A CV file attached by the MCP shall carry the same attachment type as one a consultant uploads (`Original CV`) (CR46).

### FR-16: Note Reading and Search

The MCP shall provide read tools for Bullhorn Note records:

- `get_notes_for_entity(entity, entity_id, count, start, fields)` shall return all notes associated with a given entity record, using the Bullhorn association endpoint `GET /entity/{Entity}/{id}/notes`. Responses are wrapped in the standard pagination envelope (FR-19). Callers must use `next_start` from the pagination block (not `start + count`) because server-side isDeleted filtering of association results is not possible — the `count` in the envelope may be smaller than the page size when deleted notes are filtered client-side.
- `search_notes(query, entity_filter, count, start, fields)` shall perform full-text Lucene search over Note records using `/search/Note`. The `entity_filter` parameter optionally restricts results to notes linked to a specific entity type and ID (applied client-side as a comment substring match when entity_filter is set). On this account the Lucene path returns no documents for any query; when that is detected the response carries a `warnings` key naming the routes that do return note data (the `note_action` parameter on the list tools, a nested `notes.action` query on the parent entity, `entity_filter`, or `get_notes_for_entity`).
- `query_entities(entity="Note")` is explicitly refused with a helpful error; callers must use `get_notes_for_entity` or `search_notes`.

### FR-16 Amendment: Company Notes

On ClientCorporation, `notes` is a text field ("Company Comments"), not a note association, so `GET /entity/ClientCorporation/{id}/notes` fails with a 500. `get_notes_for_entity(entity="ClientCorporation", ...)` shall read the `clientContactNotes` association instead, returning the notes of the company's contacts in the standard pagination envelope (FR-19). The `search_notes` `entity_filter` path shall use the same association when the filter type is ClientCorporation. All other entities keep the `/notes` association.

### FR-16 Amendment 2: Note Search Filter Is Checked (CR53)

When `search_notes` is given an `entity_filter`, the filter shall name one record. Its `type` shall be one of the supported note types (Candidate, ClientContact, ClientCorporation, JobOrder, Placement, Lead, Opportunity), written exactly. Its `id` shall be a positive whole number of at most 10 digits, given as a JSON integer or as a string of the digits 0 to 9 with no leading zero, which is read as that number. A filter with a missing, null or unsupported `type`, or a missing, null or invalid `id`, shall return an `invalid_argument` error with a hint showing the correct format, and no request shall be sent to Bullhorn. Leaving `entity_filter` out, or passing null or an empty object, runs the search across all notes as before.

### FR-17: Email Search

The MCP shall provide a `search_emails` tool that searches `UserMessage` records in Bullhorn, representing emails tracked via the Bullhorn Email Integration:

- Accepts `query` (Lucene syntax), `contact_id`, `candidate_id`, `start`, `limit`, and `fields` parameters.
- Results are sorted by `smtpReceiveDate` descending (most recent first).
- `UserMessage` is excluded from the automatic `isDeleted` filter (it has no `isDeleted` field); this is handled via the `_ENTITIES_WITHOUT_ISDELETED` denylist in the client.
- Returns the standard pagination envelope (FR-19).

### FR-18: Single-Record and Pipeline Read Tools

Every primary entity shall have a dedicated by-ID read tool, and the job submission pipeline shall be fetchable by job ID:

- `get_company(company_id, fields)` — returns a single ClientCorporation by ID. Implemented (CR25).
- `get_contact(contact_id, fields)` — returns a single ClientContact by ID, with default fields `id,firstName,lastName,name,email,phone,occupation,status,clientCorporation,owner,dateAdded`. Implemented (CR29).
- `get_job_submissions(job_id, status, limit, start, fields)` — returns all JobSubmission records for a given JobOrder, filtered by `jobOrder.id` via `query_with_meta`. The optional `status` parameter appends `AND status="<value>"` to the SQL WHERE clause. Returns the standard pagination envelope. **Delivered (CR30).**

All three tools delegate to existing `BullhornClient.get()` or `BullhornClient.query_with_meta()` with no new client-layer logic.

### FR-19: Pagination Metadata Envelope

All list, search, and query tools shall return responses wrapped in a standard pagination envelope instead of a bare list:

```json
{
  "data": [ ...records... ],
  "pagination": {
    "total": 1234,
    "start": 0,
    "count": 50,
    "has_more": true,
    "next_start": 50
  }
}
```

- `has_more` is `true` when `start + count < total`, or (when `total` is null) when the returned record count equals the requested page size.
- `next_start` is the `start` value to supply on the next call to retrieve the following page; omit the call when `has_more` is `false`.
- **Exception for `get_notes_for_entity`:** because Bullhorn's association endpoint cannot filter deleted notes server-side, `count` in the envelope may be smaller than `next_start - start`. Always use `next_start` directly rather than computing `start + count` yourself.
- The nine affected tools are: `list_jobs`, `list_candidates`, `list_contacts`, `list_companies`, `search_entities`, `query_entities`, `search_emails`, `search_notes`, and `get_notes_for_entity`.

### FR-20: Candidate Record Updates via update_record

The `update_record` tool accepts any Bullhorn entity type (FR-6). For `"Candidate"` it shall apply the handling below. The implementation already applies the correct field-stripping and name-recomputation logic for Candidate payloads; this requirement formalises the advertised interface.

- The tool docstring shall list `"Candidate"` as a valid value for the `entity` parameter, alongside an example.
- The `title` field is stripped from Candidate payloads with a warning (Candidate has no `title` field; `occupation` is correct for job title).
- `name` is auto-recomputed from `firstName`/`lastName` on Candidate updates, consistent with the ClientContact behaviour.

### FR-21: Tearsheet (Hotlist) Management

The MCP shall provide tools for managing Tearsheet (Hotlist) records in Bullhorn. Tearsheets are named candidate lists consultants build for client briefs and passive talent pools.

- `list_tearsheets(name, owner_id, where, limit, start, fields)` shall list Tearsheet records through Bullhorn's `/query/Tearsheet` endpoint (Tearsheet is not a `/search` entity). `name` matches a case-insensitive substring of the tearsheet name, `owner_id` matches the owning CorporateUser, and `where` accepts a raw SQL-style WHERE clause; filters combine with AND. With no filter the tool lists all tearsheets. Results are newest first and use the standard pagination envelope (FR-19). (FR-21 Amendment, CR47: the original Lucene `query` parameter never worked, because `/search/Tearsheet` does not exist.)
- `get_tearsheet(tearsheet_id, candidate_limit, candidate_fields)` shall return a single Tearsheet record by ID together with its candidate members, fetched via the Bullhorn association endpoint. The candidate list is wrapped in the standard pagination envelope.
- `create_tearsheet(name, description, owner)` shall create a new Tearsheet entity. If `owner` is omitted, the authenticated user is resolved automatically via the identity-resolution flow (FR-12). If identity resolution fails and no explicit owner is provided, the tool returns an `identity_resolution_failed` error and does not create the record.
- `add_to_tearsheet(tearsheet_id, candidate_ids)` shall add one or more Candidate records to a Tearsheet using the Bullhorn association `PUT` endpoint (`/entity/Tearsheet/{id}/candidates/{ids}`). Multiple candidate IDs resolve to a single API call.
- `remove_from_tearsheet(tearsheet_id, candidate_ids)` shall remove one or more Candidate records from a Tearsheet using the Bullhorn association `DELETE` endpoint. Multiple candidate IDs resolve to a single API call.
- `BullhornClient` shall gain two new methods — `add_association` and `remove_association` — for generic TO_MANY association writes (PUT) and deletes (DELETE) on any entity/association pair.
- `Tearsheet` shall be registered in `descriptions.py` (`SUPPORTED_ENTITIES` and `TOOL_ENTITY_MAP`) so the startup field-reference enrichment covers all five tearsheet tools.

### FR-22: External People Search via Perplexity

The MCP shall provide a `people_search_perplexity` tool for finding people (candidate leads) who are not yet in Bullhorn, using Perplexity's dedicated people index. This is the first non-Bullhorn outbound integration and is strictly read-only.

- `people_search_perplexity(queries, max_results)` shall query Perplexity's Search API people index (`POST /search` with `search_type="people"`) and return matched individual profiles, each with `title`, `url`, `snippet`, and `last_updated` (with `date` when Perplexity supplies it), snippets truncated for compactness.
- `queries` shall be a list of 1 to 5 population-shaped query strings (role plus location or sector); `max_results` shall default to 10 and be clamped to 1..50. The people index does not paginate, so broader coverage comes from a higher `max_results` or additional queries, not from paging.
- The Perplexity credential shall be read from the `PERPLEXITY_API_KEY` environment variable, never hardcoded or logged, and shall not be part of `BullhornConfig`. A missing key shall return a clean error at call time and shall never crash the server at import.
- The integration shall be isolated from the Bullhorn client and authentication (its own module and error type) so a Perplexity failure cannot affect Bullhorn tools, and a Bullhorn failure cannot affect it.
- The tool has no Bullhorn entity and shall not be registered in the `descriptions.py` startup enrichment.
- The tool description shall steer usage: it is strongest for sourcing or mapping populations of people; for a single named individual, a general web search is preferred first, with this tool as a fallback. Multi-query market-mapping orchestration and cross-referencing against Bullhorn are out of scope for this requirement and belong to client-side skills.

### FR-23: Candidate Duplicate Detection by Weighted Evidence (CR44)

- Candidate duplicate detection shall score existing candidates against a profile using names, contact identifiers, LinkedIn profile, employers and education, where a missing value is never evidence against a match.
- It shall return each likely match with a percentage, a band and a plain-English reason per signal, flag guaranteed identifier matches and multiple strong matches, and never write to Bullhorn.
- One implementation shall serve the duplicate tool and every candidate create and update path, and its weights and thresholds shall be versioned configuration.
- Each check shall be logged (without CV contents) with its outcome, for calibration.

### FR-24: Attach Files to Records (CR45)

- Files of the allowed types shall be uploaded through the same single-use ticket flow as CVs (FR-15 Amendment), renamed for any file, and never passed as file contents in a tool argument.
- `attach_file(entity, entity_id, upload_id, type?, description?)` shall attach an uploaded file, without parsing it, to a Candidate, ClientContact, ClientCorporation, JobOrder, Placement or Opportunity, under the file's original name.
- A `type` label is optional. If given, it shall be one of the values Bullhorn allows for that entity's attachments, read from the tenant's file type settings; any other value shall be refused with the allowed list.
- The CV tools shall accept only CV file types and shall point to `attach_file` for anything else.
- Read tools that return file attachments shall return at most the first 500 characters of each file's description, marked as truncated with its full length (CR50). Bullhorn's stored description is never changed.
- `get_file_text(entity, entity_id, file_id)` shall return one attached file's full description text, in pages when it is long, so no detail is lost to the truncation (CR50).

### FR-25: Bullhorn API Usage Log (CR51)

- The server shall record every HTTP request it sends to Bullhorn: REST requests, the retry after a 401, and each authentication/login request (including each regional redirect hop). A request that fails before a response is still recorded, with status `error`.
- Each record shall carry the UTC hour, the signed-in user (Entra email, lowercased, or `(none)`), the MCP tool that triggered it (or `(none)`), the kind (`rest`, `rest_retry`, `auth`), the HTTP method, the endpoint family with IDs removed (e.g. `search/Candidate`) and the status.
- A name in the endpoint path after its first segment (e.g. `Candidate` in `search/Candidate`) shall be stored as written only once Bullhorn has accepted it in a successful (2xx) request since the server started; until then it is stored as `{other}`. Paths that are fixed text in the code (authentication, login, resume parsing, settings) are stored as written. The cost: a failed request for a name not yet accepted since startup shows as, for example, `search/{other}`. It is still counted in the total (CR51, owner 2026-12-09).
- Records shall be kept indefinitely as hourly counts. History starts at deploy; there is no backfill.
- `get_api_usage(start_date?, end_date?, group_by?, timezone?)` shall report totals over an inclusive date range (default the last 7 days), grouped by any of hour, day, week (ISO, Monday start), month, user, tool, kind, endpoint and status, in the given timezone (default Europe/Dublin), and shall say when tracking started.
- Only emails listed in `BULLHORN_USAGE_ADMINS` may call `get_api_usage` over HTTP; any other caller, including one with no token, gets `not_authorized`. Over stdio the tool is allowed.
- Recording shall never block or fail a tool. The log counts only what the server process sends, not calls from other scripts or integrations that use the same Bullhorn API user.

### FR-26: Amplify-Equivalent Activity Estimate (CR52)

- The server shall keep its own activity log, separate from FR-25's, recording one event per MCP tool call (UTC time, user email, tool, success), the number of fields each successful `update_record` / `update_job` call wrote, and the job of each shortlist call that created at least one JobSubmission.
- `get_amplify_estimate(start_date?, end_date?, group_by?, timezone?)` shall report estimated Bullhorn Amplify activities per skill over an inclusive date range (default the last 7 days), grouped by any of day, week (ISO, Monday start), month and user, in the given timezone (default Europe/Dublin):
  - Chat: 2 for each distinct (user, day) with at least one successful MCP tool call.
  - Enrich Standard: fields written by `update_record` and `update_job`, divided by 5,000 (fractional).
  - Match: 1 for each distinct (job, day) with at least one candidate shortlisted by the MCP.
  - Transcribe: Teams meetings in the Bullhorn calendar that have ended and have a candidate or client contact linked, counted once per meeting for its organiser, 1 per started 30-minute block of scheduled length, 0 under 5 minutes. Read from Bullhorn at report time, for all consultants and any past period.
    - FR-26 Amendment (CR54): A meeting whose subject contains the word Dax (any case, as a whole word) is a lunch invite, not a call, and is not counted; the report gives the number left out as `transcribe_dax_excluded`. Meetings of one organiser that overlap in time count as one meeting running from the earliest start to the latest end, on the day of the earliest start; the 30-minute and 5-minute rules apply to that span. Meetings that only touch (one ends as the next starts) stay separate, and meetings with no organiser are never joined.
  - Present: 2 per Bullhorn Sendout (CV sent), for the sending user. Read from Bullhorn at report time.
- Enrich Advanced, Audit, Screen, Outreach and Live Transcribe are not counted. No currency price is applied.
- Access is admin-only, with the same `BULLHORN_USAGE_ADMINS` list and stdio rule as FR-25.

## 7. Non-Functional Requirements

### NFR-1: No Destructive Operations

The MCP shall not support deleting, merging, or archiving records. It is strictly create, read, and update.

### NFR-2: No Company Reassignment

The MCP shall explicitly reject any attempt to change a ClientContact's associated ClientCorporation, returning a clear error message explaining why this is not supported.

### NFR-3: Error Handling and Resilience

- All tools must handle Bullhorn API errors gracefully and return informative error messages.
- Authentication errors must trigger session refresh and retry (existing behaviour).
- Bulk operations must be resilient to individual record failures (skip and continue), halting only on 3 consecutive errors.
- A tool argument that becomes part of a Bullhorn request path shall be checked before any request is sent. Entity names must have the shape of a Bullhorn name (a letter, then letters, digits or underscores, at most 100 characters). Record ids must be whole numbers. A bad value returns a structured error and sends nothing.

### NFR-4: Field Name Flexibility

All tools that accept field names (create, update, query) should accept either API field names or user-facing labels, resolving via the metadata API where needed.

For ClientContact write payloads, the ambiguous `title` key shall be stripped with a warning because Bullhorn uses it for salutation/name prefix rather than job title. Callers should use `occupation` for job title or `namePrefix` for salutation. This stripping must not apply to JobOrder.

### NFR-5: Fuzzy Matching Quality

Duplicate detection must handle:

- Common abbreviations (BNY / Bank of New York).
- Legal suffixes (Ltd / Limited, Inc / Incorporated, PLC, Corp / Corporation).
- Case insensitivity.
- Minor typographical variations.

Confidence scoring should be consistent and meaningful enough for automated agents to make decisions (e.g. exact match > 0.95, likely match 0.75–0.95, possible match 0.5–0.75).

### NFR-6: Testability

All new functionality must have comprehensive unit tests using the existing `respx` mocking pattern. Integration with the existing test suite must be maintained.

### NFR-7: Performance

Bulk operations should process records as efficiently as possible given the one-at-a-time API constraint. Metadata queries should be cached within a session to avoid repeated round-trips for the same entity type.

### NFR-8: Tool Description Context Budget

The startup tool-description enrichment (the `## Field reference` block appended to each tool from Bullhorn `/meta` at startup) shall be selective rather than maximalist, so that the total tool-description payload loaded into a model's context stays small enough to be acceptable on clients that load all tools eagerly (e.g. claude.ai), including conversations that never touch Bullhorn.

- The enriched payload shall preserve the genuinely useful parts of field discovery inline: live field names, required-field flags, inlined picklist values, and configured custom fields (those whose display label differs from the API name).
- Entity-specific tools shall carry a curated, capped field set for their own entity (full detail). Generic tools that span all entities (`search_entities`, `query_entities`, `update_record`, `get_entity_fields`) shall carry only a compact field-name subset per entity plus a pointer to `get_entity_fields` for the full list.
- Full per-entity field discovery shall remain available on demand via `get_entity_fields`; trimming the startup payload must not remove any capability.
- The guidance to call `get_entity_fields` for the full field list shall also appear in the static (pre-enrichment) docstrings of the generic tools, so it survives the enrichment's graceful-fallback path.
- CR51 and CR52 each add one tool (`get_api_usage`, `get_amplify_estimate`); their description cost shall be measured with `scripts/measure_descriptions.py` and stay within this budget.

### NFR-9: Upload Ticket Security and File Retention (CR41)

- Upload tickets shall be single use, expire 15 minutes after issue, be stored only as hashes, and be bound to the user who requested them.
- An upload shall be at most 10 MB (Bullhorn's own cap on record file attachments) and of an allowed CV file type (`pdf, doc, docx, rtf, odt, txt, html, htm`), with an extension matching the ticket's filename.
- Received files shall be held in memory only, never on disk, and be readable only by the issuing user.
- A file shall be deleted as soon as it is attached in Bullhorn. It is kept between calls that need it (after `parse_cv`, between `attach_cv` preview and commit, and after a failure, so the user can retry), and is purged 30 minutes after upload otherwise.

### NFR-9 Amendment: Non-CV File Types (CR45)

The allowed file types for uploads become `pdf, doc, docx, rtf, odt, txt, html, htm, png, jpg, jpeg, msg, eml`; the CV tools keep the CV subset. All other NFR-9 rules (single use, 15-minute ticket, hashed token, owner binding, memory only, 10 MB, deleted on attach, 30-minute purge) apply to every file.

## 8. Constraints and Exclusions

- **No record deletion or merging** — out of scope and explicitly prohibited.
- **No company reassignment** — moving a contact from one company to another is not supported due to known Bullhorn data integrity issues.
- **No bulk API** — Bullhorn does not offer a bulk create endpoint; all creates are individual PUT requests to `/entity/{EntityType}`.
- **Entity scope** — create/update capabilities are for ClientCorporation, ClientContact, and JobOrder only. Existing generic search/query tools continue to work for all entity types.
- **Note actions** — must correspond to valid actions in the target Bullhorn instance; the MCP does not create new action types.
- **Bullhorn meta API inconsistencies** — the meta endpoint's `required` and `optional` flags do not always reflect what the API actually enforces. The MCP should rely on Bullhorn's error responses to surface genuinely missing fields rather than pre-validating against metadata alone.

## 9. User Stories

### Record Creation

**US-1: Create a company record**
As an automated agent, I want to create a new ClientCorporation record in Bullhorn with standard and custom fields, so that discovered companies are captured in the CRM.
- **Acceptance**: Calling the create tool with a valid company name and fields returns a response containing `{"changedEntityId": <id>, "changeType": "INSERT"}`. The record is retrievable via `search_entities` or `list_companies` immediately after.

**US-2: Create a contact record linked to a company**
As an automated agent, I want to create a new ClientContact record linked to an existing ClientCorporation, so that discovered contacts are correctly associated with their employer.
- **Acceptance**: Calling the create tool with firstName, lastName, name, clientCorporation ID, and owner returns a response containing the new record ID. The record appears under the specified company when retrieved.

**US-3: Create a company on-the-fly for an unmatched contact**
As an automated agent, when I attempt to add a contact whose company does not yet exist in Bullhorn or in my current batch, I want the MCP to create the company first with available information and then create the contact linked to it.
- **Acceptance**: Submitting a contact with a company name that doesn't exist in Bullhorn results in both a ClientCorporation and ClientContact being created, with the contact linked to the new company. The response includes IDs for both.

**US-4: Owner is assigned when creating a contact**
As a system, I want every new ClientContact to be created with an assigned owner (consultant), so that records enter Bullhorn with clear accountability.
- **Acceptance**: If the caller omits owner, the MCP resolves the authenticated user to a Bullhorn CorporateUser and creates the contact with that owner. If identity resolution fails, the tool returns a clear `identity_resolution_failed` error and does not create the contact. Providing a consultant name (e.g. "Maryrose Lyons") resolves to the correct CorporateUser ID and the contact is created with that owner.

**US-5: Owner name resolves to user ID**
As an automated agent, I want to specify a consultant by name rather than Bullhorn user ID, so that I don't need to maintain a mapping of internal IDs.
- **Acceptance**: Providing `owner: "Maryrose Lyons"` resolves to the matching CorporateUser ID. If multiple users match, the response returns all matches with email and available disambiguation fields, and the contact is not created until the caller specifies which user.

### Duplicate Detection

**US-6: Check if a company already exists**
As an automated agent, before creating a company, I want to check whether it already exists in Bullhorn using fuzzy name matching, so that I avoid creating duplicate records.
- **Acceptance**: Checking "BNY" returns "Bank of New York Mellon" as a likely match with a confidence score between 0.75 and 0.95. Checking an exact name returns an exact match with confidence > 0.95.

**US-7: Check if a contact already exists at a company**
As an automated agent, before creating a contact, I want to check whether a person with the same name already exists at the same company in Bullhorn, so that I avoid creating duplicates.
- **Acceptance**: Checking "John Smith" at ClientCorporation ID 123 returns any existing "John Smith" contacts at that company with confidence scores. If no match exists, the response indicates no matches found.

**US-7A: Direct contact creation checks for duplicates**
As an automated agent, when I create a single contact, I want duplicate detection to run before creation so that retries after transient Bullhorn errors do not create silent duplicates.
- **Acceptance**: Calling `create_contact` for a contact whose name already matches a contact at the same company returns `duplicate_found: true` with the matched record and does not create a new record. Passing `force=true` bypasses the check and creates regardless.

**US-8: Flag partial matches for human review**
As a consultant, when duplicate detection finds a likely or possible match (but not an exact match), I want those flagged for my review so that I can decide whether to proceed or merge information manually.
- **Acceptance**: Partial matches include the matched record's key fields (ID, name, email, phone, company) and a confidence category (likely/possible) so the reviewer has enough information to decide.

### Bulk Import

**US-9: Import a batch of companies and contacts**
As an automated agent, I want to submit a batch of companies and contacts for import, with companies processed first and contacts linked automatically, so that weekly discovery results flow into Bullhorn efficiently.
- **Acceptance**: Submitting a batch of 5 companies and 10 contacts processes all companies first (creating or matching), then processes contacts with correct company linkage. The response includes per-record outcomes.

**US-10: Receive an import summary**
As an automated agent, after a bulk import completes, I want a summary showing how many records were created, skipped as duplicates, flagged for review, or failed, so that I can report on the import outcome.
- **Acceptance**: The response includes `summary.companies` and `summary.contacts` each with counts for `created`, `existing`, `flagged`, and `failed`, plus a `details` array with per-record status.

**US-11: Halt on consecutive errors**
As an automated agent, if 3 or more consecutive record creation errors occur during a bulk import, I want the process to halt and return what it has done so far, so that systemic issues are surfaced quickly rather than silently failing across the entire batch.
- **Acceptance**: If records 4, 5, and 6 all fail to create, the process halts. The response includes all results up to that point plus a `halted` flag with the error details from the consecutive failures.

### Record Updates

**US-12: Update fields on any record**
As a consultant, I want to update any standard or custom field on any Bullhorn record, such as a ClientContact or ClientCorporation, through a chat agent, so that I can enrich records without opening the Bullhorn UI.
- **Acceptance**: Updating `occupation` on ClientContact 67890 to "VP of Engineering" returns the full updated record with the new value confirmed.

**US-13: See the updated record after a change**
As a consultant, after updating a record, I want to see the full record with updated values returned to me, so that I can confirm the change was applied correctly.
- **Acceptance**: The update response includes all default fields for the entity type, reflecting the new values.

**US-14: Prevent company reassignment**
As a system, when an update request attempts to change a ClientContact's associated ClientCorporation, I want the MCP to reject the request with a clear explanation, so that data integrity issues are avoided.
- **Acceptance**: Attempting to update `clientCorporation` on a ClientContact returns an error message stating company reassignment is not supported, without modifying the record.

**US-15: Use field labels or API names interchangeably**
As a consultant, I want to reference fields by their user-facing label (e.g. "Consultant") or their API name (e.g. "recruiterUserID"), and have the MCP resolve the correct field, so that I don't need to know Bullhorn's internal schema.
- **Acceptance**: Updating `{"Consultant": {"id": 123}}` on a ClientContact is equivalent to updating `{"recruiterUserID": {"id": 123}}` — both succeed and modify the same field.

**US-15A: Ambiguous ClientContact title field does not break writes**
As a consultant or agent, when I accidentally provide `title` for a ClientContact, I want the MCP to prevent Bullhorn write failures and tell me which field to use instead.
- **Acceptance**: `create_contact` or `update_record("ClientContact", ...)` strips `title` from the write payload, proceeds with remaining fields, and returns a warning explaining to use `occupation` for job title or `namePrefix` for salutation. JobOrder `title` is not stripped.

### Notes

**US-16: Add a note to a contact or company**
As an automated agent or consultant, I want to add a note with a specified action type to a ClientContact or ClientCorporation, so that activity and context is tracked in Bullhorn.
- **Acceptance**: Adding a note with `action: "General Note"` and `comments: "Discovered via Twin.so weekly scan"` to ClientContact 67890 creates a Note entity visible on that contact's Notes tab in Bullhorn. The response includes the new Note ID.

### Field Metadata

**US-17: Discover available fields and their labels**
As a calling agent, I want to query the available fields for an entity type and see both API names and display labels, so that I can correctly map data and present field names to users.
- **Acceptance**: Querying metadata for ClientContact returns a list including entries like `{"name": "recruiterUserID", "label": "Consultant", "type": "TO_ONE", "required": true}`.

**US-18: Resolve a field label to an API name**
As a calling agent, when a user refers to a field by its display label, I want to resolve that to the correct API field name so that I can make valid API requests.
- **Acceptance**: Resolving the label "Company" for entity ClientContact returns the API name `clientCorporation`. Resolving in the other direction also works.

### Convenience and Discovery

**US-19: List contacts with filters**
As a consultant, I want to list ClientContact records with optional search queries, status filters, and field selection, so that I can quickly find contacts from the chat agent.
- **Acceptance**: `list_contacts(status="Active", limit=10)` returns up to 10 active ClientContact records sorted by dateAdded descending, with default fields including id, firstName, lastName, email, phone, clientCorporation, and owner.

**US-20: List companies with filters**
As a consultant, I want to list ClientCorporation records with optional search queries, status filters, and field selection, so that I can quickly find companies from the chat agent.
- **Acceptance**: `list_companies(query="name:Acme*")` returns matching ClientCorporation records with default fields including id, name, status, phone, and address.

### Existing Functionality

**US-21: Existing read tools remain functional**
As any user, I want all existing MCP tools (list_jobs, list_candidates, get_job, get_candidate, search_entities, query_entities) to continue working as before, so that the expansion does not break current workflows.
- **Acceptance**: All existing tests pass without modification. Existing tool signatures and return formats are unchanged.

### Hosted Deployment

**US-22: Run the server in HTTP mode for remote clients**
As a system administrator, I want to start the MCP server in HTTP mode by setting `MCP_TRANSPORT=http`, so that web-based AI clients (Claude.ai, ChatGPT) can connect to it over HTTPS without requiring a local process spawn.
- **Acceptance**: Setting `MCP_TRANSPORT=http` and running the server causes it to bind on the configured `PORT` (default 8000) and respond to HTTP requests from an MCP client. Setting `MCP_TRANSPORT=stdio` (or leaving it unset) behaves identically to the current behaviour. The server logs the active transport and port on startup.

**US-23: Authenticated user resolves to Bullhorn owner**
As a hosted MCP user, I want the server to map my Entra-authenticated identity to my Bullhorn CorporateUser, so that records I create can be stamped with the correct owner automatically.
- **Acceptance**: With an Entra token containing an email claim, the MCP queries CorporateUser by email and caches the result per token subject. Different users in the same HTTP server process resolve to distinct Bullhorn users.

### JobOrder Writes

**US-24: Create a JobOrder**
As a consultant or AI-assisted workflow, I want to create a Bullhorn JobOrder from user-confirmed job details, so that new roles can be set up without manual Bullhorn entry.
- **Acceptance**: Calling `create_job` with valid company/contact references, title, source, grade, fee, salary, and website fields creates a JobOrder and returns `changedEntityId`, `changeType`, and the created record.

**US-25: JobOrder creation applies safe defaults**
As a consultant, I want common JobOrder defaults to be applied when omitted, so that created jobs have the expected initial state.
- **Acceptance**: Omitting `status`, `isOpen`, `customText12`, or owner causes `create_job` to send `"Accepting Candidates"`, `true`, `0`, and the authenticated user's Bullhorn owner respectively. Caller-provided owner always wins. Omitting the start date sets today (US-55).

**US-26: Update a JobOrder**
As a consultant or AI-assisted workflow, I want to update JobOrder fields through a dedicated tool, so that reviewed job descriptions and website settings can be written back to Bullhorn.
- **Acceptance**: Calling `update_job(job_id, {"published description": "..."})` resolves the alias to `publicDescription`, updates the JobOrder, and returns the full updated record. Updating `title` on a JobOrder succeeds without ClientContact title stripping.

**US-55: A job's start date defaults to today and shows correctly**
As a consultant, I want a new job's start date to default to today unless I state one, and any date I state to show in Bullhorn exactly as I gave it, so that jobs created through Claude look the same as jobs I enter in the Bullhorn UI.
- **Acceptance**: `create_job` without a start date creates a job whose Start Date in the Bullhorn UI is today's date in Ireland, including just after midnight Irish time. `create_job` or `update_job` with `"Start Date": "2027-02-01"` shows 01/02/2027 in the UI, in summer and winter alike. `update_job` without a start date leaves the job's existing date unchanged. Claude never has to work out a timestamp.

### JobSubmission Writes

**US-27: Shortlist a single candidate to a job**
As a recruiter, I want to shortlist a single candidate to a job through the connector, with the submission attributed to me as the Added By, so that my activity is recorded correctly in Bullhorn.
- **Acceptance**: Calling `shortlist_candidate(job_id=10, candidate_id=20)` creates a `JobSubmission` with `status="Shortlisted"` (or the configured default), `sendingUser` set to the authenticated caller's CorporateUser, and returns `changedEntityId`, `changeType`, and the created record. A second call with the same IDs returns `duplicate: true` with the existing record and does not create a second submission.

**US-28: Shortlist multiple candidates to the same job**
As a recruiter, I want to shortlist multiple candidates to the same job in one operation, with clear per-candidate success/duplicate/error reporting, so that I can efficiently process a search result set.
- **Acceptance**: Calling `shortlist_candidates(job_id=10, candidate_ids=[20, 21, 22])` returns a response with a `results` list (one entry per candidate with `status: "created"|"duplicate"|"error"`) and a `summary` dict with counts. Identity resolution runs exactly once for the batch regardless of list size.

### Candidate Creation and CV Parsing

**US-29: Create a candidate record**
As an automated agent or recruiter, I want to create a new Candidate record in Bullhorn, so that discovered candidates are captured in the CRM with the correct owner and source attribution.
- **Acceptance**: Calling `create_candidate` with required fields returns a response containing `changedEntityId` and `changeType: "INSERT"`. The `source` field is auto-stamped when omitted. The `name` field is auto-computed from `firstName`/`lastName`. Providing `occupation` sets the job title correctly.

**US-30: Detect duplicate candidates before creation**
As an automated agent, before creating a candidate, I want to check whether they already exist in Bullhorn by name or email, so that I avoid duplicate records.
- **Acceptance**: Calling `find_duplicate_candidates` with a name or email returns matches with confidence categories (exact/likely/possible). If no match exists, returns an empty matches list.

**US-31: Parse a CV and create or attach a candidate**
As a recruiter, I want to upload or paste a CV and have the MCP extract candidate fields and optionally create or update the candidate, so that CV processing is automated.
- **Acceptance**: `parse_cv` returns a structured field suggestion object from the uploaded file (`upload_id`, see US-48) without creating any record. `create_candidate_from_cv` parses the CV and creates the candidate in one step. `attach_cv` writes the additions at once (the file, new work history and education, new skills and fields that are empty on the record) and returns any field that already holds a different value in `pending_overwrites`, unchanged; a second call with `overwrite=[the accepted fields]` (or `overwrite=["all"]` for automation) writes only those, and the rest come back under `kept`. A Candidate created from an uploaded CV has the CV as HTML in its description (CR42).

**US-48: Attach a CV once in Cowork**
As a consultant, I want to attach a CV to a Cowork chat and ask Claude to add the candidate (or attach the CV to an existing one), so that the file is parsed and attached in Bullhorn without me selecting it again.
- **Acceptance**: Claude calls `request_file_upload` with the file's original name, sends the attached file to the returned URL itself (`curl`), and completes `create_candidate_from_cv` or `attach_cv` with the `upload_id`. The CV appears on the Candidate in Bullhorn under its original name, not the prefixed name the Cowork VM uses. No base64 appears in the conversation. `get_file_upload` then reports `attached`, and the server no longer holds the file.

**US-49: Upload box fallback in the same chat**
As a consultant, if Claude cannot send the file itself, I want an upload box to appear in the same chat, so that I can drop the CV there and Claude carries on without sending me to another page.
- **Acceptance**: when the upload fails (for example the network blocks it), Claude calls `show_upload_box` (named `show_cv_upload_box` before CR45), an upload box renders in the chat, the dropped file is received against the same ticket, and the create or attach flow completes. If no box appears (the client cannot render MCP Apps), Claude reports that the file could not be sent and stops.

**US-50: Claude checks a parsed CV before it is written**
As a consultant, I want Claude to check what Bullhorn's parser read from a CV against the CV itself and fix mistakes before anything is saved, so that the record, its work history, education and skills are right first time.
- **Acceptance**: for a new candidate, one write creates the Candidate with Claude's corrected fields, work history, education and both skill lists, attaches the CV, and Claude tells the consultant exactly what was written. For an existing candidate, the CV and any new information are added straight away, and Claude shows each value that would be replaced, with the current and proposed value, and replaces only the ones the consultant accepts; the others are left as they are (CR48). A failure after the create still returns the new Candidate id.

**US-51: Add a candidate from sourced details with their history**
As a consultant, I want a candidate found through LinkedIn or a Perplexity search added with their work history, education and skills, not just their name and current role.
- **Acceptance**: `create_candidate` with work history, education and skills creates the Candidate and those records, and reports what was written.

**US-52: Spot a returning candidate even without contact details**
As a consultant, I want Bullhorn to recognise a candidate who is already on file from their name, employers and education, even when the new CV has no email or phone, so that I update their record instead of creating a duplicate.
- **Acceptance**: a profile matching an existing candidate on name, employers and school but with no email or phone is returned as a high match with its reasons, and the consultant is shown them; two different people sharing a common name are not; a match against a soft-deleted candidate is flagged. Each check is logged without CV contents, with its `match_check_id`, the configuration version that scored it and, once a create or attach call reports it, the outcome, so the weights can be recalibrated. (Live check uses the Kevin Cassidy 90308 pattern, dry-run only.)

### File Attachments (CR45)

**US-53: Attach a job's JD to the job**
As a consultant, after Claude builds the letterheaded JD for a new job, I want Claude to attach it to the JobOrder, so the JD is on the job in Bullhorn without me uploading it by hand.
- **Acceptance**: Claude uploads the JD with the ticket flow and calls `attach_file(entity="JobOrder", entity_id=<job>, upload_id=...)`. The file shows on the job under its original name. `get_file_upload` reports `attached`. No base64 appears in the conversation.

**US-54: Attach a document that isn't a CV**
As a consultant, I want to attach a cover letter, reference, contract, fee agreement or similar document to the right candidate, contact, company or placement, so that it's on the record without being run through the CV parser.
- **Acceptance**: `attach_file` attaches the file with the `type` I ask for when it's valid for that record (for example `Cover Letter` on a Candidate, `Fee Agreement` on a ClientCorporation). An invalid label is refused with the allowed list. A Lead is refused with a clear message. Nothing is parsed, and no Candidate fields change.

**US-56: Read a file's text only when I need it**
As a consultant, I want Claude to see only a short preview of each attached file's text when it reads a record, and to fetch one file's full text when the task needs it, so that a record with many CVs or contracts doesn't flood or break the chat, and no detail is out of reach.
- **Acceptance**: Every file a read returns (for example `get_company` with `fields="fileAttachments[50](id,name,description)"`; Bullhorn returns only the first 5 files unless the field asks for more) carries at most 500 characters of description, plus `description_truncated: true` and `description_length` when it was cut. `get_file_text` on one of those files returns its whole text (in pages over the page size). The Files tab in Bullhorn is unchanged.

### API Usage

**US-57: See how many Bullhorn API calls we make**
As an admin, I want to ask Claude how many Bullhorn API calls the MCP made over a period, broken down by user, tool or endpoint, so that I can estimate costs if Bullhorn starts charging for API access.
- **Acceptance**: After a tool call, `get_api_usage` for today shows the Bullhorn requests that call made, attributed to my email and that tool. The total counts every request; in the endpoint breakdown, a failed request for a name Bullhorn has not yet accepted since startup shows as `{other}` (e.g. `search/{other}`). A caller not listed in `BULLHORN_USAGE_ADMINS` gets a `not_authorized` error.

**US-58: Compare our usage with Amplify pricing**
As an admin, I want to ask Claude how many Bullhorn Amplify activities our usage would have used over a period, by skill and by consultant, so that I can compare Amplify against our own tooling.
- **Acceptance**: After a consultant shortlists two new candidates to one job and updates 3 fields with `update_record`, `get_amplify_estimate` for today shows them with Chat 2, Match 1 and Enrich Standard 0.0006, plus Transcribe and Present from that day's Bullhorn calendar and sendouts. Two Teams meetings of one consultant, 10:00 to 10:30 and 10:00 to 11:00, give Transcribe 2 and 1 meeting. A Teams meeting titled 'The Panel - Dax lunch' gives Transcribe 0 and `transcribe_dax_excluded` 1. A caller not listed in `BULLHORN_USAGE_ADMINS` gets `not_authorized`.

### Note Reading and Search

**US-32: Read all notes for an entity**
As a consultant, I want to retrieve all notes attached to a specific contact, company, candidate, or job, so that I can review recent activity without opening the Bullhorn UI.
- **Acceptance**: `get_notes_for_entity("ClientContact", 54321)` returns a paginated envelope of notes for that contact. Pagination uses `next_start` from the response. Deleted notes are excluded client-side.

**US-33: Full-text search notes**
As a consultant, I want to search notes by keyword across all entities, optionally filtered to a specific entity, so that I can find relevant context quickly.
- **Acceptance**: `search_notes(query="Twin.so", entity_filter="ClientContact:54321")` returns notes mentioning "Twin.so" linked to contact 54321. Without `entity_filter`, queries the tenant-wide Lucene note route; on this account that route returns no documents, so the response carries a `warnings` key pointing at the routes that do.

### Email Search

**US-34: Search tracked emails for a contact or candidate**
As a recruiter, I want to search emails tracked in Bullhorn's Email Integration for a given contact or candidate, so that I can see recent email history without leaving the chat interface.
- **Acceptance**: `search_emails(contact_id=54321)` returns tracked emails for that contact, sorted by receive date descending, wrapped in the standard pagination envelope.

### Single-Record and Pipeline Read Tools

**US-35: Get a company by ID**
As a consultant or agent, I want to retrieve a single ClientCorporation record by its Bullhorn ID, so that I can inspect a specific company's details without constructing a search query.
- **Acceptance**: `get_company(98765)` returns the ClientCorporation record with default fields. A non-existent or inaccessible ID returns an `ERROR:` string.

**US-36: Get a contact by ID**
As a consultant or agent, I want to retrieve a single ClientContact record by its Bullhorn ID, so that I can inspect a specific contact's details without constructing a search query.
- **Acceptance**: `get_contact(54321)` returns the ClientContact record with fields including id, firstName, lastName, email, phone, occupation, status, clientCorporation, owner, and dateAdded. A non-existent ID or API error returns an `ERROR:` string.

**US-37: Get a job's candidate submission pipeline**
As a recruiter, I want to retrieve all candidate submissions (pipeline) for a specific job, optionally filtered by submission status, so that I can quickly review who is shortlisted without opening the Bullhorn UI.
- **Acceptance**: `get_job_submissions(job_id=12345)` returns a paginated envelope of JobSubmission records for job 12345, each with candidate name/email, status, dateAdded, and sendingUser. `get_job_submissions(job_id=12345, status="Shortlisted")` returns only shortlisted submissions. Pagination works via `start` and `limit` parameters.

### Candidate Updates

**US-39: Update a Candidate record**
As a consultant or automated agent, I want to update fields on an existing Candidate record through the `update_record` tool, so that I can correct or enrich candidate data without opening the Bullhorn UI.
- **Acceptance**: `update_record("Candidate", 11234, {"occupation": "Head of Engineering"})` returns the full updated record. Providing `title` strips it with a warning (Candidate has no `title` field). Updating `firstName` or `lastName` recomputes and saves `name` automatically.

### Tearsheet Management

**US-40: List tearsheets**
As a consultant, I want to list tearsheets from Bullhorn with optional filtering, so that I can quickly find existing candidate lists from the chat agent.
- **Acceptance**: `list_tearsheets()` returns a paginated envelope of Tearsheet records, newest first. `list_tearsheets(name="CFO")` returns only tearsheets whose name contains CFO (CR47).

**US-41: Get a tearsheet and its candidates**
As a consultant, I want to retrieve a single tearsheet by ID including its candidate members, so that I can review who is on a shortlist without opening the Bullhorn UI.
- **Acceptance**: `get_tearsheet(55)` returns tearsheet metadata and a `candidates` block containing `data` (candidate list) and `pagination`. The candidate list is fetched via the association endpoint.

**US-42: Create a tearsheet**
As a consultant or AI-assisted workflow, I want to create a new tearsheet in Bullhorn with a name, optional description, and owner, so that I can start building a new candidate list.
- **Acceptance**: `create_tearsheet(name="CFO Candidates 2025")` creates a Tearsheet and returns `changedEntityId` and the created record. If `owner` is omitted, the authenticated user is resolved and stamped automatically. If identity resolution fails and no owner is provided, the tool returns `identity_resolution_failed` without creating the record.

**US-43: Add candidates to a tearsheet**
As a consultant, I want to add one or more candidates to a tearsheet in a single operation, so that I can efficiently build candidate shortlists.
- **Acceptance**: `add_to_tearsheet(tearsheet_id=55, candidate_ids=[101, 102, 103])` adds all three candidates to tearsheet 55 in one API call. The response confirms the tearsheet ID, added IDs, and count.

**US-44: Remove candidates from a tearsheet**
As a consultant, I want to remove one or more candidates from a tearsheet, so that I can keep shortlists clean and relevant.
- **Acceptance**: `remove_from_tearsheet(tearsheet_id=55, candidate_ids=[101])` removes the candidate from the tearsheet. The response confirms the tearsheet ID, removed IDs, and count.

### Pagination

**US-38: Page through large result sets**
As an agent or consultant, I want all list, search, and query responses to include pagination metadata, so that I can reliably retrieve all records when results exceed the page size.
- **Acceptance**: Any list/search/query response includes `data` (the records) and `pagination` with `total`, `start`, `count`, `has_more`, and `next_start`. When `has_more` is `true`, calling again with `start=next_start` returns the next page. When `has_more` is `false`, all records have been retrieved.

### External Candidate Sourcing

**US-45: Find people outside Bullhorn by role and location**
As a consultant, I want to find people matching a role and a location or sector who are not yet in Bullhorn, so that I can source new candidate leads without leaving the chat.
- **Acceptance**: `people_search_perplexity(queries=["financial controller Dublin"], max_results=20)` returns up to 20 people-index results, each with `title`, `url`, a truncated `snippet`, and `last_updated`, plus a note that the list is merged across queries and comes from an external source. 1 to 5 queries are accepted; an empty list, a blank entry, or more than 5 queries returns a clean error without calling Perplexity. `max_results` is clamped to 1..50. A missing `PERPLEXITY_API_KEY` returns a clean error at call time and the server still starts. An upstream Perplexity failure returns a clean error with the key absent from the output. The tool makes no Bullhorn calls and writes nothing.

**US-46: Add a note to a job, placement or opportunity**
As a consultant, I want to add a note to a job, placement or opportunity and see it on that record, attributed to me, so that the record's history is complete without the note also landing on the client contact's or candidate's timeline.
- **Acceptance**: `add_note(entity="JobOrder", entity_id=51437, action="Claude note", comments="...")` succeeds, and `get_notes_for_entity("JobOrder", 51437)` returns the note with `personReference` set to the logged-in consultant. The note does not appear in `get_notes_for_entity("ClientContact", 145635)` (the job's contact). The same holds for Placement and Opportunity. Passing `person_id` attaches the note to that person instead. When neither the caller nor the record owner can be resolved, the tool returns a `no_linked_person` error and writes nothing, never the raw Bullhorn 400.

**US-47: Company notes go to a contact**
As a consultant, I want a clear redirect when I try to add a note to a company, and I want to be able to read a company's notes, so that notes land on the right person and I can see the company's history.
- **Acceptance**: `add_note(entity="ClientCorporation", entity_id=10666, ...)` returns `company_notes_live_on_contacts` with the company's active contacts and makes no write. `get_notes_for_entity("ClientCorporation", 10666)` returns the notes of the company's contacts (no 500), and `search_notes(query, entity_filter={"type": "ClientCorporation", "id": 10666})` searches those same notes (no 500). Candidate, ClientContact and Lead notes behave as before.

**US-59: A wrong record ID in a note search is refused**
As a consultant, I want a note search with a wrong or incomplete record filter to say so, so that I never get notes from the wrong record, or an empty result that looks like a real answer.
- **Acceptance**: `search_notes("visa", entity_filter={"type": "Candidate", "id": "173063"})` returns the same notes as `id=173063`. An id of `"abc"`, `0`, `1.5`, `173063.0`, `true`, `"0173063"`, `"173063,145635"` or `"173063/../.."` returns `invalid_argument` and sends no request to Bullhorn. A filter with no id (`{"type": "Candidate"}`), a null id, or an unsupported type (`{"type": "Contact", "id": 173063}`) also returns `invalid_argument`, with a hint showing the correct format, and does not run the search across all notes. `search_notes("visa")` with no filter behaves as before.

## 10. Input/Output Schemas

The following schemas are illustrative of the expected data shapes. Field sets may vary based on what the caller provides; these show the core structure.

### Create ClientCorporation — Request

```json
{
  "name": "Acme Holdings Ltd",
  "status": "Prospect",
  "phone": "+353 1 234 5678",
  "address": {
    "address1": "123 Main Street",
    "city": "Dublin",
    "state": "Leinster",
    "countryID": 2488
  },
  "industry": "Technology",
  "customText1": "PE-backed"
}
```

### Create ClientCorporation — Response

```json
{
  "changedEntityId": 98765,
  "changeType": "INSERT",
  "data": {
    "id": 98765,
    "name": "Acme Holdings Ltd",
    "status": "Prospect",
    "phone": "+353 1 234 5678",
    "address": {
      "address1": "123 Main Street",
      "city": "Dublin",
      "state": "Leinster",
      "countryID": 2488
    }
  }
}
```

### Create ClientContact — Request

```json
{
  "firstName": "Jane",
  "lastName": "Doe",
  "name": "Jane Doe",
  "email": "jane.doe@acme.com",
  "phone": "+353 1 234 5679",
  "occupation": "VP of Engineering",
  "clientCorporation": {"id": 98765},
  "owner": "Maryrose Lyons",
  "status": "New Lead"
}
```

Note: `owner` accepts either a name string (resolved internally to a CorporateUser ID) or an object `{"id": 12345}`. If omitted in direct contact/company creation, the MCP resolves the authenticated user and auto-populates owner. Bulk imports still require owner per contact unless explicitly changed by a future requirement.

### Create ClientContact — Response

```json
{
  "changedEntityId": 54321,
  "changeType": "INSERT",
  "data": {
    "id": 54321,
    "firstName": "Jane",
    "lastName": "Doe",
    "email": "jane.doe@acme.com",
    "phone": "+353 1 234 5679",
    "occupation": "VP of Engineering",
    "clientCorporation": {"id": 98765, "name": "Acme Holdings Ltd"},
    "owner": {"id": 12345, "firstName": "Maryrose", "lastName": "Lyons"}
  }
}
```

### Duplicate Detection — Company Response

```json
{
  "query": "BNY",
  "matches": [
    {
      "confidence": 0.88,
      "category": "likely",
      "record": {
        "id": 44321,
        "name": "Bank of New York Mellon",
        "status": "Active Account",
        "phone": "+1 212 495 1784"
      }
    },
    {
      "confidence": 0.52,
      "category": "possible",
      "record": {
        "id": 77654,
        "name": "BNY Logistics Ltd",
        "status": "Prospect",
        "phone": null
      }
    }
  ],
  "exact_match": false
}
```

### Duplicate Detection — Contact Response

```json
{
  "query": {
    "firstName": "John",
    "lastName": "Smith",
    "clientCorporation": {"id": 44321}
  },
  "matches": [
    {
      "confidence": 0.97,
      "category": "exact",
      "record": {
        "id": 11234,
        "firstName": "John",
        "lastName": "Smith",
        "email": "john.smith@bnymellon.com",
        "phone": "+1 212 495 2000",
        "clientCorporation": {"id": 44321, "name": "Bank of New York Mellon"}
      }
    }
  ],
  "exact_match": true
}
```

### Bulk Import — Request

```json
{
  "companies": [
    {
      "name": "Acme Holdings Ltd",
      "status": "Prospect",
      "phone": "+353 1 234 5678"
    },
    {
      "name": "Globex Corporation",
      "status": "Prospect"
    }
  ],
  "contacts": [
    {
      "firstName": "Jane",
      "lastName": "Doe",
      "name": "Jane Doe",
      "email": "jane.doe@acme.com",
      "occupation": "VP of Engineering",
      "company_name": "Acme Holdings Ltd",
      "owner": "Maryrose Lyons"
    },
    {
      "firstName": "Hank",
      "lastName": "Scorpio",
      "name": "Hank Scorpio",
      "email": "hank@globex.com",
      "occupation": "CEO",
      "company_name": "Globex Corporation",
      "owner": "Maryrose Lyons"
    }
  ]
}
```

### Bulk Import — Response

```json
{
  "halted": false,
  "summary": {
    "companies": {
      "created": 1,
      "existing": 1,
      "flagged": 0,
      "failed": 0
    },
    "contacts": {
      "created": 2,
      "existing": 0,
      "flagged": 0,
      "failed": 0
    }
  },
  "details": {
    "companies": [
      {
        "input_name": "Acme Holdings Ltd",
        "status": "created",
        "bullhorn_id": 98765
      },
      {
        "input_name": "Globex Corporation",
        "status": "existing",
        "bullhorn_id": 33210,
        "match_confidence": 0.98
      }
    ],
    "contacts": [
      {
        "input_name": "Jane Doe",
        "status": "created",
        "bullhorn_id": 54321,
        "company_id": 98765
      },
      {
        "input_name": "Hank Scorpio",
        "status": "created",
        "bullhorn_id": 54322,
        "company_id": 33210
      }
    ]
  }
}
```

### Update Record — Request

```json
{
  "entity": "ClientContact",
  "entity_id": 54321,
  "fields": {
    "occupation": "CTO",
    "customText1": "Hi Jane, congratulations on the recent funding Acme Holdings secured."
  }
}
```

### Update Record — Response

```json
{
  "changedEntityId": 54321,
  "changeType": "UPDATE",
  "data": {
    "id": 54321,
    "firstName": "Jane",
    "lastName": "Doe",
    "email": "jane.doe@acme.com",
    "occupation": "CTO",
    "customText1": "Hi Jane, congratulations on the recent funding Acme Holdings secured.",
    "clientCorporation": {"id": 98765, "name": "Acme Holdings Ltd"},
    "owner": {"id": 12345, "firstName": "Maryrose", "lastName": "Lyons"}
  }
}
```

### Add Note — Request

```json
{
  "entity": "ClientContact",
  "entity_id": 54321,
  "action": "General Note",
  "comments": "Discovered via Twin.so weekly scan. Company recently secured PE funding."
}
```

### Add Note — Response

```json
{
  "changedEntityId": 88901,
  "changeType": "INSERT",
  "data": {
    "id": 88901,
    "action": "General Note",
    "comments": "Discovered via Twin.so weekly scan. Company recently secured PE funding.",
    "personReference": {"id": 54321, "firstName": "Jane", "lastName": "Doe"},
    "dateAdded": 1710000000000
  }
}
```

### Create JobOrder — Request

```json
{
  "clientCorporation": {"id": 98765},
  "clientContact": {"id": 54321},
  "title": "Senior Software Engineer",
  "source": "Email",
  "grade": "Senior",
  "fee": 25000,
  "salary": 90000,
  "website_sector_range": "Technology",
  "website_salary_range": "80000-100000",
  "website_location": "London",
  "publicDescription": "Public-facing job description text",
  "description": "Internal notes from email review"
}
```

If omitted, `status` defaults to `"Accepting Candidates"`, `isOpen` defaults to `true`, `customText12` defaults to `0`, and `owner` defaults to the authenticated Bullhorn CorporateUser.

### Create JobOrder — Response

```json
{
  "changedEntityId": 12345,
  "changeType": "INSERT",
  "data": {
    "id": 12345,
    "title": "Senior Software Engineer",
    "status": "Accepting Candidates",
    "isOpen": true,
    "customText12": 0,
    "clientCorporation": {"id": 98765, "name": "Acme Holdings Ltd"},
    "clientContact": {"id": 54321, "name": "Jane Doe"},
    "owner": {"id": 12345, "firstName": "Maryrose", "lastName": "Lyons"}
  }
}
```

### Update JobOrder — Request

```json
{
  "job_id": 12345,
  "fields": {
    "published description": "Updated public-facing job description text",
    "publish on website": 0
  }
}
```

### Update JobOrder — Response

```json
{
  "changedEntityId": 12345,
  "changeType": "UPDATE",
  "data": {
    "id": 12345,
    "title": "Senior Software Engineer",
    "publicDescription": "Updated public-facing job description text",
    "customText12": 0
  }
}
```

### Pagination Envelope — Response (all list/search/query tools)

All nine list, search, and query tools wrap their results in this envelope (FR-19 / CR28):

```json
{
  "data": [ ...records... ],
  "pagination": {
    "total": 1234,
    "start": 0,
    "count": 50,
    "has_more": true,
    "next_start": 50
  }
}
```

When `has_more` is `true`, call again with `start=next_start`. When `total` is `null` (some Bullhorn endpoints omit it), `has_more` is inferred from whether `count == limit`.

### Get ClientContact — Request

```
get_contact(contact_id=54321)
get_contact(contact_id=54321, fields="id,firstName,lastName,email,occupation")
```

### Get ClientContact — Response

```json
{
  "id": 54321,
  "firstName": "Jane",
  "lastName": "Doe",
  "name": "Jane Doe",
  "email": "jane.doe@acme.com",
  "phone": "+353 1 234 5679",
  "occupation": "VP of Engineering",
  "status": "Active",
  "clientCorporation": { "id": 98765, "name": "Acme Holdings Ltd" },
  "owner": { "id": 12345, "firstName": "Maryrose", "lastName": "Lyons" },
  "dateAdded": 1710000000000
}
```

### Get Job Submissions — Request

```
get_job_submissions(job_id=12345)
get_job_submissions(job_id=12345, status="Shortlisted", limit=10, start=0)
```

### Get Job Submissions — Response

```json
{
  "data": [
    {
      "id": 88001,
      "candidate": { "id": 20, "firstName": "Alice", "lastName": "Smith", "email": "alice@example.com" },
      "status": "Shortlisted",
      "dateAdded": 1710001000000,
      "sendingUser": { "id": 12345, "name": "Maryrose Lyons" }
    }
  ],
  "pagination": {
    "total": 1,
    "start": 0,
    "count": 1,
    "has_more": false,
    "next_start": 1
  }
}
```

## 11. Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| Fuzzy matching produces false positives (flags unrelated companies as duplicates) | Confidence scoring with clear thresholds; likely/possible matches flagged for human review rather than auto-skipped |
| Fuzzy matching misses true duplicates (abbreviations not covered by matching logic) | Support common patterns (legal suffixes, known abbreviations); design matching logic to be extensible over time |
| Bullhorn meta API reports inconsistent required/optional flags | Test actual creation requirements empirically; document known quirks; rely on Bullhorn's error responses to surface genuinely missing fields rather than pre-validating solely against metadata |
| Bullhorn API rate limiting during bulk imports | Add configurable delay between requests; respect rate limit headers if present; halt-on-consecutive-errors protects against runaway failures |
| User lookup by name returns multiple matches (e.g. two "John Smith" consultants) | Return all matches with email and available disambiguation fields; require caller to resolve before proceeding |
| Custom field names vary between Bullhorn instances | Use meta API at runtime to resolve labels; never hardcode custom field names |
| Hosted multi-user deployments stamp records with the wrong owner | Cache resolved identities per authenticated token subject, not in a single global slot |
| JobOrder custom fields vary between Bullhorn instances | Validate structured JobOrder fields against metadata/confirmed aliases before create; reject unknown structured fields clearly |
| Note action string doesn't match a valid Bullhorn action | Return Bullhorn's error response clearly so the caller can correct the action |
| Intermittent Bullhorn API errors on entity creation | Implement retry logic for known transient errors (e.g. "error persisting an entity" which Bullhorn support acknowledges as intermittent) |
| Bullhorn association DELETE returns 204 (not 200/201) | `_request()` currently accepts only 200/201 as success. Verify the actual response code for association DELETE during integration testing; add 204 to the accepted codes in `_request()` if needed. |
| Tearsheet entity may lack `isDeleted` field | Resolved (CR47 T47.1): `/meta/Tearsheet` has `isDeleted`, so `list_tearsheets` keeps the standard `isDeleted` handling. |
