# Review: Sprint 48 (CR52) review cycle 1 fixes: test that `main()` enables the Amplify log, Part B paging moves on by rows returned and stops on an empty page, T48.5 recorded as NOT RUN and required before deploy, test that the middleware writes off the event loop, corrected Sprint 47 verification line, and the cycle 1 minors

**Commit:** e1fbaea
**Date:** 2026-12-09
**Files changed:** 12

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: The new empty-page stop rests on a Bullhorn behaviour that is not in the build's list of things to confirm live** — src/bullhorn_mcp/amplify_estimate.py `_read_all`; IMPLEMENTATION-PLAN.md Sprint 48 "Unverified live" paragraph. Every Appointment and Sendout read now ends with a request whose `start` is at or past the last row, and the code expects `data: []` back. If Bullhorn answers such a request with an error instead, every `get_amplify_estimate` call returns `bullhorn_error`. Before this commit that request was only sent when a read ended on an exact multiple of 500 rows. The "Unverified live" list still names "offset paging past 961 rows" but not this. The T48.5 deploy gate ("every Part B read ... tested only against mocked answers") would hit it on the first live run, so it is not unguarded. This review's read-only probe was refused again ("Failed to get auth code. Status: 200", IP not whitelisted). The change also adds one Bullhorn request to each Part B read (two for a period under 500 rows instead of one), which the CR51 usage log will count.
- **m2: The plan's sprint heading and baseline still say Sprint 48 is "not reviewed"** — IMPLEMENTATION-PLAN.md line 5000 ("BUILT 2026-12-09 (planned 2026-12-08), not reviewed") and line 5 ("local commit only, not reviewed"). This commit changed the status table row to "in review" (cycle 1 m8); the other two lines in the same file were left as they were.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
