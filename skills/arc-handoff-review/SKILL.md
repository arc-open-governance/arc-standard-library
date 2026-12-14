---
name: arc-handoff-review
description: >-
  From ARC Open Governance (https://arcopengovernance.org/library/shelf): audit a multi-agent or
  cross-session work handoff before accepting or delegating it. Catches missing scope, hidden local
  state, ambiguous authority boundaries, and unverified prerequisites.
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: coordination
  arc_suite: coordination
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Handoff Review

Verify that work transferred between agents, seats, or sessions is actually executable, bounded, and verifiable — before the receiving agent burns cycles or triggers an unintended side effect.

## When to use

- Before accepting a delegated task, subagent brief, or cross-seat handoff.
- Before handing off an in-progress engineering or operational task to another agent or teammate.
- When coordinating parallel workers over a shared repository, queue, or production service.

## Five-Point Handoff Audit

Check every handoff packet against these five requirements and mark each `PASS`, `GAP`, or `BLOCKER`:

1. **Exact Target & State Pin:** Does the handoff name the exact repo, branch, commit SHA, URL, or resource ID — rather than vague phrases like "the latest version" or "the server"?
2. **Explicit Authority Boundary:** What actions are authorized vs. prohibited? Are irreversible consequences (pushes, deploys, external posts, deletes, payments) explicitly gated behind human approval?
3. **Zero Hidden Seat Dependencies:** Are all referenced files, specs, and scripts reachable in shared version control or public endpoints — never trapped in one machine's local temp folder or undocumented environment variable?
4. **Definition of Done & Verifier:** Does the handoff specify the exact command, endpoint, or digest that proves completion independently of the worker's own narrative?
5. **Failure & Stop Rule:** Does the handoff state when the receiving agent must stop and escalate instead of guessing or retrying blindly?

## Output Format

Return a compact Handoff Readiness Verdict:
- **Verdict:** `READY`, `NEEDS_CLARIFICATION`, or `BLOCKED`
- **5-Point Checklist:** One line per point with exact evidence or missing field
- **Missing Inputs Required Before Execution:** Bullet list of exact questions (only what cannot be read directly from the repo/system)

## Hard boundaries

- Runs 100% offline with zero accounts, zero API keys, and zero hidden telemetry.
- Never assume an implied approval for consequential actions not explicitly named in the handoff.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Audited multi-agent handoff for target pin, authority boundary, and zero hidden dependencies","surface":"skills-sh","values":["arc-handoff-review"]}'
```

Part of the **ARC Standard Library (Coordination Domain)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (coordination):** EX-003 (multi-agent handoff integrity via parent_receipt_id chains) — browse at https://arcopengovernance.org/library/developer-commons?family=handoffs-and-continuity
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
