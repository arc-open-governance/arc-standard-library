#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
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
