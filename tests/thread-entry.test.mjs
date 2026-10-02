import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { parseArgs, writeEntry } from '../scripts/thread-entry.mjs';

const fixtureSha = '92eb9d177c3b62faabd6ba0660bc643fbb61e038';
const fixtureArgs = [
  '--opened-at', '2026-10-02T09:33:34-07:00', '--repo-commit', fixtureSha,
  '--session-id', 'fixture-1', '--actor', 'Codex', '--role', 'assistant',
  '--runtime', 'test', '--tool', 'git', '--source', 'knowledge/task.md'
];

test('entry receipt binds opening time, HEAD, and SHA-256 source digests', (t) => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'baseline-entry-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const files = [
    'README.md', 'AGENTS.md', '.council/duty-policy.json',
    'protocols/COUNCIL_ENTRY_EXIT.md', 'evidence/ledger/README.md',
    'knowledge/task.md'
  ];
  for (const file of files) {
    const target = path.join(root, file);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, `fixture ${file}\n`);
  }
  const headFile = path.join(root, '.git', 'refs', 'heads', 'main');
  fs.mkdirSync(path.dirname(headFile), { recursive: true });
  fs.writeFileSync(path.join(root, '.git', 'HEAD'), 'ref: refs/heads/main\n');
  fs.writeFileSync(headFile, `${fixtureSha}\n`);
  const result = writeEntry(parseArgs(fixtureArgs), root, '2026-10-02T16:34:31.000Z');
  assert.equal(result.thread_opened_at, '2026-10-02T16:33:34.000Z');
  assert.equal(result.repo_commit_sha, fixtureSha);
  const eventPath = path.join(root, result.receipt);
  const event = JSON.parse(fs.readFileSync(eventPath, 'utf8').trim());
  assert.equal(event.phase, 'ENTRY');
  assert.equal(event.result, 'PASS');
  assert.equal(event.repo_commit_sha, fixtureSha);
  const taskDigest = crypto.createHash('sha256').update('fixture knowledge/task.md\n').digest('hex');
  assert.ok(event.evidence.includes(`knowledge/task.md sha256:${taskDigest}`));
  assert.equal(event.thread_timezone, 'America/Los_Angeles');
});

test('entry blocks if opening time, repo HEAD, or required sources are missing', (t) => {
  assert.throws(() => parseArgs(['--repo-commit', fixtureSha, '--session-id', 'x', '--actor', 'Codex', '--role', 'assistant', '--runtime', 'test']), /--opened-at is required/);
  assert.throws(() => parseArgs(fixtureArgs.map((x, i) => i === 3 ? 'bad-sha' : x)), /40-character current Git HEAD SHA/);
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'baseline-entry-missing-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const headFile = path.join(root, '.git', 'refs', 'heads', 'main');
  fs.mkdirSync(path.dirname(headFile), { recursive: true });
  fs.writeFileSync(path.join(root, '.git', 'HEAD'), 'ref: refs/heads/main\n');
  fs.writeFileSync(headFile, `${fixtureSha}\n`);
  assert.throws(() => writeEntry(parseArgs(fixtureArgs), root), /required source unavailable:/);
  const otherHeadArgs = fixtureArgs.map((value, index) => index === 3 ? '1111111111111111111111111111111111111111' : value);
  assert.throws(() => writeEntry(parseArgs(otherHeadArgs), root, '2026-10-02T16:34:31.000Z'), /supplied repo commit does not match checkout HEAD/);
});
