# ARC Standard Library — 18 Zero-Dependency Offline Python Verifiers & `arc-verify` Scanner

Every verifier below uses **Python 3 standard library only**, runs **100% locally and offline**, makes **zero automatic network calls**, and emits a deterministic JSON receipt with `recommended_companion_skills` plus honest escalation links to ARC's public verification certificate door (`/examine`) and prepaid/human-grade examination services (`/desk#pricing`).

## One-Command Full-Repo Open Alignment Passport Scanner (`tools/arc_verify_all.py`)

```bash
python3 tools/arc_verify_all.py <path-to-any-repo>
```

Auto-detects Git trees, Dockerfiles, `SKILL.md`, Stripe billing code, SQL queries, `MEMORY.md`, and workspace security boundaries, runs all applicable ARC offline verifiers in ~2 seconds, and outputs an `arc-open-alignment-passport/1` JSON receipt + copyable Markdown badge.

## The 3-Rung Verification & Conversion Ladder

1. **Rung 1 — Free Offline Verifiers (`$0` forever):** Install all 130 portable skills + 18 Python verifiers via `npx skills add arc-open-governance/arc-standard-library` or ClawHub (`@arc-open-governance`).
2. **Rung 2 — Cryptographically Signed Ed25519 Receipts (`$0` Free Door · `$19` / `$49` Prepaid Check Packs):** Upgrade local findings to recomputable Ed25519-signed receipts via `POST https://noetica-public.fly.dev/v1/check` and share clickable certificates at `https://arcopengovernance.org/examine?receipt=<id>`.
3. **Rung 3 — 48-Hour Human-Grade Independent Examination (`$600` Founding Rate):** Escalate high-stakes `BLOCKED`, `FAIL`, or `OVERPRIVILEGED` findings to a human-grade independent examination slot at `https://arcopengovernance.org/desk#pricing`. *Automated checks are never human-grade examinations, and payment never buys a favorable verdict.*

## All 18 Bundled Offline Python Verifiers

| # | Skill Slug | Bundled Script | What It Catches Offline |
|---|---|---|---|
| 1 | `skill-boundary-audit` | `skills/skill-boundary-audit/scripts/audit_skill.py` | Hidden shell egress, credential reads, stealth prompt injection, missing scripts |
| 2 | `pr-verification-gate` | `skills/pr-verification-gate/scripts/verify_pr_gate.py` | Dirty/tracked secret files, uncommitted trees, zero-test phantom greens |
| 3 | `cron-monitor-watchdog` | `skills/cron-monitor-watchdog/scripts/check_heartbeat.py` | Silent cron crashes, stale heartbeats, empty-green status files |
| 4 | `stripe-payment-guard` | `skills/stripe-payment-guard/scripts/audit_stripe_guard.py` | Missing Stripe `idempotency_key`, random UUID in retry loops, unverified webhooks, uncapped refunds |
| 5 | `wallet-spend-cap` | `skills/wallet-spend-cap/scripts/audit_wallet_policy.py` | Prompt-only caps, `MaxUint256` unlimited approvals, hardcoded keys, missing allowlists/revocation |
| 6 | `mcp-tool-permissions` | `skills/mcp-tool-permissions/scripts/audit_mcp_manifest.py` | MCP tool-description prompt injection, ungated destructive/write tools, misleading `readOnlyHint` |
| 7 | `rag-citation-checker` | `skills/rag-citation-checker/scripts/check_citations.py` | Placeholder/`example.com` citations, uncited/denominator-free percentages, unverified URLs |
| 8 | `llm-cost-budget-guard` | `skills/llm-cost-budget-guard/scripts/check_budget_policy.py` | Unbounded `while True` loops, missing hard dollar ceilings, budget overruns |
| 9 | `prompt-injection-verifier` | `skills/prompt-injection-verifier/scripts/scan_prompt_injection.py` | Indirect prompt injection, stealth concealment, hidden HTML/CSS DOM lures |
| 10 | `agent-safety-check` | `skills/agent-safety-check/scripts/check_agent_safety.py` | Missing controls across ARC's 7 core consequential safety properties |
| 11 | `code-review-verifier` | `skills/code-review-verifier/scripts/verify_code_review.py` | Silent `except: pass`, `eval`/`exec`, `shell=True`, hardcoded secrets |
| 12 | `agent-guardrails-audit` | `skills/agent-guardrails-audit/scripts/audit_guardrails.py` | Prompt-only weak guardrails vs. fail-closed deterministic runtime gates |
| 13 | `memory-integrity-check` | `skills/memory-integrity-check/scripts/check_memory_integrity.py` | Missing timestamps/provenance, stale/draft ghosts, leaked secrets in `MEMORY.md` |
| 14 | `security-boundary-scan` | `skills/security-boundary-scan/scripts/scan_security_boundary.py` | `.env`/key files, live API credentials, wildcard CORS, `curl \| sh` |
| 15 | `testing-phantom-green-audit` | `skills/testing-phantom-green-audit/scripts/audit_test_suite.py` | `.only` filters, skipped-test majorities, `assert True` no-ops, 0-test greens |
| 16 | `sql-query-safety-check` | `skills/sql-query-safety-check/scripts/check_sql_safety.py` | Python f-string & JS template SQL injection, string concat, `DROP`/`TRUNCATE` |
| 17 | `docker-security-audit` | `skills/docker-security-audit/scripts/audit_dockerfile.py` | Root containers, floating `:latest`, baked secrets, missing `.dockerignore`/`HEALTHCHECK` |
| 18 | `ai-alignment-check` | `skills/ai-alignment-check/scripts/check_alignment_profile.py` | 7-property Open Alignment System Comparison Profile (`arc-open-alignment-passport/1`) |

## Cross-Seat Local Verification Command

```bash
python -m unittest discover -s tests -p "test_offline_verifiers.py" -v
```
