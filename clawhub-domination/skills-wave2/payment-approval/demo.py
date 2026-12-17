#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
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
