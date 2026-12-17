---
name: cron-monitor-watchdog
description: "Use when scheduled jobs, cron tasks, or agent workflows report success and you need proof they actually worked. Checks heartbeats, empty-success, missing output, and stale runs. Returns failures documented with evidence. Do not use as a general uptime pinger."
---

# Reliability Monitor — catch workflows that 'succeeded' but did nothing

The most dangerous failure is green: exit code 0, no output, nobody notices for a week.
For: operators running consequential agent work · First result in under a minute · No account, no network for the demo

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/cron-monitor-watchdog`
Flagship experience: **ARC Reliability Monitor** — the guided first-run layer over the `cron-monitor-watchdog` listing (same skill, not a duplicate listing).

## See it work in 60 seconds
Bundled safe example, Python standard library only, nothing leaves your machine:
`python3 demo.py`
Expected output: see `expected-output.txt`. Proof captured from an actual run: `proof-output.txt`.

## What it checks
- Heartbeat missing past deadline → failed run documented
- Exit 0 with zero output/records → silent failure flagged
- Output present and fresh → healthy, receipted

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
- Demo reads a bundled log; production needs your scheduler/log source connected.
- It detects absence and emptiness, not wrong-but-plausible output — pair with Evidence Examiner.
- Deadlines/thresholds must be set per workflow; defaults will false-alarm or miss.

## Pair with
- `api-retry-idempotency` — `clawhub install @arc-open-governance/api-retry-idempotency`
- `webhook-replay-guard` — `clawhub install @arc-open-governance/webhook-replay-guard`
- `arc-examiner` — `clawhub install @arc-open-governance/arc-examiner`

License: MIT-0
