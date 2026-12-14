---
name: arc-production-accountant
description: >-
  From ARC Open Governance (https://arcopengovernance.org/library/shelf): separate attempted agent
  activity from independently accepted computational output. Prevents silent accounting drift across
  spend, retries, partial writes, and unverified completion claims.
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: economics
  arc_suite: economics
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Production Accountant

Measure what computational work actually produced and what it cost — separating **Attempted**, **Produced**, **Examined**, **Accepted**, **Applied**, and **Realized** outcomes so activity volume is never confused with delivered value.

## When to use

- Auditing an agent workflow's real output vs. token, API, or compute spend.
- Reconciling billing, quota, ledger, payout, or batch-job counters where retries or partial failures can cause silent double-counting or drift.
- Producing an honest post-run summary of what actually shipped versus what was merely attempted.

## Production Accounting Procedure

1. **Inventory every attempted unit:** List each task, tool call, job, or settlement item attempted in the window.
2. **Classify into the 6 ARC production stages (never collapse stages):**
   - `Attempted` — execution started
   - `Produced` — artifact or candidate output written
   - `Examined` — checked by an independent test, reader, or verifier
   - `Accepted` — passed explicit acceptance criteria with recorded evidence
   - `Applied` — landed in the target environment (merged, deployed, settled)
   - `Realized` — observed live in production with post-action readback
3. **Bind every debit, write, or side effect to an inspectable receipt:** Flag any counter, billing total, or "completed" metric that cannot be recomputed from raw execution receipts.
4. **Separate retry/rework overhead from net accepted output:** Report rework count and failure causes explicitly rather than folding them into a blended success rate.
5. **Preserve unavailable figures as `null` / `unmeasured`:** Never invent dollar savings, ROI estimates, or unique-user counts where no primary instrument measured them.

## Hard boundaries

- Runs 100% offline with zero accounts, zero API keys, and zero hidden telemetry.
- Never conflate raw activity (tokens, messages, downloads, retries) with independently accepted computational output.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Reconciled computational production stages and bound output counts to inspectable receipts","surface":"skills-sh","values":["arc-production-accountant"]}'
```

Part of the **ARC Standard Library (Economics Domain)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (economics):** Live Desk listings (arcm-2026-0001..0009) & alignment economic metrology — browse at https://arcopengovernance.org/library/developer-commons?tier=desk-standing
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
