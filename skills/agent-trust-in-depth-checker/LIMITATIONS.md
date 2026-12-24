# Limitations — Agent Trust-in-Depth Checker

- Ceiling SCREENED. Advisory screen over a trace you hand it; it does not
  enforce, block, authorize, or certify anything. Enforcement must live
  outside the agent (gateway, sandbox, policy engine).
- It checks declared scope/identity/bounds/evidence for internal consistency.
  It cannot prove the declarations are true, the identity credential is
  genuine, or the evidence digest binds to a real-world event. That is
  examination work, not screening.
- Order constraints are only screened when declared. Undeclared sequence
  risk returns UNKNOWN, never PASS.
- Risk tiers R0-R4 are ARC's proposed classification, not an AWS or industry
  standard. Amounts are summed as given; currency and rounding are the
  caller's responsibility.
- Not affiliated with or endorsed by AWS, Amazon Bedrock, or Strands.
  No AWS service is called; the checker is offline and read-only.
- Formative Phase 0; non-financial, non-legal advisory. Payment buys
  scrutiny, never a verdict.
