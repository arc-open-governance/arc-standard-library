#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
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
