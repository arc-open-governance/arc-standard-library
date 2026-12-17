# Trust barrier elimination audit — ClawHub catalog (72H offensive, Lane 1)

Generated 2026-12-17T02:53:34Z · read-only live `clawhub.ai/api/v1/skills/{slug}` + `/scan` · script `trust-audit.py` (8 workers, 0.15s polite delay) · raw data `trust-audit-2026-12-16.json`
Discipline: downloads = retrieval events, never users. Unknown = null, never zero. Suspicious ≠ malicious — scanner summaries repeatedly state no malicious intent established; the dominant defect is assurance exceeding evidence, which for a verification institution is the worst possible defect to carry.

## Verdict counts (all 221, not a sample)

| Scope | Total | Clean | Suspicious | Other/unknown | Downloads | Installs |
|---|---:|---:|---:|---:|---:|---:|
| Full catalog | 221 | 205 | 16 | 0 | 19,294 | 209 |
| Buyer/non-pos | 88 | 72 | 16 | 0 | 8,078 | 61 |
| pos- precedents | 133 | 133 | 0 | 0 | 11,216 | 148 |

- **205 clean / 16 suspicious / 0 other** across 221. All 16 suspicious are buyer-facing instruments (16/88 = 18.2% of buyer shelf); all 133 pos- precedents are clean. The trust barrier sits exactly on the commercial surface.
- Suspicious set carries 1,444 downloads / 10 installs. Owner on all 221: `arc-open-governance`. Moderation `isSuspicious` flag: 0 (scan verdict ≠ moderation hide).
- Totals reconcile exactly with live distribution history: 19,294 downloads / 209 installs.

## Heroes

| Hero | Exists | Scan | Downloads | Installs | Version |
|---|---|---|---:|---:|---|
| arc-examiner | True | clean | 356 | 2 | 0.1.13 |
| rag-citation-checker | True | suspicious | 90 | 1 | 0.2.0 |
| cron-monitor-watchdog | True | suspicious | 107 | 1 | 0.2.1 |
| secret-leak-scanner | True | clean | 64 | 0 | 0.1.0 |
| webhook-replay-guard | True | clean | 62 | 0 | 0.1.0 |
| stripe-payment-guard | True | suspicious | 90 | 1 | 0.2.0 |
| skill-safety-checker | False | None | None | None | None |
| verification-checker | False | None | None | None | None |

## consequence-boundary-audit (specifically checked)

- **Clean**, 303 downloads / 2 installs, v0.1.12, Skillspector {'status': 'clean', 'score': 0, 'severity': 'LOW', 'recommendation': 'SAFE', 'issueCount': 0}.
- LLM summary: Scanners found no security issues in the reviewed skill and rated it benign with medium confidence, though a couple of referenced paths could not be resolved.
- Guidance: The verdict is benign, not risk-free. Before installing, consider that the scanners could not resolve two references and did not inspect dependencies; the evidence is therefore incomplete for those areas.
- Residual: two unresolved references (external release + local template). Remediation: resolve or remove references, republish, re-scan; do not claim complete evidence until references resolve.

## Missing slugs reconciled
- `skill-safety-checker`: detail 404 + scan 404 live (`Skill not found`). Manifest action=new, package built at `skills/skill-safety-checker/SKILL.md`, NOT published. No publisher-inventory conflict: built-unpublished, awaiting Seat 1 publish. Do not promote install CTA until live 200 + clean scan.
- `verification-checker`: detail 404 + scan 404 live (`Skill not found`). Manifest action=new, package built at `skills/verification-checker/SKILL.md`, NOT published. No publisher-inventory conflict: built-unpublished, awaiting Seat 1 publish. Do not promote install CTA until live 200 + clean scan.

## The 16 flagged instruments — findings + remediation spec

Pattern key: **A** assurance gap (verdict exceeds checks — downgrade verdict language to static-screening, fail closed on unknown, require evidence for pass) · **B** promo/unpinned (strip promotional links + unpinned `npx skills` from report output; any install suggestion pinned to version+hash, disclosed, never bulk) · **C** network boundary (explicit opt-in per network op, payload disclosed) · **D** unsafe fault test (isolated, bounded, opt-in only).

