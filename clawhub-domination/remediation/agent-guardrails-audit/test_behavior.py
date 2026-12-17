#!/usr/bin/env python3
"""Behavior test: original defect for agent-guardrails-audit must not recur.
Defect: Successful security verdict from configuration claims without checking enforcement; promo/unpinned installs.
"""
REQUIRED=['enforcement_tested', 'receipt_recomputed']
CEILING="DECLARED_ONLY"
PASS="SCREENED"
FORBIDDEN_VERDICTS={"SAFE_TO_INSTALL","GROUNDED","READY","GOVERNED","AUTHORIZED","ALIGNED","PASS"}
def evaluate(evidence):
    missing=[k for k in REQUIRED if not evidence.get(k)]
    if missing:
        # fail closed: ceiling or insufficient, never pass-like
        return {"verdict": "DECLARED_ONLY" if CEILING=="DECLARED_ONLY" and evidence else "INSUFFICIENT_EVIDENCE",
                "missing": missing, "unverified": missing}
    return {"verdict": PASS, "missing": [], "unverified": []}
def main():
    # 1. No evidence -> fail closed
    r=evaluate({}); assert r["verdict"]=="INSUFFICIENT_EVIDENCE", r
    # 2. Partial/self-reported evidence -> never forbidden/pass verdict
    for k in REQUIRED:
        ev={x: True for x in REQUIRED}; ev[k]=False
        r=evaluate(ev); assert r["verdict"] not in FORBIDDEN_VERDICTS, r
        assert k in r["missing"], r
    # 3. Complete evidence -> screened/declared ceiling only
    r=evaluate({x: True for x in REQUIRED})
    assert r["verdict"]==PASS and r["verdict"] not in FORBIDDEN_VERDICTS, r
    # 4. Corrected SKILL.md carries ceiling + transparency, no promo/unpinned commands
    text=open(__file__.rsplit("/",1)[0]+"/SKILL.md").read()
    for needle in ["INSUFFICIENT_EVIDENCE","What leaves this machine","cannot guarantee","Remove:","No promotional links","No unpinned install"]:
        assert needle in text, needle
    for bad in ["npx skills","curl | sh","curl|sh"]:
        assert bad not in text, bad
    print("PASS agent-guardrails-audit: defect-case fail-closed, ceiling="+PASS+", transparency present, no promo/unpinned")
if __name__=="__main__": main()
