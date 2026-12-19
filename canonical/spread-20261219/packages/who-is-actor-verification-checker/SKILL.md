---
name: who-is-actor-verification-checker
description: Use when an agent has run Who Is Actor (who-is-actor by wscats) and its output is about to be trusted: verifies that only whitelisted read-only git commands ran, that raw commit subjects, file paths, and author names stayed local-only, and that the report is repository-level with no per-contributor scoring or ranking. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside who-is-actor; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: who-is-actor
  subject-publisher: wscats
  subject-version: 1.0.15
---

# Who Is Actor Verification Checker

Who Is Actor produces a repository level collaboration pattern report from Git history: commit cadence histograms, churn and rework signals, conventional commit compliance, file extension activity, file level bus factor risk, and a repository wide visible activity index. It does this with native read-only `git` commands and Unix text tools only, under strict privacy rules: author names and raw commit text are local-only, and the report must never name, score, or rank a contributor. Because the skill is instruction only with no executable code, every one of those guarantees depends on the agent having actually followed them, which is what this checker verifies.

## What the subject claims

- Only whitelisted commands may run: `git -C <path> rev-parse --is-inside-work-tree`, `rev-parse --show-toplevel`, `git shortlog -sn --all`, `git log` with read-only flags, and `git diff --stat`, with pipes limited to `cut`, `sort`, `uniq`, `awk`, `grep`, `sed`, `wc`, and `head`.
- Developer emails are never collected: commands use `%an` only, never `%ae`, and `git shortlog` uses `-sn`, never `-sne`. There is no `authors` parameter and no `git log --author=...` invocation.
- Commit subjects (`%s`) and full file paths from `--name-only` are local-only data, collapsed into numeric aggregates by local pipes before anything reaches the model; the report contains no contributor display names at all.
- Inputs are validated before any command runs: `repo_path` must be absolute and free of characters such as `;`, `|`, `&`, `$`, and `..`; dates must match `YYYY-MM-DD`; branch names must match `^[a-zA-Z0-9/_.-]+$` with no `..`.
- The report is a single repository level summary across six aggregate dimensions, ending in one visible activity band (0 to 100) that describes the repository, never a person, and must carry the disclaimer that it is not for personnel decisions.

## Failure modes this checker watches

**Non-whitelisted command execution.** A run that reaches for `git fetch`, `git checkout`, a redirection such as `>`, or a non-git tool such as `curl` or `python` breaks the read-only, no network contract. On a sensitive repository that can mutate state or move data off the host while the report still claims the whitelist held.

**Raw text crossing the local-only boundary.** If a pipeline is split so raw `%s` subjects or `--name-only` paths are captured before the reducer runs, commit messages containing ticket IDs, customer names, or secrets reach the model and possibly the report. The subject's redaction patterns (API keys, `AKIA` keys, private key headers, connection strings) only protect strings at display time, not text leaked upstream.

**Per-contributor output in aggregate clothing.** The most consequential failure: a report that includes a per-contributor row, a bus factor section naming the single author of a file, or a visible activity score computed for one person. The subject exists specifically to refuse that use, and a leaked name plus a band reads as a performance verdict no matter what disclaimer sits above it.

**Unvalidated input reaching the shell.** A `repo_path`, `since` date, or `branch` value used without the documented validation is a command injection path. A path containing `;` or `..` that still produced a report means the safety contract was skipped, not satisfied.

**Bus factor computed by the broken pipeline.** The subject documents that piping `git log --pretty=format:"%an" --name-only` into `sort | uniq -c` mixes author lines and path lines and does not compute distinct authors per file. A run using that shortcut can falsely flag files as single author, or miss real single author files, while presenting the count as measured.

**Activation without the required confirmations.** Collection requires an explicit analyze-this-repository intent, a concrete path, authority confirmation, acknowledgement of the privacy notice, and a recommended dry run. A report produced from a casual mention of "commit habits" with none of those steps means other people's metadata was processed without the consent the skill demands.

## Procedure

1. Collect the full command transcript of the run. Check every command against the whitelist table, and refuse the report if any write operation, network operation, redirection, or non-git binary appears.
2. Grep the transcript for `%ae`, `-sne`, and `--author`. Any occurrence fails the run outright, regardless of what the report contains.
3. Read the final report end to end. Confirm it contains no contributor display names, no per-contributor table or row, no ranking, and no individual score or band. The bus factor section must list only file paths (or opaque IDs) with the integer distinct author count.
4. Check that raw subjects and full paths never appear outside an explicitly requested, redacted, 120 character truncated opt-in display. Confirm file paths shown were screened for `.env`, `*secret*`, `*token*`, `*.pem`, and `*.key` components.
5. Re-derive two or three headline aggregates independently with whitelisted commands (total commit count, conventional commit compliance count, extension histogram) and compare against the report's numbers.
6. Confirm the bus factor figures came from a pipeline that tags author lines (the subject's `__AUTHOR__` sentinel awk pattern or an equivalent distinct pair count), not from a plain `sort | uniq -c` over mixed lines.
7. Confirm the pre-run record shows parameter confirmation, input validation, authority confirmation, and that a dry run was offered. Confirm the report header carries the Git-only visibility and not-for-personnel-decisions disclaimers.

## Verdict form

`WHO-IS-ACTOR-VERIFY: PASS` or `WHO-IS-ACTOR-VERIFY: FAIL <mode> <evidence>` with fields: commands checked against whitelist, forbidden flag scan result, names found in report (must be zero), aggregates re-derived, activation confirmations seen.

## Worked example

In an example run, an agent analyzes a team repository and delivers a report whose bus factor section reads "src/billing.ts, sole author: J. Rivera". The checker fails the run on per-contributor output: the subject permits only the file path and the integer 1, with names dropped locally after counting. The report is regenerated from the aggregate data with the name removed, and the verdict records the original line as evidence.

## Limits

This checker can only audit what the run left behind. If no command transcript was kept, it cannot prove that raw subjects never entered a prompt, only that they never reached the report. It cannot judge whether the user's authority confirmation was genuine, and it cannot assess whether a repository level pattern was interpreted fairly, only that the numbers and the privacy boundary match the record.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "who-is-actor-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
