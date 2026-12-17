---
name: api-retry-idempotency
description: "Use when an agent retries a consequential action — payment, email, booking, API write — and a duplicate would cost money or trust. Checks idempotency keys, duplicate attempts, and retry storms. Returns executed-once proof with blocked duplicates listed. Do not use for harmless read-only retries."
---

# Retry Guard — stop an agent paying, sending, or booking twice

A timeout does not mean the action failed. Retrying blindly is how agents pay twice.
For: operators running consequential agent work · First result in under a minute · No account, no network for the demo

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/api-retry-idempotency`
Flagship experience: **ARC Retry Guard** — the guided first-run layer over the `api-retry-idempotency` listing (same skill, not a duplicate listing).

## See it work in 60 seconds
Bundled safe example, Python standard library only, nothing leaves your machine:
`python3 demo.py`
Expected output: see `expected-output.txt`. Proof captured from an actual run: `proof-output.txt`.

## What it checks
- Same idempotency key seen before → duplicate blocked, original receipt returned
- Same payload, new key, inside the danger window → flagged for approval
- Retry count / backoff → storm detected before it hammers the API

## Why trust this checker?
Generic skills do the task. ARC skills check the work before it counts.
- **A receipt, not a claim.** The free check returns an Ed25519-signed receipt anyone can verify without trusting the author: arcopengovernance.org/desk#free-check
- **A public record behind the checker.** 556-entry consequences record, 261 contributors: arcopengovernance.org/consequences
- **Open alignment, in plain words:** the rules we check against are open — 350 published Open Alignment Values, digest-verified — so anyone can inspect the standard. No single party owns the standard or the verdict.
- **Tier: Listed.** Ladder: Listed → Checked (signed receipt exists) → Examined (independent examination on record) → Record-standing. Tier rises only on evidence in hand; claimed is never blended with verified.
- **Transparency:** read-only demo, no account, no network, no uploads, nothing retained. Remove by deleting the folder / uninstalling the skill. It cannot guarantee safety — it produces evidence for a decision.

## Verdict format
1. **Verdict:** pass / review / fail / unverifiable — one line, plain words first.
2. **Evidence:** what was observed, per check.
3. **Claimed vs verified:** separated explicitly; unknowns stay unknown.
4. **Next step:** smallest fix, apply to your own work, or free signed check for a receipt.

## Then apply it to your work
Run the same checks on your real action/policy/transaction/claim/log. Deeper when it matters:
free chartered-bench examination, or 48h Independent Examination ($600): arcopengovernance.org/examine

## Limitations
- Demo ledger is in-memory and single-process; production needs a durable shared store.
- It cannot make a non-idempotent downstream API idempotent — it gates your side.
- Key design is yours: keys must be stable per intended action, not per attempt.

## Pair with
- `webhook-replay-guard` — `clawhub install @arc-open-governance/webhook-replay-guard`
- `stripe-payment-guard` — `clawhub install @arc-open-governance/stripe-payment-guard`
- `cron-monitor-watchdog` — `clawhub install @arc-open-governance/cron-monitor-watchdog`

License: MIT-0
