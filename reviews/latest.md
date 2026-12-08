# Review: Sprint 47 (CR51) review cycle 1 fixes: endpoint segments that are not IDs or name-shaped stored as `{other}`, non-blocking `record` with in-memory held counts and an exit flush, server-only recording via `usage_log.enable()` in `main()`, `tracking_started` in the report zone, string `group_by`, 0600 database file, lazy FastMCP import in `call_context`, test fixes

**Commit:** c165877
**Date:** 2026-12-08
**Files changed:** 12

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: Counts are held in memory during normal concurrent use too, not only when the database is locked or failing** — src/bullhorn_mcp/usage_log.py `_flush`, `record`. A thread that holds `_lock` writes only the batch it took when it started. A count added by a second thread after that has to wait: its non-blocking `acquire` fails and it returns. If no other request follows, the count stays in `_pending` until the next request, a report, or exit, and it is lost if the process is killed. The `_flush` docstring says "that thread or the next request writes our count", but the thread that holds the lock does not write it. The README presents holding as something that happens only "If the database is locked or failing".
- **m2: `not_yet_saved` is not limited to the report's date range** — src/bullhorn_mcp/usage_log.py `report`. It sums every held count, whatever its hour. A report on a past range can then say its totals are missing requests that fall outside that range. The docstring says it "gives how many requests the totals are missing".
- **m3: A made-up entity name with a Bullhorn-name shape is still stored and still adds a row** — src/bullhorn_mcp/usage_log.py `endpoint_family`. Review M1 is partly fixed. Free text with spaces, `@` or `.` is replaced, but a name-shaped argument (`jane_doe`, `SecretCo`, `Zzz1`, `Zzz2`, ...) is kept as written, and every distinct value makes a new row that is never pruned. This is documented in CR51.md, P5 and the README, but the owner has not explicitly accepted it as a residual of M1.
- **m4: The `group_by` argument description does not mention that a string is accepted** — src/bullhorn_mcp/server.py `get_api_usage`. The schema now allows `list[str] | str`, and the plan's P9 and CR51.md describe the comma-separated string form. The Args text still describes only a list of keys (default `["day"]`).
- **m5: Stale build notes in IMPLEMENTATION-PLAN.md** — the Sprint 47 build-notes bullet "`hour_utc` format is `YYYY-MM-DDTHH:00Z` ... `tracking_started` returns it as stored (UTC)" was not updated for m2. The "Noticed, not changed" bullet still says a long report makes "requests wait, none are lost", but with the non-blocking `_flush` requests no longer wait.
- **m6: Recorded test count is stale** — IMPLEMENTATION-PLAN.md "Expected test count after Sprint 47" still gives 1,821 passing. The suite at c165877 passes 1,853 (`.venv/bin/pytest -q`, 2026-12-08).
- **m7: Test modules import helpers from another test module** — tests/test_call_context.py and tests/test_server_cr51.py import `TOKEN` / `_rows` from `tests.test_usage_log`. This removes the duplication flagged in m12 but makes two test files depend on a third and load all of its imports (respx, duplicate retrieval, the client). Shared helpers in this repo otherwise live in `tests/conftest.py`.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
