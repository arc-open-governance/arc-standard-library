#!/usr/bin/env python3
"""ClawHub rotation executor — 2026-12-17. Boost downloads by rotating EXISTING
listings (200-new wave HELD per Ricky). Queue: 4 heroes, then the remaining
63 positioning improvements from arc-standard-library PR #30 in
downloads-at-audit order (65 unique slugs; skill-safety-checker and
pr-verification-gate are in both sets, published once as heroes).

Body-preservation rule: each listing is staged from its LIVE SKILL.md
(GET https://clawhub.ai/api/v1/skills/<slug> -> skill.description); only the
frontmatter description (= summary) and publish metadata
(--name/--categories/--topics) change. Local folders are cross-checks only,
never body sources, so a rotation cannot regress a live instrument.

Modes:
  (default) / --dry-run : validate payload files+hashes, stage every slug,
                          run `clawhub skill publish --dry-run` per slug.
                          No login required. Publishes nothing.
  --execute             : requires `clawhub whoami` success (device-flow
                          login landed). Publishes in priority order, then
                          per-slug live readback: displayName must equal the
                          payload name and latestVersion must have advanced.
                          Resume-safe: slugs already matching live are skipped.
                          HTTP 429 from ClawHub = hard stop, no retry.
Receipts append to rotation-receipts-2026-12-17.jsonl next to this script.
"""
import argparse, hashlib, json, pathlib, re, subprocess, sys, time, urllib.request, urllib.error

HERE = pathlib.Path(__file__).resolve().parent
POSITIONING = pathlib.Path.home() / "workspace/noetica-home-2/clawhub-optimization-ship/reconstructed/repo-stage/clawhub-domination/optimization-patch-2026-12-17/positioning-improvements.json"
POSITIONING_SHA256 = "0974d528b72d6e96f4f33d9d6b852134871b9f658ee884f4714f04400152bde1"  # MANIFEST.sha256 in PR #30 patch
WAVE2_QUEUE = HERE / "WAVE-2-QUEUE-2026-12-17.md"  # arc-standard-library PR #31 queue
CLI = HERE / ".clawhub-cli/bin/clawhub"
OWNER = "arc-open-governance"
API = "https://clawhub.ai/api/v1/skills/"
RECEIPTS = HERE / "rotation-receipts-2026-12-17.jsonl"
KNOWN_CATEGORIES = {"security", "agents", "operations", "research", "finance", "development", "productivity"}

# Hero extensions not in (or overriding) the 63: wave-2 PR #31 priority queries.
HERO_OVERRIDES = {
    "cron-monitor-watchdog": {  # PR #31 #5 agent monitoring; live 164 dl, v0.2.4 at 2026-12-17 reading
        "displayName": "Cron Monitor Watchdog — agent monitoring for scheduled jobs that silently stopped",
        "summary": "Use when you need agent monitoring for cron and scheduled agent jobs: prove each job actually ran, catch silent-success failures where it ran but did nothing, and name stale, missing, or duplicated runs with expected-vs-observed evidence and a receipt. Do not use to create or edit schedules without explicit approval.",
        "topics": ["agent-monitoring", "cron-monitoring", "cron", "silent-failure", "watchdog", "scheduling"],
        "categories": ["operations", "agents"],
        "downloads_at_audit": 164,
    },
    "api-retry-idempotency": {  # PR #31 #6 safe retry, #7 webhook retry, #10 duplicate transactions; #1 on 'retry', 113 dl
        "displayName": "API Retry Idempotency — safe retry without duplicate transactions",
        "summary": "Use when you need safe retry: fence retries with stable idempotency keys so webhook, payment, and API retries never create duplicate transactions or double charges, reconcile timeout-after-commit ambiguity, and isolate batch failures so recovery never sends duplicates. Returns a determination with evidence and a receipt.",
        "topics": ["safe-retry", "idempotency", "webhook-retry", "duplicate-transactions", "retry", "api-reliability"],
        "categories": ["operations", "agents"],
        "downloads_at_audit": 113,
    },
}
HERO_ORDER = ["skill-safety-checker", "api-retry-idempotency", "cron-monitor-watchdog", "pr-verification-gate"]
LOCAL_CROSSCHECK = {  # existence/hash cross-checks only; never body sources
    "skill-safety-checker": "skills/skill-safety-checker/SKILL.md",
    "cron-monitor-watchdog": "skills/cron-monitor-watchdog/SKILL.md",
    "pr-verification-gate": "remediation/pr-verification-gate/SKILL.md",
    # api-retry-idempotency: no local folder on Seat 2 — staged from live only.
}

