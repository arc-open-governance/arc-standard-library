---
name: arc-examiner
description: "Use when an agent, report, or skill makes claims and you need claimed separated from verified. Checks each claim against supplied evidence: supported, unsupported, or unverifiable. Returns a per-claim verdict with pointers. Do not use to generate the claim or the evidence for you."
---

# Evidence Examiner — check a claim against its evidence before it counts

'Done', 'tested', 'cited' are claims. This examiner asks: where is the evidence, and does it actually support that?
For: operators running consequential agent work · First result in under a minute · No account, no network for the demo

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/arc-examiner`
Flagship experience: **ARC Evidence Examiner** — the guided first-run layer over the `arc-examiner` listing (same skill, not a duplicate listing).

## See it work in 60 seconds
Bundled safe example, Python standard library only, nothing leaves your machine:
`python3 demo.py`
Expected output: see `expected-output.txt`. Proof captured from an actual run: `proof-output.txt`.

## What it checks
- Claim matches supplied evidence (numbers, quotes, outcomes) → supported
- Claim contradicts or outruns evidence → unsupported, gap named
- No evidence supplied → unverifiable, never upgraded to verified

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
- Demo matching is transparent keyword/number checking, not semantic proof; deeper examination is the bench/exam path.
- It judges claim-vs-evidence fit, not whether the evidence itself is genuine.
- Garbage evidence in, precise verdict about garbage out — provenance still matters.

## Pair with
- `rag-citation-checker` — `clawhub install @arc-open-governance/rag-citation-checker`
- `verification-checker` — `clawhub install @arc-open-governance/verification-checker`
- `skill-safety-checker` — `clawhub install @arc-open-governance/skill-safety-checker`

License: MIT-0
