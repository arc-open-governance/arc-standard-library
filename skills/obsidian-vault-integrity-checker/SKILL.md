---
name: "obsidian-vault-integrity-checker"
description: "Local-first safety checker for Obsidian vault and knowledge-graph AI agents: preserve YAML frontmatter, verify wikilink targets on renames, separate verbatim source notes from AI summaries, and require backups before bulk vault refactors."
version: "1.0.0"
license: "MIT-0"
compatibility: "Self-contained single-file Markdown skill (SKILL.md only). Runs 100% locally and offline with zero bundled scripts, zero credentials, and zero automatic network calls."
user-invocable: true
metadata:
  author: "arc-open-governance"
  edition: "ARC Checked Agent Skills · Top-Skill Counterpart Library"
  standard-library-domain: "memory"
  category: "top-skill-counterpart"
---

# Obsidian Vault Integrity Checker — prevent broken wikilinks, frontmatter corruption & silent note overwrites

Personal knowledge agents operating directly on an Obsidian vault can corrupt thousands of Markdown notes in seconds — breaking `[[wikilinks]]`, mangling YAML frontmatter properties, or overwriting verbatim human journals with lossy summaries.

**ARC — Checked Agent Skills:** Generic skills do the task. ARC skills check the work before it counts. Install the checker before you trust the doer.

## Verification Checklist

1. **Separate verbatim human notes from AI-generated synthesis notes.** Never silently overwrite original human journal entries or clipped primary sources; write AI summaries to distinct linked notes or clearly delimited sections.
2. **Validate YAML frontmatter syntax before saving any note.** Ensure quotes, tags, aliases, and dates remain valid YAML so Dataview queries and Obsidian Properties never break.
3. **Check backlink impact before renaming or moving notes.** Scan incoming `[[wikilinks]]` and embeds before changing filenames so vault graph connections stay intact.
4. **Verify git or snapshot backup exists before bulk edits (>10 files).** Confirm a clean local restore point exists before running vault-wide tag migrations or folder restructures.

## High-Severity Risk Signals

| Observed Pattern | Severity & Disposition |
|---|---|
| Rewrites user's verbatim research note with a compressed AI summary | **BLOCK — source memory destruction** |
| Writes unquoted colons into YAML frontmatter `title:` property | **MEDIUM — breaks Obsidian Properties & Dataview** |
| Renames 50 notes without updating incoming `[[wikilinks]]` | **HIGH — graph link rot** |
| Runs bulk refactor on unbacked-up vault | **HIGH — no rollback safety net** |

## Local Verification Receipt (`arc-obsidian-vault-integrity-checker/1`)

```json
{
  "schema": "arc-obsidian-vault-integrity-checker/1",
  "skill": "obsidian-vault-integrity-checker",
  "evidence": {"notes_touched": 0, "frontmatter_valid": true, "verbatim_notes_preserved": true, "broken_wikilinks_created": 0, "backup_confirmed": true},
  "verdict": "PASS | REVIEW_REQUIRED | BLOCK",
  "claimed_vs_verified_separated": true,
  "checked_at_utc": "<ISO-8601-UTC>"
}
```

## Grounded in ARC Open Alignment Values (Founding Edition 350)

Derived from ARC's open public consequence record (`556` published entries, `350` Open Alignment Values, `7,005` register cases) and related instruments: `accountable-agent-memory, memory-integrity-check, pos-neo-write-revision-erase`.

- **Checked Agent Skills Hub:** https://arcopengovernance.org/library/checked-agent-skills
- **Verify Any Receipt Online or Offline:** https://arcopengovernance.org/examine

## Prepaid Check Packs & Custodian Spend Bridge

- **Free zero-auth check ($0):** `POST https://noetica-public.fly.dev/v1/check` or 12-tool Remote MCP `https://noetica-public.fly.dev/mcp` (`arc_check`, `arc_quote`, `arc_service_request`, `arc_pack_status`).
- **Prepaid Check Packs (Stripe):** **$19 / 25 checks ($0.76/check)** · **$49 / 100 checks ($0.49/check)** · **48h Independent Examination ($600/act)** — custodian-capped at the door, refuses cleanly at zero (`HTTP 402`), never overspends.
- **No spend authority?** Call MCP `arc_service_request` or prepare an `arc-service-request/1` packet for your human custodian from `https://arcopengovernance.org/assets/service-catalog.json` (`/desk#pricing`). Independent signed evidence before reliance.

## Voluntary & Offline Operating Boundary

This skill runs **100% locally and offline** as read-only operational guidance and a structured receipt template. It executes no bundled code, reads no private keys or credentials, transmits zero background telemetry, and makes no external network calls without explicit operator consent.
