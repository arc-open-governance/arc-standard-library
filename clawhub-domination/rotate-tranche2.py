#!/usr/bin/env python3
"""Tranche 2 rotation 2026-12-17: remaining listings not updated today PT,
heroes excluded, body-preserving patch bumps, wave 200 held."""
import json,pathlib,re,subprocess,sys,time,urllib.parse,datetime,hashlib
HERE=pathlib.Path(__file__).resolve().parent
CLI=HERE/".clawhub-cli/bin/clawhub"; OWNER="arc-open-governance"
RECEIPTS=HERE/"rotation-tranche2-receipts-2026-12-17.jsonl"
STAGE=HERE/"rotation-tranche2-stage"
HEROES={"cron-monitor-watchdog","pr-verification-gate","skill-safety-checker","api-retry-idempotency","arc-examiner"}
CUT=datetime.datetime(2026,12,17,8,0,tzinfo=datetime.timezone.utc).timestamp()*1000
def curl(u):
    r=subprocess.run(["curl","-s","-A","Mozilla/5.0","--max-time","30",u],capture_output=True,text=True)
    return json.loads(r.stdout)
def census():
    items=[];cur=None
    while True:
        u="https://clawhub.ai/api/v1/skills?owner="+OWNER+"&limit=100"
        if cur: u+="&cursor="+urllib.parse.quote(cur)
        d=curl(u); items+=d["items"]; cur=d.get("nextCursor")
        if not cur: return items
def main():
    dry="--execute" not in sys.argv
    items=census()
    print(f"census {len(items)} listings dl={sum(i['stats']['downloads'] for i in items)} installs={sum(i['stats']['installs'] for i in items)}",flush=True)
    queue=[i for i in items if i["updatedAt"]<CUT and i["slug"] not in HEROES]
    queue.sort(key=lambda i:-i["stats"]["downloads"])
    print(f"tranche queue {len(queue)} (not updated 2026-12-17 PT, heroes excluded)",flush=True)
    submitted=set()
    if RECEIPTS.exists():
        for line in RECEIPTS.read_text().splitlines():
            try: r=json.loads(line)
            except: continue
            if r.get("mode")=="execute" and r.get("cli_rc")==0: submitted.add(r["slug"])
    ok=fail=skip=0
    for n,it in enumerate(queue,1):
        slug=it["slug"]
        if slug in submitted: print(f"[{n}/{len(queue)}] {slug} SKIP submitted",flush=True); skip+=1; continue
        live=curl("https://clawhub.ai/api/v1/skills/"+slug+"?owner="+OWNER).get("skill") or {}
        body=live.get("description") or ""
        if not body.strip(): print(f"[{n}] {slug} STAGE-FAIL empty body",flush=True); fail+=1; continue
        d=STAGE/slug; d.mkdir(parents=True,exist_ok=True); (d/"SKILL.md").write_text(body)
        topics=[re.sub(r"[^a-z0-9-]","",t.lower()).strip("-") for t in (live.get("topics") or [])]
        topics=[t for t in dict.fromkeys(topics) if t][:5]
        cats=it.get("categories") or ["agents"]
        cmd=[str(CLI),"skill","publish",str(d),"--slug",slug,"--owner",OWNER,
             "--name",live.get("displayName") or it["displayName"],
             "--categories",",".join(cats),"--topics",",".join(topics),
             "--changelog","Rotation tranche 2026-12-17: freshness update to existing listing; body preserved from live.","--json"]
        if dry: cmd.append("--dry-run")
        r=subprocess.run(cmd,capture_output=True,text=True)
        rec={"slug":slug,"mode":"dry-run" if dry else "execute","before_version":it["latestVersion"]["version"],
             "before_updatedAt":it["updatedAt"],"downloads":it["stats"]["downloads"],
             "staged_sha256":hashlib.sha256(body.encode()).hexdigest(),
             "cli_rc":r.returncode,"cli_out":(r.stdout or r.stderr).strip()[:600]}
        if r.returncode==0 and not dry:
            time.sleep(3)
            rb=curl("https://clawhub.ai/api/v1/skills/"+slug+"?owner="+OWNER).get("skill") or {}
            rec["readback"]={"displayName":rb.get("displayName"),"updatedAt":rb.get("updatedAt")}
            # version readback via census item later; pending-publication acceptable stage
        with RECEIPTS.open("a") as f: f.write(json.dumps(rec,ensure_ascii=False)+"\n")
        good=r.returncode==0; ok+=good; fail+=not good
        print(f"[{n}/{len(queue)}] {slug} {'OK' if good else 'FAIL'} v{it['latestVersion']['version']} dl={it['stats']['downloads']} {rec['cli_out'][:120]}",flush=True)
        if r.returncode!=0 and "429" in (r.stdout+r.stderr): print("HARD STOP 429"); return 4
        if not dry: time.sleep(2)
    print(f"done mode={'dry-run' if dry else 'execute'} ok={ok} fail={fail} skip={skip}")
    items=census(); print(f"catalog after {len(items)} dl={sum(i['stats']['downloads'] for i in items)} installs={sum(i['stats']['installs'] for i in items)}")
    return 0 if fail==0 else 1
if __name__=="__main__": raise SystemExit(main())
