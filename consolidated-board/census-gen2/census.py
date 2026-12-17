#!/usr/bin/env python3
"""ARC Census Generation 2 collector (Seat 2, Lane B; Ricky release 2026-12-16).

Fetches live public sources and emits census.json: twelve institutional
accounts, every figure carrying source, unit, as_of, evidence grade
(Observed/Verified/Derived/Estimated/Unknown) and previous value where
known. Unknown is null with grade Unknown -- never zero. Downloads are
contribution/acquisition events, never unique users.

Stdlib only. Usage:
  python3 census.py [--offline] [--out census.json] [--data-dir data]
--offline reads cached source JSON from --data-dir instead of fetching.
"""
import argparse, json, os, sys, urllib.request
from datetime import datetime, timezone

SOURCES = {
    "distribution-history.json": "https://arcopengovernance.org/assets/distribution-history.json",
    "project-breakout.json": "https://arcopengovernance.org/assets/project-breakout.json",
    "alignment-distribution-report.json": "https://arcopengovernance.org/assets/alignment-distribution-report.json",
    "figures.json": "https://noetica-public.fly.dev/v1/figures",
}

def fetch(name, url, data_dir, offline):
    path = os.path.join(data_dir, name)
    if not offline:
        raw = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "arc-census-gen2/1"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    raw = r.read()
                json.loads(raw)  # validate before caching
                break
            except Exception:
                if attempt == 3:
                    import subprocess  # figures endpoint truncates for urllib; curl is reliable
                    raw = subprocess.run(["curl", "-sS", "--retry", "3", "--max-time", "60", url],
                                         capture_output=True, check=True).stdout
                    json.loads(raw)
        os.makedirs(data_dir, exist_ok=True)
        with open(path, "wb") as f:
            f.write(raw)
    with open(path) as f:
        return json.load(f)

def fig(value, unit, source, as_of, grade, previous=None, note=None):
    d = {"value": value, "unit": unit, "source": source, "as_of": as_of,
         "evidence_grade": grade, "previous": previous}
    if note:
        d["note"] = note
    return d

