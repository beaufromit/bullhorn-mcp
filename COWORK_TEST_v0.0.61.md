You are running the live acceptance test for version 0.0.61 of our Bullhorn MCP connector (Sprint 46, CR50). It changes the upload tools and file reads:
- the upload box is always offered as the fallback;
- long file descriptions are cut to 500 characters on every read, with a new `get_file_text` tool to read the full text;
- `next_steps` follow the record hint and the file extension;
- `attach_cv` reports the file type;
- `attach_file` echoes the description;
- warning and hint wording is fixed;
- the box resource is renamed.

Run every step yourself, including making the test files and uploading them. Do not ask me to upload anything, except where a step says I drop a file in the upload box. Report results at the end in the format given.

## Before the test (owner, not you)

- [ ] v0.0.61 is deployed (`git pull`, `systemctl restart bullhorn-mcp.service`; HEAD `ab79441`) and the connector is reconnected in Cowork and on claude.ai web. The tool list shows 44 tools, including `get_file_text`. If `get_file_text` is missing, the client is showing a cached tool list: reconnect again.
- [ ] Cowork skills and prompts read `passed_match_check_id` (not the old success key) and do not name `ui://bullhorn/cv-upload-box.html`.

## Ground rules (read first, follow throughout)

1. **Live data. Writes are allowed ONLY to these records:**
   - JobOrder **51437**;
   - Candidate **173063** ("Testcase Cr-Fortyone");
   - ClientCorporation **10666** (read only in this test).
   Never attach to, create, update or add notes to any other record. If a step would write anywhere else, stop and tell me.
2. **Attach only fake test files** that you make yourself, each with "TEST RECORD, CR50 acceptance" in the body. Never attach a real person's document.
3. **Uploads:** for each file, call `request_file_upload(filename=<exact file name>)`. Add `entity` and `entity_id` only where a step says so. Send the file with the curl command it returns, unless the step says to use the box. Then check that `get_file_upload(upload_id)` shows `received`. Tickets expire 15 minutes after they are issued, so upload right before you use one.
4. **Do not accept any overwrite.** When `attach_cv` returns `pending_overwrites`, leave them; never call it again with `overwrite`.
5. Note every id you get back (upload ids, file ids). If a step fails, record the exact error text. Carry on with the steps that don't depend on it, and mark the dependent steps BLOCKED.

## Step 0: baseline and test files

0.1 **Baseline.** Read and write down the current files on each record:
- `get_job(51437, fields="id,fileAttachments[50](id,name,type)")`;
- `get_candidate(173063, fields="id,skillSet,fileAttachments[50](id,name,type)")`.

Files not in this baseline are the ones this test added.

0.2 **Make these files** in your working folder. Use real files, not renamed text.
- `cr50_t469_spec.docx`: a short fake job spec.
- `cr50_t469_cv.docx`: a short fake CV for "Testcase Cr-Fortyone": one job, one qualification, three skills (Excel, IFRS, Power BI).
- `cr50_t469_cv2.docx`: a copy of `cr50_t469_cv.docx` under a new name.
- `cr50_t469_image.png`: any small image.
- `cr50_t469_notes.md`: one line of text. This one must be refused.
- `cr50_t469_web.txt`: one line of text, for the web step (I drop it in the box).

## Part 1: box always offered, next_steps by hint (F1, F3, F7)

1.1 `request_file_upload(filename="cr50_t469_spec.docx", entity="JobOrder", entity_id=51437)`. Do not curl yet. Quote `next_steps` in full in your report.
- **Expected step 2:** names the job: `attach_file(entity='JobOrder', entity_id=51437, upload_id='...', type?, description?)`. It has no `parse_cv`, `create_candidate_from_cv` or `attach_cv`.
- **Expected step 3:** offers `show_upload_box(upload_id='...')`. It says "If no box appears, tell the user the file could not be sent and stop".
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

1.2 Call `show_upload_box(upload_id)` for the 1.1 upload and tell me the box is showing. I drop `cr50_t469_spec.docx` into it. Confirm with `get_file_upload` that it is `received`.
- Expected: the box renders in Cowork, worded for any file (not "CV"), and shows `received`.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

1.3 `attach_file(entity="JobOrder", entity_id=51437, upload_id=<1.1>, description="CR50 acceptance spec")`.
- Expected: `attached: true`, a `file_id`, `description: "CR50 acceptance spec"` echoed back (F5), `type` null, no warnings.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

1.4 `request_file_upload(filename="cr50_t469_image.png")` with no hint. You do not need to send it.
- Expected: `next_steps` give only `attach_file(entity, entity_id, upload_id='...', ...)`, with no `parse_cv` text.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

