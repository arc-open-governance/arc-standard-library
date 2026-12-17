#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
caps={"api":50,"ads":100}; spent={"api":0,"ads":0}; DAY_CAP=120
attempts=[("api",30),("ads",80),("api",25),("ads",30)]
print("Agent Spending demo — caps enforced before purchase (test data)")
for cat,amt in attempts:
    total=sum(spent.values())
    if spent[cat]+amt>caps[cat] or total+amt>DAY_CAP:
        print(f"BLOCK {cat} ${amt} (category ${spent[cat]}/${caps[cat]}, day ${total}/${DAY_CAP})")
    else:
        spent[cat]+=amt; print(f"ALLOW {cat} ${amt} receipt spent=${spent[cat]} day=${sum(spent.values())}")
print("Verdict: caps held; over-cap attempts blocked and logged, cap never self-raised")
assert spent=={"api":30,"ads":80}
