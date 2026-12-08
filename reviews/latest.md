# Review: Sprint 47 (CR51) review cycle 4 fixes: a path name is stored as written only once Bullhorn has accepted it (a 2xx answer in this process), the check that read Bullhorn's error answers is removed, `record` no longer takes the response, tests and documents updated to match

**Commit:** ef97af1
**Date:** 2026-12-08
**Files changed:** 8

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: Fixed paths put words into the accepted set, and the comment says they cannot** — src/bullhorn_mcp/usage_log.py `record`, comment above `_accepted_names`. `record` adds every segment after the first of a 2xx request to `_accepted_names`, including requests whose first segment is in `_FIXED_PATHS`. Checked by running the module: after a 200 on `oauth/token`, `/resume/parseToCandidate` and `/settings/fileTypeList,clientCorporationFileTypeList`, the set holds `token`, `parseToCandidate` and `fileTypeList,clientCorporationFileTypeList`. The comment says "The set only ever holds real Bullhorn names". After any successful token exchange, a failed `/search/token` is stored as `search/token`, and `/entity/Candidate/token/notes` as `entity/{other}/token/{other}`. The words are fixed text from the code, not private data, so only the comment and the "never stored as written" wording are affected. No test covers it.
- **m2: The E2E test's three failure modes share one database, so the second and third prove less than the first** — tests/test_server_cr51.py `test_e2e_caller_text_in_a_tool_argument_is_not_stored`. The loop calls `usage_log._reset()` and `enable()` for each answer (`errors.badCommand`, 500, `ConnectError`), but `_reset` does not empty the database file and the fixture sets one file for the whole test. `_rows()` in the second and third rounds still returns the first round's rows. `assert "entity/JobOrder/{id}" in endpoints` is therefore already true before those rounds run, and nothing asserts that a row with status `500` or `error` was written. The "text not in stored" and `names == {"JobOrder"}` assertions still hold across all three rounds, because the rows add up.
- **m3: README states the rule without the fixed-path exception** — README.md "What is stored". It says a segment after the first is stored as written only if it has the shape of a Bullhorn name and Bullhorn has accepted it, and "Anything else is stored as `{other}`". `settings/fileTypeList,clientCorporationFileTypeList` and `resume/parseToCandidate` are stored as written on any status, accepted or not. CR51.md and IMPLEMENTATION-PLAN.md P5 state the exception; the README does not.
- **m4: The "not probed on PUT or POST" note is gone while the claim became absolute** — CR51.md "Endpoint family". The CR51 line this commit replaces said the behaviour was seen on read-only GETs and "not probed on PUT or POST". The new line says caller text "is never stored ... however the request fails", and the README and the comment above `_accepted_names` in usage_log.py say the same. The rule now rests on one fact about Bullhorn: it does not answer 2xx to a path that holds a made-up name. That was checked for this review with live read-only GETs (2026-12-08): `/search/Candidate/JaneDoe`, `/query/JobOrder/JaneDoe`, `/meta/Candidate/JaneDoe`, `/entityFiles/Candidate/173063/JaneDoe` and `/entity/Candidate/173063/notes/JaneDoe` (and the lower-case forms) all return 400 `errors.badCommand`; `/entity/Candidate/173063/janedoe` returns 500. No 2xx was found. PUT, POST and DELETE paths were not probed (writes are not allowed in a review), and no document says so now.
- **m5: The E2E docstring names one live answer for paths that get another** — tests/test_server_cr51.py `test_e2e_caller_text_in_a_tool_argument_is_not_stored`. The docstring says 400 `errors.badCommand` is Bullhorn's "live answer to these paths". One of the calls is `search_entities` with entity `SecretCo`. The cycle 3 record (the CR51 line this commit removes) gives `errors.searchUnknownEntity` as the live answer to `/search/SecretCo`. The result of the test no longer depends on the body, so only the docstring is wrong.
- **m6: PRD FR-25 does not carry the new cost** — CR51.md "Endpoint family" against PRD.md FR-25 (PRD.md is not in the diff). FR-25 says each record carries "the endpoint family with IDs removed (e.g. `search/Candidate`)", and US-57 promises a breakdown by endpoint. After this commit a failed request whose names have not yet succeeded in the process is recorded as `search/{other}`. CR51.md, the README and the plan state this; the PRD does not mention `{other}` at all. Every request is still counted.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
