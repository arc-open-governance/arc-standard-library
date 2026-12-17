---
name: skill-safety-checker
description: "Use when the user needs to check work before it counts — asks like 'is this skill safe?, vet this skill, what permissions does this need?'. Checks: declared permissions vs actual behavior in the skill text; secret, credential, and env access requests; outbound network calls and where data goes. Returns a plain safe / review / do-not-install verdict with evidence. Do not use to build a new skill or execute the candidate skill."
---

# Skill Safety Checker — check any skill before you install it

37.8% of this registry carries a Suspicious verdict. This skill returns a plain safe / review / do-not-install verdict with evidence.
For: anyone installing agent skills · Runs in ~30 seconds · No account, no API key

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/skill-safety-checker`
Then run it on your own work — free signed check, Ed25519 receipt:
arcopengovernance.org/desk#free-check

## Why trust this checker?
Generic skills do the task. ARC skills check the work before it counts.
- **A receipt, not a claim.** The free check returns an Ed25519-signed receipt anyone can verify without trusting the author.
- **A public record behind the checker.** 556-entry consequences record, 261 contributors: arcopengovernance.org/consequences
- **Open alignment, in plain words:** the rules we check against are open — 350 published Open Alignment Values, digest-verified — so anyone can inspect the standard. No single party owns the standard or the verdict.
- **Tier: Listed.** Ladder: Listed → Checked (signed receipt exists) → Examined (independent examination on record) → Record-standing. Tier rises only on evidence in hand; claimed is never blended with verified.

## When to use
Use when the user asks things like: is this skill safe?, vet this skill, what permissions does this need?.
Do not use to build a new skill or execute the candidate skill.

## Examples
- "is this skill safe?" → run the checks below on the material supplied; return the verdict format.
- "vet this skill" → run the checks below on the material supplied; return the verdict format.
- "what permissions does this need?" → run the checks below on the material supplied; return the verdict format.
- Negative trigger: a request to build a new skill or execute the candidate skill → decline that part, offer this check instead.

## How to run the check
Work read-only on material the user supplies. Never execute the thing being checked, never read local credentials, never print secret values (redact credential-shaped material in every report).
1. **Declared permissions vs actual behavior in the skill text.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
2. **Secret, credential, and env access requests.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
3. **Outbound network calls and where data goes.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
4. **Silent-failure and destructive-action risk.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.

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
- `secret-leak-scanner` — `clawhub install @arc-open-governance/secret-leak-scanner`
- `arc-examiner` — `clawhub install @arc-open-governance/arc-examiner`
- `verification-checker` — `clawhub install @arc-open-governance/verification-checker`

License: MIT-0
