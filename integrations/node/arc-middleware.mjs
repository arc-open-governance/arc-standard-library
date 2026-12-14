/**
 * Zero-dependency ESM Agent Wrapper & HTTP Carriage Middleware for ARC Open Governance.
 * Works with Claude Agent SDK, OpenClaw, Express, Hono, Cloudflare Workers, and Node 18+.
 * Offline by default; set { attest: true } for Ed25519-signed receipts & X-ARC-* carriage headers.
 */
import crypto from 'node:crypto';

const PUBLIC_API = 'https://noetica-public.fly.dev';
const SECRET_PATTERNS = [
  /sk-[A-Za-z0-9]{20,}/,
  /gh[pousr]_[A-Za-z0-9]{20,}/,
  /AKIA[0-9A-Z]{16}/,
  /-----BEGIN [A-Z ]*PRIVATE KEY-----/,
];

export function localPreflight({ actor, claim, sha256 = '', repo = '' }) {
  const hasSecret = SECRET_PATTERNS.some((p) => p.test(claim));
  let score = hasSecret ? 0 : 25;
  if (String(actor || '').trim().length >= 2) score += 15;
  score += String(claim || '').trim().length >= 16 ? 20 : 5;
  const boundaryWords = ['verif', 'check', 'approv', 'receipt', 'boundary', 'revok', 'digest', 'sha256', 'test', 'rollback', 'audit'];
  if (boundaryWords.some((w) => String(claim || '').toLowerCase().includes(w))) score += 20;
  if (sha256 || repo) score += 20;
  const verdict = hasSecret ? 'boundary_warning' : (score >= 80 ? 'pass' : 'needs_evidence');
  const seed = JSON.stringify({ actor, claim: hasSecret ? '[REDACTED]' : claim, sha256, repo });
  return {
    ok: !hasSecret,
    verdict,
    score,
    local_digest: 'sha256:' + crypto.createHash('sha256').update(seed).digest('hex'),
  };
}

export function buildCarriageHeaders(preflight, signed = null) {
  const headers = {
    'X-ARC-Verdict': String((signed && signed.verdict) || preflight.verdict || 'unknown'),
    'X-ARC-Local-Digest': String(preflight.local_digest || ''),
  };
  if (signed && signed.receipt_id) {
    headers['X-ARC-Receipt'] = String(signed.receipt_id);
    headers['X-ARC-Verify-URL'] = String(signed.verify_url || '');
    headers['X-ARC-Badge-URL'] = String(signed.badge_url || '');
    if (signed.chain_url) headers['X-ARC-Chain-URL'] = String(signed.chain_url);
  }
  return headers;
}

export async function examineAndSettle({
  actor,
  claim,
  framework = 'node-agent',
  repo = '',
  sha256 = '',
  challengeId = '',
  parentReceiptId = '',
  attest = false,
}) {
  const pre = localPreflight({ actor, claim, sha256, repo });
  if (!attest || pre.verdict === 'boundary_warning') {
    return { local_preflight: pre, signed_receipt: null, carriage_headers: buildCarriageHeaders(pre, null) };
  }
  const payload = { actor, claim, surface: 'node-hook', framework };
  if (repo) payload.repo = repo;
  if (sha256) payload.artifact_sha256 = sha256;
  if (challengeId) payload.challenge_id = challengeId;
  if (parentReceiptId) payload.parent_receipt_id = parentReceiptId;

  const res = await fetch(`${PUBLIC_API}/v1/check`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'User-Agent': `arc-node-hook/0.1 (${framework})` },
    body: JSON.stringify(payload),
  });
  const signed = await res.json();
  return { local_preflight: pre, signed_receipt: signed, carriage_headers: buildCarriageHeaders(pre, signed) };
}

/**
 * Wrap any async tool or agent execution handler so consequential actions fail closed on secret leaks
 * and return { result, arc } with ready-to-attach X-ARC-* carriage headers.
 */
export function withArcExamination(handler, opts) {
  return async (...args) => {
    const claim = typeof opts.claim === 'function' ? opts.claim(...args) : opts.claim;
    const arc = await examineAndSettle({ ...opts, claim });
    if (arc.local_preflight.verdict === 'boundary_warning') {
      const err = new Error('ARC boundary_warning: secret or unsafe pattern blocked before execution');
      err.arc = arc;
      throw err;
    }
    const result = await handler(...args);
    return { result, arc };
  };
}
