# Review: Sprint 49 post-tag follow-up: dead `.strip()` removed from the `search_entities` Note check, six more bad entity names in `BAD_ENTITY_NAMES`, one more Dax description case, plan updated to 2,223 tests

**Commit:** e5a17ec
**Date:** 2026-12-09
**Files changed:** 4

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: the echo check is vacuous for two of the six new names** — tests/test_server_cr53.py `test_bad_entity_name_sends_nothing`.
  `assert entity not in json.dumps(result)` cannot fail for `"Cändidate"` or `"Candidate\n"`. `format_response` and `json.dumps` both write `ä` as `ä` and the newline as `\n` (two characters), so the raw string is never in the dump even if the response echoed the caller's text (checked: `"Cändidate" in json.dumps({"x": "Cändidate"})` is False, same for the newline case). For these 8 cases the comment "the caller's text is never echoed" is not tested.

- **m2: the `None` and `5` cases pin a path no MCP caller can reach** — tests/test_server_cr53.py `BAD_ENTITY_NAMES`.
  The tests call the tool functions directly. Over MCP, FastMCP's pydantic check refuses a non-string `entity` before the function runs (checked with `fastmcp.Client` on `get_entity_fields`: `is_error` True, "Input should be a valid string", no `invalid_entity` body). The 8 cases guard only the `isinstance` branch of `_entity_name_error` for in-process callers, and the plan's wording ("the rule is pinned across the four generic tools") does not say so.

- **m3: the dead-code removal stops halfway** — src/bullhorn_mcp/server.py `search_entities`.
  The commit removes `.strip()` because `_entity_name_error` has already refused padded names. By the same reasoning `(entity or "")` is dead: past the check, `entity` is always a non-empty `str`. The line keeps one guard the commit's own argument says cannot fire.

- **m4: CR53.md and CR54.md still give 2,198 as the measured final** — CR53.md:356 and CR54.md:229 ("Measured final ... 2,198 passing") are not in the diff. IMPLEMENTATION-PLAN.md now records 2,223 in three places, so the two CR files disagree with the plan on the current count.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
