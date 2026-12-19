---
name: weiyun-skills-verification-checker
description: Use when an agent has run Weiyun Skills (weiyun-skills by wscats) and its output is about to be trusted: verifies that Weiyun MCP file operations used the top level pdir_key, that upload block_sha_list values follow the streaming SHA1 rule with file_sha equal to the last block, and that delete and share calls carried the required confirmations. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside weiyun-skills; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: weiyun-skills
  subject-publisher: wscats
  subject-version: 1.0.10
---

# Weiyun Skills Verification Checker

Weiyun Skills drives Tencent Weiyun cloud drive through 12 MCP tools, including `weiyun.list`, `weiyun.list_by_category`, `weiyun.download`, `weiyun.delete`, `weiyun.upload`, `weiyun.gen_share_link`, `weiyun.rename_file`, `weiyun.rename_dir`, `weiyun.create_dir`, `weiyun.move_dir`, `weiyun.move_file`, and `check_skill_update`. Its uploads use a two stage protocol (pre-upload, then chunked upload) with hashes computed locally, and its delete and share operations act directly on a user's real files. That combination is exactly where a plausible looking success message can hide a wrong directory key, a mismatched hash, or an unconfirmed destructive call, so each result needs independent checking before it counts.

## What the subject claims

- Upload hashing is client side: `block_sha_list` is built with a streaming SHA1 over 512KB (524288 byte) blocks, and "`file_sha` must equal the last value of `block_sha_list`" or validation fails.
- The one click script `scripts/upload_to_weiyun.py` is the recommended upload route, with `scripts/gen_block_info_list.py` computing `block_sha_list`, `file_sha`, `file_md5`, `check_sha`, and `check_data` for manual calls.
- For download, share, and move operations, `pdir_key` must be the top level `pdir_key` from the `weiyun.list` response, not the file entry's own `pdir_key` field, which may be an empty string.
- Deleting a directory requires `dir_name`; without it the backend returns error 1192. `delete_completely=true` bypasses the recycle bin and is not recoverable.
- A transient `retcode=50000` (service busy) should be retried after 2 to 5 seconds, at most 3 times, and share passwords are exactly 6 characters of lowercase letters and digits.

## Failure modes this checker watches

**Wrong pdir_key source.** The agent copies `pdir_key` from a file entry inside `file_list` instead of the top level response field. The entry value is often empty, so downloads fail, share links open abnormally, or moves land nowhere, while the call itself may still report success. This is the subject document's most repeated warning, and the easiest error to miss in a transcript.

**Standard block SHA1 instead of streaming SHA1.** Weiyun does not use independent per block SHA1. Each non-final block value is the little endian internal register state of one shared SHA1 object, and only the last block is the standard big endian hexdigest. An agent that hashes blocks independently produces a `block_sha_list` that looks well formed and fails server validation, or worse, retries until the failure is misread as a server problem.

**file_sha not equal to the last block.** The server overwrites `file_sha` with the last block's SHA, so any pre-upload where the two differ is invalid from the start. Trusting a reported upload without checking this equality means trusting a transfer the protocol itself rejects.

**Delete without the required confirmations.** The subject requires explicit user confirmation for any `weiyun.delete` call, a separate second confirmation for `delete_completely=true`, an echoed target list before batch deletes, and a further confirmation for directories. A run that deletes on a vague instruction such as "clean up" or skips the `dir_name` field (error 1192) can remove the wrong items or fail silently mid batch.

**Share link created without a password or without confirmation.** A `weiyun.gen_share_link` call exposes everything under the shared item to anyone holding the short link. Skipping the pre-call echo of the target list, or omitting `passwd` without the user explicitly asking for no password, turns a private drive into a public one with no visible error.

**Upload target and token handling drift.** Uploading without `--pdir_key` can fail with "Cannot upload to a directory that you do not own", and passing `--token` on a command line persists the MCP token in shell history. A run that reports an upload while pointing at an unlisted local path chosen by wildcard may also have uploaded a file the user never named.

## Procedure

1. Re-read the run's tool calls and identify every `weiyun.*` call. For each download, share, rename, or move call, confirm the `pdir_key`, `src_pdir_key`, and `dst_pdir_key` values match the top level `pdir_key` of a preceding `weiyun.list` response, and refuse any call that used an empty string or a file entry's own field.
2. For uploads, recompute the parameters locally with `scripts/gen_block_info_list.py` on the same local file. Compare `block_sha_list`, `file_sha`, `check_sha`, and `check_data` against what was submitted, and check that `file_sha` equals the last entry of `block_sha_list` exactly.
3. For downloads, compare the downloaded file's byte size against the `file_size` returned by `weiyun.download`, and confirm the fetch carried the returned cookie and followed redirects.
4. For every `weiyun.delete` call, check the record for the user's explicit confirmation, the echoed target list with names and count, the `dir_name` on every directory item, and a separate second confirmation whenever `delete_completely=true`. Compare the response's `freed_index_cnt` against the confirmed list length.
5. For every `weiyun.gen_share_link` call, check that the shared items were echoed and confirmed first, that a 6 character `passwd` was set unless the user explicitly declined one, and that the returned `short_url` and password were both reported to the user.
6. Check the error record: 50000 responses should show waits and at most 3 retries, 1192 should trace back to a missing `dir_name`, and 117402 or 117407 should be reported as a token problem, not retried as a file problem.
7. Confirm the daily `check_skill_update` call ran before the first use of the day and that any `instruction` it returned was followed or surfaced to the user.

## Verdict form

`WEIYUN-SKILLS-VERIFY: PASS` or `WEIYUN-SKILLS-VERIFY: FAIL <mode> <evidence>` with fields: operations checked, pdir_key source, upload hash recomputation result, delete confirmations seen, share password state.

## Worked example

In an example run, an agent uploads a report with the manual MCP route and reports success after the pre-upload. The checker recomputes the parameters with `gen_block_info_list.py` and finds the submitted `block_sha_list` was built from independent per block SHA1 values, and that `file_sha` differs from the last block entry. The verdict is FAIL standard-block-sha1 with the two differing hash values as evidence, and the upload is redone through `scripts/upload_to_weiyun.py`, whose built in streaming SHA1 and retry logic produce a matching set.

## Limits

This checker cannot verify what the Weiyun server actually stored after a chunked upload completes; it can only confirm the submitted hashes were internally correct and recomputed from the local file. It cannot recover a file deleted with `delete_completely=true`, cannot tell who has opened a share link after creation, and cannot validate the MCP token's ownership beyond the error codes the service returns.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "weiyun-skills-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
