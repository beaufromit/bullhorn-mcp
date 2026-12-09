# Review: Sprint 49 build: CR53 path argument checks (search_notes entity_filter, entity name shape in the four generic tools, update_record wording) and CR54 Transcribe Dax and overlap rules

**Commit:** 948b801
**Date:** 2026-12-09
**Files changed:** 10

## CRITICAL

None.

## MODERATE

None.

## MINOR

- **m1: `_positive_record_id` raises on an int of more than 4,300 digits** — src/bullhorn_mcp/server.py, `_positive_record_id`. The int branch calls `str(value)` before the pattern is applied. For an int past Python's 4,300-digit conversion limit `str()` raises `ValueError`, and `_check_note_filter` runs outside the `try` in `search_notes`, so the tool raises instead of returning `invalid_argument` (run offline: `server._positive_record_id(10**5000)` raises; through the in-memory `fastmcp.Client` the call comes back as a tool error, with no client call made). CR53 Assumption 6 names this same limit as the reason for the 10-digit cap, but only for the string form. Reach: in-process callers only. Over the wire the MCP JSON parser refuses a number that long before the tool runs (`JSONRPCMessage.model_validate_json` gives "number out of range" for a 5,000-digit integer). `BAD_IDS` in tests/test_server_cr53.py has `"9" * 5000` as a string and `10**12` as an int, and no int past the limit.

- **m2: Test name and parametrize no longer match what the test covers** — tests/test_server.py, `TestSearchEntitiesNoteEmptyIndexWarning::test_entity_name_match_is_case_and_space_insensitive`. After the `"  Note  "` case was removed the test is parametrised over the single value `["note"]`, and its name still says "space_insensitive" although a padded name is now refused (the docstring was corrected, the name was not).

- **m3: `test_t48_5_example_shape` does not place the meetings at 13:00** — tests/test_amplify_estimate.py, `TestTranscribeOverlaps::test_t48_5_example_shape`. `appt()` starts its day at 10:00 UTC (`ms()` defaults `h=10`), so `begin_min=13 * 60` puts the five invites and the real call at 23:00, running to 02:30 the next day. CR54 and the plan describe this case as "at 13:00", and the neighbouring `test_dax_removed_before_merge` subtracts 600 to get 13:00. The asserted figures are not affected.

- **m4: The ticked T48.5 Verification line still says it is open** — IMPLEMENTATION-PLAN.md, Sprint 48 Verification, the line starting `- [x] **T48.5 live check: RUN 2026-12-09; closed by CR54`. The rest of the line was left as it was: "open item T48.5-O1 ... needs the owner's decision before deploy" and "this line is ticked when T49.9 passes". One line now says both closed and awaiting a decision.

- **m5: Build notes understate the files in the commit** — IMPLEMENTATION-PLAN.md, Sprint 49 "Build notes", the "Unchanged" bullet: "`git diff --stat` lists only the six planned files plus the new test file". The commit's stat lists ten files: those seven plus CR53.md, CR54.md and IMPLEMENTATION-PLAN.md.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
