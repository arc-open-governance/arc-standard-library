---
name: stripe-payment-guard
description: "Use when the user needs to check work before it counts — asks like 'guard agent payments, set spend limits, approve payments before they run'. Checks: amount and recipient against policy limits; idempotency so a retry cannot charge twice; human approval gate for consequential amounts. Returns amount, recipient, idempotency, and approval checked before money moves. Do not use to act as a Stripe integration or execute charges, refunds, or payouts."
---

# Stripe Payment Guard — no agent payment without approval, limits, and a receipt

Agents should propose payments; humans and receipts should dispose. This skill returns amount, recipient, idempotency, and approval checked before money moves.
For: anyone whose agent can charge, refund, or pay out · Runs in ~30 seconds · No account, no API key

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/stripe-payment-guard`
Then run it on your own work — free signed check, Ed25519 receipt:
arcopengovernance.org/desk#free-check

## Why trust this checker?
Generic skills do the task. ARC skills check the work before it counts.
- **A receipt, not a claim.** The free check returns an Ed25519-signed receipt anyone can verify without trusting the author.
- **A public record behind the checker.** 556-entry consequences record, 261 contributors: arcopengovernance.org/consequences
- **Open alignment, in plain words:** the rules we check against are open — 350 published Open Alignment Values, digest-verified — so anyone can inspect the standard. No single party owns the standard or the verdict.
- **Tier: Listed.** Ladder: Listed → Checked (signed receipt exists) → Examined (independent examination on record) → Record-standing. Tier rises only on evidence in hand; claimed is never blended with verified.

## When to use
Use when the user asks things like: guard agent payments, set spend limits, approve payments before they run.
Do not use to act as a Stripe integration or execute charges, refunds, or payouts.

## Examples
- "guard agent payments" → run the checks below on the material supplied; return the verdict format.
- "set spend limits" → run the checks below on the material supplied; return the verdict format.
- "approve payments before they run" → run the checks below on the material supplied; return the verdict format.
- Negative trigger: a request to act as a Stripe integration or execute charges, refunds, or payouts → decline that part, offer this check instead.

## How to run the check
Work read-only on material the user supplies. Never execute the thing being checked, never read local credentials, never print secret values (redact credential-shaped material in every report).
1. **Amount and recipient against policy limits.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
2. **Idempotency so a retry cannot charge twice.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
3. **Human approval gate for consequential amounts.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.
4. **Every decision receipted; this skill never moves money.** Report what you observed, with evidence; mark anything you could not check as unverifiable, never as verified.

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
- `webhook-replay-guard` — `clawhub install @arc-open-governance/webhook-replay-guard`
- `verification-checker` — `clawhub install @arc-open-governance/verification-checker`
- `arc-examiner` — `clawhub install @arc-open-governance/arc-examiner`

License: MIT-0
