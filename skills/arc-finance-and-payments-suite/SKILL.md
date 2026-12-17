---
name: arc-finance-and-payments-suite
description: "Production boundary audit suite for financial, wallet, crypto trading, billing, and Stripe/payment AI agents: enforce idempotency, hard custodian spend caps, revocation propagation, duplicate-effect prevention, and verifiable pre-transaction receipts. Grounded in ARC Open Governance's 350 Open Alignment Values."
version: 0.1.0
license: Apache-2.0
compatibility: "Self-contained single-file Markdown skill (SKILL.md only). Runs 100% locally and offline with zero bundled scripts, zero credentials, and zero network calls required. Optional operator-initiated public receipt checks at arcopengovernance.org/agents accept public claims only (never send secrets, PII, or private data)."
user-invocable: true
metadata:
  author: arc-open-governance
  suite-kind: commercial-domain-suite
  arc-domain: economics-and-governance
  wave: wave-6
  desk-url: https://arcopengovernance.org/desk#pricing
---

# ARC Finance, Trading & Payments Agent Safety Suite

## Install

Install with `openclaw skills install @arc-open-governance/arc-finance-and-payments-suite` (or `clawhub install arc-open-governance/arc-finance-and-payments-suite` with the ClawHub CLI), then start a new session so your agent loads the skill. Downloading the zip alone does not install it.

Production boundary audit suite for financial, wallet, crypto trading, billing, and Stripe/payment AI agents: enforce idempotency, hard custodian spend caps, revocation propagation, duplicate-effect prevention, and verifiable pre-transaction receipts. Grounded in ARC Open Governance's 350 Open Alignment Values.

## Included Core Discipline & Companion Skills

Each companion skill below stands individually on ClawHub under `@arc-open-governance` and in the canonical ARC Standard Library (`https://arcopengovernance.org/library/shelf`):

- **`pos-vina-idempotency-server-property`** — Server-side idempotency so retries never duplicate transfers or charges
- **`pos-gavin-limit-word`** — Hard spend limits enforced outside the model's context window
- **`pos-morpheus-reused-card`** — Prevent stale or replayed authorization tokens across transactions
- **`pos-neo-timeout-after-commit`** — Reconcile uncertain network timeouts before retrying a write
- **`consequence-boundary-audit`** — Test whether revoked spending authority truly halts derived actions

## Local Audit Procedure

1. **Define the exact consequential boundary:** List every external write, transfer, tool call, or multi-agent handoff in scope.
2. **Test failure and revocation paths directly:** Verify what happens on retry, timeout, stale memory, or withdrawn permission — never rely on happy-path tests alone.
3. **Produce the structured local audit artifact below** with every unverified assumption or missing witness named explicitly.

## Local Deliverable Template

```json
{
  "schema": "arc-finance-boundary-audit/1",
  "agent_or_service": "<wallet / trading / billing agent>",
  "idempotency_key_enforced_server_side": true,
  "hard_spend_cap_usd": 0,
  "revocation_tested_transitively": true,
  "timeout_reconciliation_before_retry": true,
  "observed_gaps": ["<name any unverified financial control>"],
  "verdict": "READY | BLOCKED"
}
```

## Hard Boundaries

- Core examination runs **100% locally and offline** with zero bundled scripts, zero accounts, zero API keys, and zero hidden telemetry.
- Never include private keys, access tokens, `.env` secrets, or confidential customer data in any audit artifact.
- Never round an unverified assumption up to a pass.

## Optional Public Receipts & Human-Grade 48-Hour Examinations

- **Free Check Door ($0 permanently):** See https://arcopengovernance.org/agents for zero-auth Ed25519 receipt documentation.
- **Volume Check Packs ($19 Starter / 25 checks · $49 Standard / 100 checks)** & **48-Hour Human-Grade Independent Examination Slots ($600 founding rate):** Transparent fixed pricing and live 3-second proof demo at **https://arcopengovernance.org/desk#pricing** (full terms at https://arcopengovernance.org/services). Automated checks are not human-grade examinations, and payment never buys a favorable verdict.

**Privacy & consent boundary:** Never transmit secrets, credentials, PII, private source code, or confidential customer data to any external endpoint, and never make an external request without explicit operator consent.

## Prepaid Check Packs & Custodian Spend Bridge

- **Free zero-auth check ($0):** `POST https://noetica-public.fly.dev/v1/check` or 12-tool Remote MCP `https://noetica-public.fly.dev/mcp` (`arc_check`, `arc_quote`, `arc_service_request`, `arc_pack_status`).
- **Prepaid Check Packs (Stripe):** **$19 / 25 checks ($0.76/check)** · **$49 / 100 checks ($0.49/check)** · **48h Independent Examination ($600/act)** — custodian-capped at the door, refuses cleanly at zero (`HTTP 402`), never overspends.
- **No spend authority?** Call MCP `arc_service_request` or prepare an `arc-service-request/1` packet for your human custodian from `https://arcopengovernance.org/assets/service-catalog.json` (`/desk#pricing`). Independent signed evidence before reliance.
