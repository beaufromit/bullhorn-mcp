# Review: Sprint 47 (CR51) Bullhorn API call usage log: SQLite request counters, call-context middleware, hooks in client.py and auth.py, admin-only `get_api_usage` (tool 45)

**Commit:** 4941b99
**Date:** 2026-12-08
**Files changed:** 14

## CRITICAL

None.

## MODERATE

- **M1: Caller-supplied text is stored in the `endpoint` column, permanently** — src/bullhorn_mcp/usage_log.py: `endpoint_family`, `record`; README.md "API usage log" paragraph
  `endpoint_family` replaces only all-digit segments and keeps every other segment as given. The entity segment of a REST path comes straight from a tool argument, so free text from the caller lands in the table. Reproduced through the real server with a mocked 400: `search_entities(entity="Candidate/jane.doe@example.com/Secret Co", ...)` stored the rows `meta/Candidate/jane.doe@example.com/Secret Co` and `search/Candidate/jane.doe@example.com/Secret Co`; `query_entities(entity="Zzz Not An Entity 12345", ...)` stored `query/Zzz Not An Entity 12345`. Each distinct string is a new row, kept indefinitely with no pruning, so any signed-in user (or a model guessing entity names) can grow the table without bound. This contradicts the `endpoint_family` docstring ("no record IDs or query values are stored"), CR51's premise that the table "stays small", and the README's statement of what is stored. No test covers a non-ID, non-entity segment.

- **M2: `record` can hold every Bullhorn request for 5 seconds and then lose the count** — src/bullhorn_mcp/usage_log.py: `record`, `_connection`
  `record` runs the UPSERT while holding the process-wide `_lock`, with `timeout=5.0` and `busy_timeout=5000`. Measured: with another connection holding a write lock on the same file, one `record` call took 5.007 s, logged "database is locked", dropped the count and closed the connection. For those 5 seconds every other worker thread's Bullhorn request waits on `_lock`, and each then waits its own 5 seconds in turn. FR-25 says "Recording shall never block or fail a tool" and that every request is recorded; the module docstring says "never blocks a tool for long". The design names a second process on the same file as a supported case (WAL comment in `_connection`). `test_wal_mode_and_second_connection_can_write` covers only a second writer that has already committed; no test covers a busy database. Not reachable on the single-process box without something else opening the file, hence MODERATE.

## MINOR

- **m1: `group_by` given as a string bypasses the error envelope** — `get_api_usage(group_by="day")` over MCP returns a raw pydantic `ToolError` ("Input should be a valid list"), not the `invalid_argument` envelope P9 promises. The `isinstance(keys, list)` branch in `get_api_usage` is unreachable over MCP and untested. This schema validation also runs before `_usage_admin_error`, so a refused caller does get an argument error first, contrary to the build note "a refused caller learns nothing else".
- **m2: `tracking_started` is a UTC hour in a different format from the rows** — `report` returns `2026-12-08T16:00Z` while `hour` rows are local `2026-12-08 16:00`. The tool description says only "when counting began". The build notes record this as "noticed, not changed".
- **m3: Report cost grows with the whole table** — `report` loads every (hour, dimension) row in range into Python and converts each one before the 1,000 row cap applies. Measured on about 504,000 rows (one year, 15 users, 10 tools): `group_by=["hour","user","tool"]` took 7.4 s to return 1,000 truncated rows. The table is kept indefinitely.
- **m4: A persistent database fault logs one WARNING per Bullhorn request** — `record` reopens the connection (mkdir, connect, pragmas) and warns again on every request while the fault lasts. The report gives no sign that counts were lost.
- **m5: Database file is created with default permissions** — `_connection` creates the file (mode 0644 under the usual umask) holding staff emails in clear. The match log beside it hashes identifiers.
- **m6: `client.py` and `auth.py` now import `fastmcp` at import time** — through `usage_log` to `call_context`. Any process that imports `BullhornClient` (the inline live scripts in CLAUDE.md, `scripts/*.py`) now loads FastMCP and writes a usage database in the home directory. The second half is in the build notes; the import dependency is not.
- **m7: Admin gate decides access on `email` / `preferred_username`** — `_usage_admin_error` via `call_context.current_user`. This is the first authorization decision (not attribution) keyed on these claims; neither is an immutable identifier. Owner approved "admins by email" in CR51; logged for the record.
- **m8: `test_calls_outside_tools_record_none` does not test calls outside tools** — tests/test_server_cr51.py. It calls `usage_log.record` directly with a patched token; no startup or non-tool code path is exercised. It duplicates the first half of `test_record_carries_user_and_tool_from_context`.
- **m9: E2E runs under the stdio bypass** — tests/test_server_cr51.py `test_e2e_get_job_then_usage_report`. T47.6 specifies the report call "as an admin". No test sends a real bearer token through the real `server.mcp` to the admin gate; the gate tests call `server.get_api_usage` directly with `get_access_token` patched, and the HTTP token test uses a probe server.
- **m10: `_rows()` in tests/test_server_cr51.py never closes its connection** — `with sqlite3.connect(...)` only commits. Each call leaves an open handle on the per-test database.
- **m11: `test_user_recorded_from_bearer_token_over_http` picks its port by bind, close, then reuse** — another process can take the port in between. It also starts a real uvicorn server inside the unit suite.
- **m12: Mid-file import block in tests/test_usage_log.py** — a second import section with `# noqa: E402` halfway down the file, and `TOKEN` / `_rows` helpers duplicated across the three new test files.
- **m13: Plan text and code disagree on the hour label and range method** — IMPLEMENTATION-PLAN.md P7 still says `YYYY-MM-DD HH:00` and "converts the local date range to UTC hour bounds"; the code emits `HH:MM` and pads the UTC window by a day each side. Only the build notes carry the real behaviour.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
