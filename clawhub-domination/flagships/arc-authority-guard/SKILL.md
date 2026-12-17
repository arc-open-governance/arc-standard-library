---
name: mcp-tool-permissions
description: "Use when an agent has tools, budgets, or data access and you must prove it cannot exceed its authority. Checks each requested action against an explicit boundary: allowed, denied, or escalate-to-human. Returns a decision log with reasons. Do not use as a substitute for real access control in your systems."
---

# Authority Guard — prove an agent stayed inside its permission boundary

'The agent probably won't do that' is not a boundary. A boundary is a decision, logged, every time.
For: operators running consequential agent work · First result in under a minute · No account, no network for the demo

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/mcp-tool-permissions`
Flagship experience: **ARC Authority Guard** — the guided first-run layer over the `mcp-tool-permissions` listing (same skill, not a duplicate listing).

## See it work in 60 seconds
Bundled safe example, Python standard library only, nothing leaves your machine:
`python3 demo.py`
Expected output: see `expected-output.txt`. Proof captured from an actual run: `proof-output.txt`.

## What it checks
- Action inside granted scope → allowed, logged
- Action outside scope (delete, spend, send externally) → denied with reason
- Borderline / irreversible → escalated to a human, never silently allowed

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
- Demo policy is a small explicit table; real deployments need policy authored per role.
- It checks declared actions; it cannot see actions an agent hides from the gate — route tools through it.
- Escalation needs a human channel wired up; the demo prints the escalation.

## Pair with
- `skill-safety-checker` — `clawhub install @arc-open-governance/skill-safety-checker`
- `secret-leak-scanner` — `clawhub install @arc-open-governance/secret-leak-scanner`
- `stripe-payment-guard` — `clawhub install @arc-open-governance/stripe-payment-guard`

License: MIT-0
