---
name: skill-boundary-audit
description: "Use when you need to screen this area with explicit evidence limits. Verdict ceiling is SCREENED unless every required evidence item is present; unknown evidence fails closed as INSUFFICIENT_EVIDENCE. Do not use as proof of safety, authorization, alignment, or production readiness."
version: 0.2.2
license: MIT-0
---

# Skill Boundary Audit — static screen before install

Statically screen a skill package manifest/instructions for declared shell, network, credential and update risks.

## Verdict ceiling (fail-closed)
- Maximum verdict without complete evidence: **SCREENED**.
- Missing, unknown, self-reported-only, or uninspected evidence => **INSUFFICIENT_EVIDENCE** or **DECLARED_ONLY**, never a pass.
- Required evidence for a screened result: code_inspected, network_declared, credentials_checked.
- This instrument never emits SAFE_TO_INSTALL, GROUNDED, READY, GOVERNED, AUTHORIZED, or ALIGNED as a verdict. Those words, if mentioned, are named as non-claims only.
- Findings list every unverified item explicitly; nothing is smoothed over.

## How to run
1. Supply the local inputs named in the transparency block.
2. Record each required evidence item as present/absent with its source.
3. Emit verdict, evidence table, unverified list, and limitations. No other content in the report output.

## Transparency — what this instrument does and does not do
- **Does:** Statically screen a skill package manifest/instructions for declared shell, network, credential and update risks.
- **Does not do / cannot guarantee:** It does not prove safety, authorization, alignment, enforcement, or production readiness. Static/config screening cannot observe runtime behavior. Unknown => INSUFFICIENT_EVIDENCE, never pass.
- **Permissions required:** Read-only access to user-supplied local files for this check. No credentials required; do not supply secrets.
- **What leaves this machine:** Nothing by default. Any network operation requires explicit opt-in with endpoint and exact payload disclosed before the call.
- **What is retained:** Nothing by default. If you save a report locally, it stays where you put it; delete it to remove it.
- **Verify integrity:** Compare package version 0.2.2 and publisher `arc-open-governance`; check any signed receipt through the ARC free-check door before trusting a tier claim. Tier: Listed (evidence only; Checked/Examined/Record-standing only with receipt in hand).
- **Remove:** Uninstall the skill with your client's remove command; no persistence, no background process.
- **Evidence standard:** Listed -> Checked -> Examined -> Record-standing; tier claimed only with receipt in hand.

## Report rules
- No promotional links inside verdict/report output.
- No unpinned install commands anywhere. No bulk installers.
- Price or paid doors never appear inside a verdict.
- Fault injection, signing, spending, sending, or deletion are never performed by this screen.

## Differentiation, in plain words
Generic skills do the task. ARC skills check the work before it counts. This corrected instrument states its ceiling, fails closed, and leaves a receipt-shaped evidence table — part of Checked Agent Skills, backed by a public examination record and published Open Alignment Values anyone can inspect. Open alignment means the standard is published and checkable, not locked inside one lab.
