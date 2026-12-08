# Review: Sprint 47 (CR51) review cycle 2 fixes: the writing thread goes round again for counts that arrive while it writes, `not_yet_saved` limited to the report's date range, the entity segment stored as `{other}` when Bullhorn answers that the entity does not exist, `group_by` string form documented, stale plan notes and test count, shared test helpers moved to conftest

**Commit:** 2ecd0ff
**Date:** 2026-12-08
**Files changed:** 11

## CRITICAL

None.

## MODERATE

- **M1: The unknown-entity check misses Bullhorn's usual answer to a made-up name, so `jane_doe` (the cycle 2 m3 example) is still stored as written, and the tests mock a response Bullhorn does not give** — src/bullhorn_mcp/usage_log.py `_UNKNOWN_ENTITY_MARKS`, `_unknown_entity`; tests/test_usage_log.py `test_made_up_entity_bullhorn_rejects_is_not_stored`; tests/test_server_cr51.py `test_e2e_caller_text_in_entity_is_not_stored`; CR51.md, README.md, IMPLEMENTATION-PLAN.md P5, `endpoint_family` docstring.
  Live, read-only GETs on 2026-12-08: Bullhorn answers `errors.unknownEntity` / `errors.searchUnknownEntity` only for a capitalised name with no underscore (`Zzz1`, `SecretCo`, `JaneDoe`). A name that starts with a lower-case letter or contains an underscore gets a 400 with `errors.badCommand` ("Unknown or badly structured command: /query/jane_doe."). Seen on `/query/jane_doe`, `/query/Jane_Doe`, `/query/joborder`, `/search/jane_doe`, `/search/candidate`, `/meta/jane_doe`, `/entity/jane_doe/1`, `/entity/candidate/1`. None of these match a mark, so `_unknown_entity` returns False and the name is stored as written. Only `/entityFiles` and `/file` answer `jane_doe` with "for 'entityName'".
  So m3 is fixed only for names in Bullhorn's own CamelCase form. A lower-case or snake_case name, which is the likelier shape for a person's name typed into an entity argument (`jane_doe`, `janedoe`), still creates a row that is never pruned.
  The documents state that the remaining gap is only "no response, a 5xx, a 401". That is wrong: an ordinary 400 `errors.badCommand` also leaves the name in place.
  The tests do not catch this because they give `/query/jane_doe` (the E2E `query_entities` call, and the `query_entities` / `search_entities` respx side effect) an `errors.unknownEntity` or `errors.searchUnknownEntity` body. The E2E docstring says "Bodies are Bullhorn's own (live, 2026-12-08)", but Bullhorn does not return those bodies for those paths. The tests pass because of a mocked response Bullhorn does not send. This is a new class of issue: the documented live-API blind spot, where the mock encodes an unverified assumption.

## MINOR

- **m1: An echoed field name can hide a real entity** — src/bullhorn_mcp/usage_log.py `_unknown_entity`. The marks are matched anywhere in the response text, and Bullhorn echoes caller text in some 400 messages. Live: `GET /entity/Candidate/173063?fields=unknownEntity` and `GET /meta/Candidate?fields=unknownEntity` both return 400 "Invalid field 'unknownEntity' at position 1.", and `_unknown_entity` returns True for them. A field argument containing `unknownEntity` on a real entity therefore stores the entity as `{other}`. The count is kept and only attribution is lost. The comment above `_UNKNOWN_ENTITY_MARKS` says only Bullhorn's "entity does not exist" answers match.
- **m2: The request thread that is writing has no limit on how long it keeps writing** — src/bullhorn_mcp/usage_log.py `_flush`. With `wait=False`, the thread that holds `_lock` goes round again whenever `_pending` is non-empty after a successful write. If other threads keep recording, that one request thread keeps writing their counts before its own tool call can return. The module docstring and `record` say recording "never waits on a busy database", and the README says "Recording never holds up a tool". Under steady concurrent traffic, one request can be held up by other requests' writes.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
