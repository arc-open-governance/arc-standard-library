#!/usr/bin/env python3
"""Cross-seat GitHub awesome-* directory PR submitter (supports --dry-run)."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
import time
from pathlib import Path


def gh_api(method: str, endpoint: str, payload: dict | None = None) -> tuple[int, str]:
    cmd = ["gh", "api", "-X", method, endpoint]
    if payload is not None:
        cmd.extend(["--input", "-"])
        p = subprocess.run(cmd, input=json.dumps(payload), capture_output=True, text=True, timeout=45)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
    return p.returncode, (p.stdout or p.stderr or "").strip()


def apply_transform(txt: str, spec: dict) -> str:
    if "arc-open-governance/arc-standard-library" in txt:
        return txt
    anchor = spec["anchor"]
    idx = txt.find(anchor)
    if idx == -1:
        raise RuntimeError(f"Anchor not found in {spec['repo']}/{spec['file']}: {anchor!r}")
    mode = spec.get("insert_mode", "after_anchor")
    if mode == "after_line":
        eol = txt.find("\n", idx)
        pos = len(txt) if eol == -1 else eol + 1
        return txt[:pos] + spec["entry"] + "\n" + txt[pos:]
    pos = idx + len(anchor)
    return txt[:pos] + spec["entry"] + txt[pos:]


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python tools/submit_awesome_batch.py <manifest.json> [--dry-run]", file=sys.stderr)
        return 2
    manifest = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    dry_run = "--dry-run" in sys.argv[2:]
    fork_owner = manifest.get("fork_owner") or "Syzygy-research"
    ok_n = 0
    for spec in manifest.get("targets") or []:
        up = spec["repo"]
        br = spec["branch"]
        fpath = spec["file"]
        if dry_run:
            rc, out = gh_api("GET", f"repos/{up}/contents/{fpath}")
            if rc != 0:
                print(f"[DRY_FAIL] {up}: {out[:160]}")
                continue
            txt = base64.b64decode(json.loads(out)["content"]).decode("utf-8", errors="replace")
            try:
                new_txt = apply_transform(txt, spec)
                changed = new_txt != txt
                print(f"[DRY_OK] {up} ({spec.get('stars')}*) | anchor_found=True | changed={changed}")
                ok_n += 1
            except Exception as e:
                print(f"[DRY_FAIL] {up}: {e}")
            continue

        rc, out = gh_api("GET", f"repos/{up}")
        if rc != 0:
            print(f"[FAIL] {up}: {out[:160]}")
            continue
        def_br = json.loads(out)["default_branch"]
        rc_f, out_f = gh_api("POST", f"repos/{up}/forks", {})
        if rc_f != 0:
            print(f"[FAIL] fork {up}: {out_f[:160]}")
            continue
        fork_full = json.loads(out_f)["full_name"]
        for _ in range(10):
            if gh_api("GET", f"repos/{fork_full}/git/ref/heads/{def_br}")[0] == 0:
                break
            time.sleep(2)
        gh_api("POST", f"repos/{fork_full}/merge-upstream", {"branch": def_br})
        time.sleep(1)
        sha = json.loads(gh_api("GET", f"repos/{fork_full}/git/ref/heads/{def_br}")[1])["object"]["sha"]
        gh_api("DELETE", f"repos/{fork_full}/git/refs/heads/{br}")
        gh_api("POST", f"repos/{fork_full}/git/refs", {"ref": f"refs/heads/{br}", "sha": sha})

        meta = json.loads(gh_api("GET", f"repos/{fork_full}/contents/{fpath}?ref={br}")[1])
        old_txt = base64.b64decode(meta["content"]).decode("utf-8")
        new_txt = apply_transform(old_txt, spec)
        b64 = base64.b64encode(new_txt.encode("utf-8")).decode("ascii")
        rc_u, out_u = gh_api(
            "PUT",
            f"repos/{fork_full}/contents/{fpath}",
            {"message": spec["commit_message"], "content": b64, "sha": meta["sha"], "branch": br},
        )
        if rc_u != 0:
            print(f"[FAIL] PUT {up}: {out_u[:180]}")
            continue
        rc_p, out_p = gh_api(
            "POST",
            f"repos/{up}/pulls",
            {"title": spec["pr_title"], "head": f"{fork_owner}:{br}", "base": def_br, "body": spec["pr_body"]},
        )
        if rc_p != 0:
            print(f"[FAIL] PR {up}: {out_p[:200]}")
            continue
        print(f"[PR_OK] {up} -> {json.loads(out_p)['html_url']}")
        ok_n += 1
    print(f"AWESOME_BATCH_SUMMARY: OK={ok_n}/{len(manifest.get('targets') or [])} DRY_RUN={dry_run}")
    return 0 if ok_n == len(manifest.get("targets") or []) else 1


if __name__ == "__main__":
    raise SystemExit(main())
