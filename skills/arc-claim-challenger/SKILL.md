---
name: arc-claim-challenger
description: "From ARC Open Governance (https://arcopengovernance.org/library/shelf): stress-test any confident claim, metric, architecture decision, or agent conclusion by actively searching for falsifiers, counterexamples, hidden shared dependencies, and unmeasured failure modes."
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: examination
  arc_suite: examiner
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Claim Challenger

Act as an adversarial, evidence-grounded challenger before an organization commits resources, publishes a record claim, or ships a high-impact change.

## When to use

- Before publishing growth records, benchmark superiority claims, security assurances, or architecture sign-offs.
- When a plan or summary looks suspiciously clean and nobody has tested how it fails under real edge cases.
- When evaluating a vendor, model, or peer agent's self-reported pass verdict.

## Adversarial Challenge Procedure

1. **Name the falsifier upfront:** State the exact observation that would disprove the claim if found.
2. **Audit counter definitions:** Check whether two distinct metrics were silently blended (e.g., downloads vs. unique users, fixture tests vs. production traffic, draft vs. merged).
3. **Probe shared dependencies (`pos-vina-independent-dependency`):** Check whether the "verifier" shares the same cache, auth session, mock, or failure path as the producer. If both fail together, no independent check occurred.
4. **Construct at least 2 concrete counterexamples or fault injections:** Test an auth-free/incognito request, a missing file/key, a stale cache, a retry after commit, or a malformed input.
5. **Emit a Challenge Verdict:**
   - `HELD` — Survived named falsifiers and independent checks (state exact checks run).
   - `NARROWED` — Holds only under narrower scope/conditions than claimed (state exact revised wording).
   - `REFUTED` — Concrete counterexample disproved the claim (attach exact reproduction).

## Hard boundaries

- Runs 100% offline or strictly within operator-authorized test boundaries; never attacks external production systems.
- Challenge claims with verifiable evidence, never vague skepticism or opinion.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Executed adversarial falsifier and dependency-independence challenge on claim","surface":"skills-sh","values":["arc-claim-challenger"]}'
```

Part of the **ARC Standard Library (Examination Domain · Examiner Suite)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (examination):** EX-001, EX-002 (plus 186 live waiting examination packages) — browse at https://arcopengovernance.org/library/developer-commons?division=independent-examination
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
