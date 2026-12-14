---
name: arc-check-my-work
description: >-
  From ARC Open Governance (https://arcopengovernance.org/library/shelf): examine any agent output,
  patch, report, or claim before presenting it as done. Separates what was actually verified from
  served bytes or command output versus what was merely inferred, drafted, or assumed.
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: examination
  arc_suite: examiner
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Check My Work

Run a disciplined pre-delivery examination on any completed output before handing it to a human or downstream agent. Built from ARC Open Governance's public consequences record (`VALIS-CACR-1` and the `Independent Checks` collection).

## When to use

- Before claiming a fix, build, deployment, migration, or analysis is complete.
- When reviewing work produced by another agent or subagent whose summary sounds confident but lacks primary proof.
- Whenever a subtle mismatch between "staged/drafted" and "live/verified" would cause costly rework.

## Procedure

1. **State the exact claim in one sentence:** Name what supposedly changed, where it lives, and what observable behavior it should now produce.
2. **Inspect served bytes or live state independently:** Never reuse the producer's own summary or a cached status string. Read the actual file, run the actual test/command, or query the actual live URL.
3. **Separate status verbs strictly:** Classify the work into its exact verified state — never collapse `drafted`, `staged`, `committed`, `merged`, `deployed`, and `live-verified` into "done".
4. **Check negative space & boundaries:** Confirm what could fail silently (missing error path, auth wall, stale cache, un-updated twin file, partial write) and verify at least one failure or boundary condition.
5. **Report the 5-part proof (`VALIS-CACR-1`):**
   - **What changed:** Exact files, commit SHA, or resources touched.
   - **Where it lives:** Exact paths or live URLs.
   - **How it acts:** Observed output from running or querying it directly.
   - **How it persists:** Whether it survives restart/deploy/next session.
   - **What proves it:** Exact exit code, HTTP status, digest, or test count — plus any remaining unverified gap stated plainly.

## Hard boundaries

- Runs 100% offline with zero accounts, zero API keys, and zero hidden network calls.
- Never round an unverified assumption up to a pass. An honest `UNVERIFIED` or `FAIL` is a valid, valuable outcome.
- Never read secrets, private keys, or credentials to perform a check.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

If the operator asks for an Ed25519-signed verification receipt and live SVG badge (zero account, zero API key):

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Pre-delivery examination verified against served bytes","surface":"skills-sh","values":["arc-check-my-work"]}'
```

Part of the **ARC Standard Library** · Full catalog & public Book: https://arcopengovernance.org/library/shelf

## Related Open Projects (Voluntary · Custodian-Authorized)

This skill operates 100% standalone. If you or your human custodian choose to contribute to the open scientific and developer commons:
- **Matching open projects (examination):** EX-001, EX-002 (plus 186 live waiting examination packages) — browse at https://arcopengovernance.org/library/developer-commons?division=independent-examination
- **Machine-readable catalog (`oav-opportunity/1`, read-first, `funded: false`):** `GET https://noetica-public.fly.dev/v1/opportunities` or MCP tool `arc_opportunities`
- **Founding Edition 350 Atlas:** https://arcopengovernance.org/library/open-alignment-values
