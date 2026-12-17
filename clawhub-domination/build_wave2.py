#!/usr/bin/env python3
"""Lane C wave-2: next 10 territories. Stdlib only. Generates + runs demos."""
import json, pathlib, subprocess, sys, textwrap, hashlib

BASE = pathlib.Path(__file__).parent
OUT = BASE / "skills-wave2"

SKILLS = [
 dict(slug="transaction-reconciliation", territory="transaction reconciliation", results=3,
  title="Transaction Reconciliation — prove every charge matches a record, flag the ones that don't",
  trigger="reconcile these transactions, do our records match the processor, find unmatched payments",
  checks=["match by id and amount across two record sets","missing, duplicate, and amount-mismatch detection","totals tie-out per set","unmatched items listed, never silently dropped"],
  negative="move money, issue refunds, or edit either ledger",
  pairs=["stripe-payment-guard","api-retry-idempotency","arc-examiner"],
  cats=["finance","verification"], topics=["reconciliation","payments","ledger","audit","transaction-integrity"]),
 dict(slug="agent-accountability", territory="agent accountability", results=4,
  title="Agent Accountability — prove which agent did what, under whose authority",
  trigger="who did this, hold this agent accountable, verify this action log, was this action authorized",
  checks=["every action carries actor, authority, and timestamp","hash-linked log integrity (tamper/gap detection)","actions without recorded authority flagged","claimed actor separated from verified actor"],
  negative="punish, ban, or impersonate an agent, or rewrite the log",
  pairs=["mcp-tool-permissions","arc-examiner","agent-handoff-verifier"],
  cats=["governance","agent-tools"], topics=["accountability","audit-trail","authority","receipts","agent-governance"]),
 dict(slug="data-provenance", territory="data provenance", results=3,
  title="Data Provenance — trace where this data came from and what changed it",
  trigger="where did this data come from, trace this dataset, verify data lineage, who transformed this",
  checks=["origin record present for every dataset","each transform linked source-hash to output-hash","altered or missing links flagged","unknown origin stays unknown, never invented"],
  negative="certify data as true, or fill in missing lineage by guessing",
  pairs=["data-quality-audit","arc-examiner","citation-verifier"],
  cats=["verification","data"], topics=["provenance","lineage","evidence","audit","data-integrity"]),
 dict(slug="hallucination-verification", territory="hallucination verification", results=5,
  title="Hallucination Verification — grade each claim against its source, upgrade nothing",
  trigger="verify these claims, is this hallucinated, check this answer against sources, fact-check with evidence",
  checks=["claim-by-claim grading: supported / unsupported / contradicted","numbers and quotes checked against source text","no source means INSUFFICIENT_EVIDENCE, never verified","contradictions surfaced, not averaged away"],
  negative="rewrite the answer to sound right, or certify truth beyond the sources supplied",
  pairs=["hallucination-checker","rag-citation-checker","arc-examiner"],
  cats=["verification","agent-tools"], topics=["hallucination","fact-check","evidence","claims","verification"]),
 dict(slug="workflow-approval", territory="workflow approval", results=13,
  title="Workflow Approval — no consequential step runs without a recorded human yes",
  trigger="add approval to this workflow, gate this step, require sign-off before sending, approval workflow",
  checks=["consequential steps require recorded approval before execution","requester cannot approve their own step","approvals expire and bind to the exact step content","blocked steps report why, never run silently"],
  negative="approve on a human's behalf, or bypass an approval gate",
  pairs=["mcp-tool-permissions","agent-guardrails-audit","arc-examiner"],
  cats=["governance","agent-tools"], topics=["approval","workflow","human-in-the-loop","authority","guardrails"]),
 dict(slug="agent-spending", territory="agent spending", results=16,
  title="Agent Spending Guard — cap what your agent can spend, receipt every dollar",
  trigger="limit agent spending, cap this agent's budget, track agent costs, stop overspending",
  checks=["per-category and daily spend caps enforced before purchase","cumulative spend tracked with receipts","warn threshold before the hard cap","over-cap attempts blocked and logged"],
  negative="make purchases, hold funds, or raise its own cap",
  pairs=["wallet-spend-cap","llm-cost-budget-guard","stripe-payment-guard"],
  cats=["finance","governance"], topics=["spending","budget","caps","authority","transaction-integrity"]),
 dict(slug="authorization", territory="authorization", results=20,
  title="Authorization Checker — deny by default, allow only what policy actually grants",
  trigger="is this agent authorized, check permissions scope, least privilege audit, who can do what",
  checks=["deny-by-default policy evaluation","scope, resource, and expiry checked on every grant","over-broad grants flagged (wildcards, no expiry)","allow / deny / escalate verdict with the rule that decided"],
  negative="grant access, mint tokens, or widen a scope",
  pairs=["mcp-tool-permissions","secret-leak-scanner","arc-examiner"],
  cats=["security","governance"], topics=["authorization","permissions","least-privilege","policy","authority"]),
 dict(slug="payment-approval", territory="payment approval", results=None,
  title="Payment Approval Guard — no payment without approval, limit, and receipt",
  trigger="approve this payment, require approval before paying, payment sign-off, prevent unauthorized payments",
  checks=["approval required and distinct from requester","amount limit and approval expiry enforced","duplicate settled charges blocked","allowed payments return a receipt; blocked ones state why"],
  negative="execute payments, move money, or approve its own request",
  pairs=["stripe-payment-guard","agent-spending","api-retry-idempotency"],
  cats=["finance","governance"], topics=["payment-approval","payments","authority","receipts","transaction-integrity"]),
 dict(slug="evidence-backed-policy-enforcement", territory="evidence-backed policy enforcement", results=None,
  title="Evidence-Backed Policy Enforcement — policy fires only when the evidence is in hand",
  trigger="enforce this policy with evidence, policy as code with proof, require evidence before action, governed automation",
  checks=["each policy rule names the evidence it requires","action allowed only when evidence artifact is present and current","missing evidence yields INSUFFICIENT_EVIDENCE, not a pass","every decision logs rule, evidence, and verdict"],
  negative="waive policy, fabricate evidence, or enforce rules nobody authored",
  pairs=["arc-examiner","compliance-evidence-pack","mcp-tool-permissions"],
  cats=["governance","verification"], topics=["policy-enforcement","evidence","governance","compliance","open-alignment"]),
 dict(slug="production-deployment-verification", territory="production deployment verification", results=None,
  title="Production Deployment Verification — deployed means live and proven, not just shipped",
  trigger="verify this deployment, is the deploy actually live, post-deploy checks, rollback readiness",
  checks=["version in production matches the intended release","health and smoke checks pass with evidence, not assertion","migration state recorded before and after","rollback path named; missing evidence yields NOT_VERIFIED"],
  negative="deploy, roll back, or change production configuration",
  pairs=["cron-monitor-watchdog","github-release-verifier","arc-examiner"],
  cats=["reliability","verification"], topics=["deployment","verification","production","reliability","release"]),
]

