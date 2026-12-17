#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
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