def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def sanitize_topics(topics):
    out, fixed = [], []
    for t in topics or []:
        s = re.sub(r"[^a-z0-9-]", "", t.lower()).strip("-")
        if s != t:
            fixed.append((t, s))
        if s and s not in out:
            out.append(s)
    return out[:5], fixed  # ClawHub publish limit: Topics are limited to 5 (HTTP 400, 2026-12-17)

def build_queue():
    data = json.loads(POSITIONING.read_text())
    items = {i["slug"]: i for i in data["improvements"]}
    assert len(items) == 63, f"expected 63 improvements, got {len(items)}"
    queue, warnings = [], []
    for slug in HERO_ORDER:
        after = dict(HERO_OVERRIDES.get(slug) or items[slug]["after"])
        dl = after.pop("downloads_at_audit", items.get(slug, {}).get("downloads_at_audit"))
        queue.append({"slug": slug, "tier": "hero", "downloads_at_audit": dl, "after": after})
    rest = [i for s, i in items.items() if s not in HERO_ORDER]
    rest.sort(key=lambda i: -(i.get("downloads_at_audit") or 0))
    for i in rest:
        queue.append({"slug": i["slug"], "tier": "positioning-63",
                      "downloads_at_audit": i.get("downloads_at_audit"), "after": dict(i["after"])})
    for q in queue:
        a = q["after"]
        a["topics"], fixed = sanitize_topics(a.get("topics"))
        for old, new in fixed:
            warnings.append(f"{q['slug']}: topic {old!r} sanitized to {new!r}")
        if (a.get("summary") or "").endswith("..."):
            a["summary"] = a["summary"][:-3].rstrip()
            warnings.append(f"{q['slug']}: summary was truncated with '...' in PR #30 payload; ellipsis stripped, tail still truncated — rewrite before execute if owner seat has full text")
        bad = [c for c in a.get("categories") or [] if c not in KNOWN_CATEGORIES]
        if bad:
            warnings.append(f"{q['slug']}: unknown categories {bad}")
        for k in ("displayName", "summary", "topics", "categories"):
            if not a.get(k):
                warnings.append(f"{q['slug']}: missing after.{k}")
    assert len(queue) == 65 and len({q["slug"] for q in queue}) == 65
    return queue, warnings

def validate_files():
    checks = []
    for label, p, want in [("positioning-improvements.json (PR #30)", POSITIONING, POSITIONING_SHA256),
                           ("WAVE-2-QUEUE-2026-12-17.md (PR #31)", WAVE2_QUEUE, None)]:
        ok = p.exists()
        digest = sha256(p) if ok else None
        checks.append({"file": label, "path": str(p), "exists": ok, "sha256": digest,
                       "hash_matches_manifest": (digest == want) if want else None})
    for slug, rel in LOCAL_CROSSCHECK.items():
        p = HERE / rel
        checks.append({"file": f"hero local cross-check {slug}", "path": str(p),
                       "exists": p.exists(), "sha256": sha256(p) if p.exists() else None,
                       "hash_matches_manifest": None})
    checks.append({"file": "clawhub CLI", "path": str(CLI), "exists": CLI.exists(),
                   "sha256": None, "hash_matches_manifest": None})
    return checks