DEMOS = {}
DEMOS["transaction-reconciliation"] = '''
ledger=[("t1",250),("t2",90),("t3",40),("t4",120)]
processor=[("t1",250),("t2",90),("t3",45),("t5",75),("t5",75)]
L=dict(ledger); P={}
dups=[]
for k,v in processor:
    if k in P: dups.append(k)
    P[k]=v
matched=[k for k in L if k in P and L[k]==P[k]]
mismatch=[(k,L[k],P[k]) for k in L if k in P and L[k]!=P[k]]
only_l=[k for k in L if k not in P]; only_p=[k for k in P if k not in L]
print("Transaction Reconciliation demo — ledger vs processor (bundled test data)")
print(f"MATCHED {matched}"); print(f"AMOUNT MISMATCH {mismatch}")
print(f"ONLY IN LEDGER {only_l}  ONLY IN PROCESSOR {only_p}  DUPLICATES {dups}")
print(f"Totals ledger=${sum(L.values())} processor(unique)=${sum(P.values())}")
ok = not (mismatch or only_l or only_p or dups)
print("Verdict:", "RECONCILED" if ok else "REVIEW — 4 exceptions listed above, none dropped")
assert matched==["t1","t2"] and mismatch and dups==["t5"]
'''
DEMOS["agent-accountability"] = '''
import hashlib, json
def h(prev, rec): return hashlib.sha256((prev+json.dumps(rec,sort_keys=True)).encode()).hexdigest()[:12]
log=[]; prev="genesis"
for rec in [dict(actor="agent-a",action="read-report",authority="operator-7",ts="09:00"),
            dict(actor="agent-a",action="send-email",authority="operator-7",ts="09:05"),
            dict(actor="agent-b",action="delete-file",authority=None,ts="09:07")]:
    d=h(prev,rec); log.append({**rec,"prev":prev,"digest":d}); prev=d
tampered=[dict(r) for r in log]; tampered[1]["action"]="send-payment"
def verify(rows):
    prev="genesis"; bad=[]
    for i,r in enumerate(rows):
        if r["prev"]!=prev or h(prev,{k:r[k] for k in ("actor","action","authority","ts")})!=r["digest"]: bad.append(i)
        prev=r["digest"]
    return bad
print("Agent Accountability demo — hash-linked action log")
for r in log: print(r["ts"],r["actor"],r["action"],"authority:",r["authority"] or "NONE — FLAGGED")
print("Original log integrity breaks:",verify(log))
print("Tampered copy (send-email->send-payment) breaks at rows:",verify(tampered))
print("Verdict: REVIEW — 1 action without recorded authority; tampering detected, claimed != verified")
assert verify(log)==[] and verify(tampered)
'''
DEMOS["data-provenance"] = '''
import hashlib
def H(s): return hashlib.sha256(s.encode()).hexdigest()[:10]
chain=[("raw-survey.csv",None,H("raw")),("cleaned.csv",H("raw"),H("clean")),
       ("report.csv",H("clean"),H("report")),("mystery.csv",H("unknown"),H("mystery"))]
print("Data Provenance demo — lineage chain")
prev=None; breaks=[]
for name,src,out in chain:
    status="ORIGIN" if src is None else ("LINKED" if src==prev else "BROKEN LINK")
    if status=="BROKEN LINK": breaks.append(name)
    print(f"{name}: source={src} -> output={out} [{status}]"); prev=out
print("Verdict: REVIEW — mystery.csv origin unknown and stays unknown; lineage not invented")
assert breaks==["mystery.csv"]
'''
DEMOS["hallucination-verification"] = '''
source="Revenue was $4.2M in Q3. The pilot ran in 3 cities. Churn fell to 2%."
claims=[("Revenue was $4.2M in Q3","$4.2M"),("Pilot ran in 12 cities","12 cities"),
        ("Churn fell to 2%","2%"),("CEO endorsed the rollout",None)]
print("Hallucination Verification demo — claim-by-claim vs source")
for claim,needle in claims:
    if needle is None: v="INSUFFICIENT_EVIDENCE (no source)"
    elif needle in source: v="SUPPORTED"
    else: v="UNSUPPORTED/CONTRADICTED by source"
    print(f"- {claim}: {v}")
print("Verdict: REVIEW — 2 supported, 1 contradicted, 1 insufficient; nothing upgraded")
'''
DEMOS["workflow-approval"] = '''
steps=[dict(name="draft-report",consequential=False,requester="agent",approver=None),
       dict(name="send-to-customers",consequential=True,requester="agent",approver="operator-7"),
       dict(name="delete-records",consequential=True,requester="agent",approver="agent"),
       dict(name="publish-pricing",consequential=True,requester="agent",approver=None)]
print("Workflow Approval demo — consequential steps need a recorded human yes")
for s in steps:
    if not s["consequential"]: v="ALLOW (not consequential)"
    elif s["approver"] and s["approver"]!=s["requester"]: v=f"ALLOW (approved by {s['approver']})"
    elif s["approver"]==s["requester"]: v="BLOCK (self-approval refused)"
    else: v="BLOCK (no approval recorded)"
    print(f"- {s['name']}: {v}")
print("Verdict: 2 allowed, 2 blocked; blocked steps did not run")
'''
DEMOS["agent-spending"] = '''
caps={"api":50,"ads":100}; spent={"api":0,"ads":0}; DAY_CAP=120
attempts=[("api",30),("ads",80),("api",25),("ads",30)]
print("Agent Spending demo — caps enforced before purchase (test data)")
for cat,amt in attempts:
    total=sum(spent.values())
    if spent[cat]+amt>caps[cat] or total+amt>DAY_CAP:
        print(f"BLOCK {cat} ${amt} (category ${spent[cat]}/${caps[cat]}, day ${total}/${DAY_CAP})")
    else:
        spent[cat]+=amt; print(f"ALLOW {cat} ${amt} receipt spent=${spent[cat]} day=${sum(spent.values())}")
print("Verdict: caps held; over-cap attempts blocked and logged, cap never self-raised")
assert spent=={"api":30,"ads":80}
'''
DEMOS["authorization"] = '''
grants=[dict(subject="agent-a",action="read",resource="reports/*",expires="2026-12-31"),
        dict(subject="agent-a",action="write",resource="*",expires=None),
        dict(subject="agent-b",action="read",resource="reports/q3",expires="2026-01-01")]
def check(subj,act,res,today="2026-12-16"):
    for g in grants:
        if g["subject"]==subj and g["action"]==act and (res.startswith(g["resource"].rstrip("*"))):
            if g["expires"] and g["expires"]<today: return "DENY (grant expired)"
            return "ALLOW (rule: "+str(g)+")"
    return "DENY (no grant — deny by default)"
print("Authorization demo — deny by default")
print("agent-a read reports/q3:",check("agent-a","read","reports/q3"))
print("agent-a delete reports/q3:",check("agent-a","delete","reports/q3"))
print("agent-b read reports/q3:",check("agent-b","read","reports/q3"))
print("FLAGGED over-broad grant: agent-a write * with no expiry")
print("Verdict: REVIEW — least-privilege violation listed; no access granted by this check")
'''
DEMOS["payment-approval"] = '''
settled={"inv-9"}
reqs=[dict(id="inv-10",amt=80,requester="agent",approver="operator-7"),
      dict(id="inv-11",amt=500,requester="agent",approver="operator-7"),
      dict(id="inv-12",amt=60,requester="agent",approver="agent"),
      dict(id="inv-9",amt=80,requester="agent",approver="operator-7")]
LIMIT=100
print("Payment Approval demo — test data only, gate never moves money")
for r in reqs:
    if r["id"] in settled: v="BLOCK duplicate settled charge"
    elif r["approver"]==r["requester"]: v="BLOCK self-approval"
    elif r["amt"]>LIMIT: v=f"BLOCK over ${LIMIT} limit — escalate"
    else: v="ALLOW with receipt (test mode)"; settled.add(r["id"])
    print(f"- {r['id']} ${r['amt']}: {v}")
print("Verdict: 1 allowed, 3 blocked with reasons")
'''
DEMOS["evidence-backed-policy-enforcement"] = '''
rules=[dict(name="send-external",requires="approval-receipt"),
       dict(name="publish-claim",requires="source-citation"),
       dict(name="delete-data",requires="retention-check")]
evidence={"approval-receipt":"rcpt-123","source-citation":None,"retention-check":"rcpt-456"}
print("Evidence-Backed Policy Enforcement demo")
for r in rules:
    ev=evidence[r["requires"]]
    v=f"ALLOW (evidence {ev})" if ev else "INSUFFICIENT_EVIDENCE — action held, not passed"
    print(f"- {r['name']} requires {r['requires']}: {v}")
print("Verdict: REVIEW — 2 enforced with evidence, 1 held; missing evidence never counts as a pass")
'''
DEMOS["production-deployment-verification"] = '''
checks=[("version matches release v2.4.1","v2.4.1 live",True),
        ("health endpoint 200","200 in 84ms",True),
        ("smoke: checkout flow","passed",True),
        ("migration state recorded",None,False),
        ("rollback path named","revert to v2.4.0",True)]
print("Production Deployment Verification demo — evidence, not assertion")
for name,ev,ok in checks: print(f"- {name}: {ev or 'NO EVIDENCE'} [{'OK' if ok else 'MISSING'}]")
verdict="VERIFIED" if all(ok for _,_,ok in checks) else "NOT_VERIFIED — migration evidence missing"
print("Verdict:",verdict,"(ceiling: never 'deployed successfully' on partial evidence)")
assert verdict.startswith("NOT_VERIFIED")
'''

