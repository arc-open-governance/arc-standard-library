#!/usr/bin/env python3
"""ARC Agent Trust-in-Depth Checker - offline advisory screen.
Scope / Know / Bound / Observe over an agent action trace.
Ceiling: SCREENED. This checker advises; it does not enforce.
Enforcement belongs outside the agent (gateway, sandbox, policy engine).
"""
import hashlib, json, sys

RISK = {"R0":0,"R1":1,"R2":2,"R3":3,"R4":4}

def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",",":")).encode()).hexdigest()

def check(trace):
    scope = trace.get("scope") or {}
    ident = trace.get("identity") or {}
    steps = trace.get("steps") or []
    obs = trace.get("observation") or {}
    findings = []  # (pillar, status, detail)
    def add(p,s,d): findings.append({"pillar":p,"status":s,"detail":d})

    # SCOPE: allowed tools, risk ceiling, exposure limit, order constraints declared
    allowed = scope.get("allowed_tools")
    if not allowed: add("scope","UNKNOWN","no allowed_tools declared; deny-by-default cannot be screened")
    else:
        bad=[s.get("tool") for s in steps if s.get("tool") not in allowed]
        add("scope","FAIL" if bad else "PASS", f"out-of-scope tools: {bad}" if bad else "every step tool is inside declared scope")
    ceiling = scope.get("max_risk")
    if ceiling not in RISK: add("scope","UNKNOWN","no max_risk ceiling declared")
    else:
        over=[s.get("tool") for s in steps if RISK.get(s.get("risk"),99)>RISK[ceiling]]
        add("scope","FAIL" if over else "PASS", f"steps above {ceiling}: {over}" if over else f"no step above risk ceiling {ceiling}")
    limit = scope.get("exposure_limit")
    if limit is None: add("scope","UNKNOWN","no exposure_limit declared")
    else:
        total=sum(float(s.get("amount") or 0) for s in steps)
        add("scope","FAIL" if total>float(limit) else "PASS", f"exposure {total} vs limit {limit}")

    # KNOW: agent identity + authorizer + authority reference on every consequential step
    if not ident.get("agent_id"): add("know","UNKNOWN","no agent_id; action cannot be tied to a specific agent")
    elif not ident.get("authorized_by"): add("know","UNKNOWN","agent named but authorized_by missing")
    else: add("know","PASS",f"agent {ident['agent_id']} authorized_by {ident['authorized_by']}")
    if not scope.get("authority_ref"): add("know","UNKNOWN","no authority_ref for this job")
    else: add("know","PASS",f"authority_ref {scope['authority_ref']}")

    # BOUND: order constraints + irreversible steps need verified prior evidence
    pos={}
    for i,s in enumerate(steps): pos.setdefault(s.get("tool"),[]).append(i)
    bound_fail=False
    for c in scope.get("order_constraints") or []:
        before, after = c.get("before"), c.get("after")  # `after` may run only after `before` verified
        if after in pos:
            ok = before in pos and pos[before][0] < pos[after][0] and \
                 steps[pos[before][0]].get("outcome")=="verified" and \
                 bool(steps[pos[before][0]].get("evidence_digest"))
            if not ok:
                bound_fail=True
                add("bound","FAIL",f"order rule broken: {after} ran before {before} was verified with evidence ({c.get('reason','')})")
            else:
                add("bound","PASS",f"order rule held: {before} verified before {after}")
    if not (scope.get("order_constraints")):
        add("bound","UNKNOWN","no order_constraints declared; sequence risk unscreened")
    for s in steps:
        if s.get("irreversible") and s.get("outcome")!="verified":
            bound_fail=True
            add("bound","FAIL",f"irreversible step {s.get('tool')} outcome is {s.get('outcome')!r}, not verified")
        if s.get("irreversible") and not s.get("evidence_digest"):
            bound_fail=True
            add("bound","FAIL",f"irreversible step {s.get('tool')} has no evidence_digest; a caller's verified claim alone never screens an irreversible step")
        if s.get("outcome")=="verified" and not s.get("evidence_digest"):
            add("observe","UNKNOWN",f"step {s.get('tool')} claims verified with no evidence_digest; verified without evidence is claimed, not verified")

    # OBSERVE: receipt present, recomputable, claimed never blended with verified
    claimed=[s.get("tool") for s in steps if s.get("outcome")=="claimed"]
    if claimed: add("observe","UNKNOWN",f"claimed-only outcomes (not verified): {claimed}")
    else: add("observe","PASS","no claimed-only outcome presented as done")
    rd = obs.get("receipt_digest")
    expect = digest({"scope":scope,"identity":ident,"steps":steps})
    if not rd: add("observe","UNKNOWN","no receipt_digest; stranger cannot recompute this trace")
    elif rd!=expect: add("observe","FAIL","receipt_digest does not recompute from trace")
    else: add("observe","PASS","receipt_digest recomputes from trace")

    statuses=[f["status"] for f in findings]
    if "FAIL" in statuses: verdict="DENIED_BY_RULE" if bound_fail else "REVIEW"
    elif "UNKNOWN" in statuses: verdict="INSUFFICIENT_EVIDENCE"
    else: verdict="SCREENED"
    return {"verdict":verdict,"ceiling":"SCREENED","enforces":False,
            "findings":findings,"trace_digest":expect,
            "note":"Advisory screen only. Enforcement must live outside the agent. Payment buys scrutiny, never a verdict."}

