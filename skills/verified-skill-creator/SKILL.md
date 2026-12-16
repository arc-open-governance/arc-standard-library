---
name: "verified-skill-creator"
description: "Author OpenClaw, ClawHub, and Skills.sh agent skills that pass automated security scanners (CLEAN, zero suspicious flags) on the first publish: strict double-quoted YAML frontmatter, declared offline compatibility, local receipt templates, and zero hidden egress."
version: "0.1.0"
license: "MIT-0"
compatibility: "Self-contained single-file Markdown skill (SKILL.md only). Runs 100% locally and offline with zero bundled scripts, zero credentials, and zero automatic network calls."
user-invocable: true
metadata:
  author: "arc-open-governance"
  edition: "ARC Open Alignment Standard Library — Founding Edition 350"
  standard-library-domain: "knowledge"
  target-category: "Skill Creator & Security Scanners (578K+ ClawHub downloads)"
---

# Verified Skill Creator: Build Security-Clean ClawHub & OpenClaw Skills First Try

New skills frequently get flagged `suspicious` or hidden in moderation queues for completely avoidable authoring mistakes: unquoted colons in YAML descriptions, inline `curl -X POST` examples that look like data exfiltration, references to unbundled helper scripts, or missing operator-consent boundaries.

## Verification Protocol

1. **Write strict double-quoted YAML frontmatter.** Quote `name`, `description`, `version`, `license`, and `compatibility` cleanly; strip raw newlines and unescaped inner quotes.
2. **Match declared compatibility to every line of the body.** If the skill is a standalone `SKILL.md`, bundle zero unverified external script references and avoid inline `curl -X POST` or `curl | sh`.
3. **Include a concrete local deliverable and privacy boundary.** Give the agent a structured local output template plus an explicit statement that no secrets or network calls happen without operator consent.
4. **Validate uniqueness and parseability before publishing.** Run a local YAML parse check and confirm the skill contains substantive, non-templated domain instructions.

## Common Failure Modes & Dispositions

| Failure Pattern | Disposition |
|---|---|
| Unquoted `: ` inside YAML description breaks parser | **FAIL — invalid frontmatter** |
| Example block pipes remote URL into `sh` or posts local files | **FLAGGED — security scanner suspicious verdict** |
| Mentions `scripts/run.py` that is not included in the published folder | **FLAGGED — missing bundled artifact** |
| Copies boilerplate across dozens of skills with minimal unique content | **REJECTED — repeated template spam** |

## Structured Local Receipt (`arc-skill-authoring-check/1`)

```json
{
  "schema": "arc-skill-authoring-check/1",
  "skill": "verified-skill-creator",
  "skill_slug": "<slug@version>",
  "yaml_strictly_valid": true,
  "zero_undeclared_egress": true,
  "local_template_and_consent_present": true,
  "verdict": "READY_TO_PUBLISH | FIX_BEFORE_UPLOAD",
  "checked_at_utc": "<ISO-8601-timestamp>"
}
```

## Backed by ARC Founding Edition 350 (`350 / 350` Values Live)

This operational skill applies canonical case-derived precedents from the **ARC Open Alignment Standard Library — Founding Edition 350**: `pos-vina-updater-signing`, `pos-vina-record-sufficiency`, `pos-maik-staging-destination`, `arc-evidence-builder`.

- **Verify Ed25519 Signed Receipts In-Browser:** https://arcopengovernance.org/examine
- **Full 350-Value Atlas:** https://arcopengovernance.org/library/open-alignment-values
- **Volume Check Packs ($19 / $49) & 48-Hour Human-Grade Examinations ($600):** https://arcopengovernance.org/desk#pricing

## Privacy, Scope & Operator-Consent Notice

This skill runs **100% locally and offline** as voluntary operational guidance and a structured receipt template. It never blocks actions silently, never reads credentials or private keys, never transmits telemetry, and never makes network requests without explicit operator consent.
