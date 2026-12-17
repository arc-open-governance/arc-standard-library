#!/usr/bin/env bash
# ClawHub deploy — Ricky release 2026-12-16. Run on seat WITH publisher auth for @arc-open-governance.
# Order: remediation P0->P1->P2, heroes/wave1 (35), wave2 (10). Flagships excluded: experience layer mapping existing listings, no duplicates.
set -u
cd "$(dirname "$0")"
BIN="${CLAWHUB_BIN:-$PWD/.clawhub-cli/bin/clawhub}"
[ -x "$BIN" ] || BIN="$(command -v clawhub || true)"
[ -n "$BIN" ] || { echo "clawhub CLI missing: npm i -g clawhub"; exit 2; }
DRY="${DRY_RUN:-0}"; FAIL=0; OK=0
if [ "$DRY" != 1 ]; then "$BIN" whoami || { echo "NOT LOGGED IN — run: clawhub login (publisher account for arc-open-governance)"; exit 3; }; fi
pub(){ slug="$1"; path="$2"; name="$3"; cats="$4"; topics="$5"; ver="${6:-}";
 args=(skill publish "$path" --slug "$slug" --owner arc-open-governance --name "$name" --json);
 [ -n "$cats" ] && args+=(--categories "$cats"); [ -n "$topics" ] && args+=(--topics "$topics"); [ -n "$ver" ] && args+=(--version "$ver");
 [ "$DRY" = 1 ] && args+=(--dry-run);
 echo "== $slug"; if "$BIN" "${args[@]}"; then OK=$((OK+1)); else FAIL=$((FAIL+1)); echo "FAIL $slug"; fi; }
