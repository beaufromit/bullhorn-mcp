# Review: Sprint 49 review cycle 1 fixes: int record ids range-checked without str(), test rename, T48.5 example test moved to 13:00, T48.5 Verification line and build-notes file count reworded

**Commit:** e8473b8
**Date:** 2026-12-09
**Files changed:** 6

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: Build notes still call the `bool` guard an untestable equivalent mutant** — IMPLEMENTATION-PLAN.md, Sprint 49 "Build notes", the "Mutation check" bullet: "**Not caught: dropping the `bool` guard in `_positive_record_id`.** It is an equivalent mutant: without the guard `True` becomes the string `True`, which the pattern refuses anyway, so the True/False cases still pass and no test can pin it." The m1 fix changed the int branch to `return value if 0 < value < 10**10 else None`, so `True` no longer goes through `str()` and the pattern. Without the guard, `True` now passes the range check and comes back as an accepted id, and the `True` case in `BAD_IDS` (tests/test_server_cr53.py) would fail. The mutant is no longer equivalent and is now pinned, but the bullet (outside the lines this commit edited in the same section) still says no test can pin it.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
