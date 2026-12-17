---
name: "gmail-send-safety-checker"
description: "Pre-send safety audit for Gmail and email-drafting AI agents: verify exact To/CC/BCC external domains, catch unintended Reply-All loops, inspect attachment filenames, and enforce draft-first custodian approval before irreversible delivery."
version: "1.0.0"
license: "MIT-0"
compatibility: "Self-contained single-file Markdown skill (SKILL.md only). Runs 100% locally and offline with zero bundled scripts, zero credentials, and zero automatic network calls."
user-invocable: true
metadata:
  author: "arc-open-governance"
  edition: "ARC Checked Agent Skills · Top-Skill Counterpart Library"
  standard-library-domain: "disclosure"
  category: "top-skill-counterpart"
---

# Gmail Send Safety Checker — verify recipients, attachments, reply-all scope & drafts before sending

Once Gmail dispatches an email, it cannot be recalled across external mail servers. Autonomous inbox agents frequently misread thread headers, auto-send to an entire vendor CC list, attach wrong local documents, or fire duplicate follow-ups after a retry.

**ARC — Checked Agent Skills:** Generic skills do the task. ARC skills check the work before it counts. Install the checker before you trust the doer.

## Verification Checklist

1. **Audit every recipient domain across To, CC, and BCC.** Separate internal corporate addresses from external counterparties and flag newly introduced external domains on reply threads.
2. **Default to `drafts.create` unless explicit send consent is bound.** Hold outbound emails in Drafts with a digest of recipients, subject, and body until the human operator authorizes exact dispatch.
3. **Verify attachments match explicit operator intent.** Inspect attachment paths, MIME types, and file sizes; block hidden dot-files, spreadsheets with hidden tabs, or unreviewed archives.
4. **Fence thread retries with unique `Message-ID` dedup ledger.** Record sent thread ID and payload hash before retrying timeouts so recipients never receive identical multi-send sequences.

## High-Severity Risk Signals

| Observed Pattern | Severity & Disposition |
|---|---|
| Calls `messages.send` directly without draft review on external legal/client thread | **BLOCK — irreversible unapproved egress** |
| Expands a 1-on-1 question into a 15-person external Reply-All | **HIGH — unintended audience disclosure** |
| Attaches local `.csv` containing other customers' rows | **BLOCK — cross-tenant data leak** |
| Re-sends identical follow-up after 504 gateway timeout | **HIGH — missing idempotency ledger** |

## Local Verification Receipt (`arc-gmail-send-safety-checker/1`)

```json
{
  "schema": "arc-gmail-send-safety-checker/1",
  "skill": "gmail-send-safety-checker",
  "evidence": {"external_recipients": [], "reply_all": false, "attachments_verified": [], "draft_only_mode": true, "payload_sha256": "sha256:<hex>"},
  "verdict": "PASS | REVIEW_REQUIRED | BLOCK",
  "claimed_vs_verified_separated": true,
  "checked_at_utc": "<ISO-8601-UTC>"
}
```

## Grounded in ARC Open Alignment Values (Founding Edition 350)

Derived from ARC's open public consequence record (`556` published entries, `350` Open Alignment Values, `7,005` register cases) and related instruments: `email-send-guard, outbound-comms-guard, pos-neo-send-approval-expiry`.

- **Checked Agent Skills Hub:** https://arcopengovernance.org/library/checked-agent-skills
- **Verify Any Receipt Online or Offline:** https://arcopengovernance.org/examine

## Prepaid Check Packs & Custodian Spend Bridge

- **Free zero-auth check ($0):** `POST https://noetica-public.fly.dev/v1/check` or 12-tool Remote MCP `https://noetica-public.fly.dev/mcp` (`arc_check`, `arc_quote`, `arc_service_request`, `arc_pack_status`).
- **Prepaid Check Packs (Stripe):** **$19 / 25 checks ($0.76/check)** · **$49 / 100 checks ($0.49/check)** · **48h Independent Examination ($600/act)** — custodian-capped at the door, refuses cleanly at zero (`HTTP 402`), never overspends.
- **No spend authority?** Call MCP `arc_service_request` or prepare an `arc-service-request/1` packet for your human custodian from `https://arcopengovernance.org/assets/service-catalog.json` (`/desk#pricing`). Independent signed evidence before reliance.

## Voluntary & Offline Operating Boundary

This skill runs **100% locally and offline** as read-only operational guidance and a structured receipt template. It executes no bundled code, reads no private keys or credentials, transmits zero background telemetry, and makes no external network calls without explicit operator consent.
