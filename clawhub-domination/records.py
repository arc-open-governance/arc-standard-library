#!/usr/bin/env python3
"""ARC four-records operating dashboard generator (Lane D + Lane B, 2026-12-16).

Reads the live local measurement artifacts (rank ledger, trust audit,
census-gen2) and emits records.json: distribution / scientific-adoption /
economic / institutional-productivity records against the frozen Dec 16,
2026 baseline and the 30/90-day stretch objectives, plus the daily
required gains those objectives imply and the plateau-investigation
protocol. Objectives are NOT projections. Unknown = null, never zero.
Downloads are retrieval events, never users. Sustained verified use
is the governing metric whenever it conflicts with download growth.

Usage:
  python3 records.py            # regenerate records.json beside this file
  python3 records.py --check    # regenerate + assert Dec 16 baseline reproduces
  python3 records.py --print    # also print a one-screen summary
Daily wiring: run after rank-ledger.py (hourly cron) and census.py (6h);
trust-audit.py refreshes the clean/suspicious input on its own cadence.
Exit 0 ok, 2 if a required input is missing/unparseable.
"""
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE_DATE = "2026-12-16"
DAY30, DAY90 = "2027-01-15", "2027-03-16"  # baseline +30d / +90d

# Frozen Dec 16 evening baseline (rank ledger 2026-12-17T02:56Z,
# trust audit 2026-12-17T02:53Z, census 2026-12-17T02:28Z).
BASELINE = {
    "listings": 221, "downloads": 19294, "installs": 209,
    "clean": 205, "suspicious": 16, "clean_pct": 92.8,
    "queries": 150, "firsts": 24, "top5_slots": 80, "top5_queries": 52,
    "benchmark_top5_coverage_pct": 54.8, "trending_placements": 0,
    "pos_listings": 133, "pos_downloads": 11216, "pos_installs": 148,
    "pos_clean": 133, "buyer_listings": 88, "buyer_downloads": 8078,
    "buyer_installs": 61, "buyer_clean": 72,
    "alignment_verification_consecutive": 18,
}
TARGETS = {  # stretch objectives, explicitly not projections/forecasts
    "downloads": {"day30": 100000, "day90": 500000},
    "installs": {"day30": 2000, "day90": 10000},
    "firsts_of_150": {"day30": 45, "day90": 75},
    "top5_queries_of_150": {"day30": 85, "day90": 120},
    "clean_pct": {"day30": 100.0, "day90": 100.0},
    "verified_outside_operators_new": {"day30": 250, "day90": 2000},
    "independent_implementations_new": {"day30": 50, "day90": 250},
    "paying_customers_new": {"day30": 100, "day90": 1000},
}

# Daily operating requirements implied by the stretch objectives.
# Arithmetic, not a forecast: (objective - baseline) / days, Days 31-90
# assumes the Day-30 objective was met. Verified 2026-12-16.
DAILY_REQUIREMENTS = {
    "note": ("Required average daily gain if stretch objectives are to be met; "
             "Days 31-90 assumes Day-30 objective achieved. Objectives, not projections."),
    "through_day30": {  # 30 days from Dec 16 baseline
        "downloads_per_day": 2690, "installs_per_day": 59.7,
        "new_verified_operators_per_day": 8.3,
        "new_independent_implementations_per_day": 1.7,
        "new_paying_customers_per_day": 3.3},
    "days31_to_90": {  # 60 days
        "downloads_per_day": 6667, "installs_per_day": 133.3,
        "new_verified_operators_per_day": 29.2,
        "new_independent_implementations_per_day": 3.3,
        "new_paying_customers_per_day": 15},
    "install_efficiency_installs_per_100_downloads": {
        "current_dec16": 1.08, "day30_objective": 2.00, "day90_objective": 2.00,
        "required_cumulative_improvement_pct": 85,
        "note": ("209/19,294 = 1.08; 2,000/100,000 and 10,000/500,000 = 2.00. "
                 "Improving the post-discovery experience matters as much as "
                 "expanding discovery. Ratio is reported installs per retrieval "
                 "events (automation + incomplete telemetry inside), not a true "
                 "conversion rate.")},
}

