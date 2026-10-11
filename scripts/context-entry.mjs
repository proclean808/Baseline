#!/usr/bin/env node
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import { hydrateCore } from '../plugins/baseline-duty/lib/hydrate-core.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = Object.fromEntries(process.argv.slice(2).map((arg) => {
  const split = arg.indexOf('=');
  return [arg.slice(2, split), arg.slice(split + 1)];
}));
const missing = ['actor', 'runtime', 'role', 'tools', 'retained'].filter((key) => !args[key]?.trim());
const result = missing.length
  ? { ok: false, failures: ['Missing entry declarations: ' + missing.join(', ')], receipt: null, brief: '' }
  : hydrateCore({ cwd: root, actor: args.actor, runtime: args.runtime, role: args.role,
      tools: args.tools.split(',').filter(Boolean), retained: args.retained });
if (args.format === 'json') process.stdout.write(JSON.stringify(result) + '\n');
else {
  process.stdout.write(result.brief + '\n');
  console.log(result.ok ? 'ENTRY_READY: no authority granted.' : 'BASELINE_ENTRY_BLOCKED: ' + result.failures.join('; '));
}
if (!result.ok) process.exitCode = 2;
