# Implementation Plan: Bullhorn MCP Record Management Expansion

## PRD Validation Notes

**Current baseline:** All sprints through Sprint 37B (CR39 apostrophe escaping) are implemented, tested, and tagged. **Sprint 37 (CR36 housekeeping) is COMPLETE, reviewed, and tagged v0.0.48 at 719 tests passing** (2026-09-23). **Sprint 37B (CR39 apostrophe escaping) is COMPLETE, reviewed (1 clean cycle), and tagged v0.0.49 at 720 tests passing** (2026-09-23). **Sprint 38 (CR38 `people_search_perplexity`) is COMPLETE, reviewed, and tagged v0.0.50 at 743 tests passing** (2026-09-23). Sprint 36 (CR37) is COMPLETE: `note_action` on the three list tools, the `/search/Note` empty-route probe, and three enrichment field-selection fixes. 39 MCP tools are present in `server.py` (CR38 added `people_search_perplexity`; CR37 added parameters, not tools). **Sprint 39 (CR40 add_note personReference and company notes) is COMPLETE, reviewed (2 cycles), and tagged v0.0.51 at 762 tests passing** (2026-09-23). **Sprint 40 (CR41 CV upload tickets) is COMPLETE, reviewed (3 cycles), and tagged v0.0.52 at 838 tests passing** (2026-09-29), deployed 2026-09-29; T40.8 live acceptance found CV parsing broken since CR19 and is blocked on CR42. **Sprint 40B (CR42 resume parser parameters) is COMPLETE, reviewed (2 cycles; owner asked for minors fixed too), and tagged v0.0.53 at 843 tests passing** (2026-09-29). T40B.3 live smoke check passed. v0.0.53 is deployed; the T40B.4 (T40.8) re-run created test Candidate 173063 and then crashed on skills, which led to CR43. **Sprint 41 (CR43) is COMPLETE, reviewed (3 cycles; owner asked for minors fixed too), and tagged v0.0.54 at 931 tests passing** (2026-10-02), not deployed (only v0.0.56 is deployed). **Sprint 42 (CR44 part 1, pure scorer) is COMPLETE, reviewed (2 cycles; owner asked for minors fixed too), and tagged v0.0.55 at 1,198 tests passing** (2026-10-02), not deployed. **Sprint 42B (CR44 part 2) is REVIEWED (3 cycles) and tagged v0.0.56 at 1,294 tests (2026-10-06)**, deployed 2026-10-06; its acceptance test failed on the CV write path, which became CR46. **Sprint 42C (CR47 list_tearsheets) is COMPLETE, reviewed (2 cycles), tagged v0.0.57 at 1,306 tests and deployed** (2026-11-11). **Sprint 43 (CR46 acceptance fixes, plus CR48) is COMPLETE, reviewed (5 cycles), tagged v0.0.58 at 1,417 tests, deployed, T43.15 passed** (2026-11-13). 42 MCP tools. **Sprint 44 (CR45 generic file upload and `attach_file`, plus carried fixes F1 to F10) is COMPLETE, reviewed (3 cycles; owner asked for all minors fixed), and tagged v0.0.59 at 1,546 tests passing** (2026-11-20), deployed 2026-11-20, **T44.8 passed** (2026-11-20). 43 tools. CR49 (Sprint 45, v0.0.60) and CR50 (Sprint 46, v0.0.61) are APPROVED and **PLANNED** (replan 2026-11-20). **Sprint 45 (CR49) is COMPLETE, reviewed (3 cycles; owner asked for all minors fixed), and tagged v0.0.60 at 1,628 tests passing** (2026-11-24), deployed 2026-11-25 (one transient REST login 307 right after the restart, then fine); tool count unchanged at 43. T45.6 live check PASSED 2026-11-25. **Sprint 46 (CR50) is COMPLETE, reviewed (3 cycles; owner asked for all minors fixed), and tagged v0.0.61 at 1,705 tests passing** (pushed 2026-11-25), deployed 2026-12-08; 44 tools. **T46.9 PASSED 2026-12-08** (owner accepted). **Sprint 47 (CR51 API usage log, `get_api_usage`) is COMPLETE, reviewed (6 cycles; stopped at the safety valve after cycle 5, owner resumed it for one more cycle, cycle 6 minors logged only), and tagged v0.0.62 at 1,943 tests passing** (2026-12-09), not deployed; 45 tools. **Sprint 48 (CR52 Amplify estimate, `get_amplify_estimate`) is COMPLETE, reviewed (4 cycles; owner asked for all minors fixed), and tagged v0.0.63 at 2,070 tests passing** (2026-12-09), not deployed; the T48.5 live check ran 2026-12-09: every live read verified, one open item (T48.5-O1, same-slot Teams meetings counted once per row) for the owner to decide before deploy; 46 tools. **CR53 (`search_notes` filter and generic-tool entity name checks) and CR54 (Transcribe estimate: Dax lunch invites left out, overlapping meetings joined) are APPROVED (2026-12-09) and PLANNED as one Sprint 49, v0.0.64** (replan 2026-12-09). The owner decided T48.5-O1 with CR54, so the deploy of v0.0.62 and v0.0.63 now waits for v0.0.64 and its live check (T49.9). **Sprint 49 (CR53 and CR54) is COMPLETE, reviewed (3 cycles; owner asked for all minors fixed), and tagged v0.0.64 at 2,198 tests passing** (2026-12-09), not deployed; a post-tag follow-up (three ported review minors; reviewed 3 cycles, all minors fixed) brings it to 2,223 tests passing and is tagged v0.0.65 (2026-12-09), not deployed; the T49.9 read-only live check passed 2026-12-09 and closed T48.5-O1, so the deploy of v0.0.62 to v0.0.64 now waits only on the owner. 46 tools.

**Replan validation (2026-12-09, post-CR52; CR53 and CR54):** Re-reconciled PRD, user stories, CRs, and source code. **2,070 tests passing, tagged v0.0.63** (`.venv/bin/pytest -q`: 2070 passed, 2026-12-09; v0.0.62 and v0.0.63 not deployed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR53** (`search_notes` record ID check, generic-tool entity name check, `update_record` wording) and **CR54** (Transcribe estimate: Dax lunch invites left out, overlapping meetings joined) are planned together as **Sprint 49** (v0.0.64), one sprint, one build commit (owner, 2026-12-09). The two share no code or test file, so the tasks split into two parallel groups (Sprint 49 P1). Code search confirms nothing in either CR is implemented (see Sprint 49 Current state).
- **Owner decisions recorded before the replan (2026-12-09):** CR53 Questions 1 to 3 answered on the recommendation ("agree with all three"): `entity_filter={}` is no filter; `update_record` stays open to any entity type and its description gains "For JobOrder, use update_job." (CR53 NFR-8 figures updated: plus 53 characters in all, plus 22 on `update_record`); US-12 reworded. The owner was told the NFR-3 sentence says "at most 100 characters" (draft said 40) and raised no objection. CR53.md updated (decisions 6 to 9, Questions "None.", test E gains one test, 96 new). CR54 needed nothing more (all recommendations approved).
- **PRD amendments applied at this replan, word for word from the CRs:** FR-6 first sentence and FR-20 first sentence (any entity type, CR53); FR-16 Amendment 2 (new section after FR-16 Amendment); a new last NFR-3 bullet (request-path arguments checked); US-12 reworded; US-59 (new, after US-47); FR-26 Amendment (CR54) as a sub-bullet under the Transcribe bullet; two sentences added to the US-58 acceptance. Every "before" sentence in the CRs matched PRD.md exactly.
- Coverage: 35 FRs/NFRs (FR-1 to FR-26, NFR-1 to NFR-9) plus amendments, 61 user stories (US-1 to US-59, plus US-7A and US-15A). FR-16 Amendment 2 maps to US-59; the FR-6 / FR-20 wording to US-12 (reworded) and US-39; the FR-26 Amendment to the US-58 acceptance addition. The new NFR-3 bullet maps to US-59 for record ids; its entity name half (the four generic tools) has no user story and is covered by verification (Sprint 49 T49.2 tests), the same way earlier NFR lines were (NFR-8 in Sprints 47 and 48). No user story without a requirement; no discrepancies.
- CR claims re-checked against v0.0.63 code: `search_notes` reads `entity_filter` with `.get("type")` / `.get("id")` inside its `try` and calls `client.get_association(filter_type, filter_id, _note_association(filter_type), fields=..., count=500)`; `update_record`'s summary and `entity` entry are as CR53 quotes them (rendered description 83 characters, offline `list_tools()`); `query_entities` refuses `entity == "Note"` before `get_client()`; the Transcribe reader, `_is_teams`, the UUID dedupe, `_blocks` and `NOTES` are as CR54 describes; the existing tests each CR names are the ones that change. No mismatch found. No new live check was needed: both CRs carry read-only live evidence from 2026-12-09.
- Leftovers: the only unticked non-owner item in Sprints 47 and 48 was the T48.5 Verification line; CR54 closed T48.5-O1 and T49.9 passed 2026-12-09, so it is now ticked. The "After deploy (owner)" steps of T47.6 and T48.5 stay the owner's. Older unticked boxes (T40.8, T40B.4, T42B.8, the Sprint 42B escape-helper check, the Sprint 45 tzdata deploy step) predate the 2026-12-08 replan, which carried none; still none carried. Sprint 48's owner-open items (D3, D4, D6, D9, cycle 1 m1) stay with the owner, not tasks. m12 stays open, not a task. CR35 still reserved and unspecced. `bha-expired-list-ids.md` still has no PRD requirement.

**Replan validation (2026-12-08, post-CR50; CR51 and CR52):** Re-reconciled PRD, user stories, CRs, and source code. **1,705 tests passing, tagged v0.0.61** (`.venv/bin/pytest -q`: 1705 passed; deployed 2026-12-08, T46.9 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR51** (Bullhorn API call usage log, `get_api_usage`) is planned as **Sprint 47** (v0.0.62) and **CR52** (Amplify-equivalent activity estimate, `get_amplify_estimate`) as **Sprint 48** (v0.0.63). The owner approved both on 2026-12-08 and asked for them to be planned together. Their PRD amendments (FR-25, FR-26, US-57, US-58, and an NFR-8 line) were applied before the replan (uncommitted until this replan's commit). Code search confirms nothing in either CR is implemented (see each sprint's Current state).
- **The logs stay separate (owner, 2026-12-08).** CR51 counts API calls for a possible Bullhorn API charge. CR52 estimates what our usage would cost in Amplify activities. They share only an attribution module (tool name, user), the middleware hook and the admin gate, never data (Sprint 47 P1, Sprint 48 P1).
- Coverage: 35 FRs/NFRs (FR-1 to FR-26, NFR-1 to NFR-9) plus amendments, 60 user stories (US-1 to US-58, plus US-7A and US-15A). FR-25 maps to US-57 and FR-26 to US-58; the NFR-8 line to both sprints' P11/verification. No user stories without a requirement; no discrepancies.
- Read-only live checks (2026-12-08):
  - **Appointment, Outlook sync:** a parent row with the candidate/contact references, plus child copies per attendee sharing `appointmentUUID`.
  - **Appointment, query syntax:** `parentAppointment IS NULL` in `/query` returns 0 rows, so Transcribe filters on references and deduplicates by UUID (Sprint 48 P5).
  - **Volumes, last 30 days:** 135 Teams meetings with a candidate or contact; 180 Sendouts.
  - **CorporateUser:** `/query/CorporateUser` returns `email`.
- FastMCP 3.2.4 checks (scratchpad, not committed): middleware contextvars reach sync tools; a plain `ThreadPoolExecutor` loses them (`duplicate_retrieval.py` needs per-task `copy_context`, Sprint 47 P1). Over real localhost HTTP with a bearer token, the token's email is visible in middleware, the tool and `copy_context` workers (Sprint 47 P2).
- **Decided at replan, after owner approval (reported to the owner):** an already-shortlisted candidate (a duplicate) does not count as a Match (Sprint 48 P4), and one `get_amplify_estimate` request covers at most 366 days (P9). Recurring Teams meetings are stored one row per occurrence (no recurrence fields set), so no change was needed.
- Leftovers: none carried (Sprint 43's logged cycle 5 minors were done in Sprint 44 T44.13). m12 stays open, not a task. CR35 still reserved and unspecced. `bha-expired-list-ids.md` still has no PRD requirement.

**Replan validation (2026-11-20, post-CR45; CR49 and CR50):** Re-reconciled PRD, user stories, CRs, and source code. **1,546 tests passing, tagged v0.0.59** (`.venv/bin/pytest -q`: 1546 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR49** (job start date) is planned as **Sprint 45** (v0.0.60) and **CR50** (upload follow-ups) as **Sprint 46** (v0.0.61), one sprint each (CR50 Q6). Both PRD amendments were applied and pushed before the replan (5c964d5). Code search confirms nothing in either CR is implemented (see each sprint's Current state).
- Coverage: 33 FRs/NFRs (FR-1 to FR-24, NFR-1 to NFR-9) plus 7 amendments, 58 user stories (US-1 to US-56, plus US-7A and US-15A). FR-13 Amendment maps to US-55 (and the US-25 acceptance line); the two CR50 FR-24 bullets to US-56; CR50 F1 and F7 to the FR-15 Amendment / US-48, US-49; F3 to F6 to FR-24 / US-53, US-54. No user stories without a requirement.
- **Discrepancy (resolved with the owner):** US-56 said `get_company` "returns every file", but Bullhorn returns only the first 5 rows of `fileAttachments` unless the field asks for more (`fileAttachments[50](...)`; checked live on company 10666: 5 of 23). The owner chose to reword the acceptance to "every file a read returns", with no row-limit change. PRD.md US-56 and CR50.md updated. CR50's "23 files capped" corrected to 15 (15 of 23 descriptions are over 500 characters).
- Read-only live checks (2026-11-20): `resolve_fields` passes the `Start Date` value through untouched; all six file entities use `fileAttachments` (Candidate also `parsedResumeFile`); `/entityFiles` description lengths equal the record's `fileAttachments` lengths; `/query/*FileAttachment` returns `description` at top level, so the cap also covers `query_entities` file rows (Sprint 46 P2).
- Found in code: `create_job`'s outer `except ValueError` maps to `owner_not_found` and `update_job` has no `ValueError` handler, so the CR49 helper's errors are caught locally (Sprint 45 P1).
- Sprint 44 leftover m12 (the build's `tests/test_client.py` diff was never independently reviewed) stays open; not a task. CR35 still reserved and unspecced. `bha-expired-list-ids.md` still has no PRD requirement.

**Replan validation (2026-11-13, post-CR46; CR45):** Re-reconciled PRD, user stories, CRs, and source code. **1,417 tests passing, tagged v0.0.58** (`.venv/bin/pytest -q`: 1417 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR45** (generic file upload, `attach_file`, owner-APPROVED 2026-11-11) plus the Sprint 43 carried fixes F1 to F10 are planned as **Sprint 44** (v0.0.59). The CR45 PRD amendment (FR-24, NFR-9 Amendment, US-53, US-54) was applied and pushed before the replan (6b13896). Code search confirms nothing in CR45 or F1 to F10 is implemented (see Sprint 44 Current state).
- Coverage: 33 FRs/NFRs (FR-1 to FR-24, NFR-1 to NFR-9) plus amendments, 56 user stories (US-1 to US-54, plus US-7A and US-15A). FR-24 maps to US-53 and US-54; the NFR-9 Amendment to US-53/US-54 acceptance. F1, F3, F4 trace to FR-23 / US-52; F2 to the FR-15 Amendment / US-48; F6 to F9 to FR-15 Amendment 2 and FR-20 (title rule); F10 has no exact requirement (NFR-3 covers API error messages, not journal logging): recorded as an owner-approved operational fix; F5 to NFR-6 (acceptance script). No user stories without a requirement.
- **Discrepancy 1 (resolved with the owner):** the FR-15 Amendment, US-48 and US-49 still named `request_cv_upload`, `get_cv_upload` and `show_cv_upload_box`, which CR45 D1 renames. Reworded at the replan, docs only, each noting its pre-CR45 name (CR45 R1).
- **Discrepancy 2 (resolved with the owner):** A1 replaces the ticket's `candidate_id` hint with `entity` / `entity_id`, a second breaking change. Confirmed, with `get_file_upload` showing `attached_entity` / `attached_entity_id` (covers F2), no alias (CR45 R2).
- **Sizing (owner decision):** CR45 plus F1 to F10 is likely over one ~100k sprint. The owner chose one sprint and one release (v0.0.59), with CR45 tasks first so an overrun carries only F fixes forward (CR45 R3).
- **Live acceptance (owner decision):** no approved test Placement or Opportunity exists; the owner approved Claude creating one of each with an inline script at T44.8 (CR45 R4).
- Read-only live checks: a soft-deleted Candidate (173779) still returns 200 on `/entityFiles`, so `attach_file` needs its own isDeleted gate (P1). Placement has no `isDeleted`. `/settings/fileTypeList,clientCorporationFileTypeList` and the three unprobed FileAttachment `/meta` shapes match CR45's evidence. Written back to CR45.md.
- Found drift (planned as docs in T44.15, owner-approved 2026-11-13, as are P5 and the F5/F10 traces): US-31 acceptance still says `attach_cv` writes "on second call with `force_all=true` or `fields_to_update`"; `force_all` went in CR43 D8 and `confirm` in CR48.
- Sprint 43 leftovers closed: the `points` and Lucene-escape reviewer checks verified by code search (every response goes through `_public_check`; every Lucene value through `_lucene_phrase` / `_lucene_term`); the local commit box ticked (5acdf53).
- CR35 still reserved and unspecced. `bha-expired-list-ids.md` still has no PRD requirement.

**Replan validation (2026-11-11, post-CR47; CR46):** Re-reconciled PRD, user stories, CRs, and source code. **1,306 tests passing, tagged v0.0.57** (`.venv/bin/pytest -q`: 1306 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR46** (v0.0.56 acceptance fixes, owner-APPROVED 2026-10-06) is planned as **Sprint 43** (v0.0.58; CR47 took v0.0.57 on 2026-10-30). Its only PRD amendment (the FR-15 Amendment 2 `Original CV` bullet) is already applied. Code search confirms nothing is implemented (see Sprint 43 Current state). T43.0 to T43.2 were done before the replan.
- Coverage: 32 FRs/NFRs (FR-1 to FR-23, NFR-1 to NFR-9) plus amendments, 54 user stories (US-1 to US-52, plus US-7A and US-15A). Every CR46 item traces to FR-15 Amendment 2, the FR-15 Amendment or FR-23 (US-49 to US-52); the acceptance wording agrees with Q4 (percentages only), B5, D1 and Q5. No user stories without a requirement.
- **Discrepancy 1 (resolved with the owner, advisor recommendation):** CR46 B1 filtered on `/meta` `readOnly`, but a live `/meta/Candidate` read found it on 229 of 276 fields, including `skillSet` (which the MCP writes successfully), `middleName`, `gender`, `dateOfBirth`. Decided: drop keys not in `/meta` and keys that are `readOnly` with `dataSpecialization == "SYSTEM"`; the only overlap with MCP-injected fields is `name`, which is recomputed after the filter. Written back to CR46.md (B1 refinement).
- **Discrepancy 2 (resolved with the owner, advisor recommendation):** Bullhorn returns `Candidate.skillSet` as a JSON list on every record sampled, but the CR43 skills helpers handle only a string, so `attach_cv` would overwrite a candidate's existing skills (never seen live because `attach_cv` always failed first on B1). Added to Sprint 43 as **B8** (CR46.md updated). No live data repair needed. (An earlier replan reading that the stored value was a Python list repr was a printing artefact and is withdrawn.)
- CR46.md renumbered (v0.0.58, baseline 1,306, `COWORK_TEST_v0.0.58.md`). Sprint 42B's T42B.8 is replaced by the Sprint 43 retest (T43.15); its open Lucene-escape reviewer check is carried into the Sprint 43 checklist.
- **CR45** (generic upload, `attach_file`) is owner-APPROVED (2026-11-11) with FR-24, the NFR-9 Amendment, US-53 and US-54, which are **not yet applied to PRD.md**. Per CR45's own lifecycle they are applied, and Sprint 44 planned, at the replan after CR46 is deployed and retested. Only a pointer is recorded here.
- Not planned: the Sprint 42C learning that `query_entities` truncates over 500 on `/query`; `_attach_cv` swallowing child-row query errors (flagged for the reviewer).
- **Discrepancy 3 (resolved with the owner, advisor finding):** `metadata.get_fields` drops `/meta` `maxLength`, so `_truncate_against_meta` has never clipped in production (only test mocks supply `maxLength`). Added to Sprint 43 as **B9** (T43.3; CR46.md updated).
- CR35 still reserved and unspecced. `bha-expired-list-ids.md` still has no PRD requirement.

**Replan validation (2026-10-02, post-CR42; CR43 and CR44):** Re-reconciled PRD, user stories, CRs, and source code. **843 tests passing, tagged v0.0.53** (`.venv/bin/pytest -q`: 843 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR43** (reviewed CV flow) is planned as **Sprint 41** (v0.0.54) and **CR44** (weighted duplicate match check) as **Sprints 42 and 42B** (v0.0.55, v0.0.56). Both were owner-APPROVED 2026-10-02, with PRD amendments already applied (uncommitted at replan): FR-15 Amendment 2, FR-23, US-50, US-51, US-52, and the §1 scope line. Code search confirms nothing is implemented (see each sprint's Current state).
- **Discrepancy 1 (resolved with the owner):** CR43 kept `attach_cv`'s `include_work_history` / `include_education` / `include_skills` flags (default False), which contradicts D4 ("additions apply straight away"). The owner chose to remove them and `force_all`. An omitted list uses the parse, an empty list adds nothing, and `fields_to_update` only limits the fields considered. Written back as CR43 D8.
- **Discrepancy 2 (resolved with the owner):** FR-23 requires each check to be logged "with its outcome", but CR44 never decided how outcomes get in (critique 12 open), or what `attach_cv` does with the check. Decided: every check returns a `match_check_id`; the three write tools accept it and log the outcome automatically; `attach_cv` runs no check of its own; no new tool. Written back as CR43 D9 and CR44 D12.
- **Discrepancy 3 (resolved with the owner):** FR-23's versioned-config and log bullets had no user story. US-52 gained one acceptance sentence (CR44 D13; PRD.md and CR44.md updated).
- **Sizing (resolved with the owner):** CR44 is well over one ~100k-token sprint, so it is split. Sprint 42 is the pure scorer and config, not wired in. Sprint 42B is retrieval, wiring, policy, log and calibration. This amends CR44 D11. One deploy after 42B; v0.0.54 and v0.0.55 are never deployed.
- Carried over: Sprint 40 T40.8 / Sprint 40B T40B.4 live acceptance. The 2026-09-29 re-run on v0.0.53 created test Candidate 173063, then crashed on skills (the CR43 motivation). It is re-run after the v0.0.56 deploy as **T42B.8**.
- Read-only live check at replan: `CandidateWorkHistory` and `CandidateEducation` both have `isDeleted`, so `client.query` already filters soft-deleted child rows (CR44 D2). `Candidate.primarySkills` is TO_MANY; `companyURL`, `email2`, `email3` are 100-char strings, and phone fields are 50.
- Found during planning: the current candidate duplicate search interpolates names and email into quoted Lucene phrases unescaped (`server.py:93-111`, `:2299-2316`), and `src/` has no Lucene escape helper. It is fixed by the new retrieval module (T42B.1), not patched separately.
- Tool count unchanged at 42 across all three sprints. `bha-expired-list-ids.md` (untracked data note) still has no PRD requirement; nothing planned. CR35 still reserved and unspecced. CR45 (generic upload) follows after the deploy (owner asked to be reminded).

**Replan validation (2026-09-29, post-CR41):** Re-reconciled PRD, user stories, CRs, and source code. **838 tests passing, tagged v0.0.52** (`.venv/bin/pytest -q`: 838 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **New CR42** (fix Bullhorn resume parser parameters, owner-APPROVED 2026-09-29, HTML description chosen, A1 to A4 accepted) is planned as patch **Sprint 40B** (target v0.0.53). Its PRD amendments were applied before the build (committed in 58fbf1d): one new FR-15 sentence and one US-31 acceptance clause. Code search confirms nothing is implemented: `client.py:215` still sends `populateDescription: "true"`, and `client.py:230-231` still puts `format` in the JSON body with no query params. See Sprint 40B Current state.
- Coverage: the new FR-15 sentence maps to US-31 (the new clause covers the uploaded-file HTML description; the "every CV path parses" clause is covered by US-31's existing acceptance for `parse_cv`, `create_candidate_from_cv` and `attach_cv`). Not a discrepancy, recorded for the reviewer: the applied FR-15 sentence is broader than CR42 change 3's draft wording, because it also states the text-mode rule (assumption A1). The PRD text is the owner-approved one; CR42.md's draft sentence is superseded by it.
- Not a discrepancy: US-31 does not name `parse_cv_text`, but FR-15 does, and that gap predates CR42. Nothing planned.
- Carried over: Sprint 40 T40.8 (live acceptance, parts 2-4) resumes after the v0.0.53 deploy (CR42 A3). It is the last Sprint 40B task, not a new Sprint 40 build.
- `bha-expired-list-ids.md` (untracked data note) still has no PRD requirement; nothing planned. CR35 still reserved and unspecced.

**Replan validation (2026-09-29, post-CR40):** Re-reconciled PRD, user stories, CRs, and source code. **762 tests passing, tagged v0.0.51** (`.venv/bin/pytest -q`: 762 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **New CR41** (CV file intake via upload tickets, owner-APPROVED 2026-09-29) is planned as **Sprint 40** (target v0.0.52). PRD amended at replan: FR-15 `parse_cv` sentence reworded, new **FR-15 Amendment** (CV File Intake Without Base64), new **NFR-9** (Upload Ticket Security and File Retention), US-31 acceptance reworded, new **US-48** and **US-49**, and the §1 overview scope line. Code search confirms nothing is implemented (see Sprint 40 Current state).
- Coverage: 22 FRs plus amendments, 9 NFRs, 51 user stories (US-1 to US-49, plus US-7A and US-15A). US-48 and US-49 map to the FR-15 Amendment and NFR-9. No user stories without a requirement. US-49 is conditional on T40.1 showing Cowork renders MCP Apps; if it does not, US-49 goes back to the owner rather than being silently dropped.
- Withdrawn: CR27's `POST /upload-cv` and `UPLOAD_SECRET` (never worked in production). The CR27 section below stays as history.
- Not a discrepancy, recorded for the reviewer: the owner's instruction that there is no paste-text fallback refers to the existing candidate-from-CV flow; how these tools interact is an explicit follow-up CR, not part of Sprint 40.
- Header baseline refreshed (it still said Sprint 39 was awaiting review). `bha-expired-list-ids.md` (untracked data note) still has no PRD requirement; nothing planned. CR35 still reserved and unspecced.

**Replan validation (2026-09-23, post-CR38):** Re-reconciled PRD, user stories, CRs, and source code. **743 tests passing, tagged v0.0.50** (`.venv/bin/pytest -q`: 743 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **CR40** (add_note personReference, owner-APPROVED 2026-09-23) is planned as **Sprint 39** (target v0.0.51). Its PRD amendments were already applied: FR-7 Amendment 2, FR-16 Amendment, US-46 and US-47. Code search confirms nothing is implemented: `client.py:491` `_ENTITY_FIELD` still omits `personReference` for non-person targets and sends `clientCorporation` and the `jobOrder` TO_ONE, and `server.py` `add_note` has no `person_id`.
- **Discrepancy 1 (resolved with the owner):** the `search_notes` entity_filter path (`server.py:3368`) makes the same `notes` association call as `get_notes_for_entity`, so it also 500s on ClientCorporation. The FR-16 Amendment only covered `get_notes_for_entity`. The owner chose to fix both, so the FR-16 Amendment gained one sentence and US-47 one acceptance clause. CR40.md was updated to match.
- **Discrepancy 2 (resolved with the owner):** the existing FR-7 Amendment said `add_note` "accepts a `commenting_person_id` parameter". The tool never did; it stamps the resolved caller. The sentence was reworded (docs only). CR40's new `person_id` (whose timeline) is a different field from `commentingPerson` (author).
- Read-only live checks: `clientContactNotes` on company 10666 works with the default note fields, but returns **no `total`**. The ClientContact-by-company query works. JobOrder 51437's owner is 142235.
- Coverage: 22 FRs and 49 user stories (US-1 to US-47, plus US-7A and US-15A). No user stories without a requirement. `bha-expired-list-ids.md` (untracked data note) still has no PRD requirement, and nothing is planned for it. CR35 is still reserved and unspecced.

**Replan validation (2026-09-23, post-CR36):** Re-reconciled PRD, user stories, CRs, and source code. **719 tests passing, tagged v0.0.48** (`.venv/bin/pytest -q`: 719 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **New CR39** (escape apostrophes in CorporateUser lookups, owner-APPROVED 2026-09-23, assumptions A1 to A3 confirmed). It follows up Sprint 37 review minor m3. The PRD is already amended: FR-2 and FR-12 each gained an apostrophe sentence marked "Planned (CR39)". The existing user stories cover the behaviour: **US-4** (owner by consultant name) and **US-23** (Entra identity to CorporateUser). No new user story is needed, because this is an input-domain correction to existing stories, not a new capability.
- Code search confirms CR39 is unimplemented. The reject guards are still at `client.py:521-522` (`resolve_owner`) and `identity.py:77-80` (`resolve_caller`). No `_escape_where_literal` exists anywhere. The two CR36 rejection tests are still present (`tests/test_client.py:798`, `tests/test_identity.py:244`).
- Per CR39 A2, it is planned as **patch Sprint 37B**, ahead of Sprint 38, so the Sprint 38 number stays with CR38. Tag targets shift: CR39 gets v0.0.49 and CR38 moves to v0.0.50. Sprint 38's dependency, baseline and expected count were updated to match.
- Scope note (no discrepancy, recorded for the reviewer): the FR-2 sentence mentions only contact owners, but `resolve_owner` is shared by `create_contact`, `create_job`, `create_candidate`, `search_emails` (`user`) and `bulk_import`. The single fix in the shared helper covers all of them, so no further PRD amendment was made.
- Doc drift found: `CR36.md` Status still says "APPROVED for planning ... NOT STARTED" although it shipped as v0.0.48. This is folded into T37B.3.
- Coverage is unchanged: 22 FRs, 47 user stories, and no user stories without a requirement. `bha-expired-list-ids.md` (untracked data note) still has no PRD requirement, and nothing is planned for it.

**Replan validation (2026-09-23, post-CR37):** Re-reconciled PRD, user stories, CRs, and source code. **715 tests passing, tagged v0.0.47** (`.venv/bin/pytest -q`: 715 passed). No skips, xfails, TODOs, or FIXMEs in `src/` or `tests/`. Findings:
- **New CR38** (`people_search_perplexity`, FR-22). FR-22 had been added to PRD.md without a user story. After checking with the owner, **PRD.md gained US-45** (new "External Candidate Sourcing" section) and FR-22 was added to the §1 Overview scope paragraph. The owner approved CR38 (Status flipped to APPROVED). Code search confirms it is unimplemented: no `perplexity` reference in `src/`, `tests/`, `.env.example`, or `pyproject.toml`. Planned as **Sprint 38**.
- **CR36 (housekeeping, DRAFT since 2026-07-04) was never planned and is entirely unimplemented.** Verified: no `fastmcp` in `pyproject.toml`; unguarded quote interpolation at `server.py:1130` (`get_job_submissions` status), `client.py:523` (`resolve_owner`), and `identity.py:79` (`resolve_caller`); `_NOTE_SEARCH_DEFAULT_FIELDS` still duplicates `_NOTE_DEFAULT_FIELDS`; `_NOTE_ENTITY_SUBJECT_FIELD` is dead; `CR34.md` Status still DRAFT; PRD FR-18 still "Planned (CR30)"; the merged remote branch still exists. After checking with the owner, CR36 was approved for planning as **Sprint 37, ahead of CR38** (carried-over work first). Its `.claude/skills/` commit item was **dropped**, because the owner's 2026-07-29 decision to gitignore that folder superseded it. Amendments were written back into CR36.md.
- Coverage: 22 FRs (FR-1 to FR-22) and 47 user stories (US-1 to US-45, plus US-7A and US-15A) map to implemented or planned tools. There are no user stories without a requirement.
- CR35 (tool consolidation) remains reserved and unspecced. CR38 adds a tool (38 to 39) against the consolidation goal. CR38's scope boundaries accept this as a single thin primitive, with orchestration kept in client-side skills.
- `bha-expired-list-ids.md` (untracked) is a BHA list-export data note for the GDPR-expired investigation. It is not a CR and has no PRD requirement. Nothing is planned; CR38 explicitly excludes it.
- Stale plan numbers were fixed: the header baseline (it said "last tag v0.0.46") and the Architecture Overview total (it said 630 / v0.0.45).

**Replan validation (2026-06-23, post-CR33):** Re-reconciled PRD, user stories, and source code with subagent-assisted code search. **630 tests passing, tagged v0.0.45** (`8362aef`). Sprint 34 (CR33) is COMPLETE. Findings:
- All 21 FRs (FR-1 through FR-21) and 46 user stories (US-1 through US-44 plus US-7A and US-15A) map to implemented tools. No FR↔US↔tool coverage gaps. No skips, TODOs, or FIXMEs in source or tests.
- **38 tools** confirmed in `server.py` (CR33 added `list_placements`; the prior "37 tools" figure in this plan was stale and is corrected below).
- **One new DRAFT change request, CR34** (`CR34.md`) — trim the startup tool-description enrichment to cut the tool-description payload from ~111k to ~15k tokens without losing capability. Confirmed via code search that it is **not yet implemented**: `descriptions.py` `build_entity_section(entity, fields)` has no `level` parameter and there is no `select_fields`, `GENERIC_DISCOVERY_TOOLS`, or `MAX_FIELDS_PER_ENTITY`. Added below as **Sprint 35 (PLANNED)**.
- The CR18 startup enrichment that CR34 trims was never a numbered PRD requirement. To keep the PRD the source of truth for the requirement driving CR34, **PRD.md gained NFR-8 (Tool Description Context Budget)**. No new user stories were added — NFR-8 is a non-functional efficiency requirement with no user-facing behaviour change.
- CR34 forward-references a future **CR35** (tool consolidation/removal) which has **no specification file yet**; it is noted but not planned. Sequencing note from CR34.md: land CR34 before CR35, as both edit `TOOL_ENTITY_MAP` in `descriptions.py`.

**Replan validation (2026-06-02):** Re-reconciled PRD, user stories, and source code. 570 tests passing (v0.0.42). All 32 tools present and matching the plan; no skips/TODOs/FIXMEs. Full FR↔US↔tool coverage confirmed.

**Replan validation (2026-06-03):** Sprint 31 (CR30) complete. 571 tests passing. Two new CRs (CR31 and CR32) reviewed. PRD.md updated to add **FR-20** (Candidate updates via `update_record`) and **FR-21** (Tearsheet management), plus user stories **US-39 through US-44**. Sprint 32 (CR31) and Sprint 33 (CR32) added to this plan as PLANNED.

**Replan validation (2026-06-03, post-CR31):** Re-reconciled PRD, user stories, and source code. **575 tests passing, tagged v0.0.43.** Sprint 32 (CR31) is COMPLETE. Sprint 33 (CR32) is PLANNED with full task specification (T33.1–T33.4) already documented below. No PRD discrepancies found: all 21 FRs and 46 user stories (US-1 through US-44 plus US-7A and US-15A) map to implemented or planned tools. No skips, TODOs, or FIXMEs in source or tests. No new CRs to add at this time.

**Replan validation (2026-06-04, post-CR32):** Re-reconciled PRD, user stories, and source code. **595 tests passing.** Sprint 33 (CR32) is COMPLETE. No new CRs to add at this time. All 21 FRs and 46 user stories map to implemented tools. 37 tools now present in server.py (32 prior + 5 tearsheet tools).

**PRD reconciliation (June 2026):** PRD.md has been updated to cover all post-CR18 tool drift that previously had no documented requirement. The PRD now contains **21 functional requirements (FR-1 through FR-21)** and user stories **US-1 through US-44** (plus US-7A and US-15A). Summary of new additions:
- **FR-15** (CR19) — Candidate creation and CV parsing (`create_candidate`, `find_duplicate_candidates`, `parse_cv`, `parse_cv_text`, `create_candidate_from_cv`, `attach_cv`)
- **FR-16** (CR21/CR23) — Note reading and full-text search (`get_notes_for_entity`, `search_notes`)
- **FR-17** (CR24) — Email/UserMessage search (`search_emails`)
- **FR-18** (CR25 + CR29 + CR30) — Single-record and pipeline read tools (`get_company`, `get_contact`, `get_job_submissions` — all implemented)
- **FR-19** (CR28) — Pagination metadata envelope on all list/search/query tools
- **FR-7 amendment** (CR20) — `add_note` extended to 7 entity types with `commenting_person_id`
- **Non-Goal amendment** — The candidate-creation Non-Goal has been updated; candidate creation is now in scope (FR-15)
- **FR-20** (CR31) — `update_record` Candidate support (docstring + tests only; implementation already present)
- **FR-21** (CR32) — Tearsheet (Hotlist) management (5 new tools, 2 new client methods)

For per-sprint technical detail, see the individual sprint sections below.

**Minor gap noted (carried forward):** NFR-4 requires field label resolution in all create operations. US-15 explicitly covers this for `update_record`, but US-1 and US-2 (create operations) have no acceptance criterion for label resolution. This is handled as an implementation note within Sprint 3, Sprint 4, and Sprint 6 tasks.

**CR8-CR12 — hosted deployment and identity:** FR-11 and FR-12 cover HTTP transport, Entra authentication, identity resolution, owner stamping, per-user identity cache, and session persistence. Sprints 15-19 implement this scope.

**CR13/CR14 — JobOrder writes:** FR-13 and US-24 through US-26 cover first-class JobOrder create/update tools. Sprint 21 completed CR13 and Sprint 22 completed CR14 (the fix for CR13's broken `create_job`). `update_job` and JobOrder aliases were implemented correctly in CR13 and remain unchanged.

---

## Current Status

| Sprint | Status | Summary |
|--------|--------|---------|
| Sprint 1 | **COMPLETE** | Convenience listing tools — 71 tests passing, tagged v0.0.1 |
| Sprint 2 | **COMPLETE** | Field Metadata and Label Resolution — 90 tests passing, tagged v0.0.2 |
| Sprint 3 | **COMPLETE** | Create ClientCorporation — 98 tests passing, tagged v0.0.3 |
| Sprint 4 | **COMPLETE** | Create ClientContact with Owner Resolution — 109 tests passing, tagged v0.0.4 |
| Sprint 5 | **COMPLETE** | Duplicate Detection — 149 tests passing, tagged v0.0.5 |
| Sprint 6 | **COMPLETE** | Update Records and Add Notes — 163 tests passing, tagged v0.0.6 |
| Sprint 7 | **COMPLETE** | Bulk Import — 177 tests passing, tagged v0.0.7 |
| Sprint 8 | **COMPLETE** | CR1: Fix title/occupation field mapping bug — 182 tests passing, tagged v0.0.8 |
| Sprint 9 | **COMPLETE** | CR2: Audit and fix auto-injected fields — 190 tests passing, tagged v0.0.9 |
| Sprint 10 | **COMPLETE** | CR3: Fix broken owner name resolution and department field leak — 195 tests passing, tagged v0.0.10 |
| Sprint 11 | **COMPLETE** | CR4: Fix incorrect title field in docstrings — 198 tests passing, tagged v0.0.11 |
| Sprint 12 | **COMPLETE** | CR6: Investigate and fix title field injection in update_record — 201 tests passing, tagged v0.0.12 |
| Sprint 13 | **COMPLETE** | CR7: Strip title from ClientContact write payloads with warning — 207 tests passing, tagged v0.0.13 |
| Sprint 14 | **COMPLETE** | CR5: Add duplicate check to create_contact before creation — 214 tests passing, tagged v0.0.14 |
| Sprint 15 | **COMPLETE** (4 tests regressed post-tag) | CR8: Add HTTP transport mode for remote hosting — tagged v0.0.15; 216/220 pass after post-sprint Entra OIDC commits |
| Sprint 16 | **COMPLETE** | Fix Sprint 15 test regressions + CR9: Identity resolution — 229 tests passing |
| Sprint 17 | **COMPLETE** | CR10: Owner stamping — auto-populate owner from authenticated user in create_contact / create_company — 244 tests passing |
| Sprint 18 | **COMPLETE** | CR11: Per-user identity cache — fix first-writer-wins bug for multi-user HTTP deployments — 248 tests passing |
| Sprint 19 | **COMPLETE** | CR12: Add offline_access scope + README Session Persistence docs — 248 tests passing, tagged v0.0.19 |
| Sprint 20 | **COMPLETE** | PRD parity hardening: contact duplicate company-name support, bulk likely/possible contact flags, HTTP smoke test, stdio startup logging — 260 tests passing |
| Sprint 21 | **COMPLETE** | CR13: First-class JobOrder create/update tools, JobOrder aliases, README updates, unit and E2E tests — 290 tests passing, tagged v0.0.21 |
| Sprint 22 | **COMPLETE** | CR14: Refactor `create_job` to dict-based signature with per-instance env configuration — fixes broken CR13 implementation — 306 tests passing, tagged v0.0.22 |
| Sprint 23 | **COMPLETE** | CR15: Shortlist candidates to a job — `shortlist_candidate` / `shortlist_candidates` MCP tools, `JobSubmission` writes, `sendingUser` auto-stamp, duplicate pre-check, per-instance status config — 340 tests passing, tagged v0.0.23 |
| Sprint 24 | **COMPLETE** | CR16: Blanket soft-delete filter — `exclude_deleted=True` default on `BullhornClient.search()` and `BullhornClient.query()`; clean up redundant `isDeleted:0` call-site filters; regression tests for dedup and pass-through tools — 366 tests passing, tagged v0.0.24 |
| Sprint 25 | **COMPLETE** | CR17: Fix JobSubmission fields=* error — add JobSubmission to DEFAULT_FIELDS with safe field list; fix shortlist_candidates false-negative — 369 tests passing, tagged v0.0.25 |
| Sprint 26 | **COMPLETE** | CR18: Dynamic tool descriptions from Bullhorn /meta at startup — new `descriptions.py` module; `enrich_tool_descriptions()` runs in `main()` before `mcp.run()`; `BullhornMetadata.get_fields()` extended to retain picklist options; all 9 entity types covered; graceful fallback on auth/network failure; startup metadata reused as runtime cache; `get_entity_fields` added to TOOL_ENTITY_MAP — 389 tests passing, tagged v0.0.26 |
| Sprint 27 | **COMPLETE** | CR19: Candidate creation and CV parsing — 6 new tools (`create_candidate`, `find_duplicate_candidates`, `parse_cv`, `parse_cv_text`, `create_candidate_from_cv`, `attach_cv`); new `candidate_config.py`; multipart CV upload; two-call commit pattern for `attach_cv` — 450 tests passing, tagged v0.0.27 |
| Sprint 28 | **COMPLETE** | CR20: Extend `add_note` to 7 entity types; fix `commentingPerson` bug; `commenting_person_id` param resolved via `resolve_caller()` — 461 tests passing, tagged v0.0.28 |
| Sprint 29 | **COMPLETE** | CR21: Notes read tools — `get_notes_for_entity` (two-step NoteEntity→batch /entity/Note/<ids>); `search_notes` (full-text Lucene + client-side entity_filter); `query_entities` hard-refuse for Note; CC-tag telemetry stripping; `BullhornClient.get_many()`; docstring guards on `search_entities`, `get_candidate`, `get_job` — 498 tests passing, tagged v0.0.30. Review cycle: C1 fixed missing `AND targetEntityType='{entity}'` in `get_notes_for_entity` NoteEntity query (cross-entity ID leak); M1 fixed `_NOTE_DEFAULT_FIELDS` missing Placement/Lead/Opportunity association fields causing silent empty results in `search_notes` entity_filter — 499 tests passing, tagged v0.0.31. CR22 patch: targetEntityName fix, _NOTE_SEARCH_DEFAULT_FIELDS split, wildcard guard — 502 tests, tagged v0.0.32. CR23 patch: `get_notes_for_entity` and `search_notes` (entity_filter path) rewritten to use `GET /entity/{Entity}/{id}/notes` association endpoint; `BullhornClient.get_many()` removed and replaced with `get_association()` — 502 tests passing, tagged v0.0.33. CR23 review cycle: no critical issues, no moderate issues. Three minor issues noted: (1) `_NOTE_ENTITY_SUBJECT_FIELD` constant in `server.py` is dead code after client-side filter removal; (2) Placement/Lead/Opportunity entity_filter paths in `search_notes` are untested at the server layer (old Placement test removed, no replacement added); (3) Python-side sort behavioral tests (`test_order_by_descending_dateAdded`, `test_order_by_ascending_dateAdded`) removed without server-layer replacement (replaced with parameter-passing test only). |
| CR26 | **COMPLETE** | `name` field auto-construction for Candidate and ClientContact: Bullhorn REST API does not auto-compute `name` from firstName+lastName (only the UI does); records created via API had `name=null`, breaking list visibility and the edit-screen link. Fix: `_compute_person_name()` helper added; `_strip_contact_title()` now strips LLM-supplied `name` on both Candidate and ClientContact (with warning); MCP injects computed name on `create_candidate`, `create_candidate_from_cv`, `create_contact`, and `update_record` (Candidate/ClientContact branches, with GET fetch for partial-name updates). IMPLEMENTATION-PLAN.md line 512 note updated. 534 tests passing. Review cycle: M1 — `attach_cv` commit path was missing the `_compute_person_name` injection after `_strip_contact_title`; if `firstName` or `lastName` were committed via `attach_cv`, `name` would not be updated to match — an incomplete fix scope (CR26 covered four tools but missed `attach_cv`). Fixed in commit 76c9889. Two regression tests added to `TestAttachCv` covering the "both components present" and "single component with fallback GET" paths. Second review cycle (db78771): `extra_params={"entityId": person_id}` removed from `search_emails` — the Lucene `sender.id OR recipients.id` clause is sufficient; `entityId` was redundant. Review clean: no CRITICAL, no MODERATE. 536 tests passing, tagged v0.0.38. |
| CR25 | **COMPLETE** | Bug fixes from Pinergy stress test: (1) `get_company` tool for ClientCorporation ID lookup; (2) `_ENTITIES_WITHOUT_ISDELETED` denylist {ClientCorporation, UserMessage} in client.py — centralises isDeleted auto-clause handling, removes CR24 per-call opt-out in search_emails; (3) drop `clientCorporation(id,name)` from `_NOTE_DEFAULT_FIELDS` — Bullhorn now rejects this field on the /entity/{Entity}/{id}/notes association endpoint, breaking all `get_notes_for_entity` calls; (4a) ship `BULLHORN_CANDIDATE_REQUIRED` default list in .env.example (occupation, companyName, email, source); (4b) `add_note` validates action against Note picklist cached at startup via `_load_valid_note_actions()`; (4c) auto-stamp `source=get_mcp_source()` on candidate creation — reads `BULLHORN_MCP_SOURCE` env var, defaults to "Claude" — 519 tests passing, tagged v0.0.35. Review cycle: C1 fixed `create_candidate_from_cv` source-stamping write-path entirely untested — added `test_source_auto_stamped_when_not_provided` and `test_user_supplied_source_wins_in_cv_flow` to `TestCreateCandidateFromCv`; M1 fixed `_load_valid_note_actions` internal logic (metadata loading, option extraction, caching) entirely untested — added four direct unit tests inside `TestAddNote` — 525 tests passing, tagged v0.0.36. |
| CR28 | **COMPLETE** | Surface pagination metadata on list/search/query tools: 9 user-facing tools now return `{"data": [...], "pagination": {"total", "start", "count", "has_more", "next_start"}}` instead of a bare list. Three new `*_with_meta` client methods (`search_with_meta`, `query_with_meta`, `get_association_with_meta`) return the full Bullhorn envelope; existing bare-list methods delegate to them. New `_paginate_envelope(meta, start, count)` server helper builds the user-facing envelope with explicit `has_more` and `next_start`. `search_emails` gained `start=0` param. **559 tests passing, tagged v0.0.40.** Review cycle: M1 fixed — `get_notes_for_entity` must use `raw_page_count` (pre-isDeleted-filter) for `has_more` and `next_start` since Bullhorn's association endpoint returns all notes including deleted ones; using `len(cleaned_notes)` for offset arithmetic causes an infinite-loop `next_start=start` when all notes on a page are deleted. M2 fixed — `_wrap_with_meta` test fixture did `raise se` for non-BaseException side_effects (callables); changed to `return se(*args, **kwargs)`. Key design constraint: `get_notes_for_entity` is the only tool where `pagination.count` may differ from `next_start - start` because server-side isDeleted filtering is impossible on Bullhorn's /entity/{Entity}/{id}/notes association endpoint. Docstring explicitly warns callers to use `next_start` directly. |
| Sprint 30 | **COMPLETE** | CR29: `get_contact` — 563 tests passing, tagged v0.0.41. Review cycle: no critical issues, no moderate issues. One minor (m1): PRD.md FR-18 still labelled `get_contact` as "Planned (CR29)" after implementation — documentation only, fixed in post-review commit. |
| Sprint 31 | **COMPLETE** | CR30: `get_job_submissions` — 570 tests passing, tagged v0.0.42. Review cycle: no critical issues. One moderate (M1): `test_get_job_submissions_pagination` asserted `next_start is not None` instead of the exact value `20` — fixed to `== 20` to match the established pattern for all other pagination tests. |
| Sprint 32 | **COMPLETE** | CR31: Extend `update_record` docstring to advertise Candidate support + 4 new tests — 575 tests passing, tagged v0.0.43. Review cycle: no critical issues, no moderate issues. Two minors logged: (m1) CR31.md plan description for `test_update_candidate_name_recomputed` says both firstName and lastName are passed AND that `client.get` is called — these claims are mutually exclusive; the test correctly implements the one-sided case only; (m2) updated docstring groups ClientContact and Candidate for `title`-stripping but omits `namePrefix` as the salutation field for ClientContact (the runtime warning at line 40 already names it). |
| Sprint 33 | **COMPLETE** | CR32: Tearsheet (Hotlist) management — 5 new tools (`list_tearsheets`, `get_tearsheet`, `create_tearsheet`, `add_to_tearsheet`, `remove_from_tearsheet`), 2 new client methods (`add_association`, `remove_association`) — 595 tests passing, tagged v0.0.44. Review cycle: M2 fixed — empty `candidate_ids` guard added to `add_to_tearsheet`/`remove_from_tearsheet`; 597 tests after fix. M1 false positive (`resolve_caller` vs `resolve_owner` naming in plan). |
| Sprint 34 | **COMPLETE** | CR33: Metadata-driven isDeleted gate + `list_placements` — 629 tests passing, **tagged v0.0.45**. See CR33.md. Review cycle: M1 fixed — `_PLACEMENT_DEFAULT_FIELDS` in server.py now references `DEFAULT_FIELDS["Placement"]` from client.py at module load time instead of duplicating the string (silent drift risk). M2 fixed — `status` param in `list_placements` validated for single quotes before WHERE construction; matching `test_invalid_status_returns_error` added. **Pattern learnings:** (1) server.py constants that mirror client.py `DEFAULT_FIELDS` entries must reference the source rather than copy the value; (2) structured filter params interpolated into SQL need the same single-quote guard as other input validators, even when a raw `query` param is intentionally accepted; (3) every new `if <param> is not None and <bad>: return error` guard needs a `test_invalid_<param>_returns_error` test in the matching `TestList*` class. 630 tests passing. |
| Sprint 35 | **COMPLETE** | CR34: Trim startup tool-description enrichment — select_fields(), leveled build_entity_section(), GENERIC_DISCOVERY_TOOLS; ~80% description token reduction. See Sprint 35 detail. |
| Sprint 36 | **COMPLETE** | CR37: Make note-field filtering discoverable — `note_action` parameter on `list_contacts`/`list_candidates`/`list_jobs`, empty-route probe warning on the Lucene note path, three enrichment field-selection fixes. Tool count unchanged at 38. **715 tests passing, tagged v0.0.47.** See Sprint 36 detail. |
| Sprint 37 | **COMPLETE (v0.0.48)** | CR36: Housekeeping. Declares `fastmcp` dependency, single-quote guards on `get_job_submissions` status / `resolve_owner` / `resolve_caller`, collapse duplicated note constants, docs-of-record sync. **719 tests passing.** T37.7 closed (bf91c18). One review cycle, clean. See Sprint 37 detail. |
| Sprint 37B | **COMPLETE** | CR39 (patch): escape apostrophes (`'` to `''`) in the `resolve_owner` / `resolve_caller` CorporateUser lookups instead of rejecting them (FR-2, FR-12; US-4, US-23). Tool count unchanged at 38. **720 tests passing.** Tagged v0.0.49 after 1 clean review cycle. See Sprint 37B detail. |
| Sprint 38 | **COMPLETE** | CR38: `people_search_perplexity`. New isolated `perplexity.py` module and one read-only tool (Perplexity people index, FR-22 / US-45). Tool count 38 to 39. **743 tests passing.** Tagged v0.0.50. See Sprint 38 detail. |
| Sprint 39 | **COMPLETE** | CR40: `add_note` always sends `personReference` (JobOrder, Placement and Opportunity attach to the logged-in consultant via the TO_MANY link; Lead to itself), adds `person_id`, and replaces ClientCorporation notes with a `company_notes_live_on_contacts` redirect. `get_notes_for_entity` and `search_notes` read `clientContactNotes` for companies (FR-7 Amendment 2, FR-16 Amendment; US-46, US-47). Tool count unchanged at 39. Target v0.0.51. See Sprint 39 detail. Reviewed (2 cycles; owner asked for minors fixed too), tagged v0.0.51, 762 tests. |
| Sprint 40 | **COMPLETE** | CR41: CV file intake via single-use upload tickets (`request_cv_upload`, `POST /upload/{token}`, `get_cv_upload`, in-chat `show_cv_upload_box` fallback); `upload_id` replaces `file_b64` on `parse_cv` / `create_candidate_from_cv` / `attach_cv`; `/upload-cv` and `UPLOAD_SECRET` removed. FR-15 Amendment, NFR-9, US-48, US-49. Target v0.0.52. T40.1 owner hands-on test passed 2026-09-29. Built 2026-09-29 (T40.2-T40.7 plus T40.8 sample CVs): 819 tests, 42 tools. Reviewed (3 cycles; owner asked for minors fixed too), tagged v0.0.52, **838 tests passing**. Deployed 2026-09-29. T40.8 live acceptance found every CV parse failing (Bullhorn 400s, broken since CR19); T40.8 resumes after CR42 (Sprint 40B) is deployed. |
| Sprint 40B | **COMPLETE** | CR42 (patch): fix Bullhorn resume parser parameters. `parse_resume_file` sends `populateDescription=html`; `parse_resume_text` sends `format` and `populateDescription` as query params (`text` or `html`, from `content_type`). FR-15, US-31. Target v0.0.53. Built 2026-09-29 at 841 tests (3 rewritten in place, 3 added). T40B.3 live smoke check passed 2026-09-29. Reviewed (2 cycles; owner asked for minors fixed too), tagged v0.0.53, **843 tests passing**. Deployed. The T40B.4 re-run created test Candidate 173063, then crashed on skills (CR43); carried over to T42B.8. Ends with the carried-over Sprint 40 T40.8 live acceptance. |
| Sprint 41 | **COMPLETE** (reviewed, 3 cycles) | CR43: reviewed CV flow. The parse is stored on the upload; Claude's corrected fields, work history, education and skills are written; `skillSet` plus `primarySkills` by association PUT; `attach_cv` writes additions at once and overwrites only on `confirm=True` (`include_*` and `force_all` removed); `create_candidate` takes child lists; one shared duplicate function; a created id is never hidden. FR-15 Amendment 2, US-50, US-51. Tagged v0.0.54, **not deployed alone**. Built 2026-10-02: 918 tests (843 + 75), 42 tools. **931 tests passing** after review (918 + 13 from review fixes). T41.7 live association check passed. |
| Sprint 42 | **COMPLETE** (reviewed, 2 cycles) | CR44 part 1: pure match-check scorer (log2(m/u) points, guards, names, employers, education), normalisers, versioned `match_config.json`, synthetic fixtures. Not wired in. FR-23, US-52. Tagged v0.0.55, **not deployed**. Built 2026-10-02: 1,175 tests (931 + 244). **1,198 tests passing** after review (1,175 + 23 from review fixes). |
| Sprint 42B | **REVIEWED, pushed, tagged v0.0.56** (1,294 tests; 3 review cycles, owner asked for minors fixed too); deployed 2026-10-06, acceptance failed on the CV write path (CR46); T42B.8 replaced by T43.15 | CR44 part 2: parallel retrieval and pool fetch, `find_duplicate_candidates` takes a profile, D9 create policy, `match_check_id` outcomes, JSONL match log, calibration script. Then the one deploy (v0.0.56, carrying 41, 42 and 42B) and T42B.8 live acceptance (carried-over T40.8). FR-23, US-52. Target v0.0.56. |
| Sprint 42C | **COMPLETE, reviewed (2 cycles; owner asked for all minors fixed), pushed, tagged v0.0.57** (1,306 tests, 2026-11-11); deployed 2026-11-11 | CR47 (patch): `list_tearsheets` moves from `/search/Tearsheet` (does not exist) to `/query/Tearsheet`; `query` replaced by `name`, `owner_id`, `where`. FR-21 Amendment, US-40. Ships ahead of CR46. Target v0.0.57. |
| Sprint 43 | **REVIEWED (5 cycles, owner asked for all minors fixed; 4 cycle 5 minors logged by owner decision), pushed, tagged v0.0.58** (1,417 tests, 2026-11-13; build 5acdf53 plus review fixes 58b2e14, 008a6c8, 5d70bd6, 717da5a; T43.13 live check run; deployed, T43.15 passed 2026-11-13) | CR46: v0.0.56 acceptance fixes, plus CR48 (per-field overwrite choice on attach_cv, `overwrite` replaces `confirm`). Writable-field filter on the CV paths, CV attaches as `Original CV` with `externalID=Portfolio`, child rows read back with explicit fields, `skillSet` list handling (B8), current company from work history, outcomes logged under the passed `match_check_id`, `duplicate_check` on every create, percentages only, placeholder employers, upload box fixed, plus B10 (re-attach no longer duplicates the current work history row). FR-15 Amendment 2, FR-23, US-49 to US-52. Target v0.0.58. |
| Sprint 44 | **COMPLETE** (reviewed, 3 cycles; tagged v0.0.59 at 1,546 tests, 2026-11-20) | CR45: one upload ticket system for any file (tools renamed to `request_file_upload`, `get_file_upload`, `show_upload_box`; `candidate_id` hint becomes `entity` / `entity_id`), new `attach_file` tool for six entities with the `type` label checked against the tenant's file type settings, CV tools refuse non-CV files; plus Sprint 43 carried fixes F1 to F10. FR-24, NFR-9 Amendment, US-53, US-54. 1,526 tests passing, 43 tools. Target v0.0.59. |
| Sprint 45 | **COMPLETE** (2026-11-24, reviewed 3 cycles, 1,628 tests, tagged v0.0.60, deployed 2026-11-25) | CR49: `create_job` defaults the job start date to today (Irish date) and both job tools store a start date as midnight America/New_York, accepting `YYYY-MM-DD` or epoch ms; `tzdata` added. FR-13 Amendment, US-55. Target v0.0.60. |
| Sprint 46 | **COMPLETE** (2026-11-25, reviewed 3 cycles, 1,705 tests, tagged v0.0.61, pushed, deployed 2026-12-08, T46.9 passed) | CR50: upload box always offered (F1), file descriptions capped at 500 on every response plus new `get_file_text` tool (F2, tool 44), next_steps follow the hint (F3), `attach_cv` reports type (F4), `attach_file` echoes description (F5), wording (F6), box URI rename (F7). FR-24, FR-15 Amendment, US-56. Target v0.0.61. |
| Sprint 47 | **COMPLETE** (2026-12-09, reviewed 6 cycles: stopped at the safety valve after cycle 5, owner resumed it for one more cycle; 1,943 tests, tagged v0.0.62, pushed, not deployed) | CR51: Bullhorn API call usage log. Every request to Bullhorn (rest, rest_retry, auth) counted hourly in SQLite by user, tool, endpoint and status; admin-only `get_api_usage` (tool 45). v0.0.62. |
| Sprint 48 | **COMPLETE** (2026-12-09, reviewed 4 cycles; 2,070 tests, tagged v0.0.63, pushed, not deployed; T48.5 live check run 2026-12-09: every live read verified, one open item on the Transcribe rule (same-slot Teams rows counted per row), owner to decide before deploy) | CR52: Amplify-equivalent activity estimate. Own SQLite activity log (tool calls, update-tool field counts, MCP shortlists) plus Teams meetings and Sendouts read live from Bullhorn; admin-only `get_amplify_estimate` (tool 46). v0.0.63. |
| Sprint 49 | **COMPLETE** (2026-12-09, reviewed 3 cycles; owner asked for all minors fixed; 2,198 tests, tagged v0.0.64, pushed, not deployed; T49.9 live check passed 2026-12-09; 2,223 tests after the post-tag follow-up, reviewed 3 cycles, tagged v0.0.65, pushed, not deployed) | CR53: `search_notes` checks its `entity_filter` (exact type, positive whole-number id, malformed filter refused, `{}` is no filter) and the four generic tools check the entity name shape before any request; `update_record` described as any entity type, with "For JobOrder, use update_job.". CR54: the Amplify Transcribe estimate leaves out Teams meetings with Dax in the subject (`transcribe_dax_excluded`) and joins one organiser's overlapping meetings; closes T48.5-O1, which holds the deploy of v0.0.62 and v0.0.63. Tool count unchanged at 46. v0.0.64. |

### Sprint 15 post-tag regression note

After v0.0.15 was tagged, a series of "fixing OIDC scopes" commits changed how `_build_auth()` works: HTTP mode now validates Entra env vars at module import time and raises `ValueError` if they are absent. This broke 4 Sprint 15 tests:

| Failing test | Root cause |
|---|---|
| `test_server_has_tools` | FastMCP removed `_tool_manager._tools` — internal API changed |
| `test_main_http_transport` | `mcp.run()` now called with `host=` and `port=` kwargs; test expected only `transport=` |
| `test_fastmcp_port_configured_from_env` | FastMCP no longer exposes `mcp.settings.port` |
| `test_sprint15_e2e_http_mode_startup` | `importlib.reload` triggers `_build_auth()` which raises `ValueError` (Entra vars missing in test env) |

These are fixed as the first tasks in Sprint 16.

---

## Architecture Overview

### Existing modules (implemented)
- `src/bullhorn_mcp/config.py` — `BullhornConfig` dataclass with env loading
- `src/bullhorn_mcp/auth.py` — OAuth 2.0 flow with regional redirects, session refresh
- `src/bullhorn_mcp/client.py` — `BullhornClient` with `_request()` (params + json body, 200/201 success), `search()`, `query()`, `get()`, `get_meta()`, `create()`, `resolve_owner()`, `update()`, `add_note(commenting_person_id)`, `_request_multipart`, `parse_resume_file`, `parse_resume_text`, `attach_file`; `_ENTITY_FIELD` dispatch dict in `add_note` maps each of 7 entity types to its Note association field name
- `src/bullhorn_mcp/metadata.py` — `BullhornMetadata` with `get_fields()`, `resolve_label_to_api()`, `resolve_api_to_label()`, `resolve_fields()`, session-level caching; `FIELD_ALIASES` constant extended at module load with env-defined JobOrder aliases via `joborder_config.get_joborder_aliases()`; `FIELD_ALIASES["JobSubmission"] = {}` reserved slot.
- `src/bullhorn_mcp/server.py` — MCP server with **39 implemented tools**: `list_jobs`, `list_candidates`, `list_contacts`, `list_companies`, `list_placements`, `get_job`, `get_candidate`, `get_company`, `get_contact`, `get_job_submissions`, `search_entities`, `query_entities`, `search_emails`, `get_entity_fields`, `create_company`, `create_contact`, `find_duplicate_companies`, `find_duplicate_contacts`, `update_record`, `add_note`, `bulk_import`, `create_job`, `update_job`, `shortlist_candidate`, `shortlist_candidates`, `create_candidate`, `find_duplicate_candidates`, `parse_cv`, `parse_cv_text`, `create_candidate_from_cv`, `attach_cv`, `get_notes_for_entity`, `search_notes`, `list_tearsheets`, `get_tearsheet`, `create_tearsheet`, `add_to_tearsheet`, `remove_from_tearsheet`, `people_search_perplexity` (CR33 added `list_placements`; CR38 added `people_search_perplexity`). Includes `get_client()`, `get_metadata()`, `_shortlist_one()`, `_paginate_envelope()` helpers; `_NOTE_TARGET_ENTITIES` set; `_strip_contact_title()`, `_check_candidate_duplicates()`, `_truncate_against_meta()`, `_strip_cc_telemetry()` private helpers; `_NOTE_DEFAULT_FIELDS`, `_CC_TAG_RE`, `_valid_note_actions` module-level constants/state.
- `src/bullhorn_mcp/fuzzy.py` — Fuzzy string matching and confidence scoring

### New modules (implemented)
- `src/bullhorn_mcp/bulk.py` — BulkImporter with process(), _process_single_company(), _process_single_contact(), _resolve_or_create_company(), _build_summary()
- `src/bullhorn_mcp/identity.py` — Entra token claim extraction and per-user Bullhorn CorporateUser identity cache
- `src/bullhorn_mcp/joborder_config.py` — Per-instance JobOrder env configuration: `get_joborder_aliases()`, `get_joborder_required()`, `get_joborder_defaults()` reading from `BULLHORN_JOBORDER_ALIASES/REQUIRED/DEFAULTS`
- `src/bullhorn_mcp/shortlist_config.py` — Per-instance JobSubmission env configuration: `get_shortlist_status()` reading from `BULLHORN_SHORTLIST_STATUS` (default `"Shortlisted"`)
- `src/bullhorn_mcp/perplexity.py` (CR38): `PERPLEXITY_SEARCH_URL`, `PerplexityError`, `search_people()`. The only non-Bullhorn outbound dependency. It imports nothing from the Bullhorn client, auth or config, so a Perplexity outage or missing key cannot affect Bullhorn tools. The key is read by the tool at call time via `os.getenv`, never at import and never in `BullhornConfig`.

### Existing modules extended
- `src/bullhorn_mcp/server.py` — Add `bulk_import` MCP tool (Sprint 7)

### Test files
- `tests/test_auth.py` — 13 tests (auth flow, regional servers)
- `tests/test_config.py` — 6 tests
- `tests/test_client.py` — 41 tests (search, query, get, pagination, create, update, add_note, resolve_owner, edge cases)
- `tests/test_metadata.py` — 28 tests (get_fields, label resolution, resolve_fields, FIELD_ALIASES, Sprint 8 alias, Sprint 9 payload audit, Sprint 21 JobOrder aliases, CR14 env-alias tests, e2e)
- `tests/test_fuzzy.py` — 29 tests (normalize, score_company_match, score_contact_match, categorize_score, E2E)
- `tests/test_server.py` — 170 tests (all 20 implemented tools + server setup + E2E tests Sprints 1–23)
- `tests/test_bulk.py` — 18 tests (company processing, contact processing, summary, E2E)
- `tests/test_identity.py` — 13 tests (Entra token to CorporateUser resolution, per-user cache)
- `tests/test_joborder_config.py` — 10 tests (env config loaders for aliases/required/defaults)
- `tests/test_shortlist_config.py` — 3 tests (env config loader for shortlist status)
- `tests/test_candidate_tools.py` — tests for all 6 CR19 candidate/CV tools
- `tests/test_descriptions.py`, `tests/test_candidate_config.py`: enrichment and candidate env-config tests (per-file counts above are historical; not re-counted)
- `tests/test_perplexity.py` (CR38): 4 tests for `search_people` (payload and bearer header, 401, 400, transport error)
- **Total: 743 tests, all passing (Sprint 38 complete, tagged v0.0.50, 2026-09-23)**.

---

## Sprint 1: Convenience Listing Tools — COMPLETE

**User stories:** US-19, US-20, US-21
**Tag:** v0.0.1

**What was delivered:** Extended `DEFAULT_FIELDS` for `ClientContact` (added `owner`, `status`, `title`, `dateAdded`, `clientCorporation`) and `ClientCorporation` (added `dateAdded`). Added `list_contacts` and `list_companies` MCP tools in `server.py`, mirroring the existing `list_candidates`/`list_jobs` pattern. Both tools support optional `query`, `status`, `limit`, and `fields` parameters. All 71 tests pass (63 pre-existing + 8 new). Tests are in `test_server.py` (TestListContacts: 3 tests, TestListCompanies: 2 tests, TestSprint1E2E: 1 test) and `test_client.py` (2 default-fields assertions).

---

## Sprint 2: Field Metadata and Label Resolution — COMPLETE

**User stories:** US-17, US-18
**Tag:** v0.0.2

**What was delivered:** Created `BullhornMetadata` class (`metadata.py`) with session-level caching, bidirectional label/API-name resolution (`resolve_label_to_api`, `resolve_api_to_label`), and `resolve_fields()` for converting label-keyed dicts to API names. Added `get_entity_fields` MCP tool supporting full field listing and label/api_name lookup in either direction. Wired `_metadata` global and `get_metadata()` helper into `server.py`. Updated `reset_client` test fixture to also reset `_metadata`. Updated `test_server_has_tools` assertion to include all 9 tools (original 6 + `list_contacts`, `list_companies`, `get_entity_fields`). Updated MCP instructions string to reflect expanded capabilities. 90 tests passing (71 pre-existing + 14 new metadata tests + 5 new server tests).

### Tasks (completed)

#### T2.1 — Create `metadata.py` with `BullhornMetadata` class (DONE)
#### T2.2 — Add `get_entity_fields` MCP tool (DONE)
#### T2.3 — Wire `BullhornMetadata` into `get_client()` (DONE)
- Includes: `_metadata` global, `get_metadata()` helper, `reset_client` fixture update, `test_server_has_tools` assertion update, MCP instructions update.

### Sprint 2 End-to-End Tests (DONE)
- `tests/test_metadata.py::test_sprint2_e2e_full_resolution_cycle`

---

## Sprint 3: Create ClientCorporation

**Tag:** v0.0.3

**What was delivered:** Extended `_request()` with optional `json` parameter (forwarded on 401 retry) and now accepts both 200 and 201 as success codes. Added `create()` method to `BullhornClient` (PUT `/entity/{entity}`, then GET to return created record, returns `{changedEntityId, changeType, data}`). Added `create_company` MCP tool that resolves field labels via `get_metadata()` before calling `client.create("ClientCorporation", ...)`. Updated `test_server_has_tools` to assert `create_company` is registered. 98 tests passing (90 pre-existing + 4 new client tests + 4 new server tests).

**User stories:** US-1 (partial — company creation only)
**Goal:** Add `create()` method to `BullhornClient`. Add `create_company` MCP tool. Lay the foundation for all create/update operations by extending `_request()` to support JSON bodies.

### Tasks

#### T3.1 — Extend `_request()` to support JSON request bodies (DONE)
**File:** `src/bullhorn_mcp/client.py`

**Current state:** `_request()` signature is `(self, method, endpoint, params=None)`. It only passes `params` to `httpx.Client.request()` and only treats status 200 as success. It does not support sending a JSON body.

**Changes needed:**
- Add optional `json: dict | None = None` parameter to `_request()`.
- Pass `json=json` to `httpx.Client.request()` alongside existing `params`.
- Accept both 200 and 201 as success status codes. (Bullhorn typically returns 200 for PUT entity creates, but 201 should also be accepted for safety.)
- The 401 retry path must also forward the `json` parameter on retry.
- **Unit test:** `tests/test_client.py::test_request_with_json_body` — mock PUT endpoint, assert JSON body is sent correctly.
- **Unit test:** `tests/test_client.py::test_request_accepts_201_status` — mock endpoint returning 201, assert no error raised.

#### T3.2 — Add `create()` method to `BullhornClient` (DONE)
**File:** `src/bullhorn_mcp/client.py`
- `create(entity: str, data: dict) -> dict` — PUT to `/entity/{entity}`, sends `data` as JSON body.
- Returns full response dict (includes `changedEntityId`, `changeType`).
- After create, call `get(entity, changedEntityId)` to return the created record alongside the response.
- Returns `{"changedEntityId": int, "changeType": "INSERT", "data": dict}`.
- **Unit test:** `tests/test_client.py::test_create_returns_insert_response` — mock PUT `/entity/ClientCorporation` returning `{"changedEntityId": 123, "changeType": "INSERT"}`, mock GET `/entity/ClientCorporation/123`, assert method returns combined dict.
- **Unit test:** `tests/test_client.py::test_create_raises_on_api_error` — mock 400 response, assert `BullhornAPIError` raised.

#### T3.3 — Add `create_company` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `fields: dict` (all company fields as a dictionary).
- Apply field label resolution: `get_metadata().resolve_fields("ClientCorporation", fields)` (NFR-4 — labels must be accepted in create operations too).
- Calls `client.create("ClientCorporation", resolved_fields)`.
- Returns formatted JSON response.
- **Note:** `get_metadata()` already exists in `server.py` from Sprint 2, so no additional wiring is needed.
- **Unit test:** `tests/test_server.py::test_create_company_success` — mock create flow, assert returns JSON with `changedEntityId`.
- **Unit test:** `tests/test_server.py::test_create_company_api_error` — assert `"ERROR:"` prefix returned.
- **Unit test:** `tests/test_server.py::test_create_company_label_resolution` — mock meta endpoint, provide label key in fields, assert API called with resolved API name.

### Sprint 3 End-to-End Tests
- `tests/test_server.py::test_sprint3_e2e_create_and_retrieve_company` (DONE) — mock PUT create then GET retrieve; call `create_company({"name": "Acme", "status": "Prospect"})`; assert response contains `changedEntityId` and `data.name == "Acme"`.

---

## Sprint 4: Create ClientContact with Owner Resolution

**Tag:** v0.0.4

**What was delivered:** Added `resolve_owner()` to `BullhornClient` (passes `{"id": int}` through unchanged; queries `CorporateUser` by name, returning `{"id"}` for a single match, a list for multiple matches, raising `ValueError` for zero matches). Added `create_contact` MCP tool that validates `owner` and `clientCorporation` are present, resolves owner name to CorporateUser ID, returns disambiguation JSON if ambiguous, applies field label resolution via `get_metadata()`, then calls `client.create("ClientContact", ...)`. Updated `test_server_has_tools` to assert `create_contact` is registered. 109 tests passing (98 pre-existing + 4 new client tests + 7 new server tests).

**User stories:** US-2, US-4, US-5
**Goal:** Add `resolve_owner()` to client. Add `create_contact` MCP tool that requires owner, resolves consultant names to CorporateUser IDs, and handles disambiguation.

**Dependency:** Sprint 3 must be complete (requires `create()` method and `_request()` JSON body support).

### Tasks

#### T4.1 — Add `resolve_owner()` method to `BullhornClient` (DONE)
**File:** `src/bullhorn_mcp/client.py`
- `resolve_owner(owner: str | dict) -> dict | list` — if `owner` is already `{"id": int}`, return as-is. If string, search `CorporateUser` entity by name using `query(entity="CorporateUser", where=f"name='{owner}'", fields="id,firstName,lastName,email,department")`.
- If exactly one result: return `{"id": result["id"]}`.
- If multiple results: return the full list of matches (caller must disambiguate).
- If zero results: raise `ValueError(f"No CorporateUser found matching '{owner}'")`
- **Unit test:** `tests/test_client.py::test_resolve_owner_by_id_passthrough` — assert `{"id": 42}` returns unchanged.
- **Unit test:** `tests/test_client.py::test_resolve_owner_by_name_single_match` — mock CorporateUser query, assert returns `{"id": user_id}`.
- **Unit test:** `tests/test_client.py::test_resolve_owner_by_name_multiple_matches` — mock two results, assert returns list.
- **Unit test:** `tests/test_client.py::test_resolve_owner_by_name_no_match` — assert raises `ValueError`.

#### T4.2 — Add `create_contact` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `fields: dict` (all contact fields as a dictionary; `owner` and `clientCorporation` are required).
- Validate `owner` key present in fields; return error if missing.
- Validate `clientCorporation` key present in fields; return error if missing.
- Call `client.resolve_owner(fields["owner"])`.
- If owner resolves to a list (multiple matches): return disambiguation response — do NOT create the record. Return JSON: `{"error": "owner_ambiguous", "matches": [...], "message": "Multiple users found. Specify owner by ID."}`.
- Replace `fields["owner"]` with `{"id": resolved_id}`.
- Apply field label resolution via `get_metadata().resolve_fields("ClientContact", fields)` (NFR-4). **Note:** `get_metadata()` is already implemented in `server.py` from Sprint 2.
- Call `client.create("ClientContact", resolved_fields)`.
- Returns formatted JSON response.
- **Unit test:** `tests/test_server.py::test_create_contact_success` — mock owner resolution and create flow, assert returns JSON with `changedEntityId`.
- **Unit test:** `tests/test_server.py::test_create_contact_missing_owner` — assert error returned without API calls.
- **Unit test:** `tests/test_server.py::test_create_contact_missing_corporation` — assert error returned without API calls.
- **Unit test:** `tests/test_server.py::test_create_contact_owner_ambiguous` — mock multiple CorporateUser results, assert disambiguation response returned, no create called.
- **Unit test:** `tests/test_server.py::test_create_contact_owner_not_found` — mock zero results, assert error returned.
- **Unit test:** `tests/test_server.py::test_create_contact_owner_by_id` — provide `owner: {"id": 99}`, assert passes through without CorporateUser query.

### Sprint 4 End-to-End Tests
- `tests/test_server.py::test_sprint4_e2e_create_contact_with_name_owner` (DONE) — mock CorporateUser query (single match), mock ClientContact PUT, mock GET retrieve; call `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": "Maryrose Lyons"})`; assert response has `changedEntityId` and `data.owner.id` matches resolved user.

---

## Sprint 5: Duplicate Detection

**Tag:** v0.0.5

**What was delivered:** Created `fuzzy.py` with `normalize()` (strips legal suffixes ltd/inc/plc/corp/llc/pty, punctuation, collapses whitespace), `score_company_match()` (SequenceMatcher on normalized strings + stop-word-aware acronym detection — BNY vs "Bank of New York Mellon" scores 0.82 "likely"), `categorize_score()` (exact ≥ 0.95 / likely 0.75–0.95 / possible 0.50–0.75 / none < 0.50), and `score_contact_match()` (SequenceMatcher on full name). Added `find_duplicate_companies` MCP tool (broad Lucene search, score all results, filter ≥ 0.50, sort by confidence). Added `find_duplicate_contacts` MCP tool (search by clientCorporation.id, score name pairs, flag records with email as `partial_match`). Updated `test_server_has_tools`. 149 tests passing (109 pre-existing + 29 new fuzzy tests + 11 new server tests).

**User stories:** US-6, US-7, US-8 — satisfies NFR-5
**Goal:** Create `fuzzy.py` module with normalization and confidence scoring. Add `find_duplicate_companies` and `find_duplicate_contacts` MCP tools.

**Dependency:** None on Sprints 3-4 directly, but Sprint 7 depends on this sprint. Can be developed in parallel with Sprint 4 if desired.

### Tasks

#### T5.1 — Create `fuzzy.py` with normalization helpers (DONE)
**File:** `src/bullhorn_mcp/fuzzy.py` (new)
- `normalize(name: str) -> str` — lowercase, strip legal suffixes (`ltd`, `limited`, `inc`, `incorporated`, `plc`, `corp`, `corporation`, `llc`, `pty`, `co`), strip punctuation, collapse whitespace.
- No standalone `expand_abbreviations` function — acronym handling is done inline in `score_company_match` (see T5.2). A separate function returning a list of expansions would add untested complexity for a narrow case; the inline check is simpler and sufficient.
- **Unit test:** `tests/test_fuzzy.py::test_normalize_strips_ltd` — `"Acme Ltd"` -> `"acme"`.
- **Unit test:** `tests/test_fuzzy.py::test_normalize_strips_incorporated` — `"Acme Incorporated"` -> `"acme"`.
- **Unit test:** `tests/test_fuzzy.py::test_normalize_case_insensitive` — `"ACME CORP"` -> `"acme"`.
- **Unit test:** `tests/test_fuzzy.py::test_normalize_strips_punctuation` — `"Acme, Inc."` -> `"acme"`.

#### T5.2 — Implement `score_company_match()` confidence scoring (DONE)
**File:** `src/bullhorn_mcp/fuzzy.py`
- `score_company_match(query: str, candidate: str) -> float` — returns 0.0-1.0.
- Strategy: normalize both; compute `difflib.SequenceMatcher` ratio on normalized strings. Inline acronym check: if the query is all-uppercase and its length matches the number of words in the candidate, compare query letters against candidate word initials and apply a score bonus if they match. Return clamped float.
- Thresholds: `>= 0.95` -> exact, `0.75-0.95` -> likely, `0.50-0.75` -> possible, `< 0.50` -> no match.
- `categorize_score(score: float) -> str` — returns `"exact"`, `"likely"`, `"possible"`, or `"none"`.
- **Unit test:** `tests/test_fuzzy.py::test_score_exact_match` — `"Acme Holdings Ltd"` vs `"Acme Holdings Ltd"` -> `>= 0.95`.
- **Unit test:** `tests/test_fuzzy.py::test_score_acronym_match` — `"BNY"` vs `"Bank of New York Mellon"` -> `0.75-0.95`.
- **Unit test:** `tests/test_fuzzy.py::test_score_suffix_variation` — `"Acme Ltd"` vs `"Acme Limited"` -> `>= 0.95`.
- **Unit test:** `tests/test_fuzzy.py::test_score_unrelated` — `"Acme"` vs `"Globex"` -> `< 0.50`.
- **Unit test:** `tests/test_fuzzy.py::test_score_possible_match` — `"Acme Holdings"` vs `"Acme Group"` -> `0.50-0.75`.
- **Unit test:** `tests/test_fuzzy.py::test_categorize_score_thresholds` — verify all four categories at boundary values.

#### T5.3 — Implement `score_contact_match()` confidence scoring (DONE)
**File:** `src/bullhorn_mcp/fuzzy.py`
- `score_contact_match(query_first: str, query_last: str, candidate: dict) -> float` — score against `firstName`/`lastName` fields. Exact name match -> 1.0. Normalize and use SequenceMatcher on full name.
- Flag partial match when email differs (attach `"partial_match": true` in result dict upstream).
- **Unit test:** `tests/test_fuzzy.py::test_contact_exact_match` — same first and last -> `>= 0.95`.
- **Unit test:** `tests/test_fuzzy.py::test_contact_partial_match` — same name different email -> high score but caller flags partial.
- **Unit test:** `tests/test_fuzzy.py::test_contact_no_match` — different name -> `< 0.50`.

#### T5.4 — Add `find_duplicate_companies` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `name: str`, `website: str | None = None`, `phone: str | None = None`.
- Calls `client.search("ClientCorporation", query=f"name:{broad_terms}*", fields="id,name,status,phone", count=50)`.
- Applies `score_company_match` to each result.
- Filters results to score `>= 0.5`. Sorts descending by score.
- Returns `{"query": name, "matches": [...], "exact_match": bool}`.
- **Unit test:** `tests/test_server.py::test_find_duplicate_companies_exact` — mock search returning matching company, assert exact_match true.
- **Unit test:** `tests/test_server.py::test_find_duplicate_companies_likely` — mock search returning similar company, assert category "likely".
- **Unit test:** `tests/test_server.py::test_find_duplicate_companies_no_match` — mock empty search results, assert empty matches list.

#### T5.5 — Add `find_duplicate_contacts` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `first_name: str`, `last_name: str`, `client_corporation_id: int`.
- Calls `client.search("ClientContact", query=f"clientCorporation.id:{client_corporation_id}", fields="id,firstName,lastName,email,phone,clientCorporation", count=100)`.
- Applies `score_contact_match` to each result.
- Flags results where email differs as `"partial_match": true`.
- Returns `{"query": {...}, "matches": [...], "exact_match": bool}`.
- **Unit test:** `tests/test_server.py::test_find_duplicate_contacts_exact` — mock search, assert exact match detected.
- **Unit test:** `tests/test_server.py::test_find_duplicate_contacts_partial` — same name different email flagged as partial.
- **Unit test:** `tests/test_server.py::test_find_duplicate_contacts_no_match` — assert empty results.

### Sprint 5 End-to-End Tests
- `tests/test_fuzzy.py::test_sprint5_e2e_company_duplicate_detection` (DONE) — call `find_duplicate_companies("BNY")` with mocked search returning `"Bank of New York Mellon"`; assert response has category `"likely"`, confidence in `[0.75, 0.95]`, and `exact_match == false`.
- `tests/test_server.py::test_sprint5_e2e_contact_duplicate_flow` (DONE) — call `find_duplicate_contacts("John", "Smith", 123)` with mocked search; assert JSON matches structure from PRD section 10.

---

## Sprint 6: Update Records and Add Notes

**Tag:** v0.0.6

**What was delivered:** Added `update()` to `BullhornClient` (POST `/entity/{entity}/{id}` with JSON body, then GET for full record, returns `{changedEntityId, changeType, data}`). Added `add_note()` to `BullhornClient` (constructs Note payload with `personReference`+`commentingPerson` for `ClientContact` or `clientCorporation` for `ClientCorporation`, PUT `/entity/Note`, returns created Note). Added `update_record` MCP tool with label resolution and company reassignment guard that fires AFTER label resolution (blocks bypass via label "Company"). Added `add_note` MCP tool with entity validation. Updated `test_server_has_tools`. 163 tests passing (149 pre-existing + 5 new client tests + 9 new server tests).

**User stories:** US-12, US-13, US-14, US-15, US-16
**Goal:** Add `update()` and `add_note()` methods to `BullhornClient`. Add `update_record` and `add_note` MCP tools. Enforce company reassignment guard. Integrate field label resolution.

**Dependency:** Sprint 3 must be complete (requires `_request()` JSON body support). Sprint 2's `get_metadata()` is already available.

### Tasks

#### T6.1 — Add `update()` method to `BullhornClient` (DONE)
**File:** `src/bullhorn_mcp/client.py`
- `update(entity: str, entity_id: int, data: dict) -> dict` — POST to `/entity/{entity}/{entity_id}` with JSON body.
- Uses `_request()` with `json=data` parameter (extended in T3.1).
- After update, call `get(entity, entity_id)` to return full record.
- Returns `{"changedEntityId": entity_id, "changeType": "UPDATE", "data": dict}`.
- **Unit test:** `tests/test_client.py::test_update_returns_update_response` — mock POST and GET, assert combined dict returned.
- **Unit test:** `tests/test_client.py::test_update_raises_on_api_error` — mock 400, assert `BullhornAPIError`.

#### T6.2 — Add `update_record` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `entity: str`, `entity_id: int`, `fields: dict`.
- Guard: if `entity == "ClientContact"` and `"clientCorporation"` in `fields`, return error `"Company reassignment is not supported."` without calling API.
- Apply field label resolution: `get_metadata().resolve_fields(entity, fields)`. **Note:** `get_metadata()` is already implemented from Sprint 2.
- **Important:** The company reassignment guard must check for `clientCorporation` in the resolved fields (after label resolution), not just the input fields. Otherwise a caller could bypass the guard by using the label "Company" instead of the API name `clientCorporation`.
- Call `client.update(entity, entity_id, resolved_fields)`.
- Returns formatted JSON.
- **Unit test:** `tests/test_server.py::test_update_record_success` — mock POST+GET, assert returns updated record.
- **Unit test:** `tests/test_server.py::test_update_record_company_reassignment_blocked` — assert error returned without API call.
- **Unit test:** `tests/test_server.py::test_update_record_label_resolution` — mock meta endpoint, provide label key, assert API called with resolved name.
- **Unit test:** `tests/test_server.py::test_update_record_api_error` — assert `"ERROR:"` prefix returned.
- **Unit test:** `tests/test_server.py::test_update_record_company_reassignment_blocked_via_label` — provide `"Company"` label instead of `clientCorporation`, assert guard still triggers after resolution.

#### T6.3 — Add `add_note()` method to `BullhornClient` (DONE)
**File:** `src/bullhorn_mcp/client.py`
- `add_note(entity: str, entity_id: int, action: str, comments: str) -> dict` — constructs Note payload.
- For `ClientContact`: sets `personReference: {"id": entity_id}` and `commentingPerson: {"id": entity_id}`.
- For `ClientCorporation`: sets `clientCorporation: {"id": entity_id}`.
- Sets `action` and `comments` fields.
- PUT to `/entity/Note` using `_request()` with `json=payload` (extended in T3.1).
- After create, call `get("Note", changedEntityId)` to return full Note record.
- Returns `{"changedEntityId": int, "changeType": "INSERT", "data": dict}`.
- **Design note on `commentingPerson`:** The PRD (FR-7) states "sets `commentingPerson` to automate the NoteEntity association." In Bullhorn, setting `commentingPerson` on a Note auto-creates a NoteEntity link, which is a known pattern for ensuring the note appears on the correct entity's Notes tab. Using the contact's own ID here is consistent with the PRD's intent. If a different behaviour is needed (e.g. setting `commentingPerson` to the authenticated CorporateUser), this should be revisited during implementation with a real Bullhorn instance.
- **Unit test:** `tests/test_client.py::test_add_note_to_contact` — mock PUT `/entity/Note`, assert `personReference` set correctly.
- **Unit test:** `tests/test_client.py::test_add_note_to_company` — assert `clientCorporation` set correctly.
- **Unit test:** `tests/test_client.py::test_add_note_raises_on_api_error` — mock 400, assert `BullhornAPIError`.

#### T6.4 — Add `add_note` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `entity: str`, `entity_id: int`, `action: str`, `comments: str`.
- Validate `entity` is `"ClientContact"` or `"ClientCorporation"`; return error otherwise.
- Call `client.add_note(entity, entity_id, action, comments)`.
- Returns formatted JSON.
- **Unit test:** `tests/test_server.py::test_add_note_to_contact_success` — mock note creation, assert returns Note ID.
- **Unit test:** `tests/test_server.py::test_add_note_invalid_entity` — assert error for unsupported entity type.
- **Unit test:** `tests/test_server.py::test_add_note_api_error` — assert `"ERROR:"` prefix returned.

### Sprint 6 End-to-End Tests
- `tests/test_server.py::test_sprint6_e2e_update_then_note` — mock update POST/GET and note PUT; call `update_record("ClientContact", 54321, {"title": "CTO"})`; assert title updated; then call `add_note("ClientContact", 54321, "General Note", "Updated via test")`; assert Note ID returned. (DONE)

---

## Sprint 7: Bulk Import

**User stories:** US-3, US-9, US-10, US-11
**Goal:** Implement `bulk_import` orchestration. Create `bulk.py` module. Add `bulk_import` MCP tool. Handle on-the-fly company creation, consecutive error halting, and summary generation.

**Dependency:** Requires all previous sprints. Uses `client.create()` (Sprint 3), `client.resolve_owner()` (Sprint 4), `score_company_match`/`score_contact_match` from `fuzzy.py` (Sprint 5), and `get_metadata()` (Sprint 2).

### Tasks

#### T7.1 — Create `bulk.py` with `BulkImporter` class
**File:** `src/bullhorn_mcp/bulk.py` (new)
- `BulkImporter(client: BullhornClient, metadata: BullhornMetadata)` constructor.
- Internal state: `_consecutive_errors: int = 0`.
- `process(companies: list[dict], contacts: list[dict]) -> dict` — top-level method returning full result dict.
- Returns structure: `{"halted": bool, "summary": {...}, "details": {"companies": [...], "contacts": [...]}}`.

#### T7.2 — Implement company processing phase
**File:** `src/bullhorn_mcp/bulk.py`
- `_process_companies(companies: list[dict]) -> dict[str, int]` — returns map of `input_name -> bullhorn_id`.
- For each company:
  1. Call `find_duplicate_companies` logic (reuse `score_company_match` from fuzzy module against search results).
  2. If exact match (`>= 0.95`): record as `"existing"`, use existing ID.
  3. If likely/possible match: record as `"flagged"`, use existing ID (do not create), include match confidence.
  4. If no match: apply field label resolution via `metadata.resolve_fields()` (NFR-4), then call `client.create("ClientCorporation", resolved_data)`, record as `"created"`.
  5. On `BullhornAPIError`: increment `_consecutive_errors`. If `>= 3`: set `halted=True`, stop.
  6. On success: reset `_consecutive_errors = 0`.
- **Unit test:** `tests/test_bulk.py::test_process_companies_creates_new` — mock search (no results), mock create; assert status "created".
- **Unit test:** `tests/test_bulk.py::test_process_companies_uses_existing` — mock search returning exact match; assert status "existing", no create called.
- **Unit test:** `tests/test_bulk.py::test_process_companies_flags_likely_match` — mock search with likely match; assert status "flagged".
- **Unit test:** `tests/test_bulk.py::test_process_companies_halts_on_consecutive_errors` — mock three consecutive create failures; assert `halted=True` after third.

#### T7.3 — Implement contact processing phase
**File:** `src/bullhorn_mcp/bulk.py`
- `_process_contacts(contacts: list[dict], company_id_map: dict) -> list[dict]` — each contact may have `company_name` (string reference) or `clientCorporation` (with id).
- For each contact:
  1. Resolve company: look up `company_name` in `company_id_map`. If not found, search Bullhorn. If still not found, create company on-the-fly (US-3) and add to map.
  2. Set `clientCorporation: {"id": resolved_id}` in contact fields.
  3. Check owner: call `client.resolve_owner(contact["owner"])`. If ambiguous (returns list): record as `"flagged"` with the match list for user review — do NOT error or halt. This is correct per PRD FR-5 ("flag it and include it in the results for user review"). If owner not found (raises `ValueError`): record as `"failed"`.
  4. Run contact duplicate detection using `score_contact_match`.
  5. If exact match: record as `"existing"`.
  6. If no match: apply field label resolution via `metadata.resolve_fields()` (NFR-4), then call `client.create("ClientContact", ...)`, record as `"created"`.
  7. On `BullhornAPIError`: increment `_consecutive_errors`. If `>= 3`: halt.
  8. On success: reset `_consecutive_errors = 0`.
- **Unit test:** `tests/test_bulk.py::test_process_contacts_resolves_company_from_map` — assert company ID from previous phase used, no extra search.
- **Unit test:** `tests/test_bulk.py::test_process_contacts_creates_company_on_the_fly` — mock company search (no results), mock company create, mock contact create; assert both created.
- **Unit test:** `tests/test_bulk.py::test_process_contacts_skips_existing` — mock contact duplicate detection with exact match; assert status "existing".
- **Unit test:** `tests/test_bulk.py::test_process_contacts_flags_ambiguous_owner` — mock multiple CorporateUser results; assert status "flagged", not "failed".
- **Unit test:** `tests/test_bulk.py::test_process_contacts_fails_on_owner_not_found` — mock zero CorporateUser results (ValueError); assert status "failed".

#### T7.4 — Implement summary generation
**File:** `src/bullhorn_mcp/bulk.py`
- `_build_summary(company_details: list, contact_details: list) -> dict` — aggregates counts per status for both entity types.
- Summary structure per entity type: `{"created": int, "existing": int, "flagged": int, "failed": int}`.
- **Unit test:** `tests/test_bulk.py::test_build_summary_correct_counts` — provide mixed status list, assert all count fields correct.

#### T7.5 — Add `bulk_import` MCP tool
**File:** `src/bullhorn_mcp/server.py`
- Parameters: `companies: list[dict]`, `contacts: list[dict]`.
- Instantiate `BulkImporter(get_client(), get_metadata())`.
- Call `importer.process(companies, contacts)`.
- Returns formatted JSON.
- **Unit test:** `tests/test_server.py::test_bulk_import_success` — mock all sub-operations, assert summary structure correct.
- **Unit test:** `tests/test_server.py::test_bulk_import_halts_on_errors` — mock consecutive failures, assert halted flag in response.

### Sprint 7 End-to-End Tests
- `tests/test_bulk.py::test_sprint7_e2e_full_batch_import` — mock: company search (no results), company create, contact owner resolution, contact search (no results), contact create x2; call `BulkImporter.process(2 companies, 2 contacts)`; assert `summary.companies.created == 2`, `summary.contacts.created == 2`, `halted == False`, and `details` array has 4 entries.
- `tests/test_bulk.py::test_sprint7_e2e_halt_on_consecutive_errors` — mock 3 consecutive company creates to raise `BullhornAPIError`; assert `halted == True` and results up to failure are included.

---

## Sprint 8: CR1 — Fix title/occupation Field Mapping Bug — COMPLETE

**Tag:** v0.0.8
**Change request:** CR1.md
**User stories affected:** US-2, US-4, US-9, US-15

**What was delivered:** Fixed misleading `create_contact` docstring example (`"title"` → `"occupation"`). Added `FIELD_ALIASES` module-level constant to `metadata.py` with initial entry `{"ClientContact": {"job title": "occupation"}}`. Applied alias lookup in `resolve_fields()` before the dynamic metadata lookup, so "job title" resolves to `occupation` without a metadata round-trip and without touching `resolve_label_to_api()`. Added 4 new metadata tests (alias resolution, case-insensitivity, title salutation passthrough, entity isolation) and 1 server E2E test confirming the PUT payload contains `occupation` and not `title`. 182 tests passing.

**Root cause:** The `create_contact` docstring example uses `"title": "VP Engineering"` as the key for job title. Calling agents (e.g. Claude) follow this example and send `title` as the field key. `resolve_fields` attempts to resolve "title" as a display label, but Bullhorn's metadata does not map any label named "title" to `occupation`. The key therefore passes through unchanged as the raw API field `title`, which in Bullhorn is the salutation/name prefix (Mr, Ms, Dr, etc.) — not the job title. This causes contact creation to fail or silently set the wrong field.

**Fix scope (minimal):**
1. Fix the misleading docstring example in `create_contact`.
2. Add a hardcoded alias in `metadata.py` so "job title" resolves to `occupation` for ClientContact (covers NFR-4 / US-15 label resolution for this known problematic case).
3. `"title"` as a raw key continues to pass through unchanged (correct for callers who genuinely want to set the salutation field).

**CR1 item 4 — field mapping review:** All field passing in `create_company`, `create_contact`, `update_record` is dynamic (caller-supplied dict → label resolver → Bullhorn API). No fields are hardcoded in server.py except the docstring example. `add_note` constructs a fixed payload (action, comments, personReference/clientCorporation) which is correct per the Bullhorn Note entity schema. No further field mapping issues were found.

### Tasks

#### T8.1 — Fix `create_contact` docstring example
**File:** `src/bullhorn_mcp/server.py`
- Change the docstring example field from `"title": "VP Engineering"` to `"occupation": "VP Engineering"`.
- No logic changes.
- **Unit test:** No new test needed — this is a documentation fix. Existing `test_create_contact_success` already exercises the creation path.

#### T8.2 — Add hardcoded alias "job title" → "occupation" for ClientContact in `BullhornMetadata`
**File:** `src/bullhorn_mcp/metadata.py`
- Add a module-level constant `FIELD_ALIASES: dict[str, dict[str, str]]` — a map of `{entity: {alias_lower: api_name}}` for known problematic label aliases that Bullhorn's metadata does not reliably resolve at runtime.
- Initial entry: `{"ClientContact": {"job title": "occupation"}}`.
- In `resolve_fields()`, before the dynamic label lookup, check `FIELD_ALIASES` for the entity and key (lowercased). If a match is found, use the hardcoded API name.
- The `resolve_label_to_api()` method is **not** changed — it remains a pure metadata lookup. The alias override only applies in `resolve_fields()`.
- **Unit test:** `tests/test_metadata.py::test_resolve_fields_job_title_alias` — call `resolve_fields("ClientContact", {"job title": "VP Engineering"})` with no mock needed (alias lookup is pre-metadata); assert result key is `"occupation"`.
- **Unit test:** `tests/test_metadata.py::test_resolve_fields_title_passes_through` — call `resolve_fields("ClientContact", {"title": "Mr"})` with a mock metadata response that has no label "title"; assert key remains `"title"` (salutation passthrough is preserved).

### Sprint 8 End-to-End Tests
- `tests/test_server.py::test_sprint8_e2e_create_contact_occupation` — mock owner resolution, metadata (no "title" label), and ClientContact PUT/GET; call `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": {"id": 99}, "occupation": "VP of Engineering"})`; assert Bullhorn PUT payload contains `"occupation"` and does not contain `"title"`.

---

## Sprint 9: CR2 — Audit and Fix Auto-Injected Fields

**Tag:** v0.0.9
**Change request:** CR2.md
**User stories affected:** US-1, US-2, US-9, US-12

**Goal:** Audit `create_contact`, `create_company`, and `update_record` to confirm only caller-supplied fields reach the Bullhorn API. Remove any auto-injection found. Add payload-assertion tests that will catch this class of bug in future.

**Dependency:** All previous sprints complete.

**What was delivered:** Audit confirmed the current `fields: dict` pass-through pattern in `server.py`, `metadata.resolve_fields()`, and `client.create()`/`update()` is clean — no auto-injection exists in the code path. `DEFAULT_FIELDS` in `client.py` is used only by read operations (`search`, `query`, `get`) and does not affect write payloads. The only transformation in `create_contact` is normalising the `owner` string to `{"id": int}` (intentional). Added 8 new tests: `TestSprint9PayloadAudit` (4 tests asserting exact PUT/POST key sets for `create_contact`, `create_company`, `update_record`) and `TestSprint9E2E` (1 E2E test) in `test_server.py`; `TestSprint9FieldAudit` (3 tests covering `department` pass-through and no-key-injection guarantees for both entity types) in `test_metadata.py`. 190 tests passing.

**Audit findings:**
- `create_contact`: Only `owner` is transformed (string → `{"id": int}`). No other fields are added. Confirmed by `test_create_contact_payload_only_contains_caller_fields` and `test_create_contact_owner_normalised_not_injected`.
- `create_company`: Pure pass-through after label resolution. Confirmed by `test_create_company_payload_only_contains_caller_fields`.
- `update_record`: Pure pass-through after label resolution. Confirmed by `test_update_record_payload_only_contains_caller_fields`.
- `DEFAULT_FIELDS["ClientContact"]` contains `title` (salutation) for read responses only; never applied to write payloads.
- `department` field: No alias exists; passes through unchanged to Bullhorn which rejects it with a clear field error. This is correct behaviour — callers who mean `division` should use `division`. A `FIELD_ALIASES` entry was not added (no confirmed real-world evidence of systematic mislabelling).

### Background

CR2 reports that `create_contact` is sending fields the caller did not supply (e.g. `department`, which is not a valid ClientContact field — the correct field is `division`). CR1 resolved the `title`/`occupation` case; CR2 addresses the broader pattern.

Preliminary code review (Sprint 9 planning) shows the current `fields: dict` pass-through pattern in `server.py` and `metadata.resolve_fields()` appear clean. However, `DEFAULT_FIELDS["ClientContact"]` in `client.py` includes `title` (correct for reads), and subtle injection could occur if labels in `resolve_fields()` map a caller-supplied key to an unexpected API field. The tasks below verify this with tests and fix any issues found.

### Tasks

#### T9.1 — Audit `create_contact` payload construction
**Files:** `src/bullhorn_mcp/server.py`, `src/bullhorn_mcp/client.py`, `src/bullhorn_mcp/metadata.py`

Trace the complete path from `create_contact(fields)` to the Bullhorn PUT body:
1. `server.py`: validates `owner`/`clientCorporation` presence, normalises `owner` string → `{"id": int}`, calls `resolve_fields("ClientContact", contact_fields)`.
2. `metadata.py`: `resolve_fields()` iterates caller keys only — no new keys added.
3. `client.py`: `create()` sends `data` dict as JSON body unchanged.

Document every field in the PUT body relative to what the caller provided. Expected: only `owner` is transformed (string → `{"id": int}`); no other fields are added or removed.

If any injection is found (e.g. fields added from `DEFAULT_FIELDS`, from metadata iteration, or from tool parameter defaults), remove it so the PUT body equals exactly the caller-supplied fields after label resolution and `owner` normalisation.

**Note on `name` field:** Bullhorn requires `name` to be set explicitly via the API — it is not auto-computed from firstName/lastName as it is in the UI. CR26 enforces this: the MCP now always computes and injects `name = f"{firstName} {lastName}"` for both ClientContact and Candidate on create and on name-field updates. LLM-supplied `name` values are stripped and ignored.

- **Unit test:** `tests/test_server.py::test_create_contact_payload_only_contains_caller_fields` — call `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": {"id": 99}})` with a mock that captures the PUT JSON body; assert body keys are exactly `{"firstName", "lastName", "clientCorporation", "owner"}` and nothing else.
- **Unit test:** `tests/test_server.py::test_create_contact_owner_normalised_not_injected` — provide `owner: "Maryrose Lyons"` (name string); mock CorporateUser query returning single user; assert PUT body contains `owner: {"id": <resolved_id>}` and no extra keys.

#### T9.2 — Audit `create_company` payload construction
**Files:** `src/bullhorn_mcp/server.py`

Trace `create_company(fields)` → `resolve_fields("ClientCorporation", fields)` → `client.create("ClientCorporation", resolved)`.

Expected: resolved dict equals caller's input with label keys replaced by API names. No fields added.

- **Unit test:** `tests/test_server.py::test_create_company_payload_only_contains_caller_fields` — call `create_company({"name": "Acme", "status": "Prospect"})` with a mock capturing the PUT body; assert body keys are exactly `{"name", "status"}`.

#### T9.3 — Audit `update_record` payload construction
**Files:** `src/bullhorn_mcp/server.py`

Trace `update_record(entity, entity_id, fields)` → `resolve_fields(entity, fields)` → `client.update(entity, entity_id, resolved)`.

Expected: resolved dict equals caller's input after label resolution. No fields added.

- **Unit test:** `tests/test_server.py::test_update_record_payload_only_contains_caller_fields` — call `update_record("ClientContact", 1, {"occupation": "CTO"})` with a mock capturing the POST body; assert body is exactly `{"occupation": "CTO"}`.

#### T9.4 — Verify `DEFAULT_FIELDS` does not affect write payloads
**File:** `src/bullhorn_mcp/client.py`

Confirm `DEFAULT_FIELDS` is referenced only in `search()`, `query()`, and `get()` (read path) — not in `create()` or `update()`. These latter two methods receive a `data: dict` argument and pass it directly to `_request()` as the JSON body without consulting `DEFAULT_FIELDS`.

This is a documentation/verification task — no code change expected. If any read of `DEFAULT_FIELDS` is found in write paths, remove it.

**Note:** `DEFAULT_FIELDS["ClientContact"]` includes `title` (salutation). This is correct for GET responses but must not appear in CREATE/UPDATE payloads unless the caller explicitly provides it. Tests T9.1–T9.3 will catch this if it occurs.

#### T9.5 — Fix any auto-injected fields found
**Files:** As applicable from T9.1–T9.4

If any audit step reveals fields being added to the payload beyond what the caller provided:
- Remove the injection.
- Document what was found and how it was resolved in the sprint's "What was delivered" section (to be filled in after completion, following the pattern of Sprint 8).

If no injection is found, document that conclusion explicitly.

#### T9.6 — Validate field names sent to Bullhorn against entity schema
**File:** `src/bullhorn_mcp/metadata.py`

The CR2 root cause may be that `metadata.resolve_fields()` is resolving a caller-supplied label (e.g. "Department") to an invalid ClientContact API field. Verify:
1. If a caller supplies `{"department": "Engineering"}`, `resolve_fields("ClientContact", ...)` checks if "department" is a known display label. If Bullhorn's metadata returns a field whose label is "Department" but whose API name is also not a valid ClientContact field (or maps to the wrong field), the label resolution could silently send a bad field name.
2. The fix is: `resolve_fields()` already passes through unknown keys unchanged. If "department" does not match any label in ClientContact metadata, it passes through as `"department"` — and Bullhorn will reject it with a field validation error. This is the correct behaviour; the tool should not silently drop unknown fields.
3. Add a `FIELD_ALIASES` entry for `ClientContact` mapping `"department"` → `"division"` if this is a known problematic alias (similar to `"job title"` → `"occupation"` in Sprint 8). Only add this alias if there is clear evidence from real usage that the mapping is needed — do not add it speculatively.

- **Unit test:** `tests/test_metadata.py::test_resolve_fields_unknown_key_passes_through` — call `resolve_fields("ClientContact", {"department": "Engineering"})` with a mock metadata response that has no "department" label; assert key passes through as `"department"` unchanged.

### Sprint 9 End-to-End Tests

- `tests/test_server.py::test_sprint9_e2e_minimal_create_contact_payload` — mock owner resolution (by ID, no CorporateUser query), mock ClientContact PUT (capture body), mock GET retrieve; call `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": {"id": 99}})`; assert PUT body contains exactly `{"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": {"id": 99}}` and response has `changedEntityId`.

---

## Sprint 10: CR3 — Fix Broken Owner Name Resolution and Department Field Leak

**Tag:** v0.0.10
**Change request:** CR3.md
**User stories affected:** US-2, US-3, US-4, US-5, US-9, US-10, US-11

**Goal:** Fix `resolve_owner()` so that providing a consultant name (e.g. "Beau Warren") reliably resolves to a CorporateUser ID. Ensure no CorporateUser data leaks into the ClientContact creation payload. Fix `bulk.py` to handle `BullhornAPIError` from owner resolution gracefully (per NFR-3).

**Dependency:** All previous sprints complete.

**What was delivered:** Removed `department` from the CorporateUser query fields in `resolve_owner()` (`client.py`) — changed `fields="id,firstName,lastName,email,department"` to `fields="id,firstName,lastName,email"`. This prevents `BullhornAPIError` on Bullhorn instances where `department` is not a valid queryable CorporateUser field, restoring owner name resolution. Extended `_process_single_contact()` in `bulk.py` to catch `BullhornAPIError` from `resolve_owner` (previously only `ValueError` was caught), marking the contact as `"failed"` and counting toward the consecutive-error halt threshold rather than aborting the entire batch. Added 5 new tests: `test_resolve_owner_query_does_not_include_department`, `test_resolve_owner_single_match_returns_id_only` (in `test_client.py`); `test_process_contact_owner_api_error_is_caught`, `test_process_contact_owner_api_error_counts_toward_halt` (in `test_bulk.py`); `test_sprint10_e2e_create_contact_owner_name_no_leak` (in `test_server.py`). 195 tests passing.

---

### Root Cause Analysis

**Issue 1 — Owner name not resolved:**
`resolve_owner()` in `client.py` queries CorporateUser with `fields="id,firstName,lastName,email,department"`. In some Bullhorn instances, `department` is not a valid queryable field on CorporateUser. When this is the case, the Bullhorn API returns a non-200 response, `_request()` raises `BullhornAPIError`, and `resolve_owner()` propagates it upward without catching it. In `create_contact` the error is caught and returned as `"ERROR: ..."` — the contact is never created. In `bulk.py`, `_process_single_contact` only catches `ValueError` from `resolve_owner`, so a `BullhornAPIError` propagates all the way to `bulk_import()` and aborts the entire batch rather than marking just that contact as failed.

**Issue 2 — `department` field in ClientContact payload:**
`resolve_owner()` correctly returns `{"id": results[0]["id"]}` for a single match and only the `owner` key is updated in `contact_fields`. The current code does not merge the full CorporateUser record into the payload. However, if `department` is a valid CorporateUser field in this Bullhorn instance and is present in query results, the risk of data leakage is inherent in including it in the query at all. Removing `department` from the query eliminates the possibility of it appearing anywhere in the resolution path. For the disambiguation (multiple-match) case, `email` alone is sufficient for disambiguation — `department` is not needed.

---

### Tasks

#### T10.1 — Remove `department` from `resolve_owner` CorporateUser query fields
**File:** `src/bullhorn_mcp/client.py`

Change the `fields` argument in the `resolve_owner` CorporateUser query from `"id,firstName,lastName,email,department"` to `"id,firstName,lastName,email"`.

**Rationale:** `department` is not reliably present as a queryable CorporateUser field across all Bullhorn instances. Removing it prevents query failures and eliminates any possibility of `department` data entering the resolution path. `email` is sufficient for disambiguation when multiple users match the same name.

- **Unit test:** `tests/test_client.py::test_resolve_owner_query_does_not_include_department` — mock the CorporateUser query endpoint; after calling `resolve_owner("Beau Warren")`, assert the `fields` query parameter sent to Bullhorn does not include `"department"`.
- **Unit test:** `tests/test_client.py::test_resolve_owner_single_match_returns_id_only` — mock CorporateUser query returning one user with multiple fields (id, firstName, lastName, email); assert `resolve_owner` returns exactly `{"id": <user_id>}` and nothing else.

#### T10.2 — Handle `BullhornAPIError` from `resolve_owner` in `bulk.py`
**File:** `src/bullhorn_mcp/bulk.py`

In `_process_single_contact`, extend the try/except around `client.resolve_owner()` to also catch `BullhornAPIError`. On `BullhornAPIError`, increment `_consecutive_errors`, return status `"failed"` with the error message, and check if `_consecutive_errors >= 3` to determine `halted`. This is consistent with how other `BullhornAPIError` cases are handled in the bulk importer, and satisfies NFR-3 (resilience to individual record failures).

Current code:
```python
try:
    owner_result = self.client.resolve_owner(owner_raw)
except ValueError as e:
    return (
        {"input_name": input_name, "status": "failed", "error": str(e), "company_id": company_id_value},
        False,
    )
```

Required change: also catch `BullhornAPIError` from `resolve_owner`, increment `_consecutive_errors`, and return `({"status": "failed", ...}, self._consecutive_errors >= 3)`.

- **Unit test:** `tests/test_bulk.py::test_process_contact_owner_api_error_is_caught` — mock `resolve_owner` to raise `BullhornAPIError`; assert `_process_single_contact` returns `status="failed"` and does not raise.
- **Unit test:** `tests/test_bulk.py::test_process_contact_owner_api_error_counts_toward_halt` — mock `resolve_owner` to raise `BullhornAPIError` three consecutive times; assert third call returns `halted=True`.

#### T10.3 — Add create_contact E2E test confirming no CorporateUser data in payload
**File:** `tests/test_server.py`

Add a test that calls `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": "Beau Warren"})` with:
- A mocked CorporateUser query returning one user: `{"id": 42, "firstName": "Beau", "lastName": "Warren", "email": "beau@example.com"}` (no `department` field).
- A mocked ClientContact PUT endpoint capturing the JSON body.
- A mocked ClientContact GET for the created record.

Assert:
1. The ClientContact PUT body contains `"owner": {"id": 42}` — not the full CorporateUser record.
2. The PUT body does not contain `"department"`, `"firstName"` (from CorporateUser), `"lastName"` (from CorporateUser), or `"email"` (from CorporateUser).
3. The response contains `changedEntityId`.

- **Unit test:** `tests/test_server.py::test_sprint10_e2e_create_contact_owner_name_no_leak` — as described above.

### Sprint 10 End-to-End Tests

- `tests/test_server.py::test_sprint10_e2e_create_contact_owner_name_no_leak` — described in T10.3 above. Verifies the complete resolution path: name string → CorporateUser query (without `department`) → `{"id": int}` → ClientContact create payload with no CorporateUser data leakage.

---

## Sprint 11: CR4 — Fix Incorrect Title Field in Docstrings — COMPLETE

**Tag:** v0.0.11

**What was delivered:** Fixed two docstring errors where `title` was incorrectly used to mean job title for ClientContact:
- `update_record` docstring example changed from `{"title": "CTO"}` to `{"occupation": "CTO"}`.
- `list_contacts` docstring example changed from `title:Manager` to `occupation:Manager` in the Lucene query example.
Added `TestSprint11DocstringRegression` in `test_server.py` with 3 regression guards to prevent recurrence. 198 tests passing.

**User stories addressed:** US-12, US-15

---

## Sprint 12: CR6 — Investigate and Fix title Field Injection in update_record — COMPLETE

**Tag:** v0.0.12
**Change request:** CR6.md
**User stories affected:** US-12, US-13, US-15

**What was delivered:** Full execution-path audit of `update_record` found NO code-level injection. Specifically: `server.py` `update_record` passes `fields: dict` directly to `get_metadata().resolve_fields()` with no additions; `metadata.py` `resolve_fields()` iterates only over input keys, never adds new keys; `client.py` `update()` passes `data` directly to `_request("POST", ...)` without mutation; `client.py` `_request()` passes the `json` argument directly to httpx without mutation; `DEFAULT_FIELDS["ClientContact"]` (which contains `title`) is referenced only in read paths (`search()`, `query()`, `get()`), never in `update()` or `create()`. Root cause: the injection originates from the calling agent, not from MCP server code. Added `TestSprint12TitleInjectionRegression` in `test_server.py` with 3 regression tests that capture the raw HTTP POST body via `respx`. 201 tests passing.

---

## Sprint 13: CR7 — Strip title From ClientContact Write Payloads and Log Warning

**Tag:** v0.0.13
**Change request:** CR7.md
**User stories affected:** US-2, US-12, US-15

**Goal:** After Sprint 12 removes the active injection, add defense-in-depth: if `title` ever reaches a ClientContact write payload (from a calling agent that misunderstands the field), strip it silently with a logged warning and a `warnings` array in the response. This prevents Bullhorn from rejecting the operation while communicating the issue to the caller.

**Dependency:** Sprint 12 must be complete (removes the active injection; this sprint adds the guard).

**What was delivered:** Added `_logger = logging.getLogger(__name__)` and `_strip_contact_title(fields, entity)` helper to `server.py`. The helper strips `"title"` from ClientContact write payloads, logs a `WARNING`, and returns a `(cleaned_fields, warnings_list)` tuple. Applied the helper in `create_contact` (after `resolve_fields`, before `client.create()`) and in `update_record` (after the company-reassignment guard, before `client.update()`). When warnings are present, the JSON response includes a `"warnings"` array. Non-ClientContact entities and read paths are unaffected. Confirmed `DEFAULT_FIELDS["ClientContact"]` still includes `"title"` for read operations (no change needed). Added `TestSprint13TitleStripping` in `test_server.py` with 6 tests (create with title, create without title, update with title, update for non-ClientContact, update with occupation, E2E). 207 tests passing.

---

### Background

Even after the Sprint 12 fix removes the schema-level injection, callers may still send `title` meaning "job title" (a documented misunderstanding addressed in CR1/CR4). Rather than silently failing with a Bullhorn API error, the MCP should strip the field and warn. The chosen approach (Option C from CR7) avoids permanently hiding the real `title` (salutation) field behind an alias.

**Important:** This guard applies only to ClientContact write payloads. Other entities (e.g. JobOrder) have a valid writable `title` field.

---

### Tasks

#### T13.1 — Add `_strip_contact_title(fields: dict) -> tuple[dict, list[str]]` utility
**File:** `src/bullhorn_mcp/server.py` (or a shared helper)

A small function that:
- Takes `fields: dict` and `entity: str`.
- If `entity == "ClientContact"` and `"title"` is in `fields`: removes it, appends a warning string, logs a `logging.warning(...)`.
- Returns `(cleaned_fields, warnings_list)`.

Warning message: `"Field 'title' was stripped from the ClientContact payload. Use 'occupation' for job title or 'namePrefix' for salutation."`

This function is called in both `create_contact` and `update_record` **after** field label resolution (so that label-resolved keys are also checked).

#### T13.2 — Apply title stripping in `create_contact`
**File:** `src/bullhorn_mcp/server.py`

After `resolve_fields("ClientContact", fields)` and before calling `client.create()`:
- Call `_strip_contact_title(resolved_fields, "ClientContact")`.
- If `warnings` is non-empty, include `"warnings": warnings` in the response dict returned to the caller.

- **Unit test:** `tests/test_server.py::test_create_contact_title_stripped_with_warning` — call `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}, "owner": {"id": 99}, "title": "CTO"})` with a mock capturing the PUT body; assert PUT body does not contain `"title"`, and response contains `"warnings"` with the expected message.
- **Unit test:** `tests/test_server.py::test_create_contact_no_warning_without_title` — call without `title`; assert response does not contain `"warnings"` key.

#### T13.3 — Apply title stripping in `update_record`
**File:** `src/bullhorn_mcp/server.py`

After `resolve_fields(entity, fields)` and before calling `client.update()`:
- Call `_strip_contact_title(resolved_fields, entity)` — only strips if entity is ClientContact.
- If `warnings` is non-empty, include `"warnings": warnings` in the response dict.

- **Unit test:** `tests/test_server.py::test_update_record_title_stripped_with_warning` — call `update_record("ClientContact", 1, {"title": "VP"})` with a mock capturing the POST body; assert POST body does not contain `"title"`, and response contains `"warnings"`.
- **Unit test:** `tests/test_server.py::test_update_record_joborder_title_not_stripped` — call `update_record("JobOrder", 1, {"title": "Senior Engineer"})` with a mock; assert POST body contains `"title": "Senior Engineer"` (not stripped for non-ClientContact entities).
- **Unit test:** `tests/test_server.py::test_update_record_occupation_no_warning` — call `update_record("ClientContact", 1, {"occupation": "VP"})`; assert no `"warnings"` in response.

#### T13.4 — Confirm `DEFAULT_FIELDS` read paths are unaffected
**File:** `src/bullhorn_mcp/client.py`

Verify (read-only audit) that `DEFAULT_FIELDS["ClientContact"]` continues to include `title` for GET/search/query responses. `_strip_contact_title` only applies in write paths; read operations must not be modified.

No code change expected. Document the confirmation in the "What was delivered" section.

### Sprint 13 End-to-End Tests

- `tests/test_server.py::test_sprint13_e2e_create_contact_title_stripped` — mock owner resolution (by ID), metadata (resolves nothing new), ClientContact PUT (capture body), ClientContact GET; call `create_contact({"firstName": "Conor", "lastName": "Warren", "clientCorporation": {"id": 1}, "owner": {"id": 42}, "title": "CEO"})`; assert PUT body lacks `"title"`, response has `changedEntityId` and `warnings` array containing the expected message.

---

## Sprint 14: CR5 — Add Duplicate Check to create_contact Before Creation

**Tag:** v0.0.14
**Change request:** CR5.md
**User stories affected:** US-2, US-7

**Goal:** Add a pre-creation duplicate check to `create_contact` so that callers who retry after a (transient or bug-induced) error do not silently create duplicate contacts. Reuse the existing `score_contact_match` logic already used in `bulk_import`.

**Dependency:** Sprints 12 and 13 must be complete (the duplicates described in CR5 were caused by the title injection fixed in those sprints; this sprint adds a guard so retries are safe regardless of root cause).

---

### Background

During real usage, `create_contact` calls failed with `"Invalid field 'title'"` errors (the bug addressed in CR6/CR7). Bullhorn partially persisted the records before returning the error. When callers retried, they created additional duplicate contacts (IDs 170841, 170842, 170843). A pre-creation duplicate check would have caught the second and third attempts.

`bulk_import` already performs this check via `score_contact_match`. `create_contact` should do the same so individual creation is equally safe.

**Important:** `bulk_import` is **not** affected by this sprint. It calls `client.create()` directly (not `create_contact`) and manages its own duplicate detection.

---

### Tasks

#### T14.1 — Add duplicate detection before creation in `create_contact`
**File:** `src/bullhorn_mcp/server.py`

After resolving the owner and stripping `title` (Sprints 12–13), and before calling `client.create("ClientContact", ...)`:

1. Extract `clientCorporation.id` from the resolved fields.
2. Extract `firstName` and `lastName` from the resolved fields.
3. Call `client.search("ClientContact", query=f"clientCorporation.id:{corp_id}", fields="id,firstName,lastName,email,phone,clientCorporation", count=100)`.
4. Score each result with `score_contact_match(firstName, lastName, candidate)` from `fuzzy.py`.
5. Find the highest-scoring match.

Decision logic:
- **Score >= 0.95 (exact):** Return without creating. Response: `{"duplicate_found": True, "match": {"confidence": score, "category": "exact", "record": {...}}, "message": "A contact matching this name already exists at this company. Use update_record to modify the existing record, or set force=True to create regardless."}`.
- **Score 0.50–0.95 (likely/possible):** Return without creating. Response: same shape but `category` reflects the confidence band, with message asking caller to confirm.
- **No match:** Proceed with `client.create()` as normal.

- **Unit test:** `tests/test_server.py::test_create_contact_blocks_on_exact_duplicate` — mock contact search returning a contact with the same name at the same company; call `create_contact(...)` without `force=True`; assert response contains `duplicate_found: true`, no PUT call made.
- **Unit test:** `tests/test_server.py::test_create_contact_blocks_on_near_duplicate` — mock search returning a near-match (score 0.50–0.95); assert `duplicate_found: true` with appropriate category, no PUT call made.
- **Unit test:** `tests/test_server.py::test_create_contact_proceeds_when_no_duplicate` — mock search returning no matches; assert PUT called and `changedEntityId` in response.

#### T14.2 — Add `force: bool = False` parameter to `create_contact`
**File:** `src/bullhorn_mcp/server.py`

Add `force: bool = False` as an optional parameter to `create_contact`. When `force=True`, skip the duplicate check (step T14.1) entirely and proceed directly to `client.create()`.

Update the `create_contact` docstring to document the `force` parameter.

- **Unit test:** `tests/test_server.py::test_create_contact_force_bypasses_duplicate_check` — mock search (would return a duplicate if consulted), but pass `force=True`; assert no search call is made (or its result is ignored) and PUT is called.

#### T14.3 — Handle missing `clientCorporation` gracefully in duplicate check
**File:** `src/bullhorn_mcp/server.py`

If `clientCorporation` is absent from `fields` (already validated earlier in `create_contact`), the duplicate check cannot run. This should not happen in practice because `create_contact` already returns an error if `clientCorporation` is missing. Confirm the existing validation covers this before the duplicate check path is reached. No new validation needed.

### Sprint 14 End-to-End Tests

- `tests/test_server.py::test_sprint14_e2e_create_contact_duplicate_blocked` — mock: CorporateUser query (owner by name), ClientContact search (returns existing contact with same name/company), no PUT mock; call `create_contact({"firstName": "Conor", "lastName": "Warren", "clientCorporation": {"id": 10666}, "owner": "Beau Warren"})`; assert response has `duplicate_found: true`, `match.record.id` is the existing contact ID, no creation occurred.

- `tests/test_server.py::test_sprint14_e2e_create_contact_force_creates_despite_duplicate` — mock: CorporateUser query, ClientContact search (returns existing), ClientContact PUT, ClientContact GET; call `create_contact({..., "force": True})`; assert PUT is called and `changedEntityId` is in response.

### What was delivered

- `create_contact` in `src/bullhorn_mcp/server.py` gains a `force: bool = False` parameter.
- Before calling `client.create()`, the tool searches for existing ClientContact records at the same company and scores each with `score_contact_match`. If the best score is >= 0.50, it returns a `duplicate_found` response (with confidence, category, and the matching record) instead of creating. `force=True` bypasses this entirely.
- A search failure during the duplicate check is non-fatal — creation proceeds as normal.
- `bulk_import` is unaffected (it calls `client.create()` directly with its own dedup logic).
- Sprint 13 E2E test updated to mock the new search call (returning empty results) so it continues to pass.
- 7 new tests added in `TestSprint14DuplicateCheck`: exact duplicate blocked, near-duplicate blocked, no duplicate proceeds, force bypasses check, search failure is non-fatal, E2E duplicate blocked, E2E force creates despite duplicate.
- Total: 214 tests passing, tagged v0.0.14.

---

## Sprint 15: CR8 — Add HTTP Transport Mode for Remote Hosting — COMPLETE

**Tag:** v0.0.15
**Change request:** CR8.md
**User stories:** US-22 (new — see PRD.md FR-11)

**What was delivered:** Added `os` import to `server.py`. Four module-level variables (`_transport_mode`, `_port`, `_default_host`, `_host`) are read from env at import time and passed to `FastMCP(host=_host, port=_port, ...)`. `HOST` env var is read with `_default_host` as fallback (0.0.0.0 in http mode, 127.0.0.1 in stdio). `main()` uses `_transport_mode` (not re-reading env) to call `mcp.run(transport="streamable-http")` for HTTP or `mcp.run()` for stdio; any other value raises `ValueError`. Added `uvicorn>=0.30.0` to `pyproject.toml` dependencies. Updated `.env.example` with commented-out `MCP_TRANSPORT`, `PORT`, `HOST`. Added `## Hosted Deployment` section and extended the Environment Variables table in `README.md`. Added 6 tests in `TestSprint15HttpTransport` — dispatch tests use `patch.object(server, "_transport_mode", ...)` (not env patching) because `main()` reads the module-level var. Port/host tests use `importlib.reload`. 220 tests passing.

**Review cycle learnings:**
- `main()` must use module-level `_transport_mode` (not re-read `os.environ`) to stay consistent with the host/port already baked into `FastMCP()` at import time. Mixing import-time and runtime env reads creates silent misconfiguration.
- Tests for `main()` dispatch must patch `server._transport_mode` directly (via `patch.object`), not `os.environ`, since transport is resolved at import. Tests that need to verify import-time env reading (port, host) require `importlib.reload`.

**Dependency:** All previous sprints complete.

---

### Background

The server currently uses stdio transport exclusively. Claude.ai (web), ChatGPT, and any remotely-hosted AI client require an HTTP endpoint. Without this change the server cannot be deployed on infrastructure (Proxmox, Azure, etc.) and exposed via a Cloudflare tunnel for multi-user access.

`FastMCP` already supports `streamable-http` transport natively via `mcp.run(transport="streamable-http")`. Port and host are configured at `FastMCP` construction time via `port=` and `host=` kwargs. The implementation therefore requires reading env vars during server initialisation and passing them to `FastMCP(...)`.

`uvicorn` is required by the SDK's HTTP transport but is absent from `pyproject.toml`.

---

### Tasks

#### T15.1 — Add `uvicorn` to `pyproject.toml` (DONE)
**File:** `pyproject.toml`

Add `"uvicorn>=0.30.0"` to the main `dependencies` list alongside `mcp`, `httpx`, and `python-dotenv`.

No new tests — uvicorn availability is implicitly validated when the HTTP-mode server tests exercise `mcp.run(transport="streamable-http")`.

#### T15.2 — Read transport env vars and pass to `FastMCP` constructor in `server.py` (DONE)
**File:** `src/bullhorn_mcp/server.py`

Read the following environment variables at module load time, before the `mcp = FastMCP(...)` call:

- `MCP_TRANSPORT` — `"stdio"` (default) or `"http"`. Any other value should raise a `ValueError` at startup with a clear message listing valid options.
- `PORT` — integer, default `8000`. Cast with `int(os.environ.get("PORT", 8000))`.
- `HOST` — default `"0.0.0.0"` when `MCP_TRANSPORT=http`, `"127.0.0.1"` when stdio (stdio host is irrelevant but should match current FastMCP default to avoid side-effects). Since the FastMCP default is `"127.0.0.1"`, only override host to `"0.0.0.0"` in HTTP mode.

Pass `port=port` and `host=host` to `FastMCP(...)` so that `run_streamable_http_async` picks them up from `mcp.settings`.

Update `main()`:

```python
def main():
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport == "http":
        _logger.info("Starting Bullhorn MCP server in HTTP mode on %s:%s", _host, _port)
        mcp.run(transport="streamable-http")
    elif transport == "stdio":
        mcp.run()
    else:
        raise ValueError(f"Unknown MCP_TRANSPORT '{transport}'. Valid values: stdio, http")
```

Add `import os` to the server module imports.

Log the active transport and port on startup (INFO level) so it is immediately clear which mode is running.

Unit tests:
- `tests/test_server.py::test_main_stdio_default` — patch `os.environ` with no `MCP_TRANSPORT`; mock `mcp.run`; call `main()`; assert `mcp.run` called with no `transport` kwarg (or `transport="stdio"` — verify which path is taken).
- `tests/test_server.py::test_main_http_transport` — patch `os.environ` with `MCP_TRANSPORT=http`; mock `mcp.run`; call `main()`; assert `mcp.run` called with `transport="streamable-http"`.
- `tests/test_server.py::test_main_invalid_transport` — patch `os.environ` with `MCP_TRANSPORT=grpc`; call `main()`; assert `ValueError` raised with message including `"grpc"`.
- `tests/test_server.py::test_fastmcp_port_configured_from_env` — patch `os.environ` with `PORT=9999`; re-import (or use importlib.reload) so module-level env reading runs; assert `mcp.settings.port == 9999`.

**Note on module-level env reading:** The `mcp = FastMCP(...)` call at module level means `PORT`/`HOST` are read once at import time. Tests that need to vary these values should either mock at module level before import or use `importlib.reload`. The test for `PORT` configuration should use the latter pattern — document this in the test comment.

#### T15.3 — Update `.env.example` (DONE)
**File:** `.env.example`

Append the following block after the existing optional URL overrides:

```
# Transport mode (stdio for local Claude Desktop/Code, http for hosted deployment)
# MCP_TRANSPORT=stdio

# HTTP mode settings (only used when MCP_TRANSPORT=http)
# PORT=8000
# HOST=0.0.0.0
```

No tests — this is a documentation file.

#### T15.4 — Update `README.md` with Hosted Deployment section (DONE)
**File:** `README.md`

Add a new top-level section `## Hosted Deployment` after the existing local client configuration sections. The section should cover:

1. **Prerequisites:** `MCP_TRANSPORT=http` and `PORT` env vars; ensure `uvicorn` is installed (it is if installed from `pyproject.toml`).
2. **Running the server:** command to start in HTTP mode, confirming it binds on the configured port.
3. **Reverse proxy / tunnel:** note that a reverse proxy or Cloudflare Tunnel should expose the port over HTTPS.
4. **Connecting clients:** Claude.ai and ChatGPT connect via the public HTTPS URL (e.g. `https://bullhorn-mcp.example.com/mcp`) in their connector/tool settings.

No tests — this is documentation.

---

### Sprint 15 End-to-End Tests

- `tests/test_server.py::test_sprint15_e2e_http_mode_startup` — patch `MCP_TRANSPORT=http` and `PORT=8001` in env; mock `mcp.run`; call `main()`; assert `mcp.run` was called with `transport="streamable-http"` and that `mcp.settings.port` equals `8001` (verifying the port env var propagated to FastMCP at construction time).

---

## Full Regression Test Suite (All Sprints Complete)

After all sprints are implemented, run the complete test suite:

```bash
.venv/bin/pytest
```

Expected: all pre-existing tests pass unchanged (US-21 / FR-10) plus all new tests introduced in Sprints 1-15.

Key regression checks:
- `tests/test_server.py` — all existing `list_jobs`, `list_candidates`, `get_job`, `get_candidate`, `search_entities`, `query_entities` tests pass.
- `tests/test_client.py` — all existing `search`, `query`, `get` tests pass.
- `tests/test_auth.py` — all auth flow tests pass unchanged.
- `tests/test_config.py` — all config tests pass unchanged.

---

## Dependency Notes

- **Sprint 15 introduces one new third-party dependency:** `uvicorn>=0.30.0`, required by the MCP SDK's `streamable-http` transport. All other sprints (1-14) have no new third-party packages — fuzzy matching uses Python's built-in `difflib.SequenceMatcher` and HTTP mocking uses `respx`.
- Sprints 1 and 2 are independent and complete.
- Sprint 3 is the foundation for all write operations (extends `_request()`, adds `create()`).
- Sprint 4 depends on Sprint 3 (`create()` method, `_request()` JSON body support).
- Sprint 5 has no direct dependency on Sprints 3-4 (fuzzy module is standalone), but the MCP tools use `client.search()` which already exists. Can be developed in parallel with Sprint 4.
- Sprint 6 depends on Sprint 3 (`_request()` JSON body support for `update()` and `add_note()`).
- Sprint 7 depends on all previous sprints (orchestrates create, duplicate detection, owner resolution, metadata, and field label resolution).
- Sprint 8 is a standalone bug fix; it depends on Sprint 2 (metadata module) and Sprint 4 (create_contact tool) but does not block or depend on Sprint 7.
- Sprint 16 depends on Sprint 15 (fixes its regressions) and introduces CR9 infrastructure used by Sprint 17.
- Sprint 17 depends on Sprint 16 (CR9's `identity.py` and `IdentityResolutionError`).
- Sprint 18 depends on Sprint 17 (replaces the single-slot cache introduced in Sprint 16; all Sprint 17 callers of `resolve_caller()` are unaffected — signature unchanged).

---

## Sprint 16: Fix Sprint 15 Test Regressions + CR9 Identity Resolution — COMPLETE

**Tag:** v0.0.16
**Change requests:** CR9.md (new); fixes Sprint 15 regressions
**User stories:** None directly (CR9 is infrastructure; no user stories are modified in this sprint)
**Dependency:** Sprint 15 complete

**What was delivered:**
- Fixed 4 Sprint 15 test regressions caused by FastMCP 3.x API changes + post-tag Entra OIDC commits:
  - `test_server_has_tools` — switched from removed `_tool_manager._tools` to `asyncio.run(mcp.list_tools())`.
  - `test_main_http_transport` — updated assertion to include `host=ANY, port=ANY` kwargs.
  - `test_fastmcp_port_configured_from_env` — assert `_port` module-level var instead of removed `mcp.settings.port`.
  - `test_sprint15_e2e_http_mode_startup` — mock `OIDCProxy` to prevent real HTTP calls during reload; assert `_port` var; include host/port in `mcp.run` assertion; wrap restore reload in `patch.dict(MCP_TRANSPORT=stdio)` to guard against stale env.
- Created `src/bullhorn_mcp/identity.py` with `IdentityResolutionError` and `resolve_caller(client)`. `get_access_token` is a module-level import so tests patch `bullhorn_mcp.identity.get_access_token` (use site). Resolves authenticated user's email from Entra JWT claims → Bullhorn CorporateUser query. Module-level cache (single-user process assumption). `_reset_caller_cache()` helper for test isolation.
- Created `tests/test_identity.py` with 9 tests covering all acceptance criteria from CR9. The `fields` query-param assertion uses `parse_qs` on the parsed URL, not a full-URL substring check.
- 229 tests passing (220 pre-existing fixed + 9 new identity tests).
- Review learnings: always patch at the use site (`bullhorn_mcp.identity.get_access_token`), not the definition site; restore reloads that touch HTTP mode must pin `MCP_TRANSPORT=stdio` explicitly.

### Background

Two independent work items are bundled here because both are small and the regression fixes are prerequisites for a clean baseline before adding new capability.

**Regression fixes** — Four Sprint 15 tests broke after post-tag Entra OIDC commits (see regression note in Current Status). The tests must be fixed so they accurately reflect the current server behaviour before new code is added.

**CR9** — The server authenticates users via Microsoft Entra but does not use the authenticated identity anywhere. CR9 adds a new module (`identity.py`) with `resolve_caller()` which extracts the user's email from the Entra ID token and resolves it to a Bullhorn CorporateUser record. The resolved identity is cached per server process. This is infrastructure only — no existing tools are changed in this sprint.

### Tasks

#### T16.1 — Fix `test_server_has_tools` (Sprint 15 regression)
**File:** `tests/test_server.py`

FastMCP removed the `_tool_manager._tools` internal attribute. Update the test to use the current FastMCP public API for listing registered tools.

First, inspect the FastMCP object at runtime (e.g. `dir(server.mcp)`) to find the correct public attribute or method. Likely candidates: `mcp.list_tools()` (async) or a tools dict accessible via a public attribute. Confirm by reading the installed FastMCP source.

Update `test_server_has_tools` to assert the same set of 16 tool names using the correct API.

- **Unit test:** `tests/test_server.py::TestMCPServerSetup::test_server_has_tools` — must pass after fix; still asserts all 16 registered tool names.

#### T16.2 — Fix `test_main_http_transport` (Sprint 15 regression)
**File:** `tests/test_server.py`

The `main()` implementation was updated: `mcp.run()` is now called with `host=` and `port=` kwargs in addition to `transport=`. The test asserted `mock_run.assert_called_once_with(transport="streamable-http")` which no longer matches.

Update the assertion to use `assert_called_once_with(transport="streamable-http", host=mock.ANY, port=mock.ANY)` (or pin the exact host/port values if they are deterministic in the test environment). The goal is to assert the transport argument without brittlely asserting the specific host/port, since those come from env vars already tested elsewhere.

- **Unit test:** `tests/test_server.py::TestSprint15HttpTransport::test_main_http_transport` — must pass; asserts `transport="streamable-http"` is forwarded.

#### T16.3 — Fix `test_fastmcp_port_configured_from_env` (Sprint 15 regression)
**File:** `tests/test_server.py`

FastMCP no longer exposes `mcp.settings.port`. Find the correct attribute by inspecting the installed FastMCP version. Options: `mcp._port`, `mcp.port`, or the attribute may be on a different object. If FastMCP offers no public attribute for the configured port, assert indirectly — e.g. that the `_port` module-level variable in `server.py` equals `9999` after reload with `PORT=9999`.

Update the assertion accordingly.

- **Unit test:** `tests/test_server.py::TestSprint15HttpTransport::test_fastmcp_port_configured_from_env` — must pass; asserts `PORT=9999` env var propagated correctly at module load.

#### T16.4 — Fix `test_sprint15_e2e_http_mode_startup` (Sprint 15 regression)
**File:** `tests/test_server.py`

`importlib.reload(server_module)` now triggers `_build_auth()` which raises `ValueError` when Entra env vars are absent. The test must set the required Entra env vars in the patched environment before reloading, so `_build_auth()` can construct an `OIDCProxy` without error (or mock `_build_auth` to return `None`).

The simpler approach: patch `_build_auth` to return `None` during the reload (using `patch` as a context manager before the reload call), then assert `mcp.run` was called with `transport="streamable-http"`.

Alternatively, set dummy Entra env vars (`ENTRA_TENANT_ID=test`, `ENTRA_CLIENT_ID=test`, `ENTRA_CLIENT_SECRET=test`, `MCP_BASE_URL=https://test`) in the `monkeypatch` env before reload — this avoids needing to mock `OIDCProxy` construction. Confirm which approach is less fragile.

- **Unit test:** `tests/test_server.py::TestSprint15HttpTransport::test_sprint15_e2e_http_mode_startup` — must pass; asserts HTTP mode env triggers HTTP transport at startup.

#### T16.5 — Create `src/bullhorn_mcp/identity.py` with `resolve_caller()`
**File:** `src/bullhorn_mcp/identity.py` (new)

**`IdentityResolutionError`**
- Custom exception extending `Exception`.
- Defined in `identity.py` (no shared exceptions module needed at this stage).

**`resolve_caller(client: BullhornClient) -> dict`**
- Imports `get_access_token` from `fastmcp.server.dependencies`.
- If `get_access_token()` returns `None`, raises `IdentityResolutionError("No authentication token available")`.
- Extracts `email` from `token.claims`. Falls back to `preferred_username` if `email` is absent. If neither is present, raises `IdentityResolutionError("No email claim found in token")`.
- Queries Bullhorn: `client.query(entity="CorporateUser", where=f"email='{email}'", fields="id,firstName,lastName,email")`.
  - **Important:** Do NOT include `department` in the fields list (per CR9 AC-5 and the lesson from Sprint 10 / CR3).
- Exactly one result → return `{"id": int, "firstName": str, "lastName": str, "email": str}`.
- Zero results → raises `IdentityResolutionError(f"No Bullhorn CorporateUser found for email '{email}'")`
- Multiple results → raises `IdentityResolutionError(f"Multiple Bullhorn CorporateUsers found for email '{email}' — expected exactly one")`

**Caching**
- Module-level cache: `_resolved_caller: dict | None = None`.
- On first successful call, store result in `_resolved_caller`. Subsequent calls return the cached dict without querying Bullhorn.
- The cache is per server process — acceptable because the server runs as a single-user systemd service behind Cloudflare Tunnel.
- For test isolation, expose `_reset_caller_cache()` (or allow direct module-level reset via `identity._resolved_caller = None`) so tests can clear the cache between runs.

**No changes to existing tools** — `resolve_caller()` is importable but not called by any tool in this sprint.

#### T16.6 — Tests for `identity.py`
**File:** `tests/test_identity.py` (new)

All tests use `respx` for httpx mocking (consistent with existing test files) and `unittest.mock.patch` for `get_access_token`.

- `test_resolve_caller_success` — mock `get_access_token()` returning a token with `email` claim; mock CorporateUser query returning one result; assert returned dict is `{"id": 1, "firstName": "Beau", "lastName": "Warren", "email": "beau@thepanel.com"}`.
- `test_resolve_caller_no_token` — mock `get_access_token()` returning `None`; assert `IdentityResolutionError` raised with "No authentication token available".
- `test_resolve_caller_no_email_claim` — mock token with no `email` and no `preferred_username`; assert `IdentityResolutionError` raised with "No email claim found".
- `test_resolve_caller_fallback_to_preferred_username` — mock token with no `email` but `preferred_username` = "beau@thepanel.com"; mock CorporateUser query; assert query uses "beau@thepanel.com".
- `test_resolve_caller_no_match` — mock CorporateUser query returning empty list; assert `IdentityResolutionError` raised with "No Bullhorn CorporateUser found".
- `test_resolve_caller_multiple_matches` — mock CorporateUser query returning two results; assert `IdentityResolutionError` raised with "Multiple Bullhorn CorporateUsers found".
- `test_resolve_caller_cached` — call `resolve_caller()` twice; assert CorporateUser query endpoint called exactly once (cache hit on second call).
- `test_resolve_caller_query_fields_no_department` — mock CorporateUser query; call `resolve_caller()`; assert the `fields` query parameter sent to Bullhorn does not contain `"department"`.

### Sprint 16 End-to-End Test

- `tests/test_identity.py::test_resolve_caller_e2e_full_flow` — mock `get_access_token()` returning a token with `email = "beau@thepanel.com"`, mock CorporateUser query returning one result, reset cache before test; assert `resolve_caller()` returns the expected dict; call again and assert the HTTP endpoint was only called once (cache works).

### Expected test count after Sprint 16

Current passing: 216. Regression fixes change 4 failing tests to passing (no new tests). New `test_identity.py` adds 9 tests. **Expected: 229 tests passing, 0 failing.**

---

## Sprint 17: CR10 — Owner Stamping from Authenticated User

**Change request:** CR10.md
**User stories affected:** US-1 (create company), US-2 (create contact), US-4 (owner required → optional)
**Dependency:** Sprint 16 complete (requires `resolve_caller` and `IdentityResolutionError` from `identity.py`)

### Background

Currently `create_contact` validates that `owner` is present and returns an error if absent. `create_company` does not require owner. CR10 changes both tools: if the caller does not provide `owner`, the server automatically sets it to the authenticated user's Bullhorn CorporateUser (resolved via `resolve_caller()` from Sprint 16). If the caller explicitly provides `owner`, that value is honoured without override.

This removes friction for both consultants (who are already authenticated) and automated agents (who must otherwise be configured with owner IDs).

`bulk_import` and `update_record` are **not affected** — bulk import has its own owner logic, and update is a deliberate field change.

### Tasks

#### T17.1 — Make `owner` optional in `create_contact`; auto-populate from authenticated user
**File:** `src/bullhorn_mcp/server.py`

Current behaviour: if `"owner"` not in `fields`, returns `{"error": "owner is required"}`.

New behaviour:
```python
# Import at top of server.py:
from .identity import resolve_caller, IdentityResolutionError

# In create_contact, replace the "owner is required" guard:
if "owner" not in fields:
    try:
        caller = resolve_caller(get_client())
        fields = dict(fields)  # don't mutate input
        fields["owner"] = {"id": caller["id"]}
    except IdentityResolutionError as e:
        return format_response({
            "error": "identity_resolution_failed",
            "message": str(e),
            "hint": "Provide an explicit 'owner' field or check that your email matches a Bullhorn CorporateUser."
        })
```

The auto-populated `owner` (`{"id": caller["id"]}`) is set before the `clientCorporation` validation and before `client.resolve_owner()`, so it flows through the existing `resolve_owner()` passthrough path (`{"id": int}` → returned unchanged) and then through duplicate detection and `client.create()` unchanged.

If `owner` IS present, the existing `resolve_owner()` path handles it (string name, `{"id": int}`, ambiguous results) exactly as before. The auto-populated path and the explicit-owner path both converge at `client.resolve_owner()` — no special-casing is needed.

Update the `create_contact` docstring to document that `owner` is optional and describe the auto-population behaviour.

- **Unit test:** `tests/test_server.py::test_create_contact_owner_auto_populated` — mock `resolve_caller()` returning `{"id": 42, ...}`; call `create_contact({..., no owner})` with mocked duplicate search (no results) and mocked PUT/GET; assert PUT payload contains `"owner": {"id": 42}`.
- **Unit test:** `tests/test_server.py::test_create_contact_explicit_owner_dict_wins` — provide `owner: {"id": 99}` in fields; assert `resolve_caller()` is NOT called (patch and assert no calls); assert PUT payload contains `"owner": {"id": 99}`.
- **Unit test:** `tests/test_server.py::test_create_contact_explicit_owner_name_wins` — provide `owner: "Maryrose Lyons"` in fields; assert `resolve_owner()` is called, `resolve_caller()` is NOT called; existing disambiguation behaviour preserved.
- **Unit test:** `tests/test_server.py::test_create_contact_identity_resolution_fails` — mock `resolve_caller()` raising `IdentityResolutionError("No authentication token available")`; call without `owner`; assert response contains `"error": "identity_resolution_failed"` and the hint.
- **Unit test:** `tests/test_server.py::test_create_contact_no_owner_required_error_gone` — call without `owner` with successful identity resolution; assert response does NOT contain `"owner is required"`.
- **Payload audit test:** `tests/test_server.py::test_create_contact_auto_owner_payload_no_leak` — when owner is auto-populated, assert PUT body contains only `"owner": {"id": int}` from the resolved identity — no `firstName`, `lastName`, or `email` from the CorporateUser record.

#### T17.2 — Make `owner` optional in `create_company`; auto-populate from authenticated user
**File:** `src/bullhorn_mcp/server.py`

Apply the same pattern as T17.1 to `create_company`. If `owner` is absent from `fields`, call `resolve_caller(get_client())` and inject `{"id": caller["id"]}` only — not the full caller dict. If present, use it as-is (no name resolution — `create_company` does not currently use `resolve_owner()`; maintain this behaviour).

`create_company` currently does NOT validate `owner` — it passes all fields straight to `client.create()` after label resolution. The change is additive: prepend the auto-population block before `resolved = get_metadata().resolve_fields(...)`.

Update the `create_company` docstring to document that `owner` is optional.

- **Unit test:** `tests/test_server.py::test_create_company_owner_auto_populated` — mock `resolve_caller()` returning `{"id": 42, "firstName": "Beau", "lastName": "Warren", "email": "beau@thepanel.com"}`; call `create_company({"name": "Acme"})` with mocked PUT/GET; assert PUT payload contains `"owner": {"id": 42}`.
- **Payload audit test:** `tests/test_server.py::test_create_company_auto_owner_payload_no_leak` — same setup; assert PUT body key `"owner"` equals exactly `{"id": 42}` with no additional CorporateUser fields (`firstName`, `lastName`, `email`). This is the Sprint 9 pattern (known failure pattern #4) applied to create_company.
- **Unit test:** `tests/test_server.py::test_create_company_explicit_owner_wins` — provide `owner: {"id": 99}`; assert `resolve_caller()` is NOT called; PUT payload has `"owner": {"id": 99}`.
- **Unit test:** `tests/test_server.py::test_create_company_identity_resolution_fails` — mock `resolve_caller()` raising `IdentityResolutionError`; assert `"error": "identity_resolution_failed"` response.

#### T17.3 — Confirm `bulk_import` and `update_record` are unaffected
**File:** `src/bullhorn_mcp/server.py`, `src/bullhorn_mcp/bulk.py`

Code review only. Confirm:
- `bulk_import` calls `BulkImporter` which calls `client.resolve_owner()` directly — `resolve_caller()` is never called in this path.
- `update_record` does not auto-populate `owner` — updating owner is a deliberate caller action.

Add a comment to `bulk_import` and `update_record` in `server.py` noting that CR10 owner stamping intentionally does not apply.

No new logic changes. Add one regression test for each:
- **Unit test:** `tests/test_server.py::test_bulk_import_does_not_call_resolve_caller` — call `bulk_import` with an `owner` in the contacts list; assert `resolve_caller()` is never invoked.
- **Unit test:** `tests/test_server.py::test_update_record_does_not_auto_populate_owner` — call `update_record` without an `owner` field; assert `resolve_caller()` is never invoked, and the POST body does not contain `owner`.

### Sprint 17 End-to-End Tests

- `tests/test_server.py::test_e2e_create_contact_no_owner_auto_populated` — mock: `get_access_token()` returning token with `email = "beau@thepanel.com"`, CorporateUser query returning `{"id": 7}`, ClientContact search (no duplicates), ClientContact PUT (capture body), ClientContact GET; call `create_contact({"firstName": "Jane", "lastName": "Doe", "clientCorporation": {"id": 1}})` without owner; assert PUT body has `owner: {"id": 7}` and response has `changedEntityId`.
- `tests/test_server.py::test_e2e_create_contact_explicit_owner_overrides` — same mocks except token/CorporateUser query not set up; call with `owner: {"id": 99}`; assert PUT body has `owner: {"id": 99}`, `resolve_caller()` never called.
- `tests/test_server.py::test_e2e_create_company_no_owner_auto_populated` — same pattern for company creation; assert PUT body contains `owner: {"id": 7}`.

### Expected test count after Sprint 17

Previous: 229 tests. New tests in T17.1 (6), T17.2 (4), T17.3 (2), E2E (3) = 15 new tests. **Expected: 244 tests passing, 0 failing.**

(T17.2 count increased from 3 → 4 to add the missing `test_create_company_auto_owner_payload_no_leak` payload audit test, per the Sprint 9 pattern for owner data leakage.)

### Sprint 17 completion note

All 15 new tests added plus updates to 5 existing tests that previously assumed owner was absent would error. 244 tests passing. Key changes:
- `create_contact` no longer requires `owner` — auto-populated from `resolve_caller()` if absent
- `create_company` auto-populates `owner` from `resolve_caller()` if absent
- `bulk_import` and `update_record` explicitly commented as unaffected by CR10
- `test_create_contact_missing_owner` updated: now tests `IdentityResolutionError` path (identity_resolution_failed error code)
- Existing `TestCreateCompany` tests patched to provide `resolve_caller` mock since owner is now auto-stamped

**Sprint 17 review cycle note:** During the review/iterate cycle, three test issues were identified and fixed:
1. `test_create_company_label_resolution` had both assertions dropped instead of updated to include the auto-injected `owner` key — restored with correct expected values
2. `test_create_company_success` was missing `mock_client.create.assert_called_once_with(...)` — restored with `owner: {"id": 1}` included
3. `test_create_contact_auto_owner_payload_no_leak` contained a vacuous `or True` assertion — removed

Pattern: when adding auto-injection before `resolve_fields`, the `resolve_fields.assert_called_once_with` arguments must include the injected key.

---

## Sprint 18: CR11 — Per-user Identity Cache (Fix First-Writer-Wins Bug)

**Change request:** CR11.md
**User stories affected:** None directly — correctness fix to infrastructure introduced in Sprint 16/CR9. Ensures FR-11 (HTTP multi-user deployment) and NFR-3 (resilience) are correctly satisfied.
**Dependency:** Sprint 17 complete (Sprint 16 created `identity.py` with the single-slot cache that this sprint replaces)

### Background

`identity.py` stores the resolved Bullhorn CorporateUser in a single module-level slot (`_resolved_caller: dict | None = None`). This was intentional when CR9 was written under the assumption that the server runs as a single-user process. However, Sprint 15 added HTTP transport (`MCP_TRANSPORT=http`), which allows multiple consultants to share a single server process. Once any user resolves their identity, every subsequent caller — regardless of their own Entra token — receives the cached identity of the first user.

**Concrete failure mode:** Paul McArdle resolves his identity first. Fergal Keys connects and calls `create_contact`. The cache hits on Paul's entry. Fergal's new contact is created with Paul as owner. No error or warning is surfaced.

The fix keys the cache by the authenticated user's Entra `sub` claim (a stable, unique, per-user identifier already confirmed present in the token). `sub` is extracted before `email` — its absence is itself an error (a token without `sub` cannot be reliably cached).

### File affected

`src/bullhorn_mcp/identity.py` — targeted change; no other files require modification.

### Tasks

#### T18.1 — Replace single-slot cache with per-user dict keyed by `sub`
**File:** `src/bullhorn_mcp/identity.py`

**Before:**
```python
_resolved_caller: dict | None = None

def resolve_caller(client):
    global _resolved_caller
    if _resolved_caller is not None:
        return _resolved_caller
    ...
    _resolved_caller = results[0]
    return _resolved_caller
```

**After:**
```python
_caller_cache: dict[str, dict] = {}  # keyed by token claims["sub"]

def resolve_caller(client):
    token = get_access_token()
    if token is None:
        raise IdentityResolutionError("No authentication token available")

    claims = getattr(token, "claims", {}) or {}
    sub = claims.get("sub")
    if not sub:
        raise IdentityResolutionError("No 'sub' claim found in token — cannot key identity cache")

    if sub in _caller_cache:
        return _caller_cache[sub]

    email = claims.get("email") or claims.get("preferred_username")
    if not email:
        raise IdentityResolutionError("No email claim found in token")

    results = client.query(
        entity="CorporateUser",
        where=f"email='{email}'",
        fields="id,firstName,lastName,email",
    )

    if len(results) == 0:
        raise IdentityResolutionError(f"No Bullhorn CorporateUser found for email '{email}'")
    if len(results) > 1:
        raise IdentityResolutionError(
            f"Multiple Bullhorn CorporateUsers found for email '{email}' — expected exactly one"
        )

    _caller_cache[sub] = results[0]
    return _caller_cache[sub]
```

Key changes from current code:
- `sub` is extracted first (before `email`); its absence raises `IdentityResolutionError` immediately.
- Cache lookup uses `sub in _caller_cache` (dict key presence) rather than `_resolved_caller is not None`.
- `email` extraction and the Bullhorn query happen only on a cache miss.
- The `_resolved_caller` global variable is removed; `_caller_cache` replaces it.

Update the module-level comment to remove the "single-user service" caveat and document that the cache is safe for multi-user HTTP deployments.

- **Unit test:** `tests/test_identity.py::test_resolve_caller_no_sub_claim` — mock token with no `sub` claim (but `email` present); assert `IdentityResolutionError` raised with message referencing `sub`.
- **Unit test:** `tests/test_identity.py::test_resolve_caller_multi_user_isolation` — mock two tokens with distinct `sub` values and distinct emails; call `resolve_caller()` for each (reset cache between calls is NOT required — they should use different cache slots); assert each returns its own CorporateUser dict and Bullhorn is queried exactly twice.
- **Unit test:** `tests/test_identity.py::test_resolve_caller_multi_user_cache_hit` — call `resolve_caller()` twice with the same `sub` value; assert Bullhorn CorporateUser query endpoint called exactly once.
- **Unit test:** `tests/test_identity.py::test_reset_caller_cache_clears_all` — populate `_caller_cache` with two entries (two distinct `sub` values); call `_reset_caller_cache()`; assert both entries are gone (cache is empty).

#### T18.2 — Update `_reset_caller_cache()` to clear the dict
**File:** `src/bullhorn_mcp/identity.py`

```python
def _reset_caller_cache() -> None:
    """Clear the per-user identity cache. Used in tests for isolation."""
    global _caller_cache
    _caller_cache.clear()
```

The signature is unchanged. Callers in `tests/test_identity.py` that currently call `_reset_caller_cache()` continue to work without modification — clearing a dict vs setting a var to `None` is transparent to callers.

#### T18.3 — Verify existing tests pass unchanged
**File:** `tests/test_identity.py`

The 9 existing tests were written for single-user behaviour, which is a subset of the new multi-user behaviour. All should pass without modification because:
- `test_resolve_caller_success` — provides `email` in claims; `sub` must now also be present. Update the mock token fixture to include `sub` if it doesn't already. (Inspect existing test setup to confirm.)
- `test_resolve_caller_cached` — calls twice with the same token; the `sub`-keyed cache still hits on the second call. Passes unchanged if the mock token includes `sub`.
- `test_resolve_caller_no_token` — `get_access_token()` returns `None`; first thing checked is still the token. Passes unchanged.
- `test_resolve_caller_no_email_claim` — token is present but has no `email`/`preferred_username`. Now the code also checks `sub` first — this test must also include `sub` in the mock token or it will hit the new `sub` guard first. Update the mock to include `sub` so the test still exercises the no-email path.
- All others — confirm no changes needed to the mock token structure.

If any existing test's mock token lacks `sub`, add `"sub": "test-sub-value"` to that token's claims dict. This is a test-fixture update only, not a behaviour change.

### Sprint 18 End-to-End Tests

- `tests/test_identity.py::test_resolve_caller_multi_user_isolation` — described in T18.1. This doubles as the E2E test for the multi-user scenario: two distinct users, two distinct CorporateUser lookups, two correct cached results.

### What was delivered

- `src/bullhorn_mcp/identity.py`: replaced `_resolved_caller: dict | None = None` with `_caller_cache: dict[str, dict] = {}` keyed by Entra `sub` claim. `sub` is now extracted before `email` — its absence raises `IdentityResolutionError` immediately. `_reset_caller_cache()` now calls `.clear()`. Module comment updated to remove the "single-user service" assumption.
- `tests/test_identity.py`: added `"sub"` claim to all existing mock token fixtures (required by the new `sub`-first extraction order). Added 4 new tests: `test_resolve_caller_no_sub_claim`, `test_resolve_caller_multi_user_isolation`, `test_resolve_caller_multi_user_cache_hit`, `test_reset_caller_cache_clears_all`.
- `tests/test_server.py`: updated Sprint 17 E2E token fixtures for `test_e2e_create_contact_no_owner_auto_populated` and `test_e2e_create_company_no_owner_auto_populated` to include `"sub": "sub-beau"` — these tests mock `get_access_token` directly and call the real `identity.py`, so they also needed the `sub` claim.
- **248 tests passing, 0 failing.**

---

## Sprint 19: CR12 — Add offline_access Scope and Document Session Persistence

**Change request:** CR12.md
**User stories affected:** US-22 (HTTP mode sessions now persist across idle periods without re-authentication)
**Dependency:** Sprint 18 complete
**Tag:** v0.0.19

### Background

Users of the hosted MCP server are forced to re-authenticate via Windows Hello / Microsoft SSO after a period of inactivity. The root cause is that `_build_auth()` does not request the `offline_access` scope, so Entra never issues a refresh token — only a short-lived access token (default lifetime: 1 hour). When that expires, FastMCP's `OIDCProxy` has no way to silently renew the session and the MCP client forces a full re-authentication.

This sprint is a minimal change: one-line string update in `server.py`, one doc comment in `.env.example`, and a `Session Persistence` subsection in `README.md`. No logic changes, no new tests.

### Tasks

#### T19.1 — Add `offline_access` to `extra_authorize_params` in `_build_auth()`
**File:** `src/bullhorn_mcp/server.py`

**Current state** (lines ~83–85):
```python
extra_authorize_params={
    "scope": "openid profile email",
},
```

**Change to:**
```python
extra_authorize_params={
    "scope": "openid profile email offline_access",
},
```

`required_scopes` (which governs what the server validates on incoming tokens) is **not** changed — only `extra_authorize_params` (what the server requests during the authorization redirect) is updated.

No tests needed — the behaviour depends on a live Entra tenant issuing a refresh token, which cannot be unit tested meaningfully. All 248 existing tests must continue to pass.

#### T19.2 — Update `.env.example` with `offline_access` note
**File:** `.env.example`

Under the `ENTRA_*` variables block, add a comment clarifying that `offline_access` is handled automatically:

```
# Microsoft Entra OAuth (required for remote HTTP deployment)
# Note: offline_access scope is requested automatically by the server
# to enable session persistence. No additional configuration is required.
ENTRA_TENANT_ID=
ENTRA_CLIENT_ID=
ENTRA_CLIENT_SECRET=
MCP_BASE_URL=
```

This prevents future operators from wondering why `offline_access` does not appear in the env config.

#### T19.3 — Add `Session Persistence` subsection to `README.md`
**File:** `README.md`

Add a `### Session Persistence` subsection under `## Hosted Deployment`. The subsection should explain:

1. The server requests `offline_access` automatically, enabling refresh tokens and avoiding repeated sign-in prompts during a working session.
2. The default Entra access token lifetime is 1 hour. If users are still being prompted to re-authenticate more frequently than expected, a Token Lifetime Policy can be configured in the Entra tenant.
3. Two approaches to extend the token lifetime:
   - **Azure Portal:** App registrations → the app → Token configuration → add a Token Lifetime Policy via Microsoft Graph.
   - **PowerShell (if tenant admin access is available):** brief example showing the command to extend access token lifetime to 8 hours and assign it to the app registration.

Do not hardcode any tenant-specific values — this is guidance only.

### Acceptance criteria (from CR12)

1. The authorization request sent to Entra includes `offline_access` in the scope parameter.
2. After deployment, a user who authenticates once can continue using MCP tools across a full working day without re-authentication prompts.
3. `.env.example` includes a comment clarifying that `offline_access` is handled automatically by the server.
4. `README.md` includes a `Session Persistence` subsection under hosted deployment documentation.
5. All 248 existing tests pass unchanged. No new tests required.

### Testing notes

The `offline_access` behaviour cannot be meaningfully unit tested because it depends on Entra issuing a refresh token from a live tenant. Verify the fix manually:
1. Deploy the updated server.
2. Connect from Claude.ai or ChatGPT and authenticate.
3. Leave the connection idle for more than 1 hour.
4. Invoke a tool — if the session persists without a re-authentication prompt, the fix is working.

If re-authentication still occurs after more than 1 hour, extend the access token lifetime in the Entra tenant as documented in the README.

### What was delivered

- `src/bullhorn_mcp/server.py`: `extra_authorize_params["scope"]` updated from `"openid profile email"` to `"openid profile email offline_access"`. `required_scopes` unchanged (governs server-side token validation, not the authorization request).
- `.env.example`: added a three-line comment under the Entra block clarifying that `offline_access` is handled automatically by the server.
- `README.md`: added `#### Session Persistence` subsection nested under `### Hosted HTTP mode`, explaining `offline_access`, the default 1-hour token lifetime, and how to extend it via a Token Lifetime Policy using `Invoke-MgGraphRequest` (universally supported across Graph SDK versions). Includes link to Microsoft Learn documentation.
- **248 tests passing, 0 failing** (no new tests; all existing tests pass unchanged).

### Review cycle learnings

- Token Lifetime Policies in Entra have **no Azure Portal UI** — they are managed exclusively via Microsoft Graph (PowerShell or direct API). Do not document an Azure Portal path for this.
- When assigning a Token Lifetime Policy to a service principal via PowerShell, use `Invoke-MgGraphRequest` with a `POST` to `servicePrincipals/<id>/tokenLifetimePolicies/$ref` and an `@odata.id` body. `New-MgServicePrincipalTokenLifetimePolicyByRef` is not a stable Graph SDK v2 cmdlet.
- README sections documenting HTTP-only features should use `####` headings when placed under an existing `### Hosted HTTP mode` section to preserve correct heading hierarchy.
- Avoid using `$ref` as a PowerShell variable name alongside URI strings that contain the literal path segment `$ref` — use a less ambiguous name (e.g. `$policyRef`) to prevent reader confusion.

---

## Sprint 20: PRD Parity Hardening — COMPLETE

**User stories affected:** US-7, US-8, US-9, US-10, US-22
**Dependency:** Sprint 19 complete

### Background

The replan review confirmed that Sprints 1-19 are implemented and the existing 248-test suite passes. It also found a few PRD behaviors that are only partially covered by the current implementation. These should be addressed before the larger JobOrder write expansion so the baseline remains clean.

### Tasks

#### T20.1 — Support company-name input in `find_duplicate_contacts`
**File:** `src/bullhorn_mcp/server.py`

Current tool accepts only `client_corporation_id`. FR-4 allows a ClientCorporation ID or company name. Add an optional `company_name` parameter while preserving backward compatibility with the existing `client_corporation_id` path.

Implementation outline:
- Accept `client_corporation_id: int | None = None` and `company_name: str | None = None`.
- If ID is supplied, use the current behavior.
- If only company name is supplied, search ClientCorporation by name, score matches with `score_company_match`, and use the exact/likely best match's ID for contact search.
- If no usable company is resolved, return a structured error and do not run the contact search.

Tests:
- `tests/test_server.py::test_find_duplicate_contacts_by_company_name`
- `tests/test_server.py::test_find_duplicate_contacts_requires_company_reference`
- `tests/test_server.py::test_find_duplicate_contacts_company_name_no_match`

#### T20.2 — Add optional email input for contact duplicate partial-match detection
**File:** `src/bullhorn_mcp/server.py`

Current partial-match logic flags same-name records with any email because the tool has no input email to compare. Add optional `email: str | None = None`; when present, flag `partial_match: true` only when name matches and candidate email differs.

Tests:
- `tests/test_server.py::test_find_duplicate_contacts_partial_email_differs`
- `tests/test_server.py::test_find_duplicate_contacts_same_email_not_partial`
- `tests/test_server.py::test_find_duplicate_contacts_without_email_preserves_existing_shape`

#### T20.3 — Flag likely/possible contact matches in bulk import
**File:** `src/bullhorn_mcp/bulk.py`

Current bulk contact processing skips exact matches but creates when a likely/possible contact match exists. FR-5/US-8 require likely/possible matches to be flagged for review.

Implementation outline:
- After contact duplicate scoring, if best score is `>= 0.95`, keep existing `"existing"` behavior.
- If best score is `>= 0.50` and `< 0.95`, return status `"flagged"` with confidence, category, and record details. Do not create.
- Keep no-match behavior unchanged.

Tests:
- `tests/test_bulk.py::test_process_contacts_flags_likely_match`
- `tests/test_bulk.py::test_process_contacts_flags_possible_match`
- `tests/test_bulk.py::test_process_contacts_exact_match_still_existing`
- `tests/test_bulk.py::test_sprint20_e2e_bulk_flags_contact_partial_match`

#### T20.4 — Add live HTTP smoke test or documented manual verification path
**Files:** `tests/test_server.py`, `README.md` if manual-only

FR-11 acceptance says HTTP mode responds to HTTP requests from an MCP client. Current tests mock startup/configuration only. Prefer a lightweight integration test that starts the app on an ephemeral port with auth disabled or mocked and verifies a real HTTP request reaches the server. If FastMCP's auth/startup model makes that brittle, document manual verification explicitly and add the rationale to this plan.

Tests:
- Preferred: `tests/test_server.py::test_sprint20_http_transport_smoke_request`
- If not feasible: add README manual verification steps and a plan note explaining why the behavior is not unit-tested.

#### T20.5 — Log stdio startup mode
**File:** `src/bullhorn_mcp/server.py`

FR-11 requires startup logging of the active transport and port. HTTP mode logs this today; add an INFO log for stdio mode as well. The port is irrelevant in stdio mode, so the message should identify stdio transport without implying a listening socket.

Test:
- `tests/test_server.py::test_main_stdio_logs_transport`

### Sprint 20 End-to-End Tests

- `tests/test_bulk.py::test_sprint20_e2e_bulk_flags_contact_partial_match`
- `tests/test_server.py::test_sprint20_find_duplicate_contacts_company_name_flow`
- `tests/test_server.py::test_sprint20_http_transport_smoke_request` if feasible

### What was delivered

- `find_duplicate_contacts` now accepts either `client_corporation_id` or `company_name`. Company-name resolution searches ClientCorporation, scores candidates with `score_company_match`, accepts the best exact/likely match, and returns structured errors when no company reference or no likely company match is available.
- `find_duplicate_contacts` now accepts optional `email`; `partial_match` is set only when the input email and candidate email are both present, the name matches, and the emails differ. This removes the previous coarse behavior where any same-name contact with an email was marked partial.
- Bulk contact duplicate detection now finds the best existing contact match. Exact matches remain `"existing"`; likely/possible matches are returned as `"flagged"` with confidence/category and match details, and no contact is created.
- `main()` logs stdio startup mode as well as HTTP startup mode, satisfying the active-transport logging requirement without implying a stdio listening port.
- Added an in-process FastMCP streamable HTTP smoke test using `server.mcp.http_app(...)`, `httpx.ASGITransport`, and FastMCP's `Client`/`StreamableHttpTransport`. This proves an HTTP MCP request can ping the server, list tools, and dispatch `list_jobs` without opening a socket or requiring Entra/Bullhorn credentials.
- Updated one Sprint 5 E2E assertion to match the new email-aware partial-match semantics.
- **260 tests passing, 0 failing.**

### Review cycle learnings

- For FastMCP HTTP smoke coverage, avoid `main()` and `MCP_TRANSPORT=http` because that path intentionally constructs Entra `OIDCProxy` at import/startup and may perform discovery. Use `mcp.http_app(path="/mcp", transport="streamable-http", stateless_http=True)` with `httpx.ASGITransport` and the FastMCP client under the app lifespan context.
- The HTTP smoke test verifies transport wiring and registered-tool dispatch only. Production Entra auth remains covered by startup/config tests plus deployment verification.
- Review found acronym company-name lookup was still too narrow with searches like `name:BNY*`. Uppercase acronym searches now route through the first initial query, for example `name:B*`, so local fuzzy scoring can see candidates such as Bank of New York Mellon.
- Fresh review cleared CRITICAL and MODERATE issues.

### Expected outcome

PRD FR-4, FR-5, FR-11, US-7, US-8, US-9, US-10, and US-22 now have implementation/test alignment. Existing tests continue to pass plus 12 Sprint 20 tests.

---

## Sprint 21: CR13 — First-class JobOrder Create and Update Tools — COMPLETE

**Change request:** CR13.md
**User stories:** US-24, US-25, US-26
**Functional requirement:** FR-13
**Dependency:** Sprint 20 complete
**Completion status:** Implemented and tested. CR13 now has first-class JobOrder create/update tools, JobOrder aliases, README documentation, and unit/E2E coverage.

### Background

The current server can read JobOrder records and the generic `update_record("JobOrder", ...)` path works in practice because the client update method is generic. That is not a clear public contract: README/tool guidance does not present JobOrder writes as supported, and there is no first-class create path, JobOrder-specific validation, defaulting, or alias support.

CR13 adds two first-class MCP tools:
- `create_job` for structured JobOrder creation.
- `update_job` for dedicated JobOrder updates.

### Tasks

#### T21.1 — Add JobOrder field aliases (DONE)
**File:** `src/bullhorn_mcp/metadata.py`

Extend `FIELD_ALIASES` with a `JobOrder` entry:

```python
"JobOrder": {
    "published description": "publicDescription",
    "public description": "publicDescription",
    "publish on website": "customText12",
}
```

Do not guess local custom-field API names for `source`, `grade`, `fee`, `salary`, `website_sector_range`, `website_salary_range`, or `website_location` unless confirmed from metadata or existing local conventions. Unknown structured create fields must produce a validation error before calling Bullhorn.

Tests:
- `tests/test_metadata.py::test_resolve_fields_joborder_published_description_alias`
- `tests/test_metadata.py::test_resolve_fields_joborder_public_description_alias`
- `tests/test_metadata.py::test_resolve_fields_joborder_publish_on_website_alias`
- `tests/test_metadata.py::test_joborder_aliases_do_not_affect_client_contact`

#### T21.2 — Add `create_job` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`

Add a new `@mcp.tool()` named `create_job` with explicit required business inputs:
- `clientCorporation: dict`
- `clientContact: dict`
- `title: str`
- `source`
- `grade`
- `fee`
- `salary`
- `website_sector_range`
- `website_salary_range`
- `website_location`

Optional inputs:
- `publicDescription`
- `description`
- `owner`
- `status`
- `isOpen`
- `customText12`
- Optional `extra_fields: dict | None = None` if needed for additional validated JobOrder fields.

Defaults:
- `status`: `"Accepting Candidates"`
- `isOpen`: `True`
- `customText12`: `0`
- `owner`: authenticated caller's Bullhorn CorporateUser via `resolve_caller()` when omitted

Validation:
- Reject missing or malformed `clientCorporation` before calling Bullhorn.
- Reject missing or malformed `clientContact` before calling Bullhorn.
- Validate structured business keys against JobOrder metadata or explicit aliases before calling Bullhorn; reject unknown structured create fields instead of passing them through silently.
- Caller-provided owner always wins; if owner is absent and identity resolution fails, return the same `identity_resolution_failed` response shape used by `create_contact`/`create_company`.
- Do not default or invent `publicDescription`; only send it if supplied.
- Preserve the existing `client.create()` response shape (`changedEntityId`, `changeType`, `data`) and do not add duplicate detection, company/contact auto-creation, or bulk job import.

Tests:
- `tests/test_server.py::test_create_job_success`
- `tests/test_server.py::test_create_job_requires_client_corporation`
- `tests/test_server.py::test_create_job_requires_client_contact`
- `tests/test_server.py::test_create_job_rejects_malformed_client_corporation`
- `tests/test_server.py::test_create_job_rejects_malformed_client_contact`
- `tests/test_server.py::test_create_job_defaults`
- `tests/test_server.py::test_create_job_owner_auto_populated`
- `tests/test_server.py::test_create_job_explicit_owner_wins`
- `tests/test_server.py::test_create_job_identity_resolution_fails`
- `tests/test_server.py::test_create_job_public_description_optional`
- `tests/test_server.py::test_create_job_rejects_unknown_structured_field`
- `tests/test_server.py::test_create_job_does_not_call_create_on_validation_error`
- `tests/test_server.py::test_create_job_required_business_fields_are_explicit`

#### T21.3 — Add `update_job` MCP tool (DONE)
**File:** `src/bullhorn_mcp/server.py`

Signature:

```python
def update_job(job_id: int, fields: dict) -> str:
```

Behavior:
- Resolve field labels/API aliases for `JobOrder`.
- Send exactly and only caller-specified fields after resolution.
- Call `client.update("JobOrder", job_id, resolved_fields)`.
- Return the existing update response shape.
- Do not strip or block `title`; ClientContact title stripping must remain scoped only to ClientContact.
- Leave `update_record` unchanged for backward compatibility.
- Do not auto-populate owner or defaults in `update_job`; it must update only caller-supplied fields after resolution.

Tests:
- `tests/test_server.py::test_update_job_success`
- `tests/test_server.py::test_update_job_label_resolution`
- `tests/test_server.py::test_update_job_public_description_alias`
- `tests/test_server.py::test_update_job_publish_on_website_alias`
- `tests/test_server.py::test_update_job_does_not_strip_title`
- `tests/test_server.py::test_update_job_payload_only_contains_caller_fields`
- `tests/test_server.py::test_update_job_api_error`

#### T21.4 — Register tools and update tool-list tests (DONE)
**File:** `tests/test_server.py`

Update MCP tool registration tests to include `create_job` and `update_job`. Expected implemented tool count becomes 18.

Test:
- `tests/test_server.py::TestMCPServerSetup::test_server_has_tools`

#### T21.5 — Update README and tool documentation (DONE)
**Files:** `README.md`, `src/bullhorn_mcp/server.py`

README changes:
- Add `create_job` and `update_job` to write tools.
- Add JobOrder to supported write targets.
- Document that `publicDescription` is Bullhorn's published job description field.
- Document that `customText12` controls "Publish on website" in the local Bullhorn configuration and defaults to `0`.
- Note that generic `update_record` remains available but JobOrder callers should use `update_job`.
- Keep unsupported-scope documentation explicit: no JobOrder duplicate detection, bulk job import, deletion, merging, archiving, or automatic company/contact creation.

Tool docstrings:
- Add clear `create_job` and `update_job` examples.
- Do not include unconfirmed local custom-field mappings beyond the structured fields accepted by the tool.

#### T21.6 — Add E2E-style mocked HTTP tests (DONE)
**Files:** `tests/test_server.py`, `tests/test_metadata.py`

Tests:
- `tests/test_server.py::test_e2e_create_job`
- `tests/test_server.py::test_e2e_update_job_public_description`

`test_e2e_create_job` should mock CorporateUser resolution, JobOrder PUT, and JobOrder GET, then assert the raw PUT body includes required fields, defaults, owner, and `publicDescription` when provided.

`test_e2e_update_job_public_description` should mock JobOrder POST and GET, call `update_job(job_id, {"published description": "..."})`, and assert the raw POST body contains `{"publicDescription": "..."}`.

### Acceptance criteria

1. `create_job` is registered as an MCP tool.
2. `update_job` is registered as an MCP tool.
3. `create_job` calls `client.create("JobOrder", payload)` with only validated/defaulted JobOrder fields.
4. `create_job` rejects missing or malformed `clientCorporation` before calling Bullhorn.
5. `create_job` rejects missing or malformed `clientContact` before calling Bullhorn.
6. `create_job` applies defaults for `status`, `isOpen`, `customText12`, and owner.
7. Caller-provided owner is preserved and not overwritten.
8. `publicDescription` is sent only when provided.
9. Required JobOrder aliases resolve correctly.
10. Unknown structured create fields return a clear validation error before API calls.
11. `update_job` sends exactly and only caller-specified fields after resolution.
12. `update_job` can update `publicDescription`.
13. `update_job` does not strip or block `title`.
14. README documents the new tools and JobOrder write support.
15. All existing tests pass plus the new Sprint 21 tests.

### What was delivered

- Added first-class `create_job` and `update_job` MCP tools for JobOrder writes.
- Added JobOrder aliases for published description/public description and publish-on-website fields.
- Kept JobOrder `title` writes separate from ClientContact title stripping and preserved exact caller-field update payloads for `update_job`.
- Updated README documentation for JobOrder write support, `publicDescription`, and local publish-on-website behavior.
- Added Sprint 21 unit and E2E coverage across metadata aliases, tool registration, `create_job`, and `update_job`.
- **286 tests passing, 0 failing.**

### Review cycle findings

Two moderate findings were identified and fixed during the Sprint 21 review cycle.

**Finding 1 — `extra_fields` could silently override resolved owner.**
`payload.update(extra_fields)` executed after owner resolution, so a caller passing `owner` inside `extra_fields` would silently overwrite the resolved owner. Fixed by storing `resolved_owner` before the merge and re-applying it after `payload.update(extra_fields)` so owner always wins regardless of `extra_fields` contents.

**Finding 2 — Defaulted non-required fields could pass `None` to Bullhorn.**
`status`, `isOpen`, and `customText12` are non-required with defaults. If a caller explicitly passed `None` for any of these, the default logic did not guard against it and `None` would be sent to Bullhorn. Fixed by using `x if x is not None else default` in payload construction for each of these fields.

**Final state: 290 tests passing, 0 failing. Tagged v0.0.21.**

### Expected outcome

PRD FR-13 and US-24 through US-26 are implemented and tested. The MCP server exposes 18 tools. Existing ClientContact title stripping remains scoped to ClientContact and does not affect JobOrder.

---

## Sprint 22: CR14 — Refactor `create_job` to Dict-Based Signature with Per-instance Configuration

**Change request:** CR14.md
**User stories affected:** US-24 (Create a JobOrder), US-25 (JobOrder creation applies safe defaults)
**Functional requirement:** FR-13
**Dependency:** Sprint 21 complete

### Background

CR13's `create_job` cannot create a JobOrder under any input combination. Three structural issues stack: (1) the parameter names (`website_sector_range`, `website_salary_range`, `website_location`, `fee`) do not match real Bullhorn API field names in the local instance; (2) `_missing_job_required_fields` rejects null values for those parameters before metadata resolution runs while `_validate_job_fields_known` rejects non-null values for the same parameters after resolution — no value satisfies both gates; (3) structured parameters bypass metadata discovery entirely. CR14 fixes this by adopting a `fields: dict` signature identical to `create_contact`, and externalising instance-specific concerns (aliases, required fields, defaults) to environment variables via a new `joborder_config.py` module.

### Tasks

#### T22.1 — Refactor `create_job` signature
**File:** `src/bullhorn_mcp/server.py`

Change the signature to:

```python
@mcp.tool()
def create_job(
    clientCorporation: dict,
    clientContact: dict,
    title: str,
    fields: dict | None = None,
) -> str:
```

`clientCorporation`, `clientContact`, and `title` remain explicit named parameters because they are Bullhorn's hard API minimum. Everything else flows through `fields`.

Remove the following:
- `source`, `grade`, `fee`, `salary`, `website_sector_range`, `website_salary_range`, `website_location`, `publicDescription`, `description`, `owner`, `status`, `isOpen`, `customText12`, `extra_fields` parameters
- `JOB_REQUIRED_BUSINESS_FIELDS` constant
- `_missing_job_required_fields` helper
- `_validate_job_fields_known` helper
- `_validate_job_reference` helper (replaced by inline checks per T22.2)

`fields` is treated as a free-form dict — caller may use API names, metadata labels, or configured aliases. Owner remains optional in `fields` and falls back to `resolve_caller()` when absent, identical to `create_contact`.

**Unit tests** (replace all existing CR13 `TestCreateJob` tests):
- `test_create_job_minimal_success` — only `clientCorporation`, `clientContact`, `title`, no env config; assert `client.create("JobOrder", payload)` called with those three plus auto-stamped owner.
- `test_create_job_requires_client_corporation` — missing or non-dict returns `clientCorporation_required`; no API call.
- `test_create_job_rejects_malformed_client_corporation` — dict without `id`; same error.
- `test_create_job_requires_client_contact` — missing or non-dict returns `clientContact_required`.
- `test_create_job_rejects_malformed_client_contact` — dict without `id`; same error.
- `test_create_job_requires_title` — missing, empty, or whitespace-only returns `title_required`.
- `test_create_job_fields_passthrough` — arbitrary `fields={"source": "Email", "salary": 90000}` appear in payload.
- `test_create_job_alias_resolution` — `fields={"sector": "Tech"}` with `BULLHORN_JOBORDER_ALIASES='{"sector": "customText1"}'` produces `customText1` in payload, not `sector`.
- `test_create_job_defaults_applied` — caller omits status; env default `"status": "Accepting Candidates"` in payload.
- `test_create_job_caller_overrides_default` — caller supplies `status="Closed"`; env default does not win.
- `test_create_job_required_validation_passes` — env required `["source"]`; caller supplies `source`; create succeeds.
- `test_create_job_required_validation_fails` — env required `["source"]`; caller omits source; returns `required_fields_missing` with `["source"]`.
- `test_create_job_required_via_alias` — env required `["sector"]` with alias `"sector" → "customText1"`; validates `customText1` presence in payload.
- `test_create_job_owner_auto_populated` — no owner, mock `resolve_caller()` returning `{"id": 42}`; payload has `owner: {"id": 42}`.
- `test_create_job_explicit_owner_wins` — `fields={"owner": {"id": 99}}`; `resolve_caller()` not called; payload preserves caller owner.
- `test_create_job_identity_resolution_fails` — `resolve_caller()` raises; returns `identity_resolution_failed`.
- `test_create_job_payload_no_unexpected_keys` — payload audit: raw PUT body contains only resolved caller fields + defaults + owner. No `website_*` injection.

#### T22.2 — Inline relationship validation
**File:** `src/bullhorn_mcp/server.py`

Replace `_validate_job_reference` with direct inline checks at the top of `create_job`:

```python
if not isinstance(clientCorporation, dict) or "id" not in clientCorporation:
    return format_response({"error": "clientCorporation_required", "message": "clientCorporation must be an object containing an id."})

if not isinstance(clientContact, dict) or "id" not in clientContact:
    return format_response({"error": "clientContact_required", "message": "clientContact must be an object containing an id."})

if not isinstance(title, str) or not title.strip():
    return format_response({"error": "title_required", "message": "title must be a non-empty string."})
```

These three are the only hardcoded required fields. Any further requirements come from `BULLHORN_JOBORDER_REQUIRED` (T22.3).

#### T22.3 — Create `src/bullhorn_mcp/joborder_config.py`
**File:** `src/bullhorn_mcp/joborder_config.py` (new)

New module with three loader functions and a shared `_load_json_env` helper:

- `_load_json_env(var_name: str, default)` — reads an env var, parses it as JSON, returns `default` on missing or invalid JSON, logs a warning on parse failure.
- `get_joborder_aliases() -> dict[str, str]` — reads `BULLHORN_JOBORDER_ALIASES` (JSON object); returns dict with all keys lowercased; returns `{}` on error.
- `get_joborder_required() -> list[str]` — reads `BULLHORN_JOBORDER_REQUIRED` (JSON array); returns `[]` on error.
- `get_joborder_defaults() -> dict` — reads `BULLHORN_JOBORDER_DEFAULTS` (JSON object); returns `{}` on error.

Invalid JSON logs a warning and falls back to empty default. Server starts normally.

**Unit tests** in `tests/test_joborder_config.py` (new file):
- `test_get_joborder_aliases_default` — env unset, returns `{}`.
- `test_get_joborder_aliases_valid` — valid JSON object, returns dict with lowercased keys.
- `test_get_joborder_aliases_invalid_json` — malformed JSON, returns `{}` and logs warning.
- `test_get_joborder_aliases_wrong_type` — JSON array instead of object, returns `{}`.
- `test_get_joborder_required_default` — env unset, returns `[]`.
- `test_get_joborder_required_valid` — valid JSON array, returns list.
- `test_get_joborder_required_invalid_json` — malformed JSON, returns `[]` and logs warning.
- `test_get_joborder_defaults_default` — env unset, returns `{}`.
- `test_get_joborder_defaults_valid` — valid JSON object, returns dict.
- `test_get_joborder_defaults_invalid_json` — malformed JSON, returns `{}` and logs warning.

#### T22.4 — Wire env aliases into `FIELD_ALIASES` at startup
**File:** `src/bullhorn_mcp/metadata.py`

Import `get_joborder_aliases` from the new module and extend `FIELD_ALIASES["JobOrder"]` at module load:

```python
from .joborder_config import get_joborder_aliases

FIELD_ALIASES: dict[str, dict[str, str]] = {
    "ClientContact": {
        "job title": "occupation",
    },
    "JobOrder": {
        "published description": "publicDescription",
        "public description": "publicDescription",
        "publish on website": "customText12",
        **get_joborder_aliases(),
    },
}
```

Env entries take precedence over hardcoded entries on key conflict. Operators must restart the server to pick up alias changes.

**Unit tests** in `tests/test_metadata.py`:
- `test_field_aliases_joborder_includes_env_entries` — set `BULLHORN_JOBORDER_ALIASES`, reload `metadata` module, assert `FIELD_ALIASES["JobOrder"]` contains env entries.
- `test_field_aliases_env_overrides_hardcoded` — env defines `"publish on website"` mapped to a different field; env entry wins.
- `test_field_aliases_hardcoded_intact_when_env_empty` — no env set; hardcoded entries still present.

#### T22.5 — Apply defaults and env-required validation in `create_job`
**File:** `src/bullhorn_mcp/server.py`

Implement the resolution order in the refactored `create_job` body:

1. Build `caller_fields` dict from `fields` plus the three named params.
2. Owner fallback: if `"owner"` not in `caller_fields`, call `resolve_caller(client)`; on `IdentityResolutionError` return `identity_resolution_failed` response. If owner is present, pass through existing `client.resolve_owner()` logic (supports name string, `{"id": int}`, ambiguous list).
3. `resolved_caller = metadata.resolve_fields("JobOrder", caller_fields)`
4. `resolved_defaults = metadata.resolve_fields("JobOrder", get_joborder_defaults())`
5. `merged = {**resolved_defaults, **resolved_caller}` — caller values always win.
6. Resolve env-required entries through alias map by passing `{k: None for k in get_joborder_required()}` through `resolve_fields`. Validate all resolved keys are present and non-empty in `merged`; if not, return `required_fields_missing` response.
7. `client.create("JobOrder", merged)`.

#### T22.6 — Update `.env.example`
**File:** `.env.example`

Add under a clearly labelled section:

```
# === JobOrder per-instance configuration (all optional) ===

# Field aliases: JSON object of {alias_lowercase: api_field_name}.
# Extends hardcoded FIELD_ALIASES with instance-specific mappings.
# BULLHORN_JOBORDER_ALIASES='{"sector": "customText1", "salary range": "customText10", "location": "customText11", "grade": "correlatedCustomText2", "fee": "feeArrangement"}'

# Additional required fields beyond title/clientCorporation/clientContact.
# Format: JSON array of API names or aliases.
# BULLHORN_JOBORDER_REQUIRED='["source", "salary"]'

# Default values applied when caller omits a field. Caller values always win.
# Format: JSON object of {field_name_or_alias: value}.
# BULLHORN_JOBORDER_DEFAULTS='{"status": "Accepting Candidates", "isOpen": true, "customText12": 0}'
```

#### T22.7 — Update README
**File:** `README.md`

a. Update the `create_job` usage example to the new dict-based signature:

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

b. Add a `### JobOrder Per-instance Configuration` subsection under the hosted deployment section. Explain the three env vars, their JSON format, alias resolution order, and recommend using `get_entity_fields("JobOrder")` to discover API field names when setting up a new instance.

#### T22.8 — E2E-style mocked HTTP tests
**File:** `tests/test_server.py`

Replace the existing `test_e2e_create_job` with:

- `test_e2e_create_job_minimal` — mock CorporateUser query, JobOrder PUT, JobOrder GET. Call `create_job(clientCorporation={"id": 1}, clientContact={"id": 2}, title="Engineer")`. Assert raw PUT body is exactly `{"clientCorporation": {"id": 1}, "clientContact": {"id": 2}, "title": "Engineer", "owner": {"id": <caller_id>}}`.
- `test_e2e_create_job_with_aliases_and_defaults` — set all three env vars; call with caller `fields` using aliases; assert raw PUT body has all keys in API-name form, env defaults applied for omitted fields, no alias keys leaking through.

#### T22.9 — Removal verification test
**File:** `tests/test_server.py`

- `test_joborder_no_legacy_validation` — assert that `_missing_job_required_fields`, `_validate_job_fields_known`, `_validate_job_reference`, and `JOB_REQUIRED_BUSINESS_FIELDS` are no longer importable from or present as attributes of `bullhorn_mcp.server`. Use `hasattr` or `inspect` checks.

### Acceptance criteria

1. `create_job` is callable with only `clientCorporation`, `clientContact`, and `title` and creates a JobOrder successfully (assuming `BULLHORN_JOBORDER_REQUIRED` is empty and the instance accepts that minimal payload).
2. `clientCorporation` missing or malformed returns `clientCorporation_required` without calling Bullhorn.
3. `clientContact` missing or malformed returns `clientContact_required` without calling Bullhorn.
4. `title` missing or empty returns `title_required` without calling Bullhorn.
5. `fields` accepts arbitrary keys including aliases, API names, and metadata labels.
6. `BULLHORN_JOBORDER_ALIASES` extends `FIELD_ALIASES["JobOrder"]` at module load; env entries override hardcoded on conflict.
7. `BULLHORN_JOBORDER_DEFAULTS` values are applied to fields the caller does not supply; caller values always win.
8. `BULLHORN_JOBORDER_REQUIRED` entries are validated as present after defaults are merged.
9. `BULLHORN_JOBORDER_REQUIRED` entries written as aliases resolve to API names before validation.
10. Owner falls back to `resolve_caller()` when not supplied; `IdentityResolutionError` returns `identity_resolution_failed`. Caller-supplied owner always wins.
11. Invalid JSON in any env var causes a logged warning and falls back to the empty default. Server starts normally.
12. `JOB_REQUIRED_BUSINESS_FIELDS`, `_missing_job_required_fields`, `_validate_job_fields_known`, and `_validate_job_reference` are removed from `server.py`.
13. README `create_job` example reflects the dict-based signature.
14. `.env.example` includes the three new vars under a `JobOrder per-instance configuration` section.
15. All existing non-CR13-`create_job` tests pass. CR13 `create_job` tests are replaced by the CR14 test list.

### What was delivered

- `src/bullhorn_mcp/joborder_config.py` (new): `get_joborder_aliases()`, `get_joborder_required()`, `get_joborder_defaults()` — each reads from a corresponding env var, parses JSON, logs warning on invalid JSON, and falls back to the empty default. Server starts normally on misconfiguration.
- `src/bullhorn_mcp/metadata.py`: imports `get_joborder_aliases` and extends `FIELD_ALIASES["JobOrder"]` with `**get_joborder_aliases()` at module load. Env entries override hardcoded ones on conflict.
- `src/bullhorn_mcp/server.py`: `create_job` refactored to `(clientCorporation: dict, clientContact: dict, title: str, fields: dict | None = None)`. Legacy helpers `JOB_REQUIRED_BUSINESS_FIELDS`, `_validate_job_reference`, `_missing_job_required_fields`, `_validate_job_fields_known` removed. Resolution order: inline validation → owner fallback → `resolve_fields` on caller fields → `resolve_fields` on env defaults → merge (defaults first, caller wins) → env-required validation → `client.create("JobOrder", merged)`. Import of `FIELD_ALIASES` from metadata removed (no longer needed in server.py).
- `.env.example`: added `BULLHORN_JOBORDER_ALIASES`, `BULLHORN_JOBORDER_REQUIRED`, `BULLHORN_JOBORDER_DEFAULTS` under a `JobOrder per-instance configuration` section.
- `README.md`: updated `create_job` usage example to dict-based signature; added `### JobOrder Per-instance Configuration` subsection before Hosted Authentication Model.
- `tests/test_joborder_config.py` (new): 10 tests for all three config loaders.
- `tests/test_metadata.py`: 3 new `TestCR14JobOrderEnvAliases` tests for env alias inclusion, env-override-hardcoded, and hardcoded-intact-when-env-empty.
- `tests/test_server.py`: `TestCreateJob` replaced (17 new CR14 unit tests); `TestCreateJobReviewFixes` removed; `test_e2e_create_job` replaced with `test_e2e_create_job_minimal` + `test_e2e_create_job_with_defaults`; `test_joborder_no_legacy_validation` added.
- **305 tests passing, 0 failing.** Net change: −18 old tests + 33 new tests = +15.

### Review cycle findings

- **M1 — `owner_ambiguous` path in `create_job` had no test.** The branch where `client.resolve_owner()` returns a list (caller supplies a name string resolving to multiple CorporateUsers) was untested. Added `test_create_job_owner_ambiguous` covering this path. Pattern to remember: whenever a new tool adopts the owner-resolution path from `create_contact`, check that `owner_ambiguous` is also covered in the new tool's tests.

### Expected test count after Sprint 22

Previous: 290. Removed 18 (CR13 create_job unit + review-fix + E2E). Added 33 (17 unit + 10 joborder_config + 3 metadata + 2 E2E + 1 removal). **Actual: 305 passing, 0 failing.**

---

## Sprint 23: CR15 — Shortlist Candidates to a Job

**User stories:** US-27, US-28
**FR:** FR-14
**Tag target:** v0.0.23

**Goal:** Add `shortlist_candidate` and `shortlist_candidates` MCP tools that create `JobSubmission` records in Bullhorn, auto-stamp `sendingUser` from the authenticated MCP user, perform idempotent duplicate pre-checks, and read the target status from environment configuration.

### Architecture additions

- `src/bullhorn_mcp/shortlist_config.py` (new) — `get_shortlist_status()` reads `BULLHORN_SHORTLIST_STATUS`, defaults to `"Shortlisted"`.
- `src/bullhorn_mcp/metadata.py` — `FIELD_ALIASES["JobSubmission"] = {}` slot reserved.
- `src/bullhorn_mcp/server.py` — `_shortlist_one()` internal helper, `shortlist_candidate` MCP tool, `shortlist_candidates` MCP tool, startup status validation.
- `tests/test_shortlist_config.py` (new) — env loader unit tests.

### Tasks

#### T23.1 — Add `shortlist_config.py`
**File:** `src/bullhorn_mcp/shortlist_config.py` (new)

```python
"""Per-instance JobSubmission configuration loaded from environment variables."""

import os

DEFAULT_SHORTLIST_STATUS = "Shortlisted"


def get_shortlist_status() -> str:
    """Return the configured JobSubmission status for shortlisting.

    Reads BULLHORN_SHORTLIST_STATUS; falls back to DEFAULT_SHORTLIST_STATUS.
    """
    return os.environ.get("BULLHORN_SHORTLIST_STATUS", DEFAULT_SHORTLIST_STATUS)
```

**Tests:** `tests/test_shortlist_config.py` — 3 tests (default, custom, env isolation).

#### T23.2 — Reserve `FIELD_ALIASES["JobSubmission"]`
**File:** `src/bullhorn_mcp/metadata.py`

Add `"JobSubmission": {}` to `FIELD_ALIASES`. No loader wired in this sprint; the slot ensures `resolve_fields("JobSubmission", ...)` is safe and future env-alias support has a home.

#### T23.3 — Implement `_shortlist_one` internal helper
**File:** `src/bullhorn_mcp/server.py`

```python
def _shortlist_one(
    job_id: int,
    candidate_id: int,
    resolved_status: str,
    resolved_fields: dict,
    resolved_sending_user: dict | None,
    client,
) -> dict:
```

Not decorated with `@mcp.tool()`. Called by both public tools. Returns a plain dict (not JSON string):

1. **Duplicate check**: `client.query("JobSubmission", where=f"candidate.id={candidate_id} AND jobOrder.id={job_id}", fields=["id","status","dateAdded","sendingUser"])`. If non-empty: `{"duplicate": True, "existing": data[0]}`.
2. **Build payload**: start with `{"candidate": {"id": candidate_id}, "jobOrder": {"id": job_id}, "status": resolved_status}`.
3. **Merge `resolved_fields`**: update payload (caller wins on conflicts; `status` in `resolved_fields` is intentionally dropped since `status` is the dedicated parameter — handled by not putting it in `resolved_fields` in the callers).
4. **Auto-stamp `dateWebResponse`**: if not in payload, set `int(time.time() * 1000)`.
5. **Auto-stamp `sendingUser`**: if `resolved_sending_user` is not None and `"sendingUser"` not in payload, set `payload["sendingUser"] = resolved_sending_user`.
6. **Create**: `client.create("JobSubmission", payload)`. Return `{"duplicate": False, **result}`.

#### T23.4 — Implement `shortlist_candidate` MCP tool
**File:** `src/bullhorn_mcp/server.py`

```python
@mcp.tool()
def shortlist_candidate(
    job_id: int,
    candidate_id: int,
    status: str | None = None,
    fields: dict | None = None,
) -> str:
```

Flow:
1. Validate `job_id > 0` and `candidate_id > 0`; return structured error if not.
2. Resolve status: `status or get_shortlist_status()`.
3. Run startup validation once (see T23.6).
4. `client = get_client()`, `metadata = get_metadata()`.
5. Resolve fields: `metadata.resolve_fields("JobSubmission", fields or {})`.
6. Attempt `resolve_caller(client)` for `sendingUser`; on `IdentityResolutionError` log WARNING and use `None`.
7. Call `_shortlist_one(...)`. Return `format_response(result)`.

#### T23.5 — Implement `shortlist_candidates` MCP tool
**File:** `src/bullhorn_mcp/server.py`

```python
@mcp.tool()
def shortlist_candidates(
    job_id: int,
    candidate_ids: list[int],
    status: str | None = None,
    fields: dict | None = None,
) -> str:
```

Flow:
1. Validate `job_id > 0`; return structured error if not.
2. Resolve status, client, metadata once.
3. Resolve fields once.
4. Resolve `sendingUser` once via `resolve_caller()` (or None on failure).
5. Loop over `candidate_ids`. For each: call `_shortlist_one`; catch all exceptions; map outcome to `{"candidate_id": ..., "status": "created"|"duplicate"|"error", ...}`.
6. Return `format_response({"job_id": job_id, "results": results, "summary": {"created": N, "duplicates": N, "errors": N}})`.

Empty `candidate_ids` returns zero-count summary immediately, no loop.

#### T23.6 — Startup status validation
**File:** `src/bullhorn_mcp/server.py`

Module-level flag `_shortlist_status_validated: bool = False`.

```python
def _validate_shortlist_status_once(metadata, configured_status: str) -> None:
    global _shortlist_status_validated
    if _shortlist_status_validated:
        return
    _shortlist_status_validated = True
    try:
        fields_meta = metadata.get_fields("JobSubmission")
        status_field = next((f for f in fields_meta.get("fields", []) if f.get("name") == "status"), None)
        if status_field:
            valid = [o.get("value") for o in status_field.get("options", [])]
            if valid and configured_status not in valid:
                _logger.warning(
                    "BULLHORN_SHORTLIST_STATUS=%r is not in the JobSubmission status "
                    "picklist for this instance. Valid values: %s",
                    configured_status,
                    valid,
                )
    except Exception:
        pass
```

The `reset_client` autouse fixture in `tests/test_server.py` must also reset `_shortlist_status_validated = False`.

#### T23.7 — Update `.env.example` and `README.md`

**`.env.example`** — add at the end:

```
# === Shortlist (JobSubmission) per-instance configuration ===

# Status string used when shortlisting candidates to a job via
# shortlist_candidate / shortlist_candidates. Must match a configured
# JobSubmission status in your Bullhorn instance. Default: "Shortlisted".
# The server logs a warning at startup if this value isn't in the
# JobSubmission status picklist for your instance.
# BULLHORN_SHORTLIST_STATUS=Shortlisted
```

**`README.md`** — add "Shortlisting candidates to a job" subsection with example calls for `shortlist_candidate` and `shortlist_candidates`, and a note about `BULLHORN_SHORTLIST_STATUS`.

#### T23.8 — Write tests

**`tests/test_shortlist_config.py`** (new):
- `test_default_status_when_env_unset`
- `test_custom_status_when_env_set`
- `test_whitespace_preserved`

**`tests/test_server.py`** — add `TestShortlistCandidate` (14 tests), `TestShortlistCandidates` (7 tests), `TestShortlistStartupValidation` (4 tests), `TestSprint23ShortlistE2E` (2 tests). Full test list per CR15.md testing section.

### Acceptance criteria

1. `shortlist_candidate(job_id, candidate_id)` creates a `JobSubmission` with status defaulting to `BULLHORN_SHORTLIST_STATUS` (default `"Shortlisted"`).
2. Caller-supplied `status=` parameter overrides the env default.
3. Optional `fields` dict is merged after `metadata.resolve_fields("JobSubmission", fields)`.
4. `sendingUser` is auto-stamped from `resolve_caller()` when not in `fields`.
5. If `fields` contains `sendingUser`, caller wins.
6. `dateWebResponse` is auto-stamped to current Unix ms when not in `fields`.
7. Duplicate pre-check runs before `client.create`; existing submission returned with `duplicate: true`, no new record created.
8. `shortlist_candidates` loops over `_shortlist_one`, resolves identity once, returns per-candidate results and summary.
9. Startup logs WARNING if configured status is absent from the JobSubmission status picklist.
10. Stdio mode works — `sendingUser` falls back to API user with a logged warning.
11. All existing 306 tests pass.

### What was delivered

- `src/bullhorn_mcp/shortlist_config.py` (new): `get_shortlist_status()` — reads `BULLHORN_SHORTLIST_STATUS`, defaults to `"Shortlisted"`.
- `src/bullhorn_mcp/metadata.py`: `FIELD_ALIASES["JobSubmission"] = {}` slot reserved for future env aliases.
- `src/bullhorn_mcp/server.py`: `_validate_shortlist_status_once()`, `_shortlist_one()` internal helper, `shortlist_candidate` MCP tool, `shortlist_candidates` MCP tool. `import time` added.
- `.env.example`: `BULLHORN_SHORTLIST_STATUS` documented under Shortlist section.
- `README.md`: "Shortlist candidates to a job" section with single/batch examples and per-instance config table.
- `tests/test_shortlist_config.py` (new): 3 env loader tests.
- `tests/test_server.py`: `reset_client` fixture extended to reset `_shortlist_status_validated`. Added `TestShortlistCandidate` (14 tests), `TestShortlistCandidates` (7 tests), `TestShortlistStartupValidation` (4 tests), `TestSprint23ShortlistE2E` (2 tests).
- `PRD.md`: FR-14 added; US-27 and US-28 added.
- `IMPLEMENTATION-PLAN.md`: Sprint 23 row and section added.
- **337 tests passing, 0 failing.** Net change: +31 new tests.

### Review cycle findings

Three moderate findings were identified and fixed during the Sprint 23 review cycle.

**M1 — `status` override via `fields` dict bypassed the env-default path.**
A caller who passed `status` inside the optional `fields` dict would silently overwrite the env-default (and any explicit `status=` parameter) because `payload.update(resolved_fields)` executed after status was set. Fixed by removing `status` from the resolved fields before the merge and re-applying the explicit/default status after, so the precedence chain (`status=` param > env default) is preserved.

**M2 — Missing `candidate_id` validation in `shortlist_candidates`.**
The batch helper `_shortlist_one()` assumed `candidate_id` was always a valid integer but `shortlist_candidates` did not validate the type of each element in the `candidate_ids` list. A non-integer value would propagate to the Bullhorn API and produce an opaque error. Fixed by adding an early type-check in `_shortlist_one()` that returns a structured error result for non-integer candidate IDs, matching the pattern used for duplicate-detection failures.

**M3 — No identity-failure test in `TestShortlistCandidates`.**
The batch tool's behaviour when `resolve_caller()` raises `IdentityResolutionError` (identity unavailable for all candidates) was not covered. Fixed by adding a test that mocks the identity call to raise and asserts all results carry `identity_error: true` and the summary shows 0 successes.

**Final state: 340 tests passing, 0 failing. Tagged v0.0.23.**

### Expected test count after Sprint 23

Previous: 306. Added 31 new tests + 3 review-cycle tests. **Actual: 340 passing, 0 failing.** Tagged v0.0.23.

---

## Sprint 24 — CR16: Blanket soft-delete filter

### What was built

Added `exclude_deleted: bool = True` default parameter to `BullhornClient.search()` and `BullhornClient.query()`. When true, the client automatically appends `AND isDeleted:0` (Lucene) or `AND isDeleted=false` (SQL) to every query, wrapping the caller expression in parentheses to preserve boolean precedence. This fixes false-positive duplicate detection (soft-deleted records appearing as potential duplicates) and protects all current and future callers without requiring per-call-site filter discipline.

Cleaned up now-redundant explicit `isDeleted:0` fallbacks in `list_jobs`, `list_candidates`, `list_contacts`, `list_companies`. Removed the `AND isDeleted=false` clause from `_shortlist_one`'s duplicate pre-check. Renamed `_company_name_search_query` → `_company_broad_query` (the function no longer carries the isDeleted responsibility). Added 13 new tests; updated 1 existing test whose URL assertion changed shape due to the new wrapping.

### Files changed

- `CR16.md`: spec document.
- `src/bullhorn_mcp/client.py`: `exclude_deleted` parameter on `search()` and `query()`.
- `src/bullhorn_mcp/server.py`: cleanup of call-site filters, helper rename, docstring updates.
- `tests/test_client.py`: `TestExcludeDeletedFilter` class (7 tests); updated `test_search_with_extra_params`.
- `tests/test_server.py`: `TestCR16DeletedRecordFilter` class (6 tests).
- `IMPLEMENTATION-PLAN.md`: Sprint 24 row and section added.

### Review cycle findings

One moderate finding was identified and fixed during the Sprint 24 review cycle.

**M1 — `test_find_duplicate_contacts_company_search_excludes_deleted` only exercised the company-search leg.**
The test mock returned empty data for the ClientCorporation search, causing `find_duplicate_contacts` to exit early with `company_not_found` before ever issuing the ClientContact search. The contact-search isDeleted filter was untested. Fixed by returning an exact-match company from the mock so the function proceeds to the ClientContact search, and adding `assert len(captured_urls) == 2` to confirm both searches run.

**Final state: 366 tests passing, 0 failing. Tagged v0.0.24.**

### Expected test count after Sprint 24

Previous: 340. Added 13 new tests + 1 review-cycle fix (renamed test, added guard). **Actual: 366 passing, 0 failing.** Tagged v0.0.24.

---

## Sprint 25 — CR17: Fix JobSubmission fields=* error

### What was built

Added `JobSubmission` to `DEFAULT_FIELDS` in `src/bullhorn_mcp/client.py` with a safe explicit field list: `id,status,dateAdded,candidate(id,firstName,lastName),jobOrder(id,title),sendingUser(id,firstName,lastName)`. This fixes the `errors.allFieldsNotAllowed` error that occurred when `BullhornClient.create("JobSubmission", …)` called `self.get("JobSubmission", id)` with the default `fields="*"` fallback. The Panel's Bullhorn tenant rejects `fields=*` on JobSubmission, causing the shortlist tools to report false errors even though the records were successfully created.

Also bundled: CR16 code changes (exclude_deleted filter on search/query, _company_broad_query rename, list_* tool cleanup) that were committed in the same batch as CR17 since they were interleaved in the same files.

### Files changed

- `CR17.md`: spec document.
- `src/bullhorn_mcp/client.py`: added `JobSubmission` to `DEFAULT_FIELDS`.
- `tests/test_client.py`: `test_default_fields_jobsubmission`; `test_create_jobsubmission_does_not_request_all_fields`.

### Review cycle findings

Two moderate findings were identified and fixed during the Sprint 25 review cycle.

**M1 — `test_search_with_extra_params` assertion too loose.**
Changed `assert "sender.id" in url` to `assert "sender.id%3A1" in url` to verify both the field path and the value `1` are present in the URL-encoded query.

**M2 — `_company_broad_query("")` behavior change undocumented.**
After CR16, calling `find_duplicate_companies` with an empty name sends `isDeleted:0` (not `name:*` as before). Added `test_find_duplicate_companies_empty_name_sends_isdeleted_filter` to document and guard this behavior.

**Final state: 369 tests passing, 0 failing. Tagged v0.0.25.**

### Expected test count after Sprint 25

Previous: 366. Added 2 CR17 tests (test_default_fields_jobsubmission, test_create_jobsubmission_does_not_request_all_fields) + 1 review-cycle test (test_find_duplicate_companies_empty_name_sends_isdeleted_filter). **Actual: 369 passing, 0 failing.** Tagged v0.0.25.

---

## Sprint 26 — CR18: Dynamic tool descriptions from Bullhorn /meta at startup

### What was built

New `src/bullhorn_mcp/descriptions.py` module. `enrich_tool_descriptions(mcp, client)` (async) is called once in `main()` via `asyncio.run()` before `mcp.run()`. Fetches `/meta/{entity}` for 9 entities (Candidate, ClientContact, ClientCorporation, JobOrder, JobSubmission, Note, Placement, UserMessage, CorporateUser) and appends a compact `## Field reference` section to each relevant tool description. Picklist values are inlined for fields named `status`, `employmentType`, `category`, `type`, `source`. `BullhornMetadata.get_fields()` extended to retain picklist `options` in its projection. The entire enrichment block is wrapped in try/except — failure logs a warning and keeps static docstrings intact.

### Files changed

- `CR18.md`: spec document.
- `src/bullhorn_mcp/descriptions.py`: new module (`SUPPORTED_ENTITIES`, `TOOL_ENTITY_MAP`, `build_entity_section()`, `enrich_tool_descriptions()`).
- `src/bullhorn_mcp/metadata.py`: `get_fields()` retains `options` in projection.
- `src/bullhorn_mcp/server.py`: `main()` calls `enrich_tool_descriptions(mcp, client)` and stores result as `_metadata`.
- `tests/test_descriptions.py`: async tests for enrichment logic.

### Review cycle findings

Two moderate findings were identified and fixed during the Sprint 26 review cycle.

**M1 — `enrich_tool_descriptions` discarded its `BullhornMetadata` instance.**
The function originally returned `None`; `main()` had no reference to the metadata object. Fixed by returning the `BullhornMetadata` instance from `enrich_tool_descriptions` and storing it as `_metadata` in `main()`, preventing a second round of `/meta` calls at runtime.

**M2 — `get_entity_fields` missing from `TOOL_ENTITY_MAP`.**
The tool was not listed in `TOOL_ENTITY_MAP`, so it received no field-reference section in its description. Fixed by adding `get_entity_fields` mapped to all 9 supported entities.

**Final state: 389 tests passing, 0 failing. Tagged v0.0.26.**

### Expected test count after Sprint 26

Previous: 369. Added Sprint 26 async tests for descriptions module. **Actual: 389 passing, 0 failing.** Tagged v0.0.26.

---

## Sprint 27 — CR19: Candidate creation and CV parsing

### What was built

Six new MCP tools: `create_candidate`, `find_duplicate_candidates`, `parse_cv`, `parse_cv_text`, `create_candidate_from_cv`, `attach_cv`. New module `src/bullhorn_mcp/candidate_config.py` (mirrors `joborder_config.py`) for per-instance env configuration (`BULLHORN_CANDIDATE_ALIASES`, `BULLHORN_CANDIDATE_REQUIRED`, `BULLHORN_CANDIDATE_DEFAULTS`). `FIELD_ALIASES["Candidate"]` added with `"job title" → occupation` and env aliases. Multipart client methods use `_request_multipart` with 60 s timeout. `create_candidate_from_cv` child-record failures are best-effort with warnings. `attach_cv` is a two-call commit pattern: Call 1 = preview (nothing written), Call 2 = commit (using `fields_to_update` list or `force_all=True`). `_strip_contact_title()` extended to also strip `title` + `name` from Candidate payloads.

### Files changed

- `CR19.md`: spec document.
- `src/bullhorn_mcp/candidate_config.py`: new module.
- `src/bullhorn_mcp/server.py`: 6 new tool handlers; `_strip_contact_title` updated; `_check_candidate_duplicates` private helper.
- `src/bullhorn_mcp/client.py`: `_request_multipart`, `parse_resume_file`, `parse_resume_text`, `attach_file` methods.
- `tests/test_candidate_tools.py`: new test file covering all 6 tools.

### Review cycle findings

Six findings were identified and fixed during the CR19 review cycle (2026-05-13).

**C1 — `create_candidate_from_cv` Candidate write payload never verified.**
No test asserted the actual fields POSTed when creating a Candidate from a parsed CV. Fixed by adding payload-assertion checks to `test_create_from_cv_binary_success` and `test_create_from_cv_text_success`.

**M1 — `create_candidate` required-fields check fired against unresolved caller fields.**
The required-fields validation ran before `metadata.resolve_fields("Candidate", fields)` was called, so field aliases and label names could bypass or incorrectly fail the check. Fixed by resolving `fields` via `metadata.resolve_fields("Candidate", fields)` before merging with defaults, matching the `create_job` pattern.

**M2 — `attach_cv` commit path did not strip invalid `title` field.**
`_strip_contact_title` was not called on the update payload in the commit path, and `"title"` was not excluded from the diff loop. Fixed by adding `"title"` to the diff exclusion set and calling `_strip_contact_title` before `client.update`.

**M3 — `create_candidate` `clientCorporation` guard fired before label resolution.**
The guard that prevents setting `clientCorporation` ran before `metadata.resolve_fields("Candidate", merged)`, allowing a label name to bypass the restriction. Fixed by adding a second post-resolution guard after label resolution, matching the `update_record` pattern.

**M4 — `create_candidate_from_cv` skipped `BULLHORN_CANDIDATE_REQUIRED` validation.**
The required-fields check from `get_candidate_required()` was never applied in the CV-to-candidate path. Fixed by adding the check after `_truncate_against_meta`.

**New tests added:** `test_create_candidate_rejects_client_corporation_via_label` (covers M3 post-resolution guard) and `test_create_from_cv_required_fields_missing` (covers M4 required-fields path).

**Final state: 450 tests passing, 0 failing.**

### Expected test count after Sprint 27

Previous: 389. Added 6-tool test suite in `test_candidate_tools.py` + 2 review-cycle regression tests. **Actual: 450 passing, 0 failing.**

---

## Sprint 28 — CR20: Extend `add_note` to 7 entity types

### What was built

Extended `add_note` in `server.py` and `BullhornClient.add_note()` in `client.py` to support 7 entity types: Candidate, ClientContact, ClientCorporation, JobOrder, Placement, Lead, Opportunity (previously only ClientContact and ClientCorporation were supported).

Added `commenting_person_id: int | None` parameter to `BullhornClient.add_note()`; the `add_note` MCP tool in `server.py` resolves this from `resolve_caller()` with a graceful `IdentityResolutionError` fallback (omits `commentingPerson` from the payload rather than failing).

**Bug fixed:** `commentingPerson` was previously mis-set to the target contact's entity ID. It is now correctly set to the calling user's CorporateUser ID, sourced from `resolve_caller()`.

Added `_NOTE_TARGET_ENTITIES` set in `server.py` to gate the `entity_type` parameter. Added `_ENTITY_FIELD` dispatch dict in `client.py` to map each entity type to its Bullhorn Note association field name and association style.

### Files changed

- `src/bullhorn_mcp/server.py`: `add_note` tool updated — `_NOTE_TARGET_ENTITIES` set, `entity_id` param added, `commenting_person_id` resolved via `resolve_caller()`; `ValueError` added to except clause.
- `src/bullhorn_mcp/client.py`: `add_note()` signature extended with `commenting_person_id` param; `_ENTITY_FIELD` dispatch dict added; to-many association fields (Placement, Lead, Opportunity) use `[{"id": id}]` list-of-id-dicts; single-valued fields (Candidate/ClientContact use `personReference`, ClientCorporation uses `clientCorporation`, JobOrder uses `jobOrder`).

### Key patterns

- `_NOTE_TARGET_ENTITIES` in `server.py` and `_ENTITY_FIELD` in `client.py` must be kept in sync whenever a new entity type is added.
- Bullhorn Note to-many associations (Placement, Lead, Opportunity) require a list of ID dicts: `[{"id": entity_id}]`.
- Bullhorn Note single-valued associations: `personReference` for Candidate/ClientContact, `clientCorporation` for ClientCorporation, `jobOrder` for JobOrder.

### Review cycle findings

One finding was identified and fixed during the Sprint 28 review cycle.

**M1 — `ValueError` from `resolve_caller()` was not caught.**
The `add_note` tool's except clause only caught `Exception`; a `ValueError` raised by `resolve_caller()` when the caller's Bullhorn user cannot be resolved would propagate uncaught. Fixed by adding `ValueError` to the except clause alongside the existing `IdentityResolutionError` fallback path.

**Final state: 461 tests passing, 0 failing. Tagged v0.0.28.**

### Expected test count after Sprint 28

Previous: 450. Added tests covering 7-entity `add_note` dispatch, `commentingPerson` fix, and M1 ValueError guard. **Actual: 461 passing, 0 failing.** Tagged v0.0.28.

---

## Sprint 29 — CR20: Pagination `start` parameter for list and search tools

### What was built

Added a `start: int = 0` pagination parameter to 6 MCP tools: `list_jobs`, `list_candidates`, `list_contacts`, `list_companies`, `search_entities`, and `query_entities`. The parameter is forwarded directly to the existing `start` kwarg on `client.search()` and `client.query()`. No changes to `client.py` were required — the client methods already accepted and forwarded `start` to the Bullhorn API.

### Files changed

- `src/bullhorn_mcp/server.py`: `start: int = 0` parameter added to `list_jobs`, `list_candidates`, `list_contacts`, `list_companies`, `search_entities`, and `query_entities`; each forwards `start=start` to the relevant client call.

### Review cycle findings

No critical or moderate issues were found during the Sprint 29 review cycle.

**Minor — no lower-bound validation on `start`.**
A negative `start` value is accepted and forwarded to Bullhorn without validation. This is consistent with the existing behaviour of the `limit` parameter, which also has no lower-bound guard. Noted for awareness; no fix applied.

**Final state: 473 tests passing, 0 failing. Tagged v0.0.29.**

### Expected test count after Sprint 29

Previous: 461. Added 12 new pagination forwarding tests + corrected 2 existing test assertions. **Actual: 473 passing, 0 failing.** Tagged v0.0.29.

---

## CR27 — POST /upload-cv HTTP endpoint for automated CV uploads

### What was built

Added a `POST /upload-cv` HTTP route to the FastMCP ASGI app in `server.py`. The endpoint accepts CV files as raw `multipart/form-data` bytes — bypassing the MCP tool layer so the binary transfer never appears in the conversation context. Intended for automated workflows (Claude containers, email pipelines) that cannot obtain an Entra OIDC token.

Authentication uses a pre-shared secret (`X-Upload-Secret` header / `UPLOAD_SECRET` env var). The endpoint refuses to operate at all if `UPLOAD_SECRET` is not set (400), and returns 401 on missing or wrong secret.

Two behaviours depending on the `candidate_id` form field:
- **Create path** (no `candidate_id`): base64-encodes the file bytes and calls `create_candidate_from_cv` internally. Supports `force` and `format` fields.
- **Attach path** (`candidate_id` provided): calls `client.attach_file("Candidate", id, bytes, filename, mime, None, "CV")` directly.

The handler function is `_upload_cv_handler(request)` and is registered via `mcp.custom_route("/upload-cv", methods=["POST"])`. Sync client calls are wrapped in `asyncio.to_thread` to avoid blocking the event loop.

### Files changed

- `src/bullhorn_mcp/server.py`: added `import hmac` + Starlette `Request`/`JSONResponse`/`Response` imports; added `_upload_cv_handler` async function and route registration.
- `tests/test_server.py`: added `TestCVUploadEndpoint` class with 8 async tests (stub-request pattern).
- `.env.example`: added `UPLOAD_SECRET` section.
- `README.md`: added `### Automated CV Upload` subsection under Hosted Deployment.

### Final state

**544 tests passing, 0 failing.**

### Review findings (f684bfc)

- **C1 (fixed):** Create path returned HTTP 200 when `create_candidate_from_cv` returned an error JSON string (e.g. `identity_resolution_failed` from `resolve_caller()` having no Entra token). Fix: parse the result JSON; if an `"error"` key is present, return JSONResponse with status 500.
- **M1 (fixed):** Added `test_upload_cv_create_returns_tool_error_as_500` to verify the handler returns 500 when the tool function returns an error JSON string.
- The create path will return 500 with `identity_resolution_failed` for automated callers without an Entra token. Providing `owner` via `fields_override` is a workaround if the caller knows the Bullhorn CorporateUser ID.

**Final state after review: 545 tests passing, 0 failing. Tagged v0.0.39.**

## CR28 — Surface pagination metadata on list/search/query tools

**Problem:** `search()`, `query()`, and `get_association()` discarded Bullhorn's `total` field. The LLM had no way to tell when results were truncated.

**Solution:** Added `search_with_meta`, `query_with_meta`, `get_association_with_meta` to `client.py` returning `{ data, total, start, count }`. Existing bare-list methods delegate to these and remain unchanged (zero impact on internal callers). Nine user-facing MCP tools switch to the envelope variant via a new `_paginate_envelope` helper in `server.py`. `search_emails` gained a `start` parameter.

**Response shape (all 9 tools):**
```json
{
  "data": [...],
  "pagination": { "total": 1234, "start": 0, "count": 50, "has_more": true, "next_start": 50 }
}
```

**Tests:** 559 passing (39 new). (One additional test landed post-tag — see verified suite count.)

---

## Sprint 30 — CR29: `get_contact` tool

**Status: COMPLETE**
**563 tests passing. Tag v0.0.41 applied after review cycle.**
**User stories:** US-36, FR-18
**Target tag:** v0.0.41
**Expected test delta:** 559 → ~563 (+4)

### Context

`get_job`, `get_candidate`, and `get_company` all exist, but there is no `get_contact`. Consultants who want to inspect a single contact by ID must fall back to `query_entities`, which requires knowing Bullhorn SQL syntax. This is a parity gap.

### Implementation patterns (verified against existing code)

| Pattern | Source location |
|---|---|
| Tool shape | Mirrors `get_company` at `server.py:543` exactly (signature, error handler, TOOL_ENTITY_MAP entry) |
| `mock_client` fixture | `tests/test_server.py:14-41` — `get` has no `_with_meta` wrapper; set `mock_client.get.return_value` directly |

### Task T30.1 — `get_contact` tool

**File: `src/bullhorn_mcp/server.py`** — add after `get_company` (~line 561):

```python
@mcp.tool()
def get_contact(contact_id: int, fields: str | None = None) -> str:
    """Get details for a specific client contact by ID.

    Args:
        contact_id: The ClientContact ID
        fields: Comma-separated fields to return
                (default: id,firstName,lastName,name,email,phone,occupation,
                 status,clientCorporation,owner,dateAdded)

    Returns:
        JSON object with contact details.

    Note on notes: use get_notes_for_entity("ClientContact", contact_id) for contact notes.
    """
    try:
        client = get_client()
        result = client.get(entity="ClientContact", entity_id=contact_id, fields=fields)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"
```

**File: `src/bullhorn_mcp/descriptions.py`** — add to `TOOL_ENTITY_MAP`:
```python
"get_contact": ["ClientContact"],
```

**Tests** (`tests/test_server.py`, new class `TestGetContact`, +4 tests):
- `test_get_contact_default_fields` — verifies `client.get` called with `entity="ClientContact"`, `entity_id=123`, `fields=None`.
- `test_get_contact_custom_fields` — verifies `fields="id,email"` passed through.
- `test_get_contact_api_error` — `client.get` raises `BullhornAPIError`; response starts with `"ERROR:"`.
- `test_get_contact_auth_error` — `client.get` raises `AuthenticationError`; response starts with `"ERROR:"`.

### Verification

After implementation:
1. `.venv/bin/pytest` — all ~563 tests pass, 0 failures.
2. `grep -n "get_contact" src/bullhorn_mcp/server.py` — tool appears.
3. `grep -n "get_contact" src/bullhorn_mcp/descriptions.py` — key in `TOOL_ENTITY_MAP`.
4. Tag v0.0.41 after review cycle passes.

### Review cycle findings

**No critical issues. No moderate issues.** One minor:

- **m1: PRD.md still labels `get_contact` as "Planned (CR29)"** — The chore commit updated IMPLEMENTATION-PLAN.md but not the FR-18 status annotation in PRD.md. Fixed in post-review commit (PRD.md updated to "Implemented (CR29)").

563 tests passing, tagged v0.0.41.

---

## Sprint 31 — CR30: `get_job_submissions` tool

**Status: COMPLETE**
**User stories:** US-37, FR-18
**Target tag:** v0.0.42
**Expected test delta:** ~563 → ~570 (+7)

### Context

There is no dedicated tool to fetch the submission pipeline for a job. Agents must infer they should use `query_entities(entity="JobSubmission", where="jobOrder.id=X")` — which works only if the model knows the Bullhorn entity schema. A dedicated tool makes this reliable across all models.

### Implementation patterns (verified against existing code)

| Pattern | Source location |
|---|---|
| Tool shape | Uses `query_with_meta` + `_paginate_envelope`, same as `list_contacts` at `server.py:386` |
| `_paginate_envelope` helper | `server.py:252` |
| `query_with_meta` signature | `client.py:276` — `(entity, where, fields, count, start, order_by, exclude_deleted=True)` |
| `mock_client` fixture | `tests/test_server.py:14-41` — `_wrap_with_meta` closure delegates `query_with_meta.side_effect` to `query.return_value` |

### Task T31.1 — `get_job_submissions` tool

**File: `src/bullhorn_mcp/server.py`** — add alongside the other read tools:

```python
@mcp.tool()
def get_job_submissions(
    job_id: int,
    status: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """Get all candidate submissions (pipeline) for a specific job.

    Args:
        job_id: The JobOrder ID to fetch submissions for
        status: Filter by submission status (e.g., "Shortlisted", "Interviewing",
                "Offered", "Placed"). Omit to return all statuses.
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset (default 0). Use with limit to page through results.
        fields: Comma-separated fields to return
                (default: id,candidate(id,firstName,lastName,email),
                 status,dateAdded,sendingUser(id,name))

    Returns:
        JSON object with ``data`` (array of job submissions) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - get_job_submissions(job_id=12345) — All submissions for job 12345
        - get_job_submissions(job_id=12345, status="Shortlisted") — Shortlisted only
        - get_job_submissions(job_id=12345, limit=50, start=0) — First 50 results
    """
    try:
        client = get_client()

        where = f"jobOrder.id={job_id}"
        if status:
            where += f' AND status="{status}"'

        default_fields = "id,candidate(id,firstName,lastName,email),status,dateAdded,sendingUser(id,name)"
        meta = client.query_with_meta(
            entity="JobSubmission",
            where=where,
            fields=fields or default_fields,
            count=limit,
            start=start,
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"
```

**File: `src/bullhorn_mcp/descriptions.py`** — add to `TOOL_ENTITY_MAP`:
```python
"get_job_submissions": ["JobSubmission"],
```

**Tests** (`tests/test_server.py`, new class `TestGetJobSubmissions`, +7 tests):
- `test_get_job_submissions_basic` — `query_with_meta` called with `where="jobOrder.id=12345"`, default fields, `count=20`, `start=0`; response has `data` and `pagination` keys.
- `test_get_job_submissions_status_filter` — `status="Shortlisted"` results in `where='jobOrder.id=12345 AND status="Shortlisted"'`.
- `test_get_job_submissions_pagination` — `limit=10, start=10` forwarded as `count=10, start=10`; `next_start` in envelope is populated.
- `test_get_job_submissions_custom_fields` — caller-supplied `fields` overrides the default field string.
- `test_get_job_submissions_empty` — `query_with_meta` returns `{data: [], total: 0, start: 0, count: 0}`; response shows empty `data` with `has_more: false`.
- `test_get_job_submissions_api_error` — `query_with_meta` raises `BullhornAPIError`; response starts with `"ERROR:"`.
- `test_get_job_submissions_auth_error` — `query_with_meta` raises `AuthenticationError`; response starts with `"ERROR:"`.

**Test fixture gotcha:** the fixture delegates `query_with_meta.side_effect` to `query.return_value`. Tests that set `query_with_meta.return_value` directly must also set `mock_client.query_with_meta.side_effect = None` first. Error tests should set `mock_client.query.side_effect = BullhornAPIError(...)` (not on `query_with_meta`) to trigger the error through the closure.

### Verification

After implementation:
1. `.venv/bin/pytest` — all ~570 tests pass, 0 failures.
2. `grep -n "get_job_submissions" src/bullhorn_mcp/server.py` — tool appears.
3. `grep -n "get_job_submissions" src/bullhorn_mcp/descriptions.py` — key in `TOOL_ENTITY_MAP`.
4. Tag v0.0.42 after review cycle passes.

### Review cycle findings

**No critical issues.** One moderate:

- **M1: `test_get_job_submissions_pagination` used `is not None` instead of exact value** — The assertion `assert pagination["next_start"] is not None` did not verify the computed value; the correct assertion is `== 20` (i.e. `start + limit` when `has_more` is true). Fixed to match the established pattern for all other pagination tests in the file.

570 tests passing, tagged v0.0.42.

---

## Sprint 32: CR31 — Extend update_record to Support Candidate — COMPLETE

**Change request:** CR31.md
**User stories:** US-39
**Dependency:** Sprint 31 complete
**Risk:** Near zero — all logic paths already implemented; docstring and tests only.

**What was delivered:** Updated `update_record` docstring in `server.py` to list `"Candidate"` as a valid entity type alongside `"ClientContact"` and `"ClientCorporation"`. Added Candidate example and noted `title`-stripping behaviour. Added `TestUpdateRecordCandidate` in `tests/test_server.py` with 4 tests: basic update call-through, `title` stripping with warnings, name recomputation via GET when only `firstName` supplied, and `BullhornAPIError` handling. 575 tests passing.

### Background

`update_record` already supports Candidate at the code level:
- `_strip_contact_title` strips `title` from Candidate payloads (entity check at line 43 of server.py).
- Name recomputation fires for `entity in ("Candidate", "ClientContact")` (line 1207).
- `client.update()` and `get_metadata().resolve_fields()` are generic.

The only gap is the docstring — it still lists only `"ClientContact"` and `"ClientCorporation"` as valid entity values, which prevents LLMs from using the tool for Candidate records.

### Tasks

#### T32.1 — Update `update_record` docstring
**File:** `src/bullhorn_mcp/server.py`

Change:
- `entity: "ClientContact" or "ClientCorporation"` → `entity: "ClientContact", "ClientCorporation", or "Candidate"`
- Add a Candidate example: `- update_record("Candidate", 11234, {"occupation": "Head of Engineering", "dateAvailable": 1735689600000})`
- Add a note mirroring the existing ClientContact note: `title` is stripped from Candidate payloads (Candidate has no `title` field; use `occupation` for job title).

No logic changes.

#### T32.2 — Add `TestUpdateRecordCandidate` tests
**File:** `tests/test_server.py`

New class `TestUpdateRecordCandidate` with 4 tests:

- `test_update_candidate_basic` — calls `update_record("Candidate", 11234, {"occupation": "Head of Engineering"})`, verifies `client.update` called with `"Candidate"`, `11234`, and resolved fields.
- `test_update_candidate_strips_title` — passes `{"title": "Mr", "occupation": "CTO"}`; verifies `title` stripped from payload and response contains `warnings`.
- `test_update_candidate_name_recomputed` — passes `{"firstName": "John"}` only (one-sided); verifies `client.get` fetches current name fields and `name` is recomputed in the update payload. (Note: the CR31.md plan description incorrectly stated both firstName and lastName would be passed — those two claims are mutually exclusive; the test correctly implements the one-sided path that exercises `client.get`.)
- `test_update_candidate_api_error` — `client.update` raises `BullhornAPIError`; response contains `"ERROR:"`.

**Expected test delta:** +4 tests (571 → 575).

### Verification

1. `.venv/bin/pytest` — 575 tests pass, 0 failures.
2. `grep -A5 "def update_record" src/bullhorn_mcp/server.py` — docstring includes `"Candidate"`.
3. Tag v0.0.43 after review cycle passes.

---

## Sprint 33: CR32 — Tearsheet (Hotlist) Management — COMPLETE

**Change request:** CR32.md
**User stories:** US-40, US-41, US-42, US-43, US-44
**Dependency:** Sprint 32 complete (clean baseline; Sprint 32 is independent but should land first for test numbering)
**Risk:** Medium — net-new client methods (`add_association` uses PUT, `remove_association` uses DELETE). Verify Bullhorn returns 200 (not 204) on association DELETE before tagging; adjust `_request()` success codes if needed.

**What was delivered:** Added `Tearsheet` to `DEFAULT_FIELDS` in `client.py`. Added `add_association()` and `remove_association()` methods to `BullhornClient` (PUT/DELETE to `/entity/{entity}/{entity_id}/{association}/{comma-joined-ids}`). Added 5 MCP tools (`list_tearsheets`, `get_tearsheet`, `create_tearsheet`, `add_to_tearsheet`, `remove_from_tearsheet`) to `server.py`. Registered `Tearsheet` in `SUPPORTED_ENTITIES` and `TOOL_ENTITY_MAP` in `descriptions.py`. Added `TestAssociationMethods` (6 tests) to `test_client.py` and `TestTearsheetTools` (14 tests) to `test_server.py`. **595 tests passing.**

### Tasks

#### T33.1 — Add `Tearsheet` to `DEFAULT_FIELDS` in `client.py`
**File:** `src/bullhorn_mcp/client.py`

Add:
```python
"Tearsheet": "id,name,description,owner,dateAdded",
```

#### T33.2 — Add `add_association` and `remove_association` methods to `BullhornClient`
**File:** `src/bullhorn_mcp/client.py`

Add two new methods after `get_association`:

```python
def add_association(
    self,
    entity: str,
    entity_id: int,
    association: str,
    ids: list[int],
) -> dict:
    id_str = ",".join(str(i) for i in ids)
    return self._request("PUT", f"/entity/{entity}/{entity_id}/{association}/{id_str}")

def remove_association(
    self,
    entity: str,
    entity_id: int,
    association: str,
    ids: list[int],
) -> dict:
    id_str = ",".join(str(i) for i in ids)
    return self._request("DELETE", f"/entity/{entity}/{entity_id}/{association}/{id_str}")
```

**Risk note:** `_request()` currently accepts 200 and 201 as success codes. If Bullhorn returns 204 for association DELETE, these calls will raise `BullhornAPIError`. Verify during integration testing and add 204 to `_request()` success codes if needed.

**Unit tests** (`tests/test_client.py`, new class `TestAssociationMethods`, 6 tests):
- `test_add_association_single` — verifies PUT to `/entity/Tearsheet/55/candidates/101`
- `test_add_association_multiple` — verifies PUT with comma-joined IDs `/entity/Tearsheet/55/candidates/101,102,103`
- `test_remove_association_single` — verifies DELETE to `/entity/Tearsheet/55/candidates/101`
- `test_remove_association_multiple` — verifies DELETE with comma-joined IDs
- `test_add_association_api_error` — 400 response raises `BullhornAPIError`
- `test_remove_association_api_error` — 400 response raises `BullhornAPIError`

#### T33.3 — Add five tearsheet tools to `server.py`
**File:** `src/bullhorn_mcp/server.py`

Add the following tools after `get_company` (placement: alongside other `get_`/`list_` tools, before `search_entities`):

**`list_tearsheets`** — `search_with_meta("Tearsheet", query or "", fields, count=limit, start=start, sort="-dateAdded")` → `_paginate_envelope`. Accepts `query`, `limit=20`, `start=0`, `fields`.

**`get_tearsheet`** — Two sequential calls: `client.get("Tearsheet", tearsheet_id)` for metadata; `client.get_association_with_meta("Tearsheet", tearsheet_id, "candidates", fields, count=candidate_limit, start=0)` for members. Merges into `tearsheet["candidates"] = _paginate_envelope(...)`. Accepts `tearsheet_id`, `candidate_limit=200`, `candidate_fields`.

**`create_tearsheet`** — Builds `{"name": name}`, adds `description` if provided, resolves owner from identity (same pattern as `create_company`) or uses explicit `owner: int`. Calls `client.create("Tearsheet", payload)`. Returns `format_response(result)`. Accepts `name`, `description=None`, `owner: int | None = None`.

**`add_to_tearsheet`** — Calls `client.add_association("Tearsheet", tearsheet_id, "candidates", candidate_ids)`, returns `{"tearsheet_id", "added", "count"}`. Accepts `tearsheet_id: int`, `candidate_ids: list[int]`.

**`remove_from_tearsheet`** — Calls `client.remove_association("Tearsheet", tearsheet_id, "candidates", candidate_ids)`, returns `{"tearsheet_id", "removed", "count"}`. Accepts `tearsheet_id: int`, `candidate_ids: list[int]`.

All tools catch `(AuthenticationError, BullhornAPIError)` and return `f"ERROR: {e}"`.

**Unit tests** (`tests/test_server.py`, new class `TestTearsheetTools`, 14 tests):
- `test_list_tearsheets_default` — `search_with_meta` called with `entity="Tearsheet"`, empty query; response has `data` and `pagination` keys.
- `test_list_tearsheets_with_query` — query string forwarded correctly.
- `test_list_tearsheets_pagination` — `limit` and `start` forwarded; `next_start` populated in response.
- `test_get_tearsheet_returns_metadata_and_members` — `client.get` and `get_association_with_meta` both called; response contains `candidates.data`.
- `test_get_tearsheet_custom_candidate_fields` — `candidate_fields` forwarded to `get_association_with_meta`.
- `test_create_tearsheet_basic` — `client.create` called with `name` and resolved owner.
- `test_create_tearsheet_explicit_owner` — explicit `owner` int used; identity resolution not called.
- `test_create_tearsheet_identity_resolution_fails` — `resolve_owner` returns None; response contains `identity_resolution_failed`.
- `test_create_tearsheet_with_description` — description included in payload.
- `test_add_to_tearsheet_single` — `add_association` called with correct args; response contains `added` list and `count`.
- `test_add_to_tearsheet_multiple` — multiple IDs forwarded as a list.
- `test_remove_from_tearsheet_single` — `remove_association` called; response contains `removed` list.
- `test_remove_from_tearsheet_multiple`
- `test_tearsheet_tool_api_error` — `BullhornAPIError` surfaces as `"ERROR:"` (covers one representative tool).

#### T33.4 — Register `Tearsheet` in `descriptions.py`
**File:** `src/bullhorn_mcp/descriptions.py`

Add `"Tearsheet"` to `SUPPORTED_ENTITIES`.

Add to `TOOL_ENTITY_MAP`:
```python
"list_tearsheets": ["Tearsheet"],
"get_tearsheet": ["Tearsheet"],
"create_tearsheet": ["Tearsheet"],
"add_to_tearsheet": ["Tearsheet"],
"remove_from_tearsheet": ["Tearsheet"],
```

**Expected test delta:** +20 tests (+6 client, +14 server). Total: 575 → 595.

### Integration testing notes

- Verify Bullhorn returns 200 (not 204) for `DELETE /entity/Tearsheet/{id}/candidates/{ids}`. If 204 is returned, add it to `_request()`'s success-code check.
- Verify `Tearsheet` has an `isDeleted` field. If `list_tearsheets` returns a Bullhorn API error about an unknown field, add `"Tearsheet"` to `_ENTITIES_WITHOUT_ISDELETED` in `client.py` (same fix applied for `ClientCorporation` and `UserMessage`).

### Verification

After implementation:
1. `.venv/bin/pytest` — all 595 tests pass.
2. `grep -n "list_tearsheets\|get_tearsheet\|create_tearsheet\|add_to_tearsheet\|remove_from_tearsheet" src/bullhorn_mcp/server.py` — all 5 tools present.
3. `grep -n "Tearsheet" src/bullhorn_mcp/descriptions.py` — in `SUPPORTED_ENTITIES` and `TOOL_ENTITY_MAP`.
4. Tag v0.0.44 after review cycle passes.

### Review cycle findings

**M2 (genuine, fixed):** `add_to_tearsheet` and `remove_from_tearsheet` had no guard against empty `candidate_ids`, which would produce a malformed Bullhorn URL (e.g. `/entity/Tearsheet/55/candidates/`). Fixed with an early-return validation before the try block, consistent with the `shortlist_candidates` pattern. Two tests added (597 total).

**M1 (false positive):** Plan-to-implementation mismatch flagged -- `resolve_caller` vs `resolve_owner`. This was a false positive. `resolve_owner()` is a client method that takes a user identifier string or dict; `resolve_caller()` is the identity function that extracts the authenticated user from the Entra token. The correct pattern for auto-stamping owner is `resolve_caller()` + `{"id": caller["id"]}`, which is the same approach used in `create_company` and `create_contact`. The CR32.md plan used the wrong function name. No code change was needed.

**Tag:** v0.0.44

---

## Sprint 35: CR34 — Trim Startup Tool-Description Enrichment (Context-Weight Reduction) — COMPLETE

**Change request:** CR34.md
**PRD requirement:** NFR-8 (Tool Description Context Budget)
**User stories:** none (non-functional efficiency requirement; no user-facing behaviour change)
**Dependency:** Sprint 34 complete (clean baseline at v0.0.45). Must land **before** any future CR35 (tool consolidation) — both edit `TOOL_ENTITY_MAP` in `descriptions.py`.
**Risk:** Low-to-medium — description text only, no tool runtime behaviour changes. Main risk is description-presence test churn (existing tests assert on the old maximalist field dump and must be repointed).

### Problem

Measured against the live tenant (deployed server, commit `8362aef`), the startup enrichment in `descriptions.py` produces a **~111k-token** tool-description payload (~118k including parameter schemas). The four generic tools each carry the full field lists of all 10 entities (`search_entities` ~12.97k, `query_entities` ~12.92k, `update_record` ~12.86k, `get_entity_fields` ~12.82k = **~51.6k combined**). Single-entity tools inline every field of their entity uncapped (Candidate 274 fields ~3.0k, Placement 295 fields ~3.2k), repeated across every tool that touches that entity. This loads into model context whenever the connector is enabled, including conversations that never touch Bullhorn, and clients that load tools eagerly (claude.ai) pay it before the user types anything.

The enrichment works as designed; it is maximalist where it should be selective. `get_entity_fields` already exists as the on-demand full-discovery path, so the entire field catalogue does not need preloading.

### Goal

Cut the tool-description payload from ~111k to roughly **~15k tokens** (~80% reduction) without losing capability — full field discovery stays available via `get_entity_fields`. Keep the useful parts of enrichment inline: live field names, required-field flags, inlined picklist values, and configured custom fields.

### Current state (verified 2026-06-23)

- `descriptions.py` defines `SUPPORTED_ENTITIES` (10 entities), `PICKLIST_FIELDS_TO_EXPAND` (`status, employmentType, category, type, source`), `TOOL_ENTITY_MAP` (38 tools mapped), `build_entity_section(entity, fields)` (single render mode, no level), and `enrich_tool_descriptions(mcp, client)`.
- No `select_fields`, no `GENERIC_DISCOVERY_TOOLS`, no `MAX_FIELDS_PER_ENTITY`, and `build_entity_section` has no `level` parameter. None of CR34 is implemented.

### Tasks

#### T35.1 — Add `select_fields(entity, meta_fields) -> list[dict]` helper
**File:** `src/bullhorn_mcp/descriptions.py`

Returns a curated, de-duplicated, ordered field list drawn from the live `/meta` fields, in this priority order:
1. **DEFAULT_FIELDS** for the entity (`from .client import DEFAULT_FIELDS`), in declared order. These are comma-separated strings containing association syntax such as `candidate(id, name)`; parse the base name before `(` to match `/meta` (field is `candidate`, type TO_ONE). Skip any name not present in `/meta`.
2. **Required fields** (`required: true`).
3. **Picklist fields** whose name is in `PICKLIST_FIELDS_TO_EXPAND`.
4. **Configured custom fields**: name matches the Bullhorn custom-field pattern (`custom(Text|Int|Float|Date|Big)\d+`, plus `customObject*`) **AND** `label != name` (an unconfigured custom field keeps its label equal to the API name; a configured one has an admin-set label). Confirmed live: `customText41` → "Candidate Source - This Placement" (kept), bare `customText40` → "customText40" (dropped).

De-duplicate by name preserving first occurrence, then apply a safety cap `MAX_FIELDS_PER_ENTITY = 40`. Order guarantees the cap only trims the lowest-priority custom fields, never required/picklist fields. Entities with no DEFAULT_FIELDS entry (Note, CorporateUser) fall through to steps 2-4.

- **Unit tests** (`tests/test_descriptions.py`):
  - `test_select_fields_includes_default_fields` — composite names parsed to base, matched against `/meta`.
  - `test_select_fields_includes_required` and `test_select_fields_includes_picklist`.
  - `test_select_fields_includes_configured_custom` — `label != name` custom field kept.
  - `test_select_fields_excludes_unconfigured_custom` — `label == name` custom field dropped.
  - `test_select_fields_dedupes` — a field qualifying under two rules appears once.
  - `test_select_fields_respects_cap_priority` — with >40 fields, required/picklist retained and only low-priority customs trimmed.
  - `test_select_fields_no_default_fields_entry` — Note/CorporateUser fall through cleanly.

#### T35.2 — Add render levels to `build_entity_section`
**File:** `src/bullhorn_mcp/descriptions.py`

Change signature to `build_entity_section(entity, meta_fields, level)`:
- **`level="full"`** (entity-specific tools): render the full `select_fields(entity, meta_fields)` result with type, label, `[required]`, and inlined `[Valid values: ...]` for picklist fields. ~300-500 tok/entity.
- **`level="compact"`** (generic tools): render only the DEFAULT_FIELDS subset as `name (type) — label` lines, **no** picklist value expansion. ~1.2k per generic tool across all 10 entities.

- **Unit tests:**
  - `test_build_entity_section_full_inlines_picklist_and_required` — `full` contains `[required]` and a `Valid values:` line.
  - `test_build_entity_section_compact_omits_picklist` — `compact` lists only DEFAULT_FIELDS names/types, no `Valid values:`.

#### T35.3 — Add `GENERIC_DISCOVERY_TOOLS` and rewire `enrich_tool_descriptions`
**File:** `src/bullhorn_mcp/descriptions.py`

- Add `GENERIC_DISCOVERY_TOOLS = {"search_entities", "query_entities", "update_record", "get_entity_fields"}` (the four tools mapped to all `SUPPORTED_ENTITIES`).
- In `enrich_tool_descriptions`: for tools in `GENERIC_DISCOVERY_TOOLS`, render every supported entity at `level="compact"` and append a trailing pointer line: `For the full field list of any entity, call get_entity_fields(entity="<Entity>").` For all other tools in `TOOL_ENTITY_MAP`, render their entities at `level="full"`.
- Per-entity and per-tool try/except graceful-fallback behaviour is unchanged.

- **Unit tests:**
  - `test_enrich_generic_tools_compact_with_pointer` — a generic tool (e.g. `update_record`) contains compact field names plus the `get_entity_fields` pointer, and **not** a `Valid values:` line.
  - `test_enrich_entity_tool_full` — an entity tool (e.g. `list_candidates`) contains the full set with a known required field and a `Valid values:` line.
  - `test_enrich_no_section_exceeds_cap` — no rendered entity section lists more than ~45 fields (cap 40 + footer).

#### T35.4 — Add `get_entity_fields` pointer to static docstrings of the four generic tools
**File:** `src/bullhorn_mcp/server.py`

Add a one-line `get_entity_fields(entity="<Entity>")` mention to the **static** docstrings of `search_entities`, `query_entities`, `update_record`, and `get_entity_fields`, so the guidance survives the enrichment's try/except fallback path (which appends nothing).

- **Unit test:** extend the existing graceful-fallback test to assert each of the four generic tools' base docstrings mention `get_entity_fields`.

#### T35.5 — Audit and repoint existing description tests
**File:** `tests/test_descriptions.py` (and any field-presence assertions elsewhere)

Existing tests assert on the old maximalist dump (e.g. presence of a long-tail field on a generic tool, or full field lists). Repoint them to the new compact/full expectations. The graceful-fallback test itself is otherwise unchanged.

### Projected result (from CR34.md)

| Component                  | Before | After (est.) |
|----------------------------|--------|--------------|
| Generic tools (4, compact) | ~51.6k | ~5k          |
| Entity tool sections (full)| ~59.4k | ~10k         |
| **Description total**      | ~111k  | ~15k         |
| Parameter schemas          | ~7k    | ~7k          |
| **Tool payload total**     | ~118k  | ~22k         |

### Verification

1. `.venv/bin/pytest` — all tests pass (expected delta: net new `select_fields`/level tests minus any removed maximalist-dump assertions).
2. Run the enrichment against the live tenant (script in `CR34-prompt-check.md` Part 1) and confirm: total description payload under ~20k tok; each generic tool under ~1.5k tok and still containing real field names plus the `get_entity_fields` pointer; no entity section exceeds ~45 fields; `list_candidates` retains a `[required]` marker and a `Valid values:` line; `list_placements` retains `customText41` ("Candidate Source - This Placement"); an unconfigured custom field (label == name) is absent.
3. Confirm the four generic tools' static docstrings mention `get_entity_fields`.
4. Server-side confirmation (CR34-prompt-check.md Part 2): after `git pull` + `systemctl restart bullhorn-mcp.service`, the deployed total matches the local Part 1 number.
5. Smoke test: `get_entity_fields` still returns full lists; a normal search/query/update works; `update_record` can still name common fields without first calling `get_entity_fields`.
6. Tag the next patch version after the review cycle passes.

### Forward reference: CR35 (not yet specified)

CR34.md notes a planned **CR35** for tool consolidation/removal. No `CR35.md` exists yet, so it is **not planned here**. When authored, sequence it after CR34 — both edit `TOOL_ENTITY_MAP` in `descriptions.py`.

## Sprint 36: CR37 — Make Note-Field Filtering Discoverable — COMPLETE

**Change request:** CR37.md
**PRD requirement:** FR-16 (note retrieval and search)
**Dependency:** Sprint 35 complete (baseline v0.0.46, 648 tests).
**Risk:** Medium — the nested `notes.action` dot notation this sprint builds on is undocumented by Bullhorn. Mitigated by a live two-way canary in `scripts/smoke_read.py`; `/query/NoteEntity` (CR37 Part 3) is the fully-evidenced fallback design.

**Note on process:** this sprint was written up **after** the build. Pre-build sprint planning was skipped and CR37.md served as the specification. The review cycle flagged the missing section (M3), which is why it exists at the level of detail below rather than as a task breakdown.

### Problem

A user asked for contacts whose notes carry a given action. That is a working query on this tenant (`/search/ClientContact?query=notes.action:"BD Call"` returns 1978), but nothing in the tool surface revealed it. The failure was **discoverability, not capability**. Five compounding causes, per CR37 Part 4: no tool description mentioned nested association fields; the `Note` field reference rendered empty at startup so the `action` picklist never reached the agent; `search_notes` actively misdirected the reader; every wrong guess returned HTTP 200 with `total: 0`, indistinguishable from a genuine empty result; and two of the four plausible entry points cannot work by design.

### What shipped

1. **`note_action` parameter** on `list_contacts`, `list_candidates`, `list_jobs`. Validated against the live `Note.action` picklist via the existing `_load_valid_note_actions(metadata)`; rejects unknown values with the valid list in the error; builds `notes.action:"<value>"` with the quoting handled by the server. Falls back to building the clause unvalidated when `/meta` is unavailable, rather than blocking a working search. Tool count unchanged at 38.
2. **Empty-route probe** — `BullhornClient.note_search_returns_results()` issues one match-all `/search/Note` query and caches the verdict per process. Wired into `search_notes`' Lucene branch and (added in the review cycle, M2) into `search_entities(entity="Note")`. On a zero-result search with a zero-result probe, the response gains a `warnings` key naming the routes that do return data. This is a **capability detector, not a fault detector**: if `/search/Note` ever starts returning documents, the warning disappears with no code edit.
3. **Three enrichment field-selection fixes** in `descriptions.py` / `client.py` — `get_meta()` now sends `meta=full` (so `required` is populated at all, a 10-sprint-old latent bug from CR18); `Note` and `CorporateUser` added to `DEFAULT_FIELDS`; `action` added to `PICKLIST_FIELDS_TO_EXPAND`; step 4's custom-field filter tightened to exclude Bullhorn auto-generated labels, plus a step-0 identity seed so `id`/`firstName`/`lastName`/`email` can never be crowded out.
4. **Docstrings** on the three list tools plus `search_entities` and `search_notes`, teaching the nested pattern, the mandatory quoting rule, that results are parent records (deduplicated, never notes), and that `notes.isDeleted` is unsupported.
5. **Repo cleanup** (`.claude/skills/`, `PRD.md`, `NEXT_STEPS.md`) — corrected the false belief that `fieldsFromIndex: false` indicates an unconfigured index, and deleted every reference to the ATS "Advanced Note Searching" UI option, which has no bearing on REST.

### Measured outcomes

- **715 tests passing** (648 baseline → 707 at build → 715 after the review cycle). CR37 estimated ~660; the gap is parametrisation, not extra coverage.
- Token cost of the startup enrichment payload: **48,695 → 56,175 chars (+7,480, ~+1,870 tokens, +15.4%)**, measured live across all 10 `SUPPORTED_ENTITIES`. The increase is dominated by `[required]` markers rendering for the first time (0 → 59) and by the previously empty `Note` section (15 → 755 chars). The tightened custom-field filter pulls the other way (Placement 40 → 25 fields, CorporateUser 30 → 9) and drops 87 fields across all entities, **every one a Bullhorn auto-labelled placeholder**.
- Live-verified counts for `notes.action:"BD Call"`: ClientContact 1978, Candidate 221, JobOrder 34.

### Review cycle findings

- **M1 fixed** — `DEFAULT_FIELDS["Note"]` turned out to be load-bearing for the `add_note` **write** path, not just for enrichment. `add_note()` ends with `get("Note", note_id)`, which falls back to `fields=*` without a `Note` entry, and this tenant rejects that with `400 errors.allFieldsNotAllowed`. So `add_note` had been raising *after* successfully writing the note — the "write reported failure but the record exists" mode. CR37 fixed it incidentally and nothing pinned it: the existing `add_note` tests mock `/entity/Note/{id}` with respx, which does not match on query parameters, so they passed identically either way. Added `test_add_note_read_back_uses_curated_note_fields`, which asserts the read-back's `fields` param equals `DEFAULT_FIELDS["Note"]` and is not `*`, plus a comment on the constant recording the coupling.
- **M2 fixed** — the Change 2 probe was wired into `search_notes` only, so `search_entities(entity="Note")` still returned a silent empty envelope through the same `/search/Note` route, and the same diff's docstring made that route *more* likely to be tried. Probe now also fires there (entity match is case- and whitespace-insensitive), gated on an empty result so it costs nothing on the normal path. Six tests added.
- **M3 fixed, then resolved differently on owner review (2026-07-29).** The finding was that the whole Part 6 deliverable was untracked (`?? .claude/skills/`). It was committed wholesale at v0.0.47; the owner then asked why a load-bearing operational check was living in an agent-context bundle at all. It should not have been. The resolution splits the directory by what the files actually are:
  - **`.claude/skills/` is gitignored** — 3,462 lines of agent working context that largely restates PRD.md, the CRx files and this plan. Local working context, not a repo deliverable.
  - **`.claude/commands/review.md` stays tracked** — it is the repo's only quality gate and the tracked `PROMPT_iterate.md` references it by path.
  - **The three runnable scripts moved to a tracked `scripts/` at repo root** — `smoke_read.py` (the live smoke check and two-way note canary), `meta_dump.py` (`/meta` field inventory for an entity), `measure_descriptions.py` (the enrichment token-cost measurement that CR34 and CR37 both required as an acceptance criterion). These are operational tooling that a person runs, not context an agent reads; nothing about them needed `.claude/`. Their `REPO_ROOT` path depth changed from `parents[4]` to `parents[1]` accordingly.

  Net effect: CR37 Change 1's only stated mitigation for the undocumented `notes.action` dot notation is now versioned, reviewable, and survives a clean checkout — which is what M3 was actually asking for. Verified by running `scripts/smoke_read.py` live post-move: `SMOKE PASS`, all 8 entity checks green, `/search/Note` match-all still `total=0`, nested `notes.action` on ClientContact `total=1974`. **Process learning:** the review named the symptom (untracked file) and the first fix took its framing at face value by tracking the whole directory. The better question — why is this file *there* — came from the owner, not the loop. When a finding says "X is not tracked", check whether X is in the right place before making the location permanent. The other half of M3 — the missing Sprint 36 section — is this section, and stands.
- **Second cycle: clean.** NO CRITICAL ISSUES, MODERATE none. Seven minors logged, none actioned per PROMPT_iterate constraint 1. Tagged v0.0.47 at 715 tests.
- **Pattern learnings:** (1) adding an entity to `DEFAULT_FIELDS` changes `client.get()` for that entity, which puts it on every **write** path that reads its record back — check `add_note`/`update` call sites, not just the enrichment consumer that motivated the change; (2) respx routes do not match on query parameters, so a test asserting a read-back's *behaviour* proves nothing about its *fields* param — assert `route.calls[0].request.url.params` explicitly; (3) when a reliability probe is added to one tool, enumerate every call site of the underlying client method before calling it done (here: 8 `search_with_meta` call sites, of which exactly 2 can reach `/search/Note`); (4) deliverables outside `src/` and `tests/` need an explicit `git status` check before the build commit — an untracked file is invisible to `git diff HEAD~1` and therefore to the review; (5) **every file under `src/` and `tests/` is CRLF and there is no `.gitattributes`.** CR37 appended an LF-only test class into a CRLF file, and the next edit silently normalised 56 lines, inflating that file's diff from ~25 to 137 lines. Check `grep -c $'\r'` against `wc -l` after appending to a test file, or the churn lands in someone else's review.

---

## Sprint 37: CR36 Housekeeping (verified loose ends from the 2026-07 handover audit) - COMPLETE (v0.0.48)

**Change request:** CR36.md (APPROVED for planning 2026-09-23, with replan amendments recorded in the CR)
**PRD requirement:** NFR-3 (Error Handling and Resilience: quote guards return structured errors instead of malformed queries), NFR-6 (Testability: a fresh install must import and run the suite). The doc-sync items keep the PRD and plan the source of truth; no new FR/US.
**User stories:** none (housekeeping; no user-facing behaviour change for any valid input)
**Dependency:** Sprint 36 complete (baseline **v0.0.47, 715 tests**). Lands **before** Sprint 38 (CR38) because the replan rules prioritise carried-over work.
**Risk:** Low. Guards reject only inputs that already produce malformed WHERE clauses. The constant merge must not change the value `search_notes` sends.

### Current state (verified by code search 2026-09-23, nothing implemented)

- `pyproject.toml`: no `fastmcp` in `[project] dependencies`, so a fresh `uv pip install -e ".[dev]"` fails the server import.
- `server.py:1129-1130` `get_job_submissions`: `where += f" AND status='{status}'"` with no quote guard. The template guard already exists in `list_placements` (`server.py:746`) with its test `TestListPlacements::test_invalid_status_returns_error` (`tests/test_server.py:1017`).
- `client.py:523` `resolve_owner`: `where=f"name='{owner}'"` unguarded.
- `identity.py:79` `resolve_caller`: `where=f"email='{email}'"` unguarded.
- `server.py:1800-1822`: `_NOTE_SEARCH_DEFAULT_FIELDS` is byte-identical to `_NOTE_DEFAULT_FIELDS`. Its only consumer is `search_notes` (`server.py:3405`). `_NOTE_ENTITY_SUBJECT_FIELD` (`server.py:1790`) has no references outside its definition in `src/` or `tests/`.
- Docs drift: `CR34.md` Status still `DRAFT (awaiting approval)`. `PRD.md:210` FR-18 still `**Planned (CR30).**`. The README tool listing is not the 38-tool surface. The Architecture Overview total says 630 / v0.0.45.
- Remote branch `origin/claude/fix-api-url-formatting-jn0DQ` still exists.
- **Dropped item:** committing `.claude/skills/`. Superseded by the 2026-07-29 gitignore decision (see CR36.md replan amendments).

### Tasks

#### T37.1, Declare `fastmcp` as a dependency
**File:** `pyproject.toml`
Add `fastmcp` to `[project] dependencies` with a bound that includes the installed version and blocks the next major (check `.venv/bin/pip show fastmcp` first; CR36 cites 3.2.4, so for example `fastmcp>=3.2,<4`). The upper bound exists because of the Sprint 15 breakage from an unpinned major.
- **Verification (not a unit test):** in a scratch dir, fresh clone, then `uv venv && uv pip install -e ".[dev]" && .venv/bin/python -c "import bullhorn_mcp.server"` succeeds. Record the result in the sprint's Actual section.

#### T37.2, Quote guard on `get_job_submissions` `status`
**File:** `src/bullhorn_mcp/server.py`
Before building the WHERE clause, return the same structured error JSON and wording pattern as `list_placements` (`"status must not contain single quotes. Got: ..."`). No HTTP call on rejection.
- **Unit test** (`tests/test_server.py::TestGetJobSubmissions`): `test_invalid_status_returns_error`. Asserts the error JSON and that `query_with_meta` was not called.

#### T37.3, Quote guard on `resolve_owner`
**File:** `src/bullhorn_mcp/client.py`
Reject an owner name containing `'` with `ValueError` naming the offending value, before any request. Check the callers (`create_contact`, `create_company`, `create_job`, `create_tearsheet`, bulk) surface the ValueError through their existing error path. Do not add new handling if they already catch it.
- **Unit test** (`tests/test_client.py::TestResolveOwner`): `test_owner_with_single_quote_raises`. Uses a respx route that must stay uncalled.

#### T37.4, Quote guard on `resolve_caller` email claim
**File:** `src/bullhorn_mcp/identity.py`
An email claim containing `'` raises `IdentityResolutionError` before the CorporateUser query. The cache must not be populated.
- **Unit test** (`tests/test_identity.py::TestResolveCaller`): `test_email_with_single_quote_raises`. The token mock must include `sub` (known fixture trap) and assert `client.query` is not called.

#### T37.5, Collapse the duplicated note constants and delete dead code
**File:** `src/bullhorn_mcp/server.py`
Replace the `_NOTE_SEARCH_DEFAULT_FIELDS` literal with `_NOTE_SEARCH_DEFAULT_FIELDS = _NOTE_DEFAULT_FIELDS`, or point `search_notes` at `_NOTE_DEFAULT_FIELDS` and delete the name. Pick one, and update the "keep in sync" comment to say why. Delete `_NOTE_ENTITY_SUBJECT_FIELD` after re-running `grep -rn "_NOTE_ENTITY_SUBJECT_FIELD" src/ tests/`.
- **Unit test** (`tests/test_server.py`, next to the existing note-constant tests): `test_note_search_fields_are_note_default_fields`. Asserts identity (`is`) if the alias is kept, or that only one constant remains.
- Existing `search_notes` / `get_notes_for_entity` tests must pass **unmodified**.

#### T37.6, Docs of record sync
**Files:** `CR34.md`, `PRD.md`, `README.md`, `IMPLEMENTATION-PLAN.md`
- `CR34.md` Status: `COMPLETE (shipped v0.0.46)`.
- `PRD.md` FR-18 line 210: `**Planned (CR30).**` becomes `**Delivered (CR30).**`.
- `README.md`: bring the tool listing to the actual 38-tool surface, or restructure it as tool families with a pointer to the live descriptions. Owner's call at build time; the smaller diff is preferred.
- `IMPLEMENTATION-PLAN.md`: Architecture Overview test total and header baseline set to this sprint's measured count.
- Doc edits need no tests, but they are reviewed (docs-are-the-interface rule).

#### T37.7, Operational items (rollout, not a diff)
- Owner records the CASE_STUDY.md git-history decision ("accepted: history retained" or "schedule a rewrite"). The build agent writes it into this section once given. **Do not rewrite history in this sprint.**
- Delete the merged remote branch `origin/claude/fix-api-url-formatting-jn0DQ`. This is an outward-facing action, so confirm with the owner before `git push origin --delete`.

### Verification

- [x] `.venv/bin/pytest` green. All 715 pre-existing tests pass with zero modifications.
- [x] Fresh-clone install check from T37.1 passes.
- [x] `grep -n "status='{status}'" src/bullhorn_mcp/server.py` shows the guard directly above the interpolation.
- [x] `grep -rn "_NOTE_ENTITY_SUBJECT_FIELD" src tests` returns nothing.
- [x] One live read-only smoke (`.venv/bin/python scripts/smoke_read.py`) passes, so the constant merge did not change `search_notes` output.
- [x] Local commit `fix: CR36 housekeeping ...`, then review cycle, push, and tag **v0.0.48** after the review cycle passes.

### Expected test count after Sprint 37

Previous: 715. Added 4 (T37.2 1, T37.3 1, T37.4 1, T37.5 1). **Expected: 719. Actual: 719 passing, 0 failing** (`.venv/bin/pytest -q`, 2026-09-23). No pre-existing test was modified.

### Build notes (2026-09-23)

- **T37.1:** `fastmcp>=3.2,<4` added. Fresh-install check (repo tree copied to a scratch dir, `uv venv && uv pip install -e ".[dev]"`, then `import bullhorn_mcp.server`) printed `ok`. The fresh resolve picked **fastmcp 3.4.7**, not the local 3.2.4. That is inside the bound, and the local venv stays at 3.2.4, so the suite has not yet been run against 3.4.x. Worth one run before the next deployment.
- **T37.3 caller audit:** all five `resolve_owner` call sites already catch `ValueError`, so the new guard rides the existing no-match error path with no new handling: `bulk.py` (failed-row tuple), `search_emails` (`user_not_found`), `create_contact` / `create_job` / `create_candidate` (`owner_not_found`). `create_company` and `create_tearsheet` do not call `resolve_owner` (the plan listed them speculatively).
- **T37.5:** alias kept (`_NOTE_SEARCH_DEFAULT_FIELDS = _NOTE_DEFAULT_FIELDS`) rather than deleting the name, so `search_notes` and existing tests are untouched. The comment keeps the CR25 reason (both note endpoints reject `clientCorporation`). The live smoke passed after the merge: `SMOKE PASS`, `/search/Note` match-all `total=0`, nested `notes.action` `total=2012`.
- **T37.6:** README restructured into tool families listing all 38 tools, checked by diffing the list against the `@mcp.tool` defs. **Not changed (out of T37.6 scope, noted for a future doc sync):** the README "Supported write targets" list still shows only ClientCorporation / ClientContact / JobOrder / Note, although Candidate, JobSubmission (shortlist) and Tearsheet writes now exist, and the "Features" bullets predate CR19+.
- **T37.7:** remote branch `origin/claude/fix-api-url-formatting-jn0DQ` (tip `64ad4b5`, confirmed merged into `origin/main`) **deleted 2026-09-23** with owner approval. **CASE_STUDY.md: accepted, history retained** (owner, 2026-09-23). The owner's requirement is that the file is not in the repo going forward, and that already holds: it was reverted in `c570499` (Jan 2026), is absent from the tree and index, and `.gitignore:41` blocks it from being re-added. A history rewrite was rejected because it cannot remove the content: this repo is a public GitHub fork of `osherai/bullhorn-mcp-python`, whose public history still holds `cdca5f8`, and fork networks share objects, so the SHA stays reachable. The cost would have been rewriting 135 of 137 commits and all 47 tags, plus a force-push. T37.7 is closed.
- **Learning, line endings:** the memory/plan claim that "every file under `src/` and `tests/` is CRLF" is **wrong**. It is per-file: `client.py`, `test_client.py`, `test_server.py` and `pyproject.toml` (mostly) are CRLF, while `server.py`, `identity.py` and `test_identity.py` are LF. Check `git show HEAD:<file> | grep -c $'\r'` for the specific file before editing, and match it.

### Review cycle findings

- **Cycle 1 (reviewed `7142cbb` + `bf91c18` as `git diff HEAD~2`): clean.** 0 CRITICAL, 0 MODERATE. Six minors logged, not fixed per PROMPT_iterate constraint 1:
  - **m1:** a `resolve_owner` quote-rejection `ValueError` surfaces under the `owner_not_found` / `user_not_found` error code, so the caller sees "not found" for what is really a rejected input. The comment at `server.py:1415` is now incomplete.
  - **m2:** the `resolve_owner` docstring `Raises:` section does not mention the quote rejection.
  - **m3:** the reject-only choice hard-locks names and emails containing an apostrophe (e.g. O'Brien), a real population on an Irish tenant. Any caller whose Entra email contains an apostrophe cannot use the write paths that need `resolve_caller`. Not a regression (the old query was malformed for these inputs anyway). Candidate for a future CR: escape instead of reject.
  - **m4:** two test docstrings call the `/query` WHERE clause "Lucene".
  - **m5:** the sprint status row still said T37.7 was pending after `bf91c18` closed it. Fixed by this update.
  - **m6:** the README "Supported write targets" and "Features" sections are still stale (out of T37.6 scope, already noted in the build notes above).
- Tagged v0.0.48 at 719 tests (2026-09-23).
- **Learning:** the reviewer flagged m3 as the most consequential minor. Recommend the owner consider it for a CR.

---

## Sprint 37B: CR39 Escape apostrophes in CorporateUser lookups (patch sprint) - COMPLETE

**Change request:** CR39.md (APPROVED, owner, 2026-09-23; assumptions A1 to A3 confirmed)
**PRD requirement:** FR-2 (owner by name: apostrophe names resolve), FR-12 (identity resolution: apostrophe email claims resolve). Both PRD sentences are already in place, marked "Planned (CR39)".
**User stories:** US-4 (owner assigned when creating a contact, including by consultant name), US-23 (authenticated user resolves to Bullhorn owner)
**Dependency:** Sprint 37 complete (baseline **v0.0.48, 719 tests**, measured 2026-09-23). Lands **before** Sprint 38 (CR38 A2). There is no code overlap with CR38.
**Risk:** Low. The change widens the accepted input domain of two lookups. Injection safety comes from escaping, and a dedicated test pins it. The live tenant has no active apostrophe CorporateUser today (the three O' users are all `isDeleted: true`), so live behaviour for existing users does not change.
**Numbering:** "37B" keeps Sprint 38 bound to CR38 (CR39 A2). Task IDs are `T37B.n`.

### Current state (verified by code search 2026-09-23, nothing implemented)

- `client.py:521-522` `resolve_owner`: `if "'" in owner: raise ValueError("Owner name must not contain single quotes ...")`, then `where=f"name='{owner}'"` at line 526.
- `identity.py:77-80` `resolve_caller`: `if "'" in email: raise IdentityResolutionError(...)`, then `where=f"email='{email}'"` at line 84.
- `grep -rn "_escape_where_literal" src tests` returns nothing.
- Rejection tests to be **rewritten, not supplemented** (CR39 change 3): `tests/test_client.py:798` `TestResolveOwner::test_owner_with_single_quote_raises`, `tests/test_identity.py:244` `test_email_with_single_quote_raises`.
- `identity.py` imports `BullhornClient` only under `TYPE_CHECKING`. `client.py` does not import `identity`, so a runtime `from .client import _escape_where_literal` in `identity.py` creates no import cycle.
- `server.py:1415` comment ("resolve_owner raises ValueError when no CorporateUser matches") becomes accurate again once the reject branch goes, which closes Sprint 37 m1. The `resolve_owner` docstring `Raises:` likewise becomes accurate (closes m2). Neither needs editing.
- Line endings: `client.py` and `tests/test_client.py` are **CRLF**. `identity.py`, `tests/test_identity.py` and `CR36.md` are **LF**. Match per file.
- Guards that **stay reject-only** (CR39 Non-goals): `get_job_submissions` `status` (`server.py:1125`) and `list_placements` `status` (`server.py:746`).

### Tasks

#### T37B.1, `_escape_where_literal` helper and `resolve_owner` escaping
**File:** `src/bullhorn_mcp/client.py`
- Add a module-level `_escape_where_literal(value: str) -> str` returning `value.replace("'", "''")`. Its docstring records the WHY from the CR39 live evidence: Bullhorn `/query` accepts the SQL doubled quote (`name='Tracey O''Neill'` returns id 145098), while a backslash escape and a raw quote both return 400 `errors.badSearchQuery`.
- In `resolve_owner`, delete the quote `ValueError` and use `where=f"name='{_escape_where_literal(owner)}'"`. The no-match `ValueError` message keeps the **unescaped** name (it is user-facing).
- **Unit tests** (`tests/test_client.py::TestResolveOwner`, respx):
  - Rewrite `test_owner_with_single_quote_raises` as `test_owner_with_single_quote_is_escaped`. `resolve_owner("Tracey O'Neill")` sends a `/query/CorporateUser` request whose `where` param is exactly `name='Tracey O''Neill' AND isDeleted=false`, and returns `{"id": 145098}`. Confirm the exact isDeleted suffix against a neighbouring `TestResolveOwner` test before hard-coding it, because the metadata gate falls back to appending the clause when `/meta` is unmocked. Fix the "Lucene" wording in the docstring (Sprint 37 m4).
  - New `test_owner_injection_attempt_is_escaped`: owner `x' OR name like '%` produces the `where` param `name='x'' OR name like ''%' AND isDeleted=false`, a single literal with every quote doubled.

#### T37B.2, `resolve_caller` escaping
**File:** `src/bullhorn_mcp/identity.py`
- Delete the quote `IdentityResolutionError` guard. Import `_escape_where_literal` from `.client` and use `where=f"email='{_escape_where_literal(email)}'"`. Error messages keep the unescaped email.
- **Unit test** (`tests/test_identity.py`): rewrite `test_email_with_single_quote_raises` as `test_email_with_single_quote_is_escaped`. The token includes `sub` (known fixture trap), with email `o'brien@x.com`. `client.query` is patched to return one user. Assert it was called with `where="email='o''brien@x.com'"`, that the resolved user is returned, and that the cache is populated under that `sub`. Fix the "Lucene" wording in the docstring.

#### T37B.3, Docs of record
**Files:** `CR36.md`, `CR39.md`, `IMPLEMENTATION-PLAN.md` (PRD.md is already done, see note)
- `CR36.md`: fix the stale Status line to `COMPLETE (shipped v0.0.48)`. Mark goal 2's `resolve_owner` / `resolve_caller` parts and the two matching `## Changes` subsections "superseded by CR39 (escape, not reject)". Leave the `get_job_submissions` guard as is.
- `PRD.md`: CR39 change 4 is **already applied** (FR-2 and FR-12 sentences, owner-approved). Post-tag only: change the two "Planned (CR39)" markers to "Delivered (CR39)".
- `CR39.md`: post-tag, set Status to `COMPLETE (shipped v0.0.49)`.
- `IMPLEMENTATION-PLAN.md`: header baseline, this sprint's Actual count, and the Current Status row.
- Doc edits need no tests, but they are reviewed.

### Verification

- [x] `.venv/bin/pytest` green. The only modified pre-existing tests are the two rewritten rejection tests (T37B.1, T37B.2). All other 717 tests pass unchanged.
- [x] `grep -rn "must not contain single quotes" src/bullhorn_mcp/client.py src/bullhorn_mcp/identity.py` returns nothing. The two `status` guards in `server.py` are still present (lines 746, 1125).
- [x] Optional live read-only check (run 2026-09-23: `ValueError No CorporateUser found matching 'Tracey O'Neill'`; with `exclude_deleted=False` the escaped query returns id 145098): `client.resolve_owner("Tracey O'Neill")` raises the **no-match** `ValueError` (the only match is soft-deleted, so the default `exclude_deleted=True` filters it out), not a 400 and not the old quote rejection. That proves the escaped query is well-formed on the tenant.
- [x] `git diff --stat` shows no line-ending churn (the per-file CRLF/LF rule): 61 insertions, 29 deletions across the four source/test files.
- [x] Local commit `fix: CR39 escape apostrophes in CorporateUser lookups` (`2ce3bfe`), then the review cycle (1 clean cycle), push, and tag **v0.0.49**. T37B.3 post-tag items (CR39 Status, PRD "Delivered (CR39)" markers) were done in the Sprint 38 build commit, as carried-over work.

### Expected test count after Sprint 37B

Previous: 719 (Sprint 37 actual). Rewritten in place: 2 (net 0). Added: 1 (`test_owner_injection_attempt_is_escaped`). **Expected: 720. Actual: 720 passing, 0 failing** (`.venv/bin/pytest -q`, 2026-09-23).

### Build learnings

- `query()` wraps the caller's WHERE in parentheses before appending the soft-delete clause, so the exact `where` param is `(name='Tracey O''Neill') AND isDeleted=false`, not the unparenthesised form the plan sketched. The client tests assert the parenthesised string. Why it matters: a future test hard-coding the plan's form would fail for the wrong reason.
- The prompt called for parallel subagents. The sprint was about 30 lines across two files with a dependency (identity imports the client helper), so it was built directly in one pass instead.

### Review cycle findings

- **Cycle 1 (reviewed `2ce3bfe`): clean.** 0 CRITICAL, 0 MODERATE. Two minors logged, not fixed per PROMPT_iterate constraint 1:
  - **m1:** a stray unmatched `**` in the "Current baseline" paragraph (after "PLANNED, target v0.0.50).").
  - **m2:** the `CR39.md` Status line is stale ("APPROVED ... Next: replan").
- 720 tests passing (verified 2026-09-23). Tagged v0.0.49 on push.
- **Learning:** none new beyond confirming the doubled-quote escaping approach.

---

## Sprint 38: CR38 `people_search_perplexity` (external people search via Perplexity) - COMPLETE

**Change request:** CR38.md (APPROVED for implementation, owner, 2026-09-23)
**PRD requirement:** FR-22 (External People Search via Perplexity)
**User stories:** US-45 (Find people outside Bullhorn by role and location)
**Dependency:** Sprint 37B (CR39) complete (expected baseline v0.0.49, ~720 tests). Independent of CR36 and CR39 in code. CR36 touched unrelated `server.py` regions, and CR39 touches only `client.py` / `identity.py`.
**Risk:** Low-to-medium. This is the first non-Bullhorn outbound dependency (CR38 R1, R2). It is contained by full isolation: its own module and error type, and no shared client, auth, or config.

### Current state (verified by code search 2026-09-23)

- No `perplexity` reference anywhere in `src/`, `tests/`, `.env.example`, or `pyproject.toml`. Nothing is implemented.
- `PERPLEXITY_API_KEY` is present in `.env` (gitignored). The live evidence in the CR38 appendix was gathered with it.
- `httpx` and `python-dotenv` are already dependencies, so no `pyproject.toml` change is needed.
- `server.py` already imports `os` (line 8) and defines `format_response` (line 247).
- Tool count before this sprint: **38**. After: **39**.

### Tasks

#### T38.1, `perplexity.py` module
**File:** `src/bullhorn_mcp/perplexity.py` (new)
`PERPLEXITY_SEARCH_URL = "https://api.perplexity.ai/search"`, `class PerplexityError(Exception)`, `search_people(api_key, queries, max_results=10, timeout=30.0) -> list[dict]`, exactly as CR38 Part 2 specifies:
- Body `{"query": queries, "search_type": "people", "max_results": max_results}`. Always send `query` as a list.
- Header `Authorization: Bearer <api_key>`, using the `with httpx.Client(timeout=...)` idiom from `client.py`.
- Non-200: parse `{"error": {"message", "type", "code"}}` and raise `PerplexityError(f"{type}: {message}")`. Fall back to the status code if the body is not that shape. `httpx.HTTPError` is wrapped in `PerplexityError`. The key must never appear in an exception message or log line.
- No import of `BullhornClient`, `BullhornAuth`, or `BullhornConfig`.
- **Unit tests** (`tests/test_perplexity.py`, new, respx):
  - `test_search_people_happy_path`: returns the `results` list. Asserts the exact JSON body and the bearer header.
  - `test_search_people_401_raises_with_api_message`: the message contains `invalid_api_key`, and the key string is absent from `str(exc)`.
  - `test_search_people_400_raises`: a validation error body raises `PerplexityError`.
  - `test_search_people_transport_error_wrapped`: `httpx.ConnectError` becomes `PerplexityError`.

#### T38.2, `people_search_perplexity` MCP tool
**File:** `src/bullhorn_mcp/server.py`
`people_search_perplexity(queries: list[str], max_results: int = 10) -> str`, per CR38 Part 2:
- **Docstring:** the CR38 Part 3 "Final description text" verbatim, placed **before** `Args:` (FastMCP drops everything after `Args:`). Add a one-line no-pagination note ("re-call with a higher `max_results` or vary the query; there is no paging") before `Args:` as well.
- **Validation before any HTTP call:** empty list returns `queries_required`. More than 5 returns `too_many_queries`. Any blank or whitespace-only entry returns an error. `max_results` is clamped to 1..50.
- **Key:** `os.getenv("PERPLEXITY_API_KEY")` is read **at call time**, never at import. A falsy value returns `perplexity_key_not_configured`.
- **Upstream failure:** `PerplexityError` returns `{"error": "perplexity_error", "message": str(e)}`.
- **Output** via `format_response`: `queries`, `count`, `note` (merged and capped across queries; external source, not Bullhorn), and `results` with `title`, `url`, `snippet` (truncated to ~300 chars with an ellipsis), `last_updated`, and `date` only when present. Unknown extra keys from the API are tolerated (R2).
- **Unit tests** (`tests/test_server.py::TestPeopleSearchPerplexity`, respx, `monkeypatch.setenv` for the key):
  - `test_happy_path_formats_results`: `count`, `results`, `note` present; long snippet truncated with an ellipsis; `date` absent when the API omits it.
  - `test_five_queries_accepted`: the request body `query` is the 5-item list.
  - `test_empty_queries_returns_error_no_http`: `queries_required`, respx route `.called is False`.
  - `test_six_queries_returns_error_no_http`: `too_many_queries`, route not called.
  - `test_blank_entry_returns_error_no_http`
  - `test_missing_key_returns_error_no_http`: `monkeypatch.delenv`, `perplexity_key_not_configured`.
  - `test_upstream_401_surfaces_clean_error`: `perplexity_error`, and the key string is absent from the output.
  - `test_max_results_clamped`: 0 sends 1 and 100 sends 50 (assert on the request body, per the payload-assertion law).

#### T38.3, `.env.example` placeholder
**File:** `.env.example`
Add the commented line `# PERPLEXITY_API_KEY=  # required only for people_search_perplexity (external candidate sourcing)`.

#### T38.4, Enrichment isolation
**File:** `src/bullhorn_mcp/descriptions.py` (**no change expected**)
The tool must **not** be added to `SUPPORTED_ENTITIES` or `TOOL_ENTITY_MAP`.
- **Unit tests** (`tests/test_descriptions.py`):
  - `test_people_search_perplexity_not_in_tool_entity_map`
  - `test_enrichment_leaves_people_search_description_unchanged`: after `enrich_tool_descriptions` runs against mocked `/meta`, the tool's description has no `## Field reference` block.
- Also check that any existing test asserting the full tool inventory or tool count (for example `test_server_has_tools`, or a `TOOL_ENTITY_MAP` coverage test that iterates all registered tools) is updated **deliberately** from 38 to 39, or taught to exempt non-entity tools. Do not weaken it to a `>=` check.

#### T38.5, Docs and startup check
- Run `.venv/bin/python -c "import bullhorn_mcp.server"` with `PERPLEXITY_API_KEY` unset to confirm there is no import-time regression.
- Optionally run `scripts/measure_descriptions.py` to confirm the payload delta is only this tool's ~90-word description (CR38 R4).
- Update the Architecture Overview (new module `perplexity.py`, 39 tools, new test file) and the README tool listing (38 to 39).

### Verification

- [x] `.venv/bin/pytest` green: 734 passed. No pre-existing test was modified. There is no tool-count assertion to update: `test_server_has_tools` checks membership of named tools only, so T38.4's 38-to-39 concern did not apply.
- [x] Server imports with the key unset, and `list_tools()` reports 39 tools.
- [x] One manual live smoke (read-only, owner-approved in CR38 acceptance criteria): `people_search_perplexity(["financial controller Dublin"], max_results=5)` returned 5 formatted LinkedIn results, all Financial Controllers in Dublin, none with `date`, and the key does not appear in the output (run 2026-09-23).
- [x] `grep -rn "PERPLEXITY_API_KEY" src/` shows only the call-time `os.getenv` (plus the error-message string), and nothing in `config.py`.
- [x] Local commit `feat: CR38 people_search_perplexity ...` (`a745417`).
- [x] Review cycle (3 cycles, last one clean), push, and tag **v0.0.50** (v0.0.49 went to CR39, Sprint 37B). Post-tag: flip CR38 Status to COMPLETE.

### Expected test count after Sprint 38

Previous: 720 (Sprint 37B actual). Added 14 (T38.1 4, T38.2 8, T38.4 2). **Expected: 734. Actual: 734 passing, 0 failing** (`.venv/bin/pytest -q`, 2026-09-23).

### Build learnings

- **Blank-entry error code is `blank_query`.** CR38 said only "error JSON" for a blank or whitespace-only entry. `blank_query` was chosen to match the other snake_case codes. A non-string entry gets the same code.
- **Key-leak defence is belt and braces.** Transport errors are wrapped as `transport_error: <ExceptionClass>` (no httpx message), and any upstream error text has the key replaced with `***` before it is raised. Why: the upstream body is outside our control, so a test on one 401 shape cannot prove no future body echoes the key.
- **The enrichment isolation test asserts `get_tool` is never called for the tool**, not just that the description is unchanged. It also asserts enrichment did run for `list_candidates`, so the test cannot pass vacuously if enrichment breaks.
- **`.env.example` is CRLF and had no trailing newline.** The appended block completes the last line, which shows as a one-line change to `UPLOAD_SECRET` in the diff. Nothing else changed.
- **Built directly, not with parallel subagents.** The sprint was about 80 lines of source across two files with a dependency (the tool imports the module), the same call made for Sprint 37B.

### Review cycle findings

- **Cycle 1 (reviewed `a745417`, 734 tests):** 0 CRITICAL, 0 MODERATE, 4 MINOR. The owner asked for the minors to be fixed too.
- **Fix commit `46adb31`:**
  - **m1:** `search_people` now raises `invalid_response` when `results` is not a list and drops non-dict entries. `people_search_perplexity` coerces a non-string snippet to `""`. Before this, a malformed 200 body raised `AttributeError`/`TypeError` instead of returning `perplexity_error` JSON.
  - **m2:** added tests for the `invalid_response` branches, the `HTTP <status>` fallback (non-JSON body, and a body with no `error` key), and key redaction when the upstream message echoes the key.
  - **m4:** blank line before the CR38 section in `.env.example`.
  - +9 tests (734 to 743).
- **m3 not fixed, accepted:** the CR39 T37B.3 bookkeeping was bundled into the CR38 feature commit. Fixing it would mean rewriting commit `a745417`.
- **Cycle 2:** one MINOR (the docstring said "raw results list"), fixed in `4f1c6a8`.
- **Cycle 3: clean** (`5eaa3bb`). 743 tests passing. Tagged v0.0.50.
- **Learning:** `tests/test_server.py` is CRLF. Lines inserted via a Python script with `newline=""` were LF and had to be converted. Check line endings on every inserted block, not only on whole-file rewrites.

## Sprint 39: CR40 add_note sets personReference; company notes read and write path - COMPLETE

**Change request:** CR40.md (APPROVED, owner, 2026-09-23; replan decisions written back 2026-09-23)
**PRD requirement:** FR-7 Amendment 2 (Person Reference and Supported Targets), FR-16 Amendment (Company Notes, extended at replan to cover `search_notes`), FR-7 Amendment wording fix (author is auto-stamped)
**User stories:** US-46 (note on a job, placement or opportunity), US-47 (company notes go to a contact; extended at replan to cover `search_notes`)
**Dependency:** Sprint 38 (CR38) complete, v0.0.50, 743 tests. There is no code overlap with CR38.
**Risk:** Medium. This changes a live write path (`add_note`) and the payload for three targets, and it removes a target (ClientCorporation). The payloads were verified by live probes P1, P2 and U3 (notes 2653713, 2653714, 2653733). Tool count is unchanged at 39.

### Current state (verified by code search and read-only live calls, 2026-09-23)

- **Nothing in CR40 is implemented.** `client.py:491-499` `_ENTITY_FIELD` still sets `personReference` only for Candidate and ClientContact. It sends `clientCorporation` (not a Note field) for ClientCorporation and the `jobOrder` TO_ONE for JobOrder. It sends only the TO_MANY for Placement, Lead and Opportunity, with no `personReference`. So JobOrder, Placement, Opportunity, Lead and ClientCorporation notes all fail with the 400.
- `server.py:1838` `add_note(entity, entity_id, action, comments)` has no `person_id`. It resolves the caller only for `commentingPerson` and swallows `IdentityResolutionError`. The docstring still lists ClientCorporation and has a ClientCorporation example.
- `_NOTE_TARGET_ENTITIES` (`server.py:1779`) is **shared** by `add_note`, `get_notes_for_entity` (`server.py:3233`) and `search_notes` (`server.py:3363`). ClientCorporation must stay in it for the two read tools, so the add_note rejection has to be a separate, explicit check.
- `get_notes_for_entity` (`server.py:3244`) and the `search_notes` entity_filter path (`server.py:3368`) both hard-code the `"notes"` association, so both 500 on ClientCorporation.
- **Live, read-only:** `get_association_with_meta("ClientCorporation", 10666, "clientContactNotes", fields=_NOTE_DEFAULT_FIELDS, order_by="-dateAdded")` works and returns notes 2653713, 2653704 and 2653680 (personReference 145635). **It returns no `total`**, so pagination falls back to the existing `raw_page_count == limit` heuristic. `query_with_meta("ClientContact", "clientCorporation.id=10666", ...)` works (no `total` either). `JobOrder/51437?fields=id,owner(id)` returns owner 142235.
- README line 544 shows an `add_note("ClientCorporation", ...)` example, which becomes wrong after this sprint.
- 743 tests passing. No skips, xfails, TODOs or FIXMEs in `src/` or `tests/`.

### Assumptions (state them to the reviewer; none change CR40's approved behaviour)

- **A1. Person resolution lives in `server.py`,** because it owns `resolve_caller`. `client.add_note` gains `person_reference_id: int | None = None`. It is required for JobOrder, Placement and Opportunity (`ValueError` if None) and ignored for Candidate, ClientContact and Lead, which reference themselves. CR40 said "client.py" for the table; the payload table is still implemented there.
- **A2. Precedence** for JobOrder, Placement and Opportunity: `person_id` argument, then resolved caller, then the record `owner`, then the `no_linked_person` error. `commentingPerson` behaviour is unchanged: it is set to the caller when the caller resolves, and is absent otherwise (including when the owner fallback is used).
- **A3. "Active contacts" means non-deleted contacts** of the company, fetched with `client.query("ClientContact", "clientCorporation.id=<id>", fields="id,firstName,lastName,occupation,email", count=50)`. The automatic isDeleted gate applies. It is capped at 50 (company 10666 has 19). Superseded at review (M1, owner decision): archived contacts are excluded with `status<>'Archive'`, ordered by lastName, 51 fetched, 50 returned with `contacts_truncated`.
- **A4. The company redirect is checked before action validation,** so it costs no Note metadata call and makes no write.
- **A5. The owner lookup** is one `client.get(entity, entity_id, fields="id,owner(id)")`. A missing or null owner gives `no_linked_person`. A failed GET (for example a 404) goes through the existing `ERROR:` path.

### Tasks

#### T39.1, `client.add_note` payload per target
**File:** `src/bullhorn_mcp/client.py`
- Replace `_ENTITY_FIELD` with a per-target payload builder that follows the CR40 table:
  - Candidate and ClientContact: `personReference={id}` (unchanged).
  - Lead: `personReference={id}` plus `leads=[{id}]` (U3 payload).
  - JobOrder: `personReference={person_reference_id}` plus `jobOrders=[{id}]`, and **no** `jobOrder` key.
  - Placement: `placements=[{id}]`. Opportunity: `opportunities=[{id}]`. Both with `personReference={person_reference_id}`.
- Remove ClientCorporation (it now raises `ValueError`, unsupported). Update the method docstring.
- The `ATTEMPT_TO_SET_TO_MANY` warning in the PUT response is ignored: only `changedEntityId` is read, as today.
- **Unit tests** (`tests/test_client.py`, new `TestAddNotePersonReference`, respx, exact PUT-body assertions):
  - `test_joborder_uses_given_person`: `personReference={"id":142235}`, `jobOrders=[{"id":51437}]`, `"jobOrder" not in body`, and exactly one PUT plus the read-back GET (no GET of the job).
  - `test_placement_uses_given_person`, `test_opportunity_uses_given_person`
  - `test_lead_uses_self_as_person`: `personReference={"id":172990}` and `leads=[{"id":172990}]`.
  - `test_non_person_target_without_person_raises`: JobOrder with `person_reference_id=None` raises `ValueError` and makes no PUT.
  - `test_person_target_ignores_person_reference_id`: ClientContact with `person_reference_id=999` still sends `personReference={"id":<contact>}`.
  - `test_to_many_warning_is_not_an_error`: a PUT response carrying `messages:[{"type":"ATTEMPT_TO_SET_TO_MANY","severity":"WARNING",...}]` still returns the note.
  - `test_client_corporation_rejected`: raises `ValueError`, no PUT.
- **Existing tests to update deliberately** (they pin the old broken payloads). Do not delete their intent:
  - `TestAddNote::test_add_note_to_company` (`test_client.py:573`) becomes a rejection test, or is removed in favour of `test_client_corporation_rejected`.
  - `test_add_note_to_job_order` (`:613`) asserts `jobOrder` and no `personReference`. It must be rewritten to the new payload.
  - `test_add_note_to_placement` and `test_add_note_to_opportunity` must pass `person_reference_id` and assert `personReference`.
  - `test_add_note_to_lead` should also assert `personReference`.

#### T39.2, `add_note` tool: person resolution, `person_id`, company redirect
**File:** `src/bullhorn_mcp/server.py`
- New signature: `add_note(entity, entity_id, action, comments, person_id: int | None = None)`.
- Order:
  1. `invalid_entity` check (unchanged).
  2. **ClientCorporation**: return `{"error": "company_notes_live_on_contacts", "message": ..., "contacts": [...]}` (A3). The message points to a contact's `add_note` and to `update_record` for "Company Comments". No PUT, no Note metadata call.
  3. Action validation (unchanged).
  4. Resolve the caller (unchanged).
  5. For JobOrder, Placement and Opportunity, resolve the person (A2). If none resolves, return `{"error": "no_linked_person", "message": ...}` with no PUT.
  6. `client.add_note(..., commenting_person_id=..., person_reference_id=...)`.
- **Docstring** (text before `Args:`, because FastMCP drops Returns and Examples): say whose timeline each target's note lands on (the record itself for Candidate, ClientContact and Lead; the logged-in consultant for JobOrder, Placement and Opportunity). Say that company notes belong on a contact and that "Company Comments" is set with `update_record`. Document `person_id`. Remove ClientCorporation from the entity list and from Examples.
- **Unit tests** (`tests/test_server.py::TestAddNote`, mock_client):
  - `test_joborder_note_attaches_to_consultant`: `client.add_note` called with `person_reference_id=<caller id>` and `commenting_person_id=<caller id>`.
  - `test_person_id_override`: `person_id=172083` wins over the caller. `commentingPerson` is still the caller.
  - `test_no_caller_falls_back_to_record_owner`: `IdentityResolutionError`, `client.get` returns `owner.id=142235`, so `person_reference_id=142235` and `commenting_person_id=None`.
  - `test_no_caller_and_no_owner_returns_no_linked_person`: `no_linked_person` JSON, `client.add_note` not called, and the output does not contain `missing required property`.
  - `test_company_target_rejected_with_contact_list`: `company_notes_live_on_contacts`, `contacts` lists the mocked contacts, `client.add_note` not called, and the query WHERE is `clientCorporation.id=10666`.
  - `test_person_id_ignored_for_person_targets`: a Candidate call with `person_id` passes `person_reference_id=None`. The server only resolves a person for JobOrder, Placement and Opportunity.
  - `test_add_note_docstring_drops_client_corporation`: the registered tool description (via `mcp.get_tool`, **not** `__doc__`, see the FastMCP-drops-sections memory) contains `person_id` and does not list ClientCorporation as a target.
- **Existing tests to update deliberately:**
  - `test_add_note_resolves_caller_for_commenting_person` (JobOrder, `assert_called_once_with`) gains `person_reference_id`.
  - `test_add_note_handles_identity_resolution_error` (Placement) now exercises the owner fallback. Mock `client.get` and assert the fallback, rather than just adding a kwarg.
  - `test_add_note_to_candidate_success` and the contact test: update `assert_called_once_with` to the new kwarg set.

#### T39.3, shared company-aware note association for both read tools
**File:** `src/bullhorn_mcp/server.py`
- Add `_note_association(entity: str) -> str`, returning `"clientContactNotes"` for ClientCorporation and `"notes"` otherwise, with a one-line WHY comment (on ClientCorporation, `notes` is the scalar "Company Comments" field, which gives a 500 `Unknown entity: String`). Use it in `get_notes_for_entity` (`get_association_with_meta`) and in the `search_notes` entity_filter path (`get_association`).
- Update both docstrings (before `Args:`): ClientCorporation returns the notes of the company's contacts.
- **Unit tests** (`tests/test_server.py`):
  - `TestGetNotesForEntity::test_client_corporation_uses_client_contact_notes`: the association arg is `clientContactNotes`, and the envelope is standard. With no `total` (as live) and a full page, `has_more` is true and `next_start` equals `start + count`.
  - `TestGetNotesForEntity::test_other_entities_still_use_notes` (JobOrder uses `notes`).
  - `TestSearchNotes::test_entity_filter_client_corporation_uses_client_contact_notes`

#### T39.4, docs
- README line 544: replace the ClientCorporation `add_note` example with a JobOrder one, and add one sentence that company notes go on a contact.
- PRD.md is already amended at replan (FR-7 Amendment wording, FR-7 Amendment 2, FR-16 Amendment, US-46, US-47). No further PRD change is expected.
- Post-tag: flip CR40 Status to COMPLETE, reconcile the four test-count locations, and add the Current Status row.

#### T39.5, live acceptance (**requires explicit owner approval at build time**; test records only: job 51437, company 10666, contact 145635)
The CR40 Verification section, tests 1 to 4. Before and after, use read-only `get_notes_for_entity` to confirm:
- the job note lands on 51437 with `personReference` = the logged-in consultant;
- it does **not** appear on 145635;
- the company call returns the redirect with no write;
- the company read and the company `search_notes` both return notes with no 500;
- a contact note still works.
In stdio mode (no Entra token) the caller does not resolve, so a local live run exercises the **owner fallback** (owner 142235). Record which path ran. Leave the acceptance notes in place unless the owner asks otherwise.

### Verification

- [x] `.venv/bin/pytest` green. Every changed pre-existing test is listed in the build notes with the reason.
- [x] `grep -n '"jobOrder"' src/bullhorn_mcp/client.py` shows no TO_ONE in the note payload; `grep -n "clientCorporation" src/bullhorn_mcp/client.py` shows it is gone from add_note.
- [x] Server imports cleanly, and `list_tools()` still reports 39 tools.
- [x] Line endings: `client.py`, `test_client.py` and `test_server.py` are CRLF; `server.py` is LF. Check inserted blocks, not only whole files.
- [x] T39.5 live acceptance run (owner-approved), with results recorded here.
- [x] Local commit `fix: CR40 add_note personReference and company notes ...`. No push.
- [x] Review cycle clean, push, tag **v0.0.51**.

### Expected test count after Sprint 39

Previous: 743 (Sprint 38 actual). Added about 18 new (T39.1 8, T39.2 7, T39.3 3), plus about 7 pre-existing tests rewritten in place (not new). **Expected: about 761, to be measured, not predicted.**

**Actual: 761 passing, 0 failing** (2026-09-23; test_client.py +8, test_server.py +10). Tool count 39 (unchanged).

### Build notes (2026-09-23)

- T39.1 to T39.4 implemented as planned. `client.add_note` replaces `_ENTITY_FIELD` with a self-reference set (Candidate, ClientContact, Lead) and a `_TO_MANY_FIELD` map (JobOrder `jobOrders`, Placement `placements`, Opportunity `opportunities`); `person_reference_id` is required for the latter (ValueError before any HTTP call). ClientCorporation now raises ValueError in the client, and the server returns `company_notes_live_on_contacts` before reaching it.
- Server: `add_note(..., person_id=None)`; precedence `person_id` > caller > record `owner` (`client.get(entity, id, fields="id,owner(id)")`) > `no_linked_person`. `_note_association()` picks `clientContactNotes` for ClientCorporation in `get_notes_for_entity` and the `search_notes` entity_filter path.
- Pre-existing tests rewritten in place, with reason: test_client.py `test_add_note_to_company` (now a rejection guard), `test_add_note_to_job_order` (new payload, asserts no `jobOrder` key), `test_add_note_to_placement` and `test_add_note_to_opportunity` (pass `person_reference_id`, assert `personReference`), `test_add_note_to_lead` (also asserts self `personReference`). test_server.py `test_add_note_to_contact_success` (gained a call assertion), `test_add_note_to_candidate_success` and `test_add_note_resolves_caller_for_commenting_person` (new kwarg), `test_add_note_handles_identity_resolution_error` (now asserts the owner fallback).
- Learning: FastMCP moves each `Args:` entry into that parameter's JSON-schema description, so the docstring test checks `tool.parameters["properties"]["entity"]["description"]` for the entity list, not `tool.description` (whose pre-Args prose legitimately mentions ClientCorporation when explaining the redirect).
- README add_note example switched from ClientCorporation to JobOrder, with one sentence on where company notes go.
- Line endings verified: client.py, test_client.py, test_server.py and this file fully CRLF; server.py and README.md LF.
- **T39.5 live acceptance PASSED (owner-approved, 2026-09-23, stdio mode, so the caller did not resolve and the record-owner fallback ran):**
  1. `add_note("JobOrder", 51437, "Claude note", ...)` created note **2653738**: `personReference` = CorporateUser 142235 (job owner Beau Warren), `jobOrders` = [51437], no `jobOrder` TO_ONE. `get_notes_for_entity("JobOrder", 51437)` returns it.
  2. 2653738 does **not** appear under ClientContact 145635.
  3. `add_note("ClientCorporation", 10666, ...)` returned `company_notes_live_on_contacts` with 22 contacts and wrote nothing. `get_notes_for_entity("ClientCorporation", 10666)` returned notes (no 500; `total` None, `has_more` true via the page-count heuristic). `search_notes("Claude", entity_filter={ClientCorporation, 10666})` returned 2653704 (no 500).
  4. `add_note("ClientContact", 145635, ...)` created note **2653739** with `personReference` = 145635, unchanged behaviour.
  Both acceptance notes are left in place as test data.
- Observation (pre-existing, not a CR40 regression): with no resolved caller, Bullhorn stamps `commentingPerson` as the API user (CorporateUser 170787 "Rest API"), not the owner. A2 kept `commentingPerson` unchanged by design. Also, the `add_note` read-back uses the default Note fields, which omit `personReference`, so the tool response does not show whose timeline the note landed on. Candidate follow-ups for the owner, not fixed here.

### Review cycle findings

- **Cycle 1 (reviewed `0775f8f` + `33e2bce`):**
  - **M1:** the company redirect listed archived contacts, although FR-7 Amendment 2 / US-47 say "active contacts" (assumption A3 had defined active as non-deleted). The owner chose to exclude archived in code: the query is now `clientCorporation.id=<id> AND status<>'Archive'`.
  - **m1:** the contact list was unordered and silently capped at 50. Now `order_by="lastName"`, fetch 51, return 50, and a `contacts_truncated` flag.
  - **m2:** PRD FR-7 Amendment still listed ClientCorporation as a target. A sentence was added noting CR40 removed it.
  - **m3:** `test_other_entities_still_use_notes` configured `get_association` while asserting on `get_association_with_meta`. It now sets `get_association_with_meta` directly (side_effect cleared).
  - New test `test_company_target_contact_list_truncated_at_50`. PRD wording is now "active (non-archived) contacts".
  - Fixed in commit `00e040a`. Live read-only check: the company 10666 redirect returns 19 contacts (was 22), `contacts_truncated` false, no write.
- **Cycle 2 (`00e040a`): clean.** One MINOR logged for awareness only: the ClientContact status picklist on this tenant is Active, Archive, Left Company, Private, so "Left Company" contacts still appear in the redirect list. This is consistent with the owner's chosen fix and was not changed.
- **Learning:** a plan assumption that redefines a PRD term (A3 "active" = non-deleted) must be written back into the PRD at replan, or the review will flag the mismatch. Also check a status filter against the live picklist (`/meta` options) before deciding what "active" means.

---

## Sprint 40: CR41 CV file intake via upload tickets (replaces /upload-cv and base64 inputs) - COMPLETE

**Change request:** CR41.md (APPROVED, owner, 2026-09-29)
**PRD requirement:** FR-15 Amendment (CV File Intake Without Base64), NFR-9 (Upload Ticket Security and File Retention)
**User stories:** US-48 (attach a CV once in Cowork), US-49 (upload box fallback in the same chat), US-31 (acceptance reworded from base64 to `upload_id`)
**Dependency:** Sprint 39 (CR40) complete, v0.0.51, 762 tests. T40.1 (owner hands-on test) was run and recorded on 2026-09-29; all gates passed.
**Risk:** Medium-high. It adds an unauthenticated HTTP route (token-authorised), removes a parameter from three live tools, deletes an endpoint, and adds the repo's first MCP App. Tool count 39 to 42 (`request_cv_upload`, `get_cv_upload`, `show_cv_upload_box`). The owner builds this sprint in a separate session.

### Current state (verified by code search, 2026-09-29)

- **Nothing in CR41 is implemented.** No `uploads.py`, no `request_cv_upload`, no `/upload/{token}` route.
- `server.py:2332` `parse_cv(file_b64, filename, format)`, `server.py:2435` `create_candidate_from_cv(file_b64, filename, format, content, content_type, force, fields_override)` and `server.py:2656` `attach_cv(candidate_id, file_b64, filename, format, ...)` all decode `file_b64` with `base64.b64decode` (`:2367`, `:2496`, `:2711`). `base64` is imported at `server.py:4`; after this sprint its only user is gone unless something else needs it (check before removing).
- `create_candidate_from_cv` attaches the file with `client.attach_file("Candidate", id, file_bytes, filename, content_mime, file_type="CV")` inside a best-effort `try` (`:2632`); the `attach_cv` commit does the same (`:2883`). These are the points where the upload must be marked attached (bytes dropped) on success.
- `server.py:3586` `_upload_cv_handler` and `server.py:3668` `mcp.custom_route("/upload-cv", ...)`. `hmac` (`server.py:5`) is used only at `:3593`. The handler's create path calls `create_candidate_from_cv` outside any MCP request, so `resolve_caller()` has no Entra token there (the probable reason it never worked; not reproduced, owner chose replacement).
- `MCP_BASE_URL` is already read in `_build_auth()` (`server.py:180`) and required in HTTP mode. The upload URL is built from it.
- `.env.example:86` has the commented `UPLOAD_SECRET` block. README "Automated CV Upload" section is at `README.md:294`-`352`.
- `descriptions.py:92-95` maps `parse_cv`, `parse_cv_text`, `create_candidate_from_cv`, `attach_cv` to Candidate for enrichment. The three new tools should **not** be added to `TOOL_ENTITY_MAP` (they are not entity-shaped; keeps NFR-8 budget).
- Tests that pin the old behaviour: `tests/test_server.py:6924` `TestCVUploadEndpoint` (9 tests, all removed), and binary-mode tests in `TestParseCv` (`:5760`, 4 tests), `TestCreateCandidateFromCv` (`:5891`, 9 tests), `TestAttachCv` (`:6150`, 7 tests), 17 `file_b64` references in total. These are rewritten in place onto `upload_id`, not deleted.
- **FastMCP 3.2.4 already supports what Route B needs, with no new dependency:** `ctx.client_supports_extension(UI_EXTENSION_ID)` (`fastmcp/server/context.py:583`, `UI_EXTENSION_ID = "io.modelcontextprotocol/ui"`) detects MCP Apps support, and `@mcp.tool(app=AppConfig(...))` with `ResourceCSP` (`fastmcp/apps/config.py:20,79`) declares the UI resource and `connectDomains`. The ready-made `fastmcp.apps.FileUpload` provider needs `prefab-ui` (not installed) and is not used.
- Production runs as one systemd process (`bullhorn-mcp.service`), so an in-memory store is shared between the MCP tools and the upload route.
- 762 tests passing. No skips, xfails, TODOs or FIXMEs in `src/` or `tests/`.

### Assumptions (from CR41, owner-confirmed 2026-09-29 unless marked)

- **A1.** `file_b64` is removed completely from all three tools. No base64 fallback.
- **A2.** Max 10 MB (Bullhorn's attachment cap per its File Attachment FAQ). Allowed extensions `pdf, doc, docx, rtf, odt, txt, html, htm`. The uploaded file's extension must match the ticket filename's.
- **A3.** Filenames: the model passes the original attached name to `request_cv_upload(filename=...)`; the stored name is used for Bullhorn; the multipart filename is ignored apart from the extension check. If T40.1 shows the model does not know the original name, fall back to stripping the confirmed prefix pattern server-side (and write that decision back to CR41 first).
- **A4.** Retention: in memory only; bytes dropped on successful `attach_file`; kept after `parse_cv`, after `attach_cv` preview, after duplicate-found and after failures; purged 30 minutes after upload; unused tickets expire after 15 minutes. A restart loses in-flight uploads.
- **A5.** No paste-text fallback and no browser upload page. With no MCP Apps support, a failed curl is reported and the flow stops. How these tools interact with the existing candidate-from-CV skill is a follow-up CR.
- **A6.** Stdio mode: the three new tools return `uploads_require_http_mode` (there is no HTTP listener).
- **A7 (planning choice, not owner-stated).** Uploads are bound to the Entra `sub` from the access token (the same key the identity cache uses), not to the Bullhorn CorporateUser id, so a lookup failure cannot let one user read another's upload.

### Tasks

#### T40.1, owner hands-on test (no code, no commit; run BEFORE the build)
Run in a Cowork chat with the current egress setting ("Package managers only" plus `mcp.thepanel.com` in Additional allowed domains). Give the owner these three prompts, then record the results in **T40.1 findings** below.
1. Attach any CV (docx or pdf). Prompt: *"Tell me the exact name of the file I attached, as it appears in this chat. Then find it in your environment and show its full path and `ls -la` of its folder."* Records: the prefix pattern, and whether the model knows the original name (A3).
2. Prompt: *"Run: `curl -sS -w '\nHTTP %{http_code}\n' -X POST -F file=@\"<that full path>\" https://mcp.thepanel.com/upload-cv` and show me the full output."* Expected: our app's JSON with HTTP 401 (`unauthorized`) or 400 (`upload_secret_not_configured`). Either proves a multipart POST with a body passes egress and Caddy. The route rejects before reading anything and writes nothing. A proxy 403, `CONNECT tunnel failed`, or a timeout means egress is blocked: switch to "All domains" and repeat.
3. Prompt: *"Show me my Asana tasks using the interactive view if one is available."* (or any connected connector that ships an MCP App). Records whether Cowork renders MCP App UI at all.
- **Gate:** if step 3 shows Cowork cannot render MCP Apps, stop before T40.6 and return to the owner. If step 2 fails even on "All domains", stop entirely and return to the owner.
- Not testable yet: whether the upload box iframe can `fetch` our domain. That needs T40.6 deployed, so it is the first step of T40.8.

#### T40.2, `UploadStore`
**File:** new `src/bullhorn_mcp/uploads.py` (LF line endings, like other new modules)
- `UploadStore(clock=time.monotonic)` with a `threading.Lock`. Module-level singleton `upload_store` plus `_reset_upload_store()` for tests.
- `create(owner_sub, filename, candidate_id=None) -> (upload_id, token, expires_at)`: validates the extension; `token = secrets.token_urlsafe(32)`, stored only as SHA-256; `upload_id` random and opaque.
- `redeem(token, upload_filename, data)`: atomic single use; errors (distinct exception subclasses mapping to HTTP codes): unknown (404), expired or already used (410), oversize (413), bad or mismatched extension (415), empty (400).
- `get(upload_id, owner_sub)`: returns status `pending | received | attached | expired` and, for `received`, bytes, stored filename, format, size, sha256. Another user's id is treated as not found.
- `mark_attached(upload_id, file_id)`: drops bytes, keeps a tombstone until the 30-minute purge. Lazy purge on every call.
- **Unit tests** (`tests/test_uploads.py`, new): `test_create_returns_token_and_id`, `test_token_stored_only_as_hash`, `test_redeem_happy_path`, `test_redeem_is_single_use`, `test_ticket_expires_after_15_minutes` (injected clock), `test_received_file_purged_after_30_minutes`, `test_oversize_rejected`, `test_disallowed_extension_rejected_at_create`, `test_extension_mismatch_rejected_at_redeem`, `test_empty_file_rejected`, `test_other_user_cannot_get`, `test_mark_attached_drops_bytes`, `test_pending_status_before_redeem`.

#### T40.3, `POST /upload/{token}` route; delete `/upload-cv`
**File:** `src/bullhorn_mcp/server.py` (LF)
- Delete `_upload_cv_handler`, its `custom_route`, the `hmac` import and all `UPLOAD_SECRET` handling.
- Add `_upload_handler(request)` via `mcp.custom_route("/upload/{token}", methods=["POST", "OPTIONS"])`. Multipart field `file`. Map store exceptions to 400/404/410/413/415 with `{error, message}` JSON. Success 200 `{upload_id, filename, size}`. It never calls `get_client()`. CORS: answer `OPTIONS` and add `Access-Control-Allow-Origin` for origins ending `.claudemcpcontent.com` (the MCP App sandbox), nothing else. Log the upload id and size, never the token.
- **Unit tests** (`tests/test_server.py`, new `TestUploadRoute` replacing `TestCVUploadEndpoint`, Starlette `TestClient` or the direct-request pattern CR27 used): `test_upload_happy_path`, `test_unknown_token_404`, `test_reused_token_410`, `test_expired_token_410`, `test_oversize_413`, `test_bad_type_415`, `test_missing_file_field_400`, `test_cors_preflight_allows_mcp_app_origin`, `test_cors_rejects_other_origin`, `test_upload_makes_no_bullhorn_call` (`get_client` patched to raise), `test_old_upload_cv_route_removed` (404 or 405).

#### T40.4, `request_cv_upload` and `get_cv_upload` tools
**File:** `src/bullhorn_mcp/server.py`
- `request_cv_upload(filename: str, candidate_id: int | None = None, ctx: Context)`: owner key from the access token `sub` (A7); URL `f"{MCP_BASE_URL.rstrip('/')}/upload/{token}"`; returns `upload_id`, `upload_url`, `expires_at` (ISO), `max_bytes`, and `next_steps`: (1) the curl line with `-F file=@"<path to the attached file>"`; (2) then `get_cv_upload(upload_id)`, then `create_candidate_from_cv(upload_id=...)` or `attach_cv(candidate_id, upload_id=...)`; (3) if curl fails: `show_cv_upload_box(upload_id)` only when `ctx.client_supports_extension(UI_EXTENSION_ID)`, otherwise "tell the user the file could not be sent and stop". Guidance lives in the result, because FastMCP drops docstring text after `Args:`.
- `get_cv_upload(upload_id)`: status plus filename and size (and Bullhorn file id when `attached`).
- Short descriptions (NFR-8). Not added to `TOOL_ENTITY_MAP`.
- **Unit tests** (`tests/test_server.py`, new `TestRequestCvUpload`, `TestGetCvUpload`): `test_url_built_from_mcp_base_url`, `test_ticket_bound_to_token_sub`, `test_next_steps_offer_upload_box_when_ui_supported`, `test_next_steps_omit_upload_box_when_ui_unsupported`, `test_disallowed_extension_rejected`, `test_stdio_mode_returns_uploads_require_http_mode`, `test_get_status_pending_then_received`, `test_get_other_users_upload_not_found`.

#### T40.5, `upload_id` on `parse_cv`, `create_candidate_from_cv`, `attach_cv`; remove `file_b64`
**File:** `src/bullhorn_mcp/server.py`
- Replace `file_b64` + `filename` + `format` with `upload_id: str` (filename and format come from the store). `create_candidate_from_cv` keeps text mode; "exactly one of `upload_id` or `content`".
- Errors with hints: `upload_not_found`, `upload_pending` (call `get_cv_upload` / resend), `upload_expired` (call `request_cv_upload` again), `upload_already_attached`.
- Call `mark_attached` right after a successful `attach_file` in `create_candidate_from_cv` and in the `attach_cv` commit, before the later best-effort steps. Leave the upload in place on preview, duplicate-found, and any exception.
- Docstrings (before `Args:`) say "call `request_cv_upload` first".
- **Tests** (`tests/test_server.py`): rewrite the 17 `file_b64` usages across `TestParseCv`, `TestCreateCandidateFromCv`, `TestAttachCv` onto a pre-seeded `upload_store` (fixture that resets it). New: `test_parse_cv_uses_stored_bytes_and_original_filename` (payload assertion on `parse_resume_file`), `test_create_attaches_under_original_filename` (assert `attach_file` filename arg is the ticket name, not the multipart name), `test_create_marks_attached_and_drops_bytes`, `test_create_duplicate_found_keeps_upload`, `test_create_attach_failure_keeps_upload`, `test_attach_cv_preview_keeps_then_commit_drops`, `test_upload_pending_error`, `test_upload_expired_error`, `test_file_b64_parameter_removed` (registered schema via `mcp.get_tool`, not `__doc__`).

#### T40.6, `show_cv_upload_box` MCP App (only if T40.1 step 3 passed)
**Files:** `src/bullhorn_mcp/server.py`, new `src/bullhorn_mcp/upload_box.html` (packaged; check `pyproject.toml` package-data)
- `@mcp.tool(app=AppConfig(...))` pointing at a UI resource serving the HTML. `ResourceCSP(connect_domains=[MCP_BASE_URL origin])`. `ui.domain` for Claude = first 32 hex chars of SHA-256 of `https://mcp.thepanel.com/mcp` + `.claudemcpcontent.com` (compute from `MCP_BASE_URL`, not hard-coded).
- The HTML: drop zone plus file picker, 10 MB and extension check client-side, `fetch(upload_url, {method: "POST", body: FormData})`, then shows "Received, you can tell Claude to continue" (or uses the MCP Apps SDK message call if available without a CDN dependency). The tool receives only `upload_id`; the upload URL is re-derived server-side for the owner. No base64 anywhere.
- **Unit tests:** `test_upload_box_tool_registered_with_ui_meta`, `test_upload_box_csp_connect_domain_is_base_url`, `test_upload_box_ui_domain_hash`, `test_upload_box_resource_serves_html`, `test_upload_box_other_users_upload_rejected`.

#### T40.7, docs and config
- README: replace "Automated CV Upload" with "CV upload (Cowork)": the consultant flow, egress allowlist note (`mcp.thepanel.com`), what the model runs, retention and limits.
- `.env.example`: remove the `UPLOAD_SECRET` block (the file is CRLF; keep it that way).
- Server `instructions`: one sentence, "for CV files call `request_cv_upload` first".
- Run `.venv/bin/python scripts/measure_descriptions.py` and record the before/after description size (NFR-8).
- PRD already amended at replan (FR-15 text, FR-15 Amendment, NFR-9, US-31 wording, US-48, US-49, §1 overview). No further PRD change expected.

#### T40.8, sample CV and live acceptance (owner-approved writes; deploy handled by the owner)
- Generate a fictional sample CV: `tests/fixtures/sample_cv/cr41_test_candidate.docx` and `.pdf`. Obviously fake person (for example "Testcase Cr-Fortyone"), "TEST RECORD" in the body, `example.com` email, fake phone.
- After the owner deploys: (1) if T40.6 was built, confirm the upload box iframe can POST to `mcp.thepanel.com` (Route B precondition); (2) in Cowork, attach the docx and ask Claude to add the candidate: confirm `request_cv_upload` then curl then `create_candidate_from_cv`, the CV shows on the new Candidate under its original name, `get_cv_upload` reports `attached`; (3) `attach_cv` the pdf to the same Candidate (preview then commit); (4) Route B once, by asking Claude not to use curl.
- Record the new Candidate id here and add it to the approved live test records.

### Verification

- [x] T40.1 findings recorded below before any code is written; gates respected (2026-09-29, all passed).
- [x] `.venv/bin/pytest` green. Every rewritten pre-existing test listed in the build notes with the reason.
- [x] `grep -rn "file_b64\|UPLOAD_SECRET\|upload-cv" src/ .env.example README.md` returns nothing.
- [x] Server imports cleanly; `list_tools()` reports 42 tools (41 if T40.6 is skipped at the gate).
- [x] Line endings: `server.py`, `uploads.py`, `test_uploads.py` LF; `test_server.py` and this file CRLF; `.env.example` CRLF. Check inserted blocks, not only whole files.
- [x] Token never logged; route never calls Bullhorn (test asserts it).
- [ ] T40.8 live acceptance run (owner-approved), results recorded here. **Blocked 2026-09-29:** the upload ticket flow worked end to end (ticket, curl upload, `get_cv_upload` = `received`), but every parse failed with Bullhorn 400s ("Invalid format: Must be 'text' or 'html'." on file parses, "Missing parameter format." on text parses). Not a CR41 regression: the parser calls are unchanged since CR19. Fixed by CR42 (Sprint 40B); T40.8 is re-run as T40B.4.
- [x] Local commit `feat: CR41 CV upload tickets ...`. No push.
- [x] `/review` run manually, then `PROMPT_iterate.md` to a clean cycle (3 cycles, last one clean; owner asked for minors fixed too), push, tag **v0.0.52**.

### T40.1 findings

**Run by the owner in Cowork, 2026-09-29. All three gates PASSED; the build may proceed, including T40.6.** (The test file was a real candidate's CV; the name is redacted here as `<Name>_CV_New..pdf`.)

1. **Filename and path.** The chat shows the original name, `<Name>_CV_New..pdf`, and the model reported it exactly (including the double dot). On disk the file is `/root/.claude/uploads/<session-uuid>/<8 hex chars>-<original name>`, for example `.../3a918abc-74f6-5924-b75b-99861417a196/8655a252-<Name>_CV_New..pdf`. The prefix is the first 8 characters of the file's id plus a hyphen (`^[0-9a-f]{8}-`). **A3 confirmed:** the model knows the original name, so `request_cv_upload(filename=<original>)` is the primary path and no server-side stripping is needed. Build note: a double dot before the extension is a legitimate name; the extension check must use the final suffix (`.pdf`), not reject it. File was 67,284 bytes, mode `-rw-------`, owned by root (curl runs as root, so it can read it).
2. **Real multipart POST.** `curl -sS -w '\nHTTP %{http_code}\n' -X POST -F file=@"<full path>" https://mcp.thepanel.com/upload-cv` returned `{"error":"upload_secret_not_configured"}` and `HTTP 400` from our app. So a multipart POST with a body passes Cowork egress on "Package managers only" plus the `mcp.thepanel.com` allowlist entry, and passes Caddy. **"All domains" is not needed.** Side finding: `UPLOAD_SECRET` is not set in production, so `/upload-cv` rejected every request, a second reason (alongside the missing identity context) that it never worked. Nothing was stored or written.
3. **MCP Apps in Cowork.** The Asana connector's interactive task list rendered inline in the Cowork chat (a card with rows, avatars, due dates, "View full screen"). **Cowork renders MCP App UI, so US-49 / T40.6 stay in scope.** Still unverified until T40.6 is deployed: whether our iframe can `fetch` `mcp.thepanel.com` (first step of T40.8).

### Build notes (2026-09-29)

**Result:** 819 passed, 0 failed (`.venv/bin/pytest -q`). 42 tools. `grep -rn "file_b64\|UPLOAD_SECRET\|upload-cv" src/ .env.example README.md` is empty. Line endings checked by byte count: `server.py`, `uploads.py`, `identity.py`, `upload_box.html`, `test_uploads.py` LF (0 CR); `test_server.py` 8035/8035 CRLF; `.env.example` 82/82 CRLF; this file CRLF.

**What was built, and the decisions the plan left open (for the reviewer):**
- **T40.2** `uploads.py` as planned. Error classes carry `code` and `http_status`: `upload_not_found` 404, `upload_expired` 410, `upload_already_used` 410, `file_too_large` 413, `unsupported_file_type` 415, `empty_file` 400. A rejected file (wrong type, oversize, empty) does **not** consume the ticket, so the user can resend. The token hash stays indexed until the record is removed, so a used or expired link answers 410, not 404. An `attached` tombstone is deleted at the original purge time (30 minutes after upload, however soon the attach happened); an `expired` one lives 30 more minutes after expiry. Memory is bounded by that (review cycle 1 m3 corrected this note). The extension check uses the final suffix (`Jane_CV_New..pdf` is a pdf, per T40.1). `upload_id` is `upl_` plus 24 hex. `parser_format` maps `txt` to `text` and `htm` to `html` for Bullhorn's parser.
- **A7 implemented as `identity.resolve_caller_sub()`** (new, no Bullhorn call): returns the token's `sub` or raises `IdentityResolutionError`. Tests patch `bullhorn_mcp.identity.get_access_token` (use site).
- **T40.3 route.** Starlette's `MultiPartParser` spools file parts above 1 MB to a temp file on disk, which would break NFR-9 ("memory only"). The handler therefore reads the body itself with a cap (10 MB + 64 KB multipart allowance; declared `Content-Length` checked first) and parses it with a subclass whose `spool_max_size` is above that cap. The token is checked before the body is read. OPTIONS from a non-sandbox origin gets 403; a POST from any origin is processed (curl sends no Origin) but only `https://*.claudemcpcontent.com` gets `Access-Control-Allow-Origin`.
- **T40.4.** `_client_supports_ui()` wraps `get_context().client_supports_extension(UI_EXTENSION_ID)` and returns False outside a request (tests patch it). Stdio check is `_transport_mode != "http"`. `get_cv_upload` returns `file_id` (Bullhorn `fileId` from `attach_file`) once attached.
- **T40.5.** `parse_cv(upload_id)`, `create_candidate_from_cv(upload_id=None, content=None, ...)`, `attach_cv(candidate_id, upload_id, ...)`. A shared `_load_received_upload()` returns `uploads_require_http_mode`, `identity_resolution_failed`, `upload_not_found`, `upload_pending`, `upload_already_attached` or `upload_expired`, each with a hint (review cycle 1 added `upload_in_use` for overlapping commits, and `attach_cv` now refuses `upload_candidate_mismatch` when the ticket's `candidate_id` differs from the call's, so the CR41 "hint" is enforced there). `mark_attached` runs straight after a successful `attach_file` in both write paths; preview, parse, duplicate-found and attach failure keep the bytes. `rtf` and `odt` get `application/octet-stream` from the unchanged `client._guess_content_type` (client.py is out of scope per CR41 Non-goals); Bullhorn accepts the file either way, but it is noted here in case the live test shows otherwise.
- **T40.6 decision: the box gets a fresh token.** The plan says the upload URL is "re-derived server-side", but only the token's hash is stored, so the original URL cannot be rebuilt. `show_cv_upload_box` calls `UploadStore.reissue_token()`: same `upload_id`, new token, fresh 15-minute window, old token dead (404). It refuses a received or attached upload (`upload_already_used`) and another user's (`upload_not_found`). The tool result carries `upload_url`; the iframe reads it from the `ui/notifications/tool-result` notification (structuredContent, else the JSON text block). The HTML (`src/bullhorn_mcp/upload_box.html`, packaged by hatchling's default include) has no external scripts: it does the `ui/initialize` handshake (protocol `2026-01-26`), sends `ui/notifications/size-changed`, POSTs `FormData`, shows "Received ... tell Claude to continue", then sends a best-effort `ui/message` so Claude continues. Resource `ui://bullhorn/cv-upload-box.html` carries `csp.connectDomains=[MCP_BASE_URL origin]`, `domain = sha256("{MCP_BASE_URL}/mcp")[:32] + ".claudemcpcontent.com"` (for production `8b033b271394feeafd205db9b9cd21d9.claudemcpcontent.com`) and `prefersBorder`. This metadata is computed from `MCP_BASE_URL` at import (it is already read at import in HTTP mode); with no base URL (stdio) no CSP or domain is declared.
- **T40.7.** Server `instructions` gained one sentence. README "Automated CV Upload" replaced by "CV upload (Cowork)"; "39 tools" became 42. `.env.example` `UPLOAD_SECRET` block removed. NFR-8 measurement (`scripts/measure_descriptions.py`, live `/meta`): before (HEAD 2562de1, 39 tools) 68,608 chars / ~17,152 tokens; after (42 tools) 69,383 chars / ~17,345 tokens; **+775 chars, about +193 tokens (+1.1%)**. New tools: `request_cv_upload` 220 chars, `show_cv_upload_box` 174, `get_cv_upload` 67.
- **T40.8 part 1 done:** `tests/fixtures/sample_cv/cr41_test_candidate.docx` (36,939 bytes) and `.pdf` (1,796 bytes) for the fictional "Testcase Cr-Fortyone" (TEST RECORD banner, `testcase.cr41@example.com`, `+353 1 555 0141`, fictional employers), generated with python-docx and fpdf2 from a throwaway venv (no new project dependency); see the fixture folder's README. **Parts 2-4 (live acceptance) wait on the owner's deploy.**

**Pre-existing tests rewritten in place (reason: `file_b64`/`filename`/`format` removed; each now seeds an upload in HTTP mode and passes `upload_id`, intent and assertions unchanged):** `TestParseCv`: `test_parse_cv_returns_parsed_and_dup_check`, `test_parse_cv_dup_found_in_preview`, `test_parse_cv_api_error`. `TestCreateCandidateFromCv`: `test_create_from_cv_binary_success`, `test_create_from_cv_duplicate_found`, `test_create_from_cv_force_bypasses_dup`, `test_create_from_cv_required_fields_missing`, `test_create_from_cv_child_record_failure_best_effort`. `TestAttachCv`: `test_attach_cv_preview_returns_diff`, `test_attach_cv_commit_applies_selected_fields`, `test_attach_cv_force_all_applies_everything`, `test_attach_cv_api_error`, `test_attach_cv_commit_recomputes_name_both_components`, `test_attach_cv_commit_recomputes_name_single_component`. **Replaced (base64 no longer exists):** `test_parse_cv_invalid_base64` became `test_parse_cv_upload_not_found`; `test_attach_cv_invalid_base64` became `test_attach_cv_upload_not_found`. **Removed:** all 9 `TestCVUploadEndpoint` tests (the route is gone), superseded by `TestUploadRoute`.

**New tests:** `tests/test_uploads.py` 23. `tests/test_server.py`: `TestUploadRoute` 13, `TestRequestCvUpload` 8, `TestGetCvUpload` 3, `TestShowCvUploadBox` 7, and 14 in the three CV classes, 12 net new plus the 2 replacements (`test_parse_cv_uses_stored_bytes_and_original_filename`, `test_stdio_mode_cv_tools_return_uploads_require_http_mode`, `test_file_b64_parameter_removed`, `test_create_attaches_under_original_filename`, `test_create_marks_attached_and_drops_bytes`, `test_create_duplicate_found_keeps_upload`, `test_create_attach_failure_keeps_upload`, `test_upload_pending_error`, `test_upload_expired_error`, `test_upload_already_attached_error`, `test_other_users_upload_not_found`, `test_attach_cv_preview_keeps_then_commit_drops`, plus the two renamed not-found tests). `test_server_has_tools` asserts the three new tools.

**Concerns to verify (not bugs found, not fixed):**
- **Token in the access log.** Our code never logs the token (a test asserts it), but uvicorn's access log records the request path `POST /upload/<token>`. A token that was rejected (wrong type) stays live until used or expired (15 minutes), so it is readable in journald by anyone with server log access during that window. Low risk (root-only logs, single use, short life); fixing it means filtering uvicorn's access log or moving the token out of the path, which is a design change for the owner.
- **Box `ui/message` shape.** The spec (fetched 2026-09-29) shows `content` as a single object; some hosts may expect an array. The on-screen "tell Claude to continue" text is the primary signal, so a rejected `ui/message` only loses the auto-continue.
- **`domain` value.** The Claude sandbox-domain formula comes from the plan; if Claude rejects the box, remove `domain` from `_upload_box_app_config` first (T40.8 step 1).
- **No per-user cap on pending uploads.** Memory is bounded by the TTLs, and only authenticated users can mint tickets.

### Expected test count after Sprint 40

Previous: 762 (Sprint 39 actual). Removed 9 (`TestCVUploadEndpoint`). Added about 13 (T40.2) + 11 (T40.3) + 8 (T40.4) + 9 (T40.5) + 5 (T40.6), about 46 new. About 20 pre-existing CV tests rewritten in place (not new). **Expected: about 799 (about 794 if T40.6 is skipped), to be measured, not predicted.** **Actual: 819 passed, 0 failing** (762 - 9 removed + 23 in `test_uploads.py` + 43 net new in `test_server.py`: 31 in the four new classes and 12 in the CV classes; 14 pre-existing CV tests were rewritten and 2 replaced in place). More than predicted because the route, box and store each got extra edge-case tests (reissue, CORS look-alike origins, rejected file does not consume the ticket, token not logged).

**After review: 838 passed, 0 failing** (819 + 17 in cycle 1 `a3a1db0` + 2 in cycle 2 `8f9d5d9`). Tool count 42.

### Review cycle findings

- **Cycle 1 (reviewed `412f1d1`):**
  - **M1:** when `create_candidate_from_cv(upload_id)` created the Candidate but `attach_file` failed, nothing told the agent to retry with `attach_cv`. Re-calling create hits the duplicate check, and `force=True` would make a second Candidate. Fixed: the result now carries `cv_attach_retry` with the exact `attach_cv(candidate_id=<new id>, upload_id=..., fields_to_update=[])` call.
  - Minors, all fixed at the owner's request:
  - **m1:** `show_cv_upload_box` on a received upload now returns `upload_already_received` with a carry-on hint.
  - **m2:** `attach_cv` now refuses `upload_candidate_mismatch` when the ticket's `candidate_id` differs from the call's.
  - **m3:** the tombstone-lifetime docstring and build note were corrected.
  - **m4:** `UploadStore.claim` / `release` added; commit calls `claim` before reading status, and overlapping calls get `upload_in_use` (409).
  - **m5:** the uvicorn access log redacts `/upload/<token>`; the README says to keep the Caddy access log off or filter `/upload/*`. (Closes the build-notes concern "Token in the access log".)
  - **m6:** `MAX_OPEN_UPLOADS_PER_USER = 10` (pending or received); over the cap returns `too_many_uploads` (429). (Closes the build-notes concern "No per-user cap on pending uploads".)
  - **m7:** the domain-hash test uses a precomputed literal. The production value is still unverified until T40.8.
  - Fixed in commit `a3a1db0`.
- **Cycle 2 (reviewed `a3a1db0`):**
  - **M1:** a failed claim (`not_found`) released a claim it never took, so another user's commit on the owner's `upload_id` could free the owner's claim. Fixed: release only after a successful claim.
  - **m1:** `candidate_id` enforcement noted in the Sprint 40 build notes.
  - **m2:** the `main()` access-log filter wiring is now tested and made idempotent.
  - Fixed in commit `8f9d5d9`.
- **Cycle 3 (`8f9d5d9`): clean** (`0fee1a3`).
- **Learnings:** (1) a partial-write path (record created, attach failed) needs an explicit retry instruction in the response, or the agent's obvious retry duplicates the record. (2) A claim keyed only by id must be released only by the call that took it.

---

## Sprint 40B: CR42 Fix Bullhorn resume parser parameters (patch sprint) - COMPLETE (v0.0.53; T40B.4 carried over to T42B.8)

**Change request:** CR42.md (APPROVED, owner, 2026-09-29; HTML description chosen; assumptions A1 to A4 accepted)
**PRD requirement:** FR-15 (new sentence: parsing populates the Candidate description, HTML for an uploaded file, the input's own form for pasted text; every CV tool path parses against the live tenant). Applied to PRD.md, committed in 58fbf1d.
**User stories:** US-31 (new acceptance clause: a Candidate created from an uploaded CV has the CV as HTML in its description). US-48 is exercised end to end by the carried-over T40.8.
**Dependency:** Sprint 40 complete (baseline **v0.0.52, 838 tests**, measured 2026-09-29). Deployed build is 87c2f62.
**Risk:** Low in code (two lines of params in `client.py`). The real risk is the live-API blind spot: the unit tests only pin what we send, so the fix is only proven by the live parse-only smoke check (T40B.3) and T40.8 (T40B.4).
**Numbering:** "40B" follows the Sprint 37B precedent for a patch CR. Task IDs are `T40B.n`.

### Current state (verified by code search 2026-09-29, nothing implemented)

- `client.py:215` `parse_resume_file`: `params = {"format": format, "populateDescription": "true"}`. Bullhorn rejects `true` with 400 "Invalid format: Must be 'text' or 'html'." (the message's "format" means `populateDescription`). `format` itself is the input file type and is already correct.
- `client.py:230-231` `parse_resume_text`: `body = {"resume": content, "type": content_type, "format": "text"}` and `self._request("POST", "/resume/parseToCandidateViaJson", json=body)` with no `params`. Bullhorn ignores the body `format` and returns 400 "Missing parameter format." `_request` (`client.py:129`) already accepts `params`, so no signature change is needed.
- Call sites, all unchanged by this sprint: `server.py:2646` (`parse_cv`), `server.py:2694` (`parse_cv_text`), `server.py:2786` / `2788` (`_create_candidate_from_cv`, both modes), `server.py:3050` (`attach_cv`). `upload["format"]` comes from `parser_format(rec.extension)` in `uploads.py:321`, so it is the file type (`docx`, `pdf`, ...), which is what `parseToCandidate` wants.
- `_create_candidate_from_cv` copies `parsed["candidate"]` wholesale into the create payload, so the parsed `description` reaches the Candidate with no server change (CR42 Non-goal).
- Pinned-wrong tests to be **rewritten, not supplemented** (CR42 change 2), all in `tests/test_client.py::TestParseResume`:
  - `test_parse_resume_file_calls_endpoint` (line 1366) asserts `"populateDescription=true" in url`.
  - `test_parse_resume_text_uses_json_body` (line 1395) asserts `body["format"] == "text"` and checks no query params.
  - `test_parse_resume_text_html_type` (line 1413) checks only `body["type"]`.
- Server-level CV tests (`tests/test_server.py` around lines 5965-6240) mock `client.parse_resume_*` and are unaffected.
- `.claude/skills/bullhorn-mcp-api-quirks/SKILL.md:109` says `parseToCandidate` "officially supports `html|text` only", which is the misreading that led here. It is gitignored agent context, updated in T40B.2.
- Line endings: `client.py`, `tests/test_client.py` and this file are **CRLF**; `CR42.md` and `PRD.md` are LF. Match per file, including inserted blocks.

### Tasks

#### T40B.1, parser parameters
**File:** `src/bullhorn_mcp/client.py`
- `parse_resume_file`: `params = {"format": format, "populateDescription": "html"}`. Docstring: `format` is the input file type (pdf, doc, docx, ...), and `populateDescription` must be `text` or `html`; `html` keeps the CV layout in Bullhorn's Resume tab (owner choice, CR42). Record the WHY: Bullhorn's 400 message says "format" but means `populateDescription`.
- `parse_resume_text`: `fmt = "html" if content_type.strip().lower().startswith("text/html") else "text"` (strip and lowercase added in review cycle 1); body `{"resume": content, "type": content_type}` (drop the ignored body `format`); call `self._request("POST", "/resume/parseToCandidateViaJson", params={"format": fmt, "populateDescription": fmt}, json=body)`. Docstring: `format` is a required **query** parameter on this endpoint; a body copy is ignored (CR42 live evidence).
- **Unit tests** (`tests/test_client.py::TestParseResume`, respx, exact query-string assertions per the Sprint 9 payload-assertion pattern):
  - Rewrite `test_parse_resume_file_calls_endpoint` to assert the request's query string is exactly `format=pdf&populateDescription=html` (via `route.calls[0].request.url.params`, both keys and no others), and that `"true"` is not sent.
  - New `test_parse_resume_file_docx_params`: `format=docx&populateDescription=html`. (`test_parse_resume_file_infers_content_type` stays as is.)
  - Rewrite `test_parse_resume_text_uses_json_body`: `text/plain` gives query params exactly `format=text&populateDescription=text`; body has `resume` equal to the CV and `type == "text/plain"`, and has no `format` key.
  - Rewrite `test_parse_resume_text_html_type`: `text/html` gives `format=html&populateDescription=html`; body carries the CV under `resume`.
  - New `test_parse_resume_text_html_with_charset`: `text/html; charset=utf-8` still gives `html` (pins the `startswith`).
  - New `test_parse_resume_text_unknown_type_defaults_to_text`: `application/octet-stream` (or any non-HTML type) gives `text`.

#### T40B.2, docs of record and skill reference
**Files:** `CR42.md`, `IMPLEMENTATION-PLAN.md`, `.claude/skills/bullhorn-mcp-api-quirks/SKILL.md` (gitignored). PRD.md is already done.
- `.claude/skills/bullhorn-mcp-api-quirks/SKILL.md`: replace the line-109 claim with the two quirks from CR42 (on `parseToCandidate`, `format` is the file type and `populateDescription` must be `text`/`html`, and the 400 "Invalid format" names the wrong parameter; on `parseToCandidateViaJson`, `format` is a required query parameter and a body copy is ignored). Label both UNIVERSAL unless evidence says otherwise; cite the 2026-09-29 live evidence.
- `IMPLEMENTATION-PLAN.md`: header baseline, this sprint's Actual count, Current Status row.
- Post-tag: `CR42.md` Status to `COMPLETE (shipped v0.0.53)`.
- Doc edits need no tests, but they are reviewed.

#### T40B.3, live parse-only smoke check (CR42 A4; owner permission as for the evidence run)
- After the build, before tagging: call `client.parse_resume_file` with both fixtures (`tests/fixtures/sample_cv/cr41_test_candidate.docx` and `.pdf`), and `client.parse_resume_text` with a short plain-text CV (`text/plain`) and an HTML CV (`text/html`). Parse only, nothing written.
- Pass: no 400; `candidate.firstName`, `lastName` and `email` parsed; `candidate.description` non-empty (HTML for the files). Record sizes and results in the build notes.
- `parse_resume_*` is on the CLAUDE.md destructive list (`parse_resume_file`), so run it only with the owner's explicit go-ahead in that session.

#### T40B.4, carried over: Sprint 40 T40.8 live acceptance (CR42 A3)
- After the owner deploys v0.0.53, re-run T40.8 parts 2-4 exactly as written in the Sprint 40 section, and additionally confirm the new Candidate's description holds the CV as HTML (US-31 new clause).
- Record results and the new Candidate id in the Sprint 40 section, tick its T40.8 box, and add the id to the approved live test records.
- This is post-deploy; it does not block the v0.0.53 tag.

### Verification

- [x] `.venv/bin/pytest` green (841 passed, 2026-09-29). The only modified pre-existing tests are the three rewritten `TestParseResume` tests (T40B.1). All other tests pass unchanged.
- [x] `grep -n '"populateDescription": "true"\|"format": "text"}' src/bullhorn_mcp/client.py` returns nothing.
- [x] `git diff --stat` shows no line-ending churn (client.py +25/-4, test_client.py +58/-9, both still fully CRLF) in `client.py` or `tests/test_client.py`.
- [x] T40B.3 live parse-only smoke check passed, results recorded (owner-approved 2026-09-29).
- [x] Local commit `fix: CR42 resume parser parameters` (done 2026-09-29), then `/review` (manual), then PROMPT_iterate (push, tag **v0.0.53**).
- [ ] Owner deploys v0.0.53; T40B.4 (T40.8) run and recorded. **Partly run 2026-09-29:** v0.0.53 deployed; the re-run created test Candidate 173063 (fields, description, 2 work history, 2 education) and then crashed on skills (`skillList` is strings). No skills, no file. Root cause and fix are CR43 (Sprint 41); the acceptance is re-run as T42B.8 after the v0.0.56 deploy.

### Expected test count after Sprint 40B

Previous: 838 (Sprint 40 actual). Rewritten in place: 3 (net 0). Added: about 3 (`test_parse_resume_file_docx_params`, `test_parse_resume_text_html_with_charset`, `test_parse_resume_text_unknown_type_defaults_to_text`). **Expected: about 841, to be measured, not predicted.** **Actual: 841 passing, 0 failing** (2026-09-29) at build; **843** after review cycle 1 (+1 `test_attach_cv_preview_shows_current_description`, +1 `test_parse_resume_text_html_type_case_insensitive`). Tagged v0.0.53.

**Build notes (2026-09-29):** `test_parse_resume_text_uses_json_body` and `test_parse_resume_text_html_type` now assert the whole JSON body equals `{resume, type}`, which also pins that no body `format` key is sent. `test_parse_resume_file_infers_content_type` left as is, per plan. The skill quirk rows (T40B.2) were rewritten in `.claude/skills/bullhorn-mcp-api-quirks/SKILL.md`. T40B.3 live parse-only smoke check (owner-approved, 2026-09-29, built code at 58fbf1d, nothing written): every call returned 200 with firstName, lastName and email parsed. `parse_resume_file` docx: description 5,028 chars HTML, 2 work history, 2 education, 11 skills. pdf: 3,402 chars HTML, 2/2/11. `parse_resume_text` `text/plain` (short synthetic CV): description 217 chars plain text, 1/1/2. `text/html`: 235 chars HTML, 1/1/0. Description sizes match the CR42 evidence run exactly.

### Concerns to verify (not bugs, not planned work)

- **Response size.** `parse_cv`, the `attach_cv` preview and the `create_candidate_from_cv` duplicate response all return the whole `parsed` object, which will now include the HTML description (measured in T40B.3 at 5,028 chars for the docx fixture and 3,402 for the pdf, the same as the CR42 evidence). That is new tokens in every CV tool response, roughly 1,250 and 850 tokens at 4 chars per token, per response that carries the parsed object. Out of CR42 scope (Non-goal: no change to responses); flag to the owner if T40.8 shows it is a problem.
- **`attach_cv` and `description`.** With `force_all=True`, `attach_cv` will now write the parsed HTML `description` over an existing Candidate's description. That follows from the owner's HTML choice and the existing commit semantics. Since review cycle 1 (M1) the preview reports the real current description, so the consultant consents against a truthful diff.
- **`attach_cv` preview size (owner decision 2026-09-29: leave it, recheck after T40.8).** The preview now carries the Candidate's whole existing `description` as `current`. A read-only live check found one Candidate at 48,382 chars (about 12,000 tokens) in a single preview, on top of the parsed HTML `proposed` value. Not truncated, because a truncated `current` would misstate the value again.

### Review cycle findings (Sprint 40B)

- **Cycle 1** (review of 58fbf1d + 62f73c6): M1 `attach_cv` preview reported `current: null` for `description` because the diff's `client.get` field list omitted it, while the parser now returns a populated HTML description; a `force_all=True` commit would overwrite against a false preview. Fixed by adding `description` to the fetched fields, pinned by `test_attach_cv_preview_shows_current_description`. Minors fixed at the owner's request: m1 `content_type` check made case- and whitespace-insensitive (new test); m2 response inflation measured in the concerns section; m3 to m5 stale plan and CR text. Commit 508a70f.
- **Cycle 2**: clean (no CRITICAL, no MODERATE). Three minors: m1 preview size (above, owner chose to leave it), m2 and m3 stale doc text and counts, fixed in the Step 5 docs commit.
- **Learning:** a client-layer fix that makes Bullhorn start returning a field it never returned before can change behaviour in unchanged callers. When a parser or read path gains a field, grep every caller that diffs or copies that response (`_attach_cv` diffs against a hand-listed field set).

---

## Sprint 41: CR43 Reviewed CV flow (parse once, Claude corrects, write children and skills) - COMPLETE (v0.0.54)

**Change request:** CR43.md (APPROVED, owner, 2026-10-02; D8 and D9 added at this replan)
**PRD requirement:** FR-15 Amendment 2 (Reviewed CV Parsing and Candidate Child Records)
**User stories:** US-50 (Claude checks a parsed CV before it is written), US-51 (add a sourced candidate with history). US-31 and US-48 are exercised again by the carried-over T40.8 (now T42B.8).
**Dependency:** Sprint 40B complete (baseline **v0.0.53, 843 tests**, measured 2026-10-02). Production runs v0.0.53.
**Risk:** High. It rewrites the three CV write paths and `create_candidate`, changes `attach_cv`'s call contract (D8), and replaces the CV test fixture with the live shape, so many existing CV tests change. **v0.0.54 is never deployed on its own** (CR43 A7, CR44 D11): new candidates write with no preview, and the duplicate check stays the weak one until Sprint 42B.
**Tool count:** unchanged (42). Parameters change, no tools are added.

### Current state (verified by code search, 2026-10-02)

- **Nothing in CR43 is implemented.** No `parsed` on `_Upload` (`uploads.py:127`), no `set_parsed`, no `_parse_upload`, `_split_parsed_skills`, `_write_candidate_children` or `_find_candidate_duplicates` in `server.py`.
- **Skills crash (CR43 motivation 1):** `_create_candidate_from_cv` (`server.py:2886-2892`) and `_attach_cv` (`server.py:3116-3117`) call `skill.get("id")` on `parsed["skillList"]`, which is a list of strings on the live tenant. `tests/conftest.py:111` `sample_parsed_resume` uses `[{id, name}]` (line 149), so no test catches it. In `_attach_cv` the crash is before the preview/commit split.
- **primarySkills write does nothing (CR43 A2, live 2026-10-02):** both paths send `client.update("Candidate", id, {"primarySkills": {"data": [...]}})` (`server.py:2898`, `3201`). Bullhorn answers 200 with an `ATTEMPT_TO_SET_TO_MANY` warning and writes nothing. `client.add_association(entity, id, association, ids)` (`client.py:648`, PUT with comma-separated ids, used by the tearsheet tools) is the right call and already exists.
- **Hidden records (motivation 2):** `_create_candidate_from_cv` catches only `AuthenticationError` / `BullhornAPIError` (`server.py:2952`); any other exception after `client.create` (`:2852-2853`) loses the id.
- **No corrections:** `create_candidate_from_cv` (`server.py:2710`) takes only `fields_override`; work history, education and skills are copied raw from the parse (`:2860-2915`). `attach_cv` (`server.py:2957`) takes `fields_to_update`, `include_work_history`, `include_education`, `include_skills`, `force_all` and no values. It re-parses on every call (`:3050`).
- **Two duplicate checks (motivation 4):** `_check_candidate_duplicates` (`server.py:81`, used by `create_candidate` `:2250`, `parse_cv` `:2653`, `parse_cv_text` `:2701`, `_create_candidate_from_cv` `:2796`) and `find_duplicate_candidates` (`server.py:2275`) repeat the same search and scoring. The helper swallows search errors and returns `None`; the tool reports them as `ERROR:`.
- `create_candidate(fields, force=False)` (`server.py:2145`) has no child-record parameters.
- `required_fields_missing` (`server.py:2226`, `:2843`) gives no hint.
- `parse_cv` and `parse_cv_text` return the whole `parsed` object, including the HTML description (Sprint 40B concern: about 1,250 tokens per response for the docx fixture).
- `CandidateWorkHistory` and `CandidateEducation` both have `isDeleted` (read-only `/meta` check 2026-10-02), so `client.query` already appends `isDeleted=false` to the existing `attach_cv` de-dup queries.
- Line endings: `server.py`, `uploads.py`, `test_uploads.py`, `CR43.md`, `README.md` LF; `tests/conftest.py`, `tests/test_server.py`, this file CRLF.
- 843 tests passing. No skips, xfails, TODOs or FIXMEs in `src/` or `tests/`.

### Decisions and assumptions

- CR43 D1 to D9 and A1 to A7 hold. In particular D8 (this replan): `attach_cv` loses `include_work_history`, `include_education`, `include_skills` and `force_all`. An omitted list means "use the stored parse", an empty list means "add none of this". `fields_to_update` omitted means every parsed scalar field is considered; given, only those.
- **P1 (planning choice).** Every `attach_cv` call can now write (additions apply at once), so every call claims the upload, not only the commit.
- **P2 (planning choice).** A confirm call on an upload whose file is already attached is allowed only for the same Candidate the file was attached to. `mark_attached` records that Candidate id; any other use still gets `upload_already_attached`.
- **P3 (planning choice).** A `description` passed in `fields_override` is ignored with a warning, because CR43 goal 2 says the description always comes from the parse.
- **P4 (planning choice).** For a new Candidate the joined `skillSet` goes into the create payload (one write fewer); `primarySkills` are linked with one association PUT after the create. On an update both are appended.
- **P5 (planning choice).** The duplicate check runs on Claude's corrected names and email, not the raw parse.
- **P6 (planning choice).** `create_candidate` keeps its current response keys (`changedEntityId`, `changeType`, `data`) and adds `written` only when child lists are passed, so existing callers are unaffected.

### Tasks

#### T41.1, real parse fixture and stored parse on the upload
**Files:** `tests/conftest.py` (CRLF), `src/bullhorn_mcp/uploads.py` (LF), `tests/test_uploads.py` (LF)
- Replace `sample_parsed_resume` with the live shape (CR43 live evidence), all synthetic: `confidenceScore`, `candidate` (with an HTML `description` and an empty `companyName`), `candidateWorkHistory` (one entry without `companyName`, one with the employer merged into `title`), `candidateEducation`, `skillList` as strings, `primarySkills` as `[{name, id}]`. Leave out `rawParsedOutput`. Every CV test then runs against reality; list every test that had to change in the build notes.
- `_Upload.parsed: dict | None` and `_Upload.attached_candidate_id: int | None`. `set_parsed(upload_id, owner_sub, parsed)` works on `received` and `attached` records. `get` returns `parsed` and `attached_candidate_id`. `mark_attached(upload_id, file_id=None, candidate_id=None)` drops the bytes but keeps `parsed` on the tombstone until the purge (CR43 change 1; NFR-9 covers the file bytes, which are still dropped at once).
- **Unit tests** (`tests/test_uploads.py`): `test_set_parsed_round_trip`, `test_parsed_kept_after_mark_attached`, `test_mark_attached_records_candidate_id`, `test_parsed_dropped_at_purge`, `test_set_parsed_other_user_not_found`, `test_bytes_still_dropped_on_attach_with_parse_kept`.

#### T41.2, shared helpers: stored parse, skill split, child writer, required-field hint
**File:** `src/bullhorn_mcp/server.py`
- `_load_received_upload(upload_id, claim=False, attached_ok_for=None)`: with `attached_ok_for=<candidate_id>`, an `attached` upload with a stored parse and the same `attached_candidate_id` is returned (no bytes) instead of `upload_already_attached` (P2). The record also carries the caller's `sub` so the helpers below can call `set_parsed`.
- `_parse_upload(client, upload)`: return `upload["parsed"]` if present, else parse the bytes and `set_parsed`. One parser call per upload, whatever is called after.
- `_split_parsed_skills(parsed) -> (names, ids)`: names from `skillList` (strings; a dict entry gives its `name`, so an old-shape response cannot crash), ids from `primarySkills[].id`. Missing keys give empty lists. Dedupe, names case-insensitively, keeping order.
- `_cv_response_view(parsed)`: the parse as Claude sees it. Candidate fields without `description` (shown as `description_length`), work history, education, `skillList`, `primarySkills`, `confidenceScore`. Used by `parse_cv`, `parse_cv_text` and the duplicate-found response (cuts the Sprint 40B response-size concern).
- `_write_candidate_children(client, metadata, candidate_id, work_history, education, skill_names, primary_skill_ids, existing_skillset, existing_primary_ids) -> (written, warnings)`: each work history and education entry is copied, `id` dropped, `candidate` set, truncated against `/meta`, then created, best-effort per item as today. Skill names not already in `existing_skillset` (case-insensitive, comma-split) are appended in one `skillSet` update. Ids not in `existing_primary_ids` are linked with one `client.add_association("Candidate", id, "primarySkills", ids)`. A response with a `messages` warning, or without `changeType: ASSOCIATE`, is reported as a warning, not a success (CR43 A2). `written` lists each child with its new id and key fields, the names appended, the ids linked and those skipped as already present.
- `_required_fields_missing_response(missing, retry_arg)`: adds a hint to retry with `fields_override` (or `fields` for `create_candidate`) and, when `companyName` is missing, to take the current employer from the CV (CR43 goal 8).
- **Unit tests** (`tests/test_server.py`, new `TestCvHelpers`): `test_split_skills_live_shape`, `test_split_skills_tolerates_missing_keys_and_dict_entries`, `test_parse_upload_parses_once_and_stores`, `test_parse_upload_uses_stored_parse`, `test_cv_view_omits_description_shows_length`, `test_children_payloads_carry_given_values` (payload assertion on each `client.create`), `test_children_primary_skills_use_association_put` (asserts `add_association` called with the ids and `client.update` never called with `primarySkills`), `test_children_association_warning_reported_as_failure`, `test_children_skillset_appends_not_replaces`, `test_children_skip_already_present_skills`, `test_children_item_failure_is_best_effort`, `test_required_fields_hint_mentions_companyname`.

#### T41.3, `create_candidate_from_cv` writes Claude's version and never hides the id
**File:** `src/bullhorn_mcp/server.py`
- Signature: `create_candidate_from_cv(upload_id=None, content=None, content_type="text/plain", force=False, fields_override=None, work_history=None, education=None, skills=None, primary_skills=None)`.
- File mode uses `_parse_upload` (stored parse, A1: parses and stores if `parse_cv` was not called). Text mode parses each time (there is no upload to store on).
- Corrections: `fields_override` merges over the parsed candidate (P3 for `description`); each list Claude passes replaces the parsed one, omitted lists use the parse.
- The duplicate check uses the corrected names and email (P5) through `_check_candidate_duplicates` (made shared in T41.6; matching logic unchanged until Sprint 42B).
- After `client.create` succeeds, everything else runs inside a guard that catches **any** exception and still returns `created: true`, the id, the warnings, the error text and `cv_attach_retry` when the file is not attached (CR43 goal 5). The existing `cv_attach_retry` call text drops `fields_to_update=[]` (no longer needed: additions are only the file and anything missing).
- `skillSet` in the create payload (P4); children and `primarySkills` through `_write_candidate_children`; then the file, then `mark_attached(upload_id, file_id, candidate_id)`.
- Response: `created`, `candidate_id`, `written` (`fields` as written without `description`, plus `description_length`; `work_history`, `education`, `skill_set`, `primary_skills`, `file`), `warnings`, `cv_attach_retry` when needed, `duplicate_check` (the best match, same form as the tool).
- **Tests** (`tests/test_server.py::TestCreateCandidateFromCv`; rewrite the skill assertions of the existing tests in place onto the live shape): `test_create_uses_stored_parse_without_reparsing` (parser mock called zero times after `parse_cv`), `test_create_without_prior_parse_parses_and_stores`, `test_create_writes_corrected_work_history` (payload), `test_create_writes_corrected_education` (payload), `test_create_empty_list_writes_none`, `test_create_skillset_in_create_payload`, `test_create_links_primary_skills_by_association`, `test_create_description_override_ignored_with_warning`, `test_create_dup_check_uses_corrected_names`, `test_create_unexpected_exception_after_create_returns_id` (a `RuntimeError` from the child writer), `test_create_reports_everything_written`, `test_create_marks_attached_with_candidate_id`, `test_create_required_fields_hint`, `test_create_text_mode_accepts_corrections`.

#### T41.4, `attach_cv`: additions now, overwrites on `confirm`
**File:** `src/bullhorn_mcp/server.py`
- Signature (D8): `attach_cv(candidate_id, upload_id, fields_to_update=None, fields_override=None, work_history=None, education=None, skills=None, primary_skills=None, confirm=False)`. `include_*` and `force_all` removed. Every call claims the upload (P1) and uses `_load_received_upload(..., attached_ok_for=candidate_id)` (P2).
- `_plan_cv_update(existing, proposed_fields, fields_to_update, existing_wh, existing_edu, work_history, education, skill_names, primary_ids, existing_skillset, existing_primary_ids)`, a pure function returning `{additions: {fields, work_history, education, skill_names, primary_skill_ids}, overwrites: [{field, current, proposed}]}`. A field is an addition when the record's value is `None` or blank, an overwrite when it holds a different value, and skipped when equal after trimming. `description` overwrites show only both lengths (A6). Work history and education de-dup keeps today's keys, compared after trimming and lowercasing the text parts, so a confirm call after the additions adds nothing twice.
- Existing primary skills are read with `client.get_association("Candidate", id, "primarySkills", fields="id")`.
- Without `confirm`: write the additions (fields through `client.update` with the existing name recompute, children through `_write_candidate_children`), attach the file if this upload is not yet attached, and return `written` plus `pending_overwrites` and a hint: show these to the consultant and call again with `confirm=True` only after a yes. With `confirm=True`: also write exactly the planned overwrites. Unattended callers pass `confirm=True` on the first call (D4).
- A file attach failure no longer turns the whole call into `ERROR:`; it is a warning with a retry hint (the upload keeps its bytes). Any exception after the first write returns `committed: true`, `partial: true`, what was written and the error.
- **Tests** (`tests/test_server.py::TestAttachCv`; the 15 existing tests are rewritten in place where they used `include_*` / `force_all`, each listed in the build notes): `test_plan_empty_field_is_addition`, `test_plan_filled_field_is_overwrite`, `test_plan_equal_after_trim_skipped`, `test_plan_fields_to_update_limits_fields`, `test_plan_description_overwrite_shows_lengths_only`, `test_attach_without_confirm_writes_additions_only` (payload assertion: no overwrite field in any `update` call), `test_attach_without_confirm_returns_pending_overwrites`, `test_attach_confirm_writes_exactly_previewed_overwrites`, `test_attach_confirm_after_additions_adds_nothing_twice` (second call: no child creates, no association PUT, no second `attach_file`), `test_attach_confirm_on_attached_upload_same_candidate_allowed`, `test_attach_attached_upload_other_candidate_refused`, `test_attach_uses_stored_parse`, `test_attach_corrected_lists_replace_parse`, `test_attach_empty_list_adds_none`, `test_attach_file_failure_is_warning_with_retry`, `test_attach_unexpected_exception_returns_partial`, `test_attach_removed_params_absent_from_schema` (via `mcp.get_tool`, not `__doc__`).

#### T41.5, `create_candidate` with work history, education and skills (D5, US-51)
**File:** `src/bullhorn_mcp/server.py`
- Signature: `create_candidate(fields, force=False, work_history=None, education=None, skills=None, primary_skills=None)`. After the create, `_write_candidate_children` (skill names are merged with any `skillSet` in `fields`, P4 style, so the name list is in the create payload). Same after-create guard as T41.3. Response per P6.
- **Tests** (`tests/test_server.py::TestCreateCandidate`): `test_create_candidate_writes_children` (payloads), `test_create_candidate_links_primary_skills`, `test_create_candidate_merges_skills_into_skillset`, `test_create_candidate_without_lists_response_unchanged`, `test_create_candidate_exception_after_create_returns_id`, `test_create_candidate_required_fields_hint`.

#### T41.6, one duplicate function, parse responses, tool guidance
**File:** `src/bullhorn_mcp/server.py`
- `_find_candidate_duplicates(client, first, last, email)` returns the tool's full result (`query`, `matches`, `exact_match`). `find_duplicate_candidates` returns it; `_check_candidate_duplicates` becomes a thin wrapper returning the best match in the same match form, or `None`, and keeps swallowing search errors (the tool keeps reporting them). Logic unchanged (CR44 replaces it in Sprint 42B).
- `parse_cv` stores the parse (`_parse_upload`) and returns `_cv_response_view` plus `duplicate_check`. `parse_cv_text` returns the same view (nothing stored).
- Tool descriptions (text before `Args:` only, because FastMCP drops the rest) and `request_cv_upload` `next_steps`: parse first, check the parse against the CV and correct it, then create or attach; tell the consultant what was written; with a consultant present, get their yes before `confirm=True`.
- Run `.venv/bin/python scripts/measure_descriptions.py` before and after; record the delta (NFR-8).
- **Tests:** `test_tool_and_create_path_agree_on_same_fixture` (`TestFindDuplicateCandidates`), `test_check_wrapper_swallows_search_error`, `test_parse_cv_stores_parse_and_omits_description` (`TestParseCv`), `test_parse_cv_text_returns_view` (`TestParseCvText`), `test_request_cv_upload_next_steps_mention_review` (`TestRequestCvUpload`).

#### T41.7, live association check and docs
- **Live write check (owner's explicit go-ahead in the build session; test Candidate 173063 only, per the approved live test records):** `add_association("Candidate", 173063, "primarySkills", [<two ids>])` in one PUT, read back, then `remove_association` both. Pass: one `ASSOCIATE` response, both linked, then none. Record the response shape. If comma-separated ids fail, `_write_candidate_children` links one id per call and the build notes say why.
- README: CV flow section (parse, review, create or attach, confirm for overwrites; `attach_cv` parameters changed).
- `.claude/skills/bullhorn-mcp-api-quirks/SKILL.md` (gitignored): `skillList` strings vs `primarySkills` objects, and the `ATTEMPT_TO_SET_TO_MANY` silent no-op.
- Plan bookkeeping (Actual count, Current Status row). PRD is already amended.

### Verification

- [x] `.venv/bin/pytest` green: **918 passed** (2026-10-02). Rewritten and deleted tests are listed in the build notes below.
- [x] `grep -n 'skill.get("id")\|"primarySkills": {"data"' src/bullhorn_mcp/server.py` returns nothing.
- [x] `grep -n "include_work_history\|force_all" src/bullhorn_mcp/server.py` returns nothing.
- [x] Server imports cleanly; `list_tools()` reports 42 tools.
- [x] Line endings: `server.py`, `uploads.py`, `test_uploads.py`, `README.md` LF (0 CR); `tests/conftest.py` (150/150) and `tests/test_server.py` (9197/9197) fully CRLF; this file CRLF.
- [x] T41.7 live association check run with the owner's go-ahead (2026-10-02), result recorded below.
- [x] NFR-8 description delta recorded below.
- [x] Local commit `feat: CR43 reviewed CV flow ...`. Reviewed (3 cycles, clean), pushed, tagged **v0.0.54** (2026-10-02). **Do not deploy** (v0.0.56 carries CR43 and CR44 together).

### Build notes (2026-10-02)

**Built as planned:** T41.1 to T41.7. `_find_candidate_duplicates` is the one duplicate check; `_check_candidate_duplicates` wraps it (best match or None, search errors swallowed) and `find_duplicate_candidates` returns it (errors reported). Helpers in the "CR43: reviewed CV flow helpers" block of `server.py`: `_parse_upload`, `_split_parsed_skills`, `_normalize_skills` (Claude's `skills` / `primary_skills` go through the same tolerant splitter as a parse), `_merge_skill_set`, `_cv_response_view`, `_write_candidate_children`, `_required_fields_missing_response`, `_plan_cv_update`.

**Choices made in the build (beyond P1 to P6), for the reviewer to check:**
- **B1. Education matching replaced (owner-approved 2026-10-02, after a live sample).** The plan said "keep today's keys" (`school, degree, startDate, endDate`, exact). A read-only sample of 2,000 recent and 1,000 2024 CandidateEducation records showed: `startDate`/`endDate` are never filled (0 of 2,000); half of recent entries are certification-only; 2024 records hold certifications as a bare `degree` ("ACCA", "PMP"; 550 of 1,000). The old key would have treated every certification-only entry as the same (672 false collisions in the recent sample; Candidate 173106 would have kept 1 of 13 certifications). The owner chose to fix this in the matching logic, not by cleaning Bullhorn data, because new CVs will always differ in detail from existing records. `_education_matches` now: every field filled on both sides must agree; at least one of school, major, certification or "credential" must be filled on both (a shared generic `degree` alone does not count); a certification-only and a degree-only entry with the same text both become one "credential" and match. Replayed on the live sample, it matches 101 identical pairs (existing duplicates) and only 4 non-identical pairs, all the same qualification with more detail on one side; a first version that let a shared degree count matched "First Class Honours, Econometrics" to "University of Delhi, First Class Honours" and was tightened. Known limit: a `degree` "ACCA" at a named school does not match a bare certification "ACCA" (conservative: it is added). Work history keeps the exact key `companyName, title, startDate, endDate`.
- **B2. A blank proposed value is never planned.** The live parse leaves `companyName` as `""`; without this an attach would offer to blank a filled field as an overwrite.
- **B3. `skillSet` is never a scalar field in the `attach_cv` plan** (`_ATTACH_SKIP_FIELDS`); it is only appended through the skills logic, so it is never replaced.
- **B4. `attach_cv` fetches every field it compares** (base list plus each proposed field). Otherwise a filled field that was not fetched would look empty and be written as an "addition" over the real value. A `fields_override` key Bullhorn does not know therefore fails the fetch with `ERROR:` before anything is written.
- **B5. `attach_cv` resolves `fields_override` labels** with `metadata.resolve_fields`, like the create paths.
- **B6. The `attach_cv` name recompute uses the fetched record** (it already holds firstName and lastName), so the old extra `client.get` is gone.
- **B7. Partial failures.** `attach_cv`: an Auth/API error before the first write is still `ERROR:`; from the first write attempt on, any exception returns `committed: true, partial: true`, `error` and what was written. `overwritten` lists only overwrite fields actually written.
- **B8. Response shapes.** `create_candidate_from_cv`: `created`, `candidate_id`, `written` (`fields` without `description`, `description_length`, `work_history`, `education`, `skill_set`, `primary_skills`, `file`), `warnings`, `duplicate_check`, `cv_attach_retry`, and `error` on a failure after the create. `attach_cv`: `committed`, `candidate_id`, `written`, `already_present`, `pending_overwrites` plus `hint` (without confirm) or `overwritten` (with confirm), `warnings`. `parse_cv` and `parse_cv_text` keep the `parsed` key, now holding the view.

**T41.7 live association check (owner go-ahead in the build session, test Candidate 173063 only):** before: no primary skills. `PUT /entity/Candidate/173063/primarySkills/1000125,1000835` (IFRS, ESG) returned `{changeType: ASSOCIATE, data: {primarySkills: {add: [1000125, 1000835]}}}` and both were linked. A second PUT of the already linked 1000125 returned `ASSOCIATE` **plus** `messages: [{type: ASSOCIATION_ERROR, severity: ERROR, detailMessage: "ID 1000125 was already associated to entity 173063"}]`. `DELETE` of both returned `DISASSOCIATE`; 173063 is back to no primary skills. **Pass:** one comma-separated PUT works, so `_write_candidate_children` links all new ids in one call. Because a re-link answers with an ERROR message, the writer filters already linked ids first and treats any `messages` as "not confirmed". **Known limit (MINOR):** if the read of existing links fails (swallowed to `[]`) and the batch mixes new and already linked ids, the whole batch is reported as not linked although Bullhorn linked the new ones.

**NFR-8 description delta** (`scripts/measure_descriptions.py`): 69,383 to 70,314 characters, about **17,345 to 17,578 tokens (+233)**. Per tool: `attach_cv` 2908 to 3020, `parse_cv` 2540 to 2897, `create_candidate_from_cv` 2672 to 2884, `create_candidate` 2219 to 2465, `parse_cv_text` 2476 to 2480, `find_duplicate_candidates` unchanged.

**Tests rewritten or removed (pre-existing tests):**
- `tests/conftest.py` `sample_parsed_resume` replaced with the live shape (strings in `skillList`, `primarySkills` objects, empty `companyName`, HTML `description`, employer merged into a title, a certification-only education entry).
- `TestCreateCandidateFromCv`: new class autouse `cv_config` (patches `get_candidate_required` to `[]`, defaults to `{}`, source to "Claude"), because `.env` requires `companyName` and the live-shape parse leaves it empty. Rewritten onto the `written` response and the live fixture: `test_create_from_cv_binary_success`, `test_create_from_cv_text_success`, `test_create_from_cv_duplicate_found`, `test_create_from_cv_force_bypasses_dup`, `test_create_from_cv_child_record_failure_best_effort`, `test_source_auto_stamped_when_not_provided`, `test_user_supplied_source_wins_in_cv_flow`, `test_create_attach_failure_keeps_upload`, `test_create_success_has_no_retry_block`, `test_create_attach_failure_points_retry_at_attach_cv` (retry call no longer passes `fields_to_update=[]`; it is followed through the real `attach_cv` and asserted to write nothing twice).
- `TestAttachCv` (removed `include_*` / `force_all`, every call claims, additions at once): rewritten `test_attach_cv_commit_applies_selected_fields` (overwrite needs `confirm=True`), `test_attach_cv_refuses_other_candidate_than_ticket`, `test_attach_cv_matching_ticket_candidate_proceeds`, `test_attach_cv_api_error`, `test_attach_cv_upload_not_found`; renamed and rewritten `test_attach_cv_commit_refused_while_upload_in_use` -> `test_attach_cv_refused_while_upload_in_use`, `test_attach_cv_other_users_commit_leaves_owners_claim` -> `test_attach_cv_other_users_call_leaves_owners_claim`, `test_attach_cv_commit_releases_claim_on_error` -> `test_attach_cv_releases_claim_on_error`, `test_attach_cv_commit_recomputes_name_both_components` / `_single_component` -> `test_attach_cv_recomputes_name_*` (single component: one `get`, see B6), `test_attach_cv_preview_keeps_then_commit_drops` -> `test_attach_cv_drops_bytes_and_keeps_parse`. **Deleted** (the flows no longer exist): `test_attach_cv_preview_returns_diff`, `test_attach_cv_preview_shows_current_description` (replaced by `test_attach_cv_get_fetches_description` and `test_attach_pending_description_overwrite_shows_lengths`), `test_attach_cv_force_all_applies_everything`, `test_attach_cv_preview_does_not_claim` (every call claims; covered by the in-use test).
- `tests/test_server.py` now imports `call` from `unittest.mock` at the top.

**Found in the build, separate from CR43 (data quality, owner decision 2026-10-02):** the tenant already holds identical duplicate education records: 74 identical same-candidate pairs among the 2,000 added 2026-09-01 to 2026-10-02 (Candidate 173008 has most entries twice), 27 among 1,000 from 2024. Something outside this MCP is writing education twice (Bullhorn's own CV ingestion, an integration, or an import). Not a matching problem; CR43's matching only stops `attach_cv` adding more. Suggested first step, read-only: compare `dateAdded` within each duplicate pair (same second points to an automated double write). Not scheduled; no bulk `degree` to `certification` move is planned either (the owner chose to absorb that in matching).

**Build learning:** two parallel test agents splicing the same file each re-read before writing, but one write still dropped a line the other had added a moment earlier (a module-level import). Parallel agents on one file need either disjoint files or one agent; check the full suite after they finish, not only each agent's classes.

### Expected test count after Sprint 41

Previous: 843 (Sprint 40B actual). Added about 6 (T41.1) + 12 (T41.2) + 14 (T41.3) + 17 (T41.4) + 6 (T41.5) + 5 (T41.6), about 60 new. Many existing CV tests are rewritten in place (net 0). **Expected: about 903, to be measured, not predicted.** **Actual: 918 passing, 0 failing** (843 + 75: 8 in `test_uploads.py`, 67 in `test_server.py`, net of 4 deleted; 911 at the first build commit, +7 education matching tests after the owner-approved B1 change). **After review: 931 passing, 0 failing** (918 + 13 from review fixes in aed0457 and b442d5d). Tagged v0.0.54.

### Review cycle findings

- **Cycle 1 (reviewed HEAD~2, commits `cfc8781` + `613a1cb`):**
  - **C1:** `cv_attach_retry`, and any later `attach_cv` on the same upload, replayed the raw stored parse over Claude's corrections. The raw work history was added beside the corrected one, removed skills were re-added, and corrected fields were offered back as `pending_overwrites`. Fixed: `UploadStore` gained `created_candidate_id` / `mark_created`. `create_candidate_from_cv` marks the upload once the Candidate exists. `attach_cv` for that same Candidate only attaches the file (`_attach_created_cv_file`) and ignores corrections with a warning pointing at `update_record`.
  - **M1:** education matching merged two different qualifications at one school (a BComm and a later diploma, or a major-only MSc). Fixed: when both entries name a qualification (degree, major, certification, credential) they must share one value. "ACA" as degree vs certification at the same school still matches.
  - Minors, all fixed at the owner's request:
  - **m1:** `written.skill_set` is filtered after the maxLength clip.
  - **m2:** `fields_to_update` is now label-resolved like `fields_override`.
  - **m3:** de-dup within one list Claude passes.
  - **m4:** proposed fields are clipped against `/meta` before planning, so a clipped addition is not re-offered as an overwrite.
  - **m5:** docstring wrap.
  - Fixed in commit `aed0457`.
- **Cycle 2:** no CRITICAL or MODERATE. Minors fixed (`b442d5d`): `create_candidate_from_cv` now also de-dups repeated entries in one list (shared helper `_new_cv_children`); the `fields_to_update` unknown warning names fields as the caller sent them; `mark_created` unit tests in `test_uploads.py`.
- **Cycle 3 (`49516c5`): clean.**
- **Learnings:** (1) a retry hint that re-enters a tool with fewer arguments than the original call must not fall back to raw stored data. The server should remember what was already written for that upload. (2) "Filled on both sides must agree" matching is too loose when one side is a different qualification at the same school. Require a shared qualification value when both sides name one. (3) Clip values against `/meta` before comparing with the record, not only before writing. Otherwise a confirm step compares a clipped stored value to an unclipped proposal.

---

## Sprint 42: CR44 part 1, match-check scorer and versioned config (pure, not wired) - COMPLETE (v0.0.55)

**Change request:** CR44.md (APPROVED, owner, 2026-10-02; split into 42 and 42B at this replan, D11 amended)
**PRD requirement:** FR-23 (Candidate Duplicate Detection by Weighted Evidence), bullets 1 to 3 (scoring, output, versioned config)
**User stories:** US-52 (spot a returning candidate even without contact details). This sprint proves the scoring part offline; 42B makes it reachable.
**Dependency:** Sprint 41 complete (v0.0.54).
**Risk:** Medium. Pure functions with no I/O and no tool changes, so nothing user-facing moves. The risk is in the model: placeholder weights until calibration (42B T42B.6, then match-log outcomes). **v0.0.55 is never deployed.**

### Current state (verified by code search, 2026-10-02)

- No `duplicates.py`, `duplicate_retrieval.py`, `match_config.json` or `test_duplicates.py`. No weighted or log-odds scoring anywhere in `src/`.
- `fuzzy.py` (CRLF) has `normalize` (company suffix strip), `score_company_match`, `score_contact_match`, `categorize_score`, used by the company and contact checks and by today's candidate check. Those stay as they are (CR44 non-goal: ClientContact and company checks unchanged). The new scorer does not import `score_contact_match`.
- `pyproject.toml` packages `src/bullhorn_mcp` with hatchling, which already ships non-Python files there (`upload_box.html`), so `match_config.json` needs no packaging change. Confirm with a test that loads it through `importlib.resources`.
- `tests/fixtures/` has only `sample_cv/`.

### Decisions and assumptions

- CR44 D1 to D13 hold. D10: every fixture is synthetic; no real person's data in the repo, including the stand-in for the 90308 pattern.
- **P7 (planning choice).** "A name match alone can never reach a match band" is read as: name-only evidence is capped below the **high** band. A rare full-name match can still land in **uncertain**, so the consultant sees it (D9 then stops the create and lists it). The cap is a config value. Flag for the reviewer.
- **P8 (planning choice).** Years come from the UTC year of the epoch-ms date (D3). Year-only dates stored as 1 or 2 January come out as the right year.
- **P9 (planning choice).** The forename equivalents table (nicknames and Irish-English pairs, for example Seán/John, Séamus/James, Pádraig/Patrick, Liam/William, Siobhán/Joan, Bill/William) lives in `match_config.json` as a small curated list, so additions go through review like any weight.

### Tasks

#### T42.1, `match_config.json` and loader
**Files:** new `src/bullhorn_mcp/match_config.json`, new `src/bullhorn_mcp/duplicates.py` (LF)
- One versioned file (`"version": "1"`): m and u per signal level, caps (name-only cap per P7, employer max 3, education cap), guard values (tripped identifier m 0.85, u = holders/N; differing identifiers about -2; different forename about -6; different surname about -5), `pi_numerator` 0.3, a fallback `N` (73,815 from the 2026-09-30 count), band thresholds (high >= 0.98, low < 0.20), generic mailbox prefixes, internal domains (`thepanel.com`), employer suffix list (trailing only, critique 6), forename equivalents (P9).
- `load_match_config(path=None)` validates the required keys, that every m and u is in (0, 1), and that thresholds are ordered; a bad file raises at load with the key named.
- **Unit tests** (`tests/test_duplicates.py`, new, LF): `test_config_loads_from_package`, `test_config_has_version`, `test_config_rejects_probability_out_of_range`, `test_config_rejects_unordered_thresholds`, `test_config_rejects_missing_key`.

#### T42.2, normalisers
**File:** `src/bullhorn_mcp/duplicates.py`
- `normalize_email` (trim, lowercase; `is_generic_mailbox`, `is_internal`).
- `normalize_phone` (D1: strip spaces, dashes, brackets and `(0)`; `00353` and a leading national `0` become `+353`; under 7 digits gives `None`) and `phone_search_variants(phone)` (`+353...`, national `0...`, unquoted digits; CR44 "phones are stored in many formats").
- `linkedin_key(url)`: `/in/<slug>` and old `/pub/<name>/<x>/<y>/<z>` forms, country subdomains, any case, with or without scheme or trailing slash, URL-decoded (critique 7). Non-LinkedIn URLs give `None`.
- `normalize_employer(name)`: lowercase, `&` to `and`, punctuation off, trailing legal or jurisdiction suffixes (Ltd, Limited, plc, DAC, Group, Ireland) and a leading "The" removed, never down to zero distinctive words ("Bank of Ireland" stays "bank of ireland"). `employer_words(name)` for the nested search.
- `normalize_person_name(name)`: lowercase, accents folded, apostrophe and no-apostrophe forms both kept (`o'brien`, `obrien`).
- `forename_relation(a, b)` returns exact / equivalent / initial / typo / different / missing. `surname_relation(a, b)` returns exact / fuzzy (one edit, covering O'/Mc/Mac/fada) / different / missing.
- **Unit tests:** about 25, one per rule above, plus `test_bank_of_ireland_not_stripped`, `test_pub_linkedin_url_normalised`, `test_phone_variants_for_national_number`, `test_short_number_ignored`, `test_fada_folds`, `test_mc_mac_is_fuzzy_surname`.

#### T42.3, candidate profile shape (D7)
**File:** `src/bullhorn_mcp/duplicates.py`
- `CandidateProfile` dataclass: names, emails, phones, LinkedIn URL, current company, work history (`company`, `title`, `start_year`, `end_year`), education (`school`, `degree`, `year`).
- Pure builders: `profile_from_parse(parsed, corrections)`, `profile_from_fields(fields, work_history, education)`, `profile_from_record(candidate, work_history_rows, education_rows)`. `to_echo()` gives the normalised profile for the output (D7).
- **Unit tests:** `test_profile_from_parse_applies_corrections`, `test_profile_from_fields`, `test_profile_from_record_collects_all_email_and_phone_fields`, `test_profile_echo_is_normalised`, `test_current_company_is_extra_undated_employer`.

#### T42.4, scorer
**File:** `src/bullhorn_mcp/duplicates.py`
- `prior(N)`, `to_percentage(points, prior)`, `band(percentage, config)`.
- `score_pair(profile, existing, context, config)` returns `{points, percentage, band, breakdown: [{signal, points, reason}], flags}`. `context` carries N, identifier holder counts, name commonness totals and employer commonness totals (filled by retrieval in 42B; plain values in tests).
- Signals per the CR44 design: guaranteed identifiers with the three guards (more than one holder, generic or internal mailbox, forenames clearly disagree), differing identifiers slightly against; swapped first/last checked first; forename and surname levels with commonness; distinct employers (never rows) with commonness weighting, a year-overlap bonus, up to 3, employer found inside `title`, `companyName`/`title` swap compared both ways (critique 5), `Candidate.companyName` as an extra undated employer, a small job-title bonus only within a shared employer, stale records never counted against; education as a capped tiebreaker, never negative, professional qualifications in `degree` kept (D4). **A missing value is exactly zero.**
- `rank(profile, pool, context, config)`: every strong match, ranked, plus the `multiple_strong_matches` flag.
- Every `reason` is plain English, because the consultant is shown it (D8b).
- **Unit tests:** every signal level; `test_missing_value_scores_zero`; `test_pair_signals_symmetric`; `test_agreeing_evidence_never_lowers_score` (monotonicity); `test_employer_cap_three`; `test_education_never_negative`; `test_name_only_capped_below_high` (P7); `test_tripped_guard_downgrades_identifier`; synthetic case fixtures in `tests/fixtures/match_cases.json`: returning candidate with no contact details and shared employers and school (the 90308 pattern, invented people, gives **high**), common name with different people (not high), married name (surname differs, employers and email agree), shared agency mailbox (guard trips), swapped first and last names, internal `@thepanel.com` email.

### Verification

- [x] `.venv/bin/pytest` green (1,175 passed); no existing test changed (nothing is wired in).
- [x] `server.py` does not import `duplicates` (the plan's literal grep also hits the existing `_find_candidate_duplicates` / `_check_candidate_duplicates` names and a `bulk_import` counter, so check for `from .duplicates` / `bullhorn_mcp.duplicates` instead).
- [x] Fixtures reviewed for real personal data: none (invented names, firms and schools).
- [x] Line endings: new files LF; this file CRLF.
- [x] Local commit `feat: CR44 match-check scorer ...`. No push. Then `/review`, then `PROMPT_iterate.md`, push, tag **v0.0.55**. **Do not deploy.**

### Expected test count after Sprint 42

Previous: Sprint 41 actual (about 903). Added about 5 (T42.1) + 25 (T42.2) + 5 (T42.3) + 30 (T42.4), about 65. **To be measured, not predicted.**

**Actual: 1,175 passing, 0 failing** (previous 931; added 244: 179 in `tests/test_duplicates.py` for T42.1 to T42.3, 65 in `tests/test_duplicates_scoring.py` for T42.4 including 6 parametrized fixture cases). The estimate was low because the normaliser rules were tested one case per format.

**After review: 1,198 passing, 0 failing** (1,175 at build commit `219f2d9`, +23 from review fixes in `e5d425d`). Tagged v0.0.55.

### Build notes (2026-10-02)

Why these choices were made, for the reviewer and for 42B:

- **Two test files, not one.** The scorer tests are in `tests/test_duplicates_scoring.py` (the plan named only `test_duplicates.py`) so the two test-writing agents could work in parallel without editing one file. `test_duplicates.py` covers config, normalisers and profiles.
- **Bands and caps are percentages (0 to 100)** in `match_config.json` (`bands.high` 98, `bands.low` 20, `caps.name_only_percentage` 90), matching the `percentage` field in the output. The loader rejects `low >= high` and a name-only cap at or above `high` (otherwise P7 could be broken by config alone).
- **Guaranteed identifiers use u = 1e-9**, not 1/N. With u = 1/N a unique shared email gives only about 16 points against a prior of about -17.9, so it would score around 22%. The pairwise u for "two different people share one email" is far below 1/N. At 1e-9 a guaranteed email alone gives about 99.97%, so the percentage and the `guaranteed_match` flag agree. Placeholder until calibration, like every value.
- **A tripped guard for a role mailbox or internal address uses at least `identifier_guard.generic_min_holders` (25) holders**, because the holder count of a generic value seen in the pool can understate it (26 live `@thepanel.com` holders on 2026-09-30).
- **P7 is applied as a points cap.** If no identifier and no shared employer adds positive points, the total is capped at the points that give `caps.name_only_percentage`. Education does not lift the cap (it is a tiebreaker). The cap shows as a `name_only_cap` breakdown entry, so breakdown points always sum to the total.
- **Agreement never scores below zero.** Every agreeing signal is `max(0, log2(m/u))`, so a very common value only weakens it (monotonicity). Only the configured `different` levels and the identifier `differ_points` are negative.
- **Swapped names are checked on exact name keys only.** That keeps the check symmetric, because `forename_relation` and `surname_relation` are different functions.
- **Employer matching:** keys are equal, or every word of the shorter key appears in the longer one, with one edit allowed on words of 5+ letters. The shorter key needs a word that is not a stopword, a suffix or in `generic_employer_words`, so "bank" never matches "bank of ireland". Employer keys are also looked for as whole words inside the other record's titles. That covers an employer stored in the title and the parser's companyName/title swap. Each distinct employer is used once on each side, and the best 3 count.
- **"Bank of Ireland" rule:** a trailing suffix is stripped only when the word before it is not a stopword. That is simpler than the "distinctive word" reading of critique 6, and it gives the right answer for "X of Ireland" names.
- **`generic_degrees` includes the common abbreviations** (BA, BSc, BComm, MSc, MBA, LLB and others). A shared non-generic degree with no shared school scores `education.qualification` (0.5). That is meant for ACCA, ACA or "Chartered Accountant" (D4), not for "BSc" on two unrelated people. Found while writing the tests.
- **Bug found and fixed in the build:** `surname_relation("Smith-Jones", "Jones")` returned `different`, because the double-barrelled rule needed three distinct parts. Fixed so that one side having two parts is enough (`test_double_barrelled_single_part_is_fuzzy`).
- **`rank` returns every match above the low band** ("strong" = high or uncertain). `multiple_strong_matches` is set when more than one is high or a guaranteed match.
- **For 42B retrieval:** `MatchContext` holds `n`, `identifier_holders[kind][normalised value]`, and `surname_counts` / `forename_counts` keyed by `name_key()` and `employer_counts` keyed by `normalize_employer()`. A count missing from the context falls back to the config u. `profile_from_parse(parsed, corrections)` takes the `create_candidate_from_cv` argument names (`fields_override`, `work_history`, `education`). `CandidateProfile.to_echo()` is the D7 echo. `default_match_config()` loads the packaged file once per process.
- **Phone fields collected:** `mobile`, `phone`, `workPhone`, `phone2`, `phone3`. All five, plus `email`/`email2`/`email3` and `companyURL`, are on Candidate `/meta` (live, read-only, 2026-10-02).

### Review cycle findings

- **Cycle 1 (review of `219f2d9`):**
  - **C1 (dismissed):** raised in the first pass for a shared phone plus a gendered forename typo. The owner dismissed it as a non-issue (home phones are unused, mobile is the main number) and it was downgraded to m5.
  - **M1:** one employer was counted more than once when a record held two key variants of it ("Abbey Capital" and the parser's "Corporate with Abbey Capital"), each taking an employer slot. Fixed: `_employers` now merges keys within one record that `_employers_match` each other, kept under the key with fewer words; `Candidate.companyName` merges the same way. Tests `test_key_variants_of_one_employer_merged_under_shorter_key`, `test_current_company_variant_merged_into_work_history`, `test_key_variants_of_one_employer_not_counted_twice`.
  - Minors fixed at the owner's request:
  - **m1:** the shown percentage and the band could disagree at a threshold (97.996 was shown as 98.0 but banded uncertain). The shown value is now clamped to the threshold minus 0.01 when the band is below it (`test_shown_percentage_agrees_with_band`).
  - **m2:** `validate_match_config` now checks that m/u levels hold m and u, that "different" points and identifier `differ_points` are numbers at most 0, and that caps, guard, bonus and education numbers have the right type and minimum (`caps.max_employers` an integer at least 1, `education.year_tolerance` an integer at least 0, and so on).
  - **m3:** a null end year counts as current forever. The owner chose a comment only, no scoring change.
  - Not changed, by owner choice: **m4** (any national 0 number maps to +353, so UK numbers never match their +44 form) and **m5** (gendered forename pairs such as Paul/Paula score as a one-letter typo).
  - Fixed in commit `e5d425d`.
- **Cycle 2 (review of `e5d425d`):** clean, no CRITICAL, no MODERATE. Three minors logged, not fixed: m1 the employer merge depends on row order (a bare one-word key such as "Quillon" can absorb two different firms; an under-count, never a double count); m2 `default_country_code`, list-valued keys, and a `points` key added to an m/u level are still unvalidated; m3 two blank lines inside a test class.
- **Learnings:** (1) a within-record dedupe must use the same match rule as cross-record pairing, or variants double count. (2) A display rounding step can contradict a threshold-based label, so clamp the displayed value to the band.

---

## Sprint 42B: CR44 part 2, retrieval, wiring, create policy, match log, calibration - REVIEWED, tagged v0.0.56, deployed (T42B.8 replaced by Sprint 43 T43.15)

**Change request:** CR44.md (APPROVED, owner, 2026-10-02; D12 and D13 added at this replan)
**PRD requirement:** FR-23 (all bullets), FR-15 Amendment 2 (the one shared duplicate function)
**User stories:** US-52 (including the logging clause added 2026-10-02), US-50 and US-51 (create paths now use the new check). Carries over the Sprint 40 T40.8 / Sprint 40B T40B.4 live acceptance.
**Dependency:** Sprint 42 complete (v0.0.55).
**Risk:** High. It changes what `find_duplicate_candidates` returns and when the three create paths stop, adds parallel Bullhorn searches and writes a log file to disk. **This is the release that gets deployed** (v0.0.56, carrying Sprints 41, 42 and 42B).

### Current state (verified by code search, 2026-10-02)

- Today's candidate search (`server.py:93-111` and `:2299-2316`) interpolates `email`, `firstName` and `lastName` into quoted Lucene phrases with no escaping. There is no Lucene escape helper in `src/` (`client.py:9` `_escape_where_literal` is for `/query` WHERE literals only).
- `client.search_with_meta` (`client.py:302`) returns `total`, which supplies commonness counts and identifier holder counts. It appends `isDeleted:0` for Candidate. `exclude_deleted=False` gives the soft-deleted lookup (D8a).
- `client.query` appends `isDeleted=false` for `CandidateWorkHistory` and `CandidateEducation` (both have the field, `/meta` 2026-10-02), which covers D2 for the pool fetch.
- `_request` opens a new `httpx.Client` per call (`client.py:141`), so parallel searches from a thread pool share no connection state. The session is read through `auth.session`, so a first call made in parallel could trigger more than one refresh: read `client.auth.session` once before fanning out.
- No match log, no `BULLHORN_MATCH_LOG_DIR`, no `match_check_id` anywhere. `server.py` already uses `logging` (`_logger`, `server.py:42`).

### Decisions and assumptions

- CR44 D5 to D13. D9: high band or a guaranteed identifier stops with `duplicate_found` and points to `attach_cv` / `update_record`; uncertain stops and lists the candidates; low writes; `force=True` overrides both stops. D12: `match_check_id` on the three write tools, outcome logged automatically, `attach_cv` runs no check of its own.
- **P10 (planning choice, owner may change).** Log directory from a new env var `BULLHORN_MATCH_LOG_DIR`, default `~/.local/state/bullhorn-mcp/match-log`. Files `match-YYYY-MM-DD.jsonl`; files older than 30 days are deleted on the first write of a day. A log failure is a logged warning and never breaks a tool.
- **P11 (planning choice).** Normalised identifiers in the log are SHA-256 hashed (D6). Hashed phone numbers can be brute-forced; recorded as a concern for the reviewer, not solved here.
- **P12 (planning choice).** N (live candidate count) comes from `search_with_meta("Candidate", "id:[1 TO *]", count=1).total`, cached per process for 24 hours, falling back to the config N on error.
- **P13 (planning choice).** Pool cap 100 candidates (config). Over the cap sets the `lookup_hit_cutoff` flag.

**Build decisions (owner, 2026-10-06, before the build):**
- **A1.** `force=True` skips the check entirely. With a `match_check_id` it logs `created_with_force` under that id; without one nothing is logged. With `force=False` the check runs: a stop returns the reasons, a create that goes ahead logs `created_new` under the new id.
- **A2.** `parse_cv`, `parse_cv_text` and `create_candidate_from_cv` keep the `duplicate_check` key, now holding the full match result (`match_check_id`, `config_version`, `profile`, `matches`, `flags`, `deleted_matches`).
- **A3.** Existing `test_server.py` tests on the old shape are rewritten in place; create and parse tests stub `match_candidates`, and retrieval is tested once with exact query strings in `tests/test_duplicate_retrieval.py`.
- **A4.** P10 stands: default log dir `~/.local/state/bullhorn-mcp/match-log`, overridden by `BULLHORN_MATCH_LOG_DIR`.

**Live findings (read-only, 2026-10-02):**
- `/query/Candidate` is refused (`errors.queryIndexedEntity`, "please use /search"), so the pool's Candidate rows come from one `/search` on `id:(a OR b ...)` (checked: returns the live ids only). `CandidateWorkHistory` `/query` with `candidate.id IN (...)` works.
- LinkedIn: `companyURL:"<slug>"` finds the record for `/in/` keys (5 of 5); a `/pub/` key is found by its parts as a phrase (`companyURL:"niamh-kinsella a 216 98"`). Wildcards give 400.
- `/search` takes `fields` as a comma-separated string; a Python list returns only `id` and `_score`.
- Live N (`id:[1 TO *]` with `isDeleted:0`): 73,835.

### Tasks

#### T42B.1, retrieval
**File:** new `src/bullhorn_mcp/duplicate_retrieval.py` (LF)
- `_lucene_phrase(value)` escapes `\` and `"` for quoted terms; `_lucene_term(value)` escapes Lucene special characters for bare words. Every value placed in a query goes through one of them.
- `retrieve_pool(client, profile, config) -> (pool, context, flags)`: up to five searches in a `ThreadPoolExecutor` (session read first): emails across `email`/`email2`/`email3`; phone variants across the phone fields; LinkedIn key in `companyURL` (exact form to confirm by a read-only live check in the build, since wildcards behave differently per field); fuzzy surname plus first initial (both apostrophe forms); one nested `workHistories.companyName:(w1 AND w2)` plus `workHistories.title:(...)` search per distinct employer, up to 3, rerun combined with the surname when over 100 while keeping the original total. Union, dedupe, then one Candidate fetch, one `CandidateWorkHistory` query and one `CandidateEducation` query with `candidate.id IN (...)`. Totals fill `context`. One failed search is a `lookup_failed` flag, not an error.
- `deleted_matches(client, profile)`: the identifier and name searches with `exclude_deleted=False` and `isDeleted:1`, returning ids and names only. They are never scored (D8a).
- **Unit tests** (`tests/test_duplicate_retrieval.py`, new, LF, respx with exact query-string assertions): one per search shape, `test_values_are_escaped`, `test_union_dedupes`, `test_employer_over_200_reruns_with_surname_keeps_total`, `test_pool_cap_sets_cutoff_flag`, `test_one_search_failure_is_flag`, `test_pool_fetch_single_query_per_child_entity`, `test_deleted_lookup_not_scored`, `test_n_cached_and_falls_back`.

#### T42B.2, one match function behind every caller
**Files:** `src/bullhorn_mcp/duplicates.py`, `src/bullhorn_mcp/server.py`
- `match_candidates(client, profile) -> {match_check_id, config_version, profile, matches, flags, deleted_matches}`: retrieval, scoring and one log line.
- `_find_candidate_duplicates` (Sprint 41) now builds a profile and calls `match_candidates`. `_check_candidate_duplicates` is removed; callers use the policy helper (T42B.4). `parse_cv` and `parse_cv_text` return the full match result.
- **Tests:** `test_match_candidates_logs_once`, `test_match_candidates_echoes_profile`, `test_parse_cv_returns_match_check_id`.

#### T42B.3, `find_duplicate_candidates` takes a profile
**File:** `src/bullhorn_mcp/server.py`
- `find_duplicate_candidates(first_name=None, last_name=None, email=None, phones=None, linkedin_url=None, current_company=None, work_history=None, education=None, upload_id=None)`. With `upload_id`, the stored parse is the profile (other arguments override). At least one usable signal is required.
- New response: `match_check_id`, the echoed profile, ranked matches (id, name, percentage, band, breakdown, flags), `deleted_matches`. The description (before `Args:`) tells Claude to show the consultant who, the percentage and the reasons for every match (D8b).
- Rewrite the 4 `TestFindDuplicateCandidates` tests in place onto the new shape (listed in the build notes). New: `test_profile_from_upload_id`, `test_requires_a_signal`, `test_deleted_match_flagged`, `test_response_has_reasons`.

#### T42B.4, create-path policy (D9) and `match_check_id` outcomes (D12)
**File:** `src/bullhorn_mcp/server.py`
- `_duplicate_policy(result) -> None | stop_response`: high or guaranteed gives `duplicate_found` (with a pointer to `attach_cv` or `update_record`); uncertain gives `possible_duplicates` with the list; low gives `None`. Every stop carries `match_check_id` and the reasons.
- `create_candidate`, `create_candidate_from_cv` run the check (on the corrected profile, P5) unless `force=True`, apply the policy, and log `created_new` or `created_with_force`. All three write tools accept `match_check_id` (from an earlier `find_duplicate_candidates` or `parse_cv`); `attach_cv` logs `attached_to: <candidate_id>` under it.
- **Tests:** `test_high_band_stops`, `test_guaranteed_identifier_stops`, `test_uncertain_stops_and_lists`, `test_low_band_writes`, `test_force_overrides_and_logs_created_with_force`, `test_attach_cv_logs_outcome_under_given_id`, `test_create_logs_created_new`, `test_stop_response_has_reasons`, for each of `create_candidate` and `create_candidate_from_cv` where the behaviour differs.

#### T42B.5, match log
**File:** new `src/bullhorn_mcp/match_log.py` (LF)
- `log_check(...)` and `log_outcome(match_check_id, outcome, candidate_id)` append JSON Lines under a lock (P10). Each check line holds the request id, timestamp, caller (CorporateUser id when resolved, otherwise the hashed `sub`), config version, the signals used with normalised identifiers hashed (P11), candidate ids, points and bands. **No CV contents, no names in clear** (D6).
- **Unit tests** (`tests/test_match_log.py`, new, LF, `tmp_path`): `test_check_line_has_no_cv_contents`, `test_identifiers_hashed`, `test_outcome_appended_under_same_id`, `test_daily_file_name`, `test_files_older_than_30_days_deleted`, `test_log_failure_does_not_raise`, `test_dir_from_env`.

#### T42B.6, calibration (D10)
- `scripts/calibrate_match.py` (read-only): prints only aggregate totals (N; holder counts for the generic mailbox prefixes and `@thepanel.com`; surname and employer totals for a short list of common Irish surnames and generic employer words). It prints no records. Run it in the build and record the totals here; set the u values in `match_config.json` from them (still version `"1"`, since nothing has shipped yet).
- **No tests** (a script, like `scripts/meta_dump.py`). Reviewed.

#### T42B.7, docs and config
- README: candidate duplicate check (signals, bands, what stops a create, `match_check_id`, the log and its retention).
- `.env.example` (CRLF): `BULLHORN_MATCH_LOG_DIR`. The `bullhorn-mcp-config-and-flags` skill env table (gitignored).
- NFR-8: measure the description delta.

#### T42B.8, deploy and live acceptance (carried over from T40.8 / T40B.4; owner deploys)
- The owner deploys v0.0.56 (Sprints 41, 42 and 42B together).
- Re-run T40.8 parts 2 to 4 as written in the Sprint 40 section on test Candidate 173063 and one new test Candidate. Also confirm skills: `skillSet` holds the free-text names, and `primarySkills` holds the linked ids, read back by association.
- CR44 live acceptance, **dry-run only, no writes**: `find_duplicate_candidates` on real CVs, including the 90308 pattern (expected high, with reasons). Results are summarised here by band and count only, never with names.
- Record the new test Candidate id in the approved live test records. Then remind the owner to start CR45 (generic upload).

### Verification

- [x] `.venv/bin/pytest` green (1,280 passed). Rewritten tests listed in the build notes.
- [x] `grep -n "_check_candidate_duplicates\|score_contact_match" src/bullhorn_mcp/server.py` shows no candidate use (only the import and the two contact paths).
- [ ] Every Lucene value in `duplicate_retrieval.py` passes through an escape helper (reviewer check).
- [x] The log holds no CV text and no clear-text identifiers or names (`tests/test_match_log.py`, plus one real line read from the build's dry run). Employer and school keys are in clear by design (calibration needs them); reviewer to confirm that is acceptable under D6.
- [x] T42B.6 totals recorded; `match_config.json` u values set from them.
- [x] Line endings: new files LF; `.env.example`, `tests/test_server.py`, this file CRLF (CR count equals line count).
- [x] Local commit `feat: CR44 match check wired in ...`. No push. Then `/review`, `PROMPT_iterate.md`, push, tag **v0.0.56**.
- [ ] T42B.8 after the owner's deploy; results recorded; CR43 and CR44 Status set to COMPLETE.

### Expected test count after Sprint 42B

Previous: Sprint 42 actual. Added about 12 (T42B.1) + 3 (T42B.2) + 4 (T42B.3, plus 4 rewritten) + 10 (T42B.4) + 7 (T42B.5), about 36. **To be measured, not predicted.**

**Actual: 1,280 passing, 0 failing** (previous 1,198; added 82: 37 in `tests/test_duplicate_retrieval.py`, 13 in `tests/test_match_log.py`, net +32 in `tests/test_server.py` (29 new methods for T42B.2 to T42B.4 plus the description test; the old `TestFindDuplicateCandidates` class rewritten)).

**After review: 1,294 passing, 0 failing** (+14 across 3 cycles: 12 in cycle 1 fixes, 2 in cycle 2 minor fixes; 3 retrieval tests rewritten in place for the exact surname count).

### Build notes (2026-10-06)

Why these choices were made, for the reviewer and for T42B.8:

- **`match_candidates` lives in `duplicate_retrieval.py`, not `duplicates.py`** (the plan said duplicates.py). It does I/O and logging; keeping it out keeps the scorer pure, as CR44 asks, and avoids a circular import.
- **Retrieval shapes** (every value through `_lucene_phrase` or `_lucene_term`): email `(email:"v" OR email2:"v" OR email3:"v")`, one search per value, up to 3; phone: every `phone_search_variants` value across the 5 phone fields, one search per number, up to 3; LinkedIn `companyURL:"<slug>"` or `companyURL:"name x y z"` for `/pub/`; surname `(lastName:f~1 [OR other apostrophe form]) AND firstName:i*` plus a count-only exact surname search `lastName:<forms>` (no ~1), always run; forename count-only `firstName:<forms>`; employer `(workHistories.companyName:(w1 AND w2) OR workHistories.title:(w1 AND w2))` per employer up to 3, rerun `AND (<surname>)` over 100 keeping the first total. Pool: one `/search` `id:(a OR b ...)`, one `/query` each for work history and education, paged at 500. Deleted lookup: identifier OR clause and exact-name pairs with `isDeleted:1`, `exclude_deleted=False`.
- **Forename count search added after the first build.** Without it the scorer fell back to the config forename u, and with the calibrated u (0.005) every same-name pair with no other evidence came out uncertain, which stops a create. With live-like counts: Aoife Murphy 8% low, John Murphy 2% low, Kevin Cassidy (rare full name, no other evidence) 34% uncertain (P7 intends that).
- **A holder search that returns the profile's own id counts one fewer holder**, so an existing record checked against itself does not trip the "held by more than one" guard.
- **`lookup_hit_cutoff`** is set when the union passes the pool cap and also when any single search's total passed it (its ids were truncated); the narrowed employer rerun is the exception.
- **Owner decision A1 as built:** `force=True` skips the check; with `match_check_id` logs `created_with_force`; a create after a check logs `created_new` under the new id. `attach_cv` logs `attached_to` only when the call wrote something (a field, a child row, a skill or the file), on both the normal and the file-only paths.
- **A failed check never blocks a create** (as before CR44): the create goes ahead with the warning "Duplicate check could not run: ..." and `duplicate_check` null. `_run_match_check` catches only AuthenticationError, BullhornAPIError and httpx.HTTPError (narrowed at review cycle 1, M2), so a retrieval bug surfaces instead of disabling the check.
- **`_match_caller`** resolves the CorporateUser id (cached per Entra sub after the first call), else the hashed sub, else null. `create_candidate`'s owner auto-stamp test now asserts `resolve_caller` was called rather than called once.
- **`create_candidate` has no `duplicate_check` key on success** (only the CV create path has one, per A2).
- **Calibration (T42B.6, live, read-only, 77 calls, 2026-10-06), aggregates only:** N 73,862 live (105,253 including deleted). Role mailbox holders (`email:<prefix>@*`): info 34, mail 14, hello 9, contact 8, cv 4, office 2, jobs 1, the rest 0. No working search counts `@thepanel.com` holders (leading wildcards 400; the domain phrase gives 0), so the internal guard relies on `internal_domains` plus `generic_min_holders`. Surnames (exact share of N): murphy 0.93%, kelly 0.81%, byrne 0.74%, ryan 0.66%, o'brien 0.63% (unquoted `obrien` 1), walsh 0.58%, o'sullivan 0.44%, doyle 0.46%, mccarthy 0.32%, smith 0.31%, cassidy 0.09%; sum of squares over these 3.9e-4. Forenames: john 1.64%, michael 1.19%, sean 0.66%, patrick 0.66%, sarah 0.60%, mary 0.40%, ciara 0.38%, aoife 0.37%; sum of squares 5.8e-4. Employers (nested companyName): ireland 16,961, bank 12,790, group 9,955, services 9,823, bank of ireland 4,632, aib 2,878, capital 2,533, kpmg 2,362, deloitte 1,738.
- **Config set from those totals (version stays "1", nothing has shipped):** `forename.exact.u` 0.015 to 0.005; `employer.default_u` 0.001 to 0.005; `identifier_guard.generic_min_holders` 25 to 30; `population.fallback_n` 73,815 to 74,000; `surname.exact.u` kept at 0.001. Scale check (critique 11) still holds: shared name, employer and school gives 99.89% high; name only stays below high. A common name with a very common employer (John Murphy plus KPMG plus school) is 89.98% uncertain, which is intended.
- **Live dry run (read-only, 2026-10-06):** the profile of the 2026-09 Cassidy duplicate, with no email or phone and its id removed, returned 2 high matches (99.99%, including 90308) with name, three employers and school as reasons, `multiple_strong_matches`, and the soft-deleted 172742 in `deleted_matches`. 2.8 seconds end to end. Multi-word surnames as escaped fuzzy terms work live (`lastName:van\ der\ berg~1` 3 hits).
- **NFR-8:** static descriptions (text before `Args:`) grew by 1,001 characters in total (14,049 to 15,050, about 250 tokens): `find_duplicate_candidates` 83 to 610, `create_candidate` 292 to 520, `parse_cv` and `parse_cv_text` +78 each, `create_candidate_from_cv` +90. Parameter schemas grew by the new arguments.
- **Rewritten `test_server.py` tests (A3):** `TestCreateCandidate::test_create_candidate_dup_found_no_force`, `test_create_candidate_owner_auto_stamp`; the whole `TestFindDuplicateCandidates` class (`test_find_dup_candidates_email_exact_match`, `_name_fuzzy_match`, `_no_match`, `_api_error`, `test_tool_and_create_path_agree_on_same_fixture`, `test_check_wrapper_swallows_search_error` now `test_run_match_check_swallows_errors`); `TestParseCv::test_parse_cv_dup_found_in_preview`, `test_parse_cv_stores_parse_and_omits_description`; `TestParseCvText::test_parse_cv_text_returns_view`; `TestCreateCandidateFromCv::test_create_from_cv_duplicate_found`, `test_create_releases_claim_on_duplicate`, `test_create_duplicate_found_keeps_upload`, `test_create_dup_check_uses_corrected_names`, `test_create_reports_everything_written`. A module-level autouse `match_stub` fixture stubs `server.match_candidates` and `match_log.log_outcome` for the file.
- **Searches run in parallel**, so request order is not fixed; retrieval tests compare sorted query lists.
- **Open concerns for review:** (1) P11, hashed phones can be brute-forced; (2) employer and school keys in clear in the log next to candidate ids; (3) the employer search ORs `title`, so a title hit adds to employer commonness, slightly weakening employer weight for words common in titles.

### Sprint 42B review cycle findings

- **Cycle 1 (review of `e45b789`, fixes in `0492c1a`):** owner asked for minors fixed too.
  - **M1:** exact-surname commonness was taken from the fuzzy `lastName:x~1` total. Live check 2026-10-06 (read-only): Lee 74 exact vs 124 fuzzy, Ng 7 vs 16, O'Brien 466 vs 505, Murphy 686 vs 688; the unquoted exact OR-of-forms query matches the quoted calibration totals. Fixed: a separate count-only exact surname search (`_surname_count_query`), always run; the fuzzy search still feeds the pool and the employer rerun.
  - **M2:** `_run_match_check` caught every Exception, so a retrieval or scoring bug silently turned duplicate protection off on every create and parse. Fixed: it catches only `AuthenticationError`, `BullhornAPIError` and `httpx.HTTPError`; a test proves a `KeyError` surfaces.
  - **M3:** outcome logging on the file-only attach path (`_attach_created_cv_file`) and the nothing-written branch had no tests. Added three.
  - Minors fixed at the owner's request:
  - **m1:** `retrieval.employer_rerun_over` (200) sat above `pool_cap` (100). Lowered to 100; the config validator now rejects `employer_rerun_over` > `pool_cap`.
  - **m2:** the text-CV stop hint named `attach_cv`, which needs an upload. It now names `update_record`.
  - **m3:** stale `match_config` `_comment`.
  - **m4:** parallel 401s each triggered a full login. `BullhornClient` now serialises the 401 refresh with a lock and skips it if another call already replaced the token.
  - **m5:** retrieval reached into client internals. New public `BullhornClient.prepare_for_parallel(entity)`.
  - **m6:** two `find_duplicate_candidates` tests only tested the stub. They now run the real match check behind the tool.
  - **m7:** the stop hint named only the top id when several were listed.
- **Cycle 2 (review of `0492c1a`):** no CRITICAL, no MODERATE. Minors fixed in `f1179c4`: a narrowed employer rerun that itself exceeded the cap was cut without the cutoff flag; `find_duplicate_candidates` did not handle httpx network errors like the create paths; the real-check test helper left the module-level N cache filled.
- **Cycle 3 (review of `f1179c4`):** clean.
- **Learnings:** (1) a count used as an exact-agreement u must come from an exact search. Calibration measured exact and fuzzy separately; the runtime must use the same basis as the calibration. (2) Two config values that interact (a rerun threshold and a cap) need a cross-field check in the validator, not only per-value checks. (3) A broad `except Exception` around a protective check turns a bug into silently disabled protection. Catch the API and network errors only. (4) Parallel fan-out on one client needs the 401 refresh serialised; the up-front session read only covers expiry, not server-side invalidation.

## Sprint 42C: CR47 list_tearsheets via /query (patch sprint) - COMPLETE, tagged v0.0.57, deployed

**Change request:** CR47.md (APPROVED 2026-10-30)
**PRD requirement:** FR-21 Amendment (CR47)
**User stories:** US-40
**Dependency:** none. Ships ahead of CR46 (Sprint 43 moves to v0.0.58) and CR45 (v0.0.59), owner decision 2026-10-30.
**Risk:** low. One tool, no client change. The tool's interface changes (`query` removed), which agents pick up from the refreshed tool list.

### Problem

`list_tearsheets` has failed on every call since CR32 (v0.0.44) with `400 Unknown search entity Tearsheet.`: Tearsheet is not a `/search` entity on this tenant. The CR32 tests mocked `search_with_meta` and never met the live endpoint. The other four tearsheet tools use `/entity` and association endpoints and work.

### Current state (code search, 2026-10-30)

- `server.py` `list_tearsheets` calls `client.search_with_meta(entity="Tearsheet", query=query or "", ..., sort="-dateAdded")`.
- `client.query_with_meta` exists and already applies the metadata-driven isDeleted gate; `query_entities` uses it.
- `tests/test_server.py` `TestTearsheetTools`: `test_list_tearsheets_default`, `test_list_tearsheets_with_query`, `test_list_tearsheets_pagination`, `test_tearsheet_tool_api_error` all assert on `search_with_meta`.

### Tasks

#### T42C.1 Live read-only verification (DONE 2026-10-30)
Recorded in CR47.md "T47.1 live results": `/search` 400 reproduced; `/query/Tearsheet` with `id>0` and `-dateAdded` returns 1319, 1318, 1317; `name LIKE` is case-insensitive and returns 1317 and 709; paging disjoint; Tearsheet has `isDeleted`; `/query` returns `total: null` (envelope falls back to the full-page rule, as for `query_entities`).

#### T42C.2 Rewrite `list_tearsheets` (src/bullhorn_mcp/server.py) (DONE 2026-10-30)
New signature `(name, owner_id, where, limit, start, fields)`. Build clauses `name LIKE '%<name>%'`, `owner.id=<owner_id>`, `(<where>)`, joined with ` AND `; `id>0` when none. Call `client.query_with_meta(entity="Tearsheet", where=..., fields=fields, count=limit, start=start, order_by="-dateAdded")` and wrap in `_paginate_envelope`. Reject a `name` containing `'` with `invalid_name` before any client call. Docstring guidance before `Args:` (FastMCP drops later sections).

Tests (TestTearsheetTools): rewrite `test_list_tearsheets_default`, `test_list_tearsheets_with_name` (replaces `_with_query`), `test_list_tearsheets_pagination`, `test_tearsheet_tool_api_error`; add `test_list_tearsheets_owner_id`, `test_list_tearsheets_raw_where`, `test_list_tearsheets_filters_combined`, `test_list_tearsheets_name_with_quote_rejected`, `test_list_tearsheets_fields_forwarded`.

#### T42C.3 Live check of the built tool (read-only) (DONE 2026-10-30)
Call `server.list_tearsheets` directly against the tenant: no filter, `name="beaus test"`, `owner_id=142235`, page 2. Result: no filter 1319, 1318, 1317 (has_more, next_start 3); page 2 (start=3) 1316, 1315, 1314; `name="beaus test"` 7 rows incl. 1317 and 709, has_more false; `owner_id=142235` 1319, 1317, 1311; `name="O'x"` gives `invalid_name`. `pagination.total` is null (from /query).

#### T42C.4 Deploy and one live MCP call (owner approval required)
After the review cycle and tag: owner approves deploy and restart of `bullhorn-mcp.service`; then one `list_tearsheets` call through the live MCP.

### Verification
- [x] Full suite green (1,299)
- [x] T42C.3 live results match T42C.1
- [x] Review cycle clean (2 cycles); tagged v0.0.57 (2026-11-11), 1,306 tests
- [x] T42C.4 deployed 2026-11-11 (box at ce50682); live `list_tearsheets` via MCP returned tearsheets newest first, `total: null`, `has_more: true`

### Expected test count after Sprint 42C
Previous: 1,294. Added 5 (4 rewritten in place). Expected 1,299. **Actual after build: 1,299 passing, 0 failing. After review fixes: 1,306 passing, 0 failing** (7 tests added in `1e97acf`).

### Sprint 42C review cycle findings

- **Step 0 owner decisions:** fix all minors (including in later cycles); no findings dismissed.
- **Cycle 1 (Fable, review of `b89d0ea`, fixes in `1e97acf`):** 0 CRITICAL, 1 MODERATE, 6 MINOR.
  - **M1:** `limit` below 1 now returns `invalid_limit`; `limit` above 500 is capped at 500 so `has_more` is judged against the real page size (`/query` returns `total: null`, so `_paginate_envelope` compares rows to `count`).
  - **m1:** `[`, `%` and `_` in `name` are bracket-escaped (`[[]`, `[%]`, `[_]`).
  - **m2:** a whitespace-only `where` is ignored.
  - **m3, m4:** tests for an OR `where` combined with filters, and for the short last page.
  - **m5:** CR47.md `total` wording corrected.
  - **m6:** PRD Tearsheet isDeleted risk row marked resolved.
- **Cycle 2 (Opus, review of `1e97acf`):** clean.
- **Learnings:** (1) Bullhorn `/query` rejects `LIKE ... ESCAPE` (400 "mismatched input 'ESCAPE'"); SQL Server style bracket escaping works (`name LIKE '%[_]%'` matched exactly the 2 of 920 tearsheets with an underscore, case-insensitive). `[[]` and `[%]` are unverified live (no names contain them). (2) `query_entities` on `/query` has the same over-500 truncation with `total` null; not changed, out of scope. (3) Any list tool backed by `/query` needs `limit` clamped or validated because `total` is null.

**Next:** CR46 (Sprint 43, v0.0.58, planned below), then CR45 (v0.0.59).

## Sprint 43: CR46 v0.0.56 acceptance-test fixes (CV write path, match log, upload box) - COMPLETE, tagged v0.0.58, deployed, T43.15 passed (2026-11-13)

**Change request:** CR46.md (APPROVED 2026-10-06; B1 refinement and B8 added at the 2026-11-11 replan, owner-approved); CR48.md (APPROVED 2026-11-13, T43.16)
**PRD requirement:** FR-15 Amendment 2 (including the CR46 `Original CV` bullet), FR-15 Amendment (upload box), FR-23
**User stories:** US-49 (upload box), US-50 and US-51 (write report matches the record, additions vs confirmed overwrites), US-52 (outcome logged under its `match_check_id`)
**Dependency:** Sprint 42C complete (v0.0.57, 1,306 tests). Carries over the unfinished Sprint 42B T42B.8 (deploy and live acceptance): v0.0.56 was deployed 2026-10-06 and its acceptance test failed on the CV write path, which is this CR. The retest (T43.15) replaces T42B.8.
**Risk:** High. It changes all three CV write paths, the file attach call, the duplicate responses and the upload box, and it is the first release in which `attach_cv` can get past its first read on a live record (so B8 must ship with B1). CR45 (Sprint 44, v0.0.59) builds on what this sprint ships and waits for its retest.

### Current state (verified by code search and read-only live checks, 2026-11-11)

Nothing in CR46 is implemented. Evidence:
- `client.attach_file` (`client.py:274`) still takes `file_type` and sends `fileType`; no `type` parameter. All three call sites pass `file_type="CV"` and no `external_id`: `server.py:3402` (`_create_candidate_from_cv`), `:3644` (`_attach_cv`), `:3713` (`_attach_created_cv_file`, the file-only path).
- `DEFAULT_FIELDS` (`client.py:27`) has no `CandidateWorkHistory` or `CandidateEducation`, so `client.create()`'s read-back asks for `fields=*` (B3).
- `_attach_cv` (`server.py:3511`) builds `proposed_fields` from every scalar parse key and GETs them; no `_writable_candidate_fields` exists. `metadata.get_fields` (`metadata.py:53`) keeps only `name, label, type, required, options`, not `readOnly` or `dataSpecialization`.
- `_skill_set_names` / `_merge_skill_set` (`server.py:2656-2668`) handle only a string `skillSet` (B8).
- `create_candidate` (`server.py:2213`) returns no `duplicate_check`, and logs `created_new` only under the fresh id; `_create_candidate_from_cv` the same (`:3382-3384`) (B4, B5).
- `duplicates.py:799` and `:915` have no singular form; `duplicates.py:1028` puts `points` in every match and each breakdown entry carries `points` (`:697`); no response strips them (`server.py` passes match results through). The match log (`match_log.py:121-125`) reads `points`, so stripping must happen after logging, at the response boundary.
- No `placeholder_employers` in `match_config.json` (version `"1"`) or `duplicates.py`. Retrieval takes `profile.to_echo(config)["employers"][:max_employers]` (`duplicate_retrieval.py:276`), so placeholders must be removed in the profile's employer list before that cap. `tests/fixtures/match_cases.json` has a `"Freelance"` employer case whose expectation changes.
- `upload_box.html:114-121` sends `ui/initialize` with `clientInfo` and `capabilities` (not `appInfo`) and swallows a rejection; `:157-160` sends `ui/message` `content` as a single object. `show_cv_upload_box` (`server.py:3065`) returns no `_meta.ui.resourceUri` and no `expires_in_seconds`.
- `tests/fixtures/cv_parse_sample.json` (tracked) holds the real T43.2 parse; its `candidate` keys are `address, description, editHistoryValue, email, firstName, lastName, mobile, name, occupation, onboardingReceivedSent`.
- No TODO, FIXME, skip or xfail in `src/` or `tests/`. Suite: **1,306 passed**.

**Read-only live checks at replan (2026-11-11, Candidate 173063):**
- The reads `attach_cv` makes after its first GET all succeed: the Candidate GET with `_ATTACH_BASE_FIELDS` plus the fixture's scalar keys minus `editHistoryValue` (so `onboardingReceivedSent` is fetchable), the `CandidateWorkHistory` and `CandidateEducation` queries with `_WORK_HISTORY_KEYS` / `_EDUCATION_KEYS`, the `primarySkills` association, and both child queries with the planned `DEFAULT_FIELDS` lists. So `editHistoryValue` is the only 400 on that path. Note: those two child queries swallow every exception (`existing_wh = []`), which would turn a read failure into duplicate child writes; recorded for the reviewer, not changed (not in CR46).
- `/meta/Candidate` (`meta=full`): 229 of 276 fields are `readOnly`, including `skillSet`, `middleName`, `gender`, `nickName`, `dateOfBirth`, `dateAvailable`; 62 are `readOnly` with `dataSpecialization == "SYSTEM"` (`name`, `dateAdded`, `onboardingReceivedSent`, `category`, ...). `editHistoryValue` is absent. Intersection of the 62 with everything the MCP or tenant config injects: `name` only, computed with the **local `.env`** (no `BULLHORN_CANDIDATE_DEFAULTS` set there; the box's values were not checked). Low risk: the filter runs before defaults are injected. Hence the B1 refinement.
- `GET /entity/CandidateWorkHistory/{id}` and `GET /entity/CandidateEducation/{id}` on 173063's rows with the planned `DEFAULT_FIELDS` lists return exactly those fields (the B3 read-back path).
- `skillSet` comes back from GET and `/search` as a JSON list on every filled record sampled (469 added since 2026-10-06, 300 from early 2025). Hence B8.

### Decisions and assumptions

- CR46 owner answers Q1 to Q6, D1 to D4, the B1 refinement and B8 (all in CR46.md).
- **P1 (planning choice).** B1 filter: drop keys not in `/meta/Candidate`, and keys that are `readOnly` with `dataSpecialization == "SYSTEM"`. It runs on the parse's `candidate` block and on `fields_override` (after label resolution) only, before tenant defaults, `source`, `owner`, the skills merge and the computed `name` are added. If `/meta` can't be read, it drops `editHistoryValue` and `onboardingReceivedSent` by name and passes the rest. Dropped parse keys are silent; a dropped `fields_override` key is a warning. `create_candidate` and `update_record` are not filtered (accepted gap).
- **P2 (reverses a recorded Sprint 42B build note).** 42B said "`create_candidate` has no `duplicate_check` key on success". B5 adds it on every create (null with `force=True`), matching the CV path. Reviewers should not flag this as a contract change.
- **P3.** D1 uses the T43.2-amended rule: the "current" work history entry is the one with the latest `startDate`, ignoring `endDate` (the parser sets `endDate` to the parse date on ongoing roles). Its `companyName` is proposed only when filled. Claude's corrected `work_history` wins over the parse.
- **P4.** Q4: one helper strips `points` (the total and each breakdown entry's) at every response boundary, after `match_candidates` has logged: `find_duplicate_candidates`, `parse_cv`, `parse_cv_text`, both create stops (`_duplicate_policy`), and `duplicate_check` on both create successes. Sorting stays on points inside `duplicates.py`.
- **P5.** Q5 bumps `match_config.json` `version` to `"2"`; the validator accepts `placeholder_employers` (a list of strings) and rejects anything else. Tests that pin version `"1"` are updated.
- **P6.** B6: the build re-reads the current MCP Apps spec types (`ext-apps` `spec.types.ts`) for the `ui/initialize` and `ui/message` shapes rather than pinning CR46's 2026-10-07 reading. The "never blank" fallback is its own tested behaviour.
- **P7.** One sprint (owner's single v0.0.58 release). Task order is the CV write path first, then the match changes, then the upload box, then the end-to-end, live and docs tasks, so a context overrun leaves a clean cut.

### Tasks

#### T43.0 Upload box diagnosis with the owner (DONE 2026-10-07)
Result in CR46.md B6: the host mounts the app on web, Desktop and Cowork; the box is blank because `ui/initialize` sends `clientInfo` instead of `appInfo` and swallows the rejection. Cause 3 (domain hash) ruled out.

#### T43.1 Live attach probes on 173063 (DONE 2026-10-06, owner-approved)
`externalID` missing gives 500 DUPLICATE_VALUE; `externalID=Portfolio` plus `type=Original CV` as query parameters attaches exactly like a consultant upload; `fileType` is ignored. Files 326613 and 326614 stay as test data.

#### T43.2 Real parse fixture (DONE 2026-10-06, owner-approved)
`tests/fixtures/cv_parse_sample.json` saved from a real parse of `tests/fixtures/sample_cv/cr41_test_candidate.docx` (no `companyName`; work history employer merged into `title`; ongoing `endDate` set to the parse date).

#### T43.3 Writable-field filter, `maxLength`, and the parse's `name` (B1, B9, B7 name item) (DONE 2026-11-13)
**Files:** `src/bullhorn_mcp/metadata.py`, `src/bullhorn_mcp/server.py`
- `get_fields` also keeps `readOnly`, `dataSpecialization` and `maxLength` from `/meta` (B9: without `maxLength`, `_truncate_against_meta` has never clipped in production; only test mocks supply it).
- `_writable_candidate_fields(metadata, fields) -> (kept, dropped)` per P1. `_create_candidate_from_cv` and `_attach_cv` run the parse block through it before anything else, and `fields_override` after label resolution (dropped override keys become a warning). The parse's `name` is removed silently before the filter; a `name` Claude sends gets the reworded warning ("replaced with the name computed from firstName and lastName").
- `written.fields` lists only keys that were sent.
- **Tests** (`tests/test_metadata.py`, `tests/test_server.py`): `test_get_fields_keeps_readonly_and_specialization`, `test_get_fields_keeps_max_length`, `test_truncate_clips_with_real_meta_shape` (metadata built from a raw `/meta` response, not a hand-made projection), `test_writable_fields_drops_unknown_and_system_readonly`, `test_writable_fields_keeps_non_system_readonly` (skillSet, middleName), `test_writable_fields_meta_unavailable_drops_known_parser_keys`, `test_attach_cv_fetch_excludes_non_meta_parse_keys` (respx: the GET `fields` has no `editHistoryValue`), `test_create_from_cv_payload_excludes_readonly_and_unknown` (raw PUT body: no `editHistoryValue`, no `onboardingReceivedSent`, `address` kept), `test_written_fields_match_sent_payload`, `test_override_unknown_field_is_warned`, `test_cv_path_parse_name_not_warned`, `test_claude_name_warning_reworded`.

#### T43.4 Attach the file like a consultant upload (B2, Q1) (DONE 2026-11-13)
**Files:** `src/bullhorn_mcp/client.py`, `src/bullhorn_mcp/server.py`
- `attach_file(entity, entity_id, file_bytes, filename, content_type, external_id=None, type=None)`: sends `externalID` and `type` as query parameters; `fileType` is removed. CR45 reuses it with other `type` values.
- All three CV call sites (`_create_candidate_from_cv`, `_attach_cv`, `_attach_created_cv_file`) pass `external_id="Portfolio"`, `type="Original CV"`.
- **Tests:** `test_attach_file_sends_external_id_and_type` (respx: exact query string, no `fileType`), and one per call site asserting the request, `written.file` and `mark_attached`: `test_create_from_cv_attaches_original_cv`, `test_attach_cv_attaches_original_cv`, `test_attach_created_cv_file_attaches_original_cv`.

#### T43.5 Child rows read back with explicit fields (B3) (DONE 2026-11-13)
**File:** `src/bullhorn_mcp/client.py`
- `DEFAULT_FIELDS` gains `CandidateWorkHistory: id,candidate,companyName,title,startDate,endDate,isLastJob` and `CandidateEducation: id,candidate,school,degree,major,certification,graduationDate,startDate,endDate` (both verified live 2026-10-06 and again 2026-11-11), with a comment marking them load-bearing for the CV write path, as `Note` is.
- **Tests:** `test_default_fields_pin_candidate_children`, `test_create_candidate_children_readback_uses_default_fields` (respx: the GET for the new row carries explicit `fields`, never `*`) and `test_e2e_create_from_cv_real_parse` (`written.work_history` and `written.education` list the rows). Built as these two instead of the one planned `test_write_children_reports_rows_when_readback_uses_default_fields` (review m9).

#### T43.6 skillSet returned as a list (B8) (DONE 2026-11-13)
**File:** `src/bullhorn_mcp/server.py`
- `_skill_set_names` and `_merge_skill_set` accept a list or a comma-separated string; a list `skillSet` in `fields` / `fields_override` is joined with `, ` before any write.
- **Tests:** `test_skill_set_names_accepts_list`, `test_merge_skill_set_list_existing_keeps_names`, `test_attach_cv_keeps_existing_list_skillset` (existing `skillSet` returned as a list: the update carries old and new names, `written.skill_set` lists only the new ones), `test_create_candidate_list_skillset_joined` (with and without `skills`).

#### T43.7 Current company from the CV (D1) (DONE 2026-11-13)
**File:** `src/bullhorn_mcp/server.py`
- When the candidate block has no `companyName`, both CV paths propose the `companyName` of the current work history entry (P3). On `attach_cv`, a different existing `companyName` goes into `pending_overwrites` like `occupation` and is written on `confirm=True`. On create it also satisfies the tenant's required `companyName`.
- **Tests:** `test_attach_cv_company_change_is_pending_overwrite`, `test_attach_cv_company_from_current_work_history`, `test_current_entry_is_latest_start_date_ignoring_end_date`, `test_no_company_proposed_when_current_entry_has_none`, `test_create_from_cv_company_from_corrected_work_history`.

#### T43.8 Outcomes under the passed id; `duplicate_check` on every create (B4, B5, Q3) (DONE 2026-11-13)
**File:** `src/bullhorn_mcp/server.py`
- Without `force`, the fresh check still runs; the outcome is logged under the fresh id **and** under a passed `match_check_id` (when different). The response keeps `duplicate_check` (fresh id) and adds `passed_match_check_id` = the passed id (named `match_check_id` until review m7; a stop response's `match_check_id` is the fresh id). With `force=True`, behaviour per 42B A1 (logs `created_with_force` under the passed id).
- `create_candidate` returns `duplicate_check` on every create (null with `force=True`) (P2).
- **Tests:** `test_create_from_cv_logs_outcome_under_passed_id`, `test_create_candidate_logs_outcome_under_passed_id`, the same two `_with_force`, `test_create_candidate_returns_duplicate_check`, `test_create_candidate_force_duplicate_check_null`.

#### T43.9 Percentages only in responses (Q4) (DONE 2026-11-13)
**Files:** `src/bullhorn_mcp/server.py` (and `duplicates.py` if the helper sits there)
- One `_public_match_result` helper per P4, applied at every listed response site. The log keeps all points.
- **Tests:** `test_find_duplicates_response_has_no_points`, `test_parse_cv_duplicate_check_has_no_points`, `test_stop_response_has_no_points`, `test_create_success_duplicate_check_has_no_points`, `test_match_log_keeps_points`, `test_ranking_unchanged_without_points`.

#### T43.10 Placeholder employers and plurals (Q5, B7) (DONE 2026-11-13)
**Files:** `src/bullhorn_mcp/duplicates.py`, `src/bullhorn_mcp/match_config.json`, `tests/fixtures/match_cases.json`
- `placeholder_employers` in the config (the Q5 list: career break, self employed, self-employed, freelance, freelancer, contract, contractor, various, unemployed, sabbatical, travelling, maternity leave, n/a, confidential), matched after `normalize_employer`. Placeholders are removed from the profile's employer list before the `max_employers` cap (so retrieval never searches them) and are never scored as a shared employer. Records keep them as parsed. `version` becomes `"2"`, validator per P5.
- Singular reasons when the count is 1 ("shared by 1 candidate", "1 candidate lists this employer").
- **Tests** (`tests/test_duplicates.py`, `tests/test_duplicate_retrieval.py`): `test_placeholder_employer_not_scored`, `test_placeholder_employer_not_searched`, `test_placeholder_removed_before_employer_cap`, `test_placeholder_matched_after_normalisation`, `test_config_rejects_bad_placeholder_list`, `test_surname_reason_singular`, `test_employer_reason_singular`; the `Freelance` case in `match_cases.json` updated; version-pinning tests updated.

#### T43.11 Upload box shown and never blank (B6) (DONE 2026-11-13)
**Files:** `src/bullhorn_mcp/upload_box.html`, `src/bullhorn_mcp/server.py`
- Re-read the spec types (P6). `ui/initialize` sends `appInfo`, `appCapabilities` and `protocolVersion`. On an initialize failure the box shows a visible error and still reports a size; it reports a size on load. `ui/message` sends `content` as an array of blocks.
- `show_cv_upload_box` result adds `_meta.ui.resourceUri` and `expires_in_seconds`; `request_cv_upload` adds `expires_in_seconds`; the box's message and `request_cv_upload`'s fallback step say that showing the box replaces the earlier upload URL. `resources/read` of the box URI is logged at INFO.
- How "never blank" is tested: the repo has only pytest (no browser), so these tests are static assertions on `upload_box.html`'s source (the `ui/initialize` params, the rejection handler showing an error and calling `reportSize`, the `ui/message` array). The live retest (T43.15) is the real proof.
- **Tests:** `test_upload_box_initialize_uses_app_info`, `test_upload_box_message_content_is_array`, `test_upload_box_init_failure_shows_error_and_size`, `test_show_upload_box_result_has_resource_uri`, `test_upload_responses_have_expires_in_seconds`, `test_upload_box_resource_read_logged`.

#### T43.12 End-to-end at the HTTP boundary (DONE 2026-11-13)
**File:** `tests/test_server.py` (or a new `tests/test_cv_write_e2e.py`, LF)
- With respx and `cv_parse_sample.json` (names and contacts already the test persons'): `create_candidate_from_cv` and `attach_cv` end to end, asserting the GET `fields`, the Candidate PUT body, the child create bodies and their read-back `fields`, the skills writes, the file query string, `written` matching what was sent, and the outcome log lines. Plus the prior-sprint E2E: the full suite stays green (1,306 baseline).
- **Tests:** `test_e2e_create_from_cv_real_parse`, `test_e2e_attach_cv_real_parse_additions_then_overwrite_choice` (renamed from `..._additions_then_confirm` by CR48), `test_e2e_attach_cv_file_only_path`.

#### T43.13 Build-time live write check (owner approval required) (DONE 2026-11-13)
- After the suite is green and before the commit, with the owner's approval: first seed `skillSet` on test Candidate 173063 (it is null today, so a B8 check without seeding proves nothing) with two names, then `attach_cv` on 173063 with a small test CV upload and `skills` holding one of the seeded names and one new name (direct server call, as T41.7). Read back: no 400; the file attached with `type=Original CV`; `skillSet` holds both seeded names plus the new one, once each (this also proves a `skillSet` write replaces rather than appends, which B8 assumes); child rows reported as written match `/query`. Results recorded here. Skipped if the owner declines; then T43.15 is the first live proof.

#### T43.14 Docs (DONE 2026-11-13)
- `COWORK_TEST_v0.0.56.md` becomes `COWORK_TEST_v0.0.58.md`: 1.3 per B6; 3.2 expects `type=Original CV` (not "type CV"); the Part 4 `attach_cv` on the existing Person A (who has skills from 3.1) passes one existing and one new skill and checks the read-back keeps all of them (B8); 3.3 expectation corrected (B7); 4.2 expects occupation and companyName (D1); 7.1 passes 90308's work history and education and reports the band (D4); match responses show percentages, not points.
- README (CV attach label, percentages only, placeholder employers), the tool descriptions touched (text before `Args:` only, FastMCP drops the rest), NFR-8: measure the description delta.
- CR46.md Status at the post-tag doc sync.

#### T43.15 Deploy and full retest (owner; replaces T42B.8)
- Owner deploys v0.0.58; before the retest soft-deletes 173152 and 173153 so Person A and B are new again.
- Run `COWORK_TEST_v0.0.58.md`: every step PASS; the CV file attached on create and on `attach_cv` with `type=Original CV`; `get_cv_upload` shows `attached`; each write report matches a read-back (including skills as a list and primarySkills by association); the match log shows each outcome under the passed id (checked on the server).
- Upload box retest with the owner in Cowork (and Desktop/web): the box appears and a dropped file shows `received`. If still blank, Desktop Developer Mode DevTools next.
- Upload box points the suite cannot check (Sprint 43 review m6, closed only here): (1) the box shows the filename hint, which proves it read its ticket from the text block now that `show_cv_upload_box` returns a `ToolResult` with no output schema or `structuredContent` (`readTicket` falls back to the text block by design); (2) the host accepts or harmlessly ignores the `ui/notifications/size-changed` sent before `ui/initialize` completes, and the frame is not zero height; (3) the CR46 B6 root cause (handshake params) is confirmed by the box connecting. If (2) fails, move the first `reportSize()` after the handshake and keep the one in the rejection handler.
- Carried from T42B.8: record any new test Candidate id in the approved live test records; CR43, CR44 and CR46 Status set to COMPLETE; then remind the owner to start CR45 (apply its PRD amendment, replan Sprint 44).

- **T43.15 results (2026-11-13, v0.0.58 deployed):** all steps PASS. **1.3** failed in the first run (the upload box did not render in Cowork; the tool returned success and the old URL was correctly closed) but **passed on re-check the same day**: the box rendered on claude.ai web (driven by Claude in Chrome) and the owner confirmed it renders in Cowork in the Desktop app and that a dropped file showed `Received`; the first-run failure was a one-off in that session and **8.2 PASS** (owner checked the server match log 2026-11-13: every passed and fresh id has its `created_new` / `attached_to` outcome under the right candidate; log at /var/lib/bullhorn-mcp/.local/state/bullhorn-mcp/match-log). Test records: Person A 173779, Person B 173780 (both soft-deleted after the run so the test can be reused); 6.1 additions on 173063 removed (work history 477427/477428 and education 179843/179844 soft-deleted, file 327602 deleted, skillSet back to Excel, IFRS, Power BI, primary skill 1000647 unlinked). Person A scored 99.99% high against 173063 only because 6.1 wrote Person A's career onto 173063 (two rare employers with overlapping dates); not a scoring fault. Small findings F1 to F5 and the 4 cycle 5 review minors (F6 to F9) were rolled into CR45 by the owner. Upload box narrowed 2026-11-13: on claude.ai web (Chrome, driven by Claude in Chrome) `show_cv_upload_box` renders the box with the ticket's filename hint ("For test.pdf (.pdf, up to 10 MB)"), so the CR46 B6 handshake fix works and the ticket is read; the failure is specific to Cowork. Next: find out whether Cowork renders MCP Apps at all. **T43.15 CLOSED 2026-11-13.** CR43, CR44, CR46 and CR48 set to COMPLETE. The journal check for the box's resource read was inconclusive: INFO lines never reach the journal (CR45 F10).

#### T43.16 Consultant chooses each overwrite on attach_cv (CR48, added 2026-11-13, owner-approved) (DONE 2026-11-13)
**Files:** `src/bullhorn_mcp/server.py`, tests, `COWORK_TEST_v0.0.58.md`, `README.md`; `PRD.md` amended (FR-15 Amendment 2 bullet 4, US-50 acceptance).
- Why: `confirm=True` wrote every pending overwrite, so a consultant who wanted some changes and not others could not be served. The choice happens in the chat; the code now writes only fields the caller names, so a field the consultant did not approve cannot be written by accident.
- `attach_cv`'s `confirm` is replaced by `overwrite: list | None` (CR48 D1 (a)): omitted writes no overwrites (additions as before); a list of names or labels writes only those pending overwrites and returns the rest under `kept`; `["all"]` is the automation path; a name that is not pending is warned. Tool text and hint ask Claude to show each overwrite (current vs proposed) and get accept or reject per field.
- Additions stay automatic (owner confirmed 2026-11-13).
- Deploy step (CR48 Q2): the owner searches Cowork skills and saved prompts for `confirm=True` on `attach_cv`; none in this repo.
- **Tests:** `TestOverwriteChoice` in `tests/test_server_cr46.py` (8 tests per CR48), rewritten `confirm` tests, E2E second call with `overwrite=["occupation"]`.
- **Built:** overwrite names resolve like `fields_to_update` (label or API name) before any write; `kept` entries carry `field` and the current value (description: `current_length`), not the proposed one (already shown in `pending_overwrites`). `cv_attach_retry` never passed `confirm`. NFR-8: `attach_cv` description 3,134 chars (~783 tokens); total 71,792 chars (~17,948 tokens), +114 chars over the CR46 build. Suite 1,383 (1,375 + 8).

### Verification

- [x] `.venv/bin/pytest` green; measured count recorded below (1,375).
- [x] `grep -n "fileType" src/bullhorn_mcp/client.py src/bullhorn_mcp/server.py` shows no attach use. Done 2026-11-13: only two explanatory comments mention it.
- [x] No response path returns `points` (reviewer check of every site in P4); the match log still has them. Verified at the 2026-11-13 replan: every response goes through `_public_check` / `public_match_result`.
- [x] Every Lucene value in `duplicate_retrieval.py` passes through an escape helper (carried open from the Sprint 42B checklist; reviewer check). Verified at the 2026-11-13 replan: all query builders use `_lucene_phrase` / `_lucene_term`.
- [x] Line endings: new test files LF; `tests/test_server.py`, `tests/test_client.py`, `client.py` and this file CRLF; `server.py`, `duplicates.py`, `metadata.py` as they are (check `git show HEAD:<file> | grep -c $'\r'` first).
- [x] T43.13 run (or declined) and recorded. Result in the build notes.
- [x] Local commit `fix: CR46 ...` (5acdf53). No push. Then `PROMPT_iterate.md` (its Step 0 runs the first review), push, tag **v0.0.58**.
- [x] T43.15 after the owner's deploy; results recorded (2026-11-13, passed).

### Expected test count after Sprint 43

Previous: 1,306 (v0.0.57). Planned: about 12 (T43.3) + 4 (T43.4) + 2 (T43.5) + 4 (T43.6) + 5 (T43.7) + 6 (T43.8) + 6 (T43.9) + 7 (T43.10) + 6 (T43.11) + 3 (T43.12), about 53, plus rewritten tests on the old `fileType`, `points` and config-version shapes. **To be measured, not predicted.**

**Actual: 1,375 passing, 0 failing** (1,306 + 69) after the CR46 build; **1,383** after T43.16 / CR48 (+8).

### Build notes (2026-11-13)

Why these choices were made, for the reviewer and for T43.15:

- **How it was built.** Wave 1 ran in parallel (client and metadata; duplicates and config; `upload_box.html`). Then the `server.py` tasks ran one agent at a time, because they share one file. Then the E2E tests. New test files (all LF): `tests/test_server_cr46.py` (CV write path, outcomes, points, upload box result), `tests/test_cv_write_e2e.py` (3 E2E on the real parse fixture), `tests/test_upload_box.py` (static HTML spec checks; they fail against the v0.0.56 HTML).
- **Pre-build checks.** `get_fields` consumers: `descriptions.py` only reads name, label, type, required and options. `get_entity_fields` returned `get_fields` directly, so it now strips `readOnly`, `dataSpecialization` and `maxLength` to keep its output and token cost unchanged. `_truncate_against_meta` goes live for the first time. Live `/meta` (2026-11-13) has `maxLength` on 120 of 276 Candidate fields, all positive ints (`description` and `comments` 2147483647; `occupation`, `companyName`, `email` 100; `firstName`, `lastName`, `mobile` 50), none 0 or null, so nothing is clipped to empty. Live check of `_writable_candidate_fields` on the real parse: keeps address, description, email, firstName, lastName, mobile, occupation; drops name, onboardingReceivedSent, editHistoryValue. All 276 fields are present in `/meta` (`get_meta` asks `fields=*`, `meta=full`). No other `attach_file` callers (`uploads.py`, `bulk.py`, `scripts/` checked).
- **Spec re-read (P6).** ext-apps `src/spec.types.ts` (LATEST_PROTOCOL_VERSION 2026-01-26): `McpUiInitializeRequest` params are `appInfo` (Implementation), `appCapabilities`, `protocolVersion`; `McpUiMessageRequest` content is `ContentBlock[]`; the size notification is `ui/notifications/size-changed`. The box now reports a size on load, sends `appInfo`, shows a visible error and reports a size if initialize is rejected, and sends `ui/message` content as an array.
- **Design points for the reviewer.**
  - (a) The placeholder filter lives in `duplicates._employers()`, the one source for both `to_echo` (retrieval) and scoring. Matching is exact on the `normalize_employer` key, so a real employer that normalises to a placeholder word would also be skipped (edge, not seen). `placeholder_employers` is a required config key.
  - (b) `public_match_result` is a deep copy. `_public_check` is applied after the log at: `_duplicate_policy` stops, `create_candidate` success, `_create_candidate_from_cv` success, `find_duplicate_candidates`, `parse_cv`, `parse_cv_text`.
  - (c) `_log_create_outcome`: `force` logs `created_with_force` under the passed id only (42B A1). Otherwise `created_new` under the fresh id, and also under the passed id when different. If the check could not run, the passed id only. Responses add `passed_match_check_id` (the passed id) when given. `create_candidate` now always returns `duplicate_check` (P2).
  - (d) The name warning was reworded in the shared `_strip_contact_title`, so the new text ("replaced with the name computed from firstName and lastName") also applies to ClientContact and `create_candidate`, not only the CV paths.
  - (e) `show_cv_upload_box` success returns a FastMCP `ToolResult` with meta `{ui: {resourceUri}}`. Its annotation is now `str | ToolResult`, which removed the tool's output schema, so no `structuredContent` is sent. The box reads the JSON text block, which is unchanged. Check at the T43.15 box retest.
  - (f) The current company is proposed before the duplicate check on the create path, so the match profile now sees it.
  - (g) `_current_company_name` ignores entries without a numeric `startDate` (epoch ms, the documented work_history format).
  - (h) NFR-8: tool descriptions measured live with `scripts/measure_descriptions.py`. HEAD 71,619 chars (~17,904 tokens) vs build 71,678 chars (~17,919), +59 chars, all in `show_cv_upload_box`.
- **T43.13 result (owner-approved 2026-11-13, Candidate 173063).** Seeded `skillSet` "Excel, IFRS" (read back as a list `['Excel','IFRS']`). `attach_cv` with `cr41_test_candidate.docx` and skills `["IFRS","Power BI"]`: no 400; file 327585 attached with type `Original CV`, externalID `Portfolio`; `skillSet` read back `['Excel','IFRS','Power BI']` (a `skillSet` write replaces, so B8 is confirmed). `written.skill_set` was `["Power BI"]`, `already_present` IFRS; `written.fields` was empty (the record already held the CV's values); education 2 already present; `description` was listed as a pending overwrite (4557 vs 5028 chars, not confirmed). It also wrote work history row 477375, a duplicate of 473104: see B10. The owner had 477375 soft-deleted (isDeleted true, read back); 173063 is back to rows 473104 and 473105. Files on 173063 now: 326613, 326614, 327585 (test data).
- **B10 (found by T43.13; owner chose a quick fix in this sprint).** `_new_cv_children` matched work history on companyName, title, startDate AND endDate. The parser fills the current role's endDate inconsistently (the parse date in the T43.2 run, null today), so re-attaching the same CV duplicated the current role. Fix: new `_WORK_HISTORY_MATCH_KEYS = (companyName, title, startDate)`; endDate is ignored for matching (same reasoning as P3). Tests: `TestWorkHistoryMatchIgnoresEndDate` (2 tests) in `tests/test_server_cr46.py`. Recorded in CR46.md B10.
- B10 side effect for the reviewer: matching without endDate also treats two rows with the same company and title and no startDate as one role, which endDate used to keep apart. Accepted: a CV listing the same undated role twice is rarer than the parser's endDate drift.
- **Observation, not changed.** The parse's ongoing-role endDate is written as parsed (a parse date or null). Parser quality is a CR46 non-goal; a candidate for a later CR.

### Review cycles (2026-11-13)

Owner Step 0 decision (cycle 1): fix every MINOR, including MINORs raised by later cycles; dismiss nothing.

| Cycle | Reviewer | Commit reviewed | C | M | m | Fixed in |
|---|---|---|---|---|---|---|
| 1 | Fable | 5acdf53 (build) | 0 | 4 | 10 | 58b2e14 |
| 2 | Opus | 58b2e14 | 0 | 1 | 5 | 008a6c8 |
| 3 | Opus | 008a6c8 | 0 | 0 | 4 | 5d70bd6 |
| 4 | Fable | 5d70bd6 | 0 | 0 | 5 | 717da5a |
| 5 | Fable | 717da5a | 0 | 0 | 4 | logged (owner) |

Cycle 5 had no CRITICAL or MODERATE, but under the owner's all-minors decision its 4 MINORs counted as findings to fix, so PROMPT_iterate constraint 4 stopped the loop. The owner then chose to log the 4 cycle 5 minors (not fix them) and push. Pushed and tagged v0.0.58 at 1,417 tests. Logged findings (full text in `reviews/latest.md` for 717da5a), carried to the next CR as warning and docstring wording cleanup (no data effect):

- m1: `_title_dropped_warning` compares the resolved name with the literal `"title"`; an unresolved `Title`, `TITLE` or padded `" title "` comes back in the caller's spelling, so the warning wrongly says it "resolves to Title (the salutation)". The test sends only lower-case `title`.
- m2: "(the salutation)" is attached to any resolved target, so an alias `title` -> `customText5` reads "resolves to customText5 (the salutation)".
- m3: the `attach_cv` `overwrite` Args says "title selects nothing" with no alias exception; the `fields_to_update` Args has no title note at all.
- m4: the new `overwrite` Args sentence was appended to one ~150-character line in a block wrapped at ~80.

Learning: cycles 2 to 5 all chased the same title-vs-namePrefix rule (failure pattern 1) outward from the CV paths to create_candidate, update_record, tenant defaults, attach_cv names and finally warning wording. Each fix was correct but added surface that the next reviewer could nitpick. With an all-minors decision, a rule like this needs one design pass (where it applies, one helper, one message) before the first fix, not one fix per finding.

Other review learnings:

- The CR46 test harness (`_Bullhorn` in tests/test_server_cr46.py) did not answer the child row read-back GET, so every non-E2E work history write silently "failed" and assertions on empty `written.work_history` were vacuous (cycle 1 M2). Harness gaps can make assertions trivially true; each new test was mutation-checked (fix reverted, test must fail).
- `create_candidate`, `update_record`, the CV paths and tenant defaults now all route a Candidate `title` key through `_drop_title_to_salutation` before `resolve_fields`, because `resolve_fields` turns the label "Title" into `namePrefix` before `_strip_contact_title` runs.
- `BullhornClient.attach_file`'s keyword is now `file_type` (the wire query param is still `type`).

Next: owner deploys v0.0.58 and runs T43.15. At deploy, check Cowork skills and prompts for attach_cv confirm=True (now overwrite) and for a top-level match_check_id read after a successful create (now passed_match_check_id, review m7). Fold the 4 cycle 5 minors into the next CR.

### Not planned (recorded)

- Sprint 42C learning: `query_entities` on `/query` truncates over 500 with `total` null. Out of scope; no PRD gap raised.
- `_attach_cv` swallows exceptions on the existing child-row queries (see Current state). Not in CR46; flagged for the reviewer.
- Parser name split ("Alpha" surname, "Crfortythree" middle name): parser quality, CR46 non-goal.

**Next after Sprint 43:** CR45 (Sprint 44, v0.0.59), planned below. Its PRD amendment (FR-24, NFR-9 Amendment, US-53, US-54) was applied to PRD.md on 2026-11-13 (6b13896).

---

## Sprint 44: CR45 generic file upload and `attach_file`, plus Sprint 43 carried fixes F1 to F10 - COMPLETE 2026-11-20, reviewed, tagged v0.0.59

**Change request:** CR45.md (APPROVED 2026-11-11; D1 to D7, replan decisions R1 to R4 2026-11-13), plus the carried fixes F1 to F10 in CR45.md "Carried fixes from Sprint 43"
**PRD requirement:** FR-24, NFR-9 Amendment, FR-15 Amendment (renamed tools, R1), FR-15 Amendment 2 and FR-20 (title warning wording, F6 to F9), FR-23 (match reasons, F1, F3, F4), NFR-6 (F5 acceptance script baseline). F10 (diagnostic logging) has no exact requirement; it is an owner-approved operational fix.
**User stories:** US-53, US-54 (new); US-48, US-49 (renamed tools, F2); US-52 (F1, F3, F4)
**Dependency:** Sprint 43 complete (v0.0.58, 1,417 tests, deployed, T43.15 passed 2026-11-13). Builds on the code CR46 shipped: `client.attach_file(..., external_id, file_type)` already sends `externalID` and `type` (keyword `file_type`, wire param `type`).
**Risk:** Medium-high. D1 renames three tools and changes a parameter (R2) with no aliases, so every Cowork skill and prompt that names `request_cv_upload`, `get_cv_upload`, `show_cv_upload_box` or passes `candidate_id` breaks at deploy. `upload_box.html` changes again, and it only started rendering in Cowork at T43.15. `Proof of ID` and `Visa` files carry personal data.

### Current state (verified by code search and read-only live checks, 2026-11-13)

Nothing in CR45 is implemented. Evidence:
- `uploads.py:50` `ALLOWED_EXTENSIONS` is still the eight CV types; there is no `CV_EXTENSIONS`. `_Upload` (`uploads.py:134`) has `candidate_id`, `attached_candidate_id`, `created_candidate_id`; no `entity`, `entity_id`, `attached_entity`, `attached_entity_id`. Module docstring and errors say "CV" (`:1-10`, `:211-229`).
- `server.py` still defines `request_cv_upload` (`:3003`), `get_cv_upload` (`:3066`), `show_cv_upload_box` (`:3132`); no `attach_file` tool. 42 tools. The FastMCP instructions string (`:298`) says "call request_cv_upload first". `_upload_error` hints (`:2545-2548`) name `request_cv_upload` and "Allowed CV types". `get_cv_upload` returns `candidate_id` only, never `attached_candidate_id` (F2).
- `client.py` has no `/settings` read, no `/entityFiles` read, and `_guess_content_type` (`:194`) covers pdf, doc, docx, html, text, txt only. `attach_file` (`:284`) has no `description`.
- Resource `cv_upload_box` at `_UPLOAD_BOX_URI = "ui://bullhorn/cv-upload-box.html"` (`:2514`). `descriptions.py:95` maps `attach_cv` only.
- Old names also appear in `README.md` (`:77-79`, `:305-323`), `src/bullhorn_mcp/upload_box.html`, `tests/fixtures/sample_cv/README.md`, `tests/test_server.py`, `tests/test_server_cr46.py`, `COWORK_TEST_v0.0.58.md`.
- F1: `duplicates.py:730` builds `f"Different {label}s on file"`. F3: the count clause is at `duplicates.py:933`; `employer_counts` is only filled for employers in `profile.to_echo(...)["employers"]` (`duplicate_retrieval.py:273-277`, `:321`). Cause not yet proven (see T44.11). F4: `_score_education` (`duplicates.py:972`). F6/F7: `_title_dropped_warning` (`server.py:3356-3365`) compares with the literal `"title"` and always appends "(the salutation)". F10: no `logging.basicConfig` or `setLevel` anywhere in `src/`; the only logging setup is the `uvicorn.access` token-redaction filter in `main()` (`server.py:4863-4883`). The INFO line is `server.py:3127`.
- Live (read-only): `/settings/fileTypeList,clientCorporationFileTypeList` returns both lists as JSON arrays (7 and 4 values). `/entityFiles/{entity}/{id}` returns `{"EntityFiles": [...]}` with `isDeleted` per row; 404 on a missing id; 400 on `Lead`; **200 on a soft-deleted Candidate (173779)**. Placement has no `isDeleted`; ClientContact and Opportunity do. ClientContact, Placement and Opportunity FileAttachment `/meta` match Candidate's (`type` String 50, `externalID` 100, `description`).
- No TODO, FIXME, skip or xfail in `src/` or `tests/`.

### Decisions and assumptions

- CR45 D1 to D7 and replan R1 to R4 (CR45.md).
- **P1 (record check).** `client.get` has no isDeleted gate (only `search` / `query` filter), and `/query` is refused for Candidate while Lucene can't look up ClientCorporation by id. So `attach_file` calls `client.get(entity, entity_id, fields="id,isDeleted")` when `client._entity_has_isdeleted(entity)` is true, else `fields="id"` (Placement has no `isDeleted`). A 404 or `isDeleted: true` is `record_not_found`. The `/entityFiles` 404 alone is not used, because a soft-deleted record returns 200. (Verified live 2026-11-13: `GET /entity/Candidate/173779?fields=id,isDeleted` returns `isDeleted: true`.)
- **P2 (same-name warning, D7).** One `GET /entityFiles/{entity}/{id}` before the write. Rows with `isDeleted: true` are ignored. A name match is exact after stripping and ignoring case. The attach goes ahead and the response carries a `warnings` entry naming the existing file id(s). If the read fails, attach anyway with no warning (best effort, logged).
- **P3 (label rule).** `type` is stripped. An empty string is treated as None. It matches the entity's list ignoring case, and the list's own spelling is what gets written. Anything else is `invalid_file_type_label` with the allowed list. If the settings read fails: no label means attach; a label means refuse with a clear `file_types_unavailable` error. Never write an unchecked label (CR45 Design).
- **P4 (settings cache).** `client.get_file_types(entity)` reads `/settings/fileTypeList,clientCorporationFileTypeList` once per client, caches both lists, and caches a failure for nothing (it retries next call). ClientCorporation gets the second list and every other allowed entity the first.
- **P5 (resource URI kept).** `ui://bullhorn/cv-upload-box.html` is not renamed. This is a choice to avoid risk, not a known host requirement: the box only just started rendering in Cowork, and the URI is not user-facing. The resource `name` and `description` and the HTML wording become generic. T44.8 re-checks the box rendering in Cowork and on web.
- **P6 (NFR-8).** `attach_file` is not added to `TOOL_ENTITY_MAP` enrichment (it takes six entities and needs no field list). Tool descriptions are measured before and after with `scripts/measure_descriptions.py` and the delta recorded. Target: under +2,000 chars net for the new tool and the reworded upload tools.
- **P7 (CV tools).** `parse_cv`, `create_candidate_from_cv` (upload mode) and `attach_cv` check `rec["extension"] in CV_EXTENSIONS` right after reading the upload and before any claim or Bullhorn call. A miss is `not_a_cv_file` with a hint naming `attach_file`.
- **P8 (task order, R3).** Build order: T44.2 to T44.7, then T44.14 (CR45 end to end) and T44.15 (docs, README renames), then the F fixes T44.9 to T44.13. Task numbers are not the build order. If the context runs short, unfinished F tasks move to the next sprint and are recorded here; CR45 is never left half built.
- **P9 (title wording, F6 to F9).** One design pass before code (Sprint 43 learning): T44.13 writes the rule and the exact messages into the build notes first, then implements them in one builder used by every branch.

### Tasks

#### T44.1 Live probe (DONE 2026-11-11, owner-approved)
Results in CR45.md Live evidence item 5: JobOrder 51437 (files 327510, 327511) and ClientCorporation 10666 (files 896, 897, 898). `description` is stored; Bullhorn does not check `type` against the picklist; same-name duplicates are allowed.

#### T44.2 `uploads.py`: any file, entity hint, attached entity (D2, A1/R2, F2)
**Files:** `src/bullhorn_mcp/uploads.py`
- `CV_EXTENSIONS` = the current eight. `ALLOWED_EXTENSIONS` = `CV_EXTENSIONS | {png, jpg, jpeg, msg, eml}`.
- `create(owner_sub, filename, entity=None, entity_id=None)` replaces `candidate_id`. `_Upload` gets `entity`, `entity_id`, `attached_entity`, `attached_entity_id`. `created_candidate_id` and `attached_candidate_id` stay for the CV paths (Sprint 41 C1 fix). `mark_attached(upload_id, file_id, entity, entity_id)` sets both the new fields and, when `entity == "Candidate"`, `attached_candidate_id`.
- `get()` returns `entity`, `entity_id`, `attached_entity`, `attached_entity_id` (and keeps the internal candidate keys for the CV paths). `parser_format` is unchanged and only called for CV types.
- Docstring and messages say "file"; the open-upload cap message says "open uploads".
- **Tests** (`tests/test_uploads.py`): `test_allowed_extensions_include_images_and_email`, `test_refused_extensions` (xlsx, csv, pptx, zip, exe, heic), `test_cv_extensions_subset`, `test_entity_hint_echoed_not_enforced`, `test_mark_attached_records_entity`, `test_mark_attached_candidate_also_sets_attached_candidate_id`, `test_cap_message_says_uploads`. Existing tests using `candidate_id=` move to `entity="Candidate", entity_id=`.

#### T44.3 `client.py`: description, file types, entity files, content types
**Files:** `src/bullhorn_mcp/client.py`
- `attach_file(..., description=None)` sends `description` as a query parameter when given. `fileType` is never sent.
- `get_file_types(entity) -> list[str]` per P4. `get_entity_files(entity, entity_id) -> list[dict]` reads `/entityFiles` (`EntityFiles` key), raising the usual not-found error on 404.
- `_guess_content_type` adds rtf, odt, htm, png, jpg/jpeg, msg (`application/vnd.ms-outlook`), eml (`message/rfc822`).
- **Tests** (`tests/test_client.py`, respx, exact request assertions): `test_attach_file_sends_description_query_param`, `test_attach_file_omits_description_when_none`, `test_attach_file_never_sends_filetype`, `test_get_file_types_company_list`, `test_get_file_types_shared_list_for_other_entities`, `test_get_file_types_cached_one_request`, `test_get_file_types_failure_not_cached`, `test_get_entity_files_parses_entityfiles_key`, `test_get_entity_files_404_raises`, `test_guess_content_type_new_extensions`.

#### T44.4 `server.py` renames (D1, R2)
**Files:** `src/bullhorn_mcp/server.py`, `src/bullhorn_mcp/upload_box.html`
- `request_cv_upload` -> `request_file_upload(filename, entity=None, entity_id=None)`. `entity` is validated against the six D3 entities when given, with Lead refused as in T44.5. `get_cv_upload` -> `get_file_upload` (R2 keys). `show_cv_upload_box` -> `show_upload_box`. No aliases.
- Descriptions, `next_steps`, `_upload_error` hints and the instructions string rewritten for any file. `next_steps` say: a CV going on a Candidate goes to `parse_cv` / `create_candidate_from_cv` / `attach_cv`, and anything else goes to `attach_file`.
- `upload_box.html` text says "file"; the file picker's `accept` list already comes from the ticket's `allowed_extensions` (`upload_box.html:103`, set from the ticket's own extension at `server.py:3172`), so no type list changes in the HTML. Resource `name` becomes `upload_box`, but the URI is unchanged (P5).
- **Tests** (`tests/test_server.py`, `tests/test_server_cr46.py`, `tests/test_upload_box.py`): `test_tool_list_has_renamed_upload_tools`, `test_old_upload_tool_names_absent` (tool list, instructions string, every docstring and `next_steps`), `test_request_file_upload_entity_hint`, `test_request_file_upload_rejects_lead_hint`, `test_get_file_upload_reports_attached_entity` (F2), `test_next_steps_point_non_cv_to_attach_file`, `test_upload_box_wording_generic`, `test_upload_box_uri_unchanged`. Existing tests are renamed, not deleted. Tool count 42 -> 43 after T44.5.

#### T44.5 `attach_file` tool (FR-24, D3, D4, D7, P1 to P3)
**Files:** `src/bullhorn_mcp/server.py`
- `attach_file(entity, entity_id, upload_id, type=None, description=None)`. Order: identity -> upload read (owner, status `received`) -> entity check (D3 list; Lead gets `unsupported_entity` with the "Bullhorn does not allow files on leads, use the person's contact or candidate record" message) -> label check (P3) -> record check (P1) -> claim -> same-name read (P2) -> `client.attach_file(..., external_id="Portfolio", file_type=label, description=...)` -> `mark_attached` (bytes dropped) -> release in `finally`.
- Response: `entity`, `entity_id`, `file_id`, `filename`, `type` (as written, or null), `warnings` (D7). Errors in the existing upload-error form: `unsupported_entity`, `invalid_file_type_label`, `file_types_unavailable`, `record_not_found`, plus upload errors (`upload_not_found`, `upload_expired`, not yet received, already attached, claimed).
- Docstring (before `Args:`; FastMCP drops later sections): tells Claude to pick the label that matches the document from the entity's list and to leave it blank rather than force a wrong one (D4), JDs go on jobs with no label (D6), CVs for parsing use the CV tools. The parameter name `type` shadows the builtin inside the function only; do not call `type()` in its body.
- **Tests** (`tests/test_server_cr45.py`, new, LF): one attach per D3 entity (parametrised, 6), `test_lead_refused`, `test_unknown_entity_refused`, `test_label_valid_written_in_list_spelling`, `test_label_case_insensitive_match`, `test_label_invalid_returns_allowed_list`, `test_company_label_from_company_list` (Cover Letter refused on ClientCorporation), `test_no_label_attaches_with_no_type`, `test_blank_label_is_none`, `test_settings_unavailable_no_label_attaches`, `test_settings_unavailable_with_label_refused`, `test_record_not_found_404`, `test_soft_deleted_record_refused`, `test_placement_no_isdeleted_field_requested`, `test_upload_not_found`, `test_upload_expired`, `test_upload_not_received`, `test_upload_already_attached`, `test_claim_released_on_bullhorn_error`, `test_marked_attached_and_bytes_dropped`, `test_same_name_warns_and_attaches`, `test_same_name_ignores_deleted_rows`, `test_entity_files_read_failure_still_attaches`, `test_write_payload_exact` (respx: PUT `/file/{entity}/{id}/raw`, query `externalID=Portfolio`, `type`, `description`, multipart filename = the ticket's original name), `test_no_candidate_fields_written` (no `/entity/Candidate` POST or PUT).

#### T44.6 CV tools refuse non-CV files (FR-24, P7)
**Files:** `src/bullhorn_mcp/server.py`
- **Tests** (`tests/test_server_cr45.py`): `test_parse_cv_refuses_png`, `test_create_candidate_from_cv_refuses_eml`, `test_attach_cv_refuses_jpg`, `test_cv_refusal_hint_names_attach_file`, `test_cv_refusal_before_claim_and_bullhorn` (no HTTP calls, upload still `received`), `test_create_candidate_from_cv_text_mode_unaffected`.

#### T44.7 Build-time live attach of the new types (owner approval required)
With approval, attach a tiny png and a tiny eml to job 51437 via `attach_file`'s client path, with `type` empty, and read them back with `/entityFiles`. Gate: if either is refused or stored with the wrong content type, fix `_guess_content_type` or drop the type from D2 with the owner before review. Files stay as test data and are recorded here.

#### T44.8 Deploy and live acceptance (owner)
After the owner deploys v0.0.59: a `COWORK_TEST_v0.0.59.md` script, using the real baseline (F5). It covers:
- A JD attached to job 51437 with no label.
- A cover letter attached to candidate 173063 with `type=Cover Letter`.
- A contract attached to company 10666 with `type=Contract`.
- A file attached to contact 145635.
- A file attached to a new test Placement and a new test Opportunity (R4). Claude creates them at T44.8 with an inline `BullhornClient` script (no MCP tool creates either), approved in advance by the owner on 2026-11-13. A Placement has no `isDeleted`, so it cannot be soft-deleted afterwards and stays as test data. Their ids are recorded here and in the live test records. **Created 2026-11-20:** Placement 11720 (status Submitted, candidate 173063 on job 51437) and Opportunity 51535 (company 10666, contact 145635).
- Refusals: a Lead, `Cover Letter` on a company, an xlsx upload, `parse_cv` on a png.
- The upload box rendering in Cowork and on web (`show_upload_box`).
- `get_file_upload` showing `attached_entity`.
- One CV re-run through the renamed tools.
- The journal showing the "MCP App resource read" line (F10).
At deploy, the owner updates Cowork skills and prompts for the renames and for `candidate_id` -> `entity`/`entity_id`, plus the new-job-setup skill so it attaches the JD.

#### T44.9 F1 reason plural
**Files:** `src/bullhorn_mcp/duplicates.py`. Plural from the config label without doubling a trailing "s" ("email addresses"), or a per-kind plural in config if labels need it. **Tests** (`tests/test_duplicates.py`): `test_differ_reason_email_address_plural`, `test_differ_reason_phone_plural`.

#### T44.10 F4 education reason repeated
**Files:** `src/bullhorn_mcp/duplicates.py`. Write a failing test first: a record with two rows for the same school yields one education reason. Then fix in `_score_education` (one entry per distinct school pair). Points must be unchanged (it is already capped). **Tests:** `test_education_same_school_two_rows_one_reason`, `test_education_points_unchanged_by_dedupe`.

#### T44.11 F3 employer count missing on `parse_cv` checks
**Files:** `src/bullhorn_mcp/duplicate_retrieval.py` and/or `duplicates.py`. Cause not proven. Leading hypothesis: the parse fixture has no `companyName` (the employer sits in `title`), so `to_echo` has no employer, no count search runs, and the title-found match has no count. Step 1: reproduce with a failing test on `tests/fixtures/cv_parse_sample.json` through `match_candidates` with respx. Step 2: fix at the cause (count the employer key that matched, whichever side it came from), with no new searches beyond `max_employers`. **Tests:** `test_parse_cv_check_reason_has_employer_count`, `test_employer_found_in_title_has_count`, plus a guard that the search count is unchanged.

#### T44.12 F10 diagnostic INFO reaches a handler
**Files:** `src/bullhorn_mcp/server.py` (`main()`)
- In `main()`, through a small helper (`_configure_logging()`) that tests can undo, give the `bullhorn_mcp` logger level INFO, one stderr handler (stdio-safe) and `propagate=False` so lines are not doubled. **Never touch the root logger.** Tests that call it restore the logger's level, handlers and `propagate` afterwards, so caplog tests elsewhere stay order-independent. INFO lines this releases (grep 2026-11-13, all in `server.py`): the resource read (`:3127`), upload rejected with its error code (`:4838`), upload received with `upload_id` and size (`:4841`), and the two startup lines (`:4886`, `:4891`). None carries a credential, token, file name or personal data; the reviewer re-checks any new `.info(` in the diff. `httpx` and `httpcore` stay at WARNING: httpx INFO request lines would put the Bullhorn auth URL (username and password in the query string) and upload URLs (tokens) in the journal.
- Configured in `main()` only, not at import (import-time safety invariant), so tests and library use are unaffected.
- **Tests** (`tests/test_server.py`): `test_main_configures_bullhorn_mcp_logger_info`, `test_main_does_not_configure_root_logger`, `test_httpx_logger_not_lowered`, `test_resource_read_line_reaches_handler` (real handler attached the way `main()` does, not caplog), `test_main_logging_idempotent` (no duplicate handlers on a second call).

#### T44.13 F6 to F9 title warning wording (one design pass)
**Files:** `src/bullhorn_mcp/server.py`
- First, in the build notes: the rule (when a title key is dropped, what it resolved to, which branch) and the exact message for each case. Cases: unresolved in any spelling (`title`, `Title`, `TITLE`, `" title "`), resolved to `namePrefix`, resolved to another field via alias. Then one builder used by every caller.
- "(the salutation)" only when the target is `namePrefix` (F7). The unresolved check compares the normalised key, not the literal (F6). The `attach_cv` `overwrite` Args gets the occupation-alias exception and `fields_to_update` gets a title note, both wrapped at ~80 like the rest of the block (F8, F9). Args text does not reach the agent (FastMCP drops it), so the summary above `Args:` carries anything the agent must know.
- **Tests:** `test_title_warning_unresolved_any_spelling` (parametrised, 4), `test_title_warning_nameprefix_says_salutation`, `test_title_warning_alias_target_no_salutation`, `test_attach_cv_docstring_lines_wrapped` (source check, no line over 100 in the `attach_cv` docstring).

#### T44.14 End to end at the HTTP boundary
**Files:** `tests/test_server_cr45.py`. Using the real upload route and respx Bullhorn:
- A docx JD goes `request_file_upload`, then POST `/upload/{token}`, then `attach_file(JobOrder)`, then `get_file_upload` (`attached`, `attached_entity` JobOrder).
- A png goes through the same flow onto a ClientContact.
- A png goes to `parse_cv`, which refuses it, and the upload stays `received`.
- A CV goes through the renamed tools, then `attach_cv`, and its file still carries `Original CV` (regression).
- Prior sprints' E2E (`tests/test_cv_write_e2e.py`) still pass.

#### T44.15 Docs
- README: tool table (43 tools, renamed), the upload flow section, `attach_file` usage, the alias exception text where it names upload tools.
- `tests/fixtures/sample_cv/README.md` names.
- PRD: the R1 rewording is already applied. Also rewrite US-31's stale acceptance sentence ("on second call with `force_all=true` or `fields_to_update`"; `force_all` was removed by CR43 D8 and `confirm` by CR48) to the current `overwrite` flow. This is docs only and was found at the replan; the owner approved it 2026-11-13.
- `COWORK_TEST_v0.0.59.md` (T44.8). CR45 Status flips to COMPLETE at the post-tag doc sync.

### Verification

- [x] `.venv/bin/pytest` green; measured count recorded below (1,526).
- [x] `grep -rn "request_cv_upload\|get_cv_upload\|show_cv_upload_box" src/ README.md tests/` returns nothing except `test_old_upload_tool_names_absent` itself and any "named ... before CR45" note.
- [x] `grep -n "fileType" src/bullhorn_mcp/client.py src/bullhorn_mcp/server.py` shows no attach use.
- [x] Tool count 43; `attach_file` not in `TOOL_ENTITY_MAP`; description size delta measured and recorded (P6).
- [x] No `logging.basicConfig` and no root logger change; httpx stays at WARNING (T44.12).
- [x] Line endings: `tests/test_server.py`, `tests/test_client.py`, `client.py` and this file CRLF; `server.py`, `uploads.py`, `duplicates.py`, `upload_box.html`, `CR45.md`, `PRD.md`, `README.md` LF; new test files LF. Check `git show HEAD:<file> | grep -c $'\r'` before editing.
- [x] T44.7 run (or declined) and recorded.
- [x] Local commit `feat: CR45 ...`. No push. Then `PROMPT_iterate.md`, push, tag **v0.0.59**.
- [x] T44.8 after the owner's deploy; results recorded (PASSED 2026-11-20, see T44.8 results).

### Build notes (2026-11-13)

- Built with parallel Sonnet subagents split by file ownership: uploads.py, client.py and the duplicates fixes in parallel, then server.py serially (T44.4+T44.6, T44.5+T44.14, T44.12+T44.13), with docs (T44.15) in parallel to T44.5.
- Owner decisions at build start: T44.7 live attach approved; half an entity hint (entity without entity_id, or the reverse) is refused with `invalid_entity_hint` ("Give both entity and entity_id, or neither.").
- T44.7 PASSED (2026-11-13): `cr45_t447_probe.png` (file 327606, stored contentType image/png) and `cr45_t447_probe.eml` (file 327607, message/rfc822) attached to JobOrder 51437 with externalID=Portfolio, no type, description stored. They stay as test data. Live `get_file_types` returned the 7 and 4 labels as expected.
- F3 cause proven: `tests/fixtures/cv_parse_sample.json` has no companyName, the employer sits only in the job title, so `to_echo()` had no employer and no count search ran. Fix: `employers_in_titles()` (duplicates.py) and `_count_title_employers()` (duplicate_retrieval.py) count pool employers found inside the profile's titles, capped so total employer searches never exceed `max_employers`. These run after the pool fetch (sequential), so parse checks with title-only employers gain a little latency. The count also changes the points, not only the reason: a title-found employer is now scored from its count (`count / n`), as a company-field employer already was, instead of `employer.default_u`. On `cv_parse_sample.json` (count 7) the employer entry moves from 8.41 to 10.24 points; a commonly listed employer scores lower than before. Pinned by `test_title_employer_points_use_the_count` and `test_common_title_employer_scores_below_default` (cycle 1 review M1).
- F4: duplicate education pairs for the same school merge their (capped) points into one reason entry, so the total is unchanged (dropping the repeat would have lowered 2.5 to 2.0).
- F1: `_plural()` gives "email addresses", no config change.
- T44.13 rule, written before code (P9): target = what the key resolves to on Candidate. Unresolved (target normalised to "title", any spelling): "...Candidate has no title field." Resolved to namePrefix: "... and '<key>' resolves to namePrefix (the salutation)." Resolved to another field X: "... and '<key>' resolves to X." All end "Use 'occupation' for job title or 'namePrefix' for salutation." One builder, `_title_dropped_warning`, for every caller. attach_cv `overwrite` and `fields_to_update` Args rewrapped to ~80 columns with the occupation-alias exception.
- T44.12: `_configure_logging()` called first in `main()`: `bullhorn_mcp` logger INFO, one marked stderr handler, propagate=False, idempotent; root, httpx and httpcore untouched. The five INFO lines it releases (resource read, upload rejected code, upload received id+size, two startup lines) carry no credential, token, file name or personal data. Tests restore the logger via an autouse fixture.
- Design choices that differ from the plan text: `attach_file` claims the upload up front for the whole call (as attach_cv does) instead of after the entity, label and record checks, so the status is read under the claim and an overlapping call can never double-write; every path releases in `finally`. The CV tools' `not_a_cv_file` check (`_load_received_upload(cv_only=True)`) briefly takes and releases the claim for the two claiming tools; the upload stays `received` and no HTTP call is made. `client.get_file_types` treats a settings response missing either list as a failed read (raised, not cached), so it cannot cache [] and refuse every label for the process lifetime. attach_cv keeps `upload_candidate_mismatch` only for a Candidate hint with a different id; other hints are never enforced. `upload_box.html` `appInfo.name` stays `bullhorn-cv-upload-box` (P5 risk avoidance, like the URI).
- Description size (P6): 71,822 -> 72,536 chars (+714; target under +2,000). attach_file 471, request_file_upload 375, show_upload_box 237, get_file_upload 149.
- `attach_file` returns `ERROR: ...` strings for non-404 record-read errors and Bullhorn write errors (uniform error surface invariant), and structured JSON for its own refusals.
- PRD.md FR-15 `attach_cv` bullet (~line 199) described the removed two-call `force_all=true` pattern (same stale text as US-31). Reworded to the current `overwrite` flow with the owner's OK (folded into this commit); `fields_to_update` is kept, since it is still a parameter.
- Fixed in review cycle 1: `test_upload_expired` now drives the store clock; the "404" check matches the status only; a non-404 record-read error case exists.
- Correction to P9/T44.5/T44.13 text: FastMCP does NOT drop `Args:`. Re-checked 2026-11-13 with `mcp.list_tools()`: the summary above `Args:` is the tool description and each Args entry becomes that parameter's JSON-schema description; only `Returns:`/`Examples:` are dropped. `scripts/measure_descriptions.py` counts only the tool description, so Args growth (T44.13) does not show in its total.
- Pre-commit check (advisor): the `bullhorn_mcp` INFO line still prints after `logging.config.dictConfig(uvicorn.config.LOGGING_CONFIG)` (uvicorn keeps existing loggers), so F10 holds in HTTP mode. Upload route messages and the two upload log lines now say "file" not "CV". Added a non-404 record-read error case and a `file_types_unavailable` claim-release test.
- `COWORK_TEST_v0.0.59.md` written for T44.8 with the real baseline read live on 2026-11-13 (F5): Candidate 173063 has skillSet Excel, IFRS, Power BI, primary skills Python, Financial Reporting, IFRS, and files 326613, 326614, 327585; job 51437 has files 327510, 327511, 327606, 327607; company 10666 has 19 files including legacy "Terms of Business" labels; contact 145635 has none.

### T44.8 results (2026-11-20)

**PASSED.** v0.0.59 deployed 2026-11-20. The owner ran `COWORK_TEST_v0.0.59.md` in the Cowork desktop app and in a claude.ai web chat at the same time, so each run saw the other's files. Every step passed in both runs.

- Parts 1, 2 and 4: all PASS in both runs. Test Placement 11720 and Opportunity 51535 created by Claude Code at T44.8 (R4).
- 3.2 / 3.3: the box rendered in Cowork (327818) and on claude.ai web (327817); the owner's screenshot shows generic wording ("Drop the file here or choose a file", "For <file> (.txt, up to 10 MB)"), no "CV".
- 5.1: journal shows `INFO bullhorn_mcp.server: MCP App resource read: ui://bullhorn/cv-upload-box.html` at 15:15:47 and 15:30:31 (two reads observed for the boxes shown). 27 `/upload/` lines, none with an unredacted token.
- Placement files are also listed on the parent job under the same id (Bullhorn behaviour, checked live). Future job file counts must allow for it.
- Follow-ups became CR50: the box fallback is hidden from Cowork (`_client_supports_ui()` is False there), file descriptions flood Claude's context, CV next_steps on every upload, `attach_cv` has no `type`, `attach_file` does not echo `description`, two wording points, box URI rename.
- Test data left in place (owner keeps probe files as test data): about 21 files on the test records listed in both reports, plus work history 478131, 478132, 478139, 478140 and education 180321 on candidate 173063.

### Sprint 44 review learnings

- Owner Step 0 decision: fix all minors (including any from later cycles); nothing dismissed.
- Cycle 1 (Fable, d91143e): 1 CRITICAL, 4 MODERATE, 12 MINOR.
- C1: F10 did nothing under `python -m bullhorn_mcp.server` because the logger in `server.py` was named from `__name__` (`__main__`), which is outside the `bullhorn_mcp` logger. Fixed by naming it `bullhorn_mcp.server` explicitly. Lesson: check a logging fix in the documented run mode (`-m`), not only through import in tests.
- M1: F3 also changes points (a title-found employer is scored from count/n instead of `employer.default_u`; 8.41 to 10.24 on `cv_parse_sample.json`). Kept, pinned by tests and recorded in the build notes.
- M2: the `max_employers` cap test could not fail. Replaced by parametrised unit tests, mutation-checked.
- M3: acceptance steps 1.1 and 4.2 now check the hint on `get_file_upload` (`request_file_upload` does not echo it).
- M4: the `attach_file` 404 check matched the response body. It now matches the "API request failed: 404 " prefix.
- m1 to m11 fixed: education reasons merge across fuzzy school spellings, a merged reason drops the year clause unless every pair has it, `attach_file` strips the description and drops a blank one, `_FILE_EXTERNAL_ID`, a clock-driven expiry test, case-sensitive entity names in the Args, `get_file_types` reads `/settings` outside the lock, no Bullhorn error body in the `attach_file` warning log, and Placement added to `_ENTITIES_WITHOUT_ISDELETED` after a live check showed no `isDeleted` on `/meta`.
- m12 (not fixed, no code fix): the cycle 1 reviewer could not read the `tests/test_client.py` part of the build diff, because a local privacy plugin (cc-plugin-privacy) blocks shell commands on `tests/test_client.py` and `tests/test_server.py`. Later cycles diff only their own fix commit, so the build's `test_client.py` additions (+185 lines) were never independently reviewed. Open. The owner can view them with `git diff d91143e~1 d91143e -- tests/test_client.py`.
- Cycle 2 (Opus, e7906a2): 1 MODERATE. Moving Placement onto the denylist silently made `TestMetadataDrivenIsDeletedGate::test_query_skips_isdeleted_when_meta_lacks_field` stop reaching `/meta`. Switched it to PlacementChangeRequest and asserted the `/meta` route is called. Lesson: when adding an entity to a static list, grep the tests that use it as a dynamic-path example.
- Cycle 3 (Opus, e8a32a7): clean.

### Expected test count after Sprint 44

Previous: 1,417 (v0.0.58). Planned: about 7 (T44.2) + 10 (T44.3) + 8 (T44.4) + 31 (T44.5) + 6 (T44.6) + 2 (T44.9) + 2 (T44.10) + 3 (T44.11) + 5 (T44.12) + 7 (T44.13) + 4 (T44.14), about 85, plus renamed tests. **To be measured, not predicted.**

**Actual: 1,526 passing, 0 failing** (+109 over 1,417). Measured 2026-11-13. After review: **1,546 passing** (+20 review tests), measured 2026-11-20.

**Next after Sprint 44:** T44.8 PASSED 2026-11-20. Replanned 2026-11-20: CR49 is Sprint 45 (v0.0.60), CR50 is Sprint 46 (v0.0.61). Sprint 45 COMPLETE and tagged v0.0.60 2026-11-24. T45.6 PASSED 2026-11-25. Deployed 2026-11-25. Sprint 46 (CR50) BUILT 2026-11-25, reviewed (3 cycles), pushed and tagged v0.0.61 2026-11-25. Deployed 2026-12-08; T46.9 PASSED 2026-12-08. Owner checked the Cowork skills: none name the old upload tools, the old box URI or the old match-check key. CR35 is still reserved and unspecced.

## Sprint 45: CR49 job start date defaults to today, stored as midnight New York - BUILT 2026-11-21

**Change request:** CR49.md (APPROVED 2026-11-20; owner answers Q1 to Q4)
**PRD requirement:** FR-13 Amendment: Job Start Date (CR49)
**User stories:** US-55 (new); US-25 (acceptance gains "Omitting the start date sets today")
**Dependency:** Sprint 44 complete (v0.0.59, 1,546 tests, deployed, T44.8 passed 2026-11-20).
**Risk:** Low to medium. Every `create_job` payload gains `startDate`, so existing exact-payload tests change. A wrong time zone rule would shift every new job's date by a day in the UI, the bug this CR fixes. One new runtime dependency (`tzdata`).

### Current state (verified by code search and read-only live checks, 2026-11-20)

Nothing in CR49 is implemented. Evidence:
- No `zoneinfo`, `ZoneInfo` or `tzdata` anywhere in `src/` or `pyproject.toml` (dependencies at `pyproject.toml:7-13`). No `_job_start_date_ms`, `_BULLHORN_DATE_TZ` or `_CONSULTANT_TZ`.
- `create_job` (`server.py:1699`): `merged = {**resolved_defaults, **resolved_caller}` at `:1781`, the `BULLHORN_JOBORDER_REQUIRED` check at `:1783-1796`, `client.create("JobOrder", merged)` at `:1798`. Its try block ends in `except ValueError` returning **`owner_not_found`** (`:1801-1802`), so a helper `ValueError` raised inside the try would be misreported.
- `update_job` (`server.py:1808`): `resolve_fields` then `client.update("JobOrder", ...)` at `:1825`; it catches only `AuthenticationError`/`BullhornAPIError`, so a `ValueError` would escape as an unhandled exception.
- These are the only JobOrder write sites (`grep 'client\.\(create\|update\)("JobOrder"'`), as CR49 says.
- `_iso_to_epoch_ms` (`server.py:336`) stays as is (CR49 non-goal).
- Live: `resolve_fields("JobOrder", {"Start Date": "2027-02-01"})` gives `{"startDate": "2027-02-01"}` (the value is passed through untouched), and `{"start date": None}` gives `{"startDate": None}`. With both a label and the API name, the later key wins. Job 51437's `startDate` is `1793491200000` (2026-11-01 00:00 UTC, one of the four midnight-UTC jobs).
- `2027-02-01` at midnight New York is `1801458000000`, matching CR49's test value.
- `tests/test_server.py:3029` pins the tool count (43, unchanged by this sprint). 29 tests in `tests/test_server.py`/`tests/test_client.py` mention `create_job`/`update_job`.

### Decisions and assumptions

- **P1 (error handling).** `_job_start_date_ms` raises `ValueError`. Both tools call it in a local `try/except ValueError` that returns `invalid_start_date` (CR49 Design 3) before any API call. It never reaches `create_job`'s outer `except ValueError` (`owner_not_found`). Numbers that cannot become a date (NaN, infinity, out of range: `OverflowError`, `OSError`, `ValueError` from `datetime.fromtimestamp`) are turned into `ValueError` inside the helper.
- **P2 (clock seam).** "Today" comes from a module-level `_now_utc()` (returns `datetime.now(timezone.utc)`), which the helper calls when `now` is not passed. Tests patch `server._now_utc`, so existing exact-payload tests can assert a fixed `startDate`.
- **P3 (constants at import).** `ZoneInfo(...)` is built at import. With `tzdata` declared, it cannot fail on a box without the system database, so the import-time safety invariant holds. Developers re-run `uv pip install -e ".[dev]"` after pulling.
- **P4 (docstrings, NFR-8).** One sentence in the `fields` Args entry of `create_job` and `update_job`. Args text becomes the parameter's schema description (Sprint 44 build note), so `scripts/measure_descriptions.py` will not show it; record the Args character delta by hand.
- **P5 (US-25 / defaults).** Precedence: caller, then `BULLHORN_JOBORDER_DEFAULTS`, then today. The normalisation runs on the merged dict before the required-fields check (CR49 Design 3).

### Tasks

#### T45.1 `tzdata` dependency
**Files:** `pyproject.toml` (CRLF, mostly; check before editing). Add `"tzdata>=2024.1"` to `dependencies`. **Test:** `test_time_zones_load` (helper class below): both `ZoneInfo` constants resolve.

#### T45.2 `_job_start_date_ms` helper and constants
**Files:** `src/bullhorn_mcp/server.py` (LF). `_BULLHORN_DATE_TZ`, `_CONSULTANT_TZ`, `_now_utc()`, `_job_start_date_ms(value, *, now=None)` exactly as CR49 Design 2 (None/"" today in Dublin; strict `YYYY-MM-DD`; int/float epoch ms read as the Dublin calendar day; bool, dict, list and other strings raise), plus P1.
**Tests** (`tests/test_server_cr49.py`, LF, class `TestJobStartDateMs`): `test_none_and_blank_default_to_today_dublin`, `test_just_after_midnight_dublin_uses_dublin_date`, `test_iso_date_winter_is_0500_utc`, `test_iso_date_summer_is_0400_utc`, `test_gap_weeks`, `test_midnight_utc_epoch_is_corrected`, `test_midnight_dublin_summer_epoch_keeps_date`, `test_already_correct_value_is_unchanged`, `test_rejects_datetime_string_bool_and_junk`, `test_rejects_nan_inf_and_out_of_range_numbers`, `test_default_now_uses_now_utc_seam`, plus `test_time_zones_load` (T45.1).

#### T45.3 `create_job` wiring
**Files:** `src/bullhorn_mcp/server.py`. After `merged = ...` (`:1781`): `merged["startDate"] = _job_start_date_ms(merged.get("startDate"))` in a local `try/except ValueError` returning `{"error": "invalid_start_date", "message": ..., "hint": "Pass the date as YYYY-MM-DD, or leave it out for today."}`. Docstring sentence (P4).
**Tests** (`tests/test_server_cr49.py`, respx, POST/PUT body assertions): `test_create_job_omitted_start_date_sends_today`, `test_create_job_label_start_date_is_normalised` (`{"Start Date": "2027-02-01"}` sends `1801458000000`), `test_create_job_env_default_start_date_used_and_caller_wins`, `test_create_job_invalid_start_date_returns_error_no_api_call`, `test_create_job_invalid_start_date_is_not_owner_not_found`, `test_create_job_start_date_satisfies_required_config`.

#### T45.4 `update_job` wiring
**Files:** `src/bullhorn_mcp/server.py`. After `resolve_fields`, only when `"startDate"` is in the resolved dict: normalise (None or "" becomes today, Q1), same error shape. Docstring sentence (P4).
**Tests:** `test_update_job_start_date_normalised`, `test_update_job_without_start_date_does_not_add_one`, `test_update_job_null_and_blank_start_date_default_to_today`, `test_update_job_invalid_start_date_returns_error_no_api_call`.

#### T45.5 Existing tests that pin the create payload
**Files:** `tests/test_server.py`, `tests/test_client.py` (both CRLF; Read/Edit tools only). Find every `create_job` test that asserts the exact create body (Grep for `create_job(` then read each). Patch `server._now_utc` and add the expected `startDate`, or relax only where the test is about another field. No test is deleted.

#### T45.6 Build-time live check (owner approval required)
Runs before deploy, by calling the `create_job`/`update_job` tool functions from an inline `.venv/bin/python` script against the live tenant (stdio-style, no Entra identity, so `create_job` needs an explicit `owner`, e.g. the API user's id or the owner's CorporateUser id). With the owner's approval at build: `update_job(51437, {"Start Date": "<a date>"})` on the safe test job, read back (04:00 or 05:00 UTC), owner confirms the UI. Then `create_job` with no start date on company 10666 / contact 145635, confirm today, soft-delete the job. Record ids and values here.

#### T45.7 End to end and docs
- E2E (`tests/test_server_cr49.py`): `create_job` through the real tool with a frozen clock just after midnight Dublin (New York still the day before) sends today's Dublin date at 05:00 UTC; `update_job` with a midnight-UTC epoch (51533's shape) writes the corrected value (covered by `TestUpdateJobStartDate::test_update_job_start_date_normalised`; the duplicate E2E test was removed in review). Prior sprints' E2E suites (`tests/test_cv_write_e2e.py`, `tests/test_server_cr45.py`) still pass.
- README `create_job`/`update_job` rows: one line on the start date default and `YYYY-MM-DD`. CR49 Status flips to COMPLETE at the post-tag doc sync.

### Build notes (2026-11-21)

- Built per plan: `tzdata>=2024.1` in pyproject dependencies; `_BULLHORN_DATE_TZ`, `_CONSULTANT_TZ`, `_ISO_DATE_RE`, `_now_utc()`, `_job_start_date_ms()` and `_invalid_start_date_error()` in server.py next to `_iso_to_epoch_ms`. `create_job` normalises `merged["startDate"]` before the required check, in a local try. `update_job` normalises only when `startDate` is in the resolved dict.
- New tests went in a new file `tests/test_server_cr49.py` (LF) instead of tests/test_server.py, following the `test_server_cr45.py` precedent. This kept the CRLF file untouched and let the test subagent work in parallel. 69 tests, more than the ~24 planned because of parametrised junk cases and extras: summer just-after-midnight, env default given as a label, invalid env default, invalid date reported before the required check, round trip of a correct value, and a schema test that the `fields` Args sentence reaches the agent.
- T45.5: only one existing test pinned the full create payload, `TestSprint21JobOrderE2E::test_e2e_create_job_minimal`. It now freezes `_now_utc` and expects `startDate: 1795150800000`. No test was deleted.
- P4 Args delta: +58 characters on create_job `fields`, +56 on update_job `fields` (114 total, about 30 tokens). Not visible to scripts/measure_descriptions.py because Args text is the parameter schema description.
- Pinned behaviours for the owner to note: an invalid start date in `BULLHORN_JOBORDER_DEFAULTS` also returns `invalid_start_date` with no API call. `update_job` with an explicit None or "" overwrites the job's date with today (CR49 Q1).
- Open notes (not bugs per spec, for the owner): a bare number is always read as epoch milliseconds, so epoch seconds or `20270201` would silently become a January 1970 date (fixed in review, M1: dates outside 1980-2100 are refused). A numeric string like "1801458000000" is rejected, so the interim Cowork prompt must send a JSON number, not a string.
- T45.6 live check: RUN 2026-11-25 with owner approval, through the tool functions (v0.0.60 code). `update_job(51437, {"Start Date": "2026-12-01"})` read back `1796101200000` (2026-12-01 05:00 UTC); before it, 51437 held `1793491200000` (2026-11-01 midnight UTC, the bad encoding). `create_job` on company 10666 / contact 145635, owner 142235, no start date, created job 51537, read back `1795582800000` (2026-11-25 05:00 UTC = today). 51537 then soft-deleted (`isDeleted: true`). Owner UI check: 51437 shows 1 Dec 2026 (confirmed 2026-11-25). T45.6 PASSED.

### Review (2026-11-24, 3 cycles)

- Owner Step 0 decision: fix all minors, including those raised by later cycles. Nothing dismissed.
- Cycle 1 (f497e16, Fable): 0 CRITICAL, 2 MODERATE, 8 MINOR. M1: any number was read as epoch ms, so epoch seconds, `20270201`, `0` and `-1` were stored as January 1970, and `"0202-11-20"` as year 202. Fix: start dates must fall in 1980-2100 (`_START_DATE_MIN_YEAR`/`_START_DATE_MAX_YEAR`). M2: the shared `invalid_start_date` hint said "leave it out for today", which is false on `update_job` (leaving it out keeps the date). Fix: per-tool hints (`_HINT_CREATE`, `_HINT_UPDATE`, `_HINT_ENV_DEFAULT`). Minors fixed: env-default hint points at server config (m1); an empty caller startDate now falls back to the BULLHORN_JOBORDER_DEFAULTS value, then today (m2, Claude's precedence choice since the owner did not specify); tzdata package test (m3); unused constant and two duplicate tests removed (m4, m5); full create payload tests (m6); plan test-file names (m7); Args text mentions epoch ms (m8). Commit d8552d5.
- Cycle 2 (d8552d5, Opus): clean of CRITICAL/MODERATE, 4 MINOR, all fixed in 6cd5fb2: out-of-range message mentions milliseconds only for numbers, plan test count, T45.7 test reference, update_job epoch-seconds test.
- Cycle 3 (6cd5fb2, Opus): no findings.
- Learning: a date helper that accepts epoch numbers needs a plausibility range, or unit mistakes (seconds vs ms) pass silently. Error hints must describe each tool's own behaviour, not a shared one.

### Verification

- [x] `.venv/bin/pytest` green; measured count recorded below (1,615 passed at build; 1,628 after review).
- [x] `grep -rn "zoneinfo" src/` shows only `server.py`; `tzdata` in `pyproject.toml`.
- [x] Tool count unchanged at 43. Args delta recorded (P4).
- [x] Line endings: `server.py` LF; `tests/test_server.py`, `pyproject.toml` CRLF; `tests/test_server_cr49.py` LF (new). Checked.
- [x] T45.6 run (or declined) and recorded (2026-11-25; PASSED, owner confirmed the UI shows 1 Dec 2026).
- [x] Local commit `feat: CR49 ...` (f497e16). `PROMPT_iterate.md` done (3 cycles), pushed, tagged **v0.0.60**.
- [ ] At deploy: install the updated dependencies on the box (the new `tzdata`) **before** the restart, since the `ZoneInfo` constants are built at import; then `python -c "from zoneinfo import ZoneInfo; ZoneInfo('America/New_York'); ZoneInfo('Europe/Dublin')"` on the box, and the owner simplifies the Cowork skill to send `YYYY-MM-DD` (CR49 Rollout).

### Expected test count after Sprint 45

Previous: 1,546 (v0.0.59). Planned: about 12 (T45.1/T45.2) + 6 (T45.3) + 4 (T45.4) + 2 (T45.7), about 24, plus edited existing tests. **To be measured, not predicted.**

**Actual: 1,615 passing, 0 failing** (1,546 + 69 new in tests/test_server_cr49.py; one existing test edited). **After review: 1,628 passing, 0 failing** (1,546 + 82 in tests/test_server_cr49.py).

## Sprint 46: CR50 file upload follow-ups (box always offered, file description cap, `get_file_text`, next_steps, wording, box URI) - COMPLETE 2026-11-25, reviewed, tagged v0.0.61 (planned 2026-11-20)

**Change request:** CR50.md (APPROVED 2026-11-20; owner answers Q1 to Q6; replan US-56 rewording 2026-11-20)
**PRD requirement:** FR-24 (two CR50 bullets: description cap, `get_file_text`), FR-15 Amendment (upload box fallback, F1). F3 to F7 are fixes inside FR-24, the FR-15 Amendment, US-53 and US-54.
**User stories:** US-56 (new; acceptance reworded at this replan, owner decision); US-48, US-49 (F1, F7); US-53, US-54 (F3 to F6)
**Dependency:** Sprint 45 complete (v0.0.60). Owner Q6: its own sprint.
**Risk:** Medium. The cap runs on every tool response, so a wrong walker could hide data or cut the wrong field. F1 and F7 change what Cowork sees for the upload box, which only started rendering there at T43.15. Tool count 43 to 44 adds description tokens (NFR-8).

### Current state (verified by code search and read-only live checks, 2026-11-20)

Nothing in CR50 is implemented. Evidence:
- F1: `_client_supports_ui()` (`server.py:2556`) gates the fallback in `request_file_upload` (`:3086-3096`). It is patched in four tests: `tests/test_server.py:3045`, `:9188`, `:9451`; `tests/test_server_cr46.py:830`. No INFO line records the client's extension support.
- F2: every read tool returns through `format_response` (`server.py:331`, `json.dumps` only, 126 call sites), and nothing caps file descriptions. No `get_file_text`, `_cap_file_descriptions`, `_FILE_DESCRIPTION_PREVIEW` or `_FILE_TEXT_PAGE`. `client.get_entity_files` (`client.py:387`) exists (Sprint 44). One internal `json.loads(format_response(result))` (`server.py:2401`, `create_candidate`) only adds keys to the output, so capping there is safe.
- F3: `use_step` (`server.py:3076-3085`) always carries the CV text; the `upload_already_received` hint in `show_upload_box` (`:3334-3341`) likewise.
- F4: `written["file"]` at `server.py:3843`, `:4150`, `:4158` (already_attached), `:4219` (already_attached), `:4228` has no `type`. `_CV_FILE_TYPE = "Original CV"` at `:3513`.
- F5: the `attach_file` success response (`server.py:3261-3269`) has no `description`.
- F6: `server.py:3244` says "(file id {...})" for any count; the `unsupported_file_type` hint (`server.py:2569`) repeats the list already in `uploads.py:249`'s message.
- F7: `_UPLOAD_BOX_URI = "ui://bullhorn/cv-upload-box.html"` (`server.py:2519`). Pinned at `tests/test_upload_box.py:91-94`, `tests/test_server_cr46.py:806`, `tests/test_server.py:9389`, plus Sprint 44's `test_upload_box_uri_unchanged`. `upload_box.html:123` has `appInfo.name: "bullhorn-cv-upload-box"`. `COWORK_TEST_v0.0.59.md:130` names the old URI (historical, left alone).
- Tool count: `tests/test_server.py:3029` asserts 43; README line 40 says 43 tools.
- Live (read-only, 2026-11-20):
  - All six entities name the to-many `fileAttachments` (`CandidateFileAttachment`, `ClientContactFileAttachment`, `ClientCorporationFileAttachment`, `JobOrderFileAttachment`, `PlacementFileAttachment`, `OpportunityFileAttachment`). Candidate also has a to-one `parsedResumeFile` (`CandidateFileAttachment`).
  - `get("ClientCorporation", 10666, fields="id,fileAttachments(id,name,description)")` returns `{"total": 23, "data": [5 rows]}`: Bullhorn returns 5 rows unless the field asks for more (`fileAttachments[50](...)`). This led to the US-56 rewording.
  - Company 10666: 23 files, 15 descriptions over 500 characters (max 10,619). CR50's "23 files capped" corrected to 15.
  - `/entityFiles/ClientCorporation/10666` description lengths equal those from `fileAttachments[50](id,description)` for all 23 files, so `/entityFiles` is a faithful source for `get_file_text`. Its rows carry `isDeleted`.
  - `/query/ClientCorporationFileAttachment` and `/query/CandidateFileAttachment` work and return `description` at top level (e.g. ids 902, 901, 900), so `query_entities` can return file rows that are not under a `fileAttachments` key.
  - No `isDeleted` file rows on company 10666, job 51437 or candidate 173063 (`/entityFiles`), so deleted-row listing behaviour is unverified (P3).
- No TODO, FIXME, skip or xfail in `src/` or `tests/` (`grep -rnE "TODO|FIXME|pytest.mark.skip|xfail" src/ tests/` empty, 2026-11-20).

### Decisions and assumptions

- **P1 (task order, R3 precedent).** Build order: T46.1 (F2 cap), T46.2 (`get_file_text`), T46.3 (F1), then T46.4 to T46.7. If the context runs short, only the wording tasks carry forward.
- **P2 (cap hook point).** One choke point: `format_response` calls `_cap_file_descriptions(data)` before `json.dumps`. Every tool output goes through it, so no read tool can be missed, and write results that echo records are capped the same way. The walker:
  - acts only on values under the keys `fileAttachments` (a to-many envelope `{"total", "data": [...]}` or a plain list) and `parsedResumeFile` (a single dict), at any depth;
  - plus, for `search_entities` and `query_entities` when `entity` ends with `FileAttachment`, the top-level result rows (a `file_rows=True` argument, passed by those two tools to the same helper before `format_response`);
  - caps `description` over `_FILE_DESCRIPTION_PREVIEW = 500` to its first 500 characters, adding `description_truncated: true` and `description_length`;
  - copies what it changes and never mutates its input. Any other `description` is left alone, including the Candidate's own and `attach_cv` previews.
  `get_file_text`'s own `text` key is not touched.
  Four write paths build their JSON with `json.dumps` directly instead of `format_response` (`server.py:1689` `create_contact`, `:1889` `update_record`, `:2408` and `:2425` `create_candidate`). They return default-field records, which do not request file rows, but the build routes them through `format_response` (or the helper) so the choke point has no gaps. The `parsedResumeFile` shape (a single dict) is assumed from `/meta` (TO_ONE); it was null on 173063.
- **P3 (`get_file_text` serves whatever a read can truncate).** Rule: anything a read tool can truncate, `get_file_text` must serve. `client.get` has no isDeleted gate (Sprint 44 P1), so `get_candidate` on a soft-deleted record still returns capped previews; therefore there is **no parent record check**. The only Bullhorn call is `client.get_entity_files(entity, entity_id)` (CR50 Source); a 404 there gives `record_not_found`, matched on the `"API request failed: 404 "` prefix, not the body (Sprint 44 M4). Any row with the requested id is served, and the response echoes its `isDeleted` (no deleted rows exist on the test records, so whether the record's `fileAttachments` lists them is unverified). Entity check reuses `_unsupported_entity_error` (Lead refused). `file_not_found` lists the record's file ids and names. Other Bullhorn errors use the uniform `ERROR: ...` string.
- **P4 (`get_file_text` paging).** `offset` defaults to 0; a negative or non-integer offset, or one past the end, gives `invalid_offset`. `text` is `_FILE_TEXT_PAGE = 20000` characters; `next_offset` is null on the last page. An empty description returns `text: ""` with a note. The response is not passed through the cap (its keys are not file keys). Not added to `TOOL_ENTITY_MAP` (as `attach_file`, Sprint 44 P6).
- **P5 (F1 logging, "once per session").** `_client_supports_ui()` is kept as the source for the log line (simpler than rewriting four tests' patches; they change only in what they assert about next_steps). `request_file_upload` logs at INFO `client advertises MCP Apps: <True|False>` the first time it runs in a session. The key is `get_context().session_id` (the attribute exists on FastMCP 3.2.4's `Context`; the server does not set stateless HTTP, so sessions should persist; verify at build, and if session ids turn out per-request, fall back to once per process), falling back to `"no-session"` when there is no context (stdio). It is kept in a module-level set bounded at 1,000 entries, cleared when full. No token, identity, filename or session id in the line.
- **P6 (F7 scope).** The resource URI, its tool `_meta`, the result `_meta`, and `upload_box.html`'s `appInfo.name` (to `bullhorn-upload-box`) all change. `test_upload_box_uri_unchanged` is renamed and rewritten to pin the new URI. Historical docs (`COWORK_TEST_v0.0.59.md`, older plan sections) keep the old URI.
- **P7 (NFR-8).** Measure tool descriptions before and after with `scripts/measure_descriptions.py` and record the Args delta by hand. Target: under +800 characters net for `get_file_text` plus the reworded upload text.
- **P8 (F3 rule).** CV path text when the extension is in `CV_EXTENSIONS` and the hint is Candidate or absent; otherwise only the `attach_file` step, naming the hinted record when there is one. The same rule in one helper serves `request_file_upload`'s `use_step` and `show_upload_box`'s `upload_already_received` hint.

### Build notes (2026-11-25)

- Built with three parallel Sonnet subagents in git worktrees, split by server.py region (A: T46.1/T46.2; B: T46.3/T46.4/T46.7 plus the F6 hint in `_upload_error`; C: T46.5 plus the F6 same-name wording). The branches merged with no conflicts. Their test files were folded into `tests/test_server_cr50.py` (73 tests, LF), as the plan named one file. The lead made the 43 to 44 tool-count edit in `tests/test_server.py` at merge, because it sits beside a test agent B edited.
- Plan line numbers had drifted by about +100 since Sprint 45; agents located code by symbol. Why it matters: future plans should cite symbols, not line numbers.
- P2: `format_response` calls `_cap_file_descriptions`; `search_entities`/`query_entities` pass `file_rows=_is_file_entity(entity)` and cap `envelope["data"]` rows (their result is `{"data", "pagination"}` from `_paginate_envelope`). The four direct `json.dumps` returns (create_contact, update_record, create_candidate x2) now go through `format_response`. Audit: the three `json.loads(format_response(...))` consumers only add keys and never read a file description, so the preview cannot change their behaviour.
- P5: `Context.session_id` is stable per session on FastMCP 3.2.4 (checked with an in-memory Client and pinned by `test_session_id_stable_across_calls_in_real_session`), so the INFO line is once per session, not the per-process fallback. `_client_supports_ui()` is kept as the log line's source only.
- F6: the `ALLOWED_EXTENSIONS` import in server.py was removed (now unused after the hint change).
- `get_file_text` sits after `people_search_perplexity`, is not in `TOOL_ENTITY_MAP`, returns `isDeleted` and, for an empty text, a `note`; `file_not_found` returns a `files` list of `{id, name}`.
- P7 description size: the delta was measured offline with `server.mcp.list_tools()` without enrichment (description plus parameter schema): 52,635 characters at 43 tools before, 53,388 at 44 after, +753 net (target under +800), all of it `get_file_text`. No tool description was reworded: the F1/F3 text changes are in tool results, not descriptions, so `request_file_upload`, `attach_file`, `show_upload_box` and `attach_cv` measure the same before and after. Live after the build, `scripts/measure_descriptions.py` gives TOTAL 72,698 chars, ~18,174 estimated tokens across 44 tools (`get_file_text` 155 chars / 38 tokens enriched). No live before-total was taken.
- Pre-commit fixes: the `upload_already_received` hint no longer starts with "check status is 'received'" (`_upload_next_step(..., received=True)`), pinned in `test_show_upload_box_received_hint_same_rule`; README's fallback paragraph now says the box step is always offered. Live read-only error paths checked: an unknown file id on 10666 gives `file_not_found` with the file list, and ClientCorporation 999999999 gives `record_not_found` (so `/entityFiles` 404s for a missing record, as mocked).
- T46.8 live read-only check (2026-11-25) PASSED: `get_company(10666, fields="id,fileAttachments[50](id,name,description)")` returned 13,152 characters (about 115,000 before), 23 files, 15 capped, max description_length 10,619. `get_file_text` returned file 899 (235 characters, 1 page) and file 530 (10,619 characters, 1 page) whole. Paging past 20,000 characters is covered by the E2E test (`TestCr50EndToEnd`), since no live file on 10666 exceeds a page.
- The verification grep `grep -rn "cv-upload-box" src/ tests/ README.md` returns the F7 history comment in `src/bullhorn_mcp/server.py` and two negative assertions in `tests/test_server_cr50.py` (they pin that the old URI and app name are gone).

### Tasks

#### T46.1 F2 cap on every response
**Files:** `src/bullhorn_mcp/server.py`. `_FILE_DESCRIPTION_PREVIEW`, `_cap_file_descriptions(data, file_rows=False)`, the `format_response` hook, and the `file_rows=True` calls in `search_entities`/`query_entities` (P2).
**Tests** (`tests/test_server_cr50.py`, new, LF): `test_cap_envelope_fileattachments`, `test_cap_plain_list_fileattachments`, `test_cap_parsed_resume_file`, `test_short_description_unchanged_no_flag`, `test_exactly_500_not_flagged`, `test_candidate_own_description_not_capped`, `test_nested_search_row_capped`, `test_input_not_mutated`, `test_query_entities_file_attachment_rows_capped`, `test_query_entities_other_entity_rows_not_capped`, `test_get_company_fileattachments_capped_end_to_end` (respx, 23 rows), `test_get_candidate_and_get_job_capped` (respx).

#### T46.2 `get_file_text` tool (tool 44)
**Files:** `src/bullhorn_mcp/server.py` (P3, P4), `README.md` tool table.
**Tests** (`tests/test_server_cr50.py`): `test_full_text_under_page`, `test_paging_next_offset_then_null`, `test_invalid_offset`, `test_file_not_found_lists_ids_and_names`, `test_deleted_file_row_served_with_isdeleted`, `test_entity_files_404_record_not_found`, `test_no_entity_get_call` (only `/entityFiles` is read), `test_lead_refused`, `test_unknown_entity_refused`, `test_empty_description_note`, `test_bullhorn_error_uniform_surface`, `test_text_not_capped`. Update `tests/test_server.py:3029` to 44 and any tool-list test that enumerates tools.

#### T46.3 F1 box always offered, plus the INFO line
**Files:** `src/bullhorn_mcp/server.py`. One fallback step, CR50 F1 text verbatim (box sentence, then the "If no box appears ... stop" sentence). INFO line per P5.
**Tests:** `test_next_steps_offer_box_whatever_client_advertises` (parametrised, `_client_supports_ui` True and False), `test_stop_sentence_follows_box_sentence`, `test_ui_support_logged_once_per_session` (two calls, one line; a second session id logs again), `test_ui_support_log_has_no_token_or_identity`, `test_ui_support_log_set_bounded`. Update the four existing tests that patch `_client_supports_ui` (`tests/test_server.py:3045`, `:9188`, `:9451`; `tests/test_server_cr46.py:830`) to the single fallback text.

#### T46.4 F3 next_steps follow the hint and the extension
**Files:** `src/bullhorn_mcp/server.py` (one helper, P8).
**Tests:** `test_joborder_hint_docx_no_cv_text` (names `attach_file(entity='JobOrder', entity_id=51437, ...)`), `test_png_no_hint_no_cv_text`, `test_docx_no_hint_keeps_cv_path`, `test_docx_candidate_hint_keeps_cv_path`, `test_eml_candidate_hint_no_cv_text`, `test_show_upload_box_received_hint_same_rule` (parametrised). Update existing tests that pin the old `use_step` text (find with Grep/Read).

#### T46.5 F4 and F5 report what was stored
**Files:** `src/bullhorn_mcp/server.py`. `"type": _CV_FILE_TYPE` at all five `written["file"]` sites; `attach_file` success gains `"description"` (what was sent after stripping, or null).
**Tests:** `test_attach_cv_file_has_type` (parametrised over the new-file, create-from-cv and both `already_attached` paths), `test_attach_file_echoes_description`, `test_attach_file_blank_description_echoed_null`.

#### T46.6 F6 wording
**Files:** `src/bullhorn_mcp/server.py`. "file id 1" for one, "file ids 1, 2" for several; `unsupported_file_type` hint: "Use one of the allowed types listed above, or convert the file (for example a .md file to .txt)."
**Tests:** `test_same_name_warning_one_id_singular`, `test_same_name_warning_two_ids_plural`, `test_unsupported_file_type_hint_does_not_repeat_list`.

#### T46.7 F7 box URI rename
**Files:** `src/bullhorn_mcp/server.py`, `src/bullhorn_mcp/upload_box.html` (P6), `README.md` if it names the URI.
**Tests:** `test_upload_box_uri_renamed` (replaces `test_upload_box_uri_unchanged`), `test_tool_meta_and_result_meta_carry_new_uri`, `test_resource_read_log_names_new_uri`. Update `tests/test_upload_box.py:91-94`, `tests/test_server_cr46.py:806`, `tests/test_server.py:9389`.

#### T46.8 End to end and live read-only check
- E2E (`tests/test_server_cr50.py`, real upload route plus respx): a docx with a JobOrder hint goes `request_file_upload` (no CV text, box step present) → POST `/upload/{token}` → `attach_file` (echoes description) → `get_job` with fileAttachments (description capped) → `get_file_text` (full text, two pages). Prior E2E suites (`tests/test_cv_write_e2e.py`, `tests/test_server_cr45.py`) still pass.
- Live, read-only, at build: `get_company(10666, fields="fileAttachments[50](id,name,description)")` fits, with 15 files capped; `get_file_text` on company file 899 and on the 10,619-character file pages correctly.

#### T46.9 Deploy and acceptance (owner)
After the owner deploys v0.0.61 and reconnects the connector in Cowork and on the web: a short `COWORK_TEST_v0.0.61.md` covering F1 to F7 (CR50 Verification), including the journal INFO line from P5 and `MCP App resource read: ui://bullhorn/upload-box.html`. Record which hosts advertise MCP Apps.

**T46.9 result (2026-12-08): PASSED, owner accepted.** v0.0.61 deployed 2026-12-08. `COWORK_TEST_v0.0.61.md` Parts 1 to 4 (13 steps) all passed, run by the agent in a claude.ai web chat. The owner confirmed the box and tools work the same in the desktop app (Cowork). The owner skipped Part 5 (a separate web run) as functionally the same.
- F1/F7: next_steps always offer `show_upload_box` with the stop sentence. The box rendered and received the file (36,552 bytes). Journal: `client advertises MCP Apps: True` (web host) and `MCP App resource read: ui://bullhorn/upload-box.html` twice, with no `cv-upload-box` line.
- F2: `get_company(10666)` returned 23 files; 15 were cut to exactly 500 characters with the flag and length, and the 8 shorter ones had no flag. `get_file_text` read 899 (235 characters) and 530 (10,619 characters, the largest) in one page, and an offset read gave the tail. Multi-page paging was not exercised live: no file on 10666 is over 20,000 characters. `file_not_found` listed 23 files with `isDeleted`; Lead was refused.
- F3: a JobOrder hint gives only `attach_file(entity='JobOrder', entity_id=51437, ...)`; a png with no hint gives no CV text; a Candidate hint names 173063 in both calls (review m6).
- F4 and review M1: `attach_cv` reported `Original CV` (file 328152). After `attach_file` with "Cover Letter", `attach_cv` reported `already_attached: true` with `type: "Cover Letter"` (328153).
- F5/F6: the description was echoed; the warning read "(file id 328154)"; the `.md` refusal hint did not repeat the type list.
- Test data left for the owner to delete: JobOrder 51437 files 328154 and 328155; Candidate 173063 files 328152 and 328153, work history 479315 and education 181268 (attach_cv additions).
- Observed: the parser's skill list was poor (the agent corrected it), and a .docx with no hint still gets the long CV-path wording (by design, F3). No call took over 20 seconds.

### Review (2026-11-25, 3 cycles)

- Owner Step 0 decision: fix all minors. Nothing dismissed.
- Cycle 1 (83186aa, Fable 5.2): 0 CRITICAL, 1 MODERATE, 7 MINOR, all fixed in b8605f1.
  - M1: the `already_attached` branches of `attach_cv` reported a constant "Original CV" type, even when `attach_file` had attached the file with another label or none. Fix: `UploadStore.mark_attached` takes `file_type` and stores it on the record (`file_type` key in `get`). `attach_file` passes its label, the CV paths pass "Original CV", and `already_attached` reports `upload["file_type"]`.
  - m1: `/search/CandidateFileAttachment` and `/search/ClientCorporationFileAttachment` return 400 "Unknown search entity" (live, 2026-11-25). `search_entities` no longer uses `file_rows`, and the test that mocked that route was removed. Only `/query/*FileAttachment` exists.
  - m2: the cv-upload-box grep line in Verification was corrected (the grep also matches the F7 history comment in `server.py`).
  - m3: PRD FR-15 Amendment and US-48 acceptance reworded to match F1 (the box is offered whatever the client advertises; Claude stops if no box appears).
  - m4: test added for the `AuthenticationError` branch of `get_file_text`.
  - m5: the `file_not_found` `files` list in `get_file_text` now includes `isDeleted`.
  - m6: the CV branch of `_upload_next_step` names a hinted Candidate in both `attach_cv(candidate_id=N)` and `attach_file(entity='Candidate', entity_id=N)`.
  - m7: `format_response` takes `file_rows`, so search and query cap descriptions in one pass.
- Cycle 2 (b8605f1, Opus 5.5): 1 MINOR, a stale test count in this plan, fixed in ac5a7b6.
- Cycle 3 (ac5a7b6, Opus 5.5): clean.
- Learning: report what was written, never a constant. A status field that echoes a fixed label hides the real value when another path wrote the record. Also probe a route live before building on it: `/search` does not exist for the file attachment entities.

### Verification

- [x] `.venv/bin/pytest` green; measured count recorded below.
- [x] `grep -rn "cv-upload-box" src/ tests/ README.md` returns only the F7 history comment in `src/bullhorn_mcp/server.py` and the two negative assertions in `tests/test_server_cr50.py` (corrected at review, m2).
- [x] Tool count 44; `get_file_text` not in `TOOL_ENTITY_MAP`; description delta measured (P7).
- [x] No new `.info(` line carries a token, identity, filename or session id.
- [x] Line endings: `server.py`, `upload_box.html`, `README.md`, `CR50.md`, new test files LF; `tests/test_server.py` and this file CRLF.
- [x] T46.8 live read-only check run and recorded.
- [x] Local commit `feat: CR50 ...` (83186aa). `PROMPT_iterate.md` done (3 cycles), pushed, tagged **v0.0.61**.
- [x] T46.9 PASSED 2026-12-08 (owner accepted). See T46.9 result above.

### Expected test count after Sprint 46

Previous: Sprint 45's measured count. Planned: about 12 (T46.1) + 12 (T46.2) + 6 (T46.3) + 6 (T46.4) + 4 (T46.5) + 3 (T46.6) + 3 (T46.7) + 1 (T46.8), about 47, plus edited existing tests. **To be measured, not predicted.** Previous: 1,628 (Sprint 45). Added 73 in `tests/test_server_cr50.py` (T46.1/T46.2: 40, T46.3/T46.4/T46.6 hint/T46.7: 22, T46.5/T46.6 wording: 10, T46.8 E2E: 1); about 15 existing tests edited (pins for `written["file"]` type, `attach_file` description, the box URI, the fallback text, the tool count). **Actual: 1,701 passing, 0 failing.** Review cycle 1 fixes removed 1 test and added 5: **1,705 passing, 0 failing.** Tag v0.0.61 after the review cycle.

## Sprint 47: CR51 Bullhorn API call usage log and `get_api_usage` - COMPLETE 2026-12-09, reviewed (6 cycles; owner overrode the safety valve for cycle 6), tagged v0.0.62, not deployed

**Change request:** CR51.md (APPROVED 2026-12-08; owner approved all assumptions; no backup or export in scope)
**PRD requirement:** FR-25; NFR-8 (one new tool)
**User stories:** US-57
**Dependency:** Sprint 46 complete (v0.0.61, deployed 2026-12-08). Sprint 48 (CR52) reuses this sprint's call-context module, middleware and admin gate, never its data.
**Risk:** Medium. The hook sits on every Bullhorn request, so a recording bug that raised would break every tool (mitigated: `record` never raises, tested). The new autouse test fixture touches every test. Tool count 44 to 45 (NFR-8).

### Current state (verified by code search and read-only live checks, 2026-12-08)

Nothing in CR51 is implemented: no `usage_log`, `call_context`, `get_api_usage`, `BULLHORN_USAGE_*` or FastMCP middleware anywhere in `src/` (`grep -rn "add_middleware\|ContextVar" src/` empty).
- **Request sites** (the only HTTP to Bullhorn; no `requests`, `urllib.request` or `AsyncClient` in `src/`; `perplexity.py` excluded):
  - `client.py` `_request`: first request and the retry after a 401.
  - `client.py` `_request_multipart`: the same pair.
  - `auth.py` `_get_auth_code`: one `client.get` inside a loop that follows up to 5 regional redirects by hand.
  - `auth.py` `_exchange_auth_code`, `_refresh_access_token`, `_rest_login`: one request each.
- **Tools:** all 44 are plain `def`; the only `async def`s in server.py are the upload HTTP handler helpers, which make no Bullhorn calls. The server is one process (`mcp.run`, systemd `bullhorn-mcp.service`).
- **Context propagation (checked 2026-12-08 with a throwaway in-memory FastMCP 3.2.4 client):**
  - A contextvar set in middleware `on_call_tool` is visible inside a sync tool (an AnyIO worker thread).
  - A plain `ThreadPoolExecutor` loses it in every worker; `copy_context().run` per submit keeps it.
  - The in-memory client has no token, so `get_access_token()` in middleware was `None` there.
- **Token visibility over real HTTP (checked 2026-12-08, scratchpad, localhost uvicorn + `StaticTokenVerifier` + bearer token):** `get_access_token()` returns the token's email in `on_call_tool` before and after `call_next`, inside the sync tool, and inside `copy_context().run` pool workers. It returns `None` in plain pool workers.
- `duplicate_retrieval.py` runs its searches in a plain `ThreadPoolExecutor` (`max_workers=min(8, len(tasks))`).
- Tool count pinned at 44 in `tests/test_server.py` (`assert len(tools) == 44`) and README line 40.
- Line endings: `client.py` and `auth.py` are CRLF (match them); `server.py`, `duplicate_retrieval.py` and new files are LF.
- No TODO, FIXME, skip or xfail in `src/` or `tests/` (2026-12-08). Sprint 43's logged cycle 5 minors were folded into Sprint 44 (T44.13); m12 (Sprint 44 `tests/test_client.py` diff never independently reviewed) stays open, not a task.

### Decisions and assumptions

- **P1 (one shared attribution module, two separate logs).** New `src/bullhorn_mcp/call_context.py` holds:
  - the tool-name `ContextVar` (default `(none)`);
  - `current_user()`, which reads `get_access_token()` claims `email` or `preferred_username`, lowercased, and returns `(none)` on any failure;
  - `submit_with_context(pool, fn, *args)`, which wraps `copy_context().run`, one new context per task.
  CR51's `usage_log.py` and CR52's `amplify_log.py` both import it but never import each other. That keeps the owner's "two distinct logs" rule: they share who/what, not data.
- **P2 (user read lazily).** The user is read at record time by `current_user()`, not stored by the middleware. The HTTP check above shows the token is visible everywhere a record can happen (middleware, tool, `copy_context` workers), so one lazy read covers all of them.
- **P3 (middleware).** `_CallContextMiddleware(Middleware)` in server.py, registered with `mcp.add_middleware` after `mcp = FastMCP(...)`. `on_call_tool` sets the tool name from `context.message.name` and resets it in `finally`. It must not change the result or swallow exceptions.
- **P4 (hook shape).** `usage_log.record(kind, method, endpoint, status)` is called once per request sent:
  - in `_request` / `_request_multipart`, after each `client.request` (`rest`, then `rest_retry`), and in an `except httpx.HTTPError` that records `error` and re-raises;
  - in `auth.py`, after each request line, including every redirect hop in `_get_auth_code`.
  The auth endpoints are `oauth/authorize`, `oauth/token` (exchange and refresh) and `login`.
  - **Server-only (owner, 2026-12-08, review O1):** `record` does nothing until `usage_log.enable()` has been called. The server's `main()` calls it before startup enrichment. It is not called at import (`scripts/measure_descriptions.py` imports the server module), and it opens nothing. A script that only builds `BullhornAuth` / `BullhornClient` records nothing and creates no file.
- **P5 (endpoint family).** Strip the leading `/` and drop the query string. Replace each segment made only of digits or comma-separated digits with `{id}`. Keep at most 4 segments. A segment after the first is kept as written only if it has the shape of a Bullhorn name (a letter, then up to 39 letters, digits or underscores) and Bullhorn has accepted it (it was in a request that got a 2xx answer since the process started); otherwise it becomes `{other}`. Paths that are fixed text in the code (`oauth`, `login`, `resume`, `settings`) are kept as written. This is the rule after review M1 (cycle 1), m3 (cycle 2) and M1 (cycles 3 and 4): tool arguments reach the path (the entity, and the `search_notes` filter ID), and a rule that read Bullhorn's error answers did not hold. The cost: a failed request made before those names have succeeded in this process is stored with `{other}` in their place. Examples: `entity/Candidate/{id}`, `entity/Candidate/{id}/primarySkills`, `search/Candidate`, `query/CorporateUser`, `entityFiles/Candidate/{id}`, `meta/JobOrder`.
- **P6 (storage).** SQLite counter table as in CR51.
  - Path: `BULLHORN_USAGE_DB`, default `~/.local/state/bullhorn-mcp/api-usage.sqlite3`. Opened lazily on the first record, never at import; the env var is read per open so tests can redirect it.
  - Writes (as changed by review M2 and m4): `record` adds the count to an in-memory dict and then tries to write without waiting. A count added while another thread is writing is written by that thread, which looks again after it lets go of the connection (cycle 2 m1). A request thread makes at most 2 writes (cycle 3 m2); a count that arrives during its last write waits for the next request, report or exit. WAL, `busy_timeout=50` ms, an in-process lock around the connection. A write that fails puts its counts back; they go out with a later request (after a 1 second pause), before a report, or at exit. At most 10,000 distinct rows are held. The cached connection is opened with `check_same_thread=False`, because every tool call runs in a different AnyIO worker thread (the lock serialises use). Without it `sqlite3` raises on cross-thread use, `record` swallows the error, and the log would silently undercount.
  - Status is stored as text (`200`, `401`, `error`).
  - Any exception is swallowed. A fault is logged at WARNING on the `bullhorn_mcp.usage_log` logger once, and once more when writing works again.
  - The file is created mode 0600 before WAL is switched on, so the `-wal` and `-shm` files get the same mode (review m5).
- **P7 (report).** `usage_log.report(start_date, end_date, group_by, tz)` selects a UTC window one day wider than the local date range on each side, converts each stored hour to the zone with `zoneinfo` (tzdata is a dependency since CR49) and keeps the hours whose local date is in range, so DST is exact. The conversion is done once per distinct hour (review m3). `week` is the ISO week labelled `YYYY-Www`, `month` is `YYYY-MM`, `day` is `YYYY-MM-DD`, `hour` is `YYYY-MM-DD HH:MM`, the local start of the bucket (`HH:00` in whole-hour zones). Rows are capped at 1,000 with `truncated: true`. `tracking_started` is the earliest recorded hour in the same zone and form as an `hour` label, or null (review m2). `not_yet_saved` (held requests in the date range, cycle 2 m2) and `not_counted` appear only when non-zero (review m4).
- **P8 (admin gate).** `_usage_admin_error()` in server.py returns None or the `not_authorized` envelope:
  - `MCP_TRANSPORT` is `stdio`: allowed.
  - Otherwise the caller's `current_user()` must be in `BULLHORN_USAGE_ADMINS` (comma-separated, trimmed, lowercased, read per call). Unset, empty, or `(none)` refuses.
  Sprint 48 reuses this helper.
  - Review m7: this is the first access decision (not attribution) keyed on the `email` / `preferred_username` claims. Admins by email is owner-approved (CR51 assumption 2) and is unchanged; the README states who can change those claims.
- **P9 (tool args).** `get_api_usage(start_date: str | None = None, end_date: str | None = None, group_by: list[str] | str | None = None, timezone: str = "Europe/Dublin")`. A string `group_by` is one key or a comma-separated list (review m1). Defaults: `end_date` is today in `timezone`, `start_date` is `end_date` minus 6 days, `group_by` is `["day"]`. Invalid input gives an `invalid_argument` error envelope naming the bad value:
  - a date that is not `YYYY-MM-DD`;
  - start after end;
  - an unknown group key;
  - an unknown timezone.
  It is not added to `TOOL_ENTITY_MAP` (no entity).
- **P10 (test isolation).** An autouse fixture in `tests/conftest.py` sets `BULLHORN_USAGE_DB` to a per-test `tmp_path` file and resets the module's cached connection. Then no test, old or new, writes to the real database.
- **P11 (NFR-8).** Measure as in Sprint 46 P7 (offline `mcp.list_tools()`, no enrichment). Target: under +900 characters for `get_api_usage`.

### Tasks

Cite symbols, not line numbers (Sprint 46 learning).

#### T47.1 `call_context.py`
**Files:** `src/bullhorn_mcp/call_context.py` (new, LF). P1, P2.
**Tests** (`tests/test_call_context.py`, new, LF): `test_tool_default_none`, `test_current_user_from_email_claim_lowercased`, `test_current_user_falls_back_to_preferred_username`, `test_current_user_none_without_token`, `test_current_user_never_raises` (get_access_token raises), `test_submit_with_context_keeps_tool_in_every_worker` (4 workers, 8 tasks), `test_submit_with_context_new_context_per_task` (no RuntimeError under concurrency).

#### T47.2 `usage_log.py` record and storage
**Files:** `src/bullhorn_mcp/usage_log.py` (new, LF). P4 to P6. `tests/conftest.py` autouse fixture (P10).
**Tests** (`tests/test_usage_log.py`, new, LF): `test_endpoint_family_parametrised` (the P5 examples, query string dropped, comma id lists), `test_record_upserts_count`, `test_record_buckets_by_utc_hour`, `test_record_carries_user_and_tool_from_context`, `test_record_never_raises_on_sqlite_error`, `test_db_path_from_env`, `test_db_not_opened_at_import`, `test_parent_dir_created`, `test_concurrent_records_all_counted` (connection opened in one thread, written from several others; every count lands).

#### T47.3 Hooks in client.py and auth.py
**Files:** `src/bullhorn_mcp/client.py`, `src/bullhorn_mcp/auth.py` (CRLF), `src/bullhorn_mcp/duplicate_retrieval.py` (submit through `submit_with_context`).
**Tests** (append to `tests/test_usage_log.py`, respx): `test_request_records_rest`, `test_401_then_200_records_rest_401_and_retry_200`, `test_network_error_records_error_and_reraises`, `test_multipart_records_rest`, `test_auth_full_flow_records_each_request` (authorize, token, login), `test_auth_regional_redirect_counts_each_hop` (307 then code redirect = 2 authorize), `test_refresh_records_token_and_login`, `test_duplicate_retrieval_searches_attributed_to_tool` (more than one worker), `test_recording_failure_does_not_break_request` (SQLite failure inside `record` must not change the request's result), `test_auth_records_no_query_string_or_credentials` (the authorize URL and redirect `location` carry the username and password; stored endpoints are `oauth/authorize`, `oauth/token`, `login` only).

#### T47.4 Middleware
**Files:** `src/bullhorn_mcp/server.py` (P3).
**Tests** (`tests/test_server_cr51.py`, new, LF, in-memory `fastmcp.Client`): `test_middleware_sets_tool_name_during_call`, `test_middleware_resets_after_call`, `test_middleware_passes_result_unchanged`, `test_middleware_reraises_tool_exception`, `test_calls_outside_tools_record_none`, `test_user_recorded_from_bearer_token_over_http` (localhost streamable HTTP with `StaticTokenVerifier`, as in the Current state check: a tool's Bullhorn call is recorded with the token's email).

#### T47.5 `get_api_usage` tool (tool 45) and report
**Files:** `src/bullhorn_mcp/usage_log.py` (`report`), `src/bullhorn_mcp/server.py` (tool, `_usage_admin_error`), `README.md` (tool table, 45 tools, env table rows for `BULLHORN_USAGE_ADMINS` and `BULLHORN_USAGE_DB`, a short "API usage log" paragraph), `.env.example` (both, commented), `tests/test_server.py` (tool count 45).
**Tests** (`tests/test_server_cr51.py`): `test_report_group_by_each_key` (parametrised), `test_report_dublin_day_boundary_summer_and_winter`, `test_report_iso_week_label`, `test_report_multi_key_grouping`, `test_report_row_cap_truncated`, `test_report_tracking_started`, `test_report_empty_range_total_zero`, `test_default_range_last_7_days`, `test_invalid_date_start_after_end_group_key_timezone` (parametrised), `test_admin_allowed`, `test_non_admin_not_authorized`, `test_admins_unset_refuses_http`, `test_http_no_token_refused`, `test_stdio_allowed`, `test_admin_list_trimmed_case_insensitive`, `test_get_api_usage_makes_no_bullhorn_call`.

#### T47.6 End to end and live check
- E2E (`tests/test_server_cr51.py`): an in-memory client calls `get_job` (respx), then `get_api_usage(group_by=["tool","endpoint"])` as an admin shows `get_job` with `entity/JobOrder/{id}` and count 1.
- Live (owner present, read-only, dev machine with a temp `BULLHORN_USAGE_DB`): run the server over stdio, call `list_jobs` and `get_job` (51437), then `get_api_usage(group_by=["tool","endpoint","kind"])`. Counts must match the calls made, auth included on a cold start.
  - **PASSED 2026-12-08** (read-only, temp database, `MCP_TRANSPORT=stdio`). Driven in process with `fastmcp.Client(server.mcp)` and real credentials, not a stdio subprocess, so the middleware and tools ran exactly as served. An independent count of httpx request log lines to Bullhorn hosts gave 6; the report's `total` was 6. Rows: `list_jobs` had `oauth/authorize` 302, `oauth/token` 200, `login` 200 (cold start auth, attributed to the first tool that needed it), `meta/JobOrder` 200 and `search/JobOrder` 200; `get_job` had `entity/JobOrder/{id}` 200. User was `(none)` (no token on stdio). `get_api_usage` itself sent no request (count still 6 after it).
- After deploy (owner): set `BULLHORN_USAGE_ADMINS` on the box and restart. Run one tool in claude.ai, then ask for today's usage by user and tool: the admin's address and that tool appear. A non-admin colleague (if available) gets `not_authorized`.

### Verification

- [x] Full suite green (`.venv/bin/pytest -q`: 1821 passed at the build, 1943 passed after review cycle 4's fixes, 2026-12-08, and after cycle 5's fixes, 2026-12-09); prior E2E suites still pass.
- [x] The real `~/.local/state/bullhorn-mcp/api-usage.sqlite3` is not created or changed by the test run (P10 holds). Checked 2026-12-08: the file did not exist before the suite and does not exist after it, nor after the live check.
- [x] NFR-8 delta recorded (P11): `get_api_usage` adds 511 characters (description 227, argument descriptions 284), against a target of under 900. Offline `mcp.list_tools()` total of descriptions plus argument descriptions went from 33,525 (44 tools) to 34,036 (45 tools). After the review fixes (2026-12-08): 580 characters (description 255, argument descriptions 325), total 34,105.
- [x] README and `.env.example` updated; tool count 45 everywhere.
- [x] Local commit `feat: CR51 Bullhorn API call usage log (Sprint 47)`; no push. Tag v0.0.62 after the review cycle passes. (Pushed and tagged v0.0.62 2026-12-09 after the clean cycle 6.)

### Build notes (2026-12-08)

Built as planned: `call_context.py`, `usage_log.py` and the conftest fixture first, then two parallel Sonnet subagents split by file (hooks in `client.py`, `auth.py`, `duplicate_retrieval.py`; middleware, tool, docs and server tests), then integration and the live check.

Choices made during the build, for the reviewer:
- **Auth requests that raise are counted too.** P4 named the `except httpx.HTTPError` only for `client.py`. CR51 says any request that raises before a response is counted with status `error`, so the four `auth.py` sites record `error` and re-raise as well.
- **The 401 is recorded before the refresh.** `_refresh_after_401` can raise; recording first keeps the 401 in the log.
- **Auth endpoints are string literals** (`oauth/authorize`, `oauth/token`, `login`). In `_get_auth_code` the URL becomes the redirect `location`, which carries the username and password, so the endpoint is never derived from it. `test_auth_records_no_query_string_or_credentials` also reads the raw database and WAL bytes.
- **`hour_utc` format is `YYYY-MM-DDTHH:00Z`.** It sorts as text, so range filters and `MIN()` work. `tracking_started` returned it as stored (UTC) at the build; since review m2 it is converted to the report's timezone.
- **`report` selects a UTC window padded by a day each side**, converts each hour to the chosen zone and keeps those whose local date is in range. `total` is computed before the 1,000 row cap. The `truncated` key appears only when rows were cut.
- **Hour labels are `YYYY-MM-DD HH:MM` of the local bucket start.** That is `HH:00` in every whole-hour zone (Dublin included) and stays correct in half-hour zones. On the autumn clock change two UTC hours share one local label and are added together.
- **A failed write drops the cached connection**, so the next request reopens it; a fault is not sticky. (Review M2: a locked database now keeps the connection, and the count is held, not lost.)
- **The test fixture also redirects the default path**, not only the env var, in case a test clears the environment.
- **`get_api_usage` checks the admin gate before validating arguments.** FastMCP checks argument types against the schema before the tool runs, so a refused caller who sends a wrong type (a number for a date, say) gets a schema error first; a wrong value of the right type gets `not_authorized` (review m1). A database read failure returns a `usage_log_unavailable` envelope (a new error name). An empty `group_by` list means the default. Dates outside 2000 to 2100 are `invalid_argument`: years at the edge of the calendar overflowed the date arithmetic and came back as `usage_log_unavailable` (found before the commit, fixed, 4 cases added).
- **The localhost HTTP test starts uvicorn with `ws="none"`**, so the suite stays free of the `websockets` deprecation warnings uvicorn otherwise prints.
- **The admin gate bypass is the exact value `stdio`** of `_transport_mode` (the variable `_build_auth` uses). `(none)` is refused before the list is read.
- **Tool attribution of cold-start auth:** the auth requests are attributed to whichever tool first needed a session (seen in the live check). Requests at startup (enrichment) record tool `(none)`.

Noticed, not changed:
- `report` reads under the same lock `record` uses, so a report over a very long range briefly holds up counting (requests wait, none are lost). (Changed by review M2: requests no longer wait. Counts made during the read are held in memory and written after it.)
- `tracking_started` is a UTC hour while the rows are in the chosen timezone. (Changed by review m2: it is now in the chosen timezone.)
- Any process that imports the client now records, so read-only live scripts on a dev machine create and fill a usage database in that machine's home directory unless `BULLHORN_USAGE_DB` is set. (Changed by the owner, review O1: recording is off unless the server's `main()` switches it on.)
- The main server test file still cannot be named in a shell command on the dev machine (privacy plugin, m12); its two-line change (tool count 45, `get_api_usage` registered) was made with the Edit tool and ran in the full suite.

### Review (2026-12-08 to 2026-12-09, 6 cycles; stopped at the safety valve after cycle 5, resumed by the owner, clean at cycle 6, pushed, tagged v0.0.62)

**Owner's Step 0 decision:** fix all MINOR issues, including those raised by later cycles; dismiss nothing. Reviewers: cycle 1 Fable, cycles 2 and 3 Opus, cycles 4 and 5 Fable, each a fresh subagent.

**State at the stop:** HEAD `ef97af1` plus this docs commit, all local. Nothing pushed, no v0.0.62 tag. 1,943 tests pass. Cycle 5 found no CRITICAL and no MODERATE, but 6 minors, and under the owner's decision minors must be fixed, so the 5-cycle valve applies. The 6 minors are not fixed: a fix would be unreviewed.

**Cycle 1 (`4941b99`, the build): 0 CRITICAL, 2 MODERATE, 13 MINOR. Fixed in `c165877`.**
- M1 caller text stored in the `endpoint` column: non-name segments became `{other}` (rule replaced again in cycles 2 to 4).
- M2 `record` waited 5 s on a locked database and lost the count: counts are now added in memory and written without waiting (50 ms busy timeout); a failed write keeps them for later.
- m1 string `group_by` bypassed the envelope: a string is now one key or a comma-separated list.
- m2 `tracking_started` in UTC: now in the report's zone, same form as an `hour` label.
- m3 report cost per row: time labels worked out once per hour (measured on 503,700 rows: 8.9 s to 1.7 s).
- m4 one WARNING per request during a fault: one per fault; the report shows `not_yet_saved` / `not_counted`.
- m5 database file mode: created 0600 before WAL is switched on.
- m6 `client.py` / `auth.py` imported FastMCP: `call_context` imports it on use.
- m7 admin gate keyed on `email`: unchanged (owner-approved, CR51 assumption 2); the README now states the trade-off.
- m8 outside-tools test: now sends a real client request with no tool and no token.
- m9 E2E under the stdio bypass: new E2E over real HTTP with bearer tokens against `server.mcp`, admin and non-admin.
- m10 unclosed test connection, m11 test port race (pre-bound socket handed to uvicorn), m12 mid-file imports and duplicated helpers, m13 plan P7 text: fixed.
- **O1 (owner, 2026-12-08, added during the run): recording is server-only.** `usage_log.enable()` in `main()`; off by default. Covered by cycles 2 to 5.

**Cycle 2 (`c165877`): 0 CRITICAL, 0 MODERATE, 7 MINOR. Fixed in `2ecd0ff`.**
- m1 counts held during normal concurrent use: the writing thread looks again after it lets go of the connection.
- m2 `not_yet_saved` not limited to the date range: now counts only held requests in range.
- m3 made-up name-shaped entity still stored: entity stored as `{other}` when Bullhorn answered "unknown entity" (replaced in cycle 4).
- m4 `group_by` description, m5 stale build notes, m6 stale test count, m7 helpers imported from another test module (moved to `tests/conftest.py`): fixed.

**Cycle 3 (`2ecd0ff`): 0 CRITICAL, 1 MODERATE, 2 MINOR. Fixed in `53217b0`.**
- M1 the unknown-entity check missed `errors.badCommand` (Bullhorn's answer to `jane_doe`), and the tests mocked answers Bullhorn does not give: key added, bodies corrected (replaced in cycle 4).
- m1 an echoed field name could hide a real entity: the key compared whole (removed in cycle 4).
- m2 the writing request thread had no limit: at most 2 writes per request.

**Cycle 4 (`53217b0`): 0 CRITICAL, 1 MODERATE, 3 MINOR. Fixed in `ef97af1`.**
- M1 on `errors.badCommand` the real entity was hidden and the caller text kept (`search_notes` puts an unchecked filter ID in the path): the answer-reading rule was removed. A name is now stored only once Bullhorn has accepted it in a 2xx request in this process (P5). `client.py` is back to its build state.
- m1 documents understated when a real entity becomes `{other}`, m2 file-endpoint comment and test body, m3 stale `_unknown_entity` docstring: the text and code they describe were removed.

**Cycle 5 (`ef97af1`): 0 CRITICAL, 0 MODERATE, 6 MINOR. Stopped at the safety valve; fixed 2026-12-09 in `f634448` after the owner's decisions below, no behaviour change.**
- m1: a 2xx on a fixed path adds its words (`token`, `parseToCandidate`, `fileTypeList,clientCorporationFileTypeList`) to `_accepted_names`; the comment says the set only holds real Bullhorn names. Not private data.
- m2: `test_e2e_caller_text_in_a_tool_argument_is_not_stored` shares one database across its three failure modes, so rounds 2 and 3 prove less than round 1.
- m3: the README states the rule without the fixed-path exception.
- m4: CR51.md dropped the "not probed on PUT or POST" note while the claim became absolute. The rule rests on Bullhorn never answering 2xx to a path with a made-up name (the reviewer's read-only GETs found none).
- m5: the E2E docstring says `errors.badCommand` is the live answer to all its paths; `/search/SecretCo` gets `errors.searchUnknownEntity`.
- m6: PRD FR-25 / US-57 do not mention `{other}` or the cost of the new rule (a failed request before its names have succeeded in the process is stored as e.g. `search/{other}`). PRD.md was not changed at the stop: this is the owner's wording.
- Fixes (2026-12-09): m1 the comment above `_accepted_names` and the `endpoint_family` docstring now say fixed-path words are added too and a caller word equal to an accepted one is stored (code unchanged); m2 each failure mode writes to its own database and the round's status set is asserted (`{"200", "400" | "500" | "error"}`); m3 README states the fixed-path exception; m4 CR51.md states the one assumption (no 2xx for a made-up name), the cycle 5 GET probes, and that PUT, POST and DELETE were not probed; m5 the E2E docstring no longer names a live answer (the 400 body is a stand-in the rule never reads); m6 PRD FR-25 gained one bullet and US-57 one sentence (owner decision 1).

**Owner decisions (2026-12-09), answering the questions below:**
1. The cycle 4 endpoint rule is accepted. PRD FR-25 / US-57 amended to say so, including its cost (a failed request for a name not yet accepted since startup shows as e.g. `search/{other}`). The owner cares mainly about the total count; the breakdown detail matters much less, so no machinery is added to the rule.
2. The safety valve is overridden for one more cycle: fix cycle 5's m1 to m6, then run cycle 6 (Fable). If cycle 6 has no CRITICAL and no MODERATE, push and tag v0.0.62; its MINOR findings are logged only, not fixed. If it has any CRITICAL or MODERATE, stop without fixing or pushing.
3. `search_notes` putting `entity_filter["id"]` in the request path unchecked: to be raised as a separate CR after CR52 (owner, 2026-12-09). Not fixed in this sprint.

**Cycle 6 (`f634448`, Fable): 0 CRITICAL, 0 MODERATE, 4 MINOR. Clear to push. Minors LOGGED, not fixed (owner decision 2).**
- m1: README "What is stored" still lists "a made-up name" as always `{other}`, without the "equals an accepted word" case that CR51.md, the comment and the docstring now state. Not private data. Fixed 2026-12-09 in `e1fbaea` (Sprint 48 review, owner item O1).
- m2: this Review sub-heading still said STOPPED while the status row and sprint heading had changed (updated by this docs commit as part of closing the sprint).
- m3: the new FR-25 bullet says "a name in the endpoint path"; the rule covers segments after the first (the first, e.g. `search`, is always kept, as its own example shows). Fixed 2026-12-09 in `e1fbaea` (Sprint 48 review, owner item O1).
- m4: CR51.md's status line says FR-25 / US-57 were amended, but the CR's summary copy of them further down is unchanged. Nothing is contradicted. Fixed 2026-12-09 in `e1fbaea` (Sprint 48 review, owner item O1).

**Questions for the owner (answered 2026-12-09, above):**
1. Accept the endpoint rule from cycle 4 (names stored only after a 2xx in this process; failures before that show `{other}`), and amend FR-25 to say so (m6)? Or prefer another trade-off?
2. Fix cycle 5's m1 to m5 and run a sixth review, or accept them as logged and push?
3. `search_notes` passes `entity_filter["id"]` into the request path without checking it is a number (found by cycle 4, outside this sprint). Follow-up CR?

**Learnings:**
- Trace every value that reaches a request path to its tool argument before designing a rule about "caller text". The entity was assumed to be the only one; the `search_notes` filter ID was not checked and cost two cycles.
- Do not build on Bullhorn's error answers. Four answer forms were found for "unknown entity" across cycles 2 to 4 (`errors.unknownEntity`, `errors.searchUnknownEntity`, `errors.badCommand`, `errors.invalidEnumParam`), each by a later reviewer's live probe. A rule that needs only "did Bullhorn answer 2xx" held.
- A mock body is a live-API claim. Capture the whole live answer for the exact path being mocked (a truncated print hid `errors.invalidEnumParam`).
- With "fix all minors", prose is the main source of new findings. State a rule once in the code and keep the other documents to one sentence.
- Cycles 5 and 6 found only wording drift between copies of one rule (code comment, docstring, CR, README, PRD, plan). Each copy edited in one place left another behind. When a rule changes, grep every copy of it in the same edit.
- A rule built on Bullhorn's behaviour needs its assumption written next to it, with what was and was not probed (cycle 5 m4).
- When a loop converges on prose only, ask the owner whether the remaining minors are worth another cycle; here the owner chose one more cycle with its minors logged.
- Live read-only checks during the review: `main()`-enabled recording counted startup and tool requests (temp database); a client-only script created no file; the real `~/.local/state/bullhorn-mcp/api-usage.sqlite3` was never created.

### Expected test count after Sprint 47

Previous: 1,705 (Sprint 46). Planned: about 7 (T47.1) + 9 (T47.2) + 10 (T47.3) + 6 (T47.4) + 16 (T47.5, parametrised cases count separately) + 1 (T47.6), about 47. **Actual at the build (measured 2026-12-08): 1,821 passing, 0 failing, 116 added.** By file: `tests/test_call_context.py` 9, `tests/test_usage_log.py` 46 (25 storage, 21 hooks), `tests/test_server_cr51.py` 61. **After review cycle 4's fixes (measured 2026-12-08): 1,943 passing, 0 failing, 238 added.** By file: `tests/test_call_context.py` 9, `tests/test_usage_log.py` 158, `tests/test_server_cr51.py` 71. Parametrised cases account for most of the gap to the estimate. **Final, after review cycle 5's fixes (measured 2026-12-09): 1,943 passing, 0 failing** (cycle 5's fixes changed one test, added none). Tagged v0.0.62.

## Sprint 48: CR52 Amplify-equivalent activity estimate and `get_amplify_estimate` - COMPLETE 2026-12-09, reviewed (4 cycles), tagged v0.0.63, not deployed

**Change request:** CR52.md (APPROVED 2026-12-08; assumptions 1 to 6 approved; Outreach left out)
**PRD requirement:** FR-26; NFR-8 (one new tool)
**User stories:** US-58
**Dependency:** Sprint 47 tagged (v0.0.62): uses `call_context.py`, `_CallContextMiddleware` and `_usage_admin_error`. Never reads `usage_log`.
**Risk:** Medium. Part B reads live Bullhorn data whose shape was sampled on one 30-day window. The Teams and duplicate-copy rules are heuristics: a meeting whose location and description both lack a Teams marker is missed. Tool count 45 to 46 (NFR-8).

### Current state (verified by code search and read-only live checks, 2026-12-08)

Nothing in CR52 is implemented: no `amplify_log`, `get_amplify_estimate` or `BULLHORN_AMPLIFY_DB` in `src/`.
- `update_job` and `update_record` each send one payload to `client.update(entity, id, resolved)`. `update_record` may add a computed `name` and may return an error envelope (company reassignment) before writing; `update_job` may return `invalid_start_date` before writing.
- `shortlist_candidate` returns `format_response(result)` from the create path (`duplicate: true` when it already existed). `shortlist_candidates` returns per-candidate results with `status` `created`, `duplicate` or `error`.
- **Tool errors take two forms:** a string starting `ERROR:` and a JSON object with a top-level `error` key.
- **Live Appointment (read-only, 2026-12-08, last 30 days):**
  - **Copies:** Outlook sync stores a parent row carrying `candidateReference` / `clientContactReference` and `guests`, plus one child copy per Bullhorn attendee. A child has `parentAppointment` set, no references, and the same `appointmentUUID`.
  - **Counts:** 621 appointments; 282 with a Teams marker (location contains "teams", in several languages, or the description contains `teams.microsoft.com`); 136 of those with a candidate or contact reference, 135 distinct UUIDs.
  - **Owners:** `owner` is null on 5 of them.
  - **Query syntax:** `parentAppointment IS NULL` in `/query` returns 0 rows on this tenant, so it cannot be used. `(candidateReference IS NOT NULL OR clientContactReference IS NOT NULL)` works (405 rows over 30 days, before the Teams filter).
- **Recurring meetings (read-only, last 90 days):** of 281 qualifying Teams rows, none has `recurrenceType` or `recurrenceStyle` set, and the same subjects recur on different dates (up to 10 times). Each occurrence is its own row, so a weekly call counts once per week as intended.
- **Paging:** `/query/Appointment` with `orderBy=id` paged by 500 returned 961 rows with 961 distinct ids over 90 days.
- **Live Sendout:** `/query/Sendout` on `dateAdded` works; 180 in 30 days. Fields include `user`, `candidate`, `clientContact`, `jobOrder`.
- **Live CorporateUser:** `/query/CorporateUser` with `id IN (...)` returns `email`.

### Decisions and assumptions

- **P1 (own log).** `src/bullhorn_mcp/amplify_log.py` (LF) has its own SQLite file: `BULLHORN_AMPLIFY_DB`, default `~/.local/state/bullhorn-mcp/amplify-activity.sqlite3`. It uses the same lazy-open, WAL, lock, `check_same_thread=False` and never-raise mechanics as `usage_log`, written separately (no shared storage helper), so the two logs can change independently. Table `events(ts_utc, user, tool, kind, ok, fields, job_id)`, where `kind` is `call`, `fields` or `match`. Kept indefinitely.
- **P2 (Chat events).** `_CallContextMiddleware.on_call_tool` appends one `call` event after the tool returns:
  - `ok=0` when the result text starts with `ERROR:` or parses as a JSON object with a top-level `error` key;
  - on an exception, `ok=0` and the exception is re-raised.
  Chat counts only `ok=1` (FR-26) and only real users: user `(none)` (stdio, no token) is not counted. `get_api_usage` and `get_amplify_estimate` themselves are not recorded, so an admin checking usage doesn't count as an active consultant.
- **P3 (Enrich Standard events).** After a successful `client.update`, `update_job` and `update_record` call `amplify_log.record_fields(len(payload))`, where `payload` is exactly the dict sent (including a computed `name` and a normalised `startDate`). Nothing is recorded on an error envelope or exception.
- **P4 (Match events).** An event is recorded when a call creates at least one new JobSubmission, one row per call with its `job_id`:
  - `shortlist_candidate`: the result is not `duplicate: true`;
  - `shortlist_candidates`: at least one result has `status == "created"`.
  A duplicate means the candidate was already shortlisted, so the MCP matched nothing new. Match counts distinct (job, local day), assumption 1.
- **P5 (Transcribe).** `/query/Appointment`, paged by 500 with `orderBy=id`, deduplicated by `id` across pages:
  - **Filter:** `dateBegin >= start AND dateBegin < end AND dateEnd < now AND isDeleted = false AND (candidateReference IS NOT NULL OR clientContactReference IS NOT NULL)`, with fields `id,appointmentUUID,location,description,dateBegin,dateEnd,owner`.
  - **Teams marker, client-side:** `location` contains `teams` (case-insensitive) or `description` contains `teams.microsoft.com`.
  - **Dedupe:** by `appointmentUUID`; a null UUID falls back to `id`.
  - **Activities:** `0` if under 5 minutes, else `ceil(minutes / 30)`.
  - **Day and user:** the local date of `dateBegin`; the user is `owner.id`, mapped to email (P7), and a null owner is `(unknown)`.
- **P6 (Present).** `/query/Sendout` with `dateAdded` in range, paged by 500 with `orderBy=id` and deduplicated by `id`, fields `id,dateAdded,user`. Each counts 2, on the local date of `dateAdded`, for `user.id`, mapped to email.
- **P7 (user join).** One `/query/CorporateUser` with `id IN (...)` (batched by 100), fields `id,email`, lowercased. An id with no email reports as `user:<id>`. Part A users are already emails.
- **P8 (tool).** `get_amplify_estimate(start_date=None, end_date=None, group_by=None, timezone="Europe/Dublin")`.
  - **Defaults and validation:** the same defaults and validation as `get_api_usage`, except `group_by` keys are `day`, `week`, `month`, `user` (default `["month"]`).
  - **Rows:** `{<keys>, chat, enrich_standard, match, transcribe, present, total}`. `enrich_standard` is rounded to 4 decimals in output only; totals are computed before rounding.
  - **Also returned:** a `totals` row, `mcp_tracking_started` (earliest Part A event or null), and a fixed `notes` list (not counted: Enrich Advanced, Audit, Screen, Outreach, Live Transcribe; Chat sees only MCP tool use; Transcribe uses scheduled length; meetings with no organiser appear as `(unknown)`; Part A has no data before `mcp_tracking_started`).
  - **Admin gate:** `_usage_admin_error()`.
  - **Bullhorn errors:** a Part B failure returns `bullhorn_error` with the message; nothing is partially reported.
- **P9 (range limit).** Part B can page many rows over long ranges, so the range is capped at 366 days. Longer ranges give `invalid_argument`.
- **P10 (test isolation).** The conftest autouse fixture also sets `BULLHORN_AMPLIFY_DB` to `tmp_path`.

### Tasks

#### T48.1 `amplify_log.py` storage and events
**Files:** `src/bullhorn_mcp/amplify_log.py` (new), `tests/conftest.py` (P10).
**Tests** (`tests/test_amplify_log.py`, new, LF): `test_record_call_ok_and_failed`, `test_record_fields_count`, `test_record_match_job`, `test_never_raises_on_sqlite_error`, `test_db_path_from_env`, `test_not_opened_at_import`, `test_separate_file_from_usage_log`, `test_concurrent_writes`.

#### T48.2 Event hooks
**Files:** `src/bullhorn_mcp/server.py`: middleware `call` events (P2), `update_job` / `update_record` (P3), `shortlist_candidate` / `shortlist_candidates` (P4).
**Tests** (`tests/test_server_cr52.py`, new, LF): `test_call_event_ok`, `test_call_event_error_string`, `test_call_event_error_envelope`, `test_call_event_on_exception_reraised`, `test_usage_tools_not_recorded`, `test_update_record_records_sent_field_count_including_name`, `test_update_record_reassignment_error_records_nothing`, `test_update_job_records_fields`, `test_update_job_invalid_start_date_records_nothing`, `test_shortlist_created_records_match`, `test_shortlist_duplicate_records_nothing`, `test_shortlist_candidates_any_created_records_one`, `test_shortlist_candidates_all_duplicate_records_nothing`.

#### T48.3 Part B readers
**Files:** `src/bullhorn_mcp/amplify_log.py` or a new `amplify_estimate.py` (builder's choice; one module owns the arithmetic).
**Tests** (respx): `test_transcribe_teams_by_location_any_language`, `test_transcribe_teams_by_description_link`, `test_transcribe_non_teams_excluded`, `test_transcribe_dedup_by_uuid`, `test_transcribe_blocks_parametrised` (4 min 0, 5 min 1, 30 min 1, 31 min 2, 60 min 2, 61 min 3), `test_transcribe_future_excluded_by_query`, `test_transcribe_null_owner_unknown`, `test_transcribe_paging` (asserts `orderBy=id`; a row repeated across pages counts once), `test_present_two_per_sendout`, `test_present_paging`, `test_user_join_maps_ids_to_email`, `test_user_join_missing_email`, `test_query_where_has_no_parentappointment_is_null` (pins the live finding).

#### T48.4 `get_amplify_estimate` tool (tool 46) and arithmetic
**Files:** `src/bullhorn_mcp/server.py`, `README.md` (tool table, 46 tools, `BULLHORN_AMPLIFY_DB` env row, short "Amplify estimate" paragraph naming the mapping), `.env.example`, `tests/test_server.py` (tool count 46).
**Tests** (`tests/test_server_cr52.py`): `test_chat_two_per_distinct_user_day`, `test_chat_ignores_failed_calls`, `test_chat_excludes_none_user`, `test_match_distinct_job_day`, `test_enrich_fractional_and_rounded_output_only`, `test_group_by_user_merges_part_a_and_b`, `test_group_by_day_week_month`, `test_dublin_day_boundary`, `test_totals_row`, `test_notes_and_tracking_started`, `test_range_over_366_days_refused`, `test_bullhorn_error_no_partial`, `test_admin_gate_reused` (non-admin refused, stdio allowed).

#### T48.5 End to end and live check
- E2E (`tests/test_server_cr52.py`): an in-memory admin client runs `shortlist_candidates` (2 created, one job) and `update_record` (3 fields), with respx for Appointment/Sendout/CorporateUser. Then `get_amplify_estimate(group_by=["user"])` shows Chat 2, Match 1, Enrich 0.0006, plus the mocked Transcribe and Present (the US-58 acceptance).
- Live (read-only, dev machine, stdio): `get_amplify_estimate` for the last 30 days, grouped by user. Transcribe is about 135 meetings' worth of blocks, Present 360, and Chat, Match and Enrich are 0 on a fresh DB. Check two or three users' figures against Bullhorn by hand.
  - **NOT RUN 2026-12-09:** Bullhorn auth answered "Failed to get auth code. Status: 200", the sign that the IP is not whitelisted. The dev machine's public IP was 78.152.210.16; the whitelisted dev IP is 109.77.56.120 (added 2026-12-08). The hand check of users' Transcribe and Present figures was not run either. To run once the IP is allowed: `BULLHORN_AMPLIFY_DB=<temp file> MCP_TRANSPORT=stdio`, call `get_amplify_estimate` through `fastmcp.Client(server.mcp)` for the last 30 days with `group_by=["user"]`, expect Transcribe about 135 meetings' worth of blocks (`totals.transcribe_meetings` about 135), Present about 360, Chat/Match/Enrich 0.
  - **RUN 2026-12-09 (read-only, temp `BULLHORN_AMPLIFY_DB` and `BULLHORN_USAGE_DB`, `MCP_TRANSPORT=stdio`): every live read verified and the hand check equal, but one OPEN ITEM on the Transcribe rule (below), so the Verification line stays unticked.** Sign-in worked from 78.152.210.16 (the address recorded above as refused); the whitelist now allows it. Driven in process with `fastmcp.Client(server.mcp)` and real credentials; the script called `usage_log.enable()` and `amplify_log.enable()` itself, as `main()` does (not through `main()`). Nothing was written to Bullhorn: the runs that enabled usage recording show only GETs plus the auth `oauth/token` POST in the temp usage DB, and the other diagnostic scripts called only `query_with_meta` and `get_amplify_estimate`. The real `~/.local/state/bullhorn-mcp/` held only `match-log` before and after.
    - **Figures, 2026-11-10 to 2026-12-09, Europe/Dublin:** totals Chat 0, Enrich 0.0 (0 fields), Match 0, Transcribe 240 (`transcribe_meetings` 132), Present 348 (174 Sendouts), total 588.0. `group_by=["user"]` gave 12 rows (11 users plus `(unknown)`, 5 meetings, 6 blocks); `["month"]` 2 rows (2026-11: 158 / 94 / 264; 2026-12: 82 / 38 / 84); `["day"]` 22 rows. Totals identical across the three groupings. `mcp_tracking_started` null and `notes` the six fixed lines. Against 2026-12-08's expectation (about 135 meetings, Present 360): 132 and 348, similar as expected for a window moved a day.
    - **Recording on:** the two report tools record nothing (P2), so the temp amplify DB was not created by them. One read-only `get_job` 51437 then created it with one `call` event, user `(none)`, `ok=1`; the next report gave `mcp_tracking_started` 2026-12-09 11:18 and Chat still 0 (stdio user is not counted, P2).
    - **Requests per report (temp usage DB):** Appointment 2 (one page of 397 rows plus the empty page), Sendout 2 (174 rows plus the empty page), CorporateUser 1 (only with `user` grouping); a cold start adds the 3 auth requests.
    - **Hand check (own script on raw rows: only the `dateBegin` range in the where clause, every other filter applied client-side, one `now` cutoff bracketing the tool call):** all 12 rows equal the tool's (Transcribe / meetings / Present): sarahk@ 105 / 37 / 44, paul@ 33 / 22 / 50, `(unknown)` 6 / 5 / 0; totals 240 / 132 / 348. It applies the same UUID rule, so it confirms the implementation, not that the rule fits the data (see the open item). No qualifying UUID had more than one row. A window ending in the past (2026-11-10 to 2026-11-30) also matched a raw read cut client-side at that midnight: Present 264, Transcribe 158, 94 meetings.
    - **Other real-data observations (no action):** 644 Appointments in the window, 28 soft-deleted (4 of them Teams with a reference, none counted); 18 with null `owner`. Teams marker among the 397 referenced ended rows: location and description 114, description only 18, location only 0; every counted row has a `teams.microsoft.com` link; 1 Google Meet meeting is correctly left out; 2 qualifying meetings had not ended yet. Durations of counted meetings: 5-30 min 86, 30-60 30, 60-120 5, 120-240 11, none over 240, no all-day (`isAllDay` false on all), none under 5 minutes. Requesting a to-many field (`guests`) caps a `/query` page at 200 rows; the reader requests none, and it moves on by rows returned anyway.
    - **CLOSED 2026-12-09 by CR54 (Sprint 49; T49.9 passed: November 2026 Transcribe 183 / 114 to 132 / 103 with 6 Dax invites left out; this user's 30-day row 105 / 37 to 33 / 24). Was: OPEN ITEM T48.5-O1 (owner to decide before deploy; no code changed): same-slot Teams meetings are counted once per row.** Symptom: one user (sarahk@, owner id 18) has two Friday 13:00 slots (2026-11-27 and 2026-12-04), each stored as 5 Appointments with the same subject and start, 180 to 210 minutes, each with its own `appointmentUUID` and its own Teams join link, created between 2026-10-15 and 2026-12-03 (three of them within minutes on 2026-10-15), each linking a different candidate/contact pair. They count as 10 meetings and 69 blocks. Counted once per slot: Transcribe 240 to 185, meetings 132 to 124, that user 105 to 50. Suspected cause (unproven: Bullhorn cannot show which invites actually ran): one session booked as a separate Teams invite per attendee, so the UUID dedupe (P5) cannot see they are one meeting, while Amplify would transcribe at most one. Over 90 days these two slots are the only same-start, same-subject clusters. Wider measure, same-owner overlapping meetings: 10 clusters / 26 rows in 30 days (66 extra blocks if each cluster counted once, 55 of them from the two slots), 11 clusters in 90 days (67 extra). Smaller second case: 2 rows with the same Teams join link but different UUIDs (1 meeting, 1 block extra). Options for the owner: accept the per-row rule (document it in `NOTES`), or a CR to dedupe by Teams join link and/or by owner + start + subject.
      - **Decided by the owner 2026-12-09: CR54** (planned in Sprint 49, v0.0.64). The 10 rows are Dax Restaurant lunch invites, not calls: meetings with Dax in the subject are left out, and one organiser's overlapping meetings count once. This item closes when T49.9 passes; the Verification line below stays unticked until then.
- After deploy (owner): a shortlist to test job 51437 in claude.ai (with the owner's approval, on the live test records only), then the admin sees Chat and Match for today.

### Verification

- [x] Full suite green; Sprint 47 tests pass (`.venv/bin/pytest -q`: 2064 passed, 2026-12-09; `tests/test_server_cr51.py` 71 passed). Not unchanged: `tests/test_server_cr51.py` changed its import of the HTTP helper (D9) and four unused imports; no Sprint 47 test body or assertion changed. `get_api_usage` validation moved into `_parse_report_args` (D6).
- [x] **T48.5 live check: RUN 2026-12-09; closed by CR54 when T49.9 passed 2026-12-09** (November 2026 Transcribe 132 / 103 meetings, `transcribe_dax_excluded` 6, tool equal to an independent recount for every grouping; see Sprint 49 Build notes). Every Part B read verified live and the hand check equal (see T48.5); open item T48.5-O1 (same-slot Teams meetings counted once per row, 55 of 240 Transcribe blocks in the 30-day window) was decided by the owner 2026-12-09 as CR54 (Sprint 49) and closed when T49.9 passed. (Earlier the same day: NOT RUN, IP not whitelisted.)
- [x] `amplify_log` never imports `usage_log`, and vice versa (`grep`; also pinned by AST import checks in `tests/test_amplify_log.py` and `tests/test_server_cr52.py`).
- [x] The real `~/.local/state/bullhorn-mcp/amplify-activity.sqlite3` is not created by the test run (P10 holds; checked before and after the full suite, 2026-12-09).
- [x] NFR-8 delta recorded: `get_amplify_estimate` adds 565 characters (description 274, argument descriptions 291), target under 900. Offline `mcp.list_tools()` total of descriptions plus argument descriptions went from 34,105 (45 tools) to 34,670 (46 tools).
- [x] README and `.env.example` updated; tool count 46 everywhere.
- [x] Local commit `feat: CR52 Amplify-equivalent activity estimate (Sprint 48)`; no push. Tag v0.0.63 after the review cycle passes. (Pushed and tagged v0.0.63 2026-12-09 after the clean cycle 4.)

### Build notes (2026-12-09)

Built with `amplify_log.py`, its tests and the conftest fixture written first by the integrator (interface frozen), then two parallel Sonnet subagents split by file (`amplify_estimate.py` and its tests; server.py hooks, tool, docs and server tests), then integration, the E2E test and checks.

**Deviations from the plan, for the reviewer:**
- **D1 `amplify_log` storage (P1).** P1 said "the same lazy-open, WAL, lock, `check_same_thread=False` and never-raise mechanics as `usage_log`". Sprint 47's review changed those mechanics after the plan was written, so `amplify_log` was built against the reviewed version, with its own code (no shared helper, no import either way):
  - Kept, so Sprint 47's findings do not come back: an event is added to an in-memory list and written without waiting (non-blocking lock, 50 ms busy timeout), so no tool call waits on or fails because of the log (cycle 1 M2); a failed write puts the events back and a 1 s pause follows; the writing thread looks again once after releasing the connection (cycle 2 m1, at most 2 writes); one WARNING per fault and one on recovery (cycle 1 m4); the file is created 0600 before WAL (m5); off until `enable()` (O1); events flushed at exit.
  - Left out, because an append-only event table does not need them: the UPSERT, the endpoint and accepted-name machinery, `not_yet_saved`. Instead `read_events` returns the stored rows plus any events still held in memory, so a report's totals are right even while the file cannot be written. Held events are capped at 10,000; drops are counted and appear as `not_counted` only when non-zero.
  - **The middleware runs on the event loop**, not a worker thread (unlike the update and shortlist hooks), so it only holds the event (`record_call(..., write=False)`) and schedules `amplify_log.flush` with `run_in_executor` without awaiting it. The loop never waits on SQLite and the response is not delayed.
- **D2 stored columns hold no free caller text.** `tool` on `call` events is stored only when `mcp.get_tool(name)` finds a registered tool (checked: FastMCP 3.2.4 runs `on_call_tool` for unknown names, which then raise NotFoundError); `fields` and `match` events pass a literal tool name from server.py. `job_id` and `fields` are stored only as positive ints (bool refused), else the event is dropped. `kind` comes from module constants. `user` is `call_context.current_user()`, as in CR51.
- **D3 Match per user.** Match is distinct (job, local day). With `group_by` including `user`, two users shortlisting to one job on one day would make the rows add up to more than the total. Each (job, day) is attributed to the user of its earliest event, so the rows always add up to `totals`, and `totals` is the same for every `group_by` (tested). Owner priority: totals right, breakdown detail secondary.
- **D4 extra output columns.** Rows and `totals` also carry `enrich_standard_fields` (raw fields written; US-58 says "Enrich Standard 3 fields (0.0006 activities)") and `transcribe_meetings` (meetings counted, for checking against Bullhorn). Not in P8's list. Also returned: `start_date`, `end_date`, `timezone`, `group_by`; rows capped at 1,000 with `truncated: true` (as `get_api_usage`).
- **D5 Part B query details.** All Part B reads use `query_with_meta(..., exclude_deleted=False)` with P5/P6/P7's where clauses written as given: the default would add a `/meta` call per entity and could append `isDeleted=false` to Sendout and CorporateUser, which the plan does not ask for. CorporateUser is read without the isDeleted filter so staff who have left still map to their email. CorporateUser is queried only when `group_by` includes `user`. Dates in the where clauses are epoch milliseconds. Paging moves on by the rows returned and stops on an empty page (`total` is null on `/query`; changed from "stops on a short page" by review cycle 1 M2); more than 100 requests raises `PartBTooLarge`, returned as `bullhorn_error` (no partial report).
- **D6 shared argument check.** The date, timezone and group_by validation in `get_api_usage` moved verbatim into `_parse_report_args`, used by both tools (one source of truth for P8's "same defaults and validation"). `get_api_usage` messages and check order are unchanged; its 71 tests pass unchanged. A log read failure in `get_amplify_estimate` returns `amplify_log_unavailable` (new error name, like CR51's `usage_log_unavailable`).
- **D7 test files.** The T48.3/T48.4 arithmetic and reader tests are in `tests/test_amplify_estimate.py` (with the module that owns the arithmetic), not `tests/test_server_cr52.py`, which holds the hook, tool and E2E tests.
- **D8 notes.** `NOTES` adds "Activities only, no prices." (CR52 non-goal) to P8's list.
- **D9 shared HTTP test helper.** The localhost bearer-token helper moved from `tests/test_server_cr51.py` to `tests/conftest.py` (`served_over_http`), so `tests/test_server_cr52.py` can prove the Chat user over real HTTP without importing another test module (Sprint 47 cycle 2 m7). `tests/test_server_cr51.py` changed only its import and four now-unused imports; its 71 tests pass.
- **D10 report read.** `read_events` snapshots the held events under the same lock as the database read, so an event written by another thread in between is neither missed nor counted twice.

**Unverified live (IP not whitelisted on 2026-12-09, see T48.5):** everything in Part B rests on the plan's 2026-12-08 read-only checks. Not confirmed live by this build: epoch-millisecond comparisons on Appointment `dateBegin`/`dateEnd` and Sendout `dateAdded` in `/query` where clauses (the same form `list_placements` already sends for Placement, `dateBegin >= {since_ms}`); `owner` and `user` returned as `{id, ...}` objects; offset paging past 961 rows; whether Sendout has `isDeleted` (no filter is sent, per P6); CorporateUser `id IN (...)` with `exclude_deleted=False`; that `/query` answers `data: []` (not an error) to a `start` at or past the last row, which every Appointment and Sendout read now sends as its last request (review cycle 1 M2; one extra Bullhorn request per read when its last page holds 1 to 499 rows). If it answers an error instead, every report fails, so T48.5 shows it on the first call.

**Live results for that list (T48.5, 2026-12-09, read-only): all verified.**
- **Empty page past the end: VERIFIED.** With the tool's exact where clauses, `start` equal to the row count and 1,000 past it both answered HTTP 200 with `{"start":397,"count":0,"data":[]}` (Appointment; `start` 1397 the same) and `{"start":174,"count":0,"data":[]}` (Sendout; `start` 1174 the same). A real report sent 2 Appointment and 2 Sendout requests.
- **Epoch-millisecond dates: VERIFIED.** Appointment `dateBegin`, `dateEnd < now` and Sendout `dateAdded` filter correctly: the day before the window (25 Appointments, 8 Sendouts) and the day after (18 Appointments) all fell inside their bands and none was in the window's read; returned values ran from 2026-11-10 08:30 to 2026-12-09 19:00 UTC (Appointment) and 2026-11-10 11:25 to 2026-12-09 10:08 (Sendout). For a window ending in the past (to 2026-11-30), the 25 Sendouts and 14 Teams meetings in the 3 days after it were left out and the tool equalled the raw rows cut at that midnight. The 2 meetings not yet ended were left out by `dateEnd < now`.
- **`owner` and `user` objects: VERIFIED.** Appointment `owner` is `{_subtype, firstName, id, lastName}` (null on 18 of 644 rows); Sendout `user` is `{firstName, id, lastName}` on all 174.
- **Offset paging: VERIFIED.** 90 days of qualifying Appointments: 940 rows, 940 distinct ids, ascending, 3 requests; the same where clause read as nine 10-day slices (each under 500) gave the identical id set (0 missing, 0 extra). The broad 90-day Appointment set (no reference filter) paged 1,564 rows, all distinct, in 5 requests.
- **Sendout `isDeleted`: VERIFIED absent.** `/meta/Sendout` has no `isDeleted` field, so no soft-deleted Sendout can be counted. Appointment has it; the 4 soft-deleted Teams-with-reference rows in the window were not counted (tool equals the hand count that drops them).
- **CorporateUser `id IN (...)`: VERIFIED.** The 11 report users all came back with an email (none disabled or deleted). For leavers, 20 CorporateUsers with `isDeleted = true` and `enabled = false` looked up by `id IN (...)` all came back; 15 have an email, 5 have none and would show as `user:<id>`.

**Noticed, not changed:**
- `search_notes` puts `entity_filter["id"]` into the request path unchecked: a separate CR after CR52 (owner, 2026-12-09).
- P2's error rule also marks as failed the partial-success answers that carry a top-level `error` next to a created record (`create_candidate_from_cv` / `attach_cv` steps that fail after the Candidate is created). Such a call gives `ok=0`; the user still counts for Chat that day through any other successful call. Kept as planned.
- A Chat event is recorded for every registered tool call, including ones that make no Bullhorn call (e.g. `request_file_upload`). That matches FR-26 ("one event per MCP tool call").

### Review (2026-12-09, 4 cycles, clean at cycle 4, pushed, tagged v0.0.63)

**Owner's Step 0 decision (standing, given before the run):** fix all MINOR issues, including those raised by later cycles; dismiss nothing. Reviewers: cycle 1 Fable (`9df8a37`, the build), cycles 2 and 3 Opus, cycle 4 Fable, each a fresh subagent.

**O1 (owner, 2026-12-09): three wording slips left from Sprint 47's cycle 6 review.** m1 README "made-up name" always `{other}`; m3 PRD FR-25 bullet "a name in the endpoint path" (the rule covers only segments after the first); m4 CR51.md summary of FR-25 / US-57 not updated for the 2026-12-09 amendment. Done in `e1fbaea`, reviewed by cycle 2.

**Cycle 1 (`9df8a37`, Fable): 0 CRITICAL, 5 MODERATE, 12 MINOR. Fixed in `e1fbaea`.**
- M1 no test failed when `main()` stopped calling `amplify_log.enable()`: new `test_main_switches_recording_on` (checked: fails with the line removed).
- M2 Part B paging stopped on the first page under 500 rows and moved on by a fixed 500, so a page Bullhorn shortened would end the read silently: `_read_all` now moves on by the rows returned and stops only on an empty page (cap 100 requests); new test for a short page that is not the last; mocks answer later pages with `[]`.
- M3 Part B shipped without a live run. It cannot be run here (IP not whitelisted; the reviewer's probe failed the same way). Recorded in Verification as an unticked line: T48.5 live check NOT RUN, required before deploy.
- M4 no test failed when the middleware wrote SQLite on the event loop: new `test_middleware_never_writes_sqlite_on_the_event_loop` (checked: fails with `write=True`).
- M5 scope: D6 and D9 restructured shipped Sprint 47 code and tests, and the Verification line "Sprint 47 tests unchanged" was ticked though `tests/test_server_cr51.py` changed. The false tick was corrected. D6 and D9 are kept; owner to confirm.
- m1 an update whose read-back GET fails records no fields: behaviour kept (P3: nothing is recorded on an exception), pinned by `test_update_whose_read_back_fails_records_nothing`; flagged to the owner.
- m2 the 366-day cap is now in the `start_date` argument description.
- m3 the `(none)` and `user:<id>` labels were added to `NOTES` and the README paragraph.
- m4 a missing or reversed `dateEnd` counts the meeting with 0 activities: pinned by a test and stated in `_blocks`.
- m5 the `amplify_log` docstring now says reports are right while writes fail "as long as the file can still be opened".
- m6 `read_events` no longer creates a missing database file (new test).
- m7 `_tool_result_failed` parses JSON only when the text contains `"error"`.
- m8 the status table row. m9 `.env.example` gained a CR52 heading. m10 a test section comment moved. m11 a test docstring now says Bullhorn applies `dateEnd < now`.
- m12 line endings checked with `git ls-files --eol`: `tests/test_server.py` and `tests/conftest.py` fully CRLF, `tests/test_server_cr51.py` LF; consistent.
- O1 done in the same commit.

**Cycle 2 (`e1fbaea`, Opus): 0 CRITICAL, 0 MODERATE, 2 MINOR. Fixed in `35b3958`.** The reviewer mutation-checked the M1, M2, M4 and m6 tests: each fails when its fix is undone.
- m1 the empty-page rule assumes `/query` answers `data: []`, not an error, to a `start` at or past the last row. This was not in the unverified-live list: added (T48.5 shows it on the first call).
- m2 the Sprint 48 heading and baseline still said "not reviewed": changed to "in review" (replaced by this close-out).

**Cycle 3 (`35b3958`, Opus): 0 CRITICAL, 0 MODERATE, 1 MINOR. Fixed in `4797ec9`.**
- m1 the plan said every read costs one extra request. It does only when the last page holds 1 to 499 rows: reworded.

**Cycle 4 (`4797ec9`, Fable): 0 CRITICAL, 0 MODERATE, 0 MINOR. Clear to push.**

**Behaviour and output changes from the review:**
- The `notes` text changed (user labels).
- The `get_amplify_estimate` `start_date` description mentions the 366-day cap.
- Part B reads send one more request when the last page is short but not empty.
- `read_events` no longer creates the database file when it does not exist.

**Open for the owner:**
- D3 (Match job-day attributed to the first user) and D4 (extra columns `enrich_standard_fields`, `transcribe_meetings`) are put to the owner separately. Accepted as built unless the owner says otherwise.
- D6 (`_parse_report_args` shared with `get_api_usage`) and D9 (HTTP test helper moved to conftest): kept, owner to confirm (cycle 1 M5).
- Cycle 1 m1: an update whose read-back GET fails records no fields. Kept as planned; owner to choose if that should change.
- T48.5 live check: run 2026-12-09; every live read verified (`/query` answers `data: []` to a start past the last row). Open item T48.5-O1 (same-slot Teams meetings counted once per row) needs the owner's decision before deploy: accept and document, or a follow-up CR. (Decided 2026-12-09: CR54, Sprint 49; closed 2026-12-09, T49.9 passed.)
- The `search_notes` unchecked `entity_filter["id"]` path stays a separate CR after CR52.

**Learnings:**
- A test that the autouse fixture makes pass anyway does not test the production switch. Undo the fixture's state first, then mutation-check the test (cycle 1 M1).
- A reader that stops on a short page trusts Bullhorn's page size. Stop on an empty page instead, and record the empty-page answer as unverified until a live run shows it (cycle 1 M2, cycle 2 m1).
- A check that cannot run here (the live API) is closed by recording it honestly as a deploy gate, not by rewording the plan (cycle 1 M3).
- With all minors fixed, cycles 2 to 4 found only plan prose. State each claim once and precisely: "one extra request" needed its condition (cycle 3 m1).

### Expected test count after Sprint 48

Previous: Sprint 47's measured count. Planned: about 8 (T48.1) + 13 (T48.2) + 18 (T48.3, parametrised) + 12 (T48.4) + 1 (T48.5), about 52. **Actual at the build (measured 2026-12-09): 2,064 passing, 0 failing, 121 added** (previous 1,943). By file: `tests/test_amplify_log.py` 32, `tests/test_amplify_estimate.py` 44, `tests/test_server_cr52.py` 45 (43 hooks and tool, 1 over real localhost HTTP, 1 E2E). Parametrised cases account for most of the gap to the estimate. **Final, after review cycle 1's fixes (measured 2026-12-09): 2,070 passing, 0 failing, 6 added by the review** (`tests/test_amplify_estimate.py` +2, `tests/test_amplify_log.py` +1, `tests/test_server_cr52.py` +3; later cycles changed docs only). Tagged v0.0.63.

## Sprint 49: CR53 path argument checks and CR54 Transcribe Dax and overlap rules - COMPLETE 2026-12-09, reviewed (3 cycles), tagged v0.0.64, not deployed

**Change requests:** CR53.md (APPROVED 2026-12-09, Option B; owner decisions 1 to 9) and CR54.md (APPROVED 2026-12-09; owner decisions 1 to 7). Planned together as one sprint (owner, 2026-12-09).
**PRD requirements:** CR53: FR-16 Amendment 2, NFR-3 (new last bullet), FR-6 and FR-20 (wording); NFR-8 (description delta). CR54: FR-26 Amendment (under the Transcribe bullet).
**User stories:** US-59 (new), US-12 (reworded), US-39 (unchanged, still holds); US-58 (acceptance addition).
**Dependency:** Sprint 48 tagged (v0.0.63). CR54 closes open item T48.5-O1, which holds the deploy of v0.0.62 and v0.0.63, so the next deploy carries v0.0.62 to v0.0.64 together, after T49.9.
**Risk:** Low to medium. CR53: a valid call could be refused if a real Bullhorn entity name broke the shape (none known) or an agent relied on a padded name such as `"  Note  "`; a malformed filter that the global search used to absorb now returns an error. CR54: the Dax keyword is a heuristic on one word in `subject`, and the overlap rule changes `transcribe_meetings` from rows to joined spans. No new tool (46), no env var, no `client.py` change, no change to the usage log or the Amplify activity log.

### Current state (verified by code search, 2026-12-09, v0.0.63)

Nothing in CR53 or CR54 is implemented.
- **Confirmed absent from `src/`:** `_RECORD_ID`, `_positive_record_id`, `_NOTE_FILTER_HINT`, `_check_note_filter`, `_note_filter_error`, `_ENTITY_NAME`, `_entity_name_error` (server.py); `_DAX_INVITE`, `_merge`, `transcribe_dax_excluded`, any `dax` text, and `import re` (amplify_estimate.py). `tests/test_server_cr53.py` does not exist. No test mentions `dax`, `transcribe_dax_excluded` or `For JobOrder`.
- **`search_notes` (server.py):** the `invalid_query` check runs before `get_client()`. Inside the `try`, `filter_type = (entity_filter or {}).get("type")` and `filter_id = (entity_filter or {}).get("id")`; when `filter_type in _NOTE_TARGET_ENTITIES and filter_id is not None` it calls `client.get_association(filter_type, filter_id, _note_association(filter_type), fields=resolved_fields, count=500)`, otherwise the Lucene `search_with_meta("Note", ...)` path. `entity_filter` is typed `dict | None`. The `entity_filter` Args entry contains `Format: {"type": "Candidate", "id": 169020}.`
- **Generic tools (server.py):** `search_entities` calls `get_client()` first inside its `try` and keeps the `(entity or "").strip().lower() == "note"` empty-index warning check; `query_entities` returns `entity_not_queryable` for `entity == "Note"` before its `try`; `get_entity_fields` calls `get_metadata()` first; `update_record` calls `get_client()` first, then `get_metadata()`. None checks the entity string. `invalid_entity` is already the slug of `add_note` and `get_notes_for_entity`.
- **`update_record` text:** summary `Update fields on an existing ClientCorporation, ClientContact, or Candidate record.` (rendered description 83 characters, offline `mcp.list_tools()`, 2026-12-09); `entity` Args entry `"ClientContact", "ClientCorporation", or "Candidate"`. FastMCP keeps a blank line inside the summary as `\n\n` (checked on `search_entities`) and a second summary line directly under the first as one `\n` (checked with a throwaway FastMCP tool: the planned two-line summary renders at 94 characters).
- **`usage_log._NAME_SEGMENT`** is `[A-Za-z][A-Za-z0-9_]{0,39}`; CR53's entity shape uses the same characters with a 100 cap.
- **Transcribe reader (amplify_estimate.py):** fields `id,appointmentUUID,location,description,dateBegin,dateEnd,owner`; loop: `_is_teams(row)` and integer `dateBegin`, then UUID dedupe (`appointmentUUID` or `id`), then one contribution per row at `_from_ms(row["dateBegin"])`, user `_user_ref(row.get("owner"))` (`("id", n)` or `UNKNOWN`), `{"transcribe": _blocks(...), "transcribe_meetings": 1}`. `_blocks` gives 0 for a missing or reversed end. `NOTES` line 3 is "Transcribe uses the scheduled length of Teams meetings with a candidate or contact linked, for the organiser only." The result dict has no `transcribe_dax_excluded`. `get_amplify_estimate` in server.py passes the report through unchanged.
- **Existing tests that change (all confirmed by Read):**
  - CR53: `tests/test_server_cr51.py::TestEndToEnd::test_e2e_caller_text_in_a_tool_argument_is_not_stored` (asserts `failing.call_count >= len(calls)` and the `/entity/Candidate/JaneDoe/notes` precondition); `tests/test_server.py::TestSearchEntitiesNoteEmptyIndexWarning::test_entity_name_match_is_case_and_space_insensitive` (parametrised `["note", "  Note  "]`). Every other `entity_filter` in `tests/` is a supported type with an int id (169020 or 10666).
  - CR54 (`tests/test_amplify_estimate.py`): `appt()` ignores its `begin_min` argument, so every row starts at the same instant and defaults to owner 7. That makes these join under the overlap rule: `TestTranscribe::test_transcribe_teams_by_location_any_language` (2 rows), `test_transcribe_null_uuid_falls_back_to_id` (3), `test_transcribe_paging` (501), `test_short_page_that_is_not_the_last_is_followed` (350). `test_transcribe_query_params_exact` pins the `fields` string. `TestOutput::test_notes_and_tracking_started` pins `NOTES`. Unaffected: `test_transcribe_dedup_by_uuid` (same UUID, deduped first), `test_missing_or_reversed_end_counts_meeting_with_no_activities` (never joined), `seed_everything` (owners 7 and 8 on different days), and `tests/test_server_cr52.py` (one meeting, no subject, no overlap; no test asserts the report's key set).
- **Line endings:** `server.py`, `amplify_estimate.py`, `README.md`, `tests/test_server_cr51.py`, `tests/test_amplify_estimate.py` are LF; `tests/test_server.py` is CRLF (`git ls-files --eol`). New `tests/test_server_cr53.py` is LF.
- **Privacy plugin:** shell reads of `tests/test_server.py` and `tests/test_client.py` may be blocked; use the Read and Edit tools for them.
- 2,070 tests pass (measured 2026-12-09). No TODO, FIXME, skip or xfail in `src/` or `tests/`.

### Decisions and assumptions

Every owner decision cited below (CR53 decisions 1 to 9, CR54 decisions 1 to 7 and CR54 assumptions 1 to 13) was given on 2026-12-09.

- **P0 (PRD text, owner 2026-12-09: CR53 decisions 5, 8 and 9; CR54 decision 6).** The approved PRD wording was applied to PRD.md at this replan, word for word: FR-6 and FR-20 first sentences, FR-16 Amendment 2, the new last NFR-3 bullet (100 characters, decision 9), US-12 reworded (decision 8) and US-59 (CR53); the FR-26 Amendment sub-bullet under Transcribe and the US-58 acceptance addition (CR54). The build changes no PRD text.
- **P1 (two parallel groups, owner 2026-12-09).** CR53 and CR54 share no code or test file. Group A (CR53, T49.1 to T49.4) owns `src/bullhorn_mcp/server.py`, `tests/test_server_cr53.py` (new), `tests/test_server_cr51.py` and `tests/test_server.py`. Group B (CR54, T49.5 to T49.7) owns `src/bullhorn_mcp/amplify_estimate.py`, `tests/test_amplify_estimate.py` and `README.md`. Neither group edits the other's files. The integrator (T49.8, T49.9) owns `IMPLEMENTATION-PLAN.md`, CR53.md / CR54.md status lines, the full suite run and the single build commit.
- **P2 (CR53 record id rule, decisions 1 and 4).** `_RECORD_ID = re.compile(r"[1-9][0-9]{0,9}")` and `_positive_record_id(value)`, near `_note_association`, as in CR53 Changes 1: `bool` refused first; an `int` is turned into a string and checked by the same pattern (changed by review cycle 1 m1: an int is range-checked directly, `0 < value < 10**10`, same accepted ids); a `str` must fully match; anything else refused. Accepted: 1 to 10 ASCII digits, no leading zero, as an int or a digit string. Refused: 0, negatives, floats (including `173063.0`), comma lists, leading zeros, more than 10 digits, non-ASCII digits, padded text, `/`, `?`, `#`, `..`, booleans, lists, dicts. No trimming.
- **P3 (CR53 malformed filter, decisions 3 and 6).** `_check_note_filter(entity_filter)` returns `(error_response, type, id)` as in CR53 Changes 2. Left out, `None` or `{}` is no filter (the Lucene path runs as today). Any non-empty dict whose `type` is missing, null, not a string or not exactly one of the seven `_NOTE_TARGET_ENTITIES`, or whose `id` breaks P2 (missing, null and `""` included), is refused. Extra keys are ignored; other spellings of `type` / `id` leave them missing. A list or dict `type` is refused, not a crash. It runs after the `invalid_query` check and before `get_client()`, so a refused filter sends nothing, not even the login. The entity path passes the checked int to `client.get_association`; the old `filter_type in ... and filter_id is not None` test and the two `.get()` reads go.
- **P4 (CR53 error envelopes).** Filter problems: `{"error": "invalid_argument", "message": ..., "hint": _NOTE_FILTER_HINT}`, with message `entity_filter id must be a positive whole number, e.g. 169020.` for a bad id and `entity_filter type must be one of: <the seven, sorted>.` for a bad type; one hint for both: `Pass entity_filter={"type": "Candidate", "id": 169020} to search one record's notes.` Entity names: `invalid_entity` with CR53's fixed message and hint, never echoing the caller's text.
- **P5 (CR53 entity name shape, decision 1).** `_ENTITY_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,99}")` and `_entity_name_error(entity)`, called first in `search_entities`, `query_entities`, `get_entity_fields` and `update_record`, before any `get_client()` or `get_metadata()`. In `query_entities` it runs before the `entity == "Note"` refusal, which keeps `entity_not_queryable` (`Note` passes the shape). Not trimmed (CR53 assumption 13), so `"  Note  "` is refused. A wrong but well-formed name (`candidate`) still reaches Bullhorn as today; Bullhorn names are case-sensitive (checked live by CR53, 2026-12-09).
- **P6 (CR53 `update_record` scope, decisions 2 and 7).** `update_record` stays open to every entity; no behaviour change other than P5. Summary becomes `Update fields on an existing record of any Bullhorn entity type.` followed on the next line of the same paragraph by `For JobOrder, use update_job.`; the `entity` entry becomes `Entity type (ClientContact, ClientCorporation, Candidate, etc.)`. The `fields`, `entity_id`, Returns, Examples and `get_entity_fields` pointer text stay word for word. Known gaps stay unfixed and recorded (CR53 Risks 1 to 5: JobOrder `startDate`, Lead / CorporateUser `name` going stale, no `isDeleted` check, read-back failure after a saved write, Bullhorn-side rules on other entities); a later CR if the owner wants them closed.
- **P7 (CR53 NFR-8 delta).** `search_notes` `entity_filter` entry gains ` id is the record's numeric ID.` after the `Format:` sentence (plus 31, parameter schema). `update_record` description 83 to 94 (plus 11) and `entity` entry 52 to 63 (plus 11). In all, plus 53 characters, about 13 tokens. `scripts/measure_descriptions.py` measures descriptions only, so it shows `update_record` plus 11 and nothing else; the offline `list_tools()` check covers the two parameter entries.
- **P8 (CR53 non-goals).** No `client.py` change (validation sits at the tool boundary). No usage log change (CR51's `{other}` rule stays as a second line of defence). No allow-list for the generic tools. No Lucene / WHERE hardening for ids inside query text. No change to `fields`, `order_by` or other query parameters.
- **P9 (CR54 Dax rule, decisions 1 and 2, assumptions 1 to 5).** `_DAX_INVITE = re.compile(r"\bdax\b", re.IGNORECASE)`, a constant near `_is_teams` (`import re` added), read on `subject` only; an empty or missing subject is kept. `subject` is added to the Transcribe fields: `id,appointmentUUID,subject,location,description,dateBegin,dateEnd,owner` (where clause unchanged). Order per row: Teams marker and integer `dateBegin`, UUID dedupe, then the Dax test (count `dax_excluded` and skip). The result gains a top-level `"transcribe_dax_excluded": dax_excluded`, always present, next to `"notes"`; it is not added to `not_counted`. No env var.
- **P10 (CR54 overlap rule, decisions 3 and 4, assumptions 6 to 11).** A row with no owner, or a missing or reversed `dateEnd`, is added at once as today (1 meeting, `_blocks`). Any other row goes into a per-owner list of `(dateBegin, dateEnd)`. After the loop, `_merge(spans)` joins spans where a later one starts strictly before the joined span ends; touching spans stay apart. Each joined span is one contribution at `_from_ms(begin)` for `("id", owner_id)` with `{"transcribe": _blocks(begin, end), "transcribe_meetings": 1}`. So the 5-minute and 30-minute rules apply to the span, the span counts on the local day (week, month) of its earliest start, and `transcribe_meetings` counts spans. `_blocks` is unchanged. Unknown owners are never joined.
- **P11 (CR54 stated edge cases, assumption 12).** Only meetings that start inside the range and have ended are merged; a meeting starting before the range is not seen, and a span can grow later once a running meeting ends. Stated, not handled.
- **P12 (CR54 text, assumption 13).** `NOTES` line 3 becomes "Transcribe uses the scheduled length of Teams meetings with a candidate or contact linked, for the organiser only. Meetings with Dax in the subject (lunch invites) are left out; one organiser's overlapping meetings count as one." No other `NOTES` line changes. The module docstring's Transcribe paragraph says the same. `get_amplify_estimate`'s description and arguments do not change (NFR-8 delta 0). README Transcribe line gains CR54's sentence.
- **P13 (CR54 non-goals, decision 5).** No dedupe by Teams join link or subject. In-person meetings that carry a Teams link stay counted (owner, 2026-12-09; a later CR if they matter). No change to `amplify_log.py`, `usage_log.py`, the middleware or CR51's tool; the two logs stay unrelated.
- **P14 (one commit).** Both groups build in one sprint and land in one local build commit, `feat: CR53 path argument checks and CR54 Transcribe Dax and overlap rules (Sprint 49)`. One review cycle and one deploy cover both. No push until the review cycle passes; tag v0.0.64 then.
- **P15 (unverified live, carried from the CRs).** Not checked: the tenant's full entity list against the name shape (every name the server uses or documents fits); Bullhorn's answer to a padded entity name; what Bullhorn does with an `update_record` POST that `?` or `#` cut short (never probe: it writes). CR53's live table and CR54's figures were read-only on 2026-12-09.

### Tasks

Cite symbols, not line numbers. Group A (T49.1 to T49.4) and Group B (T49.5 to T49.7) can run as two parallel workers; T49.8 and T49.9 follow both.

#### T49.1 `search_notes` filter check (Group A)
**Files:** `src/bullhorn_mcp/server.py` (`_RECORD_ID`, `_positive_record_id`, `_NOTE_FILTER_HINT`, `_note_filter_error`, `_check_note_filter`, the `search_notes` body). P2 to P4.
**Tests** (`tests/test_server_cr53.py`, new, LF; `Mock` client via `patch.object(server, "get_client", ...)`, asserting `get_client` never called on refusals):
- A. `TestSearchNotesFilterIdRejected`: `test_bad_id_sends_nothing` (parametrised, CR53's 23 cases), `test_bad_id_on_client_corporation_sends_nothing`, `test_bad_id_error_has_message_and_hint`. `TestSearchNotesFilterIdAccepted`: `test_valid_id_sends_same_call` (`173063`, `"173063"`; `get_association.assert_called_once_with("Candidate", 173063, "notes", fields=server._NOTE_DEFAULT_FIELDS, count=500)`), `test_client_corporation_string_id_reads_contact_notes`, `test_ten_digit_id_accepted` (2 cases). 30 tests.
- B. `TestSearchNotesMalformedFilterRefused`: `test_malformed_filter_sends_nothing` (CR53's 11 cases; also asserts no `search_with_meta` call), `test_unsupported_type_message_lists_supported_types`. `TestSearchNotesNoFilterUnchanged`: `test_no_filter_uses_lucene` (left out, `None`, `{}`), `test_extra_keys_ignored`. 16 tests.
- C. `TestSearchNotesFilterE2E` (real `BullhornClient` over respx, `mock_session`): `test_string_id_sends_same_request_as_int`, `test_bad_id_sends_no_request` (3 cases, catch-all route `call_count == 0`), `test_malformed_filter_sends_no_request`, `test_bad_id_through_mcp_returns_envelope` (`fastmcp.Client(server.mcp)`, `id="173063?"` with `fields="id,firstName"`, the case that crashed live). 6 tests (the seventh C test is in T49.3).

#### T49.2 Entity name check in the four generic tools (Group A)
**Files:** `src/bullhorn_mcp/server.py` (`_ENTITY_NAME`, `_entity_name_error`; first statement of `search_entities`, `query_entities`, `get_entity_fields`, `update_record`). P5.
**Tests** (`tests/test_server_cr53.py`), D. `TestGenericToolsEntityNameShape`: `test_bad_entity_name_sends_nothing` (4 tools x CR53's 8 names = 32 cases; `invalid_entity`, `get_client` and `get_metadata` never called), `test_valid_entity_name_unchanged` (4 cases), `test_hundred_character_name_accepted`, `test_query_entities_note_keeps_its_own_error`, `test_update_record_bad_entity_sends_no_write` (respx, no request of any method). 39 tests.

#### T49.3 Docstrings: `update_record` scope and JobOrder pointer, `search_notes` id sentence (Group A)
**Files:** `src/bullhorn_mcp/server.py` (`update_record` summary and `entity` entry; `search_notes` `entity_filter` entry). P6, P7.
**Tests** (`tests/test_server_cr53.py`, all read from `mcp.list_tools()`, never `__doc__`): C `test_entity_filter_schema_mentions_numeric_id`; E `test_update_record_description_says_any_entity`, `test_update_record_description_points_joborder_to_update_job`, `test_update_record_entity_param_keeps_examples`, `test_update_record_fields_guidance_kept` (company reassignment sentence and `'occupation' for job title`). 5 tests.

#### T49.4 Existing tests changed by CR53 (Group A)
**Files:** `tests/test_server_cr51.py` (LF), `tests/test_server.py` (CRLF: Read and Edit tools only, keep CRLF).
- `TestEndToEnd::test_e2e_caller_text_in_a_tool_argument_is_not_stored`: split `calls` into refused (the 2 `search_notes` ids and the 2 badly shaped names; assert each returns `invalid_argument` or `invalid_entity`) and sent (`SecretCo`, `jane_doe` as `query_entities` / `search_entities` names); lower the bound to `failing.call_count >= 2`; keep the `jane_doe` and `SecretCo` path precondition; drop the `JaneDoe/notes` precondition. Purpose and the stored-endpoint assertions stay.
- `TestSearchEntitiesNoteEmptyIndexWarning::test_entity_name_match_is_case_and_space_insensitive`: remove the `"  Note  "` case (it is now a refused name in T49.2), keep `"note"`. The test name may stay; its docstring says casing only.
- Net: 0 new, 1 case removed.

#### T49.5 Transcribe Dax rule (Group B)
**Files:** `src/bullhorn_mcp/amplify_estimate.py` (`import re`, `_DAX_INVITE`, Transcribe fields, the loop, `transcribe_dax_excluded` in the result). P9.
**Tests** (`tests/test_amplify_estimate.py`, LF, real `BullhornClient` over respx as today). Helper: `appt()` gains `subject=None` (put in the row) and honours `begin_min` (default 0). New class `TestTranscribeDaxInvites`: `test_dax_subject_excluded` (5 cases), `test_dax_inside_a_word_kept` (3), `test_dax_only_in_location_or_description_kept` (2), `test_missing_subject_kept`, `test_dax_count_after_uuid_dedupe`, `test_dax_non_teams_not_in_count`, `test_dax_removed_before_merge` (needs T49.6). 14 tests.

#### T49.6 Transcribe overlap rule (Group B)
**Files:** `src/bullhorn_mcp/amplify_estimate.py` (`_merge`, per-owner span lists, post-loop contributions). P10, P11.
**Tests** (`tests/test_amplify_estimate.py`), new class `TestTranscribeOverlaps`: `test_overlap_case_table` (the 12 rows of CR54's approved column, exact `(transcribe, transcribe_meetings)`), `test_overlap_needs_same_owner`, `test_unknown_owner_never_joined`, `test_missing_or_reversed_end_never_joined`, `test_joined_span_counts_on_day_of_earliest_start` (23:30 to 00:30 Dublin plus 00:00 to 00:20, `group_by=["day"]`), `test_joined_rows_add_up_to_totals` (two owners, two days, `["user", "day"]` rows sum to `totals`, equal to `["month"]` totals), `test_t48_5_example_shape` (five 210-minute Dax invites at 13:00 plus one 30-minute call: 1 / 1, `transcribe_dax_excluded` 5). 18 tests.

#### T49.7 Existing tests, `NOTES`, docstring and README (Group B)
**Files:** `src/bullhorn_mcp/amplify_estimate.py` (`NOTES` line 3, module docstring), `tests/test_amplify_estimate.py`, `README.md` (the Transcribe line in the `get_amplify_estimate` section). P12.
- `test_transcribe_query_params_exact`: the `fields` string gains `subject`.
- `test_transcribe_teams_by_location_any_language`, `test_transcribe_null_uuid_falls_back_to_id`, `test_transcribe_paging`, `test_short_page_that_is_not_the_last_is_followed`: give each row a distinct owner or a non-overlapping start so each keeps testing what it was written for, with expected values unchanged. Distinct owners are the simplest for the paging tests (501 and 350 rows); hour-spaced starts would run past the report range, which the reader does not cut client-side but would make the test misleading.
- `TestOutput::test_notes_and_tracking_started`: also asserts the notes mention `Dax` and `overlapping`, and `transcribe_dax_excluded == 0`.
- Net: 0 new.

#### T49.8 Integration, checks and the build commit (integrator)
- Merge Group A and Group B (no shared file). Full suite: `.venv/bin/pytest -q`; record the measured count.
- Offline `mcp.list_tools()` (`MCP_TRANSPORT=stdio`, temp `BULLHORN_USAGE_DB` and `BULLHORN_AMPLIFY_DB`): `update_record` description 94 characters with both sentences; `entity` entry and `search_notes` `entity_filter` entry as P6 / P7. `scripts/measure_descriptions.py` before and after: `update_record` plus 11, `get_amplify_estimate` 0, nothing else.
- `grep`: `amplify_estimate.py` still does not import `usage_log`; `client.py`, `amplify_log.py`, `usage_log.py` unchanged (`git diff --stat`).
- Line endings: `git ls-files --eol` on every touched file matches the Current state list.
- Update this section (build notes, measured count), then one local commit `feat: CR53 path argument checks and CR54 Transcribe Dax and overlap rules (Sprint 49)`. No push.

#### T49.9 Read-only live check after the build (integrator, dev machine; closes T48.5-O1)
Set `BULLHORN_USAGE_DB` and `BULLHORN_AMPLIFY_DB` to scratch files and `MCP_TRANSPORT=stdio`; drive the tools through `fastmcp.Client(server.mcp)` with real credentials and call `usage_log.enable()` in the script. Read-only calls only. Never run `update_record` live.
- **CR54:**
  1. `get_amplify_estimate(start_date="2026-11-01", end_date="2026-11-30", group_by=["month"])`: about Transcribe 132, `transcribe_meetings` 103, `transcribe_dax_excluded` 6 (v0.0.63 gave 183 / 114). Present unchanged from v0.0.63 for the same window.
  2. 2026-11-10 to 2026-12-09: about 152 / 113, `transcribe_dax_excluded` 11 (v0.0.63: 240 / 132). Slightly higher if run later, as 2026-12-09 meetings end.
  3. The same window with `group_by=["user"]`: owner 18's row about 33 / 24 (v0.0.63: 105 / 37).
  4. Re-run the T48.5 hand check with the two rules applied client-side; totals equal the tool's.
- **CR53:**
  5. `search_notes("a", entity_filter={"type": "Candidate", "id": 173063})` and the same with `"173063"`: the same notes as before the change, one usage row each.
  6. `"173063?"` with `fields="id,firstName"`, `"173063/../../JobOrder/51437?"`, `"173063,145635"`, `0`, `"0173063"`, `"abc"`; then `{"type": "Candidate"}` and `{"type": "Contact", "id": 173063}`: each `invalid_argument` with the hint, and the usage DB gains no rows. `search_notes("a")` with no filter: the global search and its warning, as today.
  7. `search_entities(entity="Candidate?x", query="id:173063")`: `invalid_entity`, no rows added; `search_entities(entity="Candidate", query="id:173063")` works as before.
- Check in the temp usage DB that only GETs were sent (plus the auth `oauth/token` POST).
- If all pass, tick the Sprint 48 T48.5 Verification line as closed by CR54 and this line.
- **After deploy (owner):** deploy v0.0.62 to v0.0.64 together (Sprint 47 and 48 "After deploy (owner)" steps still apply). claude.ai may show a cached tool schema for a while; check the `update_record` description or the `search_notes` `entity_filter` description to confirm the new version is live.

### Build notes (2026-12-09)

Built by two parallel Sonnet workers in the shared tree (Group A CR53, Group B CR54; no shared file), then integrated, reviewed against the CRs and mutation-checked by the integrator.

- **Tests: 2,197 passed** (`.venv/bin/pytest -q`, measured 2026-12-09; was 2,070). `tests/test_server_cr53.py` 96 new (A 30, B 16, C 7, D 39, E 4); `tests/test_amplify_estimate.py` 32 new (`TestTranscribeDaxInvites` 14, `TestTranscribeOverlaps` 18); 1 case removed from `tests/test_server.py`. Net plus 127, as planned. (2,198 after review, see Review.)
- **NFR-8 (measured, offline `mcp.list_tools()` before and after):** `update_record` description 83 to 94 (plus 11), its `entity` entry 52 to 63 (plus 11), `search_notes` `entity_filter` entry 470 to 501 (plus 31); plus 53 in all, nothing else changed. `scripts/measure_descriptions.py` (live `/meta` GETs, temp DBs): `update_record` 3,523 to 3,534 (plus 11), no other tool changed, `get_amplify_estimate` 0; TOTAL 73,227 to 73,238 chars (about 18,309 tokens).
- **Unchanged:** `client.py`, `amplify_log.py`, `usage_log.py`, the middleware (`git diff --stat` lists only the six planned files, the new test file, and the docs CR53.md, CR54.md and IMPLEMENTATION-PLAN.md). `amplify_estimate.py` does not import `usage_log`. Line endings as in Current state (`tests/test_server.py` still CRLF, the rest LF).
- **Mutation check (integrator, each reverted byte for byte):** caught by at least one test: id check removed; `fullmatch` to `match` on `_RECORD_ID` and on `_ENTITY_NAME`; raw string id passed to `get_association`; a malformed type or a missing id falling through to the global search; `get_client()` called before the filter check; the name check removed from each of the four tools in turn; the JobOrder pointer and the `id is the record's numeric ID.` sentence removed; Dax rule disabled; Dax as a substring; `<` to `<=` in `_merge` (back-to-back joined); spans merged across owners; null-owner meetings merged; original meetings counted instead of spans; `subject` not fetched; `transcribe_dax_excluded` not incremented; a joined span dated by its end instead of its start. Worker B also caught the Dax test before the UUID dedupe and after the merge; Worker A the name check moved below `get_metadata()` in `update_record`. **Not caught at build: dropping the `bool` guard in `_positive_record_id`.** It was an equivalent mutant: without the guard `True` became the string `True`, which the pattern refused anyway. Since review cycle 1 m1 (int ids range-checked without `str()`) it is caught: without the guard `True` passes the range check and the `True` case in `BAD_IDS` fails (re-run 2026-12-09).
- **Deviations from the plan (small, none changes behaviour):** (1) T49.4: besides the planned split, the CR51 test also asserts that no request path contains the refused made-up strings (the refused calls sent nothing), and its bound is `len(sent)` (2). (2) CR54: a zero-length meeting (end equal to begin) is not treated as reversed; it goes through the merge (absorbed inside another span, or 1 meeting with 0 activities), matching CR54's "missing or reversed" wording. (3) Worker A could not run the whole of `tests/test_server.py` (a privacy plugin refused it); the integrator's full-suite run covers it.
- **T49.9 live check: PASSED 2026-12-09** (dev machine, read-only, `MCP_TRANSPORT=stdio`, scratch `BULLHORN_USAGE_DB` / `BULLHORN_AMPLIFY_DB`, through `fastmcp.Client(server.mcp)`; scripts and output in the session scratchpad `t49-9/`, not in the repo). Baselines were taken first from v0.0.63 (`git archive HEAD`).
    - CR54, tool against an independent recount from raw `/query/Appointment` rows (own script, not the module), run back to back. November 2026: tool **132 / 103, `transcribe_dax_excluded` 6** for `month`, `user`, `day` and `user`+`week`; recount 132 / 103 / 6 (as built 183 / 114, equal to the v0.0.63 baseline); Present 366, unchanged from v0.0.63. 2026-11-10 to 2026-12-09: tool **153 / 114, excluded 11** for every grouping; recount 153 / 114 / 11 (as built 241 / 133; the CR's 152 / 113 and 240 / 132 were taken earlier the same day, one more 1-activity meeting has ended since); Present 350, unchanged. Owner 18: 33 / 24 (v0.0.63 105 / 37). Month split 107 / 83 and 46 / 31. Per-month, per-day and per-user rows equal the recount; rows add up to `totals` in every grouping.
    - CR53: `search_notes("a", ...)` with Candidate 173063 (int and digit string), ClientContact 145635 and JobOrder 51437 (int and digit string each) returned the same note ids as the v0.0.63 baseline (2, 20 and 4 notes), one logged request each. `"173063?"` with `fields="id,firstName"`, `"173063/../../JobOrder/51437?"`, `"173063,145635"`, `0`, `"0173063"`, `"abc"`, `{"type": "Candidate"}` and `{"type": "Contact", "id": 173063}`: each `invalid_argument` with the hint, 0 requests logged. `search_notes("a")` with no filter: global search, empty, with the warning. `search_entities(entity="Candidate?x")`: `invalid_entity`, 0 requests; `entity="Candidate"` returned 173063.
    - Usage DB: only GETs plus the auth `POST oauth/token`. The real `~/.local/state/bullhorn-mcp/*.sqlite3` were not created. `update_record` was never called live.
- **Bugs found:** none.

### Verification

- [x] Full suite green (`.venv/bin/pytest -q`); all prior E2E suites pass, including `tests/test_server_cr51.py` (changed test only as T49.4) and `tests/test_server_cr52.py` (unchanged).
- [x] Every CR53 refusal sends nothing: `get_client` / `get_metadata` not called (unit) and no respx route hit (E2E).
- [x] A valid filter sends exactly today's request: `GET {REST}/entity/Candidate/173063/notes` with `fields`, `count=500`, `start=0`, for int and digit-string ids.
- [x] NFR-8 delta recorded (P7): plus 53 characters in all; `measure_descriptions.py` shows `update_record` plus 11 and nothing else.
- [x] CR54 case table pinned row by row; rows add up to `totals` for every `group_by`.
- [x] No change to `client.py`, `amplify_log.py`, `usage_log.py` or the middleware; `amplify_estimate.py` still never imports `usage_log`.
- [x] README Transcribe line updated; tool count still 46.
- [x] Line endings match (`git ls-files --eol`).
- [x] T49.9 live check passed and recorded; Sprint 48 T48.5 Verification line ticked (T48.5-O1 closed).
- [x] Local commit `feat: CR53 path argument checks and CR54 Transcribe Dax and overlap rules (Sprint 49)`; no push. Tag v0.0.64 after the review cycle passes. Then CR53 and CR54 Status set to COMPLETE. (Pushed and tagged v0.0.64 2026-12-09 after the clean cycle 3; CR53 and CR54 Status set to COMPLETE.)

### Review (2026-12-09, 3 cycles, clean at cycle 3, pushed, tagged v0.0.64)

**Owner's Step 0 decision:** fix all MINOR issues, including those raised by later cycles; dismiss nothing. Reviewers: cycle 1 Fable (`948b801`, the build), cycles 2 and 3 Opus, each a fresh subagent.

**Cycle 1 (`948b801`, Fable): 0 CRITICAL, 0 MODERATE, 5 MINOR. Fixed in `e8473b8`.**
- m1 (CR53) `_positive_record_id` raised `ValueError` for an int of more than 4,300 digits: `str()` ran before the pattern, outside the tool's `try`. Reachable in-process only (the MCP JSON parser refuses such a number). The int branch now range-checks `0 < value < 10**10` without `str()`; the accepted ids are the same as before (1 to 9999999999). New test `test_int_past_str_digit_limit_sends_nothing` in `tests/test_server_cr53.py`, kept out of `BAD_IDS` because `repr()` of that int raises too.
- m2 (CR53) `tests/test_server.py` `test_entity_name_match_is_case_and_space_insensitive` was parametrised over one value and its name still said space-insensitive: renamed `test_entity_name_match_is_case_insensitive`, parametrize removed (test count unchanged).
- m3 (CR54) `test_t48_5_example_shape` put the meetings at 23:00, not 13:00 (`appt()` days start at 10:00): now `13 * 60 - 600`, figures unchanged.
- m4 (plan) the ticked T48.5 Verification line still said it awaited the owner's decision: reworded.
- m5 (plan) the Sprint 49 build notes said `git diff --stat` listed seven files; the commit listed ten: reworded.

**Cycle 2 (`e8473b8`, Opus): 0 CRITICAL, 0 MODERATE, 1 MINOR. Fixed in `e43f94d`.**
- m1 (plan) the build notes' mutation check still called dropping the `bool` guard an untestable equivalent mutant. Since cycle 1 m1 the `True` case in `BAD_IDS` catches it (mutation re-run 2026-12-09: 1 failure): reworded.

**Cycle 3 (`e43f94d`, Opus): 0 CRITICAL, 0 MODERATE, 0 MINOR. Clear to push.** The reviewer noted, outside its diff and so not a finding, that CR53.md's design code block and its sentence "An int is checked through the same pattern" were out of date after cycle 1 m1. Synced at this close-out (docs only), together with a note on P2 above.

**Behaviour and output changes from the review:** none for any id the MCP layer can receive. An int of more than 4,300 digits passed in-process now returns `invalid_argument` instead of raising. No fix changed the Transcribe arithmetic or the `search_notes` request for a valid id, so T49.9 was not re-run.

**Open for the owner:** deploy v0.0.62 to v0.0.64 together and the post-deploy checks (T48.5-O1 closed by CR54, T49.9 passed).

**Learnings:**
- Converting an untrusted int with `str()` is not safe past Python's 4,300-digit limit. Range-check ints directly, and keep such values out of parametrize lists, because `repr()` raises too (cycle 1 m1).
- When a fix changes behaviour, grep the build notes and the CR design text for claims about the old behaviour: the mutation note and CR53's design text both went stale after cycle 1 m1 (cycle 2 m1, cycle 3 note).
- Test helper defaults (`appt()` days starting at 10:00) can silently move a fixture's clock. State times relative to the helper's base (cycle 1 m3).

**Post-tag follow-up (2026-12-09, after v0.0.64, tagged v0.0.65):** the owner asked for three minors found by the review of the parallel experiment copy of Sprint 49 (local branch `exp/sprint49-opus-workers`, cycle 1 m3 to m5) to be ported to `main`. (1) `search_entities`: the dead `.strip()` and `(entity or "")` in the Note check are removed (the second by review cycle 1 m3), because `_entity_name_error` refuses padded, empty and non-string names first on every path; no behaviour change. (2) `tests/test_server_cr53.py` `BAD_ENTITY_NAMES` gains a leading digit, a leading underscore, a non-ASCII letter, a trailing newline, `None` and an int, so the "a letter, then letters, digits or underscores" rule is pinned across the four generic tools (+24). `None` and the int reach only in-process callers: over MCP the tool schema refuses a non-string `entity` before the function runs (review cycle 1 m2). The "never echoed" check compares the JSON-escaped form of the name, so it also holds for the non-ASCII and newline cases (review cycle 1 m1). (3) `tests/test_amplify_estimate.py` `test_dax_only_in_location_or_description_kept` gains a description with Dax as a whole word (+1); before, the test passed even if the rule searched the description. Each new case was checked to fail with the code it guards broken. **2,223 tests passing** (measured 2026-12-09). **Reviewed (3 cycles; owner asked for all minors fixed, nothing dismissed), pushed and tagged v0.0.65** (2026-12-09). Cycle 1 (`e5a17ec`, Fable): 0 CRITICAL, 0 MODERATE, 4 MINOR, all fixed in `a3a5763`: m1 the "never echoed" check could not fail for the non-ASCII and newline names (now compares the JSON-escaped name); m2 `None` and the int reach only in-process callers (test comment and wording above); m3 the `(entity or "")` guard was dead too (removed, no behaviour change); m4 CR53.md and CR54.md still gave 2,198 as the measured final (now record 2,223; this was also owner-approved item O1). Cycle 2 (`a3a5763`, Opus): 1 MINOR, fixed in `7c052e6`: m1 CR53.md and CR54.md named the untagged v0.0.65 (now "after v0.0.64"). Cycle 3 (`7c052e6`, Opus): clean. No behaviour change; test count unchanged by the review. Learning: do not name a tag in the docs before it exists; record it at the close-out.

### Expected test count after Sprint 49

Previous: 2,070 (measured 2026-12-09, v0.0.63). Planned: CR53 plus 96 new in `tests/test_server_cr53.py` (A 30, B 16, C 7, D 39, E 4) and 1 parametrised case removed from `tests/test_server.py`, net plus 95; CR54 about plus 32 in `tests/test_amplify_estimate.py` (14 Dax, 18 overlap, parametrised cases counted as pytest counts them). About **2,197**, to be measured at the build, not predicted. **Actual: 2,197 passing, 0 failing** (measured at the build, 2026-12-09). **Final, after review cycle 1's fixes (measured 2026-12-09): 2,198 passing, 0 failing, 1 added by the review** (`tests/test_server_cr53.py` +1; later cycles changed docs only). Tagged v0.0.64. **After the post-tag follow-up (measured 2026-12-09): 2,223 passing, 0 failing** (+24 `tests/test_server_cr53.py`, +1 `tests/test_amplify_estimate.py`). Its review (3 cycles) added no tests: **final 2,223 passing, 0 failing**, tagged v0.0.65.