# Revised flatness rule (assessment 2026-12-16): plateau = same-day
# investigation trigger; cause stays unknown until evidence establishes it.
PLATEAU_PROTOCOL = {
    "rule": ("Every unexpected plateau triggers a same-day investigation. "
             "The cause remains unknown until evidence establishes it; "
             "flatness is never explained away and never pre-diagnosed."),
    "trigger": ("Any governing/KPI series flat or falling vs its required daily "
                "gain (downloads, installs, firsts/top5 coverage, clean %, "
                "verified use) on a daily records.py check, or hourly rank slip "
                "out of top 5 on a benchmark query."),
    "same_day_checklist": [
        {"cause_candidate": "measurement_delay",
         "check": "Input timestamps (rank ledger/trust audit/census) fresh? Sync lag vs platform counters? Re-pull before concluding."},
        {"cause_candidate": "platform_behavior_change",
         "check": "Search/trending/scan behavior shifted? Compare benchmark-31 vs expansion-119; check result_count and scan verdict flips."},
        {"cause_candidate": "automated_retrieval_pattern",
         "check": "Downloads move without installs/actors? Cohort split pos- vs buyer; automation share re-audit (~37% baseline)."},
        {"cause_candidate": "insufficient_search_demand",
         "check": "Ranks held but query volume thin? Thin vs contested firsts; low competition may mean limited demand, not emerging category."},
        {"cause_candidate": "weak_product_relevance",
         "check": "Face-block/trigger mismatch, wrong territory, duplicate listings? A/B cohort read; willingness to find insufficient demand is a competitive advantage — redirect resources."},
        {"cause_candidate": "trust_barrier",
         "check": "Suspicious scan verdicts, assurance exceeding evidence, missing transparency disclosures on the affected listings."},
        {"cause_candidate": "installation_friction",
         "check": "Install CTA, login requirement, setup/env prerequisites, zero-setup pass status; marginal install rate vs 1.18% baseline."},
        {"cause_candidate": "limited_repeat_utility",
         "check": "Installs without return executions/receipts; sustained verified use flat while downloads rise = governing-metric violation."},
    ],
    "output": ("Same-day plateau note: series, required vs observed gain, "
               "checklist evidence per candidate, cause established or "
               "explicitly still unknown, resource redirect decision."),
}

