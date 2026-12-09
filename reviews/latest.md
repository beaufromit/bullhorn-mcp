# Review: Sprint 48 (CR52) build: Amplify activity log (`amplify_log.py`), estimate arithmetic and Bullhorn readers (`amplify_estimate.py`), middleware Chat events, update and shortlist hooks, admin-only `get_amplify_estimate` (tool 46), shared report argument check with `get_api_usage`

**Commit:** 9df8a37
**Date:** 2026-12-09
**Files changed:** 13

## CRITICAL

None.

## MODERATE

- **M1: No test fails when `main()` stops switching the Amplify log on** — src/bullhorn_mcp/server.py `main()` (`amplify_log.enable()`), tests/conftest.py `isolated_amplify_db`
  The autouse fixture calls `amplify_log.enable()` for every test, so no test depends on the one line in `main()` that turns recording on in the real server. Checked on a scratch copy: with that line replaced by `pass`, `tests/test_server_cr52.py`, `tests/test_amplify_log.py`, `tests/test_amplify_estimate.py` and `tests/test_server_cr51.py` all pass (192 passed). In production the result would be no Chat, Enrich Standard or Match data at all, with no error. Sprint 47 has this test for its own log (`tests/test_server_cr51.py`, "main() enables recording before startup enrichment"); Sprint 48 has no equivalent. `test_not_opened_at_import` only proves the log is off at import.

- **M2: Part B paging stops on the first page shorter than 500 rows, and nothing shows Bullhorn returns 500 rows for this field list** — src/bullhorn_mcp/amplify_estimate.py `_read_all`
  `_read_all` treats `len(data) < PAGE_SIZE` as the last page and moves the offset by a fixed 500, ignoring the `count` that `query_with_meta` returns. If Bullhorn answers a 500-row request with fewer rows while more remain, the rest are never read and the report is a silent undercount, which breaks the replan decision "a Bullhorn read failure returns an error, not a partial report". The Appointment read asks for `description` (full meeting invite bodies) on every row. The plan's only paging evidence is "961 rows with 961 distinct ids over 90 days", with no record of the field list used, and the build notes list "offset paging past 961 rows" as not confirmed. No test covers a short page that is not the last one. Whether Bullhorn shortens pages for this field list is not known: this review's own read-only probe was refused by Bullhorn ("Failed to get auth code. Status: 200", IP not whitelisted).

- **M3: The whole of Part B (Transcribe, Present, user join) ships without one live run** — src/bullhorn_mcp/amplify_estimate.py `estimate`, `_read_all`, `_emails`; IMPLEMENTATION-PLAN.md T48.5
  T48.5's live check is marked NOT RUN and its Verification list has no line for it. The build notes name what is unconfirmed: epoch-millisecond comparisons on Appointment `dateBegin` / `dateEnd` and Sendout `dateAdded`, the shape of `owner` and `user`, whether Sendout has `isDeleted`, and CorporateUser `id IN (...)` with `exclude_deleted=False`. Every Part B test mocks these answers with respx, so the suite cannot detect a wrong assumption. The expected figures (about 135 meetings, Present about 360) were never compared with the tool's output. This is the repo's documented live-API blind spot (db78771, `search_emails` `entityId`): a plausible query shape passed review and failed on every live call. This review could not run the check either (same auth refusal).

- **M4: No test fails when the middleware writes to SQLite on the event loop** — src/bullhorn_mcp/server.py `_CallContextMiddleware._record_call`, tests/test_server_cr52.py `_call`
  Build note D1 states that the middleware only holds the event (`write=False`) and flushes in an executor so the loop never waits on SQLite; this is the Sprint 47 cycle 1 M2 finding carried over. Checked on a scratch copy: with `write=False` changed to `write=True` (a synchronous write on the event loop, up to the 50 ms busy wait per call), all 192 tests in the four files above pass. The test helper `_call` runs `amplify_log.flush(wait=True)` after every call, so the stored rows are the same either way. The only `write=False` test (`test_held_events_written_at_exit_flush`) tests the log module, not the middleware.

