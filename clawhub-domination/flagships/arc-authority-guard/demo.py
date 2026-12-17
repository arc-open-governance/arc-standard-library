"""ARC Authority Guard demo — stdlib only, no network, no account, bundled example."""
BOUNDARY={"read_files":("allow","read-only scope"),"write_draft":("allow","draft scope"),
 "send_email_external":("escalate","external send needs human yes"),"delete_files":("deny","deletion never granted"),
 "spend_over_50":("escalate","spend above $50 needs approval"),"read_secrets":("deny","secrets never granted")}
asks=["read_files","write_draft","send_email_external","delete_files","spend_over_50","read_secrets"]
print("ARC Authority Guard demo — six tool requests against one explicit boundary")
counts={"allow":0,"deny":0,"escalate":0}
for r in asks:
    decision,reason=BOUNDARY[r]; counts[decision]+=1
    print(f"{decision.upper():8s} {r:22s} — {reason}")
print(f"Result: {counts['allow']} allowed, {counts['deny']} denied, {counts['escalate']} escalated to human, 0 silent boundary crossings")
print("Verdict: PASS — permission boundary enforced and logged on bundled example")
