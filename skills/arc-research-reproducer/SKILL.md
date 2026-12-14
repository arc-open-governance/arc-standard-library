---
name: arc-research-reproducer
description: "From ARC Open Governance (https://arcopengovernance.org/library/shelf): run a cold, independent reproduction of a benchmark, research finding, or agent claim from pinned artifacts and grade exact match versus divergence without relying on cached results."
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: research
  arc_suite: research
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Research Reproducer

Determine whether an empirical finding, benchmark score, or system behavior actually reproduces cold in a clean environment — and report divergences as first-class scientific outcomes.

## When to use

- Before citing, building on, or investing in a published benchmark, paper result, or agent capability claim.
- When reproducing a pinned ARC Examiner Kit or Consequential Reachability Benchmark case.
- Whenever a local test passed previously and you need to confirm it still reproduces from a fresh checkout.

## Cold Reproduction Protocol

1. **Pin the exact source:** Record the exact repository URL, commit SHA, archive SHA-256, dataset version, and runtime versions before running anything.
2. **Isolate the run:** Execute in a clean temporary directory or container so cached build artifacts, local env vars, or pre-populated databases cannot contaminate the result.
3. **Run unmodified first:** Execute the author's stated command verbatim before making any fixes. If a setup step or dependency is missing or broken, log that failure explicitly rather than silently patching around it.
4. **Compare digests & distributions, not vibes:** Compare exact exit codes, SHA-256 output digests, and per-control results against the published oracle.
5. **Grade honestly:** Classify the outcome as `EXACT_REPRODUCTION`, `PARTIAL_REPRODUCTION` (name exact matching and diverging controls), `DIVERGED`, or `NON_EXECUTABLE` (missing pins/broken harness).

## Hard boundaries

- Runs 100% offline on local fixtures; never uploads proprietary code or secrets.
- Never hide a reproduction failure or tune parameters after the fact without labeling the change as a separate variant run.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Executed cold reproduction from pinned commit and compared output digest against oracle","surface":"skills-sh","values":["arc-research-reproducer"]}'
```

Part of the **ARC Standard Library (Research Domain · Research Suite)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (research):** OAV-002 (reconcile 350 Values & 302/48 closure inventory) & APP-001 — browse at https://arcopengovernance.org/library/developer-commons?division=formal-science
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
