#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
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
