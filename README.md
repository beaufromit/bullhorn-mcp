# Bullhorn CRM MCP Server

A Python [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server for querying and managing Bullhorn CRM data from AI clients.

It supports both local `stdio` transport for desktop and CLI MCP clients and hosted HTTP transport for remote deployments.

**Works with:** Claude Desktop, Claude Code, Cursor, Windsurf, Cline, Continue, Zed, and other MCP-compatible clients.

This project connects directly to the Bullhorn REST API with no third-party connector layer.

## What It Does

This server exposes Bullhorn workflows as MCP tools so AI assistants and automation agents can work with CRM data directly.

Typical use cases:

- Search and review Bullhorn records from an AI client
- Create and update `ClientCorporation` and `ClientContact` records
- Create and update `JobOrder` records with explicit job-specific tools
- Detect likely duplicates before creating new companies or contacts
- Bulk-import discovered companies and contacts into Bullhorn
- Host the MCP server remotely behind authenticated HTTP transport

## Features

- Bullhorn OAuth 2.0 authentication with automatic session refresh
- Support for Bullhorn regional auth redirects
- Read tools for jobs, candidates, contacts, companies, and arbitrary entities
- Create and update workflows for `ClientCorporation`, `ClientContact`, and `JobOrder`
- Duplicate detection for companies and contacts using fuzzy matching
- Bulk import orchestration for companies and contacts
- Bullhorn metadata lookup and field label resolution
- Note creation for supported entities
- Optional hosted HTTP mode with Microsoft Entra authentication
- Session-level metadata caching
- Per-user identity resolution for hosted multi-user deployments

## MCP Tools

46 tools, grouped by family below. Each tool's full parameter and field reference is in its live MCP description (enriched from Bullhorn `/meta` at startup), which is the authoritative interface.

### Read tools

- `list_jobs`
- `list_candidates`
- `list_contacts`
- `list_companies`
- `list_placements`
- `get_job`
- `get_candidate`
- `get_company`
- `get_contact`
- `get_job_submissions`
- `search_entities`
- `query_entities`
- `search_emails`
- `get_entity_fields`
- `get_file_text` (pages the full text of a file whose read preview says `description_truncated`; reads cap each file `description` at 500 characters)
- `get_api_usage` (admin only: counts the HTTP requests this server sent to Bullhorn, grouped by hour, day, week, month, user, tool, kind, endpoint or status; makes no Bullhorn call)
- `get_amplify_estimate` (admin only: estimates the Bullhorn Amplify activities our usage would equal over a date range, grouped by day, week, month or user; reads Appointments, Sendouts and users from Bullhorn)

### Note tools

- `add_note`
- `get_notes_for_entity`
- `search_notes`

### Write tools

- `create_company`
- `create_contact`
- `create_job`
- `create_candidate`
- `update_record`
- `update_job`
- `bulk_import`

### File upload and CV parsing tools

- `request_file_upload`
- `get_file_upload`
- `show_upload_box`
- `attach_file`
- `parse_cv`
- `parse_cv_text`
- `create_candidate_from_cv`
- `attach_cv`

### Shortlist tools

- `shortlist_candidate`
- `shortlist_candidates`

### Tearsheet (hotlist) tools

- `list_tearsheets`
- `get_tearsheet`
- `create_tearsheet`
- `add_to_tearsheet`
- `remove_from_tearsheet`

### Duplicate detection tools

- `find_duplicate_companies`
- `find_duplicate_contacts`
- `find_duplicate_candidates`

### External sourcing tools

- `people_search_perplexity`: read-only search of Perplexity's people index for candidates not yet in Bullhorn. It makes no Bullhorn calls and needs `PERPLEXITY_API_KEY`.

## Supported Entity Scope

The server supports generic search and query operations for Bullhorn entities, but write operations are intentionally limited.

### Supported write targets

- `ClientCorporation`
- `ClientContact`
- `JobOrder`
- `Note`

### Explicitly not supported

- Deleting records
- Merging records
- Archiving records
- Reassigning a `ClientContact` to a different company
- JobOrder duplicate detection or bulk job import
- Automatic company or client-contact creation during JobOrder creation

## Requirements

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) recommended, or `pip`
- Bullhorn API credentials:
  - `BULLHORN_CLIENT_ID`
  - `BULLHORN_CLIENT_SECRET`
  - `BULLHORN_USERNAME`
  - `BULLHORN_PASSWORD`

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/osherai/bullhorn-mcp-python.git
cd bullhorn-mcp-python
```

### 2. Install dependencies

Using `uv`:

```bash
uv venv
uv pip install -e ".[dev]"
```

Using `pip`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Configuration

Create a `.env` file with your Bullhorn credentials:

```env
BULLHORN_CLIENT_ID=your_client_id
BULLHORN_CLIENT_SECRET=your_client_secret
BULLHORN_USERNAME=your_api_username
BULLHORN_PASSWORD=your_api_password
```

Optional Bullhorn endpoints:

```env
BULLHORN_AUTH_URL=https://auth.bullhornstaffing.com
BULLHORN_LOGIN_URL=https://rest.bullhornstaffing.com
```

## Running the Server

### Local `stdio` mode

`stdio` is the default transport and is intended for local MCP clients such as Claude Desktop, Claude Code, Cursor, Continue, Cline, and similar tools.

Start the server with:

```bash
.venv/bin/python -m bullhorn_mcp.server
```

Or via the console script:

```bash
.venv/bin/bullhorn-mcp
```

### Hosted HTTP mode

Set the transport to HTTP:

```env
MCP_TRANSPORT=http
PORT=8000
HOST=0.0.0.0
MCP_BASE_URL=https://your-domain.example.com
```

HTTP mode requires Microsoft Entra configuration:

```env
ENTRA_TENANT_ID=your-tenant-id
ENTRA_CLIENT_ID=your-client-id
ENTRA_CLIENT_SECRET=your-client-secret
```

Then start the server normally:

```bash
.venv/bin/python -m bullhorn_mcp.server
```

The MCP endpoint will be served over HTTP and protected by Entra authentication.

#### Session Persistence

The server automatically requests the `offline_access` scope during the Entra authorization flow. This causes Entra to issue a refresh token alongside the short-lived access token, allowing the MCP client to silently renew sessions without prompting the user to sign in again.

No configuration is required — `offline_access` is handled entirely by the server.

**Default token lifetime:** Microsoft Entra access tokens have a default lifetime of 1 hour. With `offline_access` in place, sessions are renewed silently before the user notices any interruption. If users are still being prompted to re-authenticate more frequently than expected (e.g. after idle periods exceeding the token lifetime), you can extend the access token lifetime via a Token Lifetime Policy in the Entra tenant.

Token Lifetime Policies are managed via Microsoft Graph — there is no Azure Portal UI for this. Using the Microsoft.Graph PowerShell module (requires tenant admin access):

```powershell
# Create a token lifetime policy extending access tokens to 8 hours
$policy = New-MgPolicyTokenLifetimePolicy -DisplayName "MCP Extended Session" `
    -Definition @('{"TokenLifetimePolicy":{"Version":1,"AccessTokenLifetime":"08:00:00"}}') `
    -IsOrganizationDefault $false

