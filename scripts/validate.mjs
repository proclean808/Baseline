import fs from 'node:fs';
const must = [
  'README.md','AGENTS.md','.council/duty-policy.json','schemas/council-duty.schema.json',
  'protocols/COUNCIL_ENTRY_EXIT.md','packages/council-protocol/index.mjs',
  'packages/mission-runtime/contract.json','templates/general/manifest.json',
  'templates/trading/manifest.json','templates/scalar-field/manifest.json','templates/build/manifest.json'
];
const missing = must.filter((p) => !fs.existsSync(new URL('../'+p, import.meta.url)));
if (missing.length) { console.error({missing}); process.exit(1); }
const policy = JSON.parse(fs.readFileSync(new URL('../.council/duty-policy.json', import.meta.url)));
if (policy.entry_state !== 'AUTHORIZED_STATELESSNESS') process.exit(2);
if (policy.exit_state !== 'ACCOUNTED_EGRESS') process.exit(3);
console.log('BASELINE_VALIDATE_OK');
