#!/usr/bin/env node
import { createHash, randomUUID } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const value = (flag) => {
  const i = argv.indexOf(flag);
  return i >= 0 ? argv[i + 1] : undefined;
};
const required = {
  instance_id: value('--instance-id') || process.env.BASELINE_INSTANCE_ID,
  role: value('--role') || process.env.BASELINE_ROLE,
  source_context: value('--source-context') || process.env.BASELINE_SOURCE_CONTEXT,
};
for (const [key, item] of Object.entries(required)) {
  if (!item || !item.trim()) throw new Error(`HYDRATION_REJECTED: missing ${key}`);
}

const git = (...args) => execFileSync('git', args, { cwd: root, encoding: 'utf8' }).trim();
const commit = git('rev-parse', 'HEAD');
const branch = git('rev-parse', '--abbrev-ref', 'HEAD');
const canonical = [
  'AGENTS.md',
  '.council/duty-policy.json',
  'protocols/COUNCIL_ENTRY_EXIT.md',
  'schemas/council-duty.schema.json',
];

const changedCanonical = git('status', '--porcelain', '--', ...canonical);
if (changedCanonical) {
  throw new Error(`HYDRATION_REJECTED: uncommitted governance mutation\n${changedCanonical}`);
}

const sha256 = (data) => createHash('sha256').update(data).digest('hex');
const hashes = Object.fromEntries(canonical.map((path) => [path, sha256(readFileSync(join(root, path)))]));
const created_at = new Date().toISOString();
const day = created_at.slice(0, 10);
const receiptDir = join(root, 'evidence', 'hydration', day);
mkdirSync(receiptDir, { recursive: true });

let prior_receipt_hash = 'genesis';
const files = readdirSync(receiptDir).filter((name) => name.endsWith('.json')).sort();
if (files.length) {
  const previous = JSON.parse(readFileSync(join(receiptDir, files.at(-1)), 'utf8'));
  prior_receipt_hash = previous.receipt_hash;
}

const payload = {
  schema_version: '1.0.0',
  receipt_id: randomUUID(),
  status: 'ENTRY_READY',
  created_at,
  repository: 'proclean808/Baseline',
  commit,
  branch,
  instance_id: required.instance_id,
  role: required.role,
  source_context: required.source_context,
  retained_state_assumption: 'undeclared prior state is inadmissible',
  canonical_sha256: hashes,
  prior_receipt_hash,
};
const receipt_hash = sha256(JSON.stringify(payload));
const receipt = { ...payload, receipt_hash };
const safe = required.instance_id.replace(/[^A-Za-z0-9_.-]/g, '_');
const name = `${created_at.replace(/[:.]/g, '-')}_${safe}.json`;
const target = join(receiptDir, name);
const temporary = `${target}.tmp`;
writeFileSync(temporary, `${JSON.stringify(receipt, null, 2)}\n`, { flag: 'wx' });
renameSync(temporary, target);
process.stdout.write(`${JSON.stringify({ ...receipt, receipt_path: target }, null, 2)}\n`);