# Assign the policy to the app's service principal (replace <service-principal-object-id>)
# Find the Object ID in Azure Portal → Enterprise applications → your app → Overview
$ref = @{ "@odata.id" = "https://graph.microsoft.com/v1.0/policies/tokenLifetimePolicies/$($policy.Id)" }
Invoke-MgGraphRequest -Method POST `
    -Uri "https://graph.microsoft.com/v1.0/servicePrincipals/<service-principal-object-id>/tokenLifetimePolicies/`$ref" `
    -Body $ref
```

See [Configure token lifetimes — Microsoft Learn](https://learn.microsoft.com/en-us/entra/identity-platform/configure-token-lifetimes) for full documentation.

### JobOrder Per-instance Configuration

Bullhorn custom field names vary between instances. Three optional environment variables allow operators to configure `create_job` for their specific setup without code changes.

| Variable | Format | Purpose |
|----------|--------|---------|
| `BULLHORN_JOBORDER_ALIASES` | JSON object | Map friendly names to API field names. Keys are lowercased. Env entries override hardcoded aliases on conflict. |
| `BULLHORN_JOBORDER_REQUIRED` | JSON array | Additional fields required beyond `title`, `clientCorporation`, `clientContact`. Entries may be aliases. |
| `BULLHORN_JOBORDER_DEFAULTS` | JSON object | Default values applied when caller omits a field. Caller values always win. |

Example (set in `.env` or environment):

```
BULLHORN_JOBORDER_ALIASES='{"sector": "customText1", "salary range": "customText10", "location": "customText11", "grade": "correlatedCustomText2", "fee": "feeArrangement"}'
BULLHORN_JOBORDER_REQUIRED='["source"]'
BULLHORN_JOBORDER_DEFAULTS='{"status": "Accepting Candidates", "isOpen": true, "customText12": 0}'
```

With these set, callers can use `"sector"`, `"salary range"`, and `"location"` as keys in `fields` and they resolve to the correct custom fields. Use `get_entity_fields("JobOrder")` to discover the API field names for your instance.

Invalid JSON in any of these variables logs a warning and falls back to the empty default. The server starts normally.

### Candidate Per-instance Configuration

Bullhorn custom field names vary between instances. Three optional environment variables allow operators to configure `create_candidate` and `create_candidate_from_cv` for their specific setup without code changes.

| Variable | Format | Purpose |
|----------|--------|---------|
| `BULLHORN_CANDIDATE_ALIASES` | JSON object | Map friendly names to API field names. Keys are lowercased. Env entries override hardcoded aliases on conflict. |
| `BULLHORN_CANDIDATE_REQUIRED` | JSON array | Additional fields required beyond `firstName` and `lastName`. Entries may be aliases. |
| `BULLHORN_CANDIDATE_DEFAULTS` | JSON object | Default values applied when caller omits a field. Caller values always win. |

Example (set in `.env` or environment):

```
BULLHORN_CANDIDATE_ALIASES='{"vertical": "customText1", "notice period": "customText2"}'
BULLHORN_CANDIDATE_REQUIRED='["source"]'
BULLHORN_CANDIDATE_DEFAULTS='{"status": "Active", "source": "Internal"}'
```

With these set, callers can use `"vertical"` and `"notice period"` as keys in `fields` and they resolve to the correct custom fields. Use `get_entity_fields("Candidate")` to discover the API field names for your instance.

Invalid JSON in any of these variables logs a warning and falls back to the empty default. The server starts normally.

### File upload (Cowork)

Files never travel through a tool argument. The server issues a single-use upload ticket, the file is sent to it with `curl`, and later tools refer to the file by `upload_id`. This works in hosted HTTP mode only.

**What the consultant does:** attach the CV in Cowork and ask Claude to add the candidate, or to attach the CV to an existing candidate. Nothing else.

**What Claude runs:**

1. `request_file_upload(filename=<the file's original name>, entity=<optional>, entity_id=<optional>)` returns an `upload_id` and an `upload_url`. `entity` and `entity_id` are an optional hint (both or neither, one of Candidate, ClientContact, ClientCorporation, JobOrder, Placement or Opportunity; a Lead is refused). The hint is echoed back and never enforced, except that `attach_cv` refuses an upload hinted for a different Candidate. In Cowork the attachment sits at `/root/.claude/uploads/<session-uuid>/<8 hex>-<original name>`, so the model passes the original name (without the hex prefix) as `filename`.
2. `curl -sS -X POST -F file=@"<path>" <upload_url>` sends the file to the server.
3. `get_file_upload(upload_id)` confirms the status is `received`. It returns `upload_id`, `status`, `filename`, `size`, `entity` and `entity_id`, and once the file is attached also `file_id`, `attached_entity` and `attached_entity_id`.
4. `parse_cv(upload_id)` parses the CV once and keeps the parse with the upload. Claude checks it against the CV itself and notes corrections (names, the current employer in `companyName`, job titles with the employer merged in, dates, education, skills the CV does not mention). The HTML description is left out of the response; only its length is shown.
5. `create_candidate_from_cv(upload_id=..., <corrections>)` for a new candidate, or `attach_cv(candidate_id=..., upload_id=..., <corrections>)` for an existing one. Both use the stored parse (no second parser call) and take the same corrections: `fields_override` for Candidate fields, and `work_history`, `education`, `skills` (free-text names for `skillSet`) and `primary_skills` (Bullhorn Skill ids). A list that is passed replaces the parsed one; an omitted list uses the parse; an empty list writes none. The description always comes from the parse.

**Files that are not CVs.** `attach_file(entity, entity_id, upload_id, type=None, description=None)` attaches an uploaded file to a Candidate, ClientContact, ClientCorporation, JobOrder, Placement or Opportunity without parsing it. A job description goes on its job with no `type`. `type` is the label in the Bullhorn "File Type" column. It is optional and checked, case-insensitively, against the tenant's own lists: `fileTypeList` for Candidate, JobOrder, ClientContact, Placement and Opportunity (on this tenant Original CV, Formatted CV, Cover Letter, References, Signed Contract, Proof of ID, Visa) and `clientCorporationFileTypeList` for ClientCorporation (Fee Agreement, Directions, Contract, Credit Check). A label not on the list returns `invalid_file_type_label` with the allowed values; if the settings cannot be read, a label returns `file_types_unavailable`. A missing or soft-deleted record returns `record_not_found`, and a Lead returns `unsupported_entity`. A file with the same name already on the record is still attached, with a warning. The response has `attached`, `entity`, `entity_id`, `file_id`, `filename`, `type` and `warnings`. The CV tools (`parse_cv`, `create_candidate_from_cv`, `attach_cv`) take only the CV types (the first eight below) and refuse anything else with `not_a_cv_file`, which points to `attach_file`.

**CV file label.** The CV attaches with `externalID=Portfolio` and `type=Original CV`, so it shows as "Original CV" in the Bullhorn "File Type" column, the same as a consultant upload. This applies to `create_candidate_from_cv`, `attach_cv` and the file-only path of `attach_cv` for a candidate the upload created.

**What is sent.** The CV paths send only real, writable Candidate fields. Unknown keys and read-only system keys are dropped, and a dropped `fields_override` key comes back as a warning. A `title` key is dropped with a warning (Candidate has no title field and the label "Title" is `namePrefix`, the salutation) unless a tenant alias maps it to `occupation`: use `occupation` for job title. `written.fields` lists only what was sent. The parse's own `name` is dropped silently; a `name` Claude sends is replaced with the name computed from `firstName` and `lastName`, with a warning. Work history and education rows are reported as written once they read back. A `skillSet` held as a list in Bullhorn is merged by `attach_cv`, not overwritten.

**Current company.** When the parse has no `companyName`, the CV paths propose the `companyName` of the work history entry with the latest `startDate`. On `attach_cv`, a different existing value is a pending overwrite, like `occupation`, and is written only when `overwrite` names it (or is `["all"]`). If no work history entry has a numeric `startDate` (epoch milliseconds), no company is proposed and a warning says so. On `create_candidate_from_cv`, work history entries that repeat (same `companyName`, `title` and `startDate`) are written once, with a warning giving the counts.

**New candidate:** `create_candidate_from_cv` writes everything in one call (the Candidate, work history, education, `skillSet`, the `primarySkills` links and the CV file) and returns exactly what was written, which Claude reports to the consultant. If any step after the create fails, the response still carries the new `candidate_id` and, when the file did not attach, a `cv_attach_retry` call.

**Existing candidate:** `attach_cv` writes additions straight away: the CV file, work history and education not already on the record, skill names not yet in `skillSet`, skills not yet linked, and fields that are empty on the record. A field that already holds a different value is not changed; it comes back in `pending_overwrites` (a description shows only both lengths). With a consultant present Claude shows each one as current vs proposed value and asks them to accept or reject each separately, then calls `attach_cv` again with the same arguments plus `overwrite=[the accepted fields]` (API names or display labels). Only those are written and repeats nothing; every other pending overwrite is left as it is and returned under `kept`; a name that is not a pending overwrite is ignored with a warning. If they reject all of them, no second call is needed. Unattended callers pass `overwrite=["all"]` on the first call; `"all"` must be the only entry (mixed with field names, nothing is overwritten and a warning says why). The `confirm` parameter was replaced by `overwrite` (CR48). The upload's parse is kept until the 30-minute purge, so the overwrite call works after the first call attached the file. CR43 removed `attach_cv`'s `include_work_history`, `include_education`, `include_skills` and `force_all` parameters.

`create_candidate(fields, work_history=..., education=..., skills=..., primary_skills=...)` writes the same child records for a candidate found without a CV (LinkedIn, `people_search_perplexity`).

**Fallback:** if `curl` cannot reach the server, Claude calls `show_upload_box(upload_id)`, which renders an upload box in the chat (an MCP App, resource `ui://bullhorn/upload-box.html`) when the client supports MCP Apps. The consultant picks the file there and the box shows `received`. The box is never blank: if its handshake fails it shows an error. Showing the box replaces the earlier upload URL, so the old one stops working. `request_file_upload` and `show_upload_box` return `expires_in_seconds`. `request_file_upload` always offers this step, whatever the client advertises (Cowork renders the box without advertising MCP Apps). If no box appears, Claude reports the failure and stops.

**Cowork egress setting:** set network egress to "Package managers only" and add `mcp.thepanel.com` to Additional allowed domains. This was verified sufficient on 2026-09-29.

**Limits and retention:**

- Maximum file size 10 MB (Bullhorn's attachment limit).
- Allowed types: `pdf`, `doc`, `docx`, `rtf`, `odt`, `txt`, `html`, `htm`, `png`, `jpg`, `jpeg`, `msg`, `eml`. Other types are refused at `request_file_upload`.
- Tickets are single use and expire after 15 minutes. The token is stored only as a SHA-256 hash and is bound to the caller's Entra identity.
- The token is blanked in the server's own access log (`/upload/<redacted>`). If the reverse proxy (Caddy) has access logging turned on, it will record the full path, so keep Caddy's access log off for this site or filter `/upload/*` out of it.
- Each user can have at most 10 uploads open (pending or received) at once.
- Files are held in server memory only, never on disk. A file is deleted as soon as it is attached in Bullhorn, otherwise purged 30 minutes after upload. A server restart drops any in-flight uploads.
- The upload route never calls Bullhorn. Only the tools above do.
- The `bullhorn_mcp` logger writes INFO to stderr, so lines such as `MCP App resource read: ui://...` reach the journal.
- CORS is allowed only for `https://*.claudemcpcontent.com` (the MCP App sandbox).

**stdio mode:** the upload tools return `uploads_require_http_mode`. Use `parse_cv_text` or `create_candidate_from_cv(content=...)` with pasted text instead.

CR41 removed the old CR27 upload endpoint, its shared secret, and the base64 file inputs on the CV tools.

---

## Hosted Authentication Model

When running in HTTP mode, the server requires Microsoft Entra authentication and resolves the authenticated caller to a Bullhorn `CorporateUser` by email.

This is used for:

- Protecting the hosted MCP endpoint
- Auto-populating record ownership when supported
- Ensuring per-user identity handling in multi-user deployments

If the authenticated user cannot be mapped to a Bullhorn `CorporateUser`, create operations that rely on implicit ownership will fail with a clear error.

## Environment Variables

| Variable                 | Required  | Description                                                               |
| ------------------------ | --------- | ------------------------------------------------------------------------- |
| `BULLHORN_CLIENT_ID`     | Yes       | Bullhorn OAuth 2.0 client ID                                              |
| `BULLHORN_CLIENT_SECRET` | Yes       | Bullhorn OAuth 2.0 client secret                                          |
| `BULLHORN_USERNAME`      | Yes       | Bullhorn API username                                                     |
| `BULLHORN_PASSWORD`      | Yes       | Bullhorn API password                                                     |
| `BULLHORN_AUTH_URL`      | No        | Auth URL, default `https://auth.bullhornstaffing.com`                     |
| `BULLHORN_LOGIN_URL`     | No        | Login URL, default `https://rest.bullhornstaffing.com`                    |
| `MCP_TRANSPORT`          | No        | Transport mode: `stdio` or `http`, default `stdio`                        |
| `PORT`                   | No        | HTTP listen port when `MCP_TRANSPORT=http`, default `8000`                |
| `HOST`                   | No        | HTTP bind host, default `0.0.0.0` in HTTP mode                            |
| `MCP_BASE_URL`           | HTTP only | Public base URL of the hosted server                                      |
| `ENTRA_TENANT_ID`        | HTTP only | Microsoft Entra tenant ID                                                 |
| `ENTRA_CLIENT_ID`        | HTTP only | Entra app registration client ID                                          |
| `ENTRA_CLIENT_SECRET`    | HTTP only | Entra app registration client secret                                      |
| `PERPLEXITY_API_KEY`     | No        | Perplexity API key, needed only by `people_search_perplexity`             |
| `BULLHORN_MATCH_LOG_DIR` | No        | Directory for the candidate match log, default `~/.local/state/bullhorn-mcp/match-log` |
| `BULLHORN_USAGE_ADMINS`  | No        | Comma-separated emails allowed to call `get_api_usage` and `get_amplify_estimate` over HTTP. Unset means nobody. Not needed for stdio |
| `BULLHORN_USAGE_DB`      | No        | Path of the API usage database, default `~/.local/state/bullhorn-mcp/api-usage.sqlite3` |
| `BULLHORN_AMPLIFY_DB`    | No        | Path of the Amplify activity database, default `~/.local/state/bullhorn-mcp/amplify-activity.sqlite3` |

## Client Configuration

This server works with any MCP-compatible client. Replace `/path/to/bullhorn-mcp-python` with your actual installation path in the examples below.

### Claude Desktop

Add to your Claude Desktop MCP config:

```json
{
  "mcpServers": {
    "bullhorn": {
      "command": "/path/to/bullhorn-mcp-python/.venv/bin/python",
      "args": ["-m", "bullhorn_mcp.server"],
      "cwd": "/path/to/bullhorn-mcp-python"
    }
  }
}
```

### Claude Code

Add the server with the CLI:

```bash
claude mcp add bullhorn \
  -e BULLHORN_CLIENT_ID=your_client_id \
  -e BULLHORN_CLIENT_SECRET=your_client_secret \
  -e BULLHORN_USERNAME=your_username \
  -e BULLHORN_PASSWORD=your_password \
  -- /path/to/bullhorn-mcp-python/.venv/bin/python -m bullhorn_mcp.server
```

### Cursor

Add to your Cursor MCP config:

```json
{
  "mcpServers": {
    "bullhorn": {
      "command": "/path/to/bullhorn-mcp-python/.venv/bin/python",
      "args": ["-m", "bullhorn_mcp.server"],
      "cwd": "/path/to/bullhorn-mcp-python"
    }
  }
}
```

## Example MCP Usage

### List recent companies

```text
list_companies()
```

### Search open job orders

```text
search_entities(entity="JobOrder", query="isOpen:1 AND title:Engineer")
```

### Create a company

```text
create_company({
  "name": "Northwind Analytics",
  "status": "Prospect",
  "phone": "+1 555 0100"
})
```

### Create a contact

```text
create_contact({
  "firstName": "Avery",
  "lastName": "Cole",
  "name": "Avery Cole",
  "email": "avery.cole@northwind.example",
  "occupation": "VP Engineering",
  "clientCorporation": {"id": 12345},
  "owner": "Jordan Patel"
})
```

### Create a job

```text
create_job(
  clientCorporation={"id": 12345},
  clientContact={"id": 67890},
  title="Senior Software Engineer",
  fields={
    "source": "Email",
    "salary": 90000,
    "publicDescription": "Public-facing job description...",
    "sector": "Technology",
    "salary range": "80000-100000",
    "location": "London"
  }
)
```

`clientCorporation`, `clientContact`, and `title` are the only Bullhorn-required fields. Everything else goes in `fields` using API names, metadata labels, or aliases configured in `BULLHORN_JOBORDER_ALIASES`. Use `get_entity_fields("JobOrder")` to discover available field names for your instance.

### Update a company

```text
update_record("ClientCorporation", 12345, {
  "status": "Active Account"
})
```

### Update a job

```text
update_job(12345, {
  "publicDescription": "Updated public-facing job description...",
  "customText12": 0
})
```

`publicDescription` is Bullhorn's published job description field. In this local Bullhorn configuration, `customText12` controls "Publish on website" and defaults to `0`, meaning not published. Existing generic `update_record` remains available for backward compatibility, but JobOrder callers should use `update_job`.

**Start date (CR49).** Pass `startDate` (or "Start Date") as `YYYY-MM-DD`; epoch milliseconds are also accepted. `create_job` sets today's date (Irish time) when none is given, and `update_job` sets today when the value is empty but leaves the date alone when it is not mentioned. Both store the date as midnight America/New_York, the way the Bullhorn UI does, so the UI shows the date that was given.

### Shortlist candidates to a job

Shortlist a single candidate:

```text
shortlist_candidate(job_id=10, candidate_id=20)
```

Shortlist multiple candidates in one call:

```text
shortlist_candidates(job_id=10, candidate_ids=[20, 21, 22])
```

Both tools:
- Auto-stamp **Added By** (`sendingUser`) to the authenticated MCP user.
- Pre-check for an existing `JobSubmission` on the same `(candidate, job)` pair. If one exists, it is returned with `duplicate: true` and no second record is created.
- Accept an optional `fields` dict for additional `JobSubmission` fields (`source`, `comments`, custom fields, etc.).

#### Shortlist Per-instance Configuration

| Env var | Purpose | Default |
|---|---|---|
| `BULLHORN_SHORTLIST_STATUS` | `JobSubmission` status used when shortlisting | `"Shortlisted"` |

The server logs a warning at startup if the configured status is not found in the JobSubmission status picklist for your instance.

```bash
BULLHORN_SHORTLIST_STATUS=Internal Review
```

### Add a note

```text
add_note("JobOrder", 12345, "General Note", "Spoke with the client about hiring plans.")
```

Notes on a job, placement or opportunity are attached to you (the logged-in consultant); pass `person_id` to attach one to a specific person instead. Bullhorn has no company-level note: add it to one of the company's contacts, or set the company's "Company Comments" field with `update_record`.

### Bulk import

```text
bulk_import(
  companies=[{"name": "Northwind Analytics", "status": "Prospect"}],
  contacts=[{
    "firstName": "Avery",
    "lastName": "Cole",
    "company_name": "Northwind Analytics",
    "email": "avery.cole@northwind.example",
    "owner": "Jordan Patel"
  }]
)
```

## Field Resolution

The server supports Bullhorn metadata lookup and can resolve user-facing labels to API field names.

Use:

```text
get_entity_fields("ClientContact")
```

to inspect available fields and labels for an entity.

## Duplicate Detection

The server provides duplicate detection before record creation:

- `find_duplicate_companies` performs fuzzy company-name matching
- `find_duplicate_contacts` checks contacts within a company

`create_contact` also performs duplicate detection unless explicitly forced.

### Candidate duplicate check

`find_duplicate_candidates` scores how likely it is that a person is already in Bullhorn. `create_candidate`, `create_candidate_from_cv`, `parse_cv` and `parse_cv_text` use the same check, so there is one answer everywhere.

Arguments: `first_name`, `last_name`, `email`, `phones`, `linkedin_url`, `current_company`, `work_history`, `education` and `upload_id`. With `upload_id`, the stored CV parse is the profile and any other argument overrides it. At least one usable signal is needed.

**Signals.** Email, phone and LinkedIn are identifiers. Each is guarded: a generic mailbox such as `info@`, an internal address, or an identifier shared by many records counts for less. Names (forename and surname, with common Irish equivalents and typos) and employers add evidence. Education is a tiebreaker only. A missing value is never evidence against a match. A value that is present and different is.

**Percentage and bands.** Each match gets a percentage and a list of reasons. High is 98 or more, low is under 20, and uncertain is anything between. Claude shows the consultant who matched, the percentage and the reasons. Responses give percentages only; the raw `points` are not returned (the server match log keeps them). A reason is singular when the count is 1.

**Placeholder employers.** Entries such as "career break", "self employed", "freelance", "contractor" or "confidential" are never searched or scored as a shared employer. The records keep them as parsed. The list is `placeholder_employers` in `src/bullhorn_mcp/match_config.json` (version "2"), matched after the employer name is normalised.

**What stops a create.**

| Result | What happens |
| ------ | ------------ |
| High, or a guaranteed identifier match | The create stops with `duplicate_found`. Use `attach_cv` or `update_record` on the existing record instead. |
| Uncertain | The create stops with `possible_duplicates`, listing the candidates for the consultant to judge. |
| Low | The create goes ahead. |
| `force=True` | The check is skipped. |

Soft-deleted records that match are flagged in `deleted_matches` but never scored.

**`match_check_id` and outcomes.** Every check returns a `match_check_id`. Pass it to `create_candidate`, `create_candidate_from_cv` or `attach_cv` and the outcome is logged under it: `created_new`, `created_with_force` (only when `force=True` is passed together with a `match_check_id`) or `attached_to` the candidate id. The outcome is logged under the passed id as well as the fresh check's id. A successful create carries `passed_match_check_id` (the id you passed) and `duplicate_check` (the fresh check, with its own `match_check_id`); a stop response's `match_check_id` is the fresh check's id; `create_candidate` returns `duplicate_check` on every create (null with `force=True`). `attach_cv` runs no check of its own.

**Tuning.** All weights and band limits live in the versioned `src/bullhorn_mcp/match_config.json`. A change to it is a reviewed change and bumps the version.

**Match log.** Each check and outcome is appended to a daily file, `match-YYYY-MM-DD.jsonl`, in `BULLHORN_MATCH_LOG_DIR` (default `~/.local/state/bullhorn-mcp/match-log`). Files older than 30 days are deleted. Identifiers and names are SHA-256 hashed, and no CV contents are written. A logging failure never breaks a tool call.

**API usage log.** Bullhorn may charge for API access, so the server counts every HTTP request it sends to Bullhorn: REST calls, the resend after a 401, and auth and login calls. Counts are kept per hour, user email, tool, endpoint family and status, in a SQLite file (`BULLHORN_USAGE_DB`). They are kept indefinitely and there is no backup.

- **Only the running server is counted.** Recording is switched on when the server starts (`main()`). A script or Python snippet that uses `BullhornClient` directly records nothing and creates no file, and neither do other integrations on the same API user.
- **What is stored.** User emails are stored in clear, so the file is created readable by its owner only (mode 0600). No record IDs, query strings or credentials are stored. A path segment after the first is stored as written only if it has the shape of a Bullhorn name (letters, digits, underscores) and Bullhorn has accepted it, that is, it was in a request that got a 2xx answer since the server started. Anything else is stored as `{other}`: an email address or a phrase a caller put in an entity name, a made-up name, a word in place of an ID. A caller's word that equals a name Bullhorn has already accepted is stored as written. Paths that are fixed text in the code (`oauth/...`, `login`, `resume/...`, `settings/...`) are stored as written. The rule does not read Bullhorn's error message; it assumes Bullhorn never answers 2xx to a path with a made-up name. The cost: a failed request is stored with `{other}` in place of any name that has not yet been in a successful request since the server started (for example `search/{other}`); startup normally reads the main entities' field lists, and when it does their names are accepted from the start.
- **Recording never holds up a tool.** Each count is added in memory and written at once, by the request's own thread or by the thread that is writing at that moment. A request thread never waits for a lock and makes at most two short writes. A count stays in memory, and is written with a later request, before a report, or when the server stops, if the database is locked or failing, or if it arrived during another thread's last write. A report shows `not_yet_saved` (requests in its date range still held) or `not_counted` (requests dropped because too many were held) only when either is above zero. Counts held in memory are lost if the process is killed.
- **Who can read it.** The `get_api_usage` tool reads the log. Over HTTP the caller's Entra `email` claim (or `preferred_username`) must be in `BULLHORN_USAGE_ADMINS`. These claims are set by the Entra tenant's administrators, so anyone who can change a user's email in the tenant can make that user an admin of this report. The report shows request counts and staff emails only.

This log is separate from the match log.

**Amplify estimate.** `get_amplify_estimate` answers a different question from the API usage log: how many Bullhorn Amplify activities would our usage equal if we used Amplify instead? It has its own SQLite file (`BULLHORN_AMPLIFY_DB`) and never reads the API usage log. Like `get_api_usage`, it is admin only (`BULLHORN_USAGE_ADMINS` over HTTP). The mapping:

- **Chat:** 2 per signed-in user per day with at least one successful tool call.
- **Enrich Standard:** fields written by `update_job` and `update_record`, divided by 5,000.
- **Match:** 1 per job per day on which a shortlist created a new JobSubmission.
- **Transcribe:** 1 per started 30 minutes of a Teams meeting in the Bullhorn calendar with a candidate or contact linked (0 under 5 minutes). Meetings with Dax in the subject (lunch invites) are left out (`transcribe_dax_excluded` shows how many), and one person's overlapping meetings count once.
- **Present:** 2 per Sendout.

Chat, Enrich Standard and Match are counted only from `mcp_tracking_started`, when the server first recorded them. Transcribe and Present are read from Bullhorn for any period. Grouped by user, a meeting or Sendout with no user shows as `(unknown)`, a user with no email in Bullhorn as `user:<id>`, and Enrich Standard or Match from local (stdio) use as `(none)`.

**Calibration.** `scripts/calibrate_match.py` is read-only. It prints aggregate counts only (population size, how many records hold a generic mailbox, common surname and employer totals) and no records. The totals feed the `u` values in `match_config.json`.

This is intended to reduce accidental duplicate CRM records during AI-assisted and bulk-import workflows.

## Testing

Run the full test suite:

```bash
.venv/bin/pytest
```

Run a single test file:

```bash
.venv/bin/pytest tests/test_auth.py
```

Run a single test:

```bash
.venv/bin/pytest tests/test_auth.py::TestBullhornAuth::test_full_auth_flow
```

## Project Layout

```text
src/bullhorn_mcp/
  auth.py       Bullhorn OAuth flow and REST login
  bulk.py       Bulk import orchestration
  call_context.py  Current tool and user for the usage logs
  client.py     Bullhorn REST API wrapper
  config.py     Environment-based configuration
  duplicate_retrieval.py  Candidate pool lookup for the duplicate check
  duplicates.py Candidate match scoring (weights in match_config.json)
  fuzzy.py      Duplicate matching helpers
  identity.py   Authenticated-user to CorporateUser resolution
  match_log.py  Daily match log for the duplicate check
  metadata.py   Field metadata and label resolution
  perplexity.py Perplexity people-search client (external, isolated from Bullhorn)
  server.py     MCP server entry point and tool definitions
  usage_log.py  Bullhorn API call usage log (hourly counters in SQLite)

tests/
  test_auth.py
  test_bulk.py
  test_client.py
  test_config.py
  test_fuzzy.py
  test_identity.py
  test_metadata.py
  test_perplexity.py
  test_server.py
```

## Design Notes

- Bullhorn authentication is non-standard and requires an auth-code step, token exchange, and a REST login to obtain `BhRestToken`
- The client automatically refreshes sessions and retries once on `401`
- Metadata is cached within a session
- Hosted identity resolution is cached per authenticated user
- `ClientContact.title` is intentionally stripped from write payloads to avoid confusion with `occupation`
- A `title` key on a Candidate write (`create_candidate`, `update_record`, tenant defaults, and `fields_override` on the CV paths) is dropped with a warning, because the label "Title" resolves to `namePrefix` (the salutation), unless a tenant alias maps `title` to `occupation`. In `attach_cv`, `title` in `overwrite` or `fields_to_update` never selects `namePrefix`. Use `occupation` for job title and `namePrefix` for salutation

## Limitations

- No delete or merge support
- No company reassignment for contacts
- No Bullhorn bulk-create endpoint exists, so bulk import is processed one record at a time
- Bullhorn metadata is not always reliable for required-field enforcement

## License

See [LICENSE](LICENSE).