1.5 `request_file_upload(filename="cr50_t469_cv.docx", entity="Candidate", entity_id=173063)`. Keep this upload for Part 3.
- Expected: `next_steps` keep the CV path (`parse_cv`, then `create_candidate_from_cv` or `attach_cv`). The `attach_cv` call names `candidate_id=173063`, and the `attach_file` fallback names `entity='Candidate', entity_id=173063`.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

## Part 2: wording (F6)

2.1 **Same-name warning.** Upload `cr50_t469_spec.docx` again by curl, with no hint. Then `attach_file(entity="JobOrder", entity_id=51437, upload_id=...)`.
- Expected: attached, with one warning that reads "... (file id <1.3's file_id>). The new file was added alongside it." It says "file id", not "file ids".
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

2.2 **Refused type.** `request_file_upload(filename="cr50_t469_notes.md")`.
- Expected: `unsupported_file_type`. The allowed types are listed in `message`. The `hint` reads "Use one of the allowed types listed above, or convert the file (for example a .md file to .txt)." and does not repeat the list.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

## Part 3: attach_cv reports the type (F4)

3.1 Send the 1.5 upload (`cr50_t469_cv.docx`) by curl. Call `parse_cv(upload_id)`, review the parse, then `attach_cv(candidate_id=173063, upload_id=...)` with no `overwrite`.
- Expected: `written.file` has a `file_id`, `name: "cr50_t469_cv.docx"` and `type: "Original CV"`.
- Any differing field comes back in `pending_overwrites` and is not changed.
- skillSet still holds Excel, IFRS and Power BI, each once.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

3.2 **Type of a file attach_file put on the Candidate.** Upload `cr50_t469_cv2.docx` by curl with `entity="Candidate"` and `entity_id=173063`. Then:
1. `parse_cv(upload_id)`;
2. `attach_file(entity="Candidate", entity_id=173063, upload_id=..., type="Cover Letter")`;
3. `attach_cv(candidate_id=173063, upload_id=...)` with no `overwrite`.
- Expected: the `attach_cv` response has `written.file.already_attached: true` and `type: "Cover Letter"`, not "Original CV". Only one copy of `cr50_t469_cv2.docx` is on the Candidate.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

## Part 4: file text cap and get_file_text (F2)

4.1 `get_company(10666, fields="id,fileAttachments[50](id,name,description)")`.
- Expected: the call returns normally (it used to be too large). Every description over 500 characters is cut to 500 and carries `description_truncated: true` and `description_length`. Shorter descriptions have no flag. About 15 files are cut; report the count.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

4.2 `get_file_text(entity="ClientCorporation", entity_id=10666, file_id=899)`. Then pick the file with the largest `description_length` from 4.1 and read it all, passing `next_offset` until it is null.
- Expected: `length` matches `description_length`, and each page is at most 20,000 characters. The last page has `next_offset: null`. The pages joined back together make the full text.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

4.3 `get_file_text(entity="ClientCorporation", entity_id=10666, file_id=1)`.
- Expected: `file_not_found`, with a `files` list showing `id`, `name` and `isDeleted` for each file.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

4.4 `get_file_text(entity="Lead", entity_id=172990, file_id=1)`.
- Expected: refused (Lead is not supported). Nothing is read.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

## Part 5: upload box on claude.ai web (owner, in a web chat)

5.1 In a claude.ai web chat with the same connector:
1. `request_file_upload(filename="cr50_t469_web.txt", entity="JobOrder", entity_id=51437)`;
2. `show_upload_box(upload_id)`; I drop the file in;
3. `attach_file(entity="JobOrder", entity_id=51437, upload_id=...)`.
- Expected: the box renders and shows `received`, and the attach works. Record any difference from Cowork.
- [ ] PASS  [ ] FAIL  [ ] BLOCKED

## Part 6: the journal (owner runs this on the server)

6.1 After 1.2 and 5.1, run:

```bash
journalctl -u bullhorn-mcp.service --since "2 hours ago" | grep -E "client advertises MCP Apps|MCP App resource read"
```

- Expected: `MCP App resource read: ui://bullhorn/upload-box.html` for each box shown, and no line naming `cv-upload-box`.
- Expected: one `client advertises MCP Apps: True` or `False` line per session. Record the value for Cowork and for web.
- No upload token appears in clear (`/upload/<redacted>`).
- [ ] PASS  [ ] FAIL

## Report

End with:
1. A table: step | expected | actual | PASS / FAIL / BLOCKED. Add one line of detail for anything that isn't PASS, with the exact error text.
2. Every id used or created: upload ids and file ids per step, and the final file counts on 51437 and 173063 against the Step 0 baseline.
3. Anything that looked wrong even if the step passed: confusing hints, slow calls (over 20 seconds), wording that still says "CV" where the file is not a CV.
4. A cleanup list of every file this test attached (record, file id, name), so I can delete them in Bullhorn. Do not delete anything yourself.
