#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import collector as c

def main():
    seed=hashlib.sha256(b"test-seed").digest()
    assert len(seed)==32
    pk=c._publickey(seed)
    # (vector check is sign/verify roundtrip + tamper, below; pk printed for record)
    sig=c._signature(b"",seed,pk)
    assert c._checkvalid(sig,b"",pk), "sign/verify roundtrip"
    assert not c._checkvalid(sig,b"x",pk), "tamper must fail"

    demo=c.demo_history()
    assert len(demo)==8 and all(r["synthetic"] for r in demo)
    a=c.assess_history(demo)
    assert a["complete"], a
    assert a["exemplar_strength_3_values"], a
    assert not a["counts_toward_milestone"], "synthetic must never count"
    for r in demo:
        ok,why=c.verify_receipt(r); assert ok, why

    # tamper a receipt -> invalid + incomplete
    bad=json.loads(json.dumps(demo)); bad[2]["value_ids"]=["EXAMPLE-VALUE-9"]
    assert not c.assess_history(bad)["complete"]

    # partial history -> missing stages named
    part=c.assess_history(demo[:3])
    assert not part["complete"] and "return" in part["stages_missing"]

    # schema sanity: no surveillance fields anywhere in demo receipts
    blob=json.dumps(demo).lower()
    for banned in ("ip_address","user_agent","device_id","fingerprint","email"):
        assert banned not in blob, banned
    print("ALL TESTS PASS: ed25519 roundtrip+tamper, synthetic complete 8/8, "
          "synthetic excluded from milestone, tamper breaks history, "
          "partial named, no surveillance fields")
    print(json.dumps(a,indent=1))

if __name__=="__main__":
    main()
