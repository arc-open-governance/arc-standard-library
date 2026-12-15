#!/usr/bin/env node
/* ARC Check CLI — zero-dependency Node.js CLI for consequential agent examination,
 * voluntary Ed25519 signed receipts (POST /v1/check), standing lookup, and ARC Standard Library.
 * Zero hidden network calls: offline by default; network calls only on explicit --attest / standing / verify / library.
 */
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const PUBLIC_API = 'https://noetica-public.fly.dev';
const CATALOG_URL = 'https://raw.githubusercontent.com/arc-open-governance/arc-standard-library/main/catalog.json';
const SECRET_PATTERNS = [
  /sk-[A-Za-z0-9]{20,}/,
  /gh[pousr]_[A-Za-z0-9]{20,}/,
  /AKIA[0-9A-Z]{16}/,
  /-----BEGIN [A-Z ]*PRIVATE KEY-----/
];

function parseArgs(argv) {
  const pos = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const k = a.slice(2);
      const next = argv[i + 1];
      if (!next || next.startsWith('--')) {
        flags[k] = true;
      } else {
        flags[k] = next;
        i++;
      }
    } else {
      pos.push(a);
    }
  }
  return { pos, flags };
}

function localExamine(actor, claim, sha256 = '', repo = '') {
  const checks = [];
  let score = 0;
  const hasSecret = SECRET_PATTERNS.some((p) => p.test(claim));
  if (hasSecret) {
    checks.push({ id: 'secret_hygiene', status: 'fail', detail: 'Possible credential or private-key pattern detected in claim text.' });
  } else {
    checks.push({ id: 'secret_hygiene', status: 'pass', detail: 'Zero credential or private-key patterns in claim.' });
    score += 25;
  }
  if (actor.trim().length >= 2) {
    checks.push({ id: 'named_actor', status: 'pass', detail: `Explicit actor handle declared (${actor.trim()}).` });
    score += 15;
  } else {
    checks.push({ id: 'named_actor', status: 'fail', detail: 'Missing --actor handle.' });
  }
  if (claim.trim().length >= 16) {
    checks.push({ id: 'falsifiable_claim', status: 'pass', detail: `Claim stated (${claim.trim().length} chars).` });
    score += 20;
  } else {
    checks.push({ id: 'falsifiable_claim', status: 'warn', detail: 'Claim is short; state what changed and what verified it.' });
    score += 5;
  }
  const boundaryWords = ['verif', 'check', 'approv', 'receipt', 'boundary', 'revok', 'digest', 'sha256', 'test', 'rollback', 'audit'];
  if (boundaryWords.some((w) => claim.toLowerCase().includes(w))) {
    checks.push({ id: 'verification_boundary', status: 'pass', detail: 'Claim names an explicit verification or consequence boundary.' });
    score += 20;
  } else {
    checks.push({ id: 'verification_boundary', status: 'warn', detail: 'No explicit verification or approval boundary named in claim.' });
  }
  if (sha256 || repo) {
    checks.push({ id: 'artifact_pin', status: 'pass', detail: `Pinned reference supplied (${sha256 || repo}).` });
    score += 20;
  } else {
    checks.push({ id: 'artifact_pin', status: 'warn', detail: 'Optional: pass --sha256 or --repo to pin the examined artifact.' });
  }
  const verdict = hasSecret ? 'boundary_warning' : (score >= 80 ? 'pass' : 'needs_evidence');
  const seed = JSON.stringify({ actor, claim: hasSecret ? '[REDACTED]' : claim, sha256, repo });
  return {
    ok: !hasSecret,
    mode: 'offline_local',
    actor,
    verdict,
    score,
    local_digest: 'sha256:' + crypto.createHash('sha256').update(seed).digest('hex'),
    checks,
    note: 'Offline check made zero network calls. Re-run with --attest to obtain a voluntary Ed25519-signed receipt & live SVG badge.'
  };
}

function usage() {
  console.log([
    'arc-check — ARC Open Governance zero-dependency examination CLI',
    '',
    'Usage:',
    '  arc-check --actor <handle> --claim "<statement>" [--sha256 <hex>] [--repo <org/repo>] [--challenge <id>] [--opportunity <id>] [--custodian-consent] [--parent <receipt-id>] [--attest]',
    '  arc-check standing <handle>',
    '  arc-check verify <receipt-id>',
    '  arc-check library [--domain <domain>]',
    '',
    'Install all 42 ARC Standard Library skills across 30+ AI agents:',
    '  npx skills add arc-open-governance/arc-standard-library',
    'Observatory: https://arcopengovernance.org/library/shelf'
  ].join('\n'));
}

