#!/usr/bin/env python3
"""Offline demo for synthetic-data-quality-checker: screens a synthetic sample, no network/account."""
SAMPLE = {"subject": "synthetic data quality checker", "evidence": ["record-a", "record-b"], "approved": True}
def screen(s):
    findings = []
    if not s.get("evidence"): findings.append("no evidence supplied")
    if not s.get("approved"): findings.append("approval evidence missing")
    return "SCREENED" if not findings else "REVIEW", findings
if __name__ == "__main__":
    verdict, findings = screen(SAMPLE)
    print(f"synthetic-data-quality-checker: verdict={verdict} findings={findings} ceiling=SCREENED")
    assert verdict == "SCREENED"