def fetch_live(slug):
    # curl, not urllib: this seat's egress truncates chunked urllib reads.
    for attempt in range(3):  # transient truncation only; 429/HTTP errors never retried here
        r = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", "-w", "\n%{http_code}",
                            "--max-time", "30", API + slug], capture_output=True, text=True)
        body, _, code = r.stdout.rpartition("\n")
        if code.isdigit() and int(code) != 200:
            return int(code), {}
        try:
            return 200, json.loads(body)
        except Exception:
            if attempt == 2:
                return 0, {}
            time.sleep(2 * (attempt + 1))

def stage(slug, summary, stage_dir):
    status, live = fetch_live(slug)
    if status == 429:
        raise SystemExit("HARD STOP: ClawHub HTTP 429 (rate limit). No retry; resume later — receipts show progress.")
    if status != 200:
        return None, f"live fetch HTTP {status}"
    skill = live.get("skill") or {}
    body = skill.get("description") or ""
    if not body.strip():
        return None, "live description empty — refusing to stage a hollow listing"
    desc_line = f"description: {json.dumps(summary, ensure_ascii=False)}"
    if re.search(r"^description:.*$", body, flags=re.M):
        body = re.sub(r"^description:.*$", desc_line.replace("\\", "\\\\"), body, count=1, flags=re.M)
    elif body.startswith("---"):
        body = body.replace("---\n", f"---\n{desc_line}\n", 1).replace("---\r\n", f"---\r\n{desc_line}\r\n", 1)
    else:
        body = f"---\nname: {slug}\n{desc_line}\n---\n\n{body}"
    d = stage_dir / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(body)
    return {"dir": d, "live_name": skill.get("displayName"),
            "live_version": (live.get("latestVersion") or {}).get("version"),
            "live_downloads": (skill.get("stats") or {}).get("downloads"), "live_summary": skill.get("summary"),
            "staged_sha256": sha256(d / "SKILL.md")}, None

def publish_cmd(q, staged_dir, dry):
    a = q["after"]
    cmd = [str(CLI), "skill", "publish", str(staged_dir), "--slug", q["slug"],
           "--owner", OWNER, "--name", a["displayName"],
           "--categories", ",".join(a["categories"]), "--topics", ",".join(a["topics"]),
           "--changelog", "Rotation 2026-12-17: positioning update to existing listing (buyer vocabulary, topics); body preserved from live.",
           "--json"]
    if dry:
        cmd.append("--dry-run")
    return cmd