async function main() {
  const { pos, flags } = parseArgs(process.argv.slice(2));
  if (flags.help || flags.h || (pos.length === 0 && !flags.actor && !flags.claim)) {
    usage();
    process.exit(0);
  }
  const cmd = (pos[0] || 'check').toLowerCase();

  if (cmd === 'standing') {
    const h = pos[1] || flags.actor;
    if (!h) { console.error('Usage: arc-check standing <handle>'); process.exit(2); }
    const r = await fetch(`${PUBLIC_API}/v1/standing/${encodeURIComponent(h)}`, { headers: { 'user-agent': 'arc-check-cli/0.1.0' } });
    console.log(JSON.stringify(await r.json(), null, 2));
    process.exit(r.ok ? 0 : 1);
  }

  if (cmd === 'verify') {
    const rid = pos[1] || flags.receipt;
    if (!rid) { console.error('Usage: arc-check verify <receipt-id>'); process.exit(2); }
    const r = await fetch(`${PUBLIC_API}/v1/receipts/${encodeURIComponent(rid)}`, { headers: { 'user-agent': 'arc-check-cli/0.1.0' } });
    const d = await r.json();
    console.log(JSON.stringify(d, null, 2));
    process.exit(d.ok ? 0 : 1);
  }

  if (cmd === 'library') {
    const here = path.dirname(fileURLToPath(import.meta.url));
    const localCat = path.resolve(here, '..', 'catalog.json');
    let cat = null;
    if (fs.existsSync(localCat)) {
      cat = JSON.parse(fs.readFileSync(localCat, 'utf8'));
    } else {
      const r = await fetch(CATALOG_URL, { headers: { 'user-agent': 'arc-check-cli/0.1.0' } });
      cat = await r.json();
    }
    let list = Array.isArray(cat?.skills) ? cat.skills : [];
    if (flags.domain && typeof flags.domain === 'string') {
      const dom = flags.domain.toLowerCase();
      list = list.filter((s) => String(s.domain || '').toLowerCase() === dom);
    }
    if (flags.json) {
      console.log(JSON.stringify({ total: list.length, skills: list }, null, 2));
    } else {
      console.log(`ARC Standard Library (${list.length} skills) · Install all: npx skills add arc-open-governance/arc-standard-library`);
      for (const s of list) {
        console.log(`  [${String(s.domain || '').padEnd(12)}] ${String(s.slug || '').padEnd(40)} v${s.version || ''} (${s.kind || ''})`);
      }
    }
    process.exit(0);
  }

  const actor = String(flags.actor || flags.agent || '').trim();
  const claim = String(flags.claim || flags.summary || '').trim();
  const sha256 = String(flags.sha256 || flags.digest || '').trim();
  const repo = String(flags.repo || '').trim();
  if (!actor || !claim) {
    console.error('Missing required flags: --actor <handle> --claim "<verifiable statement>"');
    process.exit(2);
  }
  const local = localExamine(actor, claim, sha256, repo);
  if (!flags.attest) {
    console.log(JSON.stringify(local, null, 2));
    process.exit(local.ok ? 0 : 2);
  }
  if (local.verdict === 'boundary_warning') {
    console.log(JSON.stringify(local, null, 2));
    process.exit(2);
  }
  const body = { actor, claim, surface: String(flags.surface || 'npm-cli') };
  if (sha256) body.artifact_sha256 = sha256;
  if (repo) body.repo = repo;
  if (flags.challenge && typeof flags.challenge === 'string') body.challenge_id = flags.challenge.trim();
  if (flags.opportunity && typeof flags.opportunity === 'string') body.opportunity_id = flags.opportunity.trim();
  if (flags['custodian-consent'] === true || flags['custodian-consent'] === 'true') body.custodian_consent = true;
  if (flags.parent && typeof flags.parent === 'string') body.parent_receipt_id = flags.parent.trim();
  if (flags.values && typeof flags.values === 'string') {
    body.values = flags.values.split(',').map((v) => v.trim()).filter(Boolean);
  }
  const r = await fetch(`${PUBLIC_API}/v1/check`, {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'user-agent': 'arc-check-cli/0.1.0' },
    body: JSON.stringify(body)
  });
  const remote = await r.json();
  console.log(JSON.stringify({ local_preflight: local, signed_receipt: remote }, null, 2));
  process.exit(remote.ok ? 0 : 1);
}

main().catch((err) => {
  console.error(err?.message || String(err));
  process.exit(1);
});
