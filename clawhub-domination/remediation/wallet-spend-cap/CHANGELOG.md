# Correction record — wallet-spend-cap
- Priority: P0 · Prior version: 0.2.0 · Corrected version: 0.2.1 (staged, not published; Seat 1 publishes)
- Audit: 2026-12-17T02:53Z trust audit, scan suspicious, Skillspector {'status': 'suspicious', 'score': 64, 'severity': 'HIGH', 'recommendation': 'DO_NOT_INSTALL', 'issueCount': 3}, 89 downloads / 1 installs (retrieval events, never users)
- Original defect: Issued authorization from static checks without verifying transaction safeguards.
- Correction: verdict ceiling INSUFFICIENT_EVIDENCE; fail-closed INSUFFICIENT_EVIDENCE/DECLARED_ONLY on missing evidence; required evidence recipient_checked, simulation_done, revocation_proven; transparency 7 disclosures; promo/unpinned commands removed; no fault/sign/spend/send/delete action by the screen.
- Behavior test: `python3 test_behavior.py` — no-evidence, partial-evidence (each required item removed), complete-evidence, and SKILL.md content assertions.
- Promotion: SUSPENDED until republished corrected version re-scans clean and test output is attached. Clean rescan alone is not the claim; executable evidence accompanies it.
- Remaining limitations: static/config screening cannot observe runtime enforcement; scanner verdicts are judgments, not ground truth.
