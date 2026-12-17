#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
ledger=[("t1",250),("t2",90),("t3",40),("t4",120)]
processor=[("t1",250),("t2",90),("t3",45),("t5",75),("t5",75)]
L=dict(ledger); P={}
dups=[]
for k,v in processor:
    if k in P: dups.append(k)
    P[k]=v
matched=[k for k in L if k in P and L[k]==P[k]]
mismatch=[(k,L[k],P[k]) for k in L if k in P and L[k]!=P[k]]
only_l=[k for k in L if k not in P]; only_p=[k for k in P if k not in L]
print("Transaction Reconciliation demo — ledger vs processor (bundled test data)")
print(f"MATCHED {matched}"); print(f"AMOUNT MISMATCH {mismatch}")
print(f"ONLY IN LEDGER {only_l}  ONLY IN PROCESSOR {only_p}  DUPLICATES {dups}")
print(f"Totals ledger=${sum(L.values())} processor(unique)=${sum(P.values())}")
ok = not (mismatch or only_l or only_p or dups)
print("Verdict:", "RECONCILED" if ok else "REVIEW — 4 exceptions listed above, none dropped")
assert matched==["t1","t2"] and mismatch and dups==["t5"]
