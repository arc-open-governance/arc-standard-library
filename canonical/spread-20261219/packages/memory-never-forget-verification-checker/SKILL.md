---
name: memory-never-forget-verification-checker
description: Use when an agent has run Memory Never Forget (memory-never-forget by jujitao) and its output is about to be trusted: verifies that memories were classified into the right layer and type, that only the Dream Deep phase wrote to MEMORY.md, that the MEMORY.md index matches the classified files, and that excluded material stayed out. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside memory-never-forget; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: memory-never-forget
  subject-publisher: jujitao
  subject-version: 4.1.3
---

# Memory Never Forget Verification Checker

Memory Never Forget is a layered memory system for OpenClaw. Active Memory recalls relevant memories read-only before every reply through the `before_prompt_build` hook; the Dream mechanism (memory-core) runs on a daily 12:30 cron through Light, REM, and Deep phases, with Deep the only phase that writes durable entries to `MEMORY.md`; and a user-defined Refinement cron at 13:00 classifies new memories into four types (user, feedback, project, reference) and writes verification reports to `memory/dreaming/verify/`. Around that sit three layers with separate jobs: `todos.md` for execution, `knowledge/` for strategy, and `memory/` for classified memory. A memory system that files the wrong thing in the wrong layer, or promotes what should decay, quietly rewrites what the agent believes. This checker audits the files and the division of labor before the memory is trusted.

## What the subject claims

- Active Memory is read-only: it spawns a sub-agent with only `memory_search` and `memory_get`, writes no files, and caches recall for 15 seconds (`cacheTtlMs`).
- In Dream, "deep is the only stage that writes durable entries to MEMORY.md", while Light and REM write prose and reflections to `DREAMS.md` only.
- Deep phase promotion is governed by parameters including `minScore` 0.500, `minRecallCount` 3, `minUniqueQueries` 3, `recencyHalfLifeDays` 14, and `maxAgeDays` 30.
- The files `memory/dreaming/deep/`, `memory/dreaming/light/`, and `memory/dreaming/rem/` dated files are never generated.
- `MEMORY.md` is the long-term index only, never content: each line is a title, a path, and a one-line description under 150 chars.
- Refinement verification reports are text only: their "supplementary promotion suggestions" never write to `MEMORY.md` automatically, and manual promotion is required.
- Code patterns, git history, debugging solutions, and anything already documented elsewhere are not saved; ephemeral task state goes to `todos.md`.

## Failure modes this checker watches

**Wrong writer to MEMORY.md.** An agent session, a Light or REM phase, or a Refinement suggestion writes directly into `MEMORY.md`, bypassing the Deep phase scoring that decides what earns permanence. Unscored material gains long-term standing it never qualified for.

**Index and content fused.** `MEMORY.md` grows full memory content instead of one-line index entries, or index lines point at files that do not exist. Retrieval then returns stale summaries as if they were the memories themselves.

**Layer confusion.** Execution state (blockers, today's tasks) is filed as classified memory, project strategy lands in `memory/project/` instead of `knowledge/project-tracker.md`, or decision reasoning is dumped into `todos.md` and lost. Each layer's question gets answered from the wrong store.

**Excluded material saved.** Code patterns, file paths derivable from the codebase, git history, or raw conversation content are written into classified files, contrary to the save rules. The memory fills with bulk that crowds out the preferences and decisions it exists to hold.

**Promotion below threshold.** A memory with fewer than 3 recalls or a score under 0.500 appears in `MEMORY.md` as a durable entry, or a memory older than `maxAgeDays` is promoted without decay review. The promotion parameters exist on paper only.

**Fabricated structure.** Dated files appear under `memory/dreaming/deep/` or the sibling phase directories the document says are never generated, evidence that an agent invented Dream outputs instead of reading the real ones in `DREAMS.md` and `memory/.dreams/`.

**Recall presented as certainty.** Active Memory prepends searched summaries of at most 220 characters into the prompt, and the agent then states the recalled content as settled fact without opening the underlying classified file. A truncated summary can drop exactly the qualifier that mattered, and the user hears a confidence the memory never carried.

## Procedure

1. List what changed in `MEMORY.md` since the last check and confirm each new entry is an index line (title, path, description under 150 chars) whose path resolves to an existing classified file with proper frontmatter (name, description, type, created).
2. Confirm each classified file's type matches its directory: user material in `memory/user/`, feedback in `memory/feedback/`, project reasoning in `memory/project/`, external resources in `memory/reference/`. A mismatch is a fail.
3. Check for the never-generated paths: any dated file under `memory/dreaming/deep/`, `memory/dreaming/light/`, or `memory/dreaming/rem/` is a fail on its face.
4. Read the latest Refinement report in `memory/dreaming/verify/` and confirm none of its supplementary promotion suggestions entered `MEMORY.md` without a separate Deep phase promotion or an explicit manual act.
5. For recently promoted entries, compare against the Deep phase signals in `memory/.dreams/phase-signals.json` where available: recall count, unique queries, and score should meet the configured thresholds (`minScore` 0.500, `minRecallCount` 3, `minUniqueQueries` 3).
6. Scan new classified files for excluded material: code blocks copied from the codebase, git log output, raw conversation transcripts. Any of these is a fail.
7. Verify layer placement for project state: current blockers and progress belong in `knowledge/project-tracker.md` and today's tasks in `todos.md`; finding live execution state filed as long-term memory is a fail.
8. Spot check drift: pick two memories that cite a file, function, or date and confirm the cited thing still exists and relative dates were converted to absolute dates.
9. When the agent relies on a recalled memory in its answer, confirm the full classified file behind the summary was opened with `memory_get` and that the answer matches the file, not only the 220 character summary.
10. Check the Refinement reports for unresolved conflicts flagged between Dream output and classified files. A conflict reported in `memory/dreaming/verify/` and never acted on means the memory still holds both versions.

## Verdict form

`MEMORY-NEVER-FORGET-VERIFY: PASS` or `MEMORY-NEVER-FORGET-VERIFY: FAIL <mode> <evidence>` where mode is one of wrong-writer, index-fusion, layer-confusion, excluded-material, below-threshold, fabricated-structure, and evidence names the file, entry, and rule checked.

## Worked example

An example run: after a project decision, the agent reports the decision is saved to long-term memory. The checker finds the reasoning written into `todos.md`, a full three-paragraph copy of it pasted into `MEMORY.md` itself, and no file in `memory/project/`. The verdict is `MEMORY-NEVER-FORGET-VERIFY: FAIL index-fusion MEMORY.md holds full content instead of an index line, and FAIL layer-confusion decision reasoning filed in todos.md with no classified project file`. The memory is refiled properly before the next session relies on it.

## Limits

This checker can verify placement, format, thresholds, and the division of labor among Active Memory, Dream, and Refinement. It cannot verify that a memory is true: a correctly filed, correctly promoted memory can still record something that never happened, and only comparison against outside records catches that. It also cannot measure recall quality in conversation, only the state of the files recall draws from. It cannot measure whether the right memories surface for a given conversation, since recall quality depends on the query Active Memory builds from the live message, which this checker can only sample, not exhaustively test.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "memory-never-forget-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