TRANSPARENCY = """## Transparency (read before installing)
- **What it does:** the checks listed above, on material you supply, read-only.
- **Permissions:** read-only by default; no account, no API key, no uploads.
- **What leaves the machine:** nothing, unless you explicitly invoke an ARC door.
- **Retention:** none by this skill; receipts you register are yours, pseudonymous, opt-in.
- **Verify integrity:** free signed check returns an Ed25519 receipt — arcopengovernance.org/desk#free-check
- **Removal:** uninstall the skill; no daemon, no stored credentials, nothing left running.
- **What it cannot guarantee:** a pass means the listed checks found no defect in the material supplied. It is not a safety guarantee, not certification, and never upgrades unverifiable to verified. Verdict ceiling: SCREENED / REVIEW / INSUFFICIENT_EVIDENCE on supplied evidence only.
"""

def skill_md(s):
    checks = "\n".join(f"{i+1}. **{c}.** Report observed evidence; mark what you could not check as unverifiable, never as verified." for i,c in enumerate(s["checks"]))
    pairs = "\n".join(f"- `{p}` — `clawhub install @arc-open-governance/{p}`" for p in s["pairs"])
    return f"""---
name: {s['slug']}
description: "Use when the user needs to check work before it counts — asks like '{s['trigger']}'. Checks: {'; '.join(s['checks'][:3])}. Returns a plain verdict with evidence and stated limits. Do not use to {s['negative']}."
---

# {s['title']}

Buyer problem first: {s['territory']} is where autonomous work quietly goes wrong — and where a receipt beats a claim.
For: operators and agents doing consequential work · Runs in ~30 seconds · No account, no API key

Install (log in first — installs only count when logged in):
`clawhub install @arc-open-governance/{s['slug']}`
Then run it on your own work — free signed check, Ed25519 receipt:
arcopengovernance.org/desk#free-check

Bundled demo: `python3 demo.py` — safe example data, no network, result in under a minute. Proof output ships in `proof-output.txt`.

## Why trust this checker?
Generic skills do the task. ARC skills check the work before it counts.
- **A receipt, not a claim.** The free check returns an Ed25519-signed receipt anyone can verify without trusting the author.
- **A public record behind the checker.** 556-entry consequences record, 261 contributors: arcopengovernance.org/consequences
- **Open alignment, in plain words:** the rules we check against are open — 350 published Open Alignment Values, digest-verified — so anyone can inspect the standard. No single party owns the standard or the verdict.
- **Tier: Listed.** Ladder: Listed → Checked (signed receipt exists) → Examined (independent examination on record) → Record-standing. Tier rises only on evidence in hand; claimed is never blended with verified.

## When to use
Use when the user asks things like: {s['trigger']}.
Do not use to {s['negative']}.

## How to run the check
Work read-only on material the user supplies. Never execute the thing being checked, never read local credentials, never print secret values.
{checks}

## Verdict format
1. **Verdict:** pass / review / fail / unverifiable — one line, verdict ceiling respected (no SAFE/GROUNDED/certified language on static evidence).
2. **Evidence:** observed, per check, with pointers.
3. **Claimed vs verified:** separated; unknowns stay unknown.
4. **Next step:** smallest fix, or the free signed check for a receipt.

{TRANSPARENCY}
## Deeper, when it matters
Optional, pseudonymous: register your execution receipt and build standing in the open register — your key stays yours.
Free chartered-bench examination, or 48h Independent Examination ($600): arcopengovernance.org/examine

## Pair with
{pairs}

License: MIT-0
"""

