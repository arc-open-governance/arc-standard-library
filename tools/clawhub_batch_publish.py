#!/usr/bin/env python3
"""Cross-seat portable ClawHub batch publisher for arc-standard-library.

Works on any admitted seat (Windows Laptop, Home Seat, macOS, Linux) with zero hardcoded
user-specific paths. Locates the ClawHub CLI via:
  1. CLAWHUB_CLI env var (path to clawdhub.js or executable)
  2. `clawhub` / `clawdhub` on PATH
  3. Local npm npx cache discovery (Windows/macOS/Linux)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def resolve_clawhub_cmd() -> list[str]:
    env_cli = os.environ.get("CLAWHUB_CLI", "").strip()
    if env_cli:
        p = Path(env_cli)
        if p.suffix.lower() in (".js", ".mjs", ".cjs"):
            return ["node", str(p)]
        return [str(p)]
    for bin_name in ("clawhub", "clawdhub"):
        found = shutil.which(bin_name)
        if found:
            return [found]
    # Search npm npx cache for clawdhub.js across OSes
    candidates = [
        Path.home() / "AppData" / "Local" / "npm-cache" / "_npx",
        Path.home() / ".npm" / "_npx",
    ]
    for base in candidates:
        if base.is_dir():
            for hit in sorted(base.rglob("clawdhub.js")):
                return ["node", str(hit)]
    raise RuntimeError("ClawHub CLI not found. Set CLAWHUB_CLI or install clawhub on PATH.")


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python tools/clawhub_batch_publish.py <manifest.json> [--dry-run]", file=sys.stderr)
        return 2
    manifest_path = Path(sys.argv[1])
    dry_run = "--dry-run" in sys.argv[2:]
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    owner = str(data.get("owner") or "arc-open-governance")
    items = data.get("items") or []
    base_cmd = ["echo", "DRY_RUN"] if dry_run else resolve_clawhub_cmd()

    ok_cnt = 0
    fail_cnt = 0
    for idx, item in enumerate(items, start=1):
        slug = item["slug"]
        ver = item["version"]
        changelog = item.get("changelog") or f"Release {slug}@{ver}"
        sdir = ROOT / "skills" / slug
        if not (sdir / "SKILL.md").is_file():
            fail_cnt += 1
            print(f"[{idx:02d}/{len(items):02d}] FAIL {slug}@{ver} :: missing {sdir / 'SKILL.md'}", flush=True)
            continue
        cmd = [
            *base_cmd,
            "--no-input",
            "publish",
            str(sdir),
            "--slug",
            slug,
            "--owner",
            owner,
            "--version",
            ver,
            "--changelog",
            changelog,
        ]
        if dry_run:
            ok_cnt += 1
            print(f"[{idx:02d}/{len(items):02d}] DRY_RUN {slug}@{ver} ({sdir})", flush=True)
            continue
        try:
            proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=90)
            combined = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
            line = " | ".join(ln.strip() for ln in combined.splitlines() if ln.strip())[-240:]
            if proc.returncode == 0:
                ok_cnt += 1
                print(f"[{idx:02d}/{len(items):02d}] OK {slug}@{ver} :: {line}", flush=True)
            else:
                fail_cnt += 1
                print(f"[{idx:02d}/{len(items):02d}] FAIL {slug}@{ver} :: {line}", flush=True)
        except subprocess.TimeoutExpired:
            fail_cnt += 1
            print(f"[{idx:02d}/{len(items):02d}] FAIL {slug}@{ver} :: TIMEOUT", flush=True)
        time.sleep(1.2)

    print(f"\nBATCH_PUBLISH_SUMMARY: OK={ok_cnt}/{len(items)} FAIL={fail_cnt} DRY_RUN={dry_run}", flush=True)
    return 0 if fail_cnt == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
