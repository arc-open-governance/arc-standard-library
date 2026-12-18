#!/usr/bin/env python3
"""Offline demo for github-actions-security-audit: screens a synthetic sample, no network/account."""
SAMPLE = {"subject": "github actions security audit", "evidence": ["record-a", "record-b"], "approved": True}
def screen(s):
    findings = []
    if not s.get("evidence"): findings.append("no evidence supplied")
    if not s.get("approved"): findings.append("approval evidence missing")
    return "SCREENED" if not findings else "REVIEW", findings
if __name__ == "__main__":
    verdict, findings = screen(SAMPLE)
    print(f"github-actions-security-audit: verdict={verdict} findings={findings} ceiling=SCREENED")
    assert verdict == "SCREENED"