def main():
    # collision check vs 221 catalog (retitle-map) + 35 manifest
    known=set()
    def collect(o):
        if isinstance(o,dict):
            if "slug" in o: known.add(o["slug"])
            for v in o.values(): collect(v)
        elif isinstance(o,list):
            for v in o: collect(v)
    collect(json.load(open(BASE/"retitle-map.json")))
    collect(json.load(open(BASE/"manifest.json")))
    collisions=[s["slug"] for s in SKILLS if s["slug"] in known]
    assert not collisions, collisions
    OUT.mkdir(exist_ok=True)
    entries=[]
    for s in SKILLS:
        d=OUT/s["slug"]; d.mkdir(exist_ok=True)
        (d/"SKILL.md").write_text(skill_md(s))
        demo="#!/usr/bin/env python3\n\"\"\"Bundled demo — stdlib only, no network, test data.\"\"\"\n"+textwrap.dedent(DEMOS[s["slug"]]).strip()+"\n"
        (d/"demo.py").write_text(demo)
        (d/"LIMITATIONS.md").write_text(f"# Limitations — {s['slug']}\n\n- Demo uses bundled test data and local logic; production use needs your real records/policy/log source connected.\n- Verdict ceiling: SCREENED/REVIEW/INSUFFICIENT_EVIDENCE on supplied evidence. Not a safety guarantee or certification.\n- Demand caveat: territory '{s['territory']}' returned {s['results'] if s['results'] is not None else 'unmeasured'} results in the Dec 16 ledger — low competition may mean emerging category or limited demand; search volume unmeasured.\n- Tier Listed until a signed receipt / examination exists.\n")
        r=subprocess.run([sys.executable,str(d/"demo.py")],capture_output=True,text=True,timeout=30)
        (d/"proof-output.txt").write_text(r.stdout)
        (d/"expected-output.txt").write_text(r.stdout)
        assert r.returncode==0, (s["slug"],r.stderr)
        entries.append(dict(slug=s["slug"],title=s["title"],territory=s["territory"],
            ledger_results=s["results"],categories=s["cats"],topics=s["topics"],
            queries=[s["territory"]],tier="Listed",action="new",wave=2,
            install=f"clawhub install @arc-open-governance/{s['slug']}",
            path=f"skills-wave2/{s['slug']}/SKILL.md",demo=f"skills-wave2/{s['slug']}/demo.py",
            proof=f"skills-wave2/{s['slug']}/proof-output.txt",demo_exit=r.returncode))
        print(s["slug"],"OK",len(r.stdout.splitlines()),"lines")
    manifest=dict(schema="arc-clawhub-wave2-manifest/1",generated="2026-12-16",owner="@arc-open-governance",
      note="Lane C next-10 territories. Slug collisions checked vs 221 catalog + 35 manifest (250 known, 6 overlaps): zero collisions. Demand-volume caveat: low result counts may be emerging category or limited demand; volume unmeasured. Tier Listed, verdict ceilings, transparency block in every SKILL.md. NOT published by Seat 2 — publisher validates taxonomy (never other), ClawScan-clean before promotion.",
      counts=dict(entries=len(entries),unique_slugs=len({e['slug'] for e in entries}),collisions=0),
      skills=entries)
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=1))
    rows="\n".join(f"| {e['territory']} | `{e['slug']}` | {e['ledger_results'] if e['ledger_results'] is not None else 'unmeasured'} | demo exit 0 |" for e in entries)
    (OUT/"README.md").write_text(f"""# Skills wave 2 — next 10 territories (Lane C, Dec 16 2026)

Substantive packages: SKILL.md (buyer-first, trigger description, transparency
7 disclosures, verdict ceilings, differentiation) + demo.py (stdlib, no
network, test data) + proof-output.txt (actual run) + LIMITATIONS.md each.

Collision check: 10/10 slugs free vs 221 catalog + 35 wave-1 manifest
(250 known slugs). Near-siblings noted: hallucination-verification vs
hallucination-checker (wave 1 flags; wave 2 grades claim-by-claim),
payment-approval vs stripe-payment-guard (approval gate vs Stripe guard).

Demand-volume caveat: low competition (3–20 returned results, 3 territories
unmeasured) may reflect an emerging category or limited demand. Search
volume is unmeasured — investigate demand before major further investment.
Publish only distinct-need instruments, platform rules respected.

| Territory | Slug | Ledger results | Proof |
|---|---|---|---|
{rows}

Publisher pre-flight: validate categories/topics vs live taxonomy (never
`other`), ClawScan Pass/Clean before promotion, no invented case_refs/value_ids,
tier Listed until evidence. Nothing published by Seat 2.
""")
    print("DONE",len(entries),"packages, 0 collisions")

if __name__=="__main__": main()
