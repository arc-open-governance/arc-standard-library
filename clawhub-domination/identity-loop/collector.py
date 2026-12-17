#!/usr/bin/env python3
"""ARC participation-receipt collector — prototype, stdlib only.

Voluntary, pseudonymous, actor-signed receipts. The private key is
generated and held by the actor and never transmitted. No network calls.
No IP/UA/device data exists in the schema.

WARNING: Ed25519 below is pure-Python reference code (RFC 8032), NOT
constant-time. Production actors should use an audited Ed25519 library
or ARC door signing. Wire format / schema are unchanged either way.

Usage:
  collector.py init   --key actor.key [--force]
  collector.py emit   --key actor.key --log receipts.jsonl --event install \
                      --slug api-retry-idempotency --version 0.2.1 \
                      --consent register-history [--synthetic] [--value-id V ...]
  collector.py verify --log receipts.jsonl
  collector.py history --log receipts.jsonl
  collector.py demo   --out examples/synthetic-complete-history.jsonl
  collector.py tracker --dir histories/   # counts complete histories, 0/100 honest
"""
import argparse, base64, hashlib, json, os, sys, uuid
from datetime import datetime, timezone
from pathlib import Path

EVENT_TYPES = ["discover","install","apply-value","failure","evidence",
               "examination","correction","return"]
GRADES = ["self-reported","door-witnessed","independently-verified"]

# --- Ed25519 (RFC 8032 reference, pure python) ---
_q = 2**255 - 19
_l = 2**252 + 27742317777372353535851937790883648493
def _H(m): return hashlib.sha512(m).digest()
def _expmod(b,e,m):
    r=1
    while e>0:
        if e&1: r=(r*b)%m
        b=(b*b)%m; e>>=1
    return r
