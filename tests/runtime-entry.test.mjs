import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync, execFileSync } from 'node:child_process';
import { hydrateCore } from '../plugins/baseline-duty/lib/hydrate-core.mjs';

const root = process.cwd();
const declarations = ['--actor=adapter-test', '--runtime=manual-test', '--role=reviewer',
  '--tools=node,git', '--retained=no prior state', '--format=json'];
const adapters = [
  { name: 'Codex payload', file: 'plugins/baseline-duty/hooks/codex-session-start.mjs', args: [] },
  { name: 'Claude payload', file: 'plugins/baseline-duty/hooks/claude-session-start.mjs', args: [] },
  { name: 'manual Council entry', file: 'scripts/context-entry.mjs', args: declarations }
];

function fixture(t) {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'baseline-entry-'));
  t.after(() => fs.rmSync(temp, { recursive: true, force: true }));
  fs.cpSync(root, temp, { recursive: true, filter: (source) =>
    !path.relative(root, source).split(path.sep).some((part) => ['.git', '__pycache__', 'private'].includes(part)) });
  execFileSync('git', ['init', '-q'], { cwd: temp });
  execFileSync('git', ['-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
    'commit', '--allow-empty', '-qm', 'Entry test fixture'], { cwd: temp });
  return temp;
}

function invoke(dir, adapter) {
  const result = spawnSync(process.execPath, [path.join(dir, adapter.file), ...adapter.args],
    { cwd: dir, encoding: 'utf8' });
  assert.equal(result.error, undefined, adapter.name);
  return { process: result, payload: JSON.parse(result.stdout) };
}

test('hydration receipt source declarations stay inside the repository', () => {
  const { receipt } = hydrateCore({ cwd: root, actor: 'source-check' });
  assert.ok(receipt.granted_sources.includes('README.md'));
  assert.deepEqual(new Set(receipt.granted_sources), new Set(receipt.source_files.map((file) => file.path)));
  assert.ok(receipt.granted_sources.every((source) => !source.startsWith('..') && !path.isAbsolute(source)));
});

test('all shared entry adapters include current summary and ledger', (t) => {
  const temp = fixture(t);
  for (const adapter of adapters) {
    const { process: result, payload } = invoke(temp, adapter);
    assert.equal(result.status, 0, adapter.name);
    const brief = payload.brief ?? payload.hookSpecificOutput.additionalContext;
    assert.match(brief, /BASELINE COUNCIL ENTRY: PASS/, adapter.name);
    assert.match(brief, /LATEST SESSION SERVICE SUMMARY: knowledge\/operations\/service-summary-/, adapter.name);
    assert.match(brief, /Latest daily ledger: evidence\/ledger\//, adapter.name);
    if (payload.receipt) assert.equal(payload.receipt.actor_id, 'adapter-test');
  }
});

test('all shared entry adapters block a cold start without a service summary', (t) => {
  const temp = fixture(t);
  const dir = path.join(temp, 'knowledge/operations');
  for (const name of fs.readdirSync(dir)) if (/^service-summary-\d{4}-\d{2}-\d{2}\.md$/.test(name))
    fs.unlinkSync(path.join(dir, name));
  for (const adapter of adapters) {
    const { process: result, payload } = invoke(temp, adapter);
    if (payload.receipt) { assert.equal(payload.ok, false, adapter.name); assert.equal(result.status, 2); }
    else assert.equal(payload.continue, false, adapter.name);
    assert.match(JSON.stringify(payload), /No dated session service summary/, adapter.name);
    assert.doesNotMatch(payload.brief ?? payload.hookSpecificOutput.additionalContext,
      /BASELINE COUNCIL ENTRY: PASS/, adapter.name);
  }
});

test('manual entry blocks undeclared runtime identity and capabilities', () => {
  const { process: result, payload } = invoke(root, { name: 'manual', file: 'scripts/context-entry.mjs', args: ['--format=json'] });
  assert.equal(result.status, 2);
  assert.equal(payload.ok, false);
  assert.equal(payload.receipt, null);
  assert.match(payload.failures.join(';'), /Missing entry declarations/);
});
