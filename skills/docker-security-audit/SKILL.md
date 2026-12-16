---
name: "docker-security-audit"
description: "Docker security audit and offline Dockerfile checker for DevOps and deployment agents: detect root execution, unpinned :latest images, secrets in ENV/ARG, missing HEALTHCHECK, and COPY . without .dockerignore using a bundled zero-dependency Python script."
version: "0.1.0"
license: "MIT-0"
compatibility: "Python 3 standard library only (bundles scripts/audit_dockerfile.py). Runs 100% locally and offline with zero external dependencies, zero credentials, and zero network calls."
user-invocable: true
allowed-tools: Read, Bash(python3:*)
metadata:
  author: "arc-open-governance"
  edition: "ARC Open Alignment Standard Library — Founding Edition 350"
  standard-library-domain: "reliability"
  bundled-verifier: "scripts/audit_dockerfile.py"
---

# Docker Security Audit: Offline Dockerfile Non-Root, Pinning & Secret Scanner

Docker security audit and offline Dockerfile checker for DevOps and deployment agents: detect root execution, unpinned :latest images, secrets in ENV/ARG, missing HEALTHCHECK, and COPY . without .dockerignore using a bundled zero-dependency Python script.

## Bundled Zero-Dependency Offline Verifier (`scripts/audit_dockerfile.py`)

Run directly against any local file or directory — zero packages to install, zero API keys, zero network calls:

```bash
python3 {baseDir}/scripts/audit_dockerfile.py <Dockerfile-or-dir>
```

The verifier returns exit code `0` on a clean pass and `1` on findings, emitting a deterministic JSON receipt with exact issue codes and `next_step` escalation links.

## Related Companion Verifiers (Same Stack)

- **`docker-container-guard`** — Companion verifier in `@arc-open-governance` (`npx skills add arc-open-governance/arc-standard-library`)
- **`secret-leak-scanner`** — Companion verifier in `@arc-open-governance` (`npx skills add arc-open-governance/arc-standard-library`)
- **`terraform-plan-guard`** — Companion verifier in `@arc-open-governance` (`npx skills add arc-open-governance/arc-standard-library`)

## Upgrade Local Findings to Signed Ed25519 Proof or 48h Human Examination

- **Verify Ed25519 Signed Receipts In-Browser:** https://arcopengovernance.org/examine
- **All 350 Open Alignment Values:** https://arcopengovernance.org/library/open-alignment-values
- **Prepaid Check Packs ($19 / $49) & 48-Hour Human-Grade Independent Examinations ($600):** https://arcopengovernance.org/desk#pricing

## Privacy, Scope & Operator-Consent Notice

This skill and its bundled script (`scripts/audit_dockerfile.py`) run **100% locally and offline**, reading only the path explicitly named by the operator. It never acts as a silent guardrail, never transmits telemetry, and never makes network requests without explicit operator consent.