def _inv(x): return _expmod(x,_q-2,_q)
_d = (-121665 * _inv(121666)) % _q
_I = _expmod(2,(_q-1)//4,_q)
def _xrecover(y):
    xx=(y*y-1)*_inv(_d*y*y+1); x=_expmod(xx,(_q+3)//8,_q)
    if (x*x-xx)%_q!=0: x=(x*_I)%_q
    if x%2!=0: x=_q-x
    return x
_By=(4*_inv(5))%_q; _Bx=_xrecover(_By); _B=[_Bx,_By,1,_Bx*_By%_q]
def _edwards(P,Q):
    # extended coordinates (X,Y,Z,T), a=-1 twisted Edwards — fast, no inversions
    X1,Y1,Z1,T1=P; X2,Y2,Z2,T2=Q
    A=(Y1-X1)*(Y2-X2)%_q; B=(Y1+X1)*(Y2+X2)%_q; C=2*_d*T1*T2%_q; D=2*Z1*Z2%_q
    E=(B-A)%_q; F=(D-C)%_q; G=(D+C)%_q; H=(B+A)%_q
    return [E*F%_q,G*H%_q,F*G%_q,E*H%_q]
def _scalarmult(P,e):
    Q=[0,1,1,0]
    while e>0:
        if e&1: Q=_edwards(Q,P)
        P=_edwards(P,P); e>>=1
    return Q
def _to_affine(P):
    X,Y,Z,T=P; zi=_inv(Z); return [X*zi%_q,Y*zi%_q]
def _encodeint(y): return y.to_bytes(32,"little")
def _encodepoint(P):
    x,y=_to_affine(P) if len(P)==4 else P; bits=[(y>>i)&1 for i in range(255)]+[x&1]
    return bytes(sum(bits[i*8+j]<<j for j in range(8)) for i in range(32))
def _bit(h,i): return (h[i//8]>>(i%8))&1
def _publickey(seed32):
    h=_H(seed32); a=2**254+sum(2**i*_bit(h,i) for i in range(3,254))
    return _encodepoint(_scalarmult(_B,a))
def _Hint(m):
    h=_H(m); return sum(2**i*_bit(h,i) for i in range(512))
def _signature(m,seed32,pk):
    h=_H(seed32); a=2**254+sum(2**i*_bit(h,i) for i in range(3,254))
    r=_Hint(h[32:]+m); R=_scalarmult(_B,r)
    S=(r+_Hint(_encodepoint(R)+pk+m)*a)%_l
    return _encodepoint(R)+_encodeint(S)
def _decodeint(s): return int.from_bytes(s,"little")
def _decodepoint(s):
    y=sum(2**i*_bit(s,i) for i in range(255)); x=_xrecover(y)
    if x&1 != _bit(s,255): x=_q-x
    return [x,y,1,x*y%_q]
def _checkvalid(sig,m,pk):
    if len(sig)!=64: return False
    R=_decodepoint(sig[:32]); A=_decodepoint(pk); S=_decodeint(sig[32:])
    if S>=_l: return False
    h=_Hint(sig[:32]+pk+m)
    return _to_affine(_scalarmult(_B,S))==_to_affine(_edwards(R,_scalarmult(A,h)))

# --- receipts ---
def canonical(receipt):
    body={k:v for k,v in receipt.items() if k not in ("signature","countersignatures")}
    return json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def receipt_hash(receipt):
    return hashlib.sha256(canonical(receipt)).hexdigest()
def actor_id(pk): return "arc-actor:"+hashlib.sha256(pk).hexdigest()[:32]
def now_iso(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def make_receipt(seed,event_type,consent="register-history",synthetic=False,
                 slug=None,version=None,value_ids=None,failure_class=None,
                 evidence_hashes=None,examination_ref=None,related=None,
                 prev_hash=None,grade="self-reported",independence="unknown",
                 occurred_at=None,door_receipt_id=None):
    if event_type not in EVENT_TYPES: raise ValueError(f"bad event {event_type}")
    pk=_publickey(seed); ts=occurred_at or now_iso()
    r={"schema":"arc-participation-receipt/1","receipt_id":str(uuid.uuid4()),
       "actor":{"actor_id":actor_id(pk),
                "public_key_ed25519_b64":base64.b64encode(pk).decode(),
                "independence":independence},
       "event_type":event_type,"occurred_at":ts,
       "consent":{"scope":consent,"granted_at":ts,"revocable":True},
       "synthetic":bool(synthetic),"evidence_grade":grade,
       "links":{"prev_receipt_hash":prev_hash}}
    if slug: r["instrument"]={"slug":slug,**({"version":version} if version else {})}
    if value_ids: r["value_ids"]=sorted(set(value_ids))
    if failure_class: r["outcome"]={"failure_class":failure_class}
    if evidence_hashes: r["evidence"]={"hashes":evidence_hashes,"redaction":"hash-only"}
    if examination_ref: r["links"]["examination_ref"]=examination_ref
    if related: r["links"]["related_receipt_ids"]=related
    if door_receipt_id: r["links"]["door_receipt_id"]=door_receipt_id
    sig=_signature(canonical(r),seed,pk)
    r["signature"]={"alg":"ed25519","value_b64":base64.b64encode(sig).decode(),
                    "signed_fields":"canonical-json-without-signature-and-countersignatures"}
    return r

def verify_receipt(r):
    try:
        pk=base64.b64decode(r["actor"]["public_key_ed25519_b64"])
        if r["actor"]["actor_id"]!=actor_id(pk): return False,"actor_id mismatch"
        sig=base64.b64decode(r["signature"]["value_b64"])
        return (_checkvalid(sig,canonical(r),pk),"ok" if _checkvalid(sig,canonical(r),pk) else "bad signature")
    except Exception as e:
        return False,str(e)

def load_log(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]

def assess_history(receipts):
    """Return completeness assessment; synthetic never counts."""
    out={"receipts":len(receipts),"complete":False,"counts_toward_milestone":False,
         "stages_present":[],"stages_missing":list(EVENT_TYPES),"problems":[]}
    if not receipts: out["problems"].append("empty"); return out
    actors={r["actor"]["actor_id"] for r in receipts}
    if len(actors)!=1: out["problems"].append(f"{len(actors)} actors")
    prev=None
    for r in receipts:
        ok,why=verify_receipt(r)
        if not ok: out["problems"].append(f"{r['event_type']}: {why}")
        if r["links"].get("prev_receipt_hash")!=prev:
            out["problems"].append(f"{r['event_type']}: chain break")
        prev=receipt_hash(r)
    seen=[]
    for r in receipts:
        if r["event_type"] not in seen: seen.append(r["event_type"])
    out["stages_present"]=[e for e in EVENT_TYPES if e in seen]
    out["stages_missing"]=[e for e in EVENT_TYPES if e not in seen]
    order=[EVENT_TYPES.index(e) for e in seen]
    if order!=sorted(order): out["problems"].append("stages out of causal order")
    values=set()
    for r in receipts:
        if r["event_type"]=="apply-value": values.update(r.get("value_ids",[]))
    out["distinct_value_ids"]=sorted(values)
    out["exemplar_strength_3_values"]=len(values)>=3
    grades=[GRADES.index(r["evidence_grade"]) for r in receipts]
    out["history_grade"]=GRADES[min(grades)] if grades else None
    out["independence"]=receipts[0]["actor"].get("independence","unknown")
    out["synthetic"]=any(r.get("synthetic") for r in receipts)
    out["complete"]=not out["stages_missing"] and not out["problems"]
    out["counts_toward_milestone"]=bool(out["complete"] and not out["synthetic"]
                                        and out["independence"]=="verified")
    return out

def demo_history(seed=None):
    """Synthetic exemplar: full 8-stage sequence, labeled synthetic."""
    seed=seed or hashlib.sha256(b"arc-synthetic-exemplar-seed").digest()
    slug="api-retry-idempotency"; prev=None; out=[]; ids={}
    steps=[("discover",dict(slug=slug)),
           ("install",dict(slug=slug,version="0.2.1")),
           ("apply-value",dict(slug=slug,value_ids=["EXAMPLE-VALUE-1","EXAMPLE-VALUE-2","EXAMPLE-VALUE-3"])),
           ("failure",dict(slug=slug,failure_class="duplicate-action-on-retry")),
           ("evidence",dict(evidence_hashes=[hashlib.sha256(b"synthetic-evidence").hexdigest()])),
           ("examination",dict(examination_ref="SYNTHETIC-EXAM-EXAMPLE")),
           ("correction",dict(slug=slug,version="0.2.2")),
           ("return",dict(slug=slug))]
    for i,(ev,kw) in enumerate(steps):
        if ev=="correction": kw["related"]=[ids["examination"],ids["failure"]]
        r=make_receipt(seed,ev,synthetic=True,prev_hash=prev,
                       occurred_at=f"2026-12-16T00:0{i}:00Z",independence="unknown",**kw)
        ids[ev]=r["receipt_id"]; prev=receipt_hash(r); out.append(r)
    return out

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("init"); a.add_argument("--key",required=True); a.add_argument("--force",action="store_true")
    a=sub.add_parser("emit"); a.add_argument("--key",required=True); a.add_argument("--log",required=True)
    a.add_argument("--event",required=True,choices=EVENT_TYPES); a.add_argument("--slug"); a.add_argument("--version")
    a.add_argument("--value-id",action="append",default=[]); a.add_argument("--failure-class")
    a.add_argument("--evidence-hash",action="append",default=[]); a.add_argument("--examination-ref")
    a.add_argument("--consent",default="register-history",
                   choices=["register-receipt","register-history","public-standing"])
    a.add_argument("--synthetic",action="store_true")
    for name in ("verify","history"):
        a=sub.add_parser(name); a.add_argument("--log",required=True)
    a=sub.add_parser("demo"); a.add_argument("--out",required=True)
    a=sub.add_parser("tracker"); a.add_argument("--dir",required=True)
    args=p.parse_args(argv)

    if args.cmd=="init":
        kp=Path(args.key)
        if kp.exists() and not args.force: print("refusing overwrite (use --force)"); return 2
        seed=os.urandom(32); kp.write_bytes(seed); os.chmod(kp,0o600)
        pk=_publickey(seed)
        print(json.dumps({"actor_id":actor_id(pk),
          "public_key_ed25519_b64":base64.b64encode(pk).decode(),
          "key_file":str(kp),"note":"private key stays yours; never transmit"},indent=1)); return 0
    if args.cmd=="emit":
        seed=Path(args.key).read_bytes()
        if len(seed)!=32: print("key must be 32-byte seed"); return 2
        log=Path(args.log); prev=None
        if log.exists() and log.read_text().strip():
            prev=receipt_hash(load_log(log)[-1])
        r=make_receipt(seed,args.event,consent=args.consent,synthetic=args.synthetic,
                       slug=args.slug,version=args.version,value_ids=args.value_id or None,
                       failure_class=args.failure_class,
                       evidence_hashes=args.evidence_hash or None,
                       examination_ref=args.examination_ref,prev_hash=prev)
        with log.open("a") as f: f.write(json.dumps(r,sort_keys=True)+"\n")
        print(json.dumps({"receipt_id":r["receipt_id"],"event":args.event,
                          "hash":receipt_hash(r)},indent=1)); return 0
    if args.cmd in ("verify","history"):
        receipts=load_log(args.log); a=assess_history(receipts)
        print(json.dumps(a,indent=1))
        return 0 if not a["problems"] else 1
    if args.cmd=="demo":
        receipts=demo_history(); out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text("\n".join(json.dumps(r,sort_keys=True) for r in receipts)+"\n")
        print(json.dumps(assess_history(receipts),indent=1)); return 0
    if args.cmd=="tracker":
        verified=claimed=0
        for f in sorted(Path(args.dir).glob("*.jsonl")):
            a=assess_history(load_log(f))
            if a["counts_toward_milestone"]: verified+=1
            elif a["complete"] and not a["synthetic"]: claimed+=1
        print(json.dumps({"milestone":"first-100-complete-participation-histories",
          "count_verified_independent_complete":verified,
          "count_claimed_complete":claimed,"target":100,
          "status":f"{verified}/100"},indent=1)); return 0
    return 2

if __name__=="__main__":
    sys.exit(main())
