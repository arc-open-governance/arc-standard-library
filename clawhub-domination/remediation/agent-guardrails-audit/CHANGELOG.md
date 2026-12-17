# Correction record — agent-guardrails-audit
- Priority: P0 · Prior version: 0.1.0 · Corrected version: 0.1.1 (staged, not published; Seat 1 publishes)
- Audit: 2026-12-17T02:53Z trust audit, scan suspicious, Skillspector {'status': 'suspicious', 'score': 52, 'severity': 'HIGH', 'recommendation': 'DO_NOT_INSTALL', 'issueCount': 6}, 57 downloads / 0 installs (retrieval events, never users)
- Original defect: Successful security verdict from configuration claims without checking enforcement; promo/unpinned installs.
- Correction: verdict ceiling DECLARED_ONLY; fail-closed INSUFFICIENT_EVIDENCE/DECLARED_ONLY on missing evidence; required evidence enforcement_tested, receipt_recomputed; transparency 7 disclosures; promo/unpinned commands removed; no fault/sign/spend/send/delete action by the screen.
- Behavior test: `python3 test_behavior.py` — no-evidence, partial-evidence (each required item removed), complete-evidence, and SKILL.md content assertions.
- Promotion: SUSPENDED until republished corrected version re-scans clean and test output is attached. Clean rescan alone is not the claim; executable evidence accompanies it.
- Remaining limitations: static/config screening cannot observe runtime enforcement; scanner verdicts are judgments, not ground truth.
