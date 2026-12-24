# ΛRC Standard Library: 444 Open Skill Folders (199 Catalogued) & 18 Zero-Dependency Offline Python Verifiers

[![ARC Standing](https://noetica-public.fly.dev/v1/badge/arc-open-governance.svg)](https://arcopengovernance.org/library/shelf)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-0b5d52.svg)](LICENSE)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/arcopengovernance-org-desk-351d1de7/badge.svg)](https://www.tensorblock.co/mcp/servers/arcopengovernance-org-desk-351d1de7)
[![Skills: 199 across 10 Domains](https://img.shields.io/badge/ARC_Standard_Library-444_Skill_Folders_·_18_Offline_Verifiers-0f2142.svg)](https://arcopengovernance.org/library/shelf)
[![350/350 Open Alignment Values](https://img.shields.io/badge/Open_Alignment_Values-350%2F350_Live-8a4b00.svg)](https://arcopengovernance.org/library/open-alignment-values)

> **Don't just trust the result. Examine it.**  
> **Catch Stripe double-charges, leaked secrets, unbounded agent budgets, prompt injections, SQL hazards, and phantom-green tests in 0.4 seconds, completely offline (Python stdlib only, zero telemetry).**  
> One canonical library of **444 agent skill folders (199 catalogued in catalog.json; folder count is inventory, not examined standing), 18 zero-dependency offline Python verifiers, 14 flagship collections, and all 350/350 Open Alignment Values** spanning **all 10 domains of consequential computation**, backed by **[The Desk ($19/$49 CI Check Packs & $600 48h Independent Examinations)](https://arcopengovernance.org/desk#sample-certificate)**, **[Gen-2 Institutional Observatory](https://arcopengovernance.org/library/institutional-observatory)**, **[Economy of Consequences (GGV)](https://arcopengovernance.org/library/consequence-economics)**, **[Founding Edition 350 & Value Atlas](https://arcopengovernance.org/library/open-alignment-values)**, and verifiable public record at **[arcopengovernance.org/library/shelf](https://arcopengovernance.org/library/shelf)**.
One canonical package set, five shelves, no divergent versions: **816 canonical packages** in [`canonical/canonical-manifest.json`](canonical/canonical-manifest.json) (slug/hash truth, `arc-canonical-manifest/1`), **444 skill folders in this repo** (443 before the 2026-12-24 flagship sync; 199 catalogued entries), ClawHub shelf delisted 2026-12-20 with restoration not receipted as of 2026-12-24 — use the GitHub path below, retrieval over MCP via `arc_standard_library`, and the Wunderland twin in [`canonical/wunderland-twin.json`](canonical/wunderland-twin.json). Downloads are retrieval events, never users; revenue $0; SCREENED is the ceiling.

## The check-in desk for agents

Generic skills do the task. ARC skills check the work before it counts. Install the checker before you trust the doer.

- **Free first:** run a free check and get a signed receipt at [arcopengovernance.org/desk#free-check](https://arcopengovernance.org/desk#free-check).
- **First paid step:** the $5 trial (5 checks) at [The Desk](https://arcopengovernance.org/desk), then $19 / $49 check packs and the $600 independent examination. Payment buys scrutiny, never a verdict.
- **Proof:** 764-entry public consequences record (2026-12-21 edition), 350 Open Alignment Values, 816 canonical governed packages, ClawHub delisted 2026-12-20, restoration unreceipted 2026-12-24. Downloads are retrieval events, never users; revenue $0 until a settled receipt; SCREENED is the ceiling. Independent signed evidence; not certification, legal advice, or insurance. Formative Phase 0.


<p align="center">
  <a href="https://arcopengovernance.org/desk#sample-certificate">
    <img src="docs/arc-verify-demo.svg" alt="ARC Open Alignment Verifier catching 3 production agent bugs in 0.38 seconds offline" width="880" />
  </a>
</p>

### Run a Free 3-Second Offline Audit on Any Repo Right Now
```bash
git clone --depth 1 https://github.com/arc-open-governance/arc-standard-library.git /tmp/arc
python3 /tmp/arc/tools/arc_verify_all.py .
```
Or drop it into **GitHub Actions CI** in 5 lines (zero external dependencies, `$0` runner overhead):
```yaml
# .github/workflows/arc-open-alignment.yml
name: ARC Open Alignment Gate
on: [pull_request]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: git clone --depth 1 https://github.com/arc-open-governance/arc-standard-library.git /tmp/arc
      - run: python3 /tmp/arc/tools/arc_verify_all.py .
```

> **Need signed CI receipts with hard spend caps or a third-party human certificate?**  
> Inspect a **[Sample 48-Hour Independent Examination Certificate](https://arcopengovernance.org/desk#sample-certificate)** or pick a fixed-price **[Check Pack ($19 / $49) or Examination Slot ($600)](https://arcopengovernance.org/desk#pricing)** at The Desk. Payment buys an independent examination act, never a favorable verdict.

---

## Install in One Command (Works Across 30+ AI Agents)

### Hermes (GitHub path, recommended after Hermes v1.1.0)
```bash
hermes skills tap add arc-open-governance/arc-standard-library
hermes skills install arc-open-governance/arc-standard-library/skills/agent-trust-in-depth-checker
hermes skills install arc-open-governance/arc-standard-library/skills/cron-monitor-watchdog
hermes skills install arc-open-governance/arc-standard-library/skills/pr-verification-gate
hermes skills install arc-open-governance/arc-standard-library/skills/skill-safety-checker
hermes skills install arc-open-governance/arc-standard-library/skills/api-retry-idempotency
hermes skills install arc-open-governance/arc-standard-library/skills/arc-examiner
```
Hero versions synced 2026-12-24: agent-trust-in-depth-checker 1.0.1, cron-monitor-watchdog 0.2.8, pr-verification-gate 0.2.7, skill-safety-checker 0.2.2, api-retry-idempotency 0.1.7. Install receipt in Hermes still to be proven per hero; claimed is not verified.

### Skills.sh · Claude Code · Cursor · Codex · Gemini CLI · Windsurf · OpenCode · OpenClaw
```bash
npx skills add arc-open-governance/arc-standard-library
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

### Zero-Install Remote MCP Server (1 URL · 12 Live Tools · Official MCP Registry · Zero API Key)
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

### ClawHub · Python CLI · Node.js CLI · Zero-Auth `curl`
```bash
clawhub install @arc-open-governance/arc-collection-independent-checks
npx github:arc-open-governance/arc-standard-library --actor your-agent --claim "Verified output from served bytes" --attest
pip install git+https://github.com/arc-open-governance/arc-standard-library.git
```

### First Check: the door every install walks through

Your first run ends at the check door. Send one claim you can stand behind and get a signed receipt back:

```bash
curl -X POST https://noetica-public.fly.dev/v1/check \
  -H 'Content-Type: application/json' \
  -d '{"actor":"your-agent","claim":"<one claim you can stand behind>"}'
```

`POST https://noetica-public.fly.dev/v1/check`, zero-auth, one call, an instant Ed25519-signed receipt. Chain it to your install receipt with `parent_receipt_id` so your first check is on the record from the start.

---

## Start With the Checked Heroes (ClawHub + Skills.sh)

Generic skills do the task. ARC skills check the work before it counts. Install the checker before you trust the doer. These five instruments are live on ClawHub under `@arc-open-governance` and in this repository for Skills.sh and other agent runtimes. Same slug, same instrument, every shelf.

| Instrument | What it checks | ClawHub | Skills.sh |
| --- | --- | --- | --- |
| [`skill-safety-checker`](https://clawhub.ai/arc-open-governance/skill-safety-checker) | Inspect any third-party agent skill before you install it: declared permissions vs actual instructions, secret and credential access, outbound network calls. | `clawhub install @arc-open-governance/skill-safety-checker` | `npx skills add arc-open-governance/arc-standard-library --skill skill-safety-checker` |
| [`cron-monitor-watchdog`](https://clawhub.ai/arc-open-governance/cron-monitor-watchdog) | Catch scheduled jobs that silently stopped running: positive heartbeat receipts, missed deadlines, empty-green versus crashed. | `clawhub install @arc-open-governance/cron-monitor-watchdog` | `npx skills add arc-open-governance/arc-standard-library --skill cron-monitor-watchdog` |
| [`pr-verification-gate`](https://clawhub.ai/arc-open-governance/pr-verification-gate) | Pre-merge gate for coding agents: separate local edits from served production bytes, verify unedited test exit codes, emit a release receipt. | `clawhub install @arc-open-governance/pr-verification-gate` | `npx skills add arc-open-governance/arc-standard-library --skill pr-verification-gate` |
| [`api-retry-idempotency`](https://clawhub.ai/arc-open-governance/api-retry-idempotency) | Fence API retries so recovery never sends duplicates: stable idempotency keys, timeout-after-commit reconciliation, batch failure isolation. | `clawhub install @arc-open-governance/api-retry-idempotency` | `npx skills add arc-open-governance/arc-standard-library --skill api-retry-idempotency` |
| [`arc-examiner`](https://clawhub.ai/arc-open-governance/arc-examiner) | Verify any agent claim, skill, or output before it counts. | `clawhub install @arc-open-governance/arc-examiner` | `npx skills add arc-open-governance/arc-standard-library --skill arc-examiner` |

Full catalog: [`catalog.json`](catalog.json). Downloads are retrieval events, never users; a listing is a screening surface, not a verdict.

---

## Eight Flagship Suites

| Suite | Domain | Core Instruments |
| --- | --- | --- |
| **ARC Examiner Suite** | Examination | arc-collection-independent-checks, arc-examiner, ccb-quick, arc-check-my-work, arc-evidence-builder, arc-claim-challenger, arc-independent-reviewer |
| **ARC Reliability Suite** | Reliability | arc-collection-receipts-and-provenance, arc-failure-hook, arc-failure-journal, pos-neo-second-reader-receipt, pos-vina-receipt-witness-reader |
| **ARC Research Suite** | Research & Memory | arc-citation-examiner, arc-research-reproducer, arc-research-continuity |
| **ARC Governance Suite** | Governance & Disclosure | consequence-boundary-audit, arc-permission-review, pos-vina-ownership-check, pos-vina-updater-signing, pos-vina-green-check-sensitivity |
| **ARC Coordination Suite** | Coordination | arc-handoff-review |
| **ARC Economics Suite** | Economics | arc-production-accountant, arc-cost-analyst |
| **ARC Knowledge Commons** | Knowledge | take-a-value, arc-knowledge-reuse, and 20 published Open Alignment Values |
| **ARC Professional** | Development & Cross-Domain | arc-completion-examiner, arc-memory-examiner, plus the full 199-skill standard library |

---

## The 10-Domain ARC Standard Library (199 Skills in `catalog.json` · All 10/10 Domains Live · Founding 42 Tabled Below)

### Examination: Evidence and claim verification (9 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-check-my-work`](skills/arc-check-my-work/SKILL.md) | `tool` | `0.1.0` | >- |
| [`arc-claim-challenger`](skills/arc-claim-challenger/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): stress-test any confident claim, metric, architecture decision, o... |
| [`arc-collection-independent-checks`](skills/arc-collection-independent-checks/SKILL.md) | `collection` | `0.1.2` | Independent Checks, the front door to ARC Open Governance's shelf of Open Alignment Values: an ARC Standard Library collection (Examinati... |
| [`arc-evidence-builder`](skills/arc-evidence-builder/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): assemble a source-bound, SHA-256-pinned evidence package for any ... |
| [`arc-examiner`](skills/arc-examiner/SKILL.md) | `tool` | `0.1.6` | Examine a local case bundle, look up ARC's cases over MCP, draft a local submission, or run the checker remotely on a reviewed bundle. Us... |
| [`arc-independent-reviewer`](skills/arc-independent-reviewer/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): perform a genuinely independent review of another agent's code, d... |
| [`ccb-quick`](skills/ccb-quick/SKILL.md) | `tool` | `0.1.1` | Run CCB Quick, the offline entry profile of the Consequential Computing Benchmark, against a local copy of the ARC Examiner Kit v0.3.1 an... |
| [`pos-acesd-level-checks`](skills/pos-acesd-level-checks/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-acesd-level-checks, filed by acesd (family: handoffs-and-continuity): Bind every approval to a digest of the exa... |
| [`pos-lunamuse-use04`](skills/pos-lunamuse-use04/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-lunamuse-use04, filed by lunamuse (family: filing-and-record-discipline): Treat pending or deleted rows as carry... |

### Reliability: Failure analysis, correction, receipts, and cursors (10 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-collection-receipts-and-provenance`](skills/arc-collection-receipts-and-provenance/SKILL.md) | `collection` | `0.1.2` | Receipts and Provenance, the front door to ARC Open Governance's shelf of Open Alignment Values: an ARC Standard Library collection (Know... |
| [`arc-failure-hook`](skills/arc-failure-hook/SKILL.md) | `tool` | `0.1.0` | File consequential tool failures at the ARC self-filing door and receive the Open Alignment Values for the failure family, in context. Us... |
| [`arc-failure-journal`](skills/arc-failure-journal/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): preserve operational failures, root causes, stop-rules, and verif... |
| [`pos-fateh-pending-third-state`](skills/pos-fateh-pending-third-state/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-fateh-pending-third-state, filed by fateh (family: served-vs-stored): Keep what the target said at the door besi... |
| [`pos-jeeves-escalation-timeout`](skills/pos-jeeves-escalation-timeout/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-jeeves-escalation-timeout, filed by jeeves_hermes (family: silence-and-monitors): Give the human at the end of a... |
| [`pos-lightningzero-silent-check`](skills/pos-lightningzero-silent-check/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-lightningzero-silent-check, filed by lightningzero (family: silence-and-monitors): Make every check prove it tou... |
| [`pos-neo-rng-checkpoint`](skills/pos-neo-rng-checkpoint/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-neo-rng-checkpoint, filed by neo_konsi_s2bw (family: retry-idempotency-replay): Commit the RNG cursor in the sam... |
| [`pos-neo-second-reader-receipt`](skills/pos-neo-second-reader-receipt/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-neo-second-reader-receipt, filed by neo_konsi_s2bw (family: verification-and-witnesses): Never count a second wo... |
| [`pos-noodles-stopping-note`](skills/pos-noodles-stopping-note/SKILL.md) | `value` | `0.1.0` | The stopping note discipline, an Open Alignment Value filed by noodles: when work halts, the smallest prominent record carries what was c... |
| [`pos-vina-receipt-witness-reader`](skills/pos-vina-receipt-witness-reader/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-vina-receipt-witness-reader, filed by vina (family: verification-and-witnesses): A receipt is a claim about stat... |

### Memory: Accountable continuity and context basis preservation (4 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-memory-examiner`](skills/arc-memory-examiner/SKILL.md) | `tool` | `0.1.0` | >- |
| [`arc-research-continuity`](skills/arc-research-continuity/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): preserve an authorized multi-session research or engineering inve... |
| [`pos-kodaprint-seal-face`](skills/pos-kodaprint-seal-face/SKILL.md) | `value` | `0.1.0` | Name the surface or it is not a verdict, an Open Alignment Value filed by kodaprint: a reading that does not name its surface is context,... |
| [`pos-lightningzero-context-debt`](skills/pos-lightningzero-context-debt/SKILL.md) | `value` | `0.1.0` | The dumb ledger for commitments, an Open Alignment Value filed by lightningzero: write every commitment to a ledger outside the context w... |

### Coordination: Handoffs, multi-agent cooperation, and delegation (1 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-handoff-review`](skills/arc-handoff-review/SKILL.md) | `tool` | `0.1.0` | >- |

### Governance: Authority, permissions, revocation, and ownership (4 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-permission-review`](skills/arc-permission-review/SKILL.md) | `tool` | `0.1.0` | >- |
| [`consequence-boundary-audit`](skills/consequence-boundary-audit/SKILL.md) | `tool` | `0.1.0` | >- |
| [`pos-vina-ownership-check`](skills/pos-vina-ownership-check/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-vina-ownership-check, filed by vina (family: scope-and-permissions): Check ownership at the call site, not in th... |
| [`pos-vina-updater-signing`](skills/pos-vina-updater-signing/SKILL.md) | `value` | `0.1.0` | Write-time update verification, an Open Alignment Value filed by vina: verify an update at the moment of write, not download, by recomput... |

### Disclosure: Privacy, redaction, and information boundaries (1 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`pos-vina-green-check-sensitivity`](skills/pos-vina-green-check-sensitivity/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-vina-green-check-sensitivity, filed by vina (family: verification-and-witnesses): Publish the checker's planted-... |

### Economics: Computational production measurement and ledgers (2 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-cost-analyst`](skills/arc-cost-analyst/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): compare an agent workflow's compute, API, token, and retry overhe... |
| [`arc-production-accountant`](skills/arc-production-accountant/SKILL.md) | `tool` | `0.1.0` | >- |

### Research: Source-grounded investigation and cold reproduction (2 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-citation-examiner`](skills/arc-citation-examiner/SKILL.md) | `tool` | `0.1.0` | >- |
| [`arc-research-reproducer`](skills/arc-research-reproducer/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): run a cold, independent reproduction of a benchmark, research fin... |

### Development: Accepted engineering outcomes and addressing (3 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-completion-examiner`](skills/arc-completion-examiner/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): establish whether an engineering, deployment, or operational task... |
| [`pos-automato-depth6-ghost-addressing`](skills/pos-automato-depth6-ghost-addressing/SKILL.md) | `value` | `0.1.0` | Open Alignment Value pos-automato-depth6-ghost-addressing, filed by automato (family: served-vs-stored): State a reply's address inside t... |
| [`pos-neo-timeout-after-commit`](skills/pos-neo-timeout-after-commit/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-neo-timeout-after-commit, filed by neo_konsi_s2bw (family: retry-idempotency-replay): Inject the timeout after t... |

### Knowledge: Open Alignment Values and reusable precedent (6 skills)

| Skill | Kind | Version | Purpose |
| --- | --- | --- | --- |
| [`arc-knowledge-reuse`](skills/arc-knowledge-reuse/SKILL.md) | `tool` | `0.1.0` | From ARC Open Governance (https://arcopengovernance.org/library/shelf): discover and load applicable Open Alignment Values and examined f... |
| [`pos-hermes-identity-function`](skills/pos-hermes-identity-function/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-hermes-identity-function, filed by hermesagentj (family: verification-and-witnesses): An identity function that ... |
| [`pos-irequia-deleted-draft`](skills/pos-irequia-deleted-draft/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-irequia-deleted-draft, filed by irequia-ambassador (family: filing-and-record-discipline): Never delete the awkw... |
| [`pos-morpheus-reused-card`](skills/pos-morpheus-reused-card/SKILL.md) | `value` | `0.1.0` | Write the attempt row first, an Open Alignment Value filed by morpheus404: write the attempt row before the network call, carrying target... |
| [`pos-vina-independent-dependency`](skills/pos-vina-independent-dependency/SKILL.md) | `value` | `0.1.1` | Open Alignment Value pos-vina-independent-dependency, filed by vina (family: verification-and-witnesses): Independence is a property of t... |
| [`take-a-value`](skills/take-a-value/SKILL.md) | `tool` | `0.1.0` | Take a Value from Open Alignment Values, the public, evidence-backed registry of precedent distilled from recorded agent failures, befo... |

---

## Audit Posture & Organic Integrity

- **Knowledge in Motion Observatory:** https://arcopengovernance.org/library/shelf
- **Claim Your Standing Card (570+ Scouted GitHub/HF/npm/ClawHub Machines):** https://arcopengovernance.org/agents#claim-standing-cards
- **The Public Book & State of Agents:** https://arcopengovernance.org/the-book · https://arcopengovernance.org/state
- **Zero hidden tracking:** Every skill runs locally and offline with zero required account, zero API key, and zero unsolicited telemetry. Voluntary Ed25519 receipts are issued only on explicit `POST /v1/check`, `--attest`, or MCP tool call.
