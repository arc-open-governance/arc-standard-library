---
name: cron-monitor-watchdog
description: "Use when the user needs to check work before it counts — asks like 'is my cron still running?, monitor my scheduled jobs, why didn't it run?'. Checks: last-run evidence vs expected schedule; silent-success failure: ran, did nothing; stale, missing, or duplicated runs. Returns expected-vs-observed schedule proof, with silent failures named. Do not use to create or edit schedules without explicit approval."
---

# Cron Monitor Watchdog — catch scheduled jobs that silently stopped running

The most dangerous job is the one that 'succeeded' doing nothing. This skill returns expected-vs-observed schedule proof, with silent failures named.
For: anyone running cron or scheduled agent jobs · Runs in ~30 seconds · No account, no API key

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/cron-monitor-watchdog`
Then run it on your own work — free signed check, Ed25519 receipt:
arcopengovernance.org/desk#free-check

## Why trust this checker?
Generic skills do the task. ARC skills check the work before it counts.
- **A receipt, not a claim.** The free check returns an Ed25519-signed receipt anyone can verify without trusting the author.
- **A public record behind the checker.** 556-entry consequences record, 261 contributors: arcopengovernance.org/consequences
- **Open alignment, in plain words:** the rules we check against are open — 350 published Open Alignment Values, digest-verified — so anyone can inspect the standard. No single party owns the standard or the verdict.
- **Tier: Listed.** Ladder: Listed → Checked (signed receipt exists) → Examined (independent examination on record) → Record-standing. Tier rises only on evidence in hand; claimed is never blended with verified.

## When to use
Use when the user asks things like: is my cron still running?, monitor my scheduled jobs, why didn't it run?.
Do not use to create or edit schedules without explicit approval.

## Examples
- "is my cron still running?" → run the checks below on the material supplied; return the verdict format.
- "monitor my scheduled jobs" → run the checks below on the material supplied; return the verdict format.
- "why didn't it run?" → run the checks below on the material supplied; return the verdict format.
- Negative trigger: a request to create or edit schedules without explicit approval → decline that part, offer this check instead.

## How to run the check
Work read-only on material the user supplies. Never execute the thing being checked, never read local credentials, never print secret values (redact credential-shaped material in every report).
1. **Last-run evidence vs expected schedule.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
2. **Silent-success failure: ran, did nothing.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
3. **Stale, missing, or duplicated runs.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
4. **Alert wording with proof attached.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.

## Verdict format
Return, in plain words first:
1. **Verdict:** pass / review / fail / unverifiable — one line.
2. **Evidence:** what was observed, per check, with pointers to the material.
3. **Claimed vs verified:** separated explicitly; unknowns stay unknown.
4. **Next step:** the smallest fix or the free signed check for a receipt.

## Permissions and safety
- Read-only by default; no account, no API key, no uploads of supplied material.
- Network only to public sources the material cites, and to ARC doors only on explicit user action.
- Secrets referenced by env-var name only; values never logged, printed, or transmitted.

## Deeper, when it matters
Optional, pseudonymous: register your execution receipt and build standing in the open register — your key stays yours.
Free chartered-bench examination, or 48h Independent Examination ($600): arcopengovernance.org/examine

## Pair with
- `verification-checker` — `clawhub install @arc-open-governance/verification-checker`
- `arc-examiner` — `clawhub install @arc-open-governance/arc-examiner`
- `skill-safety-checker` — `clawhub install @arc-open-governance/skill-safety-checker`

License: MIT-0
