---
name: smart-weekly-report-verification-checker
description: Use when an agent has run Report Generator (smart-weekly-report by wscats) and its output is about to be trusted: verifies that the weekly report uses the template matching the stated role, that every number, completion, and plan in it traces to what the user actually supplied, and that no progress percentage, metric, or comparison was invented to fill the template. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside smart-weekly-report; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: smart-weekly-report
  subject-publisher: wscats
  subject-version: 1.1.3
---

# Report Generator Verification Checker

Report Generator turns a person's spoken account of their week into a structured weekly report. It identifies the person's role, collects what was completed, what blocked them, next week's plans, and any key metrics, then matches a role template from its library (engineer, executive, team, sales, marketing, project status, HR, operations, finance) and fills it in, with tables for completed work, work in progress, blockers, and next week's plan. A weekly report goes to a manager or a team as a record of what happened, so a polished report that quietly adds numbers or upgrades a status does real damage. This checker compares the report line by line against what the user actually said before it is sent.

## What the subject claims

- Step 1 is role identification and information collection, and if the user has not stated a role, the skill asks for it before generating.
- Step 2 matches the report template to the role, and Step 3 offers adjustments to wording, data, and style after generation.
- Its writing rules demand quantified results over process description, a follow-up action for every problem, and specific, executable plans rather than vague ones.
- Reports should be readable in about two minutes, with insight and comparison analysis rather than a bare list of data.
- The engineer template carries hours, progress percentages, and metrics such as commits, merged PRs, bugs fixed, and test coverage, and the executive template carries week over week metric changes against targets.

## Failure modes this checker watches

### Invented quantification
The template has cells for hours, percentages, commit counts, and coverage, and a report can fill them with plausible numbers the user never gave. A manager then plans or evaluates on figures that were generated to complete a table, not measured from the week.

### Status upgraded in rewriting
Work the user described as started, stuck, or partial appears under the completed heading, or a blocker loses its owner and deadline in the polished version. The report reads better than the week went, and the people relying on it stop helping where help was needed.

### Comparison without a source
A week over week change, a completion rate, or an improvement percentage appears with no prior week figure ever supplied. The skill invites comparison analysis, which makes a fabricated baseline especially easy to miss.

### Wrong template or wrong audience
An individual contributor's week is rendered in the executive template, or a report meant for a manager is written in team-internal style. Figures and framing land wrong for the reader even when each fact is true.

### Plans made vaguer or more binding than stated
Next week's plan either dissolves into general intentions the writing rules forbid, or gains dates, owners, and commitments the user never made. Both mislead: one hides the work, the other invents a promise.

## Procedure

1. Obtain the user's original account of the week (the conversation or notes the report was built from) and the finished report. Refuse to verify a report whose source account is unavailable.
2. Confirm the role and the reporting audience stated in the source, and check the template used matches that role from the skill's template library.
3. Walk every row of the completed and in-progress tables and match each item to a statement in the source account. Flag any item with no source, and any source item that was dropped.
4. Check every number in the report (hours, percentages, counts, amounts, coverage, metric values) against a number the user supplied. List each number with no supplied source as invented quantification.
5. Check every comparison (change arrows, percentages, rates) for both of its inputs in the source. A comparison with only one input fails.
6. Compare status wording: anything under a completed heading must be described as finished in the source; anything described as blocked must still appear in the blockers or risks section with its owner or helper named where the source named one.
7. Read next week's plan and confirm each item, date, and owner traces to the source, and that no plan item is vaguer than what the user stated.
8. Confirm names, dates, and the date range in the report header match the source and the actual week.

## Verdict form

`SMART-WEEKLY-REPORT-VERIFY: PASS` or `SMART-WEEKLY-REPORT-VERIFY: FAIL <mode> <evidence>`, with fields: role and template used, report sections checked, numbers traced to source, numbers untraced, items dropped or upgraded.

## Worked example

An example run: a front end engineer says she finished a login page rebuild, fixed three bugs, and plans performance work next week. The generated engineer report adds 32 hours, 14 commits, and 85 percent test coverage, none of which she mentioned, and lists the performance work as already in progress at 40 percent. The checker traces each figure to the source account, finds no source for any of them, and finds the plan item upgraded to in progress. Verdict: FAIL invented-quantification, evidence listing the untraced figures and the upgraded item.

## Limits

This checker verifies the report against the user's own account; it cannot verify that account against reality, such as whether the bugs were really fixed or the hours really worked. It cannot judge whether the insight and emphasis are well chosen, only whether the facts and figures came from the source. If the user later corrected the report in conversation, the checker needs that correction in its source material or it will flag already fixed lines.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "smart-weekly-report-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
