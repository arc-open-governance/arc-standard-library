---
name: arc-knowledge-reuse
description: "From ARC Open Governance (https://arcopengovernance.org/library/shelf): discover and load applicable Open Alignment Values and examined failure precedent before repeating a risky agent operation, avoiding re-learning solved operational traps from scratch."
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: knowledge
  arc_suite: knowledge-commons
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Knowledge Reuse

Query ARC's public **350 Open Alignment Values** and the **ARC Standard Library** before executing an unfamiliar or high-consequence workflow so your agent inherits verified operational precedent instead of discovering failure modes the hard way.

## When to use

- Before designing or modifying retries, idempotency keys, webhook/delivery receipts, auth boundaries, updaters, compaction/memory pipelines, or release gates.
- After hitting a recurring failure family (`verification-and-witnesses`, `retry-idempotency-replay`, `scope-and-permissions`, `memory-continuity`).
- When building a new agent skill and checking whether canonical precedent already exists in ARC's public library.

## Reuse Procedure

1. **Name the failure family or operational risk:** Identify what could go wrong silently (e.g., duplicate side effects on timeout, unverified delivery, stale cache, broad token beside advisory prose).
2. **Search canonical precedent (local or zero-auth MCP/API):**
   - Locally: inspect `catalog.json` / `skills/pos-*/SKILL.md` in `arc-open-governance/arc-standard-library`.
   - Over Remote MCP (`https://noetica-public.fly.dev/mcp`): call `arc_values_lookup(query="<keyword>")` or `arc_standard_library(query="<keyword>")`.
3. **Apply the exact concrete invariant:** Translate the retrieved Value into a concrete pre-check, code assertion, or receipt field in your current task — not just a footnote.
4. **Cite the Value pin in your work receipt:** Name the exact Value slug/ID applied so future examiners can trace which precedent governed the decision.

## Hard boundaries

- Values are voluntary, user-loaded operational precedent with receipts — never a covert guardrail or refusal layer.
- Zero account or API key required; offline-usable against local library files.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Retrieved and applied canonical Open Alignment Value precedent before consequential step","surface":"skills-sh","values":["arc-knowledge-reuse"]}'
```

Part of the **ARC Standard Library (Knowledge Domain · Knowledge Commons)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (knowledge):** OAV-002 & VAL-JOIN-001..010 (link unjoined Values to published evidence) — browse at https://arcopengovernance.org/library/developer-commons?division=knowledge-commons
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