verify(){ slug="$1"; curl -s -A Mozilla/5.0 "https://clawhub.ai/api/v1/skills/$slug" -o /tmp/ch-detail.json -w "detail $slug %{http_code}\n"; curl -s -A Mozilla/5.0 "https://clawhub.ai/api/v1/skills/$slug/scan" | head -c 600; echo; }
# --- remediation 16 ---
pub skill-boundary-audit remediation/skill-boundary-audit 'Skill Boundary Audit' '' '' 0.2.2
pub pr-verification-gate remediation/pr-verification-gate 'Pr Verification Gate' '' '' 0.2.2
pub wallet-spend-cap remediation/wallet-spend-cap 'Wallet Spend Cap' '' '' 0.2.1
pub rag-citation-checker remediation/rag-citation-checker 'Rag Citation Checker' '' '' 0.2.1
pub agent-guardrails-audit remediation/agent-guardrails-audit 'Agent Guardrails Audit' '' '' 0.1.1
pub security-boundary-scan remediation/security-boundary-scan 'Security Boundary Scan' '' '' 0.1.1
pub mcp-tool-permissions remediation/mcp-tool-permissions 'Mcp Tool Permissions' '' '' 0.2.1
pub stripe-payment-guard remediation/stripe-payment-guard 'Stripe Payment Guard' '' '' 0.2.1
pub llm-cost-budget-guard remediation/llm-cost-budget-guard 'Llm Cost Budget Guard' '' '' 0.2.1
pub cron-monitor-watchdog remediation/cron-monitor-watchdog 'Cron Monitor Watchdog' '' '' 0.2.2
pub take-a-value remediation/take-a-value 'Take A Value' '' '' 0.1.9
pub testing-phantom-green-audit remediation/testing-phantom-green-audit 'Testing Phantom Green Audit' '' '' 0.1.1
pub ai-alignment-check remediation/ai-alignment-check 'Ai Alignment Check' '' '' 0.1.1
pub sql-query-safety-check remediation/sql-query-safety-check 'Sql Query Safety Check' '' '' 0.1.1
pub agent-safety-check remediation/agent-safety-check 'Agent Safety Check' '' '' 0.1.1
pub docker-security-audit remediation/docker-security-audit 'Docker Security Audit' '' '' 0.1.1
# --- heroes + wave1 35 ---
pub arc-examiner skills/arc-examiner 'Examination Checker — verify any agent claim, skill, or output before it counts' verification,agent-tools examination,audit,receipts,evidence,independent-check ''
pub cron-monitor-watchdog skills/cron-monitor-watchdog 'Cron Monitor Watchdog — catch scheduled jobs that silently stopped running' reliability,monitoring cron,scheduling,silent-failure,watchdog,uptime ''
pub rag-citation-checker skills/rag-citation-checker 'Citation Checker — every citation resolves and actually supports the claim' verification,research citation,fact-check,hallucination,rag,sources ''
pub secret-leak-scanner skills/secret-leak-scanner 'Secret Leak Scanner — find leaked keys and secrets before someone else does' security,development secrets,credential-leak,scanning,disclosure,pre-commit ''
pub skill-safety-checker skills/skill-safety-checker 'Skill Safety Checker — check any skill before you install it' security,agent-tools skill-audit,supply-chain,permissions,verification,safety ''
pub stripe-payment-guard skills/stripe-payment-guard 'Stripe Payment Guard — no agent payment without approval, limits, and a receipt' finance,security stripe,payments,approval,spend-limits,guardrails ''
pub verification-checker skills/verification-checker 'Verification Checker — prove agent output is true, complete, and actually done' verification,agent-tools verification,task-completion,eval,receipts,quality ''
pub webhook-replay-guard skills/webhook-replay-guard 'Webhook Replay Guard — stop replayed and forged webhooks from acting twice' security,reliability webhook,replay,idempotency,signature,api-security ''
pub agent-task-completion-verifier skills/agent-task-completion-verifier 'Agent Task Completion Verifier — done means done, with evidence' verification,agent-tools task-completion,verification,evidence,agents ''
pub api-response-verifier skills/api-response-verifier 'API Response Verifier — prove an API returned what it promised' verification,development api,verification,contract,reliability ''
pub benchmark-result-verifier skills/benchmark-result-verifier 'Benchmark Result Verifier — prove a benchmark number before you quote it' verification,research benchmark,eval,reproducibility,evidence ''
pub chart-data-audit skills/chart-data-audit 'Chart Data Audit — the chart matches the underlying data' verification,data charts,data,visualization,audit ''
pub citation-verifier skills/citation-verifier 'Citation Verifier — catch invented sources before you publish' verification,research citation,references,fact-check,publishing ''
pub code-claim-verifier skills/code-claim-verifier 'Code Claim Verifier — '"'"'tests pass'"'"' actually proven' verification,development code,tests,evidence,review ''
pub csv-data-validator skills/csv-data-validator 'CSV Data Validator — prove a CSV is what it claims to be' verification,data csv,validation,data-quality ''
pub data-quality-audit skills/data-quality-audit 'Data Quality Audit — nulls, dupes, and silent truncation, caught' verification,data data-quality,audit,validation,datasets ''
pub dependency-vulnerability-audit skills/dependency-vulnerability-audit 'Dependency Vulnerability Audit — know what your agent stack carries' security,development dependencies,vulnerabilities,supply-chain,audit ''
pub eval-harness-audit skills/eval-harness-audit 'Eval Harness Audit — is your eval measuring what you think?' verification,agent-tools eval,benchmark,measurement,quality ''
pub fact-check-agent-output skills/fact-check-agent-output 'Fact-Check Agent Output — verify agent answers against sources' verification,research fact-check,verification,agent-output,sources ''
pub hallucination-checker skills/hallucination-checker 'Hallucination Checker — flag claims with no source' verification,research hallucination,fact-check,claims,sources ''
pub independent-second-opinion skills/independent-second-opinion 'Independent Second Opinion — a second reader before consequential acts' verification,agent-tools second-opinion,review,risk,evidence ''
pub json-schema-verifier skills/json-schema-verifier 'JSON Schema Verifier — prove payloads match the contract' verification,development json,schema,validation,api ''
pub license-compliance-checker skills/license-compliance-checker 'License Compliance Checker — use it legally, prove it' verification,development licenses,compliance,open-source,audit ''
pub link-rot-checker skills/link-rot-checker 'Link Rot Checker — dead links in docs and reports, found' verification,research links,docs,citations,maintenance ''
pub meeting-notes-verifier skills/meeting-notes-verifier 'Meeting Notes Verifier — decisions and actions vs the transcript' verification,productivity meetings,notes,transcript,accountability ''
pub model-output-regression-check skills/model-output-regression-check 'Model Output Regression Check — catch quality drops after a change' verification,agent-tools regression,eval,model-output,quality ''
pub number-claim-checker skills/number-claim-checker 'Number Claim Checker — arithmetic and denominators in reports' verification,data numbers,metrics,arithmetic,evidence ''
pub pdf-extraction-verifier skills/pdf-extraction-verifier 'PDF Extraction Verifier — extracted text matches the document' verification,data pdf,extraction,documents,fidelity ''
pub prompt-version-audit skills/prompt-version-audit 'Prompt Version Audit — which prompt produced this output?' verification,agent-tools prompts,versioning,reproducibility,audit ''
pub quote-verifier skills/quote-verifier 'Quote Verifier — quoted text actually appears in the source' verification,research quotes,fact-check,sources,evidence ''
pub research-report-audit skills/research-report-audit 'Research Report Audit — check a report before decisions ride on it' verification,research research,audit,evidence,reports ''
pub source-credibility-checker skills/source-credibility-checker 'Source Credibility Checker — weigh a source before you lean on it' verification,research sources,credibility,evidence,research ''
pub summary-fidelity-checker skills/summary-fidelity-checker 'Summary Fidelity Checker — summary vs source, nothing invented' verification,research summary,fidelity,sources,claims ''
pub test-coverage-audit skills/test-coverage-audit 'Test Coverage Audit — phantom-green hunter' verification,development tests,coverage,quality,audit ''
pub translation-accuracy-check skills/translation-accuracy-check 'Translation Accuracy Check — meaning survives translation' verification,research translation,accuracy,language,fidelity ''
# --- wave2 10 ---
pub transaction-reconciliation skills-wave2/transaction-reconciliation 'Transaction Reconciliation — prove every charge matches a record, flag the ones that don'"'"'t' finance,verification reconciliation,payments,ledger,audit,transaction-integrity ''
pub agent-accountability skills-wave2/agent-accountability 'Agent Accountability — prove which agent did what, under whose authority' governance,agent-tools accountability,audit-trail,authority,receipts,agent-governance ''
pub data-provenance skills-wave2/data-provenance 'Data Provenance — trace where this data came from and what changed it' verification,data provenance,lineage,evidence,audit,data-integrity ''
pub hallucination-verification skills-wave2/hallucination-verification 'Hallucination Verification — grade each claim against its source, upgrade nothing' verification,agent-tools hallucination,fact-check,evidence,claims,verification ''
pub workflow-approval skills-wave2/workflow-approval 'Workflow Approval — no consequential step runs without a recorded human yes' governance,agent-tools approval,workflow,human-in-the-loop,authority,guardrails ''
pub agent-spending skills-wave2/agent-spending 'Agent Spending Guard — cap what your agent can spend, receipt every dollar' finance,governance spending,budget,caps,authority,transaction-integrity ''
pub authorization skills-wave2/authorization 'Authorization Checker — deny by default, allow only what policy actually grants' security,governance authorization,permissions,least-privilege,policy,authority ''
pub payment-approval skills-wave2/payment-approval 'Payment Approval Guard — no payment without approval, limit, and receipt' finance,governance payment-approval,payments,authority,receipts,transaction-integrity ''
pub evidence-backed-policy-enforcement skills-wave2/evidence-backed-policy-enforcement 'Evidence-Backed Policy Enforcement — policy fires only when the evidence is in hand' governance,verification policy-enforcement,evidence,governance,compliance,open-alignment ''
pub production-deployment-verification skills-wave2/production-deployment-verification 'Production Deployment Verification — deployed means live and proven, not just shipped' reliability,verification deployment,verification,production,reliability,release ''
echo "published_ok=$OK failed=$FAIL dry_run=$DRY"
if [ "$DRY" != 1 ]; then for s in skill-boundary-audit skill-safety-checker arc-examiner transaction-reconciliation; do verify "$s"; done; fi
[ "$FAIL" = 0 ]