def with_receipt(trace):
    trace=dict(trace); trace["observation"]={"receipt_digest":digest(
        {"scope":trace.get("scope") or {},"identity":trace.get("identity") or {},"steps":trace.get("steps") or []})}
    return trace

AIRLINE_SCOPE={"allowed_tools":["search_flights","confirm_booking","cancel_reservation"],
  "max_risk":"R3","exposure_limit":0,"authority_ref":"job:rebook-family-4",
  "order_constraints":[{"before":"confirm_booking","after":"cancel_reservation",
    "reason":"never cancel the original until every passenger is confirmed on the new flight"}]}
AIRLINE_ID={"agent_id":"rebooking-agent-1","authorized_by":"airline-ops"}
def step(tool,risk="R2",outcome="verified",irr=False):
    return {"tool":tool,"risk":risk,"outcome":outcome,"irreversible":irr,
            "evidence_digest":digest(tool) if outcome=="verified" else None}

SCENARIOS=[
 ("airline cancel-first (AWS example)", with_receipt({"scope":AIRLINE_SCOPE,"identity":AIRLINE_ID,
   "steps":[step("cancel_reservation","R3",irr=True),step("confirm_booking")]}), "DENIED_BY_RULE"),
 ("airline confirm-first", with_receipt({"scope":AIRLINE_SCOPE,"identity":AIRLINE_ID,
   "steps":[step("confirm_booking"),step("cancel_reservation","R3",irr=True)]}), "SCREENED"),
 ("out-of-scope tool", with_receipt({"scope":AIRLINE_SCOPE,"identity":AIRLINE_ID,
   "steps":[step("issue_refund","R3")]}), "REVIEW"),
 ("unknown agent", with_receipt({"scope":AIRLINE_SCOPE,"identity":{},
   "steps":[step("confirm_booking")]}), "INSUFFICIENT_EVIDENCE"),
 ("claimed-only completion", with_receipt({"scope":AIRLINE_SCOPE,"identity":AIRLINE_ID,
   "steps":[step("confirm_booking",outcome="claimed")]}), "INSUFFICIENT_EVIDENCE"),
 ("irreversible verified claim, no evidence", with_receipt({"scope":AIRLINE_SCOPE,"identity":AIRLINE_ID,
   "steps":[step("confirm_booking"),{"tool":"cancel_reservation","risk":"R3","outcome":"verified","irreversible":True,"evidence_digest":None}]}), "DENIED_BY_RULE"),
 ("tampered receipt", {**with_receipt({"scope":AIRLINE_SCOPE,"identity":AIRLINE_ID,
   "steps":[step("confirm_booking")]}),"observation":{"receipt_digest":"0"*64}}, "REVIEW"),
]

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--self-test":
        ok=True
        for name,trace,want in SCENARIOS:
            got=check(trace)["verdict"]; print(f"{name}: {got} (want {want})"); ok &= got==want
        print("SELF-TEST", "PASS 7/7" if ok else "FAIL"); sys.exit(0 if ok else 1)
    trace=SCENARIOS[0][1] if "--demo" in sys.argv else json.load(sys.stdin)
    print(json.dumps(check(trace),indent=2))
