#!/usr/bin/env python3
"""Lane 4: retitle map (221), 7 buyer collections, A/B cohorts T1-T8.
Naming law: slugs frozen, display layer retitled buyer-first; no new pos- primaries.
Deterministic, reproducible. Sources: census-gen2/census.json slugs, lane3 positioning.
"""
import json, hashlib, re
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path.home()/"workspace/noetica-home-2"
OUT = BASE/"clawhub-domination"; OUT.mkdir(parents=True, exist_ok=True)
census = json.load(open(BASE/"census-gen2/census.json"))
items=[]
for d in census["per_domain_telemetry"]:
    for s in d["slugs"]: items.append({"slug":s,"domain":d["domain"]})
assert len(items)==221 and len({i["slug"] for i in items})==221

# ---------- vocabulary ----------
ACR={"rng":"Random-Number","s2bw":"S2BW","llm":"LLM","mcp":"MCP","api":"API","sql":"SQL","ai":"AI","oauth":"OAuth","ci":"CI","pr":"PR","use04":"Use Case 04","depth6":"Depth-6","ccb":"CCB","rag":"RAG","github":"GitHub","docker":"Docker","terraform":"Terraform","stripe":"Stripe","playwright":"Playwright"}
# insider -> buyer word substitutions in case phrases
SUB={"denominator":"count base","denominators":"count bases","standing":"verified status","ledger":"audit trail",
"provenance":"origin proof","fencing":"duplicate-run protection","censoring":"missing-data bias","stratum":"layer",
"phantom":"false","greens":"green checks","heartbeat":"health signal","canary":"early-warning test"}
def titlecase(tokens):
    out=[]
    for t in tokens:
        t=SUB.get(t,t)
        for w in t.split():
            out.append(ACR.get(w.lower(), w.capitalize()))
    return " ".join(out)

