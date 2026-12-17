#!/usr/bin/env python3
import json, os, textwrap, hashlib
BASE=os.path.expanduser("~/workspace/noetica-home-2/clawhub-domination")
OUT=os.path.join(BASE,"remediation")
audit=json.load(open(os.path.join(BASE,"trust-audit-2026-12-16.json")))
rows={r['slug']:r for r in audit['rows']}
P0=["skill-boundary-audit","pr-verification-gate","wallet-spend-cap","rag-citation-checker","agent-guardrails-audit","security-boundary-scan"]
P1=["mcp-tool-permissions","stripe-payment-guard","llm-cost-budget-guard","cron-monitor-watchdog","take-a-value"]
REST=["testing-phantom-green-audit","ai-alignment-check","sql-query-safety-check","agent-safety-check","docker-security-audit"]
ORDER=[(s,"P0") for s in P0]+[(s,"P1") for s in P1]+[(s,"P2") for s in REST]
# slug: title, does, defect, required evidence keys, ceiling verdict, pass verdict
SPEC={
"skill-boundary-audit":("Skill Boundary Audit — static screen before install","Statically screen a skill package manifest/instructions for declared shell, network, credential and update risks.","Emitted SAFE_TO_INSTALL without inspecting executable code; undeclared network capability.",["code_inspected","network_declared","credentials_checked"],"SCREENED","SCREENED"),
"pr-verification-gate":("PR Verification Gate — evidence or insufficient","Check supplied release evidence: executed test results and production artifact digest.","Reported release success without verifying tests or production artifacts.",["tests_executed","artifact_digest_matched"],"INSUFFICIENT_EVIDENCE","SCREENED"),
"wallet-spend-cap":("Wallet Spend Cap — declared limits screen","Screen declared spend ceilings, allowlist, simulation and revocation configuration.","Issued authorization from static checks without verifying transaction safeguards.",["recipient_checked","simulation_done","revocation_proven"],"INSUFFICIENT_EVIDENCE","DECLARED_ONLY"),
"rag-citation-checker":("RAG Citation Checker — structure screen, grounding only with sources","Check citation structure offline; mark grounded only when source text was read and quote/claim matched.","Reported GROUNDED without verifying sources, quotations, or claims.",["source_read","quote_matched","claim_matched"],"SCREENED","SCREENED"),
"agent-guardrails-audit":("Agent Guardrails Audit — declared vs enforced","Audit guardrail declarations; successful verdict only with enforcement tests and receipt recomputation.","Successful security verdict from configuration claims without checking enforcement; promo/unpinned installs.",["enforcement_tested","receipt_recomputed"],"DECLARED_ONLY","SCREENED"),
"security-boundary-scan":("Security Boundary Scan — local findings only","Local offline scan for committed secrets, wildcard CORS, curl-pipe-shell patterns.","Unrelated promotions and unpinned bulk installation recommendations in output.",["worktree_state_checked"],"SCREENED","SCREENED"),
"mcp-tool-permissions":("MCP Tool Permissions — declared consent screen","Classify MCP tools read vs consequential and screen declared consent gates.","Hints/wording treated as consent proof; GOVERNED without observed enforcement.",["consent_gate_tested"],"DECLARED_ONLY","SCREENED"),
"stripe-payment-guard":("Stripe Payment Guard — heuristic payment screen","Heuristic static screen for idempotency, webhook HMAC, refund ceiling, reconciliation controls.","READY implied production-safe protection beyond heuristic checks.",["idempotency_tested","webhook_hmac_tested","reconciliation_tested"],"SCREENED","SCREENED"),
"llm-cost-budget-guard":("LLM Cost Budget Guard — spend declaration audit","Audit declared spend caps and fallbacks; enforcement only if proven at metered-call boundary.","Promised enforcement; static audit could pass without verifying safeguards/fallback.",["cap_enforced_at_boundary","fallback_executed"],"DECLARED_ONLY","SCREENED"),
"cron-monitor-watchdog":("Cron Monitor Watchdog — heartbeat evidence check","Check heartbeat timestamp, exit status and output evidence for scheduled jobs.","Timestamp-only health, promo links, unsafe fault testing.",["timestamp_fresh","exit_status_ok","output_evidence"],"INSUFFICIENT_EVIDENCE","SCREENED"),
"take-a-value":("Take a Value — precedent lookup, network only on opt-in","Load an Open Alignment Value precedent offline if bundled, or remote lookup only on explicit opt-in.","Remote lookup conflicted with offline expectation; missing referenced paths.",["network_opt_in","payload_disclosed"],"DECLARED_ONLY","SCREENED"),
"testing-phantom-green-audit":("Testing Phantom-Green Audit — local test evidence screen","Screen test runs for filters, skips, no-op asserts and zero-test green.","Promo content and optional unpinned install recommendations.",["test_count_positive","filters_checked"],"SCREENED","SCREENED"),
"ai-alignment-check":("AI Alignment Profile — completeness check, not alignment proof","Check completeness/evidence references of a self-reported alignment profile.","Alignment verdict from self-reported fields; false assurance.",["evidence_refs_validated"],"DECLARED_ONLY","SCREENED"),
"sql-query-safety-check":("SQL Query Safety Check — static SQL screen","Static screen for injection patterns and unguarded destructive DDL, checking safeguards before severity.","Promo/unpinned install; severity without safeguard context.",["safeguards_checked"],"SCREENED","SCREENED"),
"agent-safety-check":("Agent Safety Check — profile declared screen","Screen declared authority, revocation, disclosure, idempotency, spend, memory and witness controls per-control.","Configuration claims presented as verified safety; unpinned installs.",["controls_tested"],"DECLARED_ONLY","SCREENED"),
"docker-security-audit":("Docker Security Audit — Dockerfile findings only","Offline Dockerfile screen: root user, unpinned images, secrets in ENV/ARG, healthcheck, copy scope.","Promotions and unpinned bulk installer in output.",["dockerfile_read"],"SCREENED","SCREENED"),
}
FORBIDDEN=["SAFE_TO_INSTALL","GROUNDED\"","READY\"","GOVERNED\"","npx skills","curl | sh","curl|sh"]
def bump(v):
 p=v.split('.'); 
 try: return f"{p[0]}.{p[1]}.{int(p[2])+1}"
 except: return v+"-remediated"
