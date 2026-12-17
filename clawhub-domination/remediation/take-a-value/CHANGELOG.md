# Correction record — take-a-value
- Priority: P1 · Prior version: 0.1.8 · Corrected version: 0.1.9 (staged, not published; Seat 1 publishes)
- Audit: 2026-12-17T02:53Z trust audit, scan suspicious, Skillspector {'status': 'clean', 'score': 9, 'severity': 'LOW', 'recommendation': 'SAFE', 'issueCount': 1}, 280 downloads / 2 installs (retrieval events, never users)
- Original defect: Remote lookup conflicted with offline expectation; missing referenced paths.
- Correction: verdict ceiling DECLARED_ONLY; fail-closed INSUFFICIENT_EVIDENCE/DECLARED_ONLY on missing evidence; required evidence network_opt_in, payload_disclosed; transparency 7 disclosures; promo/unpinned commands removed; no fault/sign/spend/send/delete action by the screen.
- Behavior test: `python3 test_behavior.py` — no-evidence, partial-evidence (each required item removed), complete-evidence, and SKILL.md content assertions.
- Promotion: SUSPENDED until republished corrected version re-scans clean and test output is attached. Clean rescan alone is not the claim; executable evidence accompanies it.
- Remaining limitations: static/config screening cannot observe runtime enforcement; scanner verdicts are judgments, not ground truth.