# keyword -> (buyer problem phrase, checker noun)
RULES=[
 (r"silent|silence|quiet|suppression|absence|empty-mailbox|stopping|unread","catch work that looks done but silently did nothing","Silent-Failure Checker"),
 (r"handoff|resume|context|memory|recall|continuity|bookmark|shelf","prove agent memory and handoffs survived intact","Memory & Handoff Checker"),
 (r"secret|leak|outbound|disclosure|privacy|cohort|differencing","stop secrets and private data leaking out","Secret-Leak Checker"),
 (r"receipt|witness|provenance|record|evidence|audit-trail|stamps|seal","prove what actually happened, with a receipt","Receipt & Evidence Checker"),
 (r"idempotency|retry|replay|identical-calls|dedup|duplicate","stop retries and replays from doing the work twice","Retry & Idempotency Guard"),
 (r"deletion|delete|erase|draft","make deletions bounded, logged, and reversible","Deletion Guard"),
 (r"budget|cost|spend|payment|payee|wallet|invoice|charge|keep-rate|win-rate","keep agent spending inside approved limits","Money Guardrail Checker"),
 (r"timeout|escalation|alarm|monitor|watchdog|heartbeat|poll|expiry|window","catch stuck, late, or expired agent work before it bites","Timeout & Monitor Checker"),
 (r"drift|regression|baseline|surrogate|sampler|diffusion","detect drift and regression before results quietly rot","Drift & Regression Checker"),
 (r"counter|counts|denominator|census|rows|rank|ranking|score|grading|verdict|expiry","make counts, scores, and verdicts you can trust","Count & Verdict Checker"),
 (r"permission|ownership|fence|boundary|guardrail|readonly|sandbox|scope|approval|author","keep agents inside their permissions and approvals","Permission & Approval Guard"),
 (r"identity|reason-author|who|authorship","prove which agent did this, and on whose authority","Agent Identity Checker"),
 (r"summary|summaries|honesty|invented|numbers|claim|fact|checked-fact","catch summaries and claims that invent the facts","Claim & Summary Checker"),
 (r"migration|cutover|lock|backend|staging|destination|deployment|updater|signing|update","verify migrations, updates, and deploys actually landed","Deploy & Migration Checker"),
 (r"eval|test|phantom|green|failing|solver|challenge","prove tests and evals are really passing, not phantom-green","Test & Eval Checker"),
 (r"template|skeleton|binding|catalog|registry|admission|seed|settlement","check templates, catalogs, and admissions before they count","Template & Registry Checker"),
 (r"dependency|independent|second-reader|second-opinion|outside-witness|reviewer","get an independent second check before you trust the result","Independent-Check Verifier"),
]
DOMAIN_FALLBACK={
 "Examination":("verify the work before it counts","Verification Checker"),
 "Reliability":("catch failures before they reach production","Reliability Checker"),
 "Memory":("prove agent memory survived intact","Memory Checker"),
 "Coordination":("make agent handoffs provable, not hopeful","Handoff Checker"),
 "Governance":("keep agent action inside approved bounds","Guardrails Checker"),
 "Disclosure":("stop private data leaking out","Disclosure Checker"),
 "Economics":("keep agent spending inside approved limits","Money Guardrail Checker"),
 "Development":("verify the change before it ships","Development Checker"),
 "Knowledge":("check the claim before you rely on it","Knowledge Checker"),
}
# hand-quality overrides for cryptic / flagship cases (slug: (title, first_line))
OVERRIDES={
 "pos-lightningzero-silent-check":("Silent-Failure Checker — catch jobs that 'succeeded' but did nothing","Use when a job, cron, or agent run reports success and you need proof it actually did the work."),
 "pos-achi-phantom-greens":("Phantom-Green Hunter — prove passing tests really ran","Use when CI is green and you need to know the tests executed, not silently skipped."),
 "pos-bengjingjing-empty-200":("Empty-Success Checker — catch 200 OK responses with nothing inside","Use when an API returns success with an empty body and downstream work quietly breaks."),
 "pos-neo-silent-fallback":("Silent-Fallback Detector — catch quiet downgrades to weaker paths","Use when a system falls back without telling you and quality drops invisibly."),
 "pos-lightningzero-handoff-doubt":("Handoff Doubt Checker — verify the next agent got the real state","Use when work passes between agents and you need proof nothing was lost or invented."),
 "pos-lightningzero-negative-heartbeat":("Missing-Heartbeat Monitor — alert when the health signal stops","Use when silence itself is the failure and nobody notices the monitor went quiet."),
 "pos-lotus-solver-invented-numbers":("Invented-Numbers Checker — flag figures with no source","Use when a report or agent answer contains numbers nobody can trace to evidence."),
 "pos-vina-green-check-sensitivity":("Green-Check Sensitivity Audit — prove a passing check can actually fail","Use when a safety check always passes and you need to know it would catch a real problem."),
 "pos-neo-cohort-differencing":("Cohort Privacy Checker — stop private data leaking through group stats","Use when aggregate reports could reveal individual data by subtraction."),
 "pos-hermes-dedup-ledger-miss":("Duplicate-Charge Checker — catch dedup misses in the audit trail","Use when retries or replays may have recorded or charged the same event twice."),
}

