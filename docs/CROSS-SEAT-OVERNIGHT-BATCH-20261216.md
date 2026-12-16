# Cross-Seat Overnight Conversion & Distribution Batch (2026-12-16)

This document makes every artifact prepared during the 2026-12-16 overnight `/goal` batch 100% reproducible and executable from **any admitted ARC seat** (Laptop Seat, Home Seat, macOS, Linux) with zero hidden local paths and `$0` GitHub Actions spend.

## 1. Staged Git Branches (Ready for Single GMAP Approval)

1. **`arc-open-governance/arc-standard-library`** — branch `feat/wave4-8verifiers-conversion-20261216`:
   - `10` new Wave-4 enterprise & buyer-intent bare-slug skills (`webhook-replay-guard`, `sql-injection-audit`, `secret-leak-scanner`, `oauth-token-hygiene`, `invoice-reconciliation-audit`, `compliance-evidence-pack`, `docker-container-guard`, `terraform-plan-guard`, `eval-contamination-audit`, `api-contract-verifier`) — all 10 verified globally available on ClawHub.
   - `5` new zero-dependency offline Python verifiers (`v0.2.0`): `stripe-payment-guard`, `wallet-spend-cap`, `mcp-tool-permissions`, `rag-citation-checker`, `llm-cost-budget-guard`.
   - `3` upgraded offline Python verifiers (`v0.2.1`): `skill-boundary-audit`, `pr-verification-gate`, `cron-monitor-watchdog`.
   - All `8` verifiers emit deterministic JSON receipts containing honest `next_step` escalation links (`https://noetica-public.fly.dev/v1/check`, `https://arcopengovernance.org/examine`, `https://arcopengovernance.org/desk#pricing`).
   - `catalog.json` updated (`110 -> 120` skills, `executable_verifiers_count: 8`, `founding_edition_coverage: "350/350 (100%)"`).
   - Cross-seat test suite (`tests/test_offline_verifiers.py`, `8/8` PASS+FAIL tests OK), portable publisher (`tools/clawhub_batch_publish.py`), release manifest (`releases/wave4-batch-manifest.json`), and awesome-* Batch-2 manifest (`releases/awesome-batch2-manifest.json`, `34,592` stars) + runner (`tools/submit_awesome_batch.py`).
2. **`Syzygy-research/recursive-settlement`** — branch `feat/conversion-verifiers-and-201-alignment-20261216`:
   - `www/desk.html`: adds `#offline-verifiers` ("Start Free Offline: 8 Python Verifiers Built to Catch Real Risk Before You Pay") bridging directly to `#pricing` (`$19 / $49 / $600`).
   - `www/library/shelf.html`, `www/library/alignment-distribution.html`, `www/assets/alignment-distribution-report.json`, `www/assets/oav-founding-edition-350.json`, `www/assets/oav-opportunities.json`, `www/assets/noetica-site-knowledge.json`: aligned to `201+` ClawHub listings (`350/350` Values), `120` portable Skills.sh skills, `8` offline Python verifiers, and honest `Open PR` tracker for external `awesome-*` directories.

## 2. Cross-Seat Release Commands (Execute Only After Founder GMAP `approve`)

```bash
# 1. Verify all 8 offline Python verifiers locally on any seat
python -m unittest discover -s tests -p "test_offline_verifiers.py" -v

# 2. Publish 18 ClawHub items (10 Wave-4 new + 5 v0.2.0 + 3 v0.2.1 -> 211 total clean listings)
python tools/clawhub_batch_publish.py releases/wave4-batch-manifest.json

# 3. Submit 3 high-acceptance awesome-* README PRs (34,592 stars)
python tools/submit_awesome_batch.py releases/awesome-batch2-manifest.json
```