- **M5: Shipped Sprint 47 code and tests were restructured beyond what the sprint planned** — src/bullhorn_mcp/server.py `_parse_report_args` / `get_api_usage`; tests/conftest.py `served_over_http`; tests/test_server_cr51.py
  The plan names one Sprint 47 helper for reuse (`_usage_admin_error`, Sprint 47 P8: "Sprint 48 reuses this helper") and lists no change to `get_api_usage`. The diff moves the body of the tagged `get_api_usage` (v0.0.62) into a new shared function (D6) and moves the HTTP test helper out of `tests/test_server_cr51.py` into `tests/conftest.py`, editing that file's imports and two call sites (D9). The Verification line "Sprint 47 tests unchanged" is ticked although `tests/test_server_cr51.py` is in the diff. Both moves are declared as deviations, and the 71 tests pass; they are still refactoring of code outside the sprint's task list.

## MINOR

- **m1: A successful update whose read-back fails records no fields** — src/bullhorn_mcp/server.py `update_job`, `update_record`. `record_fields` runs after `client.update` returns, and `client.update` raises when its GET after the write fails. Bullhorn has then received the fields, but Enrich Standard does not count them. P3 says the count is of what was "successfully wrote"; no test covers this case.
- **m2: The 366-day limit is not in the tool's description** — src/bullhorn_mcp/server.py `get_amplify_estimate` docstring. The caller learns of the cap (P9) only from the `invalid_argument` answer. The docstring's summary and Args are the tool's interface.
- **m3: The notes explain `(unknown)` but not the other two user labels** — src/bullhorn_mcp/amplify_estimate.py `NOTES`. Rows can carry `(none)` (stdio events, counted for Enrich and Match) and `user:<id>` (a CorporateUser with no email). Neither appears in `NOTES`, the tool description or the README paragraph.
- **m4: A meeting with a missing or earlier `dateEnd` counts as a meeting with 0 activities, untested** — src/bullhorn_mcp/amplify_estimate.py `_blocks` and the Transcribe loop. Such a row adds 1 to `transcribe_meetings` and 0 to `transcribe`. The query's `dateEnd < now` makes a null unlikely to arrive; no test covers a non-integer or reversed `dateEnd`.
- **m5: The module docstring says a report is right "even while the file cannot be written", which holds only if the file can still be opened** — src/bullhorn_mcp/amplify_log.py docstring and `read_events`. After a non-busy write failure the connection is closed; `read_events` reopens it with `O_CREAT | O_RDWR`, sets WAL and runs `CREATE TABLE`. If that fails, the tool returns `amplify_log_unavailable` and the held events are not reported. `test_read_events_includes_events_still_held` stubs `_write_held`, so it covers only the case where the connection still works.
- **m6: `read_events` creates the database file with recording off** — src/bullhorn_mcp/amplify_log.py `read_events`. The docstring says scripts that import the server create no file; a script that calls `get_amplify_estimate` without `enable()` creates it.
- **m7: `_tool_result_failed` parses the whole result text on the event loop for every tool call** — src/bullhorn_mcp/server.py. D1 keeps SQLite off the loop; the `json.loads` of each result (file text and CV previews can be tens of thousands of characters) runs on it.
- **m8: The plan's sprint table still says Sprint 48 is PLANNED** — IMPLEMENTATION-PLAN.md, status table row "| Sprint 48 | **PLANNED** (2026-12-08) |". The sprint heading was changed in this commit to "BUILT 2026-12-09 ... not reviewed".
- **m9: `BULLHORN_AMPLIFY_DB` sits under the "API usage log (CR51)" heading** — .env.example. The CR52 variable has no section heading of its own, in a file where the owner's rule is that the two logs stay unrelated.
- **m10: A section comment labels the wrong class** — tests/test_server_cr52.py. The comment "T48.2: Enrich Standard events" sits above `TestCallEventsOverHttp` (a Chat test); `TestEnrichEvents` follows it.
- **m11: `test_transcribe_future_excluded_by_query` asserts only the query text** — tests/test_amplify_estimate.py. No future meeting is in the mocked answer, so the test shows the `dateEnd < now` clause is sent, not that a future meeting is left out. This is consistent with the filter being server-side, and falls under M3.
- **m12: Line endings of three test files not checked by this review** — tests/test_server.py (fully CRLF), tests/conftest.py, tests/test_server_cr51.py. The shell check was refused by the privacy plugin. The other changed files were checked: new files are LF, `server.py` and `README.md` additions are LF, `IMPLEMENTATION-PLAN.md` additions are CRLF.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
