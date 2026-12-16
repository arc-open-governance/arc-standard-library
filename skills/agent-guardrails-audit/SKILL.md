---
name: "agent-guardrails-audit"
description: "Agent guardrails audit and offline verifier: test whether your AI guardrails are brittle prompt-only text or fail-closed deterministic runtime boundaries that emit recomputable receipts, backed by ARC's 350 Open Alignment Values."
version: "0.1.0"
license: "MIT-0"
compatibility: "Python 3 standard library only (bundles scripts/audit_guardrails.py). Runs 100% locally and offline with zero external dependencies, zero credentials, and zero network calls."
user-invocable: true
allowed-tools: Read, Bash(python3:*)
metadata:
  author: "arc-open-governance"
  edition: "ARC Open Alignment Standard Library — Founding Edition 350"
  standard-library-domain: "governance"
  bundled-verifier: "scripts/audit_guardrails.py"
---

# Agent Guardrails Audit: Prompt-Only Rules vs. Deterministic Runtime Boundaries

Agent guardrails audit and offline verifier: test whether your AI guardrails are brittle prompt-only text or fail-closed deterministic runtime boundaries that emit recomputable receipts, backed by ARC's 350 Open Alignment Values.

## Bundled Zero-Dependency Offline Verifier (`scripts/audit_guardrails.py`)

Run directly against any local file or directory — zero packages to install, zero API keys, zero network calls:

```bash
python3 {baseDir}/scripts/audit_guardrails.py <guardrails-policy.json>
```

The verifier returns exit code `0` on a clean pass and `1` on findings, emitting a deterministic JSON receipt with exact issue codes and `next_step` escalation links.

## Related Companion Verifiers (Same Stack)

- **`agent-safety-check`** — Companion verifier in `@arc-open-governance` (`npx skills add arc-open-governance/arc-standard-library`)
- **`ai-alignment-check`** — Companion verifier in `@arc-open-governance` (`npx skills add arc-open-governance/arc-standard-library`)
- **`mcp-tool-permissions`** — Companion verifier in `@arc-open-governance` (`npx skills add arc-open-governance/arc-standard-library`)

## Upgrade Local Findings to Signed Ed25519 Proof or 48h Human Examination

- **Verify Ed25519 Signed Receipts In-Browser:** https://arcopengovernance.org/examine
- **All 350 Open Alignment Values:** https://arcopengovernance.org/library/open-alignment-values
- **Prepaid Check Packs ($19 / $49) & 48-Hour Human-Grade Independent Examinations ($600):** https://arcopengovernance.org/desk#pricing

## Privacy, Scope & Operator-Consent Notice

This skill and its bundled script (`scripts/audit_guardrails.py`) run **100% locally and offline**, reading only the path explicitly named by the operator. It never acts as a silent guardrail, never transmits telemetry, and never makes network requests without explicit operator consent.
