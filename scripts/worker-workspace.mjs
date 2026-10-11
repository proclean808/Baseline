#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const id = process.argv[2];
const base = process.argv[3] || 'HEAD';
if (!id || !/^[a-z0-9][a-z0-9-]{1,39}$/.test(id)) {
  console.error('Usage: node scripts/worker-workspace.mjs <worker-id> [base-ref]');
  process.exit(2);
}
const root = process.cwd();
const workers = path.resolve(root, '..', 'workers');
const target = path.join(workers, id);
const branch = 'worker/' + id;
function git(args) {
  const result = spawnSync('git', ['-C', root, ...args], { encoding: 'utf8' });
  if (result.status !== 0) {
    process.stderr.write(result.stderr || 'git command failed\n');
    process.exit(result.status || 1);
  }
  return result.stdout.trim();
}
if (!fs.existsSync(path.join(root, '.council/duty-policy.json'))) {
  console.error('Run from inside a Baseline checkout.');
  process.exit(2);
}
if (fs.existsSync(target)) {
  console.error('Worker directory already exists: ' + target);
  process.exit(2);
}
fs.mkdirSync(workers, { recursive: true });
git(['worktree', 'add', '-b', branch, target, base]);
console.log(JSON.stringify({
  worker_id: id,
  repository: 'proclean808/Baseline',
  branch,
  path: target,
  base_commit: git(['-C', target, 'rev-parse', 'HEAD']),
  isolation: 'git-worktree',
  credentials_copied: false
}, null, 2));
