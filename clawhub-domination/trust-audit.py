#!/usr/bin/env python3
"""Trust barrier audit: scan+detail for all 221 catalog slugs + missing heroes.
Read-only live ClawHub public API. Polite delay. Unknown=null never zero."""
import json, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

BASE="https://clawhub.ai"; ROOT=Path(__file__).parent
HEROES=["skill-safety-checker","arc-examiner","rag-citation-checker","verification-checker","secret-leak-scanner","cron-monitor-watchdog","webhook-replay-guard","stripe-payment-guard"]

def fetch(url, retries=2):
    last=(None,"")
    for a in range(retries+1):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"arc-trust-audit/1 (+arcopengovernance.org)","Accept":"application/json"})
            with urllib.request.urlopen(req,timeout=25) as r:
                return r.status,json.loads(r.read().decode("utf-8","replace"))
        except urllib.error.HTTPError as e:
            body=e.read().decode("utf-8","replace")[:500]
            if e.code in (429,500,502,503) and a<retries:
                time.sleep(2*(a+1)); last=(e.code,body); continue
            return e.code,{"error":body}
        except Exception as e:
            last=(None,str(e))
            if a<retries: time.sleep(2)
    return last[0],{"error":last[1]}

def main():
    retitle=json.load(open(ROOT/"retitle-map.json"))
    entries=retitle["entries"]; meta={e["slug"]:e for e in entries}
    slugs=[e["slug"] for e in entries]
    # add missing heroes not in catalog
    extra=[s for s in HEROES if s not in meta]
    wanted=slugs+extra
    ts=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    def one(slug):
        q=urllib.parse.quote(slug)
        ds,detail=fetch(f"{BASE}/api/v1/skills/{q}")
        ss,scan=fetch(f"{BASE}/api/v1/skills/{q}/scan")
        row={"slug":slug,"hero":slug in HEROES,"family":(meta.get(slug) or {}).get("family"),
             "domain":(meta.get(slug) or {}).get("domain"),"in_catalog_221":slug in meta,
             "detail_http":ds,"scan_http":ss}
        if ds==200 and "skill" in detail:
            sk=detail["skill"]; stats=sk.get("stats") or {}
            row.update({"exists":True,"owner":(detail.get("owner") or {}).get("handle"),
              "display_name":sk.get("displayName"),"summary":sk.get("summary"),
              "downloads":stats.get("downloads"),"installs":stats.get("installs"),
              "stars":stats.get("stars"),"versions":stats.get("versions"),
              "version":(detail.get("latestVersion") or {}).get("version"),
              "moderation_detail":detail.get("moderation")})
        else:
            row.update({"exists":False if ds==404 else None,"owner":None,"downloads":None,
              "installs":None,"stars":None,"version":None,"detail_error":str(detail.get("error"))[:300]})
        if ss==200 and "security" in scan:
            sec=scan.get("security") or {}; scanners=sec.get("scanners") or {}
            llm=scanners.get("llm") or {}; spec=scanners.get("skillspector") or {}
            row.update({"scan_status":sec.get("status"),"has_warnings":sec.get("hasWarnings"),
              "has_scan_result":sec.get("hasScanResult"),"checked_at_ms":sec.get("checkedAt"),
              "sha256":sec.get("sha256hash"),"moderation_scan":scan.get("moderation"),
              "skillspector":{k:spec.get(k) for k in ("status","score","severity","recommendation","issueCount")},
              "llm":{k:llm.get(k) for k in ("status","verdict","confidence","summary","guidance")},
              "dimensions":llm.get("dimensions"),"findings":llm.get("findings")})
        else:
            row.update({"scan_status":None,"scan_error":str(scan.get("error"))[:300]})
        time.sleep(0.15)
        return row
    with ThreadPoolExecutor(max_workers=8) as ex:
        rows=list(ex.map(one,wanted))
    catalog=[r for r in rows if r["in_catalog_221"]]
    counts=Counter(r.get("scan_status") or "unknown" for r in catalog)
    buyer=[r for r in catalog if r["family"]!="pos"]
    bcounts=Counter(r.get("scan_status") or "unknown" for r in buyer)
    out={"schema":"arc-clawhub-trust-audit/1","generated_at_utc":ts,"source":"clawhub.ai public API /skills/{slug} + /scan",
         "discipline":"read-only; downloads=retrieval events never users; unknown=null never zero",
         "catalog_total":len(catalog),"counts_catalog":dict(counts),
         "buyer_nonpos_total":len(buyer),"counts_buyer_nonpos":dict(bcounts),
         "extra_missing_heroes":extra,"rows":rows}
    (ROOT/"trust-audit-2026-12-16.json").write_text(json.dumps(out,indent=1))
    print(json.dumps({"catalog":len(catalog),"counts":dict(counts),"buyer":len(buyer),"bcounts":dict(bcounts),"extra":extra},indent=1))
    for r in rows:
        if r.get("scan_status") not in ("clean",None) or r["hero"] or r["slug"]=="consequence-boundary-audit":
            print(r["slug"],r.get("scan_status"),r.get("downloads"),r.get("installs"),(r.get("llm") or {}).get("summary"))

if __name__=="__main__": main()
