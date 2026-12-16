#!/usr/bin/env python3
"""Zero-dependency offline RAG & research citation correspondence checker (rag-citation-checker v0.2.0).

Audits a local Markdown brief/report for placeholder/broken links, uncited percentage claims,
missing integer denominators beside rates, and optional local source-corpus verification.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"(?i)(citation needed|source needed|todo:\s*add\s*source|https?://example\.(?:com|org)|\[link\]|\[TBD\])")
PCT_LINE_RE = re.compile(r"\b\d+(?:\.\d+)?%")
DENOM_HINT_RE = re.compile(r"(\b\d+\s*/\s*\d+\b|\bof\s+\d+|\bn\s*=\s*\d+|\bdenominator|\bsample|\bscenario|\billustrative|\bhypothetical)", re.I)
LINK_RE = re.compile(r"https?://[^\s)\]>\"']+")


def audit_doc(doc_path: Path, sources_json: Path | None = None) -> dict:
    if not doc_path.is_file():
        return {"ok": False, "error": f"Document not found: {doc_path}", "verdict": "FAILED_CORRESPONDENCE"}
    lines = doc_path.read_text(encoding="utf-8", errors="replace").splitlines()
    raw = "\n".join(lines)
    urls = sorted(set(LINK_RE.findall(raw)))

    findings: list[dict] = []
    for idx, ln in enumerate(lines, start=1):
        if PLACEHOLDER_RE.search(ln):
            findings.append({"severity": "CRITICAL", "line": idx, "code": "placeholder_or_example_citation", "detail": ln.strip()[:140]})
        if PCT_LINE_RE.search(ln) and not DENOM_HINT_RE.search(ln):
            findings.append({"severity": "MEDIUM", "line": idx, "code": "percentage_without_denominator_or_caveat", "detail": ln.strip()[:140]})

    if sources_json is not None:
        if not sources_json.is_file():
            findings.append({"severity": "HIGH", "code": "missing_sources_json", "detail": str(sources_json)})
        else:
            sdata = json.loads(sources_json.read_text(encoding="utf-8"))
            allowed = set(sdata.get("verified_urls") or []) if isinstance(sdata, dict) else set(sdata if isinstance(sdata, list) else [])
            unverified = [u for u in urls if u not in allowed]
            if unverified:
                findings.append({"severity": "HIGH", "code": "urls_absent_from_verified_corpus", "urls": unverified})

    sevs = {f["severity"] for f in findings}
    if "CRITICAL" in sevs or "HIGH" in sevs:
        verdict = "FAILED_CORRESPONDENCE"
    elif findings:
        verdict = "PARTIAL_EVIDENCE"
    else:
        verdict = "GROUNDED"

    return {
        "schema": "arc-rag-citation-audit/1",
        "skill": "rag-citation-checker",
        "document": str(doc_path),
        "citations_found": len(urls),
        "findings_count": len(findings),
        "findings": findings,
        "verdict": verdict,
        "next_step": {
            "recommended_companion_skills": ["web-source-verifier", "deep-research-audit", "memory-integrity-check"],
            "free_signed_receipt_api": "https://noetica-public.fly.dev/v1/check",
            "verify_certificate_url": "https://arcopengovernance.org/examine",
            "check_packs_and_48h_exam": "https://arcopengovernance.org/desk#pricing",
            "note": "Offline check is not a human-grade examination; payment never buys a favorable verdict.",
        },
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 check_citations.py <report.md> [verified-sources.json]", file=sys.stderr)
        return 2
    doc = Path(sys.argv[1])
    src = Path(sys.argv[2]) if len(sys.argv) >= 3 else None
    res = audit_doc(doc, src)
    print(json.dumps(res, indent=2))
    return 0 if res.get("verdict") == "GROUNDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