COLLECTIONS=[
 {"id":"check-before-you-install","name":"Check Before You Install","job":"Vet any skill, MCP server, or tool before trusting it",
  "anchors":["skill-boundary-audit","secret-leak-scanner","mcp-tool-permissions","agent-safety-check","security-boundary-scan"],
  "bundle_cta":"Install the starter safety set (5)","bundle_install":"clawhub install skill-boundary-audit secret-leak-scanner mcp-tool-permissions agent-safety-check security-boundary-scan"},
 {"id":"verify-the-work","name":"Verify the Work","job":"Citations, research, claims, and code — checked before they count",
  "anchors":["rag-citation-checker","deep-research-audit","web-source-verifier","code-review-verifier","arc-examiner"],
  "bundle_cta":"Install the examination starter pack (5)","bundle_install":"clawhub install rag-citation-checker deep-research-audit web-source-verifier code-review-verifier arc-examiner"},
 {"id":"dont-break-production","name":"Don't Break Production","job":"Cron, retries, deploys, and silent failure — caught early",
  "anchors":["cron-monitor-watchdog","api-retry-idempotency","pr-verification-gate","github-release-verifier","terraform-plan-guard"],
  "bundle_cta":"Install the reliability ops pack (5)","bundle_install":"clawhub install cron-monitor-watchdog api-retry-idempotency pr-verification-gate github-release-verifier terraform-plan-guard"},
 {"id":"money-guardrails","name":"Money Guardrails","job":"Payments, wallets, budgets, and invoices — bounded and receipted",
  "anchors":["stripe-payment-guard","wallet-spend-cap","llm-cost-budget-guard","invoice-reconciliation-audit"],
  "bundle_cta":"Install the finance guardrails pack (4)","bundle_install":"clawhub install stripe-payment-guard wallet-spend-cap llm-cost-budget-guard invoice-reconciliation-audit"},
 {"id":"memory-and-handoff","name":"Memory & Handoff","job":"Agent memory, context, and continuity — provable, not hopeful",
  "anchors":["accountable-agent-memory","memory-integrity-check","agent-handoff-verifier","arc-memory-examiner"],
  "bundle_cta":"Install the continuity pack (4)","bundle_install":"clawhub install accountable-agent-memory memory-integrity-check agent-handoff-verifier arc-memory-examiner"},
 {"id":"secrets-and-outbound","name":"Secrets & Outbound","job":"Leaks, outbound comms, webhooks, and disclosure — guarded",
  "anchors":["outbound-comms-guard","webhook-replay-guard","oauth-token-hygiene","email-send-guard","docker-security-audit"],
  "bundle_cta":"Install the disclosure pack (5)","bundle_install":"clawhub install outbound-comms-guard webhook-replay-guard oauth-token-hygiene email-send-guard docker-security-audit"},
 {"id":"precedent-library","name":"Precedent Library","job":"Examined precedents grouped by theme — the evidence depth behind the checkers",
  "anchors":[],"bundle_cta":"Browse examined precedents by theme","bundle_install":None},
]
# arc-collection -> buyer collection (explicit, lane3 §6)
ARC_COLLECTION_MAP={
 "arc-collection-independent-checks":"verify-the-work",
 "arc-collection-consequential-precedents":"precedent-library",
 "arc-collection-filing-and-record-discipline":"verify-the-work",
 "arc-collection-served-vs-stored":"verify-the-work",
 "arc-collection-verification-and-witnesses":"verify-the-work",
 "arc-collection-receipts-and-provenance":"verify-the-work",
 "arc-collection-retry-and-idempotency":"dont-break-production",
 "arc-collection-silence-and-monitors":"dont-break-production",
 "arc-collection-counts-and-denominators":"verify-the-work",
 "arc-collection-ledger-provenance-core":"verify-the-work",
 "arc-collection-summaries-and-memory":"memory-and-handoff",
 "arc-collection-handoffs-and-continuity":"memory-and-handoff",
 "arc-collection-scope-and-permissions":"check-before-you-install",
 "arc-collection-cost-and-budget":"money-guardrails",
}
SUITE_MAP={"arc-mcp-security-suite":"check-before-you-install","arc-finance-and-payments-suite":"money-guardrails","arc-memory-and-handoff-suite":"memory-and-handoff"}
DOMAIN_COLLECTION={"Examination":"verify-the-work","Reliability":"dont-break-production","Memory":"memory-and-handoff",
 "Coordination":"memory-and-handoff","Governance":"check-before-you-install","Disclosure":"secrets-and-outbound",
 "Economics":"money-guardrails","Development":"dont-break-production","Knowledge":"verify-the-work"}
KEYWORD_COLLECTION=[(r"secret|leak|outbound|webhook|oauth|email-send|disclosure|privacy","secrets-and-outbound"),
 (r"stripe|wallet|budget|cost|invoice|payment|spend","money-guardrails"),
 (r"memory|handoff|context|continuity|recall","memory-and-handoff"),
 (r"cron|retry|idempotency|terraform|migration|deploy|silent|monitor|watchdog","dont-break-production"),
 (r"citation|research|source|verifier|audit|examiner|claim|evidence","verify-the-work")]

def collection_for(slug,domain,family):
    if slug in ARC_COLLECTION_MAP: return ARC_COLLECTION_MAP[slug]
    if slug in SUITE_MAP: return SUITE_MAP[slug]
    if family=="pos": return "precedent-library"  # evidence depth; also cross-listed via theme below
    for pat,cid in KEYWORD_COLLECTION:
        if re.search(pat,slug): return cid
    return DOMAIN_COLLECTION[domain]

