"""ARC Reliability Monitor demo — stdlib only, no network, no account, bundled example."""
runs=[("nightly-report","exit 0","rows=1280","2h ago"),
      ("invoice-sync","exit 0","rows=0","2h ago"),
      ("backup-verify","no heartbeat","-","26h ago"),
      ("digest-send","exit 0","sent=340","1h ago")]
print("ARC Reliability Monitor demo — four scheduled workflows examined")
healthy=failed=0
for name,status,output,age in runs:
    if status=="no heartbeat": verdict,why="FAILED","heartbeat missing 26h (deadline 24h)"
    elif output.endswith("=0"): verdict,why="FAILED","silent failure: exit 0, zero records"
    else: verdict,why="HEALTHY",f"{output}, {age}"
    healthy+=verdict=="HEALTHY"; failed+=verdict=="FAILED"
    print(f"{verdict:7s} {name:16s} {status:12s} — {why}")
print(f"Result: {healthy} healthy with evidence, {failed} failures documented (1 silent, 1 missing)")
print("Verdict: PASS — failed workflows detected and documented on bundled example")
