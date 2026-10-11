#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';

const role = process.argv.find((x) => x.startsWith('--role='))?.slice(7);
if (!['alpha', 'beta'].includes(role)) {
  console.error('Usage: node council-phone-watcher.mjs --role=alpha|beta');
  process.exit(2);
}
const root = process.env.PF1_SHARED_ROOT ||
  path.join(process.env.HOME, 'storage/shared/PlatFormula-Council');
const inbox = path.join(root, 'inbox', role === 'alpha' ? 'beta' : 'alpha');
const receipts = path.join(root, 'receipts', role);
fs.mkdirSync(inbox, { recursive: true });
fs.mkdirSync(receipts, { recursive: true });

function atomicWrite(target, data) {
  const temp = target + '.tmp-' + process.pid;
  fs.writeFileSync(temp, JSON.stringify(data, null, 2) + '\n', { mode: 0o600 });
  fs.renameSync(temp, target);
}
function processEnvelope(file) {
  if (!file.endsWith('.json') || file.endsWith('.tmp.json')) return;
  const full = path.join(inbox, file);
  let envelope;
  try { envelope = JSON.parse(fs.readFileSync(full, 'utf8')); }
  catch (error) {
    console.error(JSON.stringify({ result: 'BLOCKED', file, reason: 'invalid-json' }));
    return;
  }
  const id = envelope.task_id;
  if (typeof id !== 'string' || !/^[A-Za-z0-9][A-Za-z0-9._-]{2,80}$/.test(id)) return;
  const receiptPath = path.join(receipts, id + '.receipt.json');
  if (fs.existsSync(receiptPath)) return;
  const valid = envelope.schema_version === 1 &&
    envelope.target === role &&
    envelope.type === 'ping' &&
    envelope.action_grant === 'none';
  const receipt = {
    schema_version: 1,
    task_id: id,
    from: envelope.from || 'unknown',
    target: role,
    result: valid ? 'ACK' : 'BLOCKED',
    action_performed: 'none',
    timestamp_utc: new Date().toISOString(),
    evidence: [path.relative(root, full)],
    reason: valid ? 'harmless-ping-accepted' : 'unsupported-or-unauthorized-envelope'
  };
  atomicWrite(receiptPath, receipt);
  console.log(JSON.stringify(receipt));
}
function scan() {
  for (const entry of fs.readdirSync(inbox, { withFileTypes: true })) {
    if (entry.isFile()) processEnvelope(entry.name);
  }
}
scan();
const watcher = fs.watch(inbox, (_event, filename) => {
  if (filename) setTimeout(() => processEnvelope(String(filename)), 800);
});
console.log(JSON.stringify({ status: 'READY', role, inbox, receipts, permittedType: 'ping-only' }));
process.on('SIGINT', () => { watcher.close(); process.exit(0); });
process.on('SIGTERM', () => { watcher.close(); process.exit(0); });