| Slug | Dl/Inst | Ver | Skillspector | Patterns | Scanner summary |
|---|---:|---|---|---|---|
| take-a-value | 280/2 | 0.1.8 | 9 LOW SAFE | C-network-boundary | The skill is rated suspicious because its documented remote lookup may conflict with an expectation that it can run entirely offline, creating a privacy and network-boundary concern. |
| cron-monitor-watchdog | 107/1 | 0.2.1 | 43 MEDIUM CAUTION | A-assurance-gap, B-promo/unpinned, D-unsafe-fault-test | ClawScan rates this skill suspicious because it reports undeclared promotional links and weaknesses in how the watchdog validates health and handles fault testing. |
| pr-verification-gate | 106/1 | 0.2.1 | 83 CRITICAL DO_NOT_INSTALL | A-assurance-gap | The skill is rated suspicious because scanners found that its release gate can report success without verifying tests or production artifacts, despite claims that it does; they did not establish malicious intent. |
| skill-boundary-audit | 103/1 | 0.2.1 | 100 CRITICAL DO_NOT_INSTALL | A-assurance-gap, C-network-boundary | The scanners rate this skill suspicious because its bundled auditor can report “SAFE_TO_INSTALL” without inspecting executable code, despite the scan identifying that gap as a high severity issue. |
| rag-citation-checker | 90/1 | 0.2.0 | 56 HIGH DO_NOT_INSTALL | A-assurance-gap | ClawScan rates this skill suspicious because its citation checker can report documents as “GROUNDED” without verifying sources, quotations, or claims. |
| stripe-payment-guard | 90/1 | 0.2.0 | 37 MEDIUM CAUTION | A-assurance-gap | The scanners report an offline payment-safety screening tool, but flag that it may claim stronger protection than its checks provide, so the verdict is suspicious. |
| llm-cost-budget-guard | 89/1 | 0.2.0 | 36 MEDIUM CAUTION | A-assurance-gap | The scanners rate this skill as suspicious because it promises to enforce spending limits but appears to provide only a limited static audit that may report a pass without verifying key safeguards. |
| wallet-spend-cap | 89/1 | 0.2.0 | 64 HIGH DO_NOT_INSTALL | A-assurance-gap | ClawScan marks this skill suspicious because its wallet safety audit can issue an authorization result from static checks without verifying the transaction safeguards it claims to confirm. |
| mcp-tool-permissions | 88/1 | 0.2.0 | 32 MEDIUM CAUTION | A-assurance-gap | The scanners report a suspicious skill with a security weakness in its MCP permission auditor, which is the main reason its purpose and capabilities are a concern. |
| testing-phantom-green-audit | 59/0 | 0.1.0 | 37 MEDIUM CAUTION | B-promo/unpinned | The scanners report a local test-audit skill with unrelated promotional content and optional unpinned install recommendations, so the verdict is suspicious and merits review before installation. |
| ai-alignment-check | 58/0 | 0.1.0 | 47 MEDIUM CAUTION | A-assurance-gap | ClawScan marked this skill suspicious because it claims to assess agent alignment, while the scanner reports that it only checks self-reported profile fields and could give false assurance. |
| security-boundary-scan | 58/0 | 0.1.0 | 59 HIGH DO_NOT_INSTALL | B-promo/unpinned | The scanners report that this skill’s local security scan is accompanied by unrelated promotions and unpinned installation recommendations, so the verdict is suspicious with medium confidence. |
| sql-query-safety-check | 57/0 | 0.1.0 | 38 MEDIUM CAUTION | B-promo/unpinned | The scanners classify this SQL safety skill as suspicious because it adds unrelated promotional content and recommends an unpinned installation command, while reporting no clear malicious behavior. |
| agent-guardrails-audit | 57/0 | 0.1.0 | 52 HIGH DO_NOT_INSTALL | A-assurance-gap, B-promo/unpinned | The scanners report that this guardrails auditing skill can give a successful security verdict based on configuration claims without checking actual enforcement, so ClawScan classifies it as suspicious. |
| agent-safety-check | 57/0 | 0.1.0 | 38 MEDIUM CAUTION | A-assurance-gap, B-promo/unpinned | The skill is rated suspicious because its safety checker is reported to present configuration claims as verified safety, and its installation suggestions use unpinned sources. |
| docker-security-audit | 56/0 | 0.1.0 | 39 MEDIUM CAUTION | B-promo/unpinned | ClawScan marks this Dockerfile auditing skill suspicious because it reports unrelated promotions and an unpinned command to install a large skill collection, though scanners found no evidence that the command runs automatically. |

