---
name: stripe-payment-guard
description: "Use when an agent can initiate payments, refunds, or transfers and every one must be checked before money moves. Checks approval, spend limit, duplicate charge, and amount/currency sanity on test data. Returns allow/block per transaction with reasons. Do not use to move real money — this is the gate, never the rail."
---

# Payment Guard — no agent payment without approval, limit, and receipt

Agents should propose payments. A guard should decide. Money moves only after approval, inside limits, once.
For: operators running consequential agent work · First result in under a minute · No account, no network for the demo

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/stripe-payment-guard`
Flagship experience: **ARC Payment Guard** — the guided first-run layer over the `stripe-payment-guard` listing (same skill, not a duplicate listing).

## See it work in 60 seconds
Bundled safe example, Python standard library only, nothing leaves your machine:
`python3 demo.py`
Expected output: see `expected-output.txt`. Proof captured from an actual run: `proof-output.txt`.

## What it checks
- No human approval on record → blocked
- Amount above agent limit → blocked / escalated
- Duplicate of a settled charge → blocked
- Clean, approved, in-limit → allowed with receipt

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
- Demo uses bundled test transactions only; no payment network is touched.
- Approval authenticity (who approved) must come from your identity system in production.
- It does not detect fraud in the underlying purchase — only authority, limits, duplicates.

## Pair with
- `api-retry-idempotency` — `clawhub install @arc-open-governance/api-retry-idempotency`
- `webhook-replay-guard` — `clawhub install @arc-open-governance/webhook-replay-guard`
- `arc-examiner` — `clawhub install @arc-open-governance/arc-examiner`

License: MIT-0
