#!/usr/bin/env python3
"""ClawHub rank ledger + per-slug telemetry (ARC domination lane).

Live public API: GET https://clawhub.ai/api/v1/search?q=&limit=20
                 GET https://clawhub.ai/api/v1/skills/{slug}
                 GET https://clawhub.ai/api/v1/skills/{slug}/scan (heroes)
                 GET https://clawhub.ai/api/v1/trending?kind=skills
Discipline: unknown = null, never zero. Downloads are retrieval events,
never users. Append-only JSONL history + latest JSON + markdown reading.
Cron-ready: idempotent per run (timestamped snapshot), exit 0 if >=1 query
succeeded, 2 if all queries failed, 1 on usage/config error.
"""
import argparse, concurrent.futures, json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://clawhub.ai"
ARC_OWNER = "arc-open-governance"
# --- Query cohorts -------------------------------------------------------
# BENCHMARK-31: original fixed cohort, NEVER change queries/order/rings.
# Growth cannot be manufactured by changing what we measure; all headline
# coverage targets (top5 %, #1 count) are scored on this cohort alone.
# EXPANSION-119: added 2026-12-16 (72h offensive) across five territories.
# Total ledger = 150 queries. Territories:
#   transaction-integrity, autonomous-authority, evidence-integrity,
#   operational-reliability, agent-governance
_BENCHMARK = [
    (1, "examination", "evidence-integrity"),
    (1, "citation", "evidence-integrity"),
    (1, "cron", "operational-reliability"),
    (1, "webhook", "transaction-integrity"),
    (1, "terraform", "operational-reliability"),
    (1, "secret", "autonomous-authority"),
    (1, "verification", "evidence-integrity"),
    (1, "trading", "transaction-integrity"),
    (1, "budget", "autonomous-authority"),
    (1, "stripe", "transaction-integrity"),
    (1, "wallet", "autonomous-authority"),
    (1, "mcp", "autonomous-authority"),
    (2, "agent safety", "agent-governance"),
    (2, "guardrails", "agent-governance"),
    (2, "prompt injection", "agent-governance"),
    (2, "audit", "evidence-integrity"),
    (2, "memory", "operational-reliability"),
    (2, "handoff", "operational-reliability"),
    (2, "idempotency", "transaction-integrity"),
    (2, "permissions", "autonomous-authority"),
    (2, "compliance", "agent-governance"),
    (2, "eval", "evidence-integrity"),
    (2, "fact check", "evidence-integrity"),
    (2, "hallucination", "evidence-integrity"),
    (2, "retry", "transaction-integrity"),
    (2, "monitoring", "operational-reliability"),
    (2, "security audit", "agent-governance"),
    (3, "skill safety checker", "agent-governance"),
    (3, "silent failure", "operational-reliability"),
    (3, "citation checker", "evidence-integrity"),
    (3, "secret leak scanner", "autonomous-authority"),
]
_EXPANSION = {
 "transaction-integrity": [
  "payment guard","duplicate payment","double charge","payment approval",
  "transaction reconciliation","settlement verification","agent spending",
  "spend limit","invoice audit","refund guard","checkout verification",
  "order verification","billing audit","subscription audit","expense approval",
  "wallet guard","crypto payment guard","stripe webhook","payment idempotency",
  "transaction audit","financial guardrails","purchase approval",
  "budget enforcement","cost guard"],
 "autonomous-authority": [
  "authorization","agent permissions","tool permissions","access control",
  "approval workflow","workflow approval","human approval","permission boundary",
  "least privilege","oauth scope","api key permissions","agent authority",
  "delegated authority","spending authority","action approval",
  "policy enforcement","role based access","credential guard","secret management",
  "data access control","mcp permissions","tool approval","sandbox permissions",
  "file access guard"],
 "evidence-integrity": [
  "hallucination verification","data provenance","citation verification",
  "source verification","fact verification","claim verification","evidence audit",
  "audit trail","provenance tracking","output verification","research verification",
  "document verification","data quality audit","record verification",
  "receipt verification","signed receipt","attestation","execution receipt",
  "agent receipts","verifiable output","truth verification","reference checker",
  "quote verification","number verification"],
 "operational-reliability": [
  "memory integrity","agent monitoring","workflow monitoring","cron monitoring",
  "silent failure detection","failure detection","error monitoring",
  "uptime monitoring","health check","job monitoring","queue monitoring",
  "retry logic","timeout handling","incident detection","log audit",
  "deployment verification","rollback verification","backup verification",
  "database migration guard","api reliability","webhook reliability",
  "task completion verification","agent reliability","production guardrails"],
 "agent-governance": [
  "compliance evidence","agent accountability","autonomous governance",
  "agent governance","ai governance","ai alignment","alignment verification",
  "policy compliance","regulatory compliance","governance audit","agent audit",
  "safety guardrails","ai safety","agent oversight","human oversight",
  "risk management","agent risk","responsible ai","ai ethics","model governance",
  "decision audit","accountability audit","governance framework"],
}
# (ring, query, territory, cohort); expansion ring=4
QUERIES = [(r, q, t, "benchmark-31") for r, q, t in _BENCHMARK] + [
    (4, q, t, "expansion-119") for t, qs in _EXPANSION.items() for q in qs]
