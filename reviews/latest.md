# Review: Sprint 47 (CR51) review cycle 3 fixes: the unknown-entity check reads `errorMessageKey` (now including `errors.badCommand`) instead of searching the response text, the file-endpoint message is matched from its start, a request thread makes at most 2 writes, tests and documents updated to match

**Commit:** 53217b0
**Date:** 2026-12-08
**Files changed:** 7

## CRITICAL

None.

## MODERATE

- **M1: On `errors.badCommand` the real entity is replaced and the caller text that caused the error is kept, and the documents say this cannot happen** — src/bullhorn_mcp/usage_log.py `endpoint_family` (the `unknown_entity` branch and its docstring), comment above `_UNKNOWN_ENTITY_KEYS`; CR51.md "Endpoint family"; README.md "What is stored"; IMPLEMENTATION-PLAN.md P5.
  `errors.badCommand` is Bullhorn's answer to any path it cannot parse, not only to an unknown entity. When the bad part is a later segment, `endpoint_family` still replaces segment 2 (the real entity) and keeps the later segment as written.
  A tool reaches this today. `search_notes` passes `entity_filter["id"]` into the path without checking that it is a number (the argument is an untyped dict). Live read-only GET, 2026-12-08: `/entity/Candidate/jane_doe/notes?fields=id&count=500&start=0` returns 400 `errors.badCommand`, and the row is stored as `entity/{other}/jane_doe/notes`. So a name-shaped value typed into the filter id makes its own row that is never pruned, and the row no longer says which entity it was for. Before this commit the same call stored `entity/Candidate/jane_doe/notes`: the caller text was already stored, and this commit's new rule hides the wrong segment.
  The `endpoint_family` docstring says the entity "is the only caller text in a path". The "What is left" sentence rewritten in this commit (docstring, CR51.md, README, P5) lists only made-up entity names whose request fails with another answer. Neither is true for this path. No test covers an `errors.badCommand` answer whose cause is a segment other than the entity.
  This is a new class of issue (the cycle 1 M1 and cycle 2 M1 family: caller text in the endpoint column), not one of the eight known patterns.

## MINOR

- **m1: The documents and comments describe when a real entity is stored as `{other}` more narrowly than Bullhorn behaves** — src/bullhorn_mcp/usage_log.py comment above `_UNKNOWN_ENTITY_KEYS`; CR51.md "Endpoint family"; README.md "What is stored"; IMPLEMENTATION-PLAN.md P5. Checked with live read-only GETs on 2026-12-08. Only attribution is affected: the count is kept in every case.
  - The text says `errors.searchUnknownEntity` is the answer "for a made-up name in Bullhorn's own form". Bullhorn also gives it for real entities that have no search index: `/search/Tearsheet`, `/search/CorporateUser` and `/search/CandidateFileAttachment` all return 400 `errors.searchUnknownEntity` and are stored as `search/{other}`. "A real entity keeps its endpoint on other errors" does not mention this case.
  - The text gives "an unknown association" as the case where a real entity gets `errors.badCommand`. An unknown association that starts with a lower-case letter and has no underscore (`/entity/Candidate/173063/bogusAssoc`) returns a 500 "Invalid property 'bogusAssoc' requested from entity 'Candidate'" with no key, and the entity is kept. `errors.badCommand` comes for an association with a capital first letter or an underscore (`SecretThing`, `bogus_assoc`), and also for cases the text does not list: no ID (`/entity/Candidate`), a non-numeric ID (`/entity/Candidate/abc`), an extra segment (`/meta/Candidate/x`, `/entity/Candidate/173063/primarySkills/x`).
- **m2: The file-endpoint comment and test body do not match Bullhorn's answer** — src/bullhorn_mcp/usage_log.py comment "/entityFiles and /file send no key"; tests/test_usage_log.py `UNKNOWN_FILE`. Live 2026-12-08: `/entityFiles/jane_doe/1`, `/entityFiles/SecretCo/1` and `/file/SecretCo/1/1` all return `"errorMessageKey": "errors.invalidEnumParam"` with the "Invalid value ... for 'entityName' must be one of [...]" message. The `UNKNOWN_FILE` body has no `errorMessageKey`, and the parametrised test's comment says each path is paired with the answer Bullhorn gave. The code gives the right result for the real answer (checked by passing the live response to `_unknown_entity`).
- **m3: `_unknown_entity` docstring is stale** — src/bullhorn_mcp/usage_log.py `_unknown_entity`. It still says "True when Bullhorn's response says the entity in the path does not exist". It now also returns True for `errors.badCommand` on a real entity. The `record` argument text for `response` has the same wording.

## Verdict

NO CRITICAL ISSUES. This diff is clear to push.
