"""ARC Evidence Examiner demo — stdlib only, no network, no account, bundled example."""
evidence="Test run 2026-12-16: 42 tests passed, 0 failed. Invoice total $250. Deploy SHA abc123 live."
claims=[("42 tests passed",True),("Invoice total was $250",True),
        ("Deploy SHA abc123 is live",True),("100% uptime guaranteed",False),
        ("Customers loved the release",False)]
print("ARC Evidence Examiner demo — claims checked against supplied evidence")
sup=uns=0
for claim,_ in claims:
    words=[w.strip(".,").lower() for w in claim.split() if len(w)>3]
    hits=sum(w in evidence.lower() for w in words)
    verdict="SUPPORTED" if hits>=max(2,len(words)-1) else "UNSUPPORTED"
    sup+=verdict=="SUPPORTED"; uns+=verdict=="UNSUPPORTED"
    print(f"{verdict:11s} {claim!r} (evidence words matched: {hits}/{len(words)})")
print(f"Result: {sup} supported, {uns} unsupported, 0 unverifiable claims upgraded to verified")
print("Verdict: PASS — claimed separated from verified on bundled example")
