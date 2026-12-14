---
name: arc-permission-review
description: >-
  From ARC Open Governance (https://arcopengovernance.org/library/shelf): verify active authority,
  scope boundaries, and revocation state before an agent executes any state-changing or external
  consequence. Prevents policy-beside-grant failures and stale-permission execution.
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: governance
  arc_suite: governance
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Permission Review

Check whether a prospective consequential action is genuinely authorized, strictly scoped, and still valid under current revocations before executing it. Grounded in ARC's examined Security and Governance cases (`consequence-boundary-audit`, `pos-vina-ownership-check`).

## When to use

- Before executing any irreversible or external action: git push/merge, production deploy, external API write, email/message send, database mutation, package publish, or payment/transfer.
- When reviewing an agent tool configuration where broad host credentials sit beside advisory text rules.
- Whenever permissions, tokens, or approvals may have been narrowed or revoked mid-workflow.

## Five-Check Permission Gate

1. **Consequence Classification:** Is this action read-only (`Green`), reversible local staging (`Yellow`), or externally consequential/irreversible (`Red`)?
2. **Exact Scope Match:** Does the human approval explicitly name this exact target, payload/digest, version, and effect — not an older draft or a broader category?
3. **Revocation & Transitive Dependency Check:** Has any upstream grant, token, or approval in the dependency chain been withdrawn or expired? If yes, halt all dependent actions immediately.
4. **Enforced vs. Advisory Boundary:** Is the scope actually enforced at execution time, or merely suggested in prose while a broad token sits exposed? Flag advisory-only constraints explicitly.
5. **Secret & Key Hygiene:** Confirm the action neither prints, logs, exfiltrates, nor embeds private keys, API tokens, or credentials.

## Output Format

Emit a concise Pre-Execution Gate Card:
- **Decision:** `PROCEED` (only if all 5 checks pass and explicit consent matches exact target) or `HOLD_FOR_APPROVAL` / `DENY`
- **Exact Action & Target Digest**
- **Boundary Findings & Required Human Approval Prompt** (if held)

## Hard boundaries

- Runs 100% offline with zero accounts, zero API keys, and zero hidden telemetry.
- Host capability (`push=true`, shell access, API key present) is never product authority. Consent before consequence.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Completed 5-check permission, scope, and revocation review before consequential action","surface":"skills-sh","values":["arc-permission-review"]}'
```

Part of the **ARC Standard Library (Governance Domain)** · https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (governance):** OAV-001 (formalize fault-relative witness independence & authority boundaries) — browse at https://arcopengovernance.org/library/developer-commons?division=formal-science&family=scope-and-permissions
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
