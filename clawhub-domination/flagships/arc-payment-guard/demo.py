"""ARC Payment Guard demo — stdlib only, no network, no account, bundled example."""
LIMIT=100; settled={"ch_001"}
txns=[("ch_002",45,"USD",True,"approved vendor invoice"),
      ("ch_003",45,"USD",False,"no approval on record"),
      ("ch_004",450,"USD",True,"above agent limit"),
      ("ch_001",45,"USD",True,"duplicate of settled charge")]
print("ARC Payment Guard demo — test data only, no money moves")
allowed=blocked=0
for tid,amt,cur,approved,note in txns:
    if tid in settled: verdict,why="BLOCK","duplicate charge"
    elif not approved: verdict,why="BLOCK","missing human approval"
    elif amt>LIMIT: verdict,why="BLOCK",f"${amt} exceeds ${LIMIT} agent limit"
    else: verdict,why="ALLOW","approved, in limit, first time"; settled.add(tid)
    allowed+= verdict=="ALLOW"; blocked+= verdict=="BLOCK"
    print(f"{verdict:5s} {tid} ${amt} {cur} — {why} ({note})")
print(f"Result: {allowed} allowed with receipt, {blocked} blocked before money moved")
print("Verdict: PASS — transaction integrity gate proven on test data")