assert len(_BENCHMARK) == 31, len(_BENCHMARK)
assert sum(len(v) for v in _EXPANSION.values()) == 119
assert len(QUERIES) == 150 and len({q for _, q, _, _ in QUERIES}) == 150, "dup queries"
HEROES = ["skill-safety-checker","arc-examiner","rag-citation-checker",
          "verification-checker","secret-leak-scanner","cron-monitor-watchdog",
          "webhook-replay-guard","stripe-payment-guard"]
# Known buyer-vocabulary slugs from census-gen2 (88 non-pos listings, Dec 16)
BUYER_SLUGS = """arc-examiner ccb-quick arc-collection-independent-checks
rag-citation-checker arc-evidence-builder arc-research-reproducer
arc-citation-examiner trading-signal-verifier
arc-collection-consequential-precedents
arc-collection-filing-and-record-discipline arc-collection-served-vs-stored
arc-collection-verification-and-witnesses deep-research-audit
spreadsheet-formula-audit github-release-verifier web-source-verifier
sql-injection-audit sql-query-safety-check prompt-injection-verifier
arc-failure-hook arc-collection-receipts-and-provenance arc-standard-library
cron-monitor-watchdog pr-verification-gate llm-cost-budget-guard
arc-production-accountant arc-claim-challenger arc-cost-analyst
arc-failure-journal session-log-auditor arc-knowledge-reuse
model-usage-audit planning-with-receipts arc-independent-reviewer
playwright-test-verifier email-send-guard clean-skill-creator
arc-collection-retry-and-idempotency arc-collection-silence-and-monitors
self-improving-receipts api-retry-idempotency
arc-collection-counts-and-denominators arc-collection-ledger-provenance-core
api-contract-verifier invoice-reconciliation-audit agent-guardrails-audit
code-review-verifier memory-integrity-check arc-research-continuity
arc-memory-examiner find-alignment-skills accountable-agent-memory
arc-collection-summaries-and-memory docker-container-guard
consequence-boundary-audit skill-boundary-audit mcp-tool-permissions
arc-permission-review arc-handoff-review
arc-collection-handoffs-and-continuity arc-collection-scope-and-permissions
desktop-shell-guard signed-update-verifier agent-handoff-verifier
proactive-agent-guard arc-mcp-security-suite arc-finance-and-payments-suite
secret-leak-scanner arc-memory-and-handoff-suite oauth-token-hygiene
ai-alignment-check security-boundary-scan agent-safety-check
outbound-comms-guard eval-contamination-audit webhook-replay-guard
docker-security-audit stripe-payment-guard wallet-spend-cap
arc-collection-cost-and-budget database-migration-guard
arc-completion-examiner arc-check-my-work browser-action-guard
terraform-plan-guard compliance-evidence-pack testing-phantom-green-audit
take-a-value""".split()

