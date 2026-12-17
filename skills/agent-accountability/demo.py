#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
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