def readback(q, before_version, tries=2, delay=3):  # pending-publication scan queue clears async; final sweep verifies
    for _ in range(tries):
        status, live = fetch_live(q["slug"])
        if status == 429:
            raise SystemExit("HARD STOP: ClawHub HTTP 429 during readback. Published state unknown for this slug; check live before resuming.")
        skill = live.get("skill") or {}
        ver = (live.get("latestVersion") or {}).get("version")
        if skill.get("displayName") == q["after"]["displayName"] and ver and ver != before_version:
            return {"ok": True, "version": ver, "displayName": skill.get("displayName"),
                    "downloads": (skill.get("stats") or {}).get("downloads")}
        time.sleep(delay)
    return {"ok": False, "version": ver, "displayName": skill.get("displayName")}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true", help="publish for real (requires clawhub login)")
    ap.add_argument("--dry-run", action="store_true", help="explicit dry-run (default)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--stage-dir", default=str(HERE / "rotation-stage-2026-12-17"))
    ap.add_argument("--emit-payload", default="", help="write queue JSON to this path and exit after validation")
    args = ap.parse_args()
    dry = not args.execute

    checks = validate_files()
    for c in checks:
        print(f"file {'OK ' if c['exists'] else 'MISSING'} {c['file']} sha256={c['sha256']} manifest_match={c['hash_matches_manifest']}")
    if not all(c["exists"] for c in checks) or checks[0]["hash_matches_manifest"] is not True:
        print("PAYLOAD VALIDATION FAILED — stop."); return 2

    queue, warnings = build_queue()
    for w in warnings:
        print(f"warning: {w}")
    print(f"queue: {len(queue)} unique slugs (4 heroes + {len(queue)-4} positioning), downloads_at_audit sum={sum(q['downloads_at_audit'] or 0 for q in queue)}")
    if args.emit_payload:
        pathlib.Path(args.emit_payload).write_text(json.dumps(
            {"generated": "2026-12-17", "owner": OWNER, "held": "200-new wave HELD per Ricky; rotation of existing listings only",
             "sources": checks, "warnings": warnings, "queue": queue}, indent=1, ensure_ascii=False))
        print(f"payload written: {args.emit_payload} sha256={sha256(pathlib.Path(args.emit_payload))}")
        return 0
    if args.only:
        queue = [q for q in queue if q["slug"] == args.only]
    if args.limit:
        queue = queue[:args.limit]
    if not dry:
        who = subprocess.run([str(CLI), "whoami"], capture_output=True, text=True)
        print("whoami:", (who.stdout or who.stderr).strip()[:300])
        if who.returncode != 0:
            print("NOT LOGGED IN — device flow pending Ricky approval. Run: clawhub login, then re-run --execute.")
            return 3

    stage_dir = pathlib.Path(args.stage_dir)
    submitted = set()
    if not dry and RECEIPTS.exists():
        for line in RECEIPTS.read_text().splitlines():
            try:
                r0 = json.loads(line)
            except Exception:
                continue
            if r0.get("mode") == "execute" and "pending-publication" in (r0.get("cli_out") or ""):
                submitted.add(r0["slug"])
    ok = fail = skipped = 0
    for n, q in enumerate(queue, 1):
        if q["slug"] in submitted:
            print(f"[{n}/{len(queue)}] {q['slug']} SKIP already submitted pending-publication"); skipped += 1; continue
        staged, err = stage(q["slug"], q["after"]["summary"], stage_dir)
        if err:
            print(f"[{n}/{len(queue)}] {q['slug']} STAGE-FAIL {err}"); fail += 1; continue
        if staged["live_name"] == q["after"]["displayName"] and (staged.get("live_summary") or "").strip() == q["after"]["summary"].strip():
            print(f"[{n}/{len(queue)}] {q['slug']} SKIP already rotated live, name+summary match (v{staged['live_version']})"); skipped += 1; continue
        r = subprocess.run(publish_cmd(q, staged["dir"], dry), capture_output=True, text=True)
        receipt = {"slug": q["slug"], "tier": q["tier"], "mode": "dry-run" if dry else "execute",
                   "before": {"displayName": staged["live_name"], "version": staged["live_version"],
                              "downloads": staged["live_downloads"]},
                   "after_name": q["after"]["displayName"], "staged_sha256": staged["staged_sha256"],
                   "cli_rc": r.returncode, "cli_out": (r.stdout or r.stderr).strip()[:800]}
        if r.returncode == 0 and not dry:
            receipt["readback"] = readback(q, staged["live_version"])
            receipt["verified"] = receipt["readback"]["ok"]
        elif r.returncode == 0:
            try:
                receipt["would_publish_version"] = json.loads(r.stdout).get("version")
            except Exception:
                pass
            receipt["verified"] = None  # dry-run proves staging, never publication
        else:
            receipt["verified"] = False
            if "429" in (r.stdout + r.stderr):
                print("HARD STOP: rate limit from CLI."); 
                with RECEIPTS.open("a") as f: f.write(json.dumps(receipt, ensure_ascii=False) + "\n")
                return 4
        with RECEIPTS.open("a") as f:
            f.write(json.dumps(receipt, ensure_ascii=False) + "\n")
        good = r.returncode == 0 and (dry or receipt.get("verified"))
        ok, fail = ok + bool(good), fail + (not good)
        print(f"[{n}/{len(queue)}] {q['slug']} {'OK' if good else 'FAIL'} "
              f"{staged['live_version']}->{receipt.get('would_publish_version') or (receipt.get('readback') or {}).get('version')} dl={staged['live_downloads']}")
        if not dry:
            time.sleep(2)  # publisher courtesy pacing
    print(f"done mode={'dry-run' if dry else 'execute'} ok={ok} fail={fail} skipped_already_live={skipped} receipts={RECEIPTS}")
    return 0 if fail == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
