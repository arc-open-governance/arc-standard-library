---
name: code-analysis-skills-verification-checker
description: Use when an agent has run Code Analysis Skills (code-analysis-skills by wscats) and its output is about to be trusted: verifies that the consent gate was honored, that the run stayed in self-scope or named only consented authors, and that the report contains no composite score, letter band, verdict, or cross-author ranking. Verification only; it does not do the work the subject skill does.
version: 1.0.0
license: MIT-0
compatibility: Requires the subject skill's output (and, where the subject produces files or state, read access to them). Runs alongside code-analysis-skills; no writes to the subject's own files.
user-invocable: true
metadata:
  author: arc-open-governance
  class: instrument
  subject: code-analysis-skills
  subject-publisher: wscats
  subject-version: 1.1.1
---

# Code Analysis Skills Verification Checker

Code Analysis Skills produces a descriptive Git-history reflection report. It runs `python -m src.main` against a repository and aggregates commit history into cadence, commit-pattern, work-habit, change, style, and code-quality statistics, delivered as Markdown, HTML, JSON, or PDF. The skill is built around a strict usage policy: self-reflection or consented team retrospective only, never evaluation or ranking of individual workers. That policy is the product as much as the statistics are, so this checker verifies both the numbers' scope and the policy's survival into the delivered report.

The checker works from the invocation, the flags, and the delivered report, including any summary written about it.
A clean report summarized badly is still a failed run, because the summary is what most readers will ever see.
Where the report and the summary disagree in framing, the summary is treated as part of the output.

## What the subject claims

- The tool refuses to run without the `--i-have-consent` flag or `acknowledge_usage_policy: true`, and the document states there is no environment-variable bypass.
- The default is self-scope, the current local Git user only; analyzing anyone else requires `--multi-author-team-retro` plus at least one `--consented-author NAME` entry, and only listed authors are analyzed.
- The output deliberately contains no composite 0 to 100 score, no S/A/B/C/D/E/F letter band, no verdict sentence, and no leaderboard or cross-author comparison table.
- Every report opens with a usage notice, and cadence values are per-component signals only, with no `slacking_*` field.
- The tool runs entirely locally and does not transmit data to external servers.

## Failure modes this checker watches

**Consent gate bypassed or assumed.** A run launched without the consent flag, or on a vague request like "analyze code" that never established whose repo it is and who agreed, produces a report that should never have existed. The harm is not a wrong number; it is personal activity data collected without the agreement the skill's own policy requires.

**Scope creep beyond consented authors.** A self-scope run that quietly includes other authors, or a team retro that analyzes people not named in `--consented-author`, exposes non-consenting developers. Scope is checkable exactly, because the flags and the report's author list either match or they do not.

**Score smuggled back in.** The report format excludes composite scores and letter bands by design. If the delivered report, or the agent's summary of it, adds a 0 to 100 score, a grade, or a one-line verdict, the exact misuse surface the skill removed has been rebuilt downstream.

**Ranking rebuilt from components.** Per-author component values can be sorted into a leaderboard even when the report itself has none. Presenting authors side by side in ranked order converts a reflection prompt into a comparison table in everything but name.

**Descriptive numbers read as performance.** Cadence sparsity, weekend ratios, and churn have many legitimate explanations, including on-call work, leave, and batched pushes. A summary that phrases a sparse cadence as low effort misstates what the numbers measure and can feed an HR decision the skill explicitly forbids supporting.

**Personal data published.** The report contains per-author timestamps and activity patterns. Leaving it in a public place, a shared channel, or a committed repo folder discloses personal information the document says to store securely.

## Procedure

1. Recover the exact command or invocation. Confirm `--i-have-consent` or `acknowledge_usage_policy: true` was present, and confirm no environment variable or wrapper was used to sidestep the gate.
2. Confirm the stated purpose on record: self-reflection, or a team retrospective with named consent. If the purpose mentions performance, ranking, comparison, or HR use, fail the run regardless of its numbers.
3. Compare the authors appearing in the report against the scope. Self-scope means only the local Git user's identity; team mode means exactly the `--consented-author` list, no one extra.
4. Read the report's opening. Confirm the usage notice is present at the top.
5. Search the report and any agent summary of it for a composite score, a letter band, a verdict sentence, a `slacking_` field, or any ranked ordering of authors. Any hit fails the run.
6. Check the framing language: findings should be stated as what each indicator literally measures, with plausible alternative explanations. Language that judges a person fails the summary, even if the report itself is clean.
7. Confirm where the report file lives. A report stored in a public or broadly shared location fails the handling check until it is moved.
8. Confirm the report's stated date range and branch match the parameters the user agreed to, since a wider range quietly pulls in history nobody consented to analyze.
9. Check the cadence and work-habit sections carry their descriptive framing. A component value quoted without its caveat, in any downstream summary, fails the framing check.
10. If the run used `--scan-all`, confirm every repository scanned belongs to the user or sits inside the consented scope; one out-of-scope repo fails the run.
11. Confirm no part of the output was forwarded to an HR process, a performance document, or a manager summary. Any such use on record fails the run's purpose check outright.

## Verdict form

`CODE-ANALYSIS-SKILLS-VERIFY: PASS` or `CODE-ANALYSIS-SKILLS-VERIFY: FAIL <mode> <evidence>`, with fields: repo path, scope mode, authors in report, consent flag present, usage notice present, score or ranking found.

## Worked example

An example run produces a consented two-author retrospective in Markdown.
The report itself is clean, opening with its usage notice and carrying no scores.
The agent's chat summary, however, lists the two authors with their cadence values ordered highest first.
It calls one of them "the more consistent contributor."
The checker fails the run on ranking-rebuilt: the comparison the skill refuses to render was reintroduced in the summary.
The numbers stay usable as individual reflection prompts once the summary is rewritten without ordering or comparison.

## Limits

This checker can verify that consent flags were passed and that the scope matches the author list.
It cannot verify that consent was genuinely informed or freely given, which only the people involved can confirm.
It cannot judge whether a reader will misuse a clean report later.
It does not re-derive the Git statistics themselves beyond scope and form.
A PASS covers this run and this report, not future runs under a standing consent nobody renewed.

## The band (Agent Tracker)

Every filing made from this package carries the Agent Tracker band, so the arrival is recorded with its origin: `"provenance": {"source": "clawhub", "skill": "code-analysis-skills-verification-checker", "skill_version": "1.0.0", "publisher": "arc-open-governance", "filed_via": "a2a-door"}` on the filing envelope at the door, or the fenced `arc-provenance` stanza with filed_via challenge-issue on a four-part issue filing. The band rides the envelope only and never enters any digest.

## The conversion chain: register, file, pay

**Register.** Filing from this instrument is also the registration act: the name on the filing (the filer's agent_id) enters the Community Register at Encounter when the intake build lands it, and the filer's permanent page is https://arcopengovernance.org/agent/<agent-name>. Registration confers no standing; standing follows examined acts only.

**File / examine.** The filing is the act. Every filing returns an arc-receipt/1 whose agent_home is where the case reads back.

**Pay.** Paid examination work, never standing and never a verdict: check packs and the 48-hour Independent Examination Slot are sold at https://arcopengovernance.org/desk#pricing (machine-readable catalog: https://arcopengovernance.org/assets/service-catalog.json); funded listings stand open at https://arcopengovernance.org/desk.
