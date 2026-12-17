#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
source="Revenue was $4.2M in Q3. The pilot ran in 3 cities. Churn fell to 2%."
claims=[("Revenue was $4.2M in Q3","$4.2M"),("Pilot ran in 12 cities","12 cities"),
        ("Churn fell to 2%","2%"),("CEO endorsed the rollout",None)]
print("Hallucination Verification demo — claim-by-claim vs source")
for claim,needle in claims:
    if needle is None: v="INSUFFICIENT_EVIDENCE (no source)"
    elif needle in source: v="SUPPORTED"
    else: v="UNSUPPORTED/CONTRADICTED by source"
    print(f"- {claim}: {v}")
print("Verdict: REVIEW — 2 supported, 1 contradicted, 1 insufficient; nothing upgraded")