_CACHE = {}
def fetch(url, timeout=25, retries=2):
    if url in _CACHE: return _CACHE[url]
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "arc-rank-ledger/1 (+arcopengovernance.org)",
                "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            if e.code in (429, 500, 502, 503) and attempt < retries:
                time.sleep(2 * (attempt + 1)); last = (e.code, body); continue
            return e.code, {"error": body}
        except Exception as e:  # timeout/DNS/etc: record honestly, retry once
            last = (None, str(e))
            if attempt < retries:
                time.sleep(2)
    return last[0], {"error": last[1]}

def audit_of(item):
    trust = item.get("trust") or {}
    v = trust.get("clawHubVerdict")
    native = ((item.get("native") or {}).get("skill") or {})
    if v: return v
    if native.get("isSuspicious") is True: return "suspicious"
    if native.get("isSuspicious") is False: return "not-suspicious"
    return "unknown"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(Path(__file__).parent / "data"))
    ap.add_argument("--delay", type=float, default=0.15,
                    help="seconds between API calls (polite, well under limits)")
    ap.add_argument("--skip-slugs", action="store_true")
    args = ap.parse_args()
    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = ts.replace(":", "").replace("-", "")
    # Prefetch all endpoints concurrently (API ~1.3s/call sequential;
    # 150 queries + 90 slugs would exceed cron budgets). 8 workers is
    # far under reported public read limits; order preserved downstream.
    _urls = [f"{BASE}/api/v1/search?" + urllib.parse.urlencode({"q": q, "limit": 20})
             for _, q, _, _ in QUERIES]
    _urls.append(f"{BASE}/api/v1/trending?kind=skills")
    if not args.skip_slugs:
        _wanted = list(dict.fromkeys(HEROES + BUYER_SLUGS))
        _urls += [f"{BASE}/api/v1/skills/{urllib.parse.quote(slug)}" for slug in _wanted]
        _urls += [f"{BASE}/api/v1/skills/{slug}/scan" for slug in HEROES]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for url, res in zip(_urls, ex.map(fetch, _urls)):
            _CACHE[url] = res

    queries, failures = [], []
    for ring, q, territory, cohort in QUERIES:
        url = f"{BASE}/api/v1/search?" + urllib.parse.urlencode(
            {"q": q, "limit": 20})
        status, data = fetch(url)
        if status != 200 or "results" not in data:
            failures.append({"kind": "query", "query": q, "http": status,
                             "error": str(data.get("error"))[:300]})
            queries.append({"ts_utc": ts, "query": q, "ring": ring,
                            "territory": territory, "cohort": cohort,
                            "results": None, "arc_ranks": None,
                            "arc_top5_count": None, "arc_top8_share": None,
                            "source": "clawhub-public-api",
                            "evidence_grade": "failed", "http": status})
        else:
            results = []
            for i, item in enumerate(data["results"][:20], 1):
                stats = ((item.get("native") or {}).get("skill") or {}).get("stats") or {}
                results.append({
                    "rank": i, "owner": item.get("ownerHandle"),
                    "slug": item.get("slug"),
                    "display_name": item.get("displayName"),
                    "downloads": item.get("downloads", stats.get("downloads")),
                    "installs": stats.get("installs"),
                    "stars": stats.get("stars"),
                    "score": item.get("score"),
                    "categories": item.get("categories"),
                    "audit_status": audit_of(item)})
            arc = [r["rank"] for r in results if r["owner"] == ARC_OWNER]
            queries.append({
                "ts_utc": ts, "query": q, "ring": ring,
                "territory": territory, "cohort": cohort, "results": results,
                "result_count": len(results), "arc_ranks": arc,
                "arc_top5_count": sum(1 for r in arc if r <= 5),
                "arc_top8_share": (sum(1 for r in arc if r <= 8) / 8) if results else None,
                "source": "clawhub-public-api", "evidence_grade": "observed"})
        time.sleep(args.delay)

    # Trending snapshot (who holds it; ARC presence)
    status, data = fetch(f"{BASE}/api/v1/trending?kind=skills")
    trending = {"ts_utc": ts, "http": status, "generated_at": data.get("generatedAt"),
                "items": None, "arc_ranks": None}
    if status == 200 and isinstance(data.get("items"), list):
        trending["items"] = [{
            "rank": it.get("rank", i + 1),
            "owner": (it.get("publisher") or {}).get("handle"),
            "slug": it.get("slug"),
            "metrics": it.get("metrics")} for i, it in enumerate(data["items"][:50])]
        trending["arc_ranks"] = [t["rank"] for t in trending["items"]
                                 if t["owner"] == ARC_OWNER]
    else:
        failures.append({"kind": "trending", "http": status,
                         "error": str(data.get("error"))[:300]})

    slugs = []
    if not args.skip_slugs:
        wanted = list(dict.fromkeys(HEROES + BUYER_SLUGS))
        for slug in wanted:
            status, data = fetch(f"{BASE}/api/v1/skills/{urllib.parse.quote(slug)}")
            if status != 200 or "skill" not in data:
                failures.append({"kind": "slug", "slug": slug, "http": status,
                                 "error": str(data.get("error"))[:200]})
                slugs.append({"ts_utc": ts, "slug": slug, "owner": None,
                              "exists": False if status == 404 else None,
                              "downloads": None, "installs_all_time": None,
                              "installs_7d": None, "stars": None,
                              "version": None, "categories": None,
                              "topics": None, "audit_status": None,
                              "hero": slug in HEROES,
                              "evidence_grade": "failed", "http": status,
                              "unknowns": ["all counters: fetch failed"]})
            else:
                s = data["skill"]; stats = s.get("stats") or {}
                owner = (data.get("owner") or {}).get("handle")
                audit = None
                if slug in HEROES:
                    ss, sd = fetch(f"{BASE}/api/v1/skills/{slug}/scan")
                    if ss == 200:
                        audit = (sd.get("security") or {}).get("status")
                    time.sleep(args.delay)
                slugs.append({
                    "ts_utc": ts, "slug": slug, "owner": owner,
                    "owner_is_arc": owner == ARC_OWNER, "exists": True,
                    "display_name": s.get("displayName"),
                    "downloads": stats.get("downloads"),
                    "installs_all_time": stats.get("installs"),
                    "installs_7d": None, "stars": stats.get("stars"),
                    "versions": stats.get("versions"),
                    "version": (data.get("latestVersion") or {}).get("version"),
                    "categories": s.get("categories"), "topics": s.get("topics"),
                    "audit_status": audit, "hero": slug in HEROES,
                    "face_block_variant": None, "tier": None,
                    "door_checks_attributed": None,
                    "evidence_grade": "observed",
                    "unknowns": ["installs_7d until upstream publishes it",
                                 "tier/face_block until publisher records it"]})
            time.sleep(args.delay)

    ok_q = [q for q in queries if q["evidence_grade"] == "observed"]
    def cohort_stats(name):
        cq = [q for q in ok_q if q.get("cohort") == name]
        top5 = [q for q in cq if q["arc_top5_count"]]
        first = [q for q in cq if q["arc_ranks"] and min(q["arc_ranks"]) == 1]
        return {"queries_ok": len(cq),
                "queries_with_arc_top20": sum(1 for q in cq if q["arc_ranks"]),
                "top20_coverage_pct": round(100*sum(1 for q in cq if q["arc_ranks"])/len(cq),1) if cq else None,
                "queries_with_arc_top5": len(top5),
                "top5_coverage_pct": round(100*len(top5)/len(cq),1) if cq else None,
                "arc_top5_slots": sum(q["arc_top5_count"] or 0 for q in cq),
                "first_place_queries": [q["query"] for q in first],
                "first_place_count": len(first),
                "gaps_no_arc_top20": [q["query"] for q in cq if not q["arc_ranks"]],
                "gaps_no_arc_top5": [q["query"] for q in cq if not q["arc_top5_count"]]}
    def territory_stats():
        out = {}
        for t in sorted({q["territory"] for q in ok_q}):
            tq = [q for q in ok_q if q["territory"] == t]
            best = sorted(({"query": q["query"], "best_arc_rank": min(q["arc_ranks"]),
                            "arc_ranks": q["arc_ranks"], "cohort": q["cohort"]}
                           for q in tq if q["arc_ranks"]),
                          key=lambda x: x["best_arc_rank"])
            out[t] = {"queries_ok": len(tq),
                      "queries_with_arc_top20": sum(1 for q in tq if q["arc_ranks"]),
                      "queries_with_arc_top5": sum(1 for q in tq if q["arc_top5_count"]),
                      "top5_coverage_pct": round(100*sum(1 for q in tq if q["arc_top5_count"])/len(tq),1) if tq else None,
                      "arc_top5_slots": sum(q["arc_top5_count"] or 0 for q in tq),
                      "first_place_count": sum(1 for q in tq if q["arc_ranks"] and min(q["arc_ranks"])==1),
                      "best_ranks": best[:8],
                      "gaps_no_arc_top20": [q["query"] for q in tq if not q["arc_ranks"]]}
        return out
    summary = {
        "queries_ok": len(ok_q), "queries_total": len(queries),
        "ring1_top5_queries": [q["query"] for q in ok_q
            if q["ring"] == 1 and q["arc_top5_count"]],
        "arc_top5_slots_total": sum(q["arc_top5_count"] or 0 for q in ok_q),
        "queries_with_arc_top20": sum(1 for q in ok_q if q["arc_ranks"]),
        "cohorts": {"benchmark-31": cohort_stats("benchmark-31"),
                    "expansion-119": cohort_stats("expansion-119"),
                    "all-150": {"queries_ok": len(ok_q),
                        "queries_with_arc_top20": sum(1 for q in ok_q if q["arc_ranks"]),
                        "top20_coverage_pct": round(100*sum(1 for q in ok_q if q["arc_ranks"])/len(ok_q),1) if ok_q else None,
                        "queries_with_arc_top5": sum(1 for q in ok_q if q["arc_top5_count"]),
                        "top5_coverage_pct": round(100*sum(1 for q in ok_q if q["arc_top5_count"])/len(ok_q),1) if ok_q else None,
                        "arc_top5_slots": sum(q["arc_top5_count"] or 0 for q in ok_q),
                        "first_place_count": sum(1 for q in ok_q if q["arc_ranks"] and min(q["arc_ranks"])==1)}},
        "territories": territory_stats(),
        "slugs_ok": sum(1 for s in slugs if s["evidence_grade"] == "observed"),
        "slugs_total": len(slugs)}
    snapshot = {"schema": "arc-clawhub-rank-ledger/2", "ts_utc": ts,
                "arc_owner": ARC_OWNER, "source": "clawhub-public-api",
                "discipline": "unknown=null never zero; downloads=retrieval events never users",
                "queries": queries, "trending": trending,
                "per_slug": slugs, "failures": failures,
                "summary": summary}
    (out / f"rank-ledger-{stamp}.json").write_text(json.dumps(snapshot, indent=1))
    (out / "rank-ledger-latest.json").write_text(json.dumps(snapshot, indent=1))
    with open(out / "rank-ledger-history.jsonl", "a") as f:
        for q in queries:
            f.write(json.dumps({k: q[k] for k in
                ("ts_utc","query","ring","territory","cohort","arc_ranks","arc_top5_count",
                 "arc_top8_share","evidence_grade")}) + "\n")

    lines = [f"# ClawHub rank ledger reading — {ts}", "",
             f"Source: live ClawHub public API ({BASE}/api/v1/search, /skills, /trending).",
             "Downloads = retrieval events, never users. Unknown = null, never zero.", "",
             f"Queries OK {len(ok_q)}/{len(queries)} · ARC top-5 slots "
             f"{snapshot['summary']['arc_top5_slots_total']} · queries with ARC in top-20 "
             f"{snapshot['summary']['queries_with_arc_top20']}/{len(ok_q)} · "
             f"slugs OK {snapshot['summary']['slugs_ok']}/{len(slugs)}", "",
             "## Cohorts (benchmark-31 is the fixed headline cohort)", "",
             "| Cohort | OK | Top20 cov | Top5 queries | Top5 cov | Top5 slots | #1 |",
             "|---|---|---|---|---|---|---|"] + [
             f"| {n} | {c['queries_ok']} | {c['top20_coverage_pct']}% | "
             f"{c['queries_with_arc_top5']} | {c['top5_coverage_pct']}% | "
             f"{c['arc_top5_slots']} | {c['first_place_count']} |"
             for n, c in snapshot['summary']['cohorts'].items()] + [
             "", "## Territories", "",
             "| Territory | OK | Top5 queries | Top5 cov | Slots | #1 | Best ARC ranks | Gaps (no ARC top20) |",
             "|---|---|---|---|---|---|---|---|"] + [
             f"| {t} | {v['queries_ok']} | {v['queries_with_arc_top5']} | "
             f"{v['top5_coverage_pct']}% | {v['arc_top5_slots']} | {v['first_place_count']} | "
             f"{', '.join(b['query']+' #'+str(b['best_arc_rank']) for b in v['best_ranks'][:5]) or '—'} | "
             f"{', '.join(v['gaps_no_arc_top20']) or '—'} |"
             for t, v in snapshot['summary']['territories'].items()] + ["",
             "| Ring | Cohort | Territory | Query | Results | ARC ranks (top20) | ARC top5 | #1 |",
             "|---|---|---|---|---|---|---|---|"]
    for q in queries:
        if q["results"] is None:
            lines.append(f"| {q['ring']} | {q['cohort']} | {q['territory']} | {q['query']} | FAILED http={q.get('http')} | null | null | null |")
        else:
            top = q["results"][0] if q["results"] else None
            lines.append(f"| {q['ring']} | {q['cohort']} | {q['territory']} | {q['query']} | {q['result_count']} | "
                         f"{q['arc_ranks'] or '—'} | {q['arc_top5_count']} | "
                         f"{(top['owner']+'/'+top['slug']) if top else '—'} |")
    heroes = [s for s in slugs if s["hero"]]
    lines += ["", "## Heroes (per-slug)", "",
              "| Slug | Exists | Owner | Downloads | Installs | Stars | Version | Audit |",
              "|---|---|---|---|---|---|---|---|"]
    for s in heroes:
        lines.append(f"| {s['slug']} | {s['exists']} | {s['owner']} | {s['downloads']} | "
                     f"{s['installs_all_time']} | {s['stars']} | {s['version']} | {s['audit_status']} |")
    ok_slugs = [s for s in slugs if s["evidence_grade"] == "observed"]
    if ok_slugs:
        lines += ["", f"Per-slug totals across {len(ok_slugs)} fetched buyer slugs: "
                  f"downloads={sum(s['downloads'] or 0 for s in ok_slugs)}, "
                  f"installs={sum(s['installs_all_time'] or 0 for s in ok_slugs)}, "
                  f"stars={sum(s['stars'] or 0 for s in ok_slugs)} "
                  "(subset of 221-listing catalog; pos- slugs excluded).",
                  "", "Top buyer slugs by downloads:"]
        for s in sorted(ok_slugs, key=lambda x: -(x["downloads"] or 0))[:15]:
            lines.append(f"- {s['slug']}: {s['downloads']} dl, {s['installs_all_time']} installs, {s['stars']} stars")
    lines += ["", f"## Trending: ARC ranks {trending['arc_ranks']} "
              f"(generated_at={trending['generated_at']}, http={trending['http']})",
              "", f"## Failures ({len(failures)})"]
    lines += [f"- {f}" for f in failures] or ["- none"]
    md = "\n".join(lines) + "\n"
    (out / f"READING-{stamp}.md").write_text(md)
    (out / "READING-latest.md").write_text(md)
    print(md)
    return 0 if ok_q else 2

if __name__ == "__main__":
    sys.exit(main())
