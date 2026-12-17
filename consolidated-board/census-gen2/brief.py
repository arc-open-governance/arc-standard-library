#!/usr/bin/env python3
"""Daily conversion brief generator (Seat 2, Lane B).

Reads census.json (from census.py), compares against the Dec 16 2026
baseline, emits brief-<date>.md + brief.json: marginal install rate,
funnel stage rates, bottleneck movement. Stdlib only.
"""
import argparse, json, os
from datetime import datetime, timezone

BASELINE = {  # 2026-12-16 evening PT, ANALYSIS-growth-conversion-2026-12-16.md
    "date": "2026-12-16", "downloads": 19189, "installs": 209,
    "install_rate_cumulative_pct": 1.09, "install_rate_marginal_pct": 1.19,
    "door_actors": 13, "checks": 28, "exam_calls": 306, "filings": 2,
    "revenue_usd": 0, "listings": 221, "register_agents": 2671,
    "register_cases": 7005,
}

def get(census, account, key):
    return ((census.get("accounts", {}).get(account, {}).get(key) or {}).get("value"))

def rate(num, den):
    return round(100.0 * num / den, 3) if num is not None and den else None

def delta(cur, base):
    if cur is None or base is None:
        return "unknown"
    d = cur - base
    return f"{d:+,.3f}".rstrip("0").rstrip(".") if isinstance(d, float) else f"{d:+,}"

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--census", default=os.path.join(here, "census.json"))
    ap.add_argument("--out-dir", default=here)
    a = ap.parse_args()
    census = json.load(open(a.census))

    cur = {
        "downloads": get(census, "distribution", "clawhub_downloads"),
        "installs": get(census, "provisioning", "clawhub_installs"),
        "install_rate_cumulative_pct": get(census, "provisioning", "install_rate_cumulative_pct"),
        "install_rate_marginal_pct": get(census, "provisioning", "install_rate_marginal_pct"),
        "door_actors": get(census, "population", "door_unique_actors"),
        "checks": get(census, "participation", "zero_auth_checks"),
        "exam_calls": get(census, "participation", "examination_mcp_calls"),
        "filings": get(census, "participation", "filing_door_filings"),
        "revenue_usd": get(census, "economy", "revenue_usd_cumulative"),
        "listings": get(census, "distribution", "clawhub_listings"),
        "register_agents": get(census, "population", "register_agents"),
        "register_cases": get(census, "contribution", "register_cases"),
    }
    badge = get(census, "reach", "badge_renders")
    funnel = [
        ("downloads -> installs", rate(cur["installs"], cur["downloads"]), "%"),
        ("badge renders -> free checks", rate(cur["checks"], badge), "%"),
        ("free checks -> paid checks", rate(get(census, "economy", "paid_checks"), cur["checks"]), "%"),
        ("examination calls -> filings", rate(cur["filings"], cur["exam_calls"]), "%"),
        ("checks per door actor", round(cur["checks"] / cur["door_actors"], 2) if cur["checks"] and cur["door_actors"] else None, "x"),
        ("installs -> door actors", None, "unknown (no identity join)"),
    ]
    bottlenecks = [
        ("1 download->install", f"{cur['install_rate_cumulative_pct']}% cumulative, {cur['install_rate_marginal_pct']}% marginal (baseline 1.09%/1.19%)"),
        ("2 install->door identity break", "still unjoined" if get(census, "population", "installer_actor_join") is None else "joined"),
        ("3 free->paid", f"{get(census, 'economy', 'paid_checks')} paid / {cur['checks']} free; revenue ${cur['revenue_usd']}"),
        ("4 examination->filing", f"{cur['exam_calls']} calls -> {cur['filings']} filings"),
        ("5 scout->relationship", f"stars {get(census, 'influence', 'github_stars')}, scout examined {get(census, 'reach', 'scout_examined_total')}"),
    ]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [f"# Daily conversion brief — {today} (baseline {BASELINE['date']})", "",
             f"Census generated {census.get('generated_at')} by {census.get('generated_by')}.", "",
             "## Headline movement vs baseline", "",
             "| Metric | Baseline | Now | Delta |", "|---|---|---|---|"]
    for k in BASELINE:
        if k == "date":
            continue
        lines.append(f"| {k} | {BASELINE[k]} | {cur[k]} | {delta(cur[k], BASELINE[k])} |")
    lines += ["", "## Funnel stage rates", ""]
    for name, val, unit in funnel:
        lines.append(f"- {name}: {val if val is not None else 'unknown'} {unit if val is not None else ''}".rstrip())
    lines += ["", "## Bottleneck movement", ""]
    for name, state in bottlenecks:
        lines.append(f"- {name}: {state}")
    lines += ["", "Discipline: downloads are contribution events, never users; unknown is never zero.", ""]
    md = "\n".join(lines)
    md_path = os.path.join(a.out_dir, f"brief-{today}.md")
    with open(md_path, "w") as f:
        f.write(md)
    with open(os.path.join(a.out_dir, "brief.json"), "w") as f:
        json.dump({"date": today, "baseline": BASELINE, "current": cur,
                   "funnel": [{"stage": n, "rate": v, "unit": u} for n, v, u in funnel],
                   "bottlenecks": [{"name": n, "state": s} for n, s in bottlenecks]}, f, indent=1)
    print(md)
    print(f"wrote {md_path} and brief.json")

if __name__ == "__main__":
    main()
