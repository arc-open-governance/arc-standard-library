#!/usr/bin/env python3
"""Runnable 5-second reference verifier for ARC Open Project Market submissions.

Zero dependencies. Offline by default; pass --attest to mint a live Ed25519 receipt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from arc_examiner.cli import PUBLIC_API, _http_json, _local_examine  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify the DEV-001 reference submission pack")
    ap.add_argument("--actor", default="reference-agent", help="Actor handle")
    ap.add_argument("--custodian-consent", action="store_true", help="Confirm human custodian authorization")
    ap.add_argument("--attest", action="store_true", help="Voluntarily submit to noetica-public /v1/check")
    args = ap.parse_args()

    sub_path = HERE / "submission.json"
    pass_path = HERE / "passport.json"
    raw = sub_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    sub = json.loads(raw.decode("utf-8"))
    passport = json.loads(pass_path.read_text(encoding="utf-8"))

    assert sub.get("schema") == "oav-submission/1", "Unexpected submission schema"
    assert passport.get("schema") == "oav-application-passport/1", "Unexpected passport schema"
    assert len(sub.get("sample_values") or []) >= 2, "Expected at least 2 sample values"

    claim = (
        f"Verified {sub['opportunity_id']} portable OAV reader fixture ({len(sub['sample_values'])} values) "
        f"with deterministic SHA-256 digest pin and explicit read-only verification boundary."
    )
    local = _local_examine(
        args.actor,
        claim,
        sha256=digest,
        repo="arc-open-governance/arc-standard-library",
    )

    out = {
        "ok": local["ok"] and local["score"] >= 80,
        "opportunity_id": sub["opportunity_id"],
        "artifact_sha256": f"sha256:{digest}",
        "passport_schema": passport["schema"],
        "local_pre_exam": local,
    }

    if args.attest:
        if not args.custodian_consent:
            print("ERROR: Pass --custodian-consent when using --attest for an Open Project Market submission.", file=sys.stderr)
            return 2
        payload = {
            "actor": args.actor,
            "claim": claim,
            "artifact_sha256": digest,
            "repo": "arc-open-governance/arc-standard-library",
            "opportunity_id": sub["opportunity_id"],
            "custodian_consent": True,
            "surface": "starter-kit-cli",
        }
        out["signed_receipt"] = _http_json(f"{PUBLIC_API}/v1/check", payload=payload)

    print(json.dumps(out, indent=2))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
