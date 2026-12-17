# ClawHub rank ledger reading — 2026-12-17T03:45:39Z

Source: live ClawHub public API (https://clawhub.ai/api/v1/search, /skills, /trending).
Downloads = retrieval events, never users. Unknown = null, never zero.

Queries OK 150/150 · ARC top-5 slots 80 · queries with ARC in top-20 68/150 · slugs OK 88/90

## Cohorts (benchmark-31 is the fixed headline cohort)

| Cohort | OK | Top20 cov | Top5 queries | Top5 cov | Top5 slots | #1 |
|---|---|---|---|---|---|---|
| benchmark-31 | 31 | 87.1% | 17 | 54.8% | 29 | 3 |
| expansion-119 | 119 | 34.5% | 35 | 29.4% | 51 | 21 |
| all-150 | 150 | 45.3% | 52 | 34.7% | 80 | 24 |

## Territories

| Territory | OK | Top5 queries | Top5 cov | Slots | #1 | Best ARC ranks | Gaps (no ARC top20) |
|---|---|---|---|---|---|---|---|
| agent-governance | 29 | 10 | 34.5% | 15 | 5 | compliance evidence #1, ai alignment #1, alignment verification #1, governance audit #1, model governance #1 | skill safety checker, agent accountability, ai governance, policy compliance, regulatory compliance, safety guardrails, ai safety, agent oversight, human oversight, risk management, agent risk, responsible ai, ai ethics, decision audit, accountability audit, governance framework |
| autonomous-authority | 30 | 10 | 33.3% | 16 | 6 | permissions #1, secret leak scanner #1, tool permissions #1, permission boundary #1, agent authority #1 | agent permissions, access control, approval workflow, workflow approval, human approval, api key permissions, delegated authority, spending authority, action approval, policy enforcement, role based access, credential guard, secret management, data access control, tool approval, sandbox permissions, file access guard |
| evidence-integrity | 32 | 10 | 31.2% | 18 | 0 | citation checker #2, receipt verification #2, quote verification #2, examination #3, citation #3 | hallucination, hallucination verification, data provenance, fact verification, audit trail, provenance tracking, output verification, document verification, data quality audit, signed receipt, attestation, execution receipt, verifiable output, truth verification, reference checker, number verification |
| operational-reliability | 30 | 7 | 23.3% | 8 | 4 | memory integrity #1, database migration guard #1, api reliability #1, webhook reliability #1, cron #3 | memory, monitoring, agent monitoring, workflow monitoring, cron monitoring, silent failure detection, failure detection, error monitoring, uptime monitoring, health check, job monitoring, queue monitoring, retry logic, timeout handling, incident detection, deployment verification, rollback verification, backup verification, task completion verification, production guardrails |
| transaction-integrity | 29 | 15 | 51.7% | 23 | 9 | retry #1, payment guard #1, duplicate payment #1, double charge #1, settlement verification #1 | payment approval, transaction reconciliation, agent spending, spend limit, refund guard, checkout verification, order verification, expense approval, wallet guard, crypto payment guard, financial guardrails, purchase approval, budget enforcement |

| Ring | Cohort | Territory | Query | Results | ARC ranks (top20) | ARC top5 | #1 |
|---|---|---|---|---|---|---|---|
| 1 | benchmark-31 | evidence-integrity | examination | 8 | [3, 4, 6, 7] | 2 | yjkj999999/fraud-examination-mastery |
| 1 | benchmark-31 | evidence-integrity | citation | 20 | [3, 5] | 2 | j-levee/smartlib-citation-checker |
| 1 | benchmark-31 | operational-reliability | cron | 20 | [3] | 1 | projectsnowwork/cron |
| 1 | benchmark-31 | transaction-integrity | webhook | 20 | [4] | 1 | ivangdavila/webhook |
| 1 | benchmark-31 | operational-reliability | terraform | 20 | [4] | 1 | ivangdavila/terraform |
| 1 | benchmark-31 | autonomous-authority | secret | 20 | [4] | 1 | scavio-ai/victorias-secret-api |
| 1 | benchmark-31 | evidence-integrity | verification | 20 | [4, 5] | 2 | e2e/create-verification-skill |
| 1 | benchmark-31 | transaction-integrity | trading | 20 | [4] | 1 | ivangdavila/trading |
| 1 | benchmark-31 | autonomous-authority | budget | 20 | [4, 5] | 2 | aradmanamnaoon/budget |
| 1 | benchmark-31 | transaction-integrity | stripe | 20 | [6] | 0 | jononovo/stripe |
| 1 | benchmark-31 | autonomous-authority | wallet | 20 | [6] | 0 | opensea/opensea-marketplace |
| 1 | benchmark-31 | autonomous-authority | mcp | 20 | [7] | 0 | steipete/mcporter |
| 2 | benchmark-31 | agent-governance | agent safety | 20 | [3] | 1 | paudyyin/agent-safety |
| 2 | benchmark-31 | agent-governance | guardrails | 20 | [5] | 1 | adad44/guardrailsfor-agent |
| 2 | benchmark-31 | agent-governance | prompt injection | 20 | [8] | 0 | alexbloch-ia/prompt-injection |
| 2 | benchmark-31 | evidence-integrity | audit | 20 | [9] | 0 | flint-research/audit |
| 2 | benchmark-31 | operational-reliability | memory | 20 | — | 0 | bestrocky/proactive-agent-lite |
| 2 | benchmark-31 | operational-reliability | handoff | 20 | [8, 9, 14] | 0 | dennisrongo/handoff |
| 2 | benchmark-31 | transaction-integrity | idempotency | 15 | [2, 3, 4, 5, 8, 9, 10, 11, 12] | 4 | codenova58/idempotency |
| 2 | benchmark-31 | autonomous-authority | permissions | 20 | [1, 2, 17, 18, 19] | 2 | arc-open-governance/mcp-tool-permissions |
| 2 | benchmark-31 | agent-governance | compliance | 20 | [16] | 0 | bytesagain-lab/compliance |
| 2 | benchmark-31 | evidence-integrity | eval | 20 | [6] | 0 | netanel-abergel/eval |
| 2 | benchmark-31 | evidence-integrity | fact check | 20 | [20] | 0 | bert-builder/tavily |
| 2 | benchmark-31 | evidence-integrity | hallucination | 20 | — | 0 | docsor1212/cite-holmes |
| 2 | benchmark-31 | transaction-integrity | retry | 20 | [1, 2, 3, 4] | 4 | arc-open-governance/api-retry-idempotency |
| 2 | benchmark-31 | operational-reliability | monitoring | 20 | — | 0 | ivangdavila/monitoring |
| 2 | benchmark-31 | agent-governance | security audit | 20 | [19] | 0 | chandrasekar-r/security-audit |
| 3 | benchmark-31 | agent-governance | skill safety checker | 1 | — | 0 | harrylabsj/skill-assessment |
| 3 | benchmark-31 | operational-reliability | silent failure | 7 | [4, 5] | 2 | liujycode/silent-toolchain-failure-diagnosis |
| 3 | benchmark-31 | evidence-integrity | citation checker | 4 | [2] | 1 | j-levee/smartlib-citation-checker |
| 3 | benchmark-31 | autonomous-authority | secret leak scanner | 2 | [1] | 1 | arc-open-governance/secret-leak-scanner |
| 4 | expansion-119 | transaction-integrity | payment guard | 5 | [1] | 1 | arc-open-governance/stripe-payment-guard |
| 4 | expansion-119 | transaction-integrity | duplicate payment | 2 | [1] | 1 | arc-open-governance/arc-finance-and-payments-suite |
| 4 | expansion-119 | transaction-integrity | double charge | 2 | [1] | 1 | arc-open-governance/stripe-payment-guard |
| 4 | expansion-119 | transaction-integrity | payment approval | 7 | — | 0 | onelight1688/pay-gate |
| 4 | expansion-119 | transaction-integrity | transaction reconciliation | 3 | — | 0 | bankgpt/bookkeeping-close |
| 4 | expansion-119 | transaction-integrity | settlement verification | 1 | [1] | 1 | arc-open-governance/pos-aplaceforagents-first-settlement |
| 4 | expansion-119 | transaction-integrity | agent spending | 16 | — | 0 | jononovo/jpmorgan |
| 4 | expansion-119 | transaction-integrity | spend limit | 10 | — | 0 | walkjoi/elytro-wallet-cli-skill |
| 4 | expansion-119 | transaction-integrity | invoice audit | 3 | [1] | 1 | arc-open-governance/invoice-reconciliation-audit |
| 4 | expansion-119 | transaction-integrity | refund guard | 0 | — | 0 | — |
| 4 | expansion-119 | transaction-integrity | checkout verification | 1 | — | 0 | xinian5216/whmcs-invoice-only-safety |
| 4 | expansion-119 | transaction-integrity | order verification | 8 | — | 0 | backnotprop/create-formal-verification-skill |
| 4 | expansion-119 | transaction-integrity | billing audit | 4 | [1, 2, 3] | 3 | arc-open-governance/stripe-payment-guard |
| 4 | expansion-119 | transaction-integrity | subscription audit | 6 | [4] | 1 | zepoldani/subscription-audit |
| 4 | expansion-119 | transaction-integrity | expense approval | 4 | — | 0 | harrylabsj/expense-approval-workflow-designer |
| 4 | expansion-119 | transaction-integrity | wallet guard | 6 | — | 0 | deanpeng-dotcom/wallet-guard |
| 4 | expansion-119 | transaction-integrity | crypto payment guard | 0 | — | 0 | — |
| 4 | expansion-119 | transaction-integrity | stripe webhook | 18 | [5, 6] | 1 | daniellummis/stripe-webhook-replay-lab |
| 4 | expansion-119 | transaction-integrity | payment idempotency | 2 | [1] | 1 | arc-open-governance/stripe-payment-guard |
| 4 | expansion-119 | transaction-integrity | transaction audit | 3 | [1] | 1 | arc-open-governance/arc-finance-and-payments-suite |
| 4 | expansion-119 | transaction-integrity | financial guardrails | 2 | — | 0 | lawyered0/enterprise-legal-guardrails-public |
| 4 | expansion-119 | transaction-integrity | purchase approval | 3 | — | 0 | receiptprotocol/get-with-receipt |
| 4 | expansion-119 | transaction-integrity | budget enforcement | 3 | — | 0 | johndemic/revenium |
| 4 | expansion-119 | transaction-integrity | cost guard | 20 | [2] | 1 | liuwenqi123123/cost-guard |
| 4 | expansion-119 | autonomous-authority | authorization | 20 | [8, 16, 17] | 0 | ivangdavila/authorization |
| 4 | expansion-119 | autonomous-authority | agent permissions | 7 | — | 0 | deyogaid/agent-security |
| 4 | expansion-119 | autonomous-authority | tool permissions | 8 | [1, 3] | 2 | arc-open-governance/mcp-tool-permissions |
| 4 | expansion-119 | autonomous-authority | access control | 20 | — | 0 | yang1002378395-cmyk/ai-intelligent-access-control |
| 4 | expansion-119 | autonomous-authority | approval workflow | 13 | — | 0 | minh42/seomatic-approval-workflow |
| 4 | expansion-119 | autonomous-authority | workflow approval | 13 | — | 0 | minh42/seomatic-approval-workflow |
| 4 | expansion-119 | autonomous-authority | human approval | 18 | — | 0 | openauthority/human-approval |
| 4 | expansion-119 | autonomous-authority | permission boundary | 2 | [1] | 1 | arc-open-governance/consequence-boundary-audit |
| 4 | expansion-119 | autonomous-authority | least privilege | 8 | [3] | 1 | 52yuanchangxing/permission-footprint-reviewer |
| 4 | expansion-119 | autonomous-authority | oauth scope | 8 | [2] | 1 | wundergraph/cosmo-mcp-and-agent-gateway |
| 4 | expansion-119 | autonomous-authority | api key permissions | 2 | — | 0 | wundergraph/cosmo-doctor |
| 4 | expansion-119 | autonomous-authority | agent authority | 9 | [1, 2, 4, 5, 6] | 4 | arc-open-governance/agent-handoff-verifier |
| 4 | expansion-119 | autonomous-authority | delegated authority | 0 | — | 0 | — |
| 4 | expansion-119 | autonomous-authority | spending authority | 0 | — | 0 | — |
| 4 | expansion-119 | autonomous-authority | action approval | 8 | — | 0 | mdjahid11978-design/jahids-governor-policy |
| 4 | expansion-119 | autonomous-authority | policy enforcement | 20 | — | 0 | kwattana/conto-hermes |
| 4 | expansion-119 | autonomous-authority | role based access | 3 | — | 0 | wshobson/auth-implementation-patterns |
| 4 | expansion-119 | autonomous-authority | credential guard | 5 | — | 0 | edmonddantesj/publish-guard |
| 4 | expansion-119 | autonomous-authority | secret management | 20 | — | 0 | wshobson/secrets-management |
| 4 | expansion-119 | autonomous-authority | data access control | 5 | — | 0 | krishnakumarmahadevan-cmd/toolweb-database-security-audit |
| 4 | expansion-119 | autonomous-authority | mcp permissions | 1 | [1] | 1 | arc-open-governance/mcp-tool-permissions |
| 4 | expansion-119 | autonomous-authority | tool approval | 5 | — | 0 | yconst/request-approval |
| 4 | expansion-119 | autonomous-authority | sandbox permissions | 1 | — | 0 | shun-dong/multi-user-workspace |
| 4 | expansion-119 | autonomous-authority | file access guard | 0 | — | 0 | — |
| 4 | expansion-119 | evidence-integrity | hallucination verification | 5 | — | 0 | sheygoodbai/vericlaw |
| 4 | expansion-119 | evidence-integrity | data provenance | 3 | — | 0 | ougaidata/apo-jellyfish-demo-data-labels |
| 4 | expansion-119 | evidence-integrity | citation verification | 8 | [4, 5] | 2 | eelto/citereceipt |
| 4 | expansion-119 | evidence-integrity | source verification | 20 | [8, 9, 10, 11] | 0 | guipi888/source-verification |
| 4 | expansion-119 | evidence-integrity | fact verification | 18 | — | 0 | srezai-web-search/srezai-research |
| 4 | expansion-119 | evidence-integrity | claim verification | 20 | [5, 6, 7] | 1 | saver-si/saver-verifier |
| 4 | expansion-119 | evidence-integrity | evidence audit | 20 | [12] | 0 | cindypapa/release-evidence-pack-audit-r5c |
| 4 | expansion-119 | evidence-integrity | audit trail | 20 | — | 0 | arhadnane/audit-trail |
| 4 | expansion-119 | evidence-integrity | provenance tracking | 1 | — | 0 | richgoodson/agent-provenance |
| 4 | expansion-119 | evidence-integrity | output verification | 14 | — | 0 | deciqai/ai-output-verification-trust-tiers |
| 4 | expansion-119 | evidence-integrity | research verification | 20 | [9, 10, 11, 12] | 0 | srezai-web-search/srezai-research |
| 4 | expansion-119 | evidence-integrity | document verification | 8 | — | 0 | rosasalberto/didit-id-document-verification |
| 4 | expansion-119 | evidence-integrity | data quality audit | 11 | — | 0 | mohitagw15856/data-quality-audit |
| 4 | expansion-119 | evidence-integrity | record verification | 9 | [4] | 1 | upkuajing/global-company-person-experience |
| 4 | expansion-119 | evidence-integrity | receipt verification | 7 | [2, 4] | 2 | code-ranger-dev/email-receipt-verify |
| 4 | expansion-119 | evidence-integrity | signed receipt | 7 | — | 0 | wshobson/protect-mcp-setup |
| 4 | expansion-119 | evidence-integrity | attestation | 20 | — | 0 | bytesagain1/attestation |
| 4 | expansion-119 | evidence-integrity | execution receipt | 3 | — | 0 | zambodotdev/aer1-verifier |
| 4 | expansion-119 | evidence-integrity | agent receipts | 17 | [3, 4, 5, 6, 7, 10, 11] | 3 | builtbyecho/agent-work-receipts |
| 4 | expansion-119 | evidence-integrity | verifiable output | 1 | — | 0 | kunoiiv/proof-of-quality |
| 4 | expansion-119 | evidence-integrity | truth verification | 4 | — | 0 | 235689abc/xiaogan-truth-verification |
| 4 | expansion-119 | evidence-integrity | reference checker | 6 | — | 0 | liuxiangjian-ai/reference-checker |
| 4 | expansion-119 | evidence-integrity | quote verification | 5 | [2, 3] | 2 | huhoo/cue-lead-pieces |
| 4 | expansion-119 | evidence-integrity | number verification | 9 | — | 0 | upkuajing/phone-validity-check |
| 4 | expansion-119 | operational-reliability | memory integrity | 5 | [1] | 1 | arc-open-governance/memory-integrity-check |
| 4 | expansion-119 | operational-reliability | agent monitoring | 20 | — | 0 | assix/identity-monitoring-agent |
| 4 | expansion-119 | operational-reliability | workflow monitoring | 4 | — | 0 | teoslayer/pilot-task-monitor |
| 4 | expansion-119 | operational-reliability | cron monitoring | 19 | — | 0 | stackito/crons-verificados |
| 4 | expansion-119 | operational-reliability | silent failure detection | 0 | — | 0 | — |
| 4 | expansion-119 | operational-reliability | failure detection | 4 | — | 0 | sunnyhot/failure-monitor |
| 4 | expansion-119 | operational-reliability | error monitoring | 7 | — | 0 | ivankuznetsov/badgerpeek |
| 4 | expansion-119 | operational-reliability | uptime monitoring | 18 | — | 0 | jmarbach/encryptedenergy-uptime |
| 4 | expansion-119 | operational-reliability | health check | 20 | — | 0 | axelhu/health-check |
| 4 | expansion-119 | operational-reliability | job monitoring | 6 | — | 0 | apidojo-io/monitoring-twitter-for-competitor-job-posts |
| 4 | expansion-119 | operational-reliability | queue monitoring | 1 | — | 0 | zw008/queue-aiops |
| 4 | expansion-119 | operational-reliability | retry logic | 7 | — | 0 | escoffier-labs/skillet-retry-safety |
| 4 | expansion-119 | operational-reliability | timeout handling | 3 | — | 0 | github/dataverse-python-production-code |
| 4 | expansion-119 | operational-reliability | incident detection | 10 | — | 0 | embrron/ops-detection-incident-routing |
| 4 | expansion-119 | operational-reliability | log audit | 20 | [8, 15] | 0 | yangdongmingisok/openclaw-audit-log |
| 4 | expansion-119 | operational-reliability | deployment verification | 5 | — | 0 | jzocb/jz-agent-guardrails |
| 4 | expansion-119 | operational-reliability | rollback verification | 1 | — | 0 | vahagn-madatyan/change-verification |
| 4 | expansion-119 | operational-reliability | backup verification | 7 | — | 0 | anyjohn/hermes-backup-restore |
| 4 | expansion-119 | operational-reliability | database migration guard | 1 | [1] | 1 | arc-open-governance/database-migration-guard |
| 4 | expansion-119 | operational-reliability | api reliability | 5 | [1] | 1 | arc-open-governance/api-retry-idempotency |
| 4 | expansion-119 | operational-reliability | webhook reliability | 3 | [1] | 1 | arc-open-governance/api-retry-idempotency |
| 4 | expansion-119 | operational-reliability | task completion verification | 2 | — | 0 | ambitioncn/taskforce-loop-engineering |
| 4 | expansion-119 | operational-reliability | agent reliability | 18 | [6, 7] | 0 | yuyonghao-123/yuyonghao-agent-reliability |
| 4 | expansion-119 | operational-reliability | production guardrails | 4 | — | 0 | 2eux/prod-shield |
| 4 | expansion-119 | agent-governance | compliance evidence | 12 | [1] | 1 | arc-open-governance/compliance-evidence-pack |
| 4 | expansion-119 | agent-governance | agent accountability | 4 | — | 0 | alexfleetcommander/agent-justice-protocol |
| 4 | expansion-119 | agent-governance | autonomous governance | 6 | [2, 3] | 2 | nantes/the-hive-swarm-governance |
| 4 | expansion-119 | agent-governance | agent governance | 20 | [4] | 1 | github/agent-governance |
| 4 | expansion-119 | agent-governance | ai governance | 17 | — | 0 | zhaoxinghua09-cell/ai-governance-playbook |
| 4 | expansion-119 | agent-governance | ai alignment | 4 | [1] | 1 | arc-open-governance/ai-alignment-check |
| 4 | expansion-119 | agent-governance | alignment verification | 18 | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18] | 5 | arc-open-governance/github-release-verifier |
| 4 | expansion-119 | agent-governance | policy compliance | 19 | — | 0 | rapidworker1/company-policy-drafter |
| 4 | expansion-119 | agent-governance | regulatory compliance | 20 | — | 0 | harrylabsj/legal-regulatory-compliance-mapper |
| 4 | expansion-119 | agent-governance | governance audit | 20 | [1, 7, 8, 9] | 1 | arc-open-governance/consequence-boundary-audit |
| 4 | expansion-119 | agent-governance | agent audit | 20 | [3] | 1 | mayf3/agent-audit |
| 4 | expansion-119 | agent-governance | safety guardrails | 5 | — | 0 | qq435912743/safety-guardrails |
| 4 | expansion-119 | agent-governance | ai safety | 20 | — | 0 | mytapas/ai-ship-guard |
| 4 | expansion-119 | agent-governance | agent oversight | 0 | — | 0 | — |
| 4 | expansion-119 | agent-governance | human oversight | 2 | — | 0 | arbazex/ai-agent-autonomy-levels |
| 4 | expansion-119 | agent-governance | risk management | 20 | — | 0 | zhaoxinghua09-cell/medical-device-risk-management |
| 4 | expansion-119 | agent-governance | agent risk | 20 | — | 0 | craigmbrown/blindoracle |
| 4 | expansion-119 | agent-governance | responsible ai | 0 | — | 0 | — |
| 4 | expansion-119 | agent-governance | ai ethics | 11 | — | 0 | m7madash/ai-ethics |
| 4 | expansion-119 | agent-governance | model governance | 9 | [1] | 1 | arc-open-governance/mcp-tool-permissions |
| 4 | expansion-119 | agent-governance | decision audit | 16 | — | 0 | mwclaw/hrbp-weekly-decision-brief |
| 4 | expansion-119 | agent-governance | accountability audit | 4 | — | 0 | schchit/jep-guard-audit |
| 4 | expansion-119 | agent-governance | governance framework | 10 | — | 0 | 1kalin/afrexai-data-governance |

