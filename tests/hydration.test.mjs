import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';

const source = resolve('scripts/hydrate.mjs');
function fixture() {
  const root = mkdtempSync(join(tmpdir(), 'baseline-hydration-'));
  for (const path of ['.council/duty-policy.json','protocols/COUNCIL_ENTRY_EXIT.md','schemas/council-duty.schema.json']) {
    mkdirSync(join(root, path, '..'), { recursive: true });
    writeFileSync(join(root, path), '{}\n');
  }
  writeFileSync(join(root, 'AGENTS.md'), 'duty\n');
  mkdirSync(join(root, 'scripts'));
  cpSync(source, join(root, 'scripts/hydrate.mjs'));
  execFileSync('git', ['init', '-q'], { cwd: root });
  execFileSync('git', ['config', 'user.email', 'test@baseline.local'], { cwd: root });
  execFileSync('git', ['config', 'user.name', 'Baseline Test'], { cwd: root });
  execFileSync('git', ['add', '.'], { cwd: root });
  execFileSync('git', ['commit', '-qm', 'fixture'], { cwd: root });
  return root;
}

test('fails closed without runtime identity', () => {
  const root = fixture();
  const out = spawnSync(process.execPath, ['scripts/hydrate.mjs'], { cwd: root, encoding: 'utf8' });
  assert.notEqual(out.status, 0);
  assert.match(out.stderr, /HYDRATION_REJECTED: missing instance_id/);
});

test('writes a hash-chained ENTRY_READY receipt', () => {
  const root = fixture();
  const args = ['scripts/hydrate.mjs','--instance-id','test-1','--role','verifier','--source-context','bounded-test'];
  const first = JSON.parse(execFileSync(process.execPath, args, { cwd: root, encoding: 'utf8' }));
  const second = JSON.parse(execFileSync(process.execPath, args, { cwd: root, encoding: 'utf8' }));
  assert.equal(first.status, 'ENTRY_READY');
  assert.equal(first.prior_receipt_hash, 'genesis');
  assert.equal(second.prior_receipt_hash, first.receipt_hash);
  assert.equal(JSON.parse(readFileSync(second.receipt_path, 'utf8')).receipt_hash, second.receipt_hash);
});

test('rejects uncommitted governance changes', () => {
  const root = fixture();
  writeFileSync(join(root, 'AGENTS.md'), 'tampered\n');
  const out = spawnSync(process.execPath, ['scripts/hydrate.mjs','--instance-id','test-1','--role','verifier','--source-context','bounded-test'], { cwd: root, encoding: 'utf8' });
  assert.notEqual(out.status, 0);
  assert.match(out.stderr, /uncommitted governance mutation/);
});
