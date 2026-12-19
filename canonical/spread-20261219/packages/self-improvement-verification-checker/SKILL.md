---
name: self-improvement-verification-checker
description: Use when an agent has run Self Improving Agent (self-improvement by mike5230odense) and its output is about to be trusted: verifies that learnings, errors, and feature requests were logged in the correct .learnings files with valid IDs and formats, that recurring patterns were linked and counted, and that promotions into CLAUDE.md, AGENTS.md, SOUL.md, or TOOLS.md meet the stated thresholds. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside self-improvement; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: self-improvement
  subject-publisher: mike5230odense
  subject-version: 1.0.0
---

# Self Improving Agent Verification Checker

Self Improving Agent captures learnings, errors, and corrections into three log files under `.learnings/`: `LEARNINGS.md` for corrections, knowledge gaps, and best practices, `ERRORS.md` for command and API failures, and `FEATURE_REQUESTS.md` for missing capabilities. Entries follow fixed formats with IDs of the form `LRN-YYYYMMDD-XXX`, `ERR-YYYYMMDD-XXX`, and `FEAT-YYYYMMDD-XXX`, carry priority, status, and area fields, link recurring items with See Also, and get promoted into project memory files such as `CLAUDE.md`, `AGENTS.md`, `SOUL.md`, and `TOOLS.md` when they prove broadly applicable. A learning system that logs carelessly teaches the next session the wrong lessons, so this checker audits the logs themselves.

## What the subject claims

- Routing is fixed by its Quick Reference: command failures go to `.learnings/ERRORS.md`, user corrections to `.learnings/LEARNINGS.md` with category `correction`, missing features to `.learnings/FEATURE_REQUESTS.md`, and outdated knowledge to `LEARNINGS.md` with category `knowledge_gap`.
- Every entry carries an ID in the format `TYPE-YYYYMMDD-XXX`, a Logged timestamp, Priority, Status, and Area, with learning entries adding Summary, Details, Suggested Action, and Metadata including Source and Related Files.
- Recurring items are linked, not duplicated: "Similar to existing entry" means add `**See Also**` and consider a priority bump, and the Simplify and Harden feed dedupes on a stable `Pattern-Key` with `Recurrence-Count`, `First-Seen`, and `Last-Seen`.
- Promotion from that feed requires all three conditions: `Recurrence-Count >= 3`, seen across at least 2 distinct tasks, and occurred within a 30-day window, with promoted rules written as short prevention rules rather than incident write-ups.
- Resolved entries change Status from `pending` to `resolved` and gain a Resolution block with the resolved date and commit or PR reference; promoted entries record `**Promoted**: CLAUDE.md` or the relevant target.

## Failure modes this checker watches

**Learning never logged, or logged in the wrong file.** A user correction lands in `ERRORS.md`, or a session ends with nothing logged at all despite a visible failure. Because later sessions review `.learnings/` before major tasks, a missing or misfiled entry means the same mistake is made again with full confidence that the system would have caught it.

**Malformed entries that break the tooling.** Entries missing the ID, the Status field, or the exact `**Status**: pending` spelling defeat the subject's own review commands, such as `grep -h "Status\*\*: pending" .learnings/*.md | wc -l`. The log looks full while the periodic review silently counts nothing.

**Duplicates instead of links.** The same issue logged three times as three fresh entries, with no See Also links and no priority bump, hides recurrence, the single most valuable signal in the system. It also blocks the Simplify and Harden promotion rule, which counts recurrences on one entry, not across scattered copies.

**Promotion below threshold or into the wrong target.** A one-off learning promoted into `CLAUDE.md` as a standing rule, or a behavioral pattern filed into `TOOLS.md` instead of `SOUL.md`, pollutes project memory. The subject's routing table is specific: behavioral patterns to `SOUL.md`, workflow improvements to `AGENTS.md`, tool gotchas to `TOOLS.md`, project facts to `CLAUDE.md`.

**Promoted text that is an incident story, not a rule.** The subject requires promoted rules to be short prevention rules. A pasted incident narrative in `AGENTS.md` gives the next session a story to skim past instead of an instruction to follow, and bloats every session's injected context.

**Status drift.** Entries marked resolved with no Resolution block, or left `pending` after the fix shipped and the entry was even promoted. Review counts and escalation decisions are computed from these fields, so drift turns the review process into fiction.

## Procedure

1. List `.learnings/` and confirm all three files exist with their headers. Sample recent entries from each and check them field by field against the subject's formats: ID pattern, Logged, Priority, Status, Area, and the required sections for that entry type.
2. Reconstruct the session's loggable events from the transcript (failures, corrections, feature requests, knowledge gaps) and confirm each one has an entry in the correct file with the correct category. Name any event with no entry.
3. Search for duplicates: grep key terms and any `Pattern-Key` values across `.learnings/`, and confirm similar entries are linked with See Also and share one recurrence count rather than standing as independent copies.
4. Audit every promotion in the period: find the rule in its target file, then check the source entry for Status `promoted`, the `**Promoted**` target note, and, for Simplify and Harden items, `Recurrence-Count >= 3` across at least 2 tasks within 30 days.
5. Check the promoted text itself: it should read as a short prevention rule in the right section of the right file, matching the routing table (behavioral to `SOUL.md`, workflow to `AGENTS.md`, tool gotchas to `TOOLS.md`).
6. Run the subject's own status checks (`grep` counts of pending and high priority items) and confirm the numbers the agent reported match the files.

## Verdict form

`SELF-IMPROVEMENT-VERIFY: PASS` or `SELF-IMPROVEMENT-VERIFY: FAIL <mode> <evidence>` with fields: entries sampled and format faults, loggable events missing entries, duplicates unlinked, promotions audited and threshold results, pending counts recomputed.

## Worked example

In an example run, an agent reports it logged a recurring dead code pattern and promoted the fix to `AGENTS.md`. The checker finds three separate `LRN` entries for the same pattern, none carrying a `Pattern-Key` or See Also link, each with `Recurrence-Count: 1`. The promotion therefore never met the threshold of 3 on one entry across 2 tasks, and the `AGENTS.md` text is a two paragraph incident story. The verdict is FAIL promotion-below-threshold with the three entry IDs as evidence, and the entries are merged under one Pattern-Key before any promotion stands.

## Limits

This checker can verify that entries exist, are well formed, linked, and promoted by the rules. It cannot verify that a learning's content is true, that a Suggested Action actually fixes the underlying problem, or that a future session will read and apply a promoted rule. It also cannot recover learnings from sessions where nothing was written down at all, beyond naming the gap from the transcript.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "self-improvement-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
