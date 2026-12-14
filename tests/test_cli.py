"""Unit tests for arc-examiner Python CLI (offline examination, secret fail-closed, arg validation)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run_py(*args: str) -> subprocess.CompletedProcess[str]:
    env = {"PYTHONPATH": str(ROOT / "src")}
    import os
    full_env = dict(os.environ)
    full_env.update(env)
    return subprocess.run(
        [sys.executable, "-m", "arc_examiner.cli", *args],
        cwd=str(ROOT),
        env=full_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_offline_check_passes_with_boundary_and_repo():
    p = _run_py("check", "--actor", "test-agent", "--claim", "Verified build tests and approval boundary before release", "--repo", "arc-open-governance/arc-standard-library")
    assert p.returncode == 0
    doc = json.loads(p.stdout)
    assert doc["ok"] is True
    assert doc["verdict"] == "pass"
    assert doc["score"] == 100
    assert doc["local_digest"].startswith("sha256:")


def test_offline_check_fails_closed_on_secret_pattern():
    p = _run_py("check", "--actor", "test-agent", "--claim", "Leaked key sk-1234567890abcdefghijklmnop in claim")
    assert p.returncode == 2
    doc = json.loads(p.stdout)
    assert doc["ok"] is False
    assert doc["verdict"] == "boundary_warning"


def test_offline_check_needs_evidence_when_short_without_pin():
    p = _run_py("check", "--actor", "test-agent", "--claim", "Looks fine")
    assert p.returncode == 0
    doc = json.loads(p.stdout)
    assert doc["verdict"] == "needs_evidence"
    assert doc["score"] < 80


def test_stdio_mcp_introspection_and_catalog():
    import os
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")
    reqs = "\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "arc_standard_library", "arguments": {}}}),
    ]) + "\n"
    p = subprocess.run(
        [sys.executable, "-m", "arc_examiner.cli", "mcp"],
        cwd=str(ROOT),
        env=env,
        input=reqs,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert p.returncode == 0
    lines = [json.loads(x) for x in p.stdout.strip().splitlines() if x.strip()]
    assert len(lines) == 3
    assert lines[0]["result"]["serverInfo"]["name"] == "arc-examiner"
    assert len(lines[1]["result"]["tools"]) == 5
    lib_payload = json.loads(lines[2]["result"]["content"][0]["text"])
    assert lib_payload["total_matching"] == 42
