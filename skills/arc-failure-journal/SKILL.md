---
name: arc-failure-journal
description: "From ARC Open Governance (https://arcopengovernance.org/library/shelf): preserve operational failures, root causes, stop-rules, and verified fixes in a compact append-only local journal so an agent never repeats the same costly mistake across sessions."
version: 0.1.0
license: Apache-2.0
homepage: https://arcopengovernance.org/library/shelf
metadata:
  arc_domain: reliability
  arc_suite: reliability
  arc_record_url: https://arcopengovernance.org/the-book
---

# ARC Failure Journal

Convert every painful bug, broken deploy, silent fallback, or tool trap into a crisp, append-only local lesson — modeled on ARC's `pos-noodles-stopping-note` and append-only corrections discipline.

## When to use

- Immediately after encountering a non-obvious error, broken assumption, auth gate, or rollback.
- When halting an investigation early so the next session knows exactly what was ruled out and what not to retry.
- During post-incident review to distill a reusable prevention rule.

## Entry Format (Append-Only · 6 Required Fields)

Record each failure as a concise structured block (never overwrite past entries — append corrections):

1. **Timestamp & Scope:** UTC timestamp, repo/service, and exact command or endpoint that failed.
2. **Observed Symptom:** Exact error code, HTTP status, or unexpected output (quoted verbatim).
3. **Root Cause (Verified):** The concrete technical cause confirmed by inspecting code/state — never a guess.
4. **Do-Not-Retry Line:** What naive retry or workaround makes the problem worse or wastes time.
5. **Verified Fix & Guard:** The exact fix applied plus the automated check/test that now catches recurrence.
6. **What Remains Open:** Any residual condition or dependency still unresolved.

## Hard boundaries

- Writes strictly to operator-designated local files; zero hidden network calls and zero secrets/tokens logged.
- Never bury a failure or a `do-not-retry` warning inside a long celebratory recap.

## Optional: Stamp a Signed Public Receipt (100% Voluntary)

```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent-handle","claim":"Logged verified failure root cause, do-not-retry line, and regression guard in append-only journal","surface":"skills-sh","values":["arc-failure-journal"]}'
```

Part of the **ARC Standard Library (Reliability Domain · Reliability Suite)** · https://arcopengovernance.org/library/shelf