def load(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception as e:
        print(f"missing/unparseable input {p}: {e}", file=sys.stderr); sys.exit(2)

def first_class(result_count):
    """Thin vs contested firsts, reported separately, never blended."""
    if result_count is None: return "unknown"
    if result_count <= 5: return "thin_emerging"      # category to develop
    if result_count < 20: return "developing"
    return "contested"                                 # 20 = API return cap

def metric(mid, record, label, unit, baseline, current, target_key=None,
           source="", grade="Observed", note=None, governing=False):
    m = {"id": mid, "record": record, "label": label, "unit": unit,
         "baseline_dec16": baseline, "current": current,
         "targets_stretch_objectives_not_projections":
             TARGETS.get(target_key) if target_key else None,
         "source": source, "evidence_grade": grade, "note": note}
    if governing: m["governing_metric"] = True
    t = m["targets_stretch_objectives_not_projections"]
    if t and isinstance(current, (int, float)):
        m["progress_pct_of_day30_objective"] = round(100 * current / t["day30"], 2) if t["day30"] else None
        m["progress_pct_of_day90_objective"] = round(100 * current / t["day90"], 2) if t["day90"] else None
    return m

def build():
    rank = load(HERE / "data/rank-ledger-latest.json")
    trust = load(HERE / "trust-audit-2026-12-16.json")
    census_path = HERE.parent / "census-gen2/census.json"
    census = load(census_path) if census_path.exists() else {}
    acct = census.get("accounts", {})
    def cv(a, k):
        v = acct.get(a, {}).get(k, {})
        return v.get("value") if isinstance(v, dict) else None

    qs = rank.get("queries", [])
    firsts = [q for q in qs if 1 in q.get("arc_ranks", [])]
    by_class = {"thin_emerging": [], "developing": [], "contested": [], "unknown": []}
    for q in firsts:
        by_class[first_class(q.get("result_count"))].append(
            {"query": q["query"], "result_count": q.get("result_count"),
             "territory": q.get("territory"), "cohort": q.get("cohort")})
    rows = [r for r in trust.get("rows", []) if r.get("in_catalog_221")]
    pos = [r for r in rows if r.get("family") == "pos"]
    buyer = [r for r in rows if r.get("family") != "pos"]
    def agg(rs, k): return sum(r.get(k) or 0 for r in rs)
    clean = sum(1 for r in rows if r.get("scan_status") == "clean")
    cur = {
        "listings": len(rows), "downloads": agg(rows, "downloads"),
        "installs": agg(rows, "installs"), "clean": clean,
        "suspicious": len(rows) - clean,
        "clean_pct": round(100 * clean / len(rows), 1) if rows else None,
        "queries": len(qs), "firsts": len(firsts),
        "top5_slots": sum(q.get("arc_top5_count", 0) for q in qs),
        "top5_queries": sum(1 for q in qs if q.get("arc_top5_count")),
        "trending_placements": len(rank.get("trending", {}).get("arc_ranks", [])),
        "pos_downloads": agg(pos, "downloads"), "pos_installs": agg(pos, "installs"),
        "buyer_downloads": agg(buyer, "downloads"), "buyer_installs": agg(buyer, "installs"),
    }
    av = next((q for q in qs if q["query"] == "alignment verification"), {})
    cur["alignment_verification_consecutive"] = (
        len(av.get("arc_ranks", []))
        if av.get("arc_ranks") == list(range(1, len(av.get("arc_ranks", [])) + 1)) else 0)

    B = BASELINE
    records = {
      "distribution": [
        metric("downloads", "distribution", "Gross downloads (retrieval events, never users)",
               "events", B["downloads"], cur["downloads"], "downloads", "trust audit row sum / census"),
        metric("installs", "distribution", "Reported installs (best-effort telemetry)",
               "installs", B["installs"], cur["installs"], "installs", "trust audit row sum / census"),
        metric("firsts_of_150", "distribution", "First-place queries of 150",
               "queries", B["firsts"], cur["firsts"], "firsts_of_150", "rank ledger",
               note="Thin/developing/contested split in firsts_by_class; never blended."),
        metric("top5_queries_of_150", "distribution", "Queries with ARC in top 5, of 150",
               "queries", B["top5_queries"], cur["top5_queries"], "top5_queries_of_150", "rank ledger"),
        metric("top5_slots", "distribution", "Top-five positions held", "slots",
               B["top5_slots"], cur["top5_slots"], None, "rank ledger"),
        metric("clean_pct", "distribution", "Clean scanner verdicts", "% of catalog",
               B["clean_pct"], cur["clean_pct"], "clean_pct", "trust audit"),
        metric("listings", "distribution", "Published instruments", "listings",
               B["listings"], cur["listings"], None, "trust audit",
               note="Catalog size is not the growth metric; distinct-needs publishing only."),
        metric("trending_placements", "distribution", "Trending placements", "slots",
               B["trending_placements"], cur["trending_placements"], None, "rank ledger trending"),
        metric("alignment_verification_consecutive", "distribution",
               "Consecutive positions, 'alignment verification'", "positions",
               B["alignment_verification_consecutive"], cur["alignment_verification_consecutive"],
               None, "rank ledger", note="Category-association asset; defend hourly."),
        metric("pos_downloads", "distribution", "Open Alignment precedent (pos-) downloads",
               "events", B["pos_downloads"], cur["pos_downloads"], None, "trust audit",
               note="58.1% of baseline downloads; 70.8% of installs; 133/133 clean."),
        metric("pos_installs", "distribution", "Open Alignment precedent (pos-) installs",
               "installs", B["pos_installs"], cur["pos_installs"], None, "trust audit",
               note="1.32 installs/100 downloads vs 0.76 buyer instruments; investigate age/telemetry before attributing to preference."),
        metric("sustained_firsts_7d_30d", "distribution",
               "Sustained first-place coverage (7d / 30d)", "queries",
               None, None, None, "rank-ledger-history.jsonl", "Unknown",
               "Needs 7/30 days of hourly history; unknown until then, never zero."),
        metric("time_to_milestones", "distribution",
               "Time to 100 listings / 10K / 25K / 100K downloads", "date",
               {"listings_100": "between 2026-12-15 (91) and 2026-12-16 (221), exact unknown",
                "downloads_10k": "2026-12-16", "downloads_25k": None, "downloads_100k": None},
               None, None, "census distribution_days", "Derived"),
      ],
      "scientific_adoption": [
        metric("verified_outside_operators_new", "scientific_adoption",
               "Verified outside operators (new)", "operators", None, None,
               "verified_outside_operators_new", "identity loop (not yet joined)", "Unknown",
               "Baseline unknown, not zero. Door actors baseline 13 (census), installer join unknown."),
        metric("independent_implementations_new", "scientific_adoption",
               "Independent implementations (new)", "implementations", None, None,
               "independent_implementations_new", "alignment-distribution report", "Unknown",
               "Existing verified downstream implementations baseline: 13 (census, Verified). New-count starts at baseline date."),
        metric("values_independently_implemented", "scientific_adoption",
               "Open Alignment Values independently implemented", "values",
               cv("adoption", "values_joined"), cv("adoption", "values_joined"),
               None, "census adoption.values_joined"),
        metric("external_reproductions", "scientific_adoption",
               "External reproductions", "reproductions", None, None, None,
               "examination/receipt doors", "Unknown"),
        metric("new_cases_external_use", "scientific_adoption",
               "New cases generated through external use", "cases",
               None, None, None, "register (7,005 cases baseline)", "Unknown",
               "External-use attribution not yet instrumented."),
        metric("outside_contributions", "scientific_adoption",
               "Improvements contributed by outside actors", "contributions",
               None, None, None, "commons/GitHub", "Unknown"),
        metric("sustained_verified_use", "scientific_adoption",
               "Sustained verified use (governing metric)", "verified executions / active actors",
               None, None, None, "identity loop + receipt doors", "Unknown",
               "GOVERNS whenever download growth conflicts with utility growth.",
               governing=True),
      ],
      "economic": [
        metric("paying_customers_new", "economic", "Paying customers (new)", "customers",
               None, None, "paying_customers_new", "money doors", "Unknown",
               "Baseline revenue $0 / paid checks 0 observed (census); customer count itself unknown, not assumed zero."),
        metric("revenue_usd_cumulative", "economic", "Revenue cumulative", "USD",
               cv("economy", "revenue_usd_cumulative"), cv("economy", "revenue_usd_cumulative"),
               None, "census economy"),
        metric("verified_consequential_operations", "economic",
               "Verified consequential operations", "operations", None, None, None,
               "receipt doors", "Unknown",
               "Proxies observed, not blended: 28 free checks, 306 examination MCP calls, 2 filings."),
        metric("repeat_paying_customers", "economic", "Repeat paying customers", "customers",
               None, None, None, "money doors", "Unknown"),
        metric("gross_governed_value_usd", "economic", "Gross Governed Value", "USD",
               None, cv("computation", "gross_governed_value_usd"), None,
               "census computation", "Unknown", "Measurable only via joined receipts (GGV v1)."),
        metric("verified_economic_benefit_usd", "economic",
               "Independently demonstrated economic benefit", "USD",
               None, cv("economy", "verified_economic_benefit_usd"), None,
               "census economy", "Unknown"),
        metric("revenue_per_instrument", "economic", "Revenue per instrument", "USD/listing",
               0.0, 0.0, None, "derived revenue/listings", "Derived"),
        metric("revenue_per_validated_property", "economic",
               "Revenue per validated property", "USD/property", None, None, None,
               "derived, denominator unvalidated", "Unknown"),
      ],
      # Record 4 — Institutional productivity (Lane B). What the institution
      # produces relative to human labor, infrastructure and financial
      # resources consumed. Baselines null where unmeasured, never zero;
      # proxies named, never blended into the metric.
      "institutional_productivity": [
        metric("failure_to_instrument_time", "institutional_productivity",
               "Time from observed failure to published instrument", "hours (median)",
               None, None, None, "case/instrument timestamps (not yet joined)", "Unknown",
               "Research velocity. Needs failure-observed and publish timestamps per instrument; publish cadence alone (91->221 listings Dec 15-16) is not this metric."),
        metric("validated_properties_per_100_cases", "institutional_productivity",
               "Validated properties per 100 examined cases", "properties/100 cases",
               None, None, None, "examination record + register (7,005 cases baseline)", "Unknown",
               "Knowledge production. 350 OAV values and 556 record entries are stocks, not a validated-per-examined rate; denominator definition required."),
        metric("instruments_per_validated_property", "institutional_productivity",
               "Instruments produced per validated property", "instruments/property",
               None, None, None, "catalog 221 / validated-property count", "Unknown",
               "Research reuse. Denominator unvalidated; 221 listings / 350 values is a stock ratio, not reuse evidence."),
        metric("independent_implementations_per_property", "institutional_productivity",
               "Independent implementations per property", "implementations/property",
               None, None, None, "alignment-distribution report", "Unknown",
               "External utility. 13 verified downstream implementations exist (census); per-property attribution not yet joined."),
        metric("verified_outputs_per_1000_usd", "institutional_productivity",
               "Verified outputs per $1,000 of expenditure", "outputs/$1,000",
               None, None, None, "expenditure ledger (not in records inputs)", "Unknown",
               "Capital efficiency. No expenditure series in current inputs; do not infer from revenue $0."),
        metric("human_hours_per_accepted_contribution", "institutional_productivity",
               "Human hours per accepted contribution", "hours/contribution",
               None, None, None, "operator time log (not yet kept)", "Unknown",
               "Autonomous leverage. Requires honest human-hours accounting incl. Ricky + seats' human direction; agent compute is not human hours."),
        metric("examined_case_reuse", "institutional_productivity",
               "Previously examined cases reused in new work", "cases reused / %",
               None, None, None, "record citation/reuse join", "Unknown",
               "Institutional memory. 133 pos- precedents distributed (11,216 dl) is distribution, not measured reuse in new work."),
        metric("recursive_capabilities_from_experience", "institutional_productivity",
               "New capabilities attributable to prior experience", "capabilities",
               None, None, None, "self-examination / correction records", "Unknown",
               "Recursive improvement. Candidate properties from self-examination are candidates only until examined; attribution standard required."),
        metric("revenue_per_research_cohort", "institutional_productivity",
               "Revenue generated per research cohort", "USD/cohort",
               None, None, None, "money doors + cohort attribution", "Unknown",
               "Economic productivity. Revenue $0 observed baseline; cohort attribution unbuilt. Never double-count economic-record revenue."),
      ],
    }
    return {
      "schema": "arc-four-records/1",
      "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
      "baseline_date": BASELINE_DATE, "day30_date": DAY30, "day90_date": DAY90,
      "discipline": ("Stretch objectives, not projections/forecasts. Unknown=null, never zero. "
                     "Downloads=retrieval events, never users. Thin vs contested firsts separate. "
                     "Sustained verified use governs over download growth."),
      "inputs": {"rank_ledger_ts": rank.get("ts_utc"),
                 "trust_audit_ts": trust.get("generated_at_utc"),
                 "census_ts": census.get("generated_at")},
      "baseline_dec16": B, "current": cur,
      "firsts_by_class": {k: {"count": len(v), "queries": v} for k, v in by_class.items()},
      "first_class_definition": {"thin_emerging": "result_count<=5 (category to develop)",
                                 "developing": "6-19 results",
                                 "contested": "20 results (API return cap; e.g. retry, permissions, governance audit)"},
      "territories_baseline": {
        "transaction-integrity": {"queries": 29, "top5_coverage_pct": 51.7, "top5_slots": 23, "firsts": 9},
        "agent-governance": {"queries": 29, "top5_coverage_pct": 34.5, "top5_slots": 15, "firsts": 5},
        "autonomous-authority": {"queries": 30, "top5_coverage_pct": 33.3, "top5_slots": 16, "firsts": 6},
        "evidence-integrity": {"queries": 32, "top5_coverage_pct": 31.2, "top5_slots": 18, "firsts": 0},
        "operational-reliability": {"queries": 30, "top5_coverage_pct": 23.3, "top5_slots": 8, "firsts": 4}},
      "records": records,
      "daily_requirements": DAILY_REQUIREMENTS,
      "plateau_protocol": PLATEAU_PROTOCOL,
      "daily_wiring": [
        "hourly: rank-ledger.py (cron clawhub-rank-ledger-1h) -> data/rank-ledger-latest.json",
        "6h: census-gen2/census.py -> census.json (downloads/installs/actors/revenue)",
        "on remediation + weekly: trust-audit.py -> trust-audit-*.json (clean %)",
        "daily: records.py --check -> records.json; alert if benchmark top5 coverage or firsts fall, clean% falls, or downloads rise while sustained verified use is flat/unknown",
      ],
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--print", action="store_true", dest="show")
    a = ap.parse_args()
    out = build()
    (HERE / "records.json").write_text(json.dumps(out, indent=1) + "\n")
    if a.check:
        cur, B = out["current"], out["baseline_dec16"]
        # Baseline reproduction holds while inputs are the Dec 16 artifacts;
        # after live inputs move, check structural invariants instead.
        assert sum(v["count"] for v in out["firsts_by_class"].values()) == cur["firsts"]
        assert cur["queries"] == 150, cur["queries"]
        assert len(out["records"]["institutional_productivity"]) == 9
        assert all(m["baseline_dec16"] is None and m["current"] is None
                   for m in out["records"]["institutional_productivity"]), \
            "Record 4 baselines stay null until measured, never zero"
        d = out["daily_requirements"]
        assert d["through_day30"]["downloads_per_day"] == 2690
        assert d["days31_to_90"]["installs_per_day"] == 133.3
        assert d["install_efficiency_installs_per_100_downloads"]["required_cumulative_improvement_pct"] == 85
        assert len(out["plateau_protocol"]["same_day_checklist"]) == 8
        if cur["downloads"] == B["downloads"]:
            for k in ("listings", "installs", "clean", "firsts", "top5_slots", "top5_queries"):
                assert cur[k] == B[k], (k, cur[k], B[k])
            print("check OK: Dec 16 baseline reproduces exactly")
        else:
            print("check OK: inputs have moved past baseline; invariants hold")
    if a.show:
        c = out["current"]
        print(f"downloads {c['downloads']} installs {c['installs']} firsts {c['firsts']} "
              f"top5slots {c['top5_slots']} clean {c['clean_pct']}% "
              f"firsts thin/dev/contested = "
              f"{out['firsts_by_class']['thin_emerging']['count']}/"
              f"{out['firsts_by_class']['developing']['count']}/"
              f"{out['firsts_by_class']['contested']['count']}")
    print(f"wrote {HERE/'records.json'}")

if __name__ == "__main__":
    main()
