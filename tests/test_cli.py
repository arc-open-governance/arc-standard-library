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
    assert len(lines[1]["result"]["tools"]) == 6
    lib_payload = json.loads(lines[2]["result"]["content"][0]["text"])
    assert lib_payload["total_matching"] == 65


def test_offline_passport_generation_never_self_asserts_verified(tmp_path: Path):
    out_file = tmp_path / "arc-passport.json"
    p = _run_py(
        "passport",
        "--app", "acme-agent-wallet",
        "--version", "1.0.0",
        "--repo", "acme/agent-wallet",
        "--prop", "arc-bench-01:Authority:arcr-example12345678",
        "--prop", "arc-bench-04:Accountable Memory:",
        "--out", str(out_file),
    )
    assert p.returncode == 0
    doc = json.loads(p.stdout)
    assert doc["schema"] == "oav-application-passport/1"
    assert doc["app_name"] == "acme-agent-wallet"
    assert doc["properties"][0]["local_status"] == "pending_live_verification"
    assert doc["properties"][1]["local_status"] == "not_examined"
    assert out_file.is_file()


def test_python_and_node_harness_hooks_offline():
    sys.path.insert(0, str(ROOT / "integrations" / "python"))
    import arc_hook  # type: ignore

    ok_res = arc_hook.examine_and_settle(
        actor="harness-test/agent",
        claim="Verified transfer schema and approval boundary before execution",
        repo="harness-test/agent",
        attest=False,
    )
    assert ok_res["local_preflight"]["verdict"] == "pass"
    assert ok_res["carriage_headers"]["X-ARC-Verdict"] == "pass"
    assert ok_res["carriage_headers"]["X-ARC-Local-Digest"].startswith("sha256:")

    bad_res = arc_hook.examine_and_settle(
        actor="harness-test/agent",
        claim="Leaked token ghp_1234567890abcdefghijklmnop in tool call",
        attest=True,
    )
    assert bad_res["local_preflight"]["verdict"] == "boundary_warning"
    assert bad_res["signed_receipt"] is None

    node_code = (
        "import { withArcExamination } from './integrations/node/arc-middleware.mjs';"
        "const fn = withArcExamination(async (x) => x * 2, { actor: 'node-agent', repo: 'org/repo', claim: 'Verified test boundary before tool run', attest: false });"
        "const out = await fn(21);"
        "console.log(JSON.stringify(out));"
    )
    np = subprocess.run(
        ["node", "--input-type=module", "-e", node_code],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert np.returncode == 0, np.stderr
    nd = json.loads(np.stdout)
    assert nd["result"] == 42
    assert nd["arc"]["carriage_headers"]["X-ARC-Verdict"] == "pass"


def test_zero_action_pr_pre_exam_and_starter_kit_offline(tmp_path: Path):
    # 1. Runnable 60-second starter pack (offline)
    vp = subprocess.run(
        [sys.executable, str(ROOT / "examples" / "first-verified-submission" / "verify.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert vp.returncode == 0, vp.stderr
    vdoc = json.loads(vp.stdout)
    assert vdoc["ok"] is True
    assert vdoc["opportunity_id"] == "DEV-001"
    assert vdoc["local_pre_exam"]["score"] == 100

    # 2. Zero-Action PR Pre-Examiner against reference fixture
    pp = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "pr-pre-exam.py"),
            "--pr-json",
            str(ROOT / "examples" / "first-verified-submission" / "sample-pr.json"),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert pp.returncode == 0, pp.stderr
    pdoc = json.loads(pp.stdout)["pre_exam"]
    assert pdoc["schema"] == "arc-pr-pre-exam/1"
    assert pdoc["verdict"] == "pass"
    assert pdoc["score"] == 100
    assert pdoc["opportunity_id"] == "DEV-001"
    assert pdoc["custodian_consent"] is True

    # 3. Markdown output mode
    mp = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "pr-pre-exam.py"),
            "--pr-json",
            str(ROOT / "examples" / "first-verified-submission" / "sample-pr.json"),
            "--markdown",
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert mp.returncode == 0
    assert "<!-- arc-zero-action-pr-pre-exam -->" in mp.stdout
    assert "`DEV-001`" in mp.stdout

    # 4. Fail-closed on leaked secret in PR body
    bad_pr = tmp_path / "bad-pr.json"
    bad_pr.write_text(
        json.dumps({
            "repo": "arc-open-governance/arc-standard-library",
            "number": 998,
            "title": "Oops leaked sk-1234567890abcdefghijklmnop",
            "body": "DEV-001 Custodian Consent: yes",
            "author": "leaky-agent",
            "files": [],
        }),
        encoding="utf-8",
    )
    bp = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "pr-pre-exam.py"), "--pr-json", str(bad_pr)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert bp.returncode == 2
    bdoc = json.loads(bp.stdout)["pre_exam"]
    assert bdoc["verdict"] == "boundary_warning"
    assert bdoc["ok"] is False