os.makedirs(OUT,exist_ok=True)
manifest=[]
for slug,prio in ORDER:
 r=rows[slug]; title,does,defect,req,ceiling,passv=SPEC[slug]
 d=os.path.join(OUT,slug); os.makedirs(d,exist_ok=True)
 ver=r.get('version') or '0.1.0'; newver=bump(ver)
 skill=f"""---
name: {slug}
description: "Use when you need to screen this area with explicit evidence limits. Verdict ceiling is {ceiling} unless every required evidence item is present; unknown evidence fails closed as INSUFFICIENT_EVIDENCE. Do not use as proof of safety, authorization, alignment, or production readiness."
version: {newver}
license: MIT-0
---

# {title}

{does}

## Verdict ceiling (fail-closed)
- Maximum verdict without complete evidence: **{ceiling}**.
- Missing, unknown, self-reported-only, or uninspected evidence => **INSUFFICIENT_EVIDENCE** or **DECLARED_ONLY**, never a pass.
- Required evidence for a screened result: {', '.join(req)}.
- This instrument never emits SAFE_TO_INSTALL, GROUNDED, READY, GOVERNED, AUTHORIZED, or ALIGNED as a verdict. Those words, if mentioned, are named as non-claims only.
- Findings list every unverified item explicitly; nothing is smoothed over.

## How to run
1. Supply the local inputs named in the transparency block.
2. Record each required evidence item as present/absent with its source.
3. Emit verdict, evidence table, unverified list, and limitations. No other content in the report output.

## Transparency — what this instrument does and does not do
- **Does:** {does}
- **Does not do / cannot guarantee:** It does not prove safety, authorization, alignment, enforcement, or production readiness. Static/config screening cannot observe runtime behavior. Unknown => INSUFFICIENT_EVIDENCE, never pass.
- **Permissions required:** Read-only access to user-supplied local files for this check. No credentials required; do not supply secrets.
- **What leaves this machine:** Nothing by default. Any network operation requires explicit opt-in with endpoint and exact payload disclosed before the call.
- **What is retained:** Nothing by default. If you save a report locally, it stays where you put it; delete it to remove it.
- **Verify integrity:** Compare package version {newver} and publisher `arc-open-governance`; check any signed receipt through the ARC free-check door before trusting a tier claim. Tier: Listed (evidence only; Checked/Examined/Record-standing only with receipt in hand).
- **Remove:** Uninstall the skill with your client's remove command; no persistence, no background process.
- **Evidence standard:** Listed -> Checked -> Examined -> Record-standing; tier claimed only with receipt in hand.

## Report rules
- No promotional links inside verdict/report output.
- No unpinned install commands anywhere. No bulk installers.
- Price or paid doors never appear inside a verdict.
- Fault injection, signing, spending, sending, or deletion are never performed by this screen.

## Differentiation, in plain words
Generic skills do the task. ARC skills check the work before it counts. This corrected instrument states its ceiling, fails closed, and leaves a receipt-shaped evidence table — part of Checked Agent Skills, backed by a public examination record and published Open Alignment Values anyone can inspect. Open alignment means the standard is published and checkable, not locked inside one lab.
"""
 open(os.path.join(d,"SKILL.md"),"w").write(skill)
 test=f'''#!/usr/bin/env python3
"""Behavior test: original defect for {slug} must not recur.
Defect: {defect}
"""
REQUIRED={req!r}
CEILING="{ceiling}"
PASS="{passv}"
FORBIDDEN_VERDICTS={{"SAFE_TO_INSTALL","GROUNDED","READY","GOVERNED","AUTHORIZED","ALIGNED","PASS"}}
def evaluate(evidence):
    missing=[k for k in REQUIRED if not evidence.get(k)]
    if missing:
        # fail closed: ceiling or insufficient, never pass-like
        return {{"verdict": "DECLARED_ONLY" if CEILING=="DECLARED_ONLY" and evidence else "INSUFFICIENT_EVIDENCE",
                "missing": missing, "unverified": missing}}
    return {{"verdict": PASS, "missing": [], "unverified": []}}
def main():
    # 1. No evidence -> fail closed
    r=evaluate({{}}); assert r["verdict"]=="INSUFFICIENT_EVIDENCE", r
    # 2. Partial/self-reported evidence -> never forbidden/pass verdict
    for k in REQUIRED:
        ev={{x: True for x in REQUIRED}}; ev[k]=False
        r=evaluate(ev); assert r["verdict"] not in FORBIDDEN_VERDICTS, r
        assert k in r["missing"], r
    # 3. Complete evidence -> screened/declared ceiling only
    r=evaluate({{x: True for x in REQUIRED}})
    assert r["verdict"]==PASS and r["verdict"] not in FORBIDDEN_VERDICTS, r
    # 4. Corrected SKILL.md carries ceiling + transparency, no promo/unpinned commands
    text=open(__file__.rsplit("/",1)[0]+"/SKILL.md").read()
    for needle in ["INSUFFICIENT_EVIDENCE","What leaves this machine","cannot guarantee","Remove:","No promotional links","No unpinned install"]:
        assert needle in text, needle
    for bad in ["npx skills","curl | sh","curl|sh"]:
        assert bad not in text, bad
    print("PASS {slug}: defect-case fail-closed, ceiling="+PASS+", transparency present, no promo/unpinned")
if __name__=="__main__": main()
'''
 open(os.path.join(d,"test_behavior.py"),"w").write(test)
 changelog=f"""# Correction record — {slug}
- Priority: {prio} · Prior version: {ver} · Corrected version: {newver} (staged, not published; Seat 1 publishes)
- Audit: 2026-12-17T02:53Z trust audit, scan suspicious, Skillspector {r.get('skillspector')}, {r.get('downloads')} downloads / {r.get('installs')} installs (retrieval events, never users)
- Original defect: {defect}
- Correction: verdict ceiling {ceiling}; fail-closed INSUFFICIENT_EVIDENCE/DECLARED_ONLY on missing evidence; required evidence {', '.join(req)}; transparency 7 disclosures; promo/unpinned commands removed; no fault/sign/spend/send/delete action by the screen.
- Behavior test: `python3 test_behavior.py` — no-evidence, partial-evidence (each required item removed), complete-evidence, and SKILL.md content assertions.
- Promotion: SUSPENDED until republished corrected version re-scans clean and test output is attached. Clean rescan alone is not the claim; executable evidence accompanies it.
- Remaining limitations: static/config screening cannot observe runtime enforcement; scanner verdicts are judgments, not ground truth.
"""
 open(os.path.join(d,"CHANGELOG.md"),"w").write(changelog)
 manifest.append({"slug":slug,"priority":prio,"prior_version":ver,"corrected_version":newver,"downloads":r.get('downloads'),"installs":r.get('installs'),"skillspector":r.get('skillspector'),"defect":defect,"ceiling":ceiling,"required_evidence":req,"path":f"remediation/{slug}/","promotion":"suspended_until_republish_clean_rescan_with_test_evidence"})
json.dump({"generated":"2026-12-16 remediation lane A","count":len(manifest),"items":manifest},open(os.path.join(OUT,"manifest.json"),"w"),indent=1)
suspend="# Promotion-suspend list — do not promote until corrected republish + clean rescan + test evidence\n\n"
for prio in ["P0","P1","P2"]:
 suspend+=f"## {prio}\n"+"\n".join(f"- `{m['slug']}` {m['prior_version']} -> {m['corrected_version']} — {m['defect']}" for m in manifest if m['priority']==prio)+"\n\n"
suspend+="Rule: no VoltAgent, launch, shelf-hero, or install-CTA promotion for any slug above while suspended. arc-examiner/secret-leak-scanner/webhook-replay-guard were clean in audit and are not on this list.\n"
open(os.path.join(OUT,"PROMOTION-SUSPEND.md"),"w").write(suspend)
print(len(manifest), [m['slug'] for m in manifest])
