#!/usr/bin/env python3
"""Bundled demo — stdlib only, no network, test data."""
checks=[("version matches release v2.4.1","v2.4.1 live",True),
        ("health endpoint 200","200 in 84ms",True),
        ("smoke: checkout flow","passed",True),
        ("migration state recorded",None,False),
        ("rollback path named","revert to v2.4.0",True)]
print("Production Deployment Verification demo — evidence, not assertion")
for name,ev,ok in checks: print(f"- {name}: {ev or 'NO EVIDENCE'} [{'OK' if ok else 'MISSING'}]")
verdict="VERIFIED" if all(ok for _,_,ok in checks) else "NOT_VERIFIED — migration evidence missing"
print("Verdict:",verdict,"(ceiling: never 'deployed successfully' on partial evidence)")
assert verdict.startswith("NOT_VERIFIED")
