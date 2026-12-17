# VoltAgent awesome-openclaw-skills — Exact PR Payloads (final, staged)
Repo: https://github.com/VoltAgent/awesome-openclaw-skills
Released Ricky 2026-12-16. **Not yet submitted by Seat 2** — submission is
an external PR; executor confirms CONTRIBUTING + category headings live
at submission and reads ClawScan status per hero first (hard precondition:
never assert Clean until read live; paste status + date into PR).
Rules honored: ClawHub link, ≤10-word description, clean security status,
**no crypto/finance entries — stripe-payment-guard / wallet heroes
EXCLUDED from this list** (distribute via desk/GitHub). One batched PR
preferred (single publisher, one category story); split per-skill only if
maintainers ask.

## Entries (exact lines; insert under confirmed category headings)
Format follows awesome-list convention; executor matches repo's exact
line format at submission without changing descriptions.

### Security
- [skill-safety-checker](https://clawhub.ai/arc-open-governance/skill-safety-checker) - Check any skill before installing; signed safety receipt.
- [secret-leak-scanner](https://clawhub.ai/arc-open-governance/secret-leak-scanner) - Scan agent output for leaked secrets before sending.
- [webhook-replay-guard](https://clawhub.ai/arc-open-governance/webhook-replay-guard) - Verify webhook signatures, block replays, receipt events.
- [mcp-tool-permissions](https://clawhub.ai/arc-open-governance/mcp-tool-permissions) - Audit MCP tool permissions before granting agent access.
- [agent-safety-check](https://clawhub.ai/arc-open-governance/agent-safety-check) - Pre-flight safety check before consequential agent actions.

### Verification / Research (confirm heading name live)
- [arc-examiner](https://clawhub.ai/arc-open-governance/arc-examiner) - Independent examination of agent work, receipted standing.
- [rag-citation-checker](https://clawhub.ai/arc-open-governance/rag-citation-checker) - Verify citations resolve and support every claim.

### Automation / Monitoring (confirm heading name live)
- [cron-monitor-watchdog](https://clawhub.ai/arc-open-governance/cron-monitor-watchdog) - Catch scheduled jobs that silently did nothing.

Word counts: 8/8/7/8/7/7/7/7 — all ≤10. ClawHub URL pattern
`clawhub.ai/{owner}/{slug}` to be verified live per hero before submit
(owner handle on record: arc-open-governance); correct URL if pattern
differs, do not guess in diff.

## Exact PR title
Add 8 Checked Agent Skills by ARC Open Governance (security/verification)

## Exact PR body
```markdown
Adds 8 skills from ARC Open Governance — "Checked Agent Skills":
generic skills do the task; these check the work before it counts.
Each returns evidence with an Ed25519-signed receipt, backed by a
public 556-entry examination record (261 contributors) and 350
published Open Alignment Values.

| Skill | ClawHub | Security status |
|---|---|---|
| skill-safety-checker | https://clawhub.ai/arc-open-governance/skill-safety-checker | {live ClawScan status + date} |
| arc-examiner | https://clawhub.ai/arc-open-governance/arc-examiner | {live ClawScan status + date} |
| rag-citation-checker | https://clawhub.ai/arc-open-governance/rag-citation-checker | {live ClawScan status + date} |
| secret-leak-scanner | https://clawhub.ai/arc-open-governance/secret-leak-scanner | {live ClawScan status + date} |
| webhook-replay-guard | https://clawhub.ai/arc-open-governance/webhook-replay-guard | {live ClawScan status + date} |
| mcp-tool-permissions | https://clawhub.ai/arc-open-governance/mcp-tool-permissions | {live ClawScan status + date} |
| agent-safety-check | https://clawhub.ai/arc-open-governance/agent-safety-check | {live ClawScan status + date} |
| cron-monitor-watchdog | https://clawhub.ai/arc-open-governance/cron-monitor-watchdog | {live ClawScan status + date} |

Security posture: read-only by default, scoped permissions, no
credential reads, no secret values printed or uploaded, outbound
domains limited to public listing/source fetches and (only on explicit
user action) arcopengovernance.org receipt doors. Public source:
{repo_url}. Free signed check: https://arcopengovernance.org/desk#free-check
Record: https://arcopengovernance.org/consequences

No crypto/finance entries in this PR. Happy to split per-skill or
adjust categories to maintainer preference.
```

## Submission checklist (executor)
1. Heroes live on ClawHub with face-block v2 + correct categories (not `other`).
2. ClawScan/audit Pass/Clean read live per hero; fill table, date it.
3. Verify each ClawHub URL resolves; verify category headings in repo.
4. Read CONTRIBUTING; match line format exactly.
5. Submit once; report PR URL + receipt back to Seat 2 / Ricky.
Also staged after VoltAgent: LinklyAI best-skills, skillvetai, llmbase
roundup pitches (manifesto short claim + hero table); skills.sh/npm/MCP
Registry cross-listing from one GitHub source (reach funneling back to
logged-in ClawHub installs; skills.sh installs don't count on ClawHub).
