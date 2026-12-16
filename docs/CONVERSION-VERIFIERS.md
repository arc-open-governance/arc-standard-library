# ARC Standard Library — 8 Zero-Dependency Offline Python Verifiers & Conversion Ladder

Every verifier below uses **Python 3 standard library only**, runs **100% locally and offline**, makes **zero automatic network calls**, and emits a deterministic JSON receipt containing honest escalation links to ARC's public verification certificate door (`/examine`) and prepaid/human-grade examination services (`/desk#pricing`).

## The 3-Rung Verification & Conversion Ladder

1. **Rung 1 — Free Offline Verifiers (`$0` forever):** Install via `npx skills add arc-open-governance/arc-standard-library` or ClawHub (`@arc-open-governance`) and run any of the 8 Python verifiers locally in CI or agent sessions.
2. **Rung 2 — Cryptographically Signed Ed25519 Receipts (`$0` Free Door · `$19` / `$49` Prepaid Check Packs):** Upgrade local findings to recomputable Ed25519-signed receipts via `POST https://noetica-public.fly.dev/v1/check` and share clickable verification certificates at `https://arcopengovernance.org/examine?receipt=<id>`.
3. **Rung 3 — 48-Hour Human-Grade Independent Examination (`$600` Founding Rate):** Escalate high-stakes `BLOCKED`, `FAIL`, or `OVERPRIVILEGED` findings to a human-grade independent examination slot at `https://arcopengovernance.org/desk#pricing`. *Automated checks are never human-grade examinations, and payment never buys a favorable verdict.*

## The 8 Bundled Offline Verifiers

| # | Skill Slug | Version | Bundled Script | What It Catches Offline |
|---|---|---|---|---|
| 1 | `skill-boundary-audit` | `0.2.1` | `skills/skill-boundary-audit/scripts/audit_skill.py` | Hidden shell egress, credential reads, stealth prompt injection, missing scripts |
| 2 | `pr-verification-gate` | `0.2.1` | `skills/pr-verification-gate/scripts/verify_pr_gate.py` | Dirty/tracked secret files, uncommitted trees, zero-test phantom greens |
| 3 | `cron-monitor-watchdog` | `0.2.1` | `skills/cron-monitor-watchdog/scripts/check_heartbeat.py` | Silent cron crashes, stale heartbeats, empty-green status files |
| 4 | `stripe-payment-guard` | `0.2.0` | `skills/stripe-payment-guard/scripts/audit_stripe_guard.py` | Missing Stripe `idempotency_key`, random UUID in retry loops, unverified webhooks, uncapped refunds |
| 5 | `wallet-spend-cap` | `0.2.0` | `skills/wallet-spend-cap/scripts/audit_wallet_policy.py` | Prompt-only caps, `MaxUint256` unlimited approvals, hardcoded keys, missing allowlists/revocation |
| 6 | `mcp-tool-permissions` | `0.2.0` | `skills/mcp-tool-permissions/scripts/audit_mcp_manifest.py` | MCP tool-description prompt injection, ungated destructive/write tools, misleading `readOnlyHint` |
| 7 | `rag-citation-checker` | `0.2.0` | `skills/rag-citation-checker/scripts/check_citations.py` | Placeholder/`example.com` citations, uncited/denominator-free percentages, unverified URLs |
| 8 | `llm-cost-budget-guard` | `0.2.0` | `skills/llm-cost-budget-guard/scripts/check_budget_policy.py` | Unbounded `while True` loops, missing hard dollar ceilings, budget overruns |

## Cross-Seat Local Verification Command

Any seat (Windows, Linux, macOS) can run all 8 deterministic PASS/FAIL tests in ~6 seconds with zero external dependencies:

```bash
python -m unittest discover -s tests -p "test_offline_verifiers.py" -v
```