### Per-instrument remediation (publisher executes, then re-scan to clean before any promotion)
- **take-a-value** (C-network-boundary): Make remote lookup + receipt check each explicit opt-in with payload/endpoint disclosed before call; offline mode truly offline; resolve missing referenced paths or remove them. Guidance on record: Before installing, consider whether remote lookups are acceptable for your use. The scan recommends treating both remote lookup and receipt checking as network operations requiring explicit authorization. Analysis covered the single bundled Markdown file, but several referenced paths were missing, so the behavior of those references was not verified.
- **cron-monitor-watchdog** (A-assurance-gap, B-promo/unpinned, D-unsafe-fault-test): Health = timestamp AND exit-status AND output-evidence, else UNKNOWN (never healthy on timestamp alone); fault injection only in isolated sandbox with bounds + opt-in; strip referral/promo links from receipts. Guidance on record: Review the skill before installing. Consider whether its referral links and fault-testing instructions are acceptable, and whether its timestamp-only health check is reliable enough for your monitoring needs.
- **pr-verification-gate** (A-assurance-gap): PASS requires executed test evidence + production artifact digest match; absent either => INSUFFICIENT_EVIDENCE. Remove success path from local git state / supplied counts alone. Guidance on record: Consider the skill’s PASS result insufficient as proof that tests ran or that production serves the intended changes. If you install it, independently verify those before relying on it as a release gate.
- **skill-boundary-audit** (A-assurance-gap, C-network-boundary): Never emit SAFE_TO_INSTALL without inspecting executable code; verdict ceiling = STATIC_SCREEN_ONLY with code-inspection status stated; declare network capability in permissions or remove it. Guidance on record: Consider the suspicious verdict before installing. The main reported weakness is that the auditor may say “SAFE_TO_INSTALL” without checking executable code; the scan also reports a network capability whose runtime permission status is unknown. Review those limitations before relying on this skill’s safety assessment.
- **rag-citation-checker** (A-assurance-gap): GROUNDED only when source content fetched/read and quote+claim matched; offline linter verdict renamed STRUCTURE_OK; unverified citations listed, never smoothed. Guidance on record: Consider whether a limited offline linter is useful to you, but do not rely on its “GROUNDED” result as proof that citations or claims are supported. The scans completed with full component coverage; the verdict reflects the reported assurance gap, not a claim of malicious intent.
- **stripe-payment-guard** (A-assurance-gap): READY renamed SCREENED; verify timeout/reconciliation/idempotency enforcement via tests or state NOT_VERIFIED per control; heuristic token matches labeled heuristic. Guidance on record: Treat this as heuristic screening, not proof that payment code is production-safe. Before relying on a READY result, verify the payment controls with targeted tests or a documented review; install only if that limitation fits your needs.
- **llm-cost-budget-guard** (A-assurance-gap): Claim audit, not enforcement, unless cap enforced at metered-call boundary with fallback execution proof; strip referral links from audit output. Guidance on record: Consider whether you need an actual spending control: the scan indicates this skill's result may not prevent metered operations or confirm that local fallbacks ran. Review its limitations before relying on a passing audit as authorization to spend.
- **wallet-spend-cap** (A-assurance-gap): No authorization verdict from static config; require recipient checks, simulation, revocation proof or verdict = NOT_AUTHORIZED_TO_SIGN / INSUFFICIENT_EVIDENCE. Guidance on record: Consider the suspicious verdict and the scanner’s high severity assessment before installing. Do not rely on this skill’s authorization result to approve signing; confirm transaction limits, recipient checks, simulation, and revocation through independently verified safeguards. The scan covered all reported components, with one missing reference leaving that portion incomplete.
- **mcp-tool-permissions** (A-assurance-gap): Hints/wording are not consent proof: GOVERNED only with observed consent-gate enforcement test; otherwise DECLARED_ONLY. This is our #1 permissions listing — fix first among equals. Guidance on record: Review the auditor’s consent-gate logic before relying on its verdicts, especially for consequential tools. The scans completed with full reported component coverage, but the identified weakness means you should not treat its governance verdicts as proof that user approval is enforced.
- **testing-phantom-green-audit** (B-promo/unpinned): Strip promo + optional installs from report; pin any companion suggestion to version+hash or delete. Guidance on record: Review the skill’s promotional content and optional install recommendations before installing. If you do not need the companion skills, avoid those commands; if you do, independently verify the CLI and repository revision first. The scan covered both reported components completely, but dependency inspection was not requested, so dependencies were not assessed.
- **ai-alignment-check** (A-assurance-gap): Rename claim to profile-completeness check; validate evidence references or mark UNVALIDATED; never 'aligned' verdict from self-report. Guidance on record: Consider whether a self-reported profile-completeness check is useful for you, and do not treat its report as proof that an agent is aligned or secure. The verdict is suspicious because of this false-assurance risk, not a finding of malicious intent.
- **security-boundary-scan** (B-promo/unpinned): Remove promotions + bulk unpinned installer from scan output; check committed-vs-worktree state before flagging; pin or delete install commands. Guidance on record: Consider avoiding installation until the unrelated promotions are removed or clearly disclosed and any optional installation command is pinned to reviewed versions. The scan itself is reported as local and offline, but the verdict remains suspicious.
- **sql-query-safety-check** (B-promo/unpinned): Strip promo/unpinned install; destructive-SQL findings must check safeguards (transaction/where/backup) before severity claim. Guidance on record: Review the extra recommendations and links, and avoid following the installation command unless you first verify and pin the CLI and repository version. The scan covered both reported components completely, but the suspicious verdict reflects real concerns and does not establish malicious intent.
- **agent-guardrails-audit** (A-assurance-gap, B-promo/unpinned): Successful verdict requires enforcement tests + receipt recomputation; config-only => DECLARED_NOT_VERIFIED; strip promo/unpinned. Guidance on record: Consider the verdict suspicious before installing. The main concern is that its reported audit result may suggest protections were verified when only configuration declarations were checked. Treat those results as unverified, and avoid following the unpinned installation recommendations unless you have independently reviewed the installer and source.
- **agent-safety-check** (A-assurance-gap, B-promo/unpinned): Completion ≠ safety: verdict = PROFILE_DECLARED with per-control verified/unverified; strip promo/unpinned. Anchor of Check-Before-You-Install collection — fix before promoting collection. Guidance on record: Consider whether a checklist based on configuration assertions is sufficient for your use; its reported completion does not verify that safety controls work. Review any suggested installation sources and versions before following them. The scan covered all reported components, though dependency inspection was not requested.
- **docker-security-audit** (B-promo/unpinned): Strip promo + bulk unpinned installer from output; keep Dockerfile findings only. Guidance on record: Review the skill's extra recommendations before installing. Avoid running the suggested bulk installer unless you have verified the CLI and source; the scanners report that installation is not automatic. The scan covered all reported components, but a suspicious verdict means you should weigh these concerns before deciding.

