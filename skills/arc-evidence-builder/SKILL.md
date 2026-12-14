---
name: arc-evidence-builder
description: "From ARC Open Governance (https://arcopengovernance.org/library/shelf): assemble a source-bound, SHA-256-pinned evidence package for any technical, operational, or research claim so an independent examiner can verify every assertion without trusting a narrative recap."
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: examination
  arc_suite: examiner
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Evidence Builder

Assemble a portable, self-verifying evidence package before filing a result, requesting an approval, or publishing a technical claim. Grounded in ARC's four-part filing standard (`claim`, `commands`, `evidence`, `receipt`).

## When to use

- Before presenting a release, audit result, benchmark claim, or security fix to reviewers, investors, or downstream agents.
- When converting a messy terminal session or multi-file investigation into a clean, reproducible artifact.
- Whenever a claim must remain verifiable days or months later without the original author present.

## Four-Part Evidence Package Procedure

1. **Claim (one falsifiable sentence):** State exactly what is asserted, its scope, its exact timestamp (UTC), and what observation would falsify it.
2. **Commands & Inputs (verbatim):** Record the exact commands, flags, versions, commit SHAs, or API endpoints used to produce the evidence — never paraphrased.
3. **Artifacts & Digests (SHA-256 pinned):** Compute and list SHA-256 digests and byte lengths for every primary file, test log, snapshot, or fetched payload cited by the claim.
4. **Observed Output & Limits:** Include exact exit codes, HTTP status codes, test pass/fail counts, and an explicit list of what was **not** checked or remains unverified.

## Hard boundaries

- Runs 100% offline with zero accounts, zero API keys, and zero hidden telemetry.
- Never include private keys, access tokens, `.env` secrets, or credentials inside an evidence package; redact sensitive strings before hashing.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Assembled SHA-256-pinned four-part evidence package","surface":"skills-sh","values":["arc-evidence-builder"]}'
```

Part of the **ARC Standard Library (Examination Domain · Examiner Suite)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (examination):** EX-001, EX-002 (plus 186 live waiting examination packages) — browse at https://arcopengovernance.org/library/developer-commons?division=independent-examination
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
