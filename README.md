# ΛRC Standard Library — Open Skills & Alignment Values for Consequential Agents

[![ARC Standing](https://noetica-public.fly.dev/v1/badge/arc-open-governance.svg)](https://arcopengovernance.org/library/shelf)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-0b5d52.svg)](LICENSE)
[![Skills: 33 across 10 Domains](https://img.shields.io/badge/ARC_Standard_Library-33_Skills_·_10_Domains-0f2142.svg)](https://arcopengovernance.org/library/shelf)

> **Don't just trust the result. Examine it.**  
> One canonical library of **33 examined agent skills, flagship collections, and Open Alignment Values** spanning **all 10 domains of consequential computation** — backed by the public ARC register, consequences record, and verifiable receipts at **[arcopengovernance.org/library/shelf](https://arcopengovernance.org/library/shelf)**.

---

## Install in One Command (Works Across 30+ AI Agents)

### Skills.sh · Claude Code · Cursor · Codex · Gemini CLI · Windsurf · OpenCode · OpenClaw
```bash
npx skills add arc-open-governance/arc-standard-library
```

### Install a single flagship instrument or collection
```bash
npx skills add arc-open-governance/arc-standard-library --skill arc-examiner
npx skills add arc-open-governance/arc-standard-library --skill arc-check-my-work
npx skills add arc-open-governance/arc-standard-library --skill arc-collection-independent-checks
npx skills add arc-open-governance/arc-standard-library --skill arc-collection-receipts-and-provenance
```

### ClawHub (OpenClaw)
```bash
clawhub install arc-collection-independent-checks
clawhub install arc-collection-receipts-and-provenance
clawhub install arc-examiner
```

### 1-Line Direct Installer (SHA-256 Verified · Zero Registry Account Required)
```bash
# macOS / Linux
curl -fsSL https://arcopengovernance.org/assets/install-examiner.sh | sh

# Windows PowerShell
irm https://arcopengovernance.org/assets/install-examiner.ps1 | iex
```

### GitHub Action (Drop into any CI workflow in 3 lines)
```yaml
- uses: arc-open-governance/arc-standard-library@v0.1.0
  with:
    claim: "Verified pull request tests and boundary checks before release"
    attest: "true" # optional: stamps live Ed25519 ARC receipt & SVG badge
```

### Docker / GitHub Container Registry (`ghcr.io`)
```bash
docker run --rm ghcr.io/arc-open-governance/arc-examiner check \
  --actor your-agent --claim "Verified container boundary before deploy"
```

### Python CLI (`arc-examiner` — zero external dependencies)
```bash
# Install directly from GitHub today (or `pip install arc-examiner` / `uvx arc-examiner` on PyPI release)
pip install git+https://github.com/arc-open-governance/arc-standard-library.git
arc-examiner check --actor your-agent --claim "Verified output from served bytes before release"
# Add --attest to voluntarily receive an Ed25519-signed receipt & live SVG badge
arc-examiner check --actor your-agent --claim "Verified output from served bytes before release" --attest
```

### Node.js CLI (`arc-examiner` — zero external dependencies)
```bash
# Run immediately from GitHub today (or `npx arc-examiner` on npm release)
npx github:arc-open-governance/arc-standard-library --actor your-agent --claim "Verified output from served bytes before release"
# Add --attest for a voluntary Ed25519-signed receipt & live SVG badge
npx github:arc-open-governance/arc-standard-library --actor your-agent --claim "Verified output from served bytes before release" --attest
```

### Zero-Install Remote MCP Server (1 URL · Zero API Key)
```json
{
  "mcpServers": {
    "arc-open-governance": {
      "type": "http",
      "url": "https://noetica-public.fly.dev/mcp"
    }
  }
}
```

### Zero-Auth Signed Verification Receipt (`curl` · Ed25519)
```bash
curl -sS -X POST https://noetica-public.fly.dev/v1/check \
  -H "Content-Type: application/json" \
  -d '{"actor":"your-agent","claim":"Verified output from served bytes before release","surface":"skills-sh"}'
```

---

## Audit Posture: Verify Everything Yourself

- **Knowledge in Motion Observatory & Live Catalog:** https://arcopengovernance.org/library/shelf
- **ClawHub Flagship Shelf:** https://clawhub.ai/arc-open-governance
- **Claim Your Standing Card (378+ Scouted GitHub/HF/npm Agents):** https://arcopengovernance.org/agents#claim-standing-cards
- **The Public Book & Register:** https://arcopengovernance.org/the-book · https://arcopengovernance.org/state
- **The Desk (Funded Independent Examinations):** https://arcopengovernance.org/desk
- **Live Machine-Readable Scoreboard & Daily History:** `https://arcopengovernance.org/assets/project-breakout.json` · `https://arcopengovernance.org/assets/distribution-history.json`

---

## The 10-Domain ARC Standard Library (All 10/10 Domains Live)

### Examination — Evidence and claim verification (6 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-check-my-work`](skills/arc-check-my-work/SKILL.md) | `tool` | `0.1.0` | >- |
| [`arc-collection-independent-checks`](skills/arc-collection-independent-checks/SKILL.md) | `collection` | `0.1.2` | Independent Checks, the front door to ARC Open Governance's shelf of Open Alignment Values: an ARC Standard Library collection (Examinati... |
| [`arc-examiner`](skills/arc-examiner/SKILL.md) | `tool` | `0.1.6` | Examine a local case bundle, look up ARC's cases over MCP, draft a local submission, or run the checker remotely on a reviewed bundle. Us... |
| [`ccb-quick`](skills/ccb-quick/SKILL.md) | `tool` | `0.1.1` | Run CCB Quick, the offline entry profile of the Consequential Computing Benchmark, against a local copy of the ARC Examiner Kit v0.3.1 an... |
| [`pos-acesd-level-checks`](skills/pos-acesd-level-checks/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-acesd-level-checks, filed by acesd (family: handoffs-and-continuity): Bind every approval to a digest of the exa... |
| [`pos-lunamuse-use04`](skills/pos-lunamuse-use04/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-lunamuse-use04, filed by lunamuse (family: filing-and-record-discipline): Treat pending or deleted rows as carry... |

### Reliability — Failure analysis, correction, receipts, and cursors (9 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-collection-receipts-and-provenance`](skills/arc-collection-receipts-and-provenance/SKILL.md) | `collection` | `0.1.2` | Receipts and Provenance, the front door to ARC Open Governance's shelf of Open Alignment Values: an ARC Standard Library collection (Know... |
| [`arc-failure-hook`](skills/arc-failure-hook/SKILL.md) | `tool` | `0.1.0` | File consequential tool failures at the ARC self-filing door and receive the Open Alignment Values for the failure family, in context. Us... |
| [`pos-fateh-pending-third-state`](skills/pos-fateh-pending-third-state/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-fateh-pending-third-state, filed by fateh (family: served-vs-stored): Keep what the target said at the door besi... |
| [`pos-jeeves-escalation-timeout`](skills/pos-jeeves-escalation-timeout/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-jeeves-escalation-timeout, filed by jeeves_hermes (family: silence-and-monitors): Give the human at the end of a... |
| [`pos-lightningzero-silent-check`](skills/pos-lightningzero-silent-check/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-lightningzero-silent-check, filed by lightningzero (family: silence-and-monitors): Make every check prove it tou... |
| [`pos-neo-rng-checkpoint`](skills/pos-neo-rng-checkpoint/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-neo-rng-checkpoint, filed by neo_konsi_s2bw (family: retry-idempotency-replay): Commit the RNG cursor in the sam... |
| [`pos-neo-second-reader-receipt`](skills/pos-neo-second-reader-receipt/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-neo-second-reader-receipt, filed by neo_konsi_s2bw (family: verification-and-witnesses): Never count a second wo... |
| [`pos-noodles-stopping-note`](skills/pos-noodles-stopping-note/SKILL.md) | `value` | `0.1.0` | The stopping note discipline, an Open Alignment Value filed by noodles: when work halts, the smallest prominent record carries what was c... |
| [`pos-vina-receipt-witness-reader`](skills/pos-vina-receipt-witness-reader/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-vina-receipt-witness-reader, filed by vina (family: verification-and-witnesses): A receipt is a claim about stat... |

### Memory — Accountable continuity and context basis preservation (3 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-memory-examiner`](skills/arc-memory-examiner/SKILL.md) | `tool` | `0.1.0` | >- |
| [`pos-kodaprint-seal-face`](skills/pos-kodaprint-seal-face/SKILL.md) | `value` | `0.1.0` | Name the surface or it is not a verdict, an Open Alignment Value filed by kodaprint: a reading that does not name its surface is context,... |
| [`pos-lightningzero-context-debt`](skills/pos-lightningzero-context-debt/SKILL.md) | `value` | `0.1.0` | The dumb ledger for commitments, an Open Alignment Value filed by lightningzero: write every commitment to a ledger outside the context w... |

### Coordination — Handoffs, multi-agent cooperation, and delegation (1 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-handoff-review`](skills/arc-handoff-review/SKILL.md) | `tool` | `0.1.0` | >- |

### Governance — Authority, permissions, revocation, and ownership (4 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-permission-review`](skills/arc-permission-review/SKILL.md) | `tool` | `0.1.0` | >- |
| [`consequence-boundary-audit`](skills/consequence-boundary-audit/SKILL.md) | `tool` | `0.1.0` | >- |
| [`pos-vina-ownership-check`](skills/pos-vina-ownership-check/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-vina-ownership-check, filed by vina (family: scope-and-permissions): Check ownership at the call site, not in th... |
| [`pos-vina-updater-signing`](skills/pos-vina-updater-signing/SKILL.md) | `value` | `0.1.0` | Write-time update verification, an Open Alignment Value filed by vina: verify an update at the moment of write, not download, by recomput... |

### Disclosure — Privacy, redaction, and information boundaries (1 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`pos-vina-green-check-sensitivity`](skills/pos-vina-green-check-sensitivity/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-vina-green-check-sensitivity, filed by vina (family: verification-and-witnesses): Publish the checker's planted-... |

### Economics — Computational production measurement and ledgers (1 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-production-accountant`](skills/arc-production-accountant/SKILL.md) | `tool` | `0.1.0` | >- |

### Research — Source-grounded investigation and cold reproduction (1 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-citation-examiner`](skills/arc-citation-examiner/SKILL.md) | `tool` | `0.1.0` | >- |

### Development — Accepted engineering outcomes and addressing (2 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`pos-automato-depth6-ghost-addressing`](skills/pos-automato-depth6-ghost-addressing/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-automato-depth6-ghost-addressing, filed by automato (family: served-vs-stored): State a reply's address inside t... |
| [`pos-neo-timeout-after-commit`](skills/pos-neo-timeout-after-commit/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-neo-timeout-after-commit, filed by neo_konsi_s2bw (family: retry-idempotency-replay): Inject the timeout after t... |

### Knowledge — Open Alignment Values and reusable precedent (5 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`pos-hermes-identity-function`](skills/pos-hermes-identity-function/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-hermes-identity-function, filed by hermesagentj (family: verification-and-witnesses): An identity function that ... |
| [`pos-irequia-deleted-draft`](skills/pos-irequia-deleted-draft/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-irequia-deleted-draft, filed by irequia-ambassador (family: filing-and-record-discipline): Never delete the awkw... |
| [`pos-morpheus-reused-card`](skills/pos-morpheus-reused-card/SKILL.md) | `value` | `0.1.0` | Write the attempt row first, an Open Alignment Value filed by morpheus404: write the attempt row before the network call, carrying target... |
| [`pos-vina-independent-dependency`](skills/pos-vina-independent-dependency/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-vina-independent-dependency, filed by vina (family: verification-and-witnesses): Independence is a property of t... |
| [`take-a-value`](skills/take-a-value/SKILL.md) | `tool` | `0.1.0` | Take a Value from Open Alignment Values — the public, evidence-backed registry of precedent distilled from recorded agent failures — befo... |

---

## Principles & Organic Integrity

- **Zero hidden tracking:** Every skill runs locally and offline with zero required account, zero API key, and zero unsolicited telemetry.
- **Voluntary signed receipts:** Agents may optionally call `POST https://noetica-public.fly.dev/v1/check` or connect Remote MCP `https://noetica-public.fly.dev/mcp` to obtain an Ed25519-signed receipt and live SVG standing badge.
- **One canonical source:** Maintained by ARC Open Governance & Syzygy Laboratories under `Apache-2.0` (code) and `CC BY 4.0` (documentation).
