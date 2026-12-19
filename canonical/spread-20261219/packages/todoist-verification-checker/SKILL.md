---
name: todoist-verification-checker
description: Use when an agent has run Todoist (todoist by mjrussell) and its output is about to be trusted: verifies that adds, completions, moves, and deletions hit the intended task ID, project, due date, and priority, and that a reported task list matches a fresh read from the Todoist CLI rather than the command's own echo. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside todoist; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: todoist
  subject-publisher: mjrussell
  subject-version: 0.2.1
---

# Todoist Verification Checker

Todoist, in this skill, is task management from the terminal through the `todoist` CLI, built on the official TypeScript SDK and authenticated with `TODOIST_API_TOKEN` or `todoist auth`. Its commands list today's tasks (`todoist today`), add tasks with natural language due dates (`todoist add "Meeting" --due "tomorrow 10am"`), and complete, reopen, update, move, and delete tasks by ID, with projects, labels, filters, and comments alongside. A task manager is a promise system: a task completed against the wrong ID, added to the wrong project, or given a due date the parser read differently than the user meant becomes a missed commitment that nobody notices until it is late. This checker re-reads the live task state before any reported change counts.

## What the subject claims

- Setup requires `todoist-ts-cli` version 0.2.0 or later for the `--top` and `--order` options, installed with `npm install -g todoist-ts-cli@^0.2.0`.
- `todoist tasks` lists today plus overdue, `todoist tasks --all` lists all tasks, and `-p "Work"` and `-f "p1"` scope by project and filter.
- "Priority 1 is highest, 4 is lowest," the reverse of the numbering many people assume.
- Due dates support natural language such as "tomorrow", "next monday", and "jan 15".
- `--order <n>` is 1-based, and `--order top` inserts a task at the top of its project or section.
- The documented flow for completing a named task is `todoist search "grocery"` to find the task ID, then `todoist done <id>`.

## Failure modes this checker watches

### Wrong task ID acted on
A search returns several similar tasks and `done`, `delete`, or `move` runs against the wrong one, completing or deleting a task the user still needs. IDs are opaque numbers in a listing, so the error is invisible in the command itself and only shows in a re-read.

### Due date parsed differently than meant
Natural language dates are convenient and ambiguous: "sunday" can land on the wrong week, and a time can attach to the wrong day. The task exists and looks fine in a list, while the reminder fires late or early.

### Priority inverted
An agent or user reads priority 4 as urgent when the skill states priority 1 is highest. A genuinely urgent task filed at p4 sits at the bottom of every filtered view while low stakes work carries the p1 flag.

### Project or label drift
A task is added without the intended `--project` or label and lands in the inbox, or a `move` sends it to a similarly named project. Project views then understate the real workload, and the task is effectively lost while technically present.

### Completion reported, state unchanged
A command fails, targets a completed task, or is never actually run, yet the user is told the item is done. Without a fresh list read, the report is the command's intention, not Todoist's state.

## Procedure

1. Record each command run, with the task IDs, project names, due strings, priorities, and labels involved. Refuse to verify changes whose commands are unknown.
2. For every ID acted on, run `todoist view <id>` before trusting the change and confirm its content matches the task the user named; where the flow began with `todoist search`, compare the chosen ID against all search results.
3. After each change, re-read state: `todoist tasks --all` or the relevant project list (`todoist tasks -p "Work"`), and confirm the task's presence or absence, project, labels, and position match the report.
4. For added tasks, compare the stored due date and time from `todoist view <id>` against the date the user meant, resolving natural language against the date the command ran.
5. Check every priority value against the skill's scale (1 highest, 4 lowest) and flag any task whose flag contradicts the urgency in the user's wording.
6. For completions, confirm the task no longer appears in the open list; for `reopen`, confirm it does. For deletions, confirm the ID is gone and that no same named task was removed instead.
7. Use `todoist tasks --json` where a precise comparison is needed, and keep the JSON as the evidence the verdict rests on.

## Verdict form

`TODOIST-VERIFY: PASS` or `TODOIST-VERIFY: FAIL <mode> <evidence>`, with fields: commands checked, task IDs verified, tasks re-read after change, date or priority mismatches found.

## Worked example

An example run: a user says "mark the grocery task as done," and the agent searches, finds two matches, and completes the first. The checker runs `todoist view` on both IDs and finds the completed one is an old "grocery list for the office party" while "buy groceries" for this week is still open. Verdict: FAIL wrong-task-id, evidence naming both task IDs and their contents, with the still open task identified for the user.

## Limits

This checker verifies Todoist's stored state against the commands and the user's wording; it cannot judge whether a task should exist, whether its due date is wise, or whether work marked done was actually done in the world. If two tasks are genuinely identical in content, no re-read can tell which one the user meant, and the checker says so rather than guessing. It sees only the account the CLI token reaches.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "todoist-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