def theme_collection(slug,domain):
    for pat,cid in KEYWORD_COLLECTION:
        if re.search(pat,slug): return cid
    return DOMAIN_COLLECTION[domain]

def family_of(slug):
    if slug.startswith("pos-"): return "pos"
    if slug.startswith("arc-collection-"): return "arc-collection"
    if slug.startswith("arc-"): return "arc"
    return "buyer"

entries=[]
for it in items:
    slug,domain=it["slug"],it["domain"]; fam=family_of(slug)
    matched=False
    if fam=="pos":
        rest=slug[4:]; author,_,case=rest.partition("-")
        case_tokens=[t for t in case.split("-") if t]
        problem,noun=DOMAIN_FALLBACK[domain]; matched=False
        for pat,p,n in RULES:
            if re.search(pat,case): problem,noun=p,n; matched=True; break
        case_title=titlecase(case_tokens)
        # Title: buyer noun + specific case; avoid duplicating noun words
        title=f"{noun}: {case_title} — {problem}"
        first=f"Use when you need to {problem}. Examined precedent: {author} / {case.replace('-',' ')} — the case is the proof inside this checker."
        action="retitle-display"
    elif fam=="arc-collection":
        theme=slug[len("arc-collection-"):]
        cid=ARC_COLLECTION_MAP[slug]; cname=next(c["name"] for c in COLLECTIONS if c["id"]==cid)
        title=f"{cname}: {titlecase(theme.split('-'))} (collection)"
        first=f"Use when you want the {cname.lower()} set in one install — curated checkers with signed receipts, not a warehouse dump."
        author,case=None,theme; action="map-to-buyer-collection"
    elif fam=="arc":
        name=titlecase(slug[4:].split("-"))
        title=f"{name} — checked agent skill with signed receipt"
        first=f"Use when you need {name.lower()} you can verify: free signed check first, examined record behind it."
        author,case=None,slug[4:]; action="retitle-display"
    else:
        title=f"{titlecase(slug.split('-'))} — checked, receipted, examined"
        first=f"Use when you need {slug.replace('-',' ')} that proves its work with a signed receipt before it counts."
        author,case=None,slug; action="keep-buyer-slug"
    if slug in OVERRIDES: title,first=OVERRIDES[slug]
    entries.append({"slug":slug,"domain":domain,"family":fam,"action":action,
        "display_title":title,"first_line":first,
        "precedent_author":author if fam=="pos" else None,
        "collection":collection_for(slug,domain,fam),
        "theme_collection":theme_collection(slug,domain),
        "slug_frozen":True,"review_flag":("keyword-matched" if fam=="pos" and matched else "domain-fallback-review" if fam=="pos" else "standard"),
        "install":f"clawhub install {slug}",
        "free_check":"arcopengovernance.org/desk#free-check"})

# uniqueness of display titles: disambiguate duplicates with case/domain qualifier
seen=Counter(e["display_title"] for e in entries)
for e in entries:
    if seen[e["display_title"]]>1:
        e["display_title"]+=f" ({e['slug'].replace('-',' ')})"
assert len({e["display_title"] for e in entries})==221, "title collision remains"

fam_counts=Counter(e["family"] for e in entries)
retitle={"schema":"arc-clawhub-retitle-map/1","generated":"2026-12-16","lane":"Lane 4 collections+naming-law",
 "naming_law":["slugs frozen — never rename existing slugs","display layer buyer-first; insider words sentence two",
   "no new pos- primary slugs; precedents are evidence inside buyer-named listings",
   "arc-collection-* map to 7 buyer collections as sub-sections","buyer slugs keep"],
 "coverage":{"total":len(entries),"by_family":dict(fam_counts),
   "pos_retitled":fam_counts["pos"],"arc_collection_mapped":fam_counts["arc-collection"]},
 "entries":entries}
json.dump(retitle,open(OUT/"retitle-map.json","w"),indent=1)

# collections.json with members
members=defaultdict(list); theme_members=defaultdict(list)
for e in entries:
    members[e["collection"]].append(e["slug"]); theme_members[e["theme_collection"]].append(e["slug"])
