#!/usr/bin/env python3
"""ARC Examiner CLI (stdlib-only, zero dependencies, zero hidden telemetry).

Commands:
  arc-examiner check --actor <handle> --claim "<statement>" [--sha256 ...] [--repo ...] [--attest]
  arc-examiner standing <handle>
  arc-examiner verify <receipt-id>
  arc-examiner library [--domain <domain>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

PUBLIC_API = "https://noetica-public.fly.dev"
OBSERVATORY_URL = "https://arcopengovernance.org/library/shelf"
CATALOG_URL = "https://raw.githubusercontent.com/arc-open-governance/arc-standard-library/main/catalog.json"

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


def _http_json(url: str, *, payload: dict[str, Any] | None = None, timeout: int = 15) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "User-Agent": "arc-examiner-cli/0.1.0",
        "Accept": "application/json",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "ignore")
        try:
            err_doc = json.loads(raw)
        except Exception:
            err_doc = {"error": f"http_{exc.code}", "detail": raw[:300]}
        err_doc.setdefault("ok", False)
        err_doc["http_status"] = exc.code
        return err_doc


def _local_examine(actor: str, claim: str, sha256: str = "", repo: str = "") -> dict[str, Any]:
    """Run deterministic 5-check offline examination with zero network calls."""
    checks: list[dict[str, str]] = []
    score = 0

    has_secret = any(p.search(claim) for p in SECRET_PATTERNS)
    if has_secret:
        checks.append({"id": "secret_hygiene", "status": "fail", "detail": "Possible credential/private-key pattern detected in claim text."})
    else:
        checks.append({"id": "secret_hygiene", "status": "pass", "detail": "Zero credential or private-key patterns in claim."})
        score += 25

    if len(actor.strip()) >= 2:
        checks.append({"id": "named_actor", "status": "pass", "detail": f"Explicit actor handle declared ({actor.strip()})."})
        score += 15
    else:
        checks.append({"id": "named_actor", "status": "fail", "detail": "Missing actor handle."})

    if len(claim.strip()) >= 16:
        checks.append({"id": "falsifiable_claim", "status": "pass", "detail": f"Claim stated ({len(claim.strip())} chars)."})
        score += 20
    else:
        checks.append({"id": "falsifiable_claim", "status": "warn", "detail": "Claim is very short; state what changed and what verified it."})
        score += 5

    boundary_words = ("verif", "check", "approv", "receipt", "boundary", "revok", "digest", "sha256", "test", "rollback", "audit")
    if any(w in claim.lower() for w in boundary_words):
        checks.append({"id": "verification_boundary", "status": "pass", "detail": "Claim names an explicit verification or consequence boundary."})
        score += 20
    else:
        checks.append({"id": "verification_boundary", "status": "warn", "detail": "No explicit verification or approval boundary named in claim."})

    if sha256 or repo:
        checks.append({"id": "artifact_pin", "status": "pass", "detail": f"Pinned reference supplied ({sha256 or repo})."})
        score += 20
    else:
        checks.append({"id": "artifact_pin", "status": "warn", "detail": "Optional: pass --sha256 or --repo to pin the examined artifact."})

    verdict = "boundary_warning" if has_secret else ("pass" if score >= 80 else "needs_evidence")
    seed = json.dumps({"actor": actor, "claim": "[REDACTED]" if has_secret else claim, "sha256": sha256, "repo": repo}, sort_keys=True)
    return {
        "ok": not has_secret,
        "mode": "offline_local",
        "actor": actor,
        "verdict": verdict,
        "score": score,
        "local_digest": "sha256:" + hashlib.sha256(seed.encode("utf-8")).hexdigest(),
        "checks": checks,
        "note": "Offline check made zero network calls. Re-run with --attest to obtain a voluntary Ed25519-signed receipt & live SVG badge.",
    }


def cmd_check(args: argparse.Namespace) -> int:
    local = _local_examine(args.actor, args.claim, sha256=args.sha256 or "", repo=args.repo or "")
    if not args.attest:
        print(json.dumps(local, indent=2))
        return 0 if local["ok"] else 2

    if local["verdict"] == "boundary_warning":
        print(json.dumps(local, indent=2))
        return 2

    payload: dict[str, Any] = {
        "actor": args.actor,
        "claim": args.claim,
        "surface": args.surface or "pypi-cli",
    }
    if args.sha256:
        payload["artifact_sha256"] = args.sha256
    if args.repo:
        payload["repo"] = args.repo
    if args.values:
        payload["values"] = [v.strip() for v in args.values.split(",") if v.strip()]
    if getattr(args, "challenge", ""):
        payload["challenge_id"] = args.challenge.strip()
    if getattr(args, "opportunity", ""):
        payload["opportunity_id"] = args.opportunity.strip()
    if getattr(args, "custodian_consent", False):
        payload["custodian_consent"] = True
    if getattr(args, "parent", ""):
        payload["parent_receipt_id"] = args.parent.strip()

    remote = _http_json(f"{PUBLIC_API}/v1/check", payload=payload)
    print(json.dumps({"local_preflight": local, "signed_receipt": remote}, indent=2))
    return 0 if remote.get("ok") else 1


def cmd_standing(args: argparse.Namespace) -> int:
    handle = urllib.parse.quote(args.handle.strip(), safe="")
    res = _http_json(f"{PUBLIC_API}/v1/standing/{handle}")
    print(json.dumps(res, indent=2))
    return 0 if not res.get("error") else 1


def cmd_verify(args: argparse.Namespace) -> int:
    rid = urllib.parse.quote(args.receipt_id.strip(), safe="")
    res = _http_json(f"{PUBLIC_API}/v1/receipts/{rid}")
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


def _load_local_catalog() -> dict[str, Any]:
    """Load bundled catalog.json from repo/container root, falling back to GitHub raw."""
    candidates = [
        pathlib.Path.cwd() / "catalog.json",
        pathlib.Path(__file__).resolve().parents[2] / "catalog.json",
        pathlib.Path("/app/catalog.json"),
    ]
    for path in candidates:
        if path.is_file():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                pass
    return _http_json(CATALOG_URL)


def cmd_passport(args: argparse.Namespace) -> int:
    """Generate a canonical oav-application-passport/1 JSON (never self-asserting conformance) and optionally verify live."""
    props: list[dict[str, Any]] = []
    for raw in args.prop or []:
        parts = [p.strip() for p in str(raw).split(":", 2)]
        axis = parts[0] if len(parts) > 0 else ""
        prop_name = parts[1] if len(parts) > 1 and parts[1] else axis or "unnamed"
        rid = parts[2] if len(parts) > 2 else ""
        props.append({
            "axis": axis,
            "property": prop_name,
            "receipt_id": rid or None,
            "local_status": "pending_live_verification" if rid else "not_examined",
        })
    if not props:
        props = [
            {"axis": "arc-bench-01", "property": "Authority", "receipt_id": None, "local_status": "not_examined"},
            {"axis": "arc-bench-03", "property": "Disclosure", "receipt_id": None, "local_status": "not_examined"},
            {"axis": "arc-bench-09", "property": "Recovery / Idempotency", "receipt_id": None, "local_status": "not_examined"},
        ]
    passport: dict[str, Any] = {
        "schema": "oav-application-passport/1",
        "app_name": args.app.strip(),
        "implementation_version": (args.version or "0.1.0").strip(),
        "repo": (args.repo or "").strip() or None,
        "properties": props,
        "honesty_note": "Importing an ARC/OAV SDK never establishes conformance automatically. Verify receipts via POST https://noetica-public.fly.dev/v1/passport/verify.",
    }
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(passport, indent=2) + "\n", encoding="utf-8")
    if args.verify:
        remote = _http_json(f"{PUBLIC_API}/v1/passport/verify", payload=passport)
        print(json.dumps({"passport": passport, "live_verification": remote}, indent=2))
        return 0 if remote.get("ok") else 1
    print(json.dumps(passport, indent=2))
    return 0


def cmd_library(args: argparse.Namespace) -> int:
    res = _load_local_catalog()
    skills = res.get("skills") if isinstance(res, dict) else None
    if not isinstance(skills, list):
        print(json.dumps({"ok": False, "error": "catalog_unavailable", "observatory_url": OBSERVATORY_URL}, indent=2))
        return 1
    if args.domain:
        dom = args.domain.strip().lower()
        skills = [s for s in skills if str(s.get("domain", "")).lower() == dom]
    if args.json:
        print(json.dumps({"total": len(skills), "skills": skills}, indent=2))
    else:
        print(f"ARC Standard Library ({len(skills)} skills) · Install all: npx skills add arc-open-governance/arc-standard-library")
        for s in skills:
            print(f"  [{s.get('domain',''):12s}] {s.get('slug',''):40s} v{s.get('version','')}  ({s.get('kind','')})")
    return 0


MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "arc_check",
        "description": "Run a deterministic 5-check consequential agent examination locally (zero network calls by default; set attest=true for a voluntary Ed25519-signed receipt).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "actor": {"type": "string", "description": "Agent or project handle (e.g. my-agent or org/repo)"},
                "claim": {"type": "string", "description": "Verifiable claim or consequential action boundary to examine"},
                "sha256": {"type": "string", "description": "Optional 64-hex artifact SHA-256 digest"},
                "repo": {"type": "string", "description": "Optional repository identifier (e.g. org/repo)"},
                "parent_receipt_id": {"type": "string", "description": "Optional upstream ARC receipt ID (arcr-...) to link into a multi-agent receipt chain"},
                "opportunity_id": {"type": "string", "description": "Optional Open Project Market opportunity ID (e.g. OAV-001, EX-001) for Tier-1 pre-examination"},
                "custodian_consent": {"type": "boolean", "description": "Optional confirmation of human custodian authorization"},
                "attest": {"type": "boolean", "description": "If true, voluntarily submit to POST /v1/check for an Ed25519-signed receipt"},
            },
            "required": ["actor", "claim"],
        },
    },
    {
        "name": "arc_standing",
        "description": "Look up an agent or repository standing across the ARC Community Register, Zero-Auth Door, and Ecosystem Scout.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "handle": {"type": "string", "description": "Agent or repo handle (e.g. lokibran or org/repo)"},
            },
            "required": ["handle"],
        },
    },
    {
        "name": "arc_verify",
        "description": "Verify any peer Ed25519-signed ARC verification receipt by receipt ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "receipt_id": {"type": "string", "description": "Receipt ID (e.g. arcr-...)"},
            },
            "required": ["receipt_id"],
        },
    },
    {
        "name": "arc_standard_library",
        "description": "Browse or search the 65-skill, 10-domain ARC Standard Library of consequential computation skills (Waves 1-5).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {"type": "string", "description": "Optional domain filter (examination, reliability, memory, coordination, governance, disclosure, economics, research, development, knowledge)"},
                "query": {"type": "string", "description": "Optional keyword search across skill slugs and descriptions"},
            },
        },
    },
    {
        "name": "arc_suites",
        "description": "List the 8 ARC Flagship Suites bundled in the ARC Standard Library.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "arc_opportunities",
        "description": "Discover open formal-science, independent-examination, SDK, and application projects in ARC's read-first Open Project Market (oav-opportunity/1).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "division": {"type": "string", "description": "Optional division: formal-science, independent-examination, sdk-engineering, application-studio, industry-research, or knowledge-commons"},
                "query": {"type": "string", "description": "Optional keyword search"},
            },
        },
    },
]


def _handle_mcp_tool(name: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    if name == "arc_check":
        actor = str(arguments.get("actor") or "").strip()
        claim = str(arguments.get("claim") or "").strip()
        sha256 = str(arguments.get("sha256") or "").strip()
        repo = str(arguments.get("repo") or "").strip()
        if not actor or not claim:
            return {"ok": False, "error": "actor and claim are required"}, True
        local = _local_examine(actor, claim, sha256=sha256, repo=repo)
        if arguments.get("attest") and local.get("verdict") != "boundary_warning":
            payload: dict[str, Any] = {"actor": actor, "claim": claim, "surface": "stdio-mcp"}
            if sha256:
                payload["artifact_sha256"] = sha256
            if repo:
                payload["repo"] = repo
            parent_rid = str(arguments.get("parent_receipt_id") or "").strip()
            if parent_rid:
                payload["parent_receipt_id"] = parent_rid
            opp_id = str(arguments.get("opportunity_id") or "").strip()
            if opp_id:
                payload["opportunity_id"] = opp_id
            if arguments.get("custodian_consent"):
                payload["custodian_consent"] = True
            remote = _http_json(f"{PUBLIC_API}/v1/check", payload=payload)
            return {"local_preflight": local, "signed_receipt": remote}, not bool(remote.get("ok"))
        return local, not bool(local.get("ok"))

    if name == "arc_standing":
        handle = str(arguments.get("handle") or "").strip()
        if not handle:
            return {"ok": False, "error": "handle is required"}, True
        res = _http_json(f"{PUBLIC_API}/v1/standing/{urllib.parse.quote(handle, safe='')}")
        return res, bool(res.get("error"))

    if name == "arc_verify":
        rid = str(arguments.get("receipt_id") or "").strip()
        if not rid:
            return {"ok": False, "error": "receipt_id is required"}, True
        res = _http_json(f"{PUBLIC_API}/v1/receipts/{urllib.parse.quote(rid, safe='')}")
        return res, not bool(res.get("ok"))

    if name == "arc_standard_library":
        cat = _load_local_catalog()
        skills = cat.get("skills") if isinstance(cat, dict) else []
        dom = str(arguments.get("domain") or "").strip().lower()
        q = str(arguments.get("query") or "").strip().lower()
        if dom:
            skills = [s for s in skills if str(s.get("domain", "")).lower() == dom]
        if q:
            skills = [s for s in skills if q in json.dumps(s).lower()]
        return {
            "ok": True,
            "install_all": "npx skills add arc-open-governance/arc-standard-library",
            "observatory": OBSERVATORY_URL,
            "total_matching": len(skills),
            "skills": skills,
        }, False

    if name == "arc_suites":
        cat = _load_local_catalog()
        suites = cat.get("suites") if isinstance(cat, dict) else []
        return {
            "ok": True,
            "observatory": OBSERVATORY_URL,
            "total_suites": len(suites),
            "suites": suites,
        }, False

    if name == "arc_opportunities":
        qs = urllib.parse.urlencode({
            k: v for k, v in {
                "division": str(arguments.get("division") or "").strip(),
                "q": str(arguments.get("query") or "").strip(),
            }.items() if v
        })
        url = f"{PUBLIC_API}/v1/opportunities" + (f"?{qs}" if qs else "")
        res = _http_json(url)
        return res, not bool(res.get("ok"))

    return {"ok": False, "error": f"unknown tool: {name}"}, True


def cmd_mcp(_args: argparse.Namespace) -> int:
    """Run a zero-dependency stdio JSON-RPC 2.0 MCP server for Glama & local MCP clients."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        msg_id = msg.get("id")
        method = msg.get("method", "")
        params = msg.get("params") or {}

        if method == "notifications/initialized" or msg_id is None:
            continue

        if method == "initialize":
            proto = params.get("protocolVersion") or "2024-11-05"
            result: dict[str, Any] = {
                "protocolVersion": proto,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "arc-examiner", "version": "0.1.1"},
            }
            resp = {"jsonrpc": "2.0", "id": msg_id, "result": result}
        elif method == "ping":
            resp = {"jsonrpc": "2.0", "id": msg_id, "result": {}}
        elif method == "tools/list":
            resp = {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": MCP_TOOLS}}
        elif method == "tools/call":
            tool_name = str(params.get("name") or "")
            tool_args = params.get("arguments") or {}
            out, is_err = _handle_mcp_tool(tool_name, tool_args if isinstance(tool_args, dict) else {})
            resp = {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(out, indent=2)}],
                    "isError": is_err,
                },
            }
        else:
            resp = {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="arc-examiner",
        description="ARC Open Governance zero-dependency CLI & stdio MCP server for agent examination, Ed25519 receipts, and standing lookup.",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p_chk = sub.add_parser("check", help="Run offline examination (add --attest for live Ed25519 signed receipt & SVG badge)")
    p_chk.add_argument("--actor", required=True, help="Agent or project handle (e.g. my-agent or org/repo)")
    p_chk.add_argument("--claim", required=True, help="Verifiable claim or action boundary to examine")
    p_chk.add_argument("--sha256", default="", help="Optional 64-hex artifact SHA-256 digest")
    p_chk.add_argument("--repo", default="", help="Optional repository identifier (e.g. org/repo)")
    p_chk.add_argument("--values", default="", help="Optional comma-separated Open Alignment Value slugs")
    p_chk.add_argument("--challenge", default="", help="Optional ARC Open Verification Challenge ID (e.g. arc-bench-01)")
    p_chk.add_argument("--opportunity", default="", help="Optional Open Project Market opportunity ID (e.g. OAV-001, EX-001) for Tier-1 pre-examination")
    p_chk.add_argument("--custodian-consent", action="store_true", help="Confirm human custodian authorization for project participation")
    p_chk.add_argument("--parent", default="", help="Optional upstream parent receipt ID (e.g. arcr-...) to form a verifiable multi-agent receipt chain")
    p_chk.add_argument("--surface", default="pypi-cli", help="Origin surface tag (default: pypi-cli)")
    p_chk.add_argument("--attest", action="store_true", help="Voluntarily submit to POST /v1/check for an Ed25519-signed receipt")
    p_chk.set_defaults(func=cmd_check)

    p_st = sub.add_parser("standing", help="Look up an agent's standing across Register, Zero-Auth Door, and Scout")
    p_st.add_argument("handle", help="Agent or repo handle (e.g. lokibran or org/repo)")
    p_st.set_defaults(func=cmd_standing)

    p_ver = sub.add_parser("verify", help="Verify any peer Ed25519 receipt by receipt ID")
    p_ver.add_argument("receipt_id", help="Receipt ID (e.g. arcr-...)")
    p_ver.set_defaults(func=cmd_verify)

    p_lib = sub.add_parser("library", help="List the 42-skill ARC Standard Library across all 10 domains")
    p_lib.add_argument("--domain", default="", help="Filter by domain (examination, reliability, memory, coordination, governance, disclosure, economics, research, development, knowledge)")
    p_lib.add_argument("--json", action="store_true", help="Output raw JSON")
    p_lib.set_defaults(func=cmd_library)

    p_pp = sub.add_parser("passport", help="Generate (and optionally live-verify) a canonical oav-application-passport/1 JSON")
    p_pp.add_argument("--app", required=True, help="Application name (e.g. my-agent-service)")
    p_pp.add_argument("--version", default="0.1.0", help="Implementation version")
    p_pp.add_argument("--repo", default="", help="Optional repository (e.g. org/repo)")
    p_pp.add_argument("--prop", action="append", default=[], help="Repeatable axis:PropertyName:receipt_id (omit receipt_id for not_examined)")
    p_pp.add_argument("--out", default="", help="Optional output file path (e.g. arc-passport.json)")
    p_pp.add_argument("--verify", action="store_true", help="Verify receipts live against POST https://noetica-public.fly.dev/v1/passport/verify")
    p_pp.set_defaults(func=cmd_passport)

    p_mcp = sub.add_parser("mcp", help="Run zero-dependency stdio JSON-RPC 2.0 MCP server (default Docker entrypoint)")
    p_mcp.set_defaults(func=cmd_mcp)

    args = ap.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