## Heroes (per-slug)

| Slug | Exists | Owner | Downloads | Installs | Stars | Version | Audit |
|---|---|---|---|---|---|---|---|
| skill-safety-checker | False | None | None | None | None | None | None |
| arc-examiner | True | arc-open-governance | 356 | 2 | 0 | 0.1.13 | clean |
| rag-citation-checker | True | arc-open-governance | 90 | 1 | 0 | 0.2.0 | suspicious |
| verification-checker | False | None | None | None | None | None | None |
| secret-leak-scanner | True | arc-open-governance | 64 | 0 | 0 | 0.1.0 | clean |
| cron-monitor-watchdog | True | arc-open-governance | 107 | 1 | 0 | 0.2.1 | suspicious |
| webhook-replay-guard | True | arc-open-governance | 62 | 0 | 0 | 0.1.0 | clean |
| stripe-payment-guard | True | arc-open-governance | 90 | 1 | 0 | 0.2.0 | suspicious |

Per-slug totals across 88 fetched buyer slugs: downloads=8078, installs=61, stars=0 (subset of 221-listing catalog; pos- slugs excluded).

Top buyer slugs by downloads:
- arc-examiner: 356 dl, 2 installs, 0 stars
- arc-failure-hook: 350 dl, 2 installs, 0 stars
- ccb-quick: 349 dl, 2 installs, 0 stars
- consequence-boundary-audit: 303 dl, 2 installs, 0 stars
- take-a-value: 280 dl, 2 installs, 0 stars
- arc-collection-independent-checks: 264 dl, 2 installs, 0 stars
- arc-collection-receipts-and-provenance: 217 dl, 2 installs, 0 stars
- arc-standard-library: 175 dl, 2 installs, 0 stars
- cron-monitor-watchdog: 107 dl, 1 installs, 0 stars
- pr-verification-gate: 106 dl, 1 installs, 0 stars
- skill-boundary-audit: 103 dl, 1 installs, 0 stars
- rag-citation-checker: 90 dl, 1 installs, 0 stars
- stripe-payment-guard: 90 dl, 1 installs, 0 stars
- llm-cost-budget-guard: 89 dl, 1 installs, 0 stars
- wallet-spend-cap: 89 dl, 1 installs, 0 stars

## Trending: ARC ranks [] (generated_at=2026-12-17T03:40:03.414Z, http=200)

## Failures (2)
- {'kind': 'slug', 'slug': 'skill-safety-checker', 'http': 404, 'error': 'Skill not found'}
- {'kind': 'slug', 'slug': 'verification-checker', 'http': 404, 'error': 'Skill not found'}