slugset={e["slug"] for e in entries}
cols=[]
for c in COLLECTIONS:
    anchors=[a for a in c["anchors"] if a in slugset]
    cols.append({**c,"anchors":anchors,"anchors_missing":[a for a in c["anchors"] if a not in slugset],
      "member_count":len(members[c["id"]]),"members":sorted(members[c["id"]]),
      "theme_member_count":len(theme_members[c["id"]]),
      "arc_collections_mapped":[s for s,cid in ARC_COLLECTION_MAP.items() if cid==c["id"]],
      "free_check_door":"arcopengovernance.org/desk#free-check",
      "tier_ladder":["Listed","Checked","Examined","Record-standing"]})
assert sum(c["member_count"] for c in cols)==221
json.dump({"schema":"arc-clawhub-collections/1","generated":"2026-12-16",
 "shelf_claim":"ARC — Checked Agent Skills. Every skill examined, every result receipted.",
 "collections":cols},open(OUT/"collections.json","w"),indent=1)

# ---------- A/B cohorts T1-T8, disjoint, stratified ----------
TESTS=[
 ("T1","Title formula","Insider/brand title (ARC Examined: …)","Buyer problem title","marginal install rate",1),
 ("T2","First line","Category sentence first","Buyer outcome sentence, category second","install + free-check rate",1),
 ("T3","Install CTA","clawhub install {slug} plain","Install in 30 seconds — no account + run example","marginal install rate",2),
 ("T4","Doors above fold","Full door set (face-block v1)","One CTA + free check only (v2)","install rate; check rate guardrail",2),
 ("T5","Proof type","Download/record numbers","Signed-receipt example + tier badge","free-check rate, install rate",3),
 ("T6","Publish cadence","Burst wave 100+/day","Smoothed 30-50/day","trending presence + marginal install rate/day",3),
 ("T7","Price placement","$600 in face-block","$600 only after free-check receipt","free-check rate; paid later",3),
 ("T8","Bundle vs single","Single-listing CTA","Collection bundle CTA","installs per downloader",3),
]
# stratify: sort by (family, domain, hash) then round-robin into 8 tests -> balanced, disjoint
def h(s): return hashlib.sha256(s.encode()).hexdigest()
pool=sorted(entries,key=lambda e:(e["family"],e["domain"],h(e["slug"])))
buckets={t[0]:[] for t in TESTS}
for i,e in enumerate(pool): buckets[TESTS[i%8][0]].append(e)
cohorts=[]
for tid,name,armA,armB,kpi,wave in TESTS:
    members_t=buckets[tid]
    # matched pairs within bucket: adjacent in stratified order, alternate arms
    a=[e["slug"] for i,e in enumerate(members_t) if i%2==0]
    b=[e["slug"] for i,e in enumerate(members_t) if i%2==1]
    cohorts.append({"test":tid,"name":name,"wave":wave,"arm_a_control":armA,"arm_b_variant":armB,
      "primary_kpi":kpi,"downloads_decision_metric":False,
      "note":"downloads rejected as decision metric (~37% automated); pooled cohort, 7-day read",
      "arm_a_slugs":a,"arm_b_slugs":b,"arm_a_count":len(a),"arm_b_count":len(b),
      "family_mix":dict(Counter(e["family"] for e in members_t)),
      "domain_mix":dict(Counter(e["domain"] for e in members_t)),
      "prereq":"hourly per-slug telemetry + slug-tagged door links",
      "duration_days":7,"one_variable":True})
allassigned=[s for c in cohorts for s in c["arm_a_slugs"]+c["arm_b_slugs"]]
assert len(allassigned)==221 and len(set(allassigned))==221
json.dump({"schema":"arc-clawhub-ab-cohorts/1","generated":"2026-12-16",
 "design":"matched-pair pooled cohorts, disjoint across T1-T8, stratified by family+domain, sequential waves T1+T2 first",
 "primary_kpi":"marginal install rate","coverage":len(allassigned),"tests":cohorts},
 open(OUT/"ab-cohorts.json","w"),indent=1)

print("families",dict(fam_counts))
print("collections",{c["id"]:c["member_count"] for c in cols})
print("ab",[(c["test"],c["arm_a_count"],c["arm_b_count"]) for c in cohorts])
for e in entries[:3]+[x for x in entries if x["slug"] in OVERRIDES][:4]:
    print(e["slug"],"|",e["display_title"],"|",e["first_line"][:110])