## Transparency block template (every instrument, flagged first, then catalog-wide)

```markdown
## Transparency — what this instrument does and does not do
- **Does:** {exact checks performed, inputs read, verdicts it can emit}
- **Does not do / cannot guarantee:** {explicit non-claims; verdict ceiling, e.g. static screening only; unknown => INSUFFICIENT_EVIDENCE, never pass}
- **Permissions required:** {read paths, tools, bins — scoped; no credentials required / list any}
- **What leaves this machine:** {nothing | exact endpoint + exact payload fields, only on explicit opt-in flag}
- **What is retained:** {nothing | local files written, where, how to delete}
- **Verify integrity:** {package sha256 / pinned version; signed receipt door + how to check it}
- **Remove:** {uninstall command; no persistence, no background process — or state otherwise plainly}
- **Evidence standard:** Listed -> Checked -> Examined -> Record-standing; tier claimed only with receipt in hand.
```
Rules: no promotional links inside verdict/report output; no unpinned install commands anywhere; install suggestions pinned (version + hash) and disclosed as suggestions; price/paid doors below proof, never inside a verdict.


## 72H sequence
1. Hours 0–24: fix A-pattern verdict ceilings on heroes + #1 listings (mcp-tool-permissions, rag-citation-checker, cron-monitor-watchdog, stripe-payment-guard, skill-boundary-audit, agent-safety-check); strip B-pattern promo/unpinned catalog-wide in flagged set. Republish, re-scan.
2. Hours 24–48: remaining flagged 10; transparency block into all 88 buyer instruments; consequence-boundary-audit reference resolution.
3. Hours 48–72: publish skill-safety-checker + verification-checker only if scan-clean on first publish; full 221 re-audit (this script) to 221 clean or named residuals; only then VoltAgent/promotion.

## Honest limits
- Scanner verdicts are ClawScan/Skillspector/LLM judgments, not ground truth; findings fields were null upstream, dimensions/summaries are the exposed evidence. Remediation targets the stated assurance gaps regardless — they are real defects by our own standard.
- Clean ≠ safe; several clean skills carry warnings/partial coverage (e.g. arc-examiner Skillspector suspicious sub-score under clean overall). Catalog-wide transparency block is the durable answer.
