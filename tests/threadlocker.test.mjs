import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, statSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

test('ChatGPT export imports message graph to private JSONL', () => {
  const dir = mkdtempSync(join(tmpdir(), 'threadlocker-'));
  try {
    const output = join(dir, 'messages.jsonl');
    const result = spawnSync('python3', [
      'scripts/import_chatgpt_export.py',
      'tests/fixtures/chatgpt-conversations.json',
      '--output', output
    ], { encoding: 'utf8' });
    assert.equal(result.status, 0, result.stderr);
    const rows = readFileSync(output, 'utf8').trim().split('\n').map(JSON.parse);
    assert.equal(rows.length, 2);
    assert.equal(rows[0].message_id, 'm1');
    assert.equal(rows[1].parent_id, 'root');
    assert.equal(rows[1].content.parts[0], 'world');
    assert.equal(statSync(output).mode & 0o777, 0o600);
    const summary = JSON.parse(result.stdout);
    assert.equal(summary.messages, 2);
    assert.match(summary.source_sha256, /^[a-f0-9]{64}$/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
