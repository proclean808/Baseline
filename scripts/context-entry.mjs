#!/usr/bin/env node
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const required = ['AGENTS.md', 'docs/CONTEXT.md', 'protocols/COUNCIL_ENTRY_EXIT.md'];
const missing = required.filter((path) => !existsSync(resolve(root, path)));
if (missing.length) {
  console.error(`BASELINE_ENTRY_BLOCKED missing ${missing.join(', ')}`);
  process.exit(1);
}

console.log(`BASELINE_ENTRY ${new Date().toISOString()}`);
for (const path of required) {
  console.log(`\n=== ${path} ===\n${readFileSync(resolve(root, path), 'utf8')}`);
}
const git = spawnSync('git', ['status', '--short', '--branch'], { cwd: root, encoding: 'utf8' });
if (git.status === 0) console.log(`\n=== git status ===\n${git.stdout}`);
else console.log('\n=== git status ===\nUnavailable; verify checkout and branch before editing.');
console.log('ENTRY_READY: check dated claims against live sources before use; no authority or account history is conferred by this briefing.');
