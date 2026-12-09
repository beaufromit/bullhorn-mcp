# Review: Sprint 47 (CR51) review cycle 5 fixes: comments and documents now state the fixed-path words and the one assumption behind the endpoint rule, PRD FR-25 / US-57 carry the rule's cost, and the E2E test gives each failure mode its own database

**Commit:** f634448
**Date:** 2026-12-09
**Files changed:** 6

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: README still lists "a made-up name" as always `{other}`** — README.md "What is stored". This commit added the "equals an accepted word" case to CR51.md, the comment above `_accepted_names` and the `endpoint_family` docstring (a caller word equal to an already accepted word, including fixed-path words such as `token`, is stored as that word). The README sentence still reads "Anything else is stored as `{other}`: ... a made-up name", with no such case. The words involved are fixed text from the code or real Bullhorn names, not private data.
- **m2: The plan's Review sub-heading still says STOPPED** — IMPLEMENTATION-PLAN.md, Sprint 47, "### Review (2026-12-08, 5 cycles, STOPPED at the safety valve, not pushed)". The status row and the sprint heading were changed in this commit to "resumed by the owner 2026-12-09 (cycle 5 minors fixed, cycle 6 pending)"; this sub-heading, in the same section, was not. The "State at the stop" paragraph under it ("The 6 minors are not fixed") is labelled as the state at the stop, so only the sub-heading is out of step.
- **m3: The new FR-25 bullet says "a name in the endpoint path" where the rule covers segments after the first** — PRD.md FR-25. The first segment (`search`, `entity`, `query`) is stored as written on any status, as the bullet's own example `search/{other}` shows. CR51.md, the README and the plan's P5 say "a segment after the first"; the PRD bullet does not.
- **m4: CR51.md's own FR-25 / US-57 text does not carry the amendment its status line announces** — CR51.md lines 3, 45 and 47. The status line now says "FR-25 and US-57 amended 2026-12-09 for the endpoint rule". The CR's copy of FR-25 and US-57 further down is unchanged and does not mention `{other}` or the cost. The copy is a summary and the rule is stated in the "Endpoint family" bullet of the same file, so nothing is contradicted.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
