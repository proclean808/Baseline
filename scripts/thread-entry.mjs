#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

function fail(message) {
  throw new Error(message);
}

export function parseArgs(argv) {
  const result = { sources: [], tools: [] };
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i];
    if (!key.startsWith('--')) fail(`unexpected argument ${key}`);
    const value = argv[++i];
    if (!value || value.startsWith('--')) fail(`missing value for ${key}`);
    const name = key.slice(2);
    if (name === 'source' || name === 'tool') result[name === 'source' ? 'sources' : 'tools'].push(value);
    else if (['opened-at', 'repo-commit', 'session-id', 'actor', 'role', 'runtime', 'timezone'].includes(name)) {
      if (result[name] !== undefined) fail(`duplicate ${key}`);
      result[name] = value;
    } else fail(`unknown option ${key}`);
  }
  for (const name of ['opened-at', 'repo-commit', 'session-id', 'actor', 'role', 'runtime']) {
    if (!result[name]) fail(`--${name} is required`);
  }
  const opened = new Date(result['opened-at']);
  if (!Number.isFinite(opened.getTime()) || !/(Z|[+-]\d\d:\d\d)$/.test(result['opened-at'])) {
    fail('--opened-at must be an ISO-8601 timestamp with an explicit timezone offset');
  }
  if (!/^[0-9a-f]{40}$/i.test(result['repo-commit'])) fail('--repo-commit must be the 40-character current Git HEAD SHA');
  result.openedAt = opened.toISOString();
  result.timezone ??= 'America/Los_Angeles';
  return result;
}

function readCheckoutHead(root) {
  const gitEntry = path.join(root, '.git');
  if (!fs.existsSync(gitEntry)) fail('checkout .git metadata is unavailable');
  let gitDir = gitEntry;
  if (fs.statSync(gitEntry).isFile()) {
    const pointer = fs.readFileSync(gitEntry, 'utf8').trim().match(/^gitdir:\s*(.+)$/);
    if (!pointer) fail('checkout .git pointer is invalid');
    gitDir = path.resolve(root, pointer[1]);
  }
  const headText = fs.readFileSync(path.join(gitDir, 'HEAD'), 'utf8').trim();
  if (/^[0-9a-f]{40}$/i.test(headText)) return headText;
  const ref = headText.match(/^ref:\s*(refs\/(?:heads|remotes|tags)\/[A-Za-z0-9._/-]+)$/);
  if (!ref || ref[1].split('/').includes('..')) fail('checkout HEAD ref is invalid');
  const refFile = path.join(gitDir, ...ref[1].split('/'));
  if (fs.existsSync(refFile)) return fs.readFileSync(refFile, 'utf8').trim();
  const packed = path.join(gitDir, 'packed-refs');
  if (fs.existsSync(packed)) {
    const line = fs.readFileSync(packed, 'utf8').split(/\r?\n/).find((item) => item.endsWith(` ${ref[1]}`));
    if (line) return line.split(' ', 1)[0];
  }
  fail(`checkout HEAD target unavailable: ${ref[1]}`);
}

export function writeEntry(args, root = process.cwd(), recordedAt = new Date().toISOString()) {
  root = path.resolve(root);
  const checkoutHead = readCheckoutHead(root);
  if (!/^[0-9a-f]{40}$/i.test(checkoutHead)) fail('checkout HEAD is malformed');
  if (checkoutHead.toLowerCase() !== args['repo-commit'].toLowerCase()) fail('supplied repo commit does not match checkout HEAD');
  const baselineSources = [
    'README.md',
    'AGENTS.md',
    '.council/duty-policy.json',
    'protocols/COUNCIL_ENTRY_EXIT.md',
    'evidence/ledger/README.md'
  ];
  const sources = [...new Set([...baselineSources, ...args.sources])].sort();
  const hashes = [];
  for (const relative of sources) {
    const absolute = path.resolve(root, relative);
    if (absolute !== root && !absolute.startsWith(`${root}${path.sep}`)) fail(`source escapes repository: ${relative}`);
    if (!fs.existsSync(absolute) || !fs.statSync(absolute).isFile()) fail(`required source unavailable: ${relative}`);
    const bytes = fs.readFileSync(absolute);
    hashes.push({ path: relative, sha256: crypto.createHash('sha256').update(bytes).digest('hex') });
  }

  const date = recordedAt.slice(0, 10);
  const [year, month] = date.split('-');
  const eventId = `evt-baseline-entry-${recordedAt.replace(/[-:.TZ]/g, '')}-${crypto.randomUUID().slice(0, 8)}`;
  const digestInput = JSON.stringify({ repo_commit_sha: args['repo-commit'], sources: hashes });
  const event = {
    event_id: eventId,
    timestamp_utc: recordedAt,
    thread_opened_at: args.openedAt,
    thread_timezone: args.timezone,
    actor: args.actor,
    actor_type: 'assistant',
    council_member: args.role,
    session_id: args['session-id'],
    phase: 'ENTRY',
    action: 'Record thread opening and Baseline hydration inputs',
    target: 'proclean808/Baseline',
    authority: 'Entry receipt only; task grants and mutation authorization are recorded separately.',
    inputs_digest: `sha256:${crypto.createHash('sha256').update(digestInput).digest('hex')}`,
    result: 'PASS',
    evidence: hashes.map(({ path: filePath, sha256 }) => `${filePath} sha256:${sha256}`),
    repo_commit_sha: args['repo-commit'],
    predecessor_event_id: null,
    notes: `runtime=${args.runtime}; tools=${args.tools.join(',') || 'none declared'}; timestamp is the supplied original thread opening time; source hashes bind the repository inputs.`
  };

  const ledger = path.join(root, 'evidence', 'ledger', 'events', year, month);
  fs.mkdirSync(ledger, { recursive: true });
  const ledgerPath = path.join(ledger, `${date}.jsonl`);
  fs.appendFileSync(ledgerPath, `${JSON.stringify(event)}\n`, { flag: 'a', mode: 0o600 });
  return { status: 'PASS', event_id: eventId, thread_opened_at: args.openedAt, repo_commit_sha: args['repo-commit'], sources: hashes.length, receipt: path.relative(root, ledgerPath) };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    console.log(JSON.stringify(writeEntry(parseArgs(process.argv.slice(2))), null, 2));
  } catch (error) {
    console.error(`THREAD_ENTRY_BLOCKED: ${error.message}`);
    process.exitCode = 2;
  }
}
