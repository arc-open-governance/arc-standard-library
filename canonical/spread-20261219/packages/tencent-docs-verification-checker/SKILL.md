---
name: tencent-docs-verification-checker
description: Use when an agent has run 腾讯文档 TENCENT DOCS (tencent-docs by liyang58) and its output is about to be trusted: verifies that created or edited documents exist at the returned file_id with the intended content and type, that local files went up through the import_file.sh import channel rather than being recreated, and that deletions and async tasks were confirmed complete. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside tencent-docs; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: tencent-docs
  subject-publisher: liyang58
  subject-version: 1.0.31
---

# 腾讯文档 TENCENT DOCS Verification Checker

Tencent Docs operates the docs.qq.com cloud document platform through an MCP tool set called with `mcporter call "tencent-docs" "<tool>"`. It creates and edits eight document types (smartcanvas as the preferred default, sheet, slide, mind, flowchart, doc, form, and smartsheet), manages knowledge base spaces and nodes, reads and searches content through `get_content` and `manage.search_file`, clips web pages through `scrape_url` and `scrape_progress`, and moves local files to the cloud through `import_file.sh` followed by `manage.async_import` and `manage.import_progress`. Every one of those operations returns an identifier and a success response, and every one can still have produced the wrong document, in the wrong place, with the wrong content. This checker reads the result back before it counts.

## What the subject claims

- Default routing: "新增文档优先使用 `create_smartcanvas_by_mdx`" and existing documents are edited with the `smartcanvas.*` tools, unless the user explicitly specifies another format; MDX is compatible with all Markdown syntax and needs no conversion or `content_format` switch.
- Local files are never recreated: "一律使用 `import_file.sh` → `manage.async_import` → `manage.import_progress` 统一上传通路，保留原文件结构，不要用 `create_*` 工具重新生成内容".
- Identity rule: "`node_id` 即 `file_id`", so a space node and its document are the same identifier, and every `create_*` tool supports `parent_id` to place a document in a specified directory.
- Deletion is scoped by default: `delete_space_node` removes only the current node with `remove_type=current`, and `all` recursively deletes every child node.
- Every API response carries `error` (empty on success) and a `trace_id`, and the tool schema returned by `mcporter list tencent-docs` governs when a reference document disagrees with it. Known failure codes include 400006 for token authentication failure, 400007 for insufficient VIP permission, and 400008 for insufficient credits.

## Failure modes this checker watches

**Created document that cannot be read back.** A create call returns a `file_id`, but `get_content` on that ID returns different content, an empty document, or an error the agent never surfaced. Long MDX content can be truncated or misrendered, and without a read back the user is told a document exists that does not hold what they wrote.

**Wrong type or wrong route.** A structured data task built as a smartcanvas instead of a sheet or smartsheet, or a slide request routed to a document tool, produces a polished artifact of the wrong kind. The subject's scene routing table is specific about which type serves which task, and the default to smartcanvas is only a default, not a universal answer.

**Local file recreated instead of imported.** When a user asks to save or archive a local file, an agent that retypes its content through `create_smartcanvas_by_mdx` loses original formatting, embedded structure, and anything it did not read. The subject mandates the `import_file.sh` and `manage.async_import` channel precisely to preserve the original file.

**Parent and placement drift.** A document created without the requested `parent_id` lands in the root instead of the target folder or space, and a node operation that confuses `node_id` with a separate document ID acts on the wrong item. In a shared space, a misplaced or misidentified document is hard for the user to even find.

**Recursive deletion beyond intent.** `delete_space_node` with `remove_type=all` removes a whole subtree. A run that passes `all` where the user named one node, or that deletes without first listing the children, destroys documents the user never agreed to remove, with no recycle step in the workflow.

**Async task declared done while still running.** Slide creation (`create_slide`) and web clipping (`scrape_url` with `scrape_progress`) are asynchronous. An agent that reports completion from the submission response, without polling progress to a finished state, hands the user a link to a document that is incomplete or was never produced. The same applies to `manage.import_progress` after an import.

## Procedure

1. Take every returned `file_id` (remembering `node_id` and `file_id` are the same) and read the document back with `get_content`. Compare title, type, and content against what was requested; for long content, check the opening, a middle section, and the ending for truncation.
2. Confirm the document type matches the scene routing for the task (sheet for calculation and filtering, smartsheet for structured data management, slide for presentations, smartcanvas as the stated default for reports and notes) and that Markdown content went in as MDX without a format conversion step.
3. Verify placement: list the target folder or space with the manage and space tools and confirm the new node sits under the requested `parent_id`, not the root.
4. For local file saves, inspect the operation record: the run must show `import_file.sh`, `manage.async_import`, and a completed `manage.import_progress`, and no `create_*` regeneration of the file's content.
5. For async work, confirm the progress polling reached a completed state (`scrape_progress` for clipping, the slide task's completion, `import_progress` for imports) before any completion claim, and record the final state in the verdict.
6. For deletions, confirm the target list was shown first, that `remove_type=current` was used unless the user explicitly asked for the subtree, and that the node is actually gone on a follow up listing while its siblings remain.
7. Check the response record for silent errors: any non-empty `error` field, and codes 400006, 400007, or 400008 explained to the user as the auth, permission, or credit problems they are, with the `trace_id` preserved for support.

## Verdict form

`TENCENT-DOCS-VERIFY: PASS` or `TENCENT-DOCS-VERIFY: FAIL <mode> <evidence>` with fields: file_id, document type and placement confirmed, read back content match, import channel used where applicable, async task final state, deletion scope if any.

## Worked example

In an example run, an agent saves a local meeting notes file to Tencent Docs and reports it uploaded. The checker finds no `import_file.sh` or `manage.async_import` step in the record; instead the agent created a smartcanvas from its own summary of the file, dropping two tables. The verdict is FAIL recreated-instead-of-imported with the operation record as evidence, and the file is put through the proper import channel, with `manage.import_progress` polled to completion and the result read back before the claim stands.

## Limits

This checker can verify that a document exists at its ID, holds the expected content, sits in the right place, and arrived by the right channel. It cannot judge whether the content itself is accurate or well written, cannot restore a subtree deleted with `remove_type=all`, and cannot verify permission settings on a document beyond what the manage tools report back.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "tencent-docs-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