def unknown(unit, source, note):
    return fig(None, unit, source, None, "Unknown", note=note)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "census.json"))
    ap.add_argument("--data-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
    a = ap.parse_args()

    dist = fetch("distribution-history.json", SOURCES["distribution-history.json"], a.data_dir, a.offline)
    brk = fetch("project-breakout.json", SOURCES["project-breakout.json"], a.data_dir, a.offline)
    align = fetch("alignment-distribution-report.json", SOURCES["alignment-distribution-report.json"], a.data_dir, a.offline)
    figs = fetch("figures.json", SOURCES["figures.json"], a.data_dir, a.offline)

    days = dist.get("days", [])
    last = days[-1] if days else {}
    prev = days[-2] if len(days) > 1 else {}
    sb = brk.get("live_scoreboard", {})
    F = figs.get("figures", {})
    def fv(k):
        v = F.get(k) or {}
        return v.get("value"), v.get("as_of"), v.get("source")
    dist_asof = dist.get("generated_at")
    sb_asof = sb.get("as_of") or brk.get("generated_at")

    dl = sb.get("clawhub_downloads", last.get("clawhub_downloads"))
    installs = sb.get("clawhub_installs", last.get("clawhub_installs"))
    listings = sb.get("clawhub_skills_count", last.get("clawhub_skills_count"))
    prev_dl, prev_inst = prev.get("clawhub_downloads"), prev.get("clawhub_installs")
    marginal = None
    if None not in (dl, installs, prev_dl, prev_inst) and dl != prev_dl:
        marginal = round(100.0 * (installs - prev_inst) / (dl - prev_dl), 3)
    cum_rate = round(100.0 * installs / dl, 3) if dl and installs is not None else None

    # Per-domain telemetry (aggregate; per-skill not published upstream yet)
    domains = []
    for d in brk.get("standard_library", []):
        n, dd = d.get("live_listings_count"), d.get("live_downloads")
        domains.append({
            "domain": d.get("name"), "listings": n, "downloads": dd,
            "downloads_per_listing": round(dd / n, 1) if n and dd is not None else None,
            "slugs": d.get("slugs", []),
            "per_skill_downloads": None, "per_skill_installs": None,
            "evidence_grade": "Observed",
            "note": "Per-skill counters not published upstream; aggregate only.",
        })

    accounts = {
        "reach": {
            "scout_examined_total": fig(*[fv("ecosystem_scout_examined")[0], "agents/servers examined", "signed figures: ecosystem_scout_examined", fv("ecosystem_scout_examined")[1], "Observed"]),
            "scout_examined_24h": fig(fv("ecosystem_scout_24h")[0], "examined/24h", "signed figures", fv("ecosystem_scout_24h")[1], "Observed"),
            "clawhub_search_examination_share_pct": fig(sb.get("category_examination_arc_share_pct"), "% of top-8 q=examination", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "search_rank_placements_reported": fig(12, "placements top-7 across 11 queries", "Ricky-reported 2026-12-16 (citation/cron #3; webhook/terraform/secret/verification/trading/budget #4; stripe/wallet #6; mcp #7)", "2026-12-16", "Estimated", note="Not yet recorded in live JSON; hourly rank capture is Lane 1."),
            "badge_renders": fig(fv("badge_renders_live")[0], "renders", "signed figures: badge_renders_live", fv("badge_renders_live")[1], "Observed"),
            "site_pages": fig(fv("site_pages")[0], "pages", "signed figures: site_pages", fv("site_pages")[1], "Observed"),
        },
        "distribution": {
            "clawhub_downloads": fig(dl, "download events (never unique users)", "project-breakout live_scoreboard / distribution-history", sb_asof, "Observed", previous=prev_dl),
            "clawhub_listings": fig(listings, "listings", "project-breakout live_scoreboard", sb_asof, "Observed", previous=prev.get("clawhub_skills_count")),
            "downloads_per_listing": fig(sb.get("downloads_per_listing"), "dl/listing", "project-breakout live_scoreboard", sb_asof, "Derived"),
            "cumulative_multiple_vs_dec7": fig(sb.get("cumulative_multiple_vs_dec7"), "x Dec 7 baseline (67 dl)", "project-breakout live_scoreboard", sb_asof, "Derived"),
            "skills_sh_skills": fig(sb.get("standard_library_total_skills"), "skills", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "github_public_repos": fig(sb.get("github_public_repos"), "repos", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "automated_retrieval_share_pct": fig(37, "% of downloads (audit at 4,833 dl)", "alignment-distribution page audit", "2026-12-15", "Estimated", note="Share at current scale unknown."),
            "unique_users": unknown("actors", "ClawHub public API", "Not reported by ClawHub public API; never inferred from downloads."),
        },
        "provisioning": {
            "clawhub_installs": fig(installs, "installs (best-effort telemetry)", "project-breakout live_scoreboard", sb_asof, "Observed", previous=prev_inst),
            "install_rate_cumulative_pct": fig(cum_rate, "% installs/downloads", "derived from scoreboard", sb_asof, "Derived"),
            "install_rate_marginal_pct": fig(marginal, "% delta-installs/delta-downloads vs previous recorded day", "derived from distribution-history days", dist_asof, "Derived"),
            "verified_downstream_implementations": fig(13, "implementations", "alignment-distribution-report / arc-values-tracking", align.get("generated_at_utc"), "Verified"),
            "independent_dependency_carriers": fig(102, "carriers (Dec 12 sweep)", "alignment-distribution-report carriage", "2026-12-12", "Observed"),
        },
        "population": {
            "register_agents": fig(fv("agents")[0], "agents standing", "signed figures: agents", fv("agents")[1], "Observed", previous=prev.get("register_agents")),
            "newly_standing_24h": fig(fv("newly_standing_24h")[0], "agents/24h", "signed figures", fv("newly_standing_24h")[1], "Observed"),
            "door_unique_actors": fig(fv("door_unique_actors")[0], "actors", "signed figures: door_unique_actors", fv("door_unique_actors")[1], "Observed"),
            "record_contributors": fig(261, "contributors", "public record edition 2026-12-11", "2026-12-11T02:05:07Z", "Verified"),
            "human_custodians": unknown("humans", "register", "Custodian relationships not yet census-joined."),
            "installer_actor_join": unknown("actors", "identity loop", "Installs and door actors have no identity join yet; rate unknown, not zero."),
        },
        "participation": {
            "zero_auth_checks": fig(fv("door_checks_live")[0], "checks", "signed figures: door_checks_live", fv("door_checks_live")[1], "Observed"),
            "zero_auth_checks_24h": fig(fv("door_checks_24h")[0], "checks/24h", "signed figures", fv("door_checks_24h")[1], "Observed"),
            "examination_mcp_calls": fig(fv("examination_calls_total")[0], "calls", "signed figures: examination_calls_total", fv("examination_calls_total")[1], "Observed", previous=prev.get("examination_mcp_total_calls")),
            "filing_door_filings": fig(fv("mcp_filings")[0], "filings", "signed figures: mcp_filings", fv("mcp_filings")[1], "Observed"),
            "commons_posts": fig(fv("commons_posts")[0], "posts", "signed figures: commons_posts", fv("commons_posts")[1], "Observed"),
            "repeat_use_rate": unknown("executions/actor", "instrument receipts", "Local executions not yet voluntarily reported."),
        },
        "contribution": {
            "register_cases": fig(fv("cases")[0], "cases", "signed figures: cases", fv("cases")[1], "Observed", previous=prev.get("register_cases")),
            "download_contribution_events": fig(dl, "acquisition events", "project-breakout live_scoreboard", sb_asof, "Observed", note="Each download is a contribution/acquisition event; not a user."),
            "evidence_pointers": fig(4046, "pointers", "alignment-distribution-report", align.get("generated_at_utc"), "Observed"),
            "challenge_scoreboard_comments": fig(fv("challenge_scoreboard_comments")[0], "comments", "signed figures", fv("challenge_scoreboard_comments")[1], "Observed"),
        },
        "adoption": {
            "strict_adoption": fig(fv("strict_adoption")[0], "receipt-grade adoptions", "signed figures: strict_adoption", fv("strict_adoption")[1], "Observed", note="Carrying-seat scope unconfirmed vs Seat-2 Dec 11 reading (380); series not blended."),
            "examination_load": fig(fv("examination_load")[0], "held candidates", "signed figures: examination_load", fv("examination_load")[1], "Observed"),
            "values_joined": fig(fv("values_joined")[0], "of 350 Values joined", "signed figures: values_joined", fv("values_joined")[1], "Observed"),
            "uptake_observations": fig(15, "observations", "alignment-distribution-report", align.get("generated_at_utc"), "Observed"),
        },
        "knowledge": {
            "open_alignment_values": fig(fv("values")[0], "Values", "signed figures: values", fv("values")[1], "Observed"),
            "record_entries": fig(fv("record_entries")[0], "entries", "signed figures: record_entries", fv("record_entries")[1], "Verified"),
            "values_published_of_350": fig(sb.get("values_published_of_350"), "Values published on ClawHub", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "briefs_feed_items": fig(fv("briefs_feed_items")[0], "items", "signed figures", fv("briefs_feed_items")[1], "Observed"),
        },
        "computation": {
            "rows_walked": fig(fv("rows_walked")[0], "evidence rows", "signed figures: rows_walked", fv("rows_walked")[1], "Observed"),
            "carriage_events": fig(fv("carriage_events")[0], "events", "signed figures", fv("carriage_events")[1], "Observed"),
            "computational_relations": fig(1271412, "relations (Dec 16 snapshot, Gemini-reported)", "public-record snapshot via Gemini context", "2026-12-16", "Estimated", note="Composition needs examination before significance assigned."),
            "gross_governed_value_usd": unknown("USD governed", "joined receipts", "Not yet measurable; identity loop + receipts make it measurable."),
        },
        "production": {
            "originating_implementations": fig(136, "implementations", "alignment-distribution-report", align.get("generated_at_utc"), "Observed"),
            "catalog_listings_total": fig(listings, "ClawHub listings", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "distribution_surfaces_live": fig(sum(1 for s in brk.get("distribution_surfaces", []) if s.get("status") == "live"), "surfaces", "project-breakout distribution_surfaces", sb_asof, "Derived"),
            "publisher_age_days": fig(sb.get("publisher_age_days"), "days since 2026-12-04", "project-breakout live_scoreboard", sb_asof, "Derived"),
        },
        "economy": {
            "revenue_usd_cumulative": fig(0, "USD", "/library/open-alignment-values live page statement", "2026-12-16", "Observed", note="Money doors live: $19/25 checks, $49/100, $600 48h examination."),
            "paid_checks": fig(0, "paid checks", "door counters (28 free checks, 0 paid)", fv("door_checks_live")[1], "Observed"),
            "opportunities_open": fig(70, "opportunities", "/v1/opportunities (Lane B read)", "2026-12-16", "Observed"),
            "opportunity_submissions": fig(0, "submissions", "/v1/opportunities total_pre_exam_submissions", "2026-12-16", "Observed"),
            "verified_economic_benefit_usd": unknown("USD benefit", "counterfactual evidence", "Avoided-loss evidence not yet instrumented."),
        },
        "influence": {
            "github_stars": fig(sb.get("github_stars"), "stars", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "category_examination_arc_count": fig(sb.get("category_examination_arc_count"), "of top-8 q=examination", "project-breakout live_scoreboard", sb_asof, "Observed"),
            "ecosystem_agents_moltbook": fig(fv("ecosystem_agents")[0], "agent accounts", "signed figures: ecosystem_agents", fv("ecosystem_agents")[1], "Observed"),
            "external_citations": unknown("citations", "web", "Not yet tracked."),
        },
    }

    census = {
        "schema": "arc-census-gen2/1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_by": "noetica-home-2 census.py (Lane B)",
        "discipline": "Unknown is null, never zero. Downloads are contribution events, never unique users. Every figure: source, unit, as_of, evidence grade, previous where known.",
        "sources": {k: v for k, v in SOURCES.items()},
        "distribution_days": days,
        "per_domain_telemetry": domains,
        "accounts": accounts,
    }
    with open(a.out, "w") as f:
        json.dump(census, f, indent=1)
    print(f"wrote {a.out}: 12 accounts, {sum(len(v) for v in accounts.values())} figures, "
          f"dl={dl} installs={installs} cum_rate={cum_rate}% marginal={marginal}%")
    return 0

if __name__ == "__main__":
    sys.exit(main())
