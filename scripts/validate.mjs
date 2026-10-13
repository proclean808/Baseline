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

// --- canonical product-name check (see CONVENTIONS.md) ----------------------
// Canonical: PlatFormula.One. Flag the dotted form whose suffix is not exactly
// "One" (e.g. .ONE, .one). The hyphenated repo slug PlatFormula-One-v2 and
// lowercase URL/slug forms are NOT the dotted product name and are left alone.
const CANONICAL_NAME = 'PlatFormula.One';
const FORBIDDEN_NAME_RE = /PlatFormula\.(?!One\b)[A-Za-z]+/g;
// Immutable records (what was actually emitted/exchanged) are evidence, not prose
// to rewrite; scanning them would pressure falsifying history, so they're excluded.
const EXCLUDE_RE = /^(evidence\/|pair-chain\/|CONVENTIONS\.md|scripts\/validate\.mjs)/;
const TEXT_RE = /\.(md|mjs|js|json|py|txt|yml|yaml)$/;
import { execSync } from 'node:child_process';
const tracked = execSync('git ls-files', { cwd: new URL('../', import.meta.url) })
  .toString().split('\n').filter(Boolean)
  .filter((p) => TEXT_RE.test(p) && !EXCLUDE_RE.test(p));
const nameViolations = [];
for (const p of tracked) {
  let text; try { text = fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8'); } catch { continue; }
  for (const m of text.matchAll(FORBIDDEN_NAME_RE)) {
    const line = text.slice(0, m.index).split('\n').length;
    nameViolations.push(`${p}:${line}: "${m[0]}" (use ${CANONICAL_NAME})`);
  }
}
if (nameViolations.length) {
  console.error('CANONICAL_NAME violations:\n' + nameViolations.join('\n'));
  process.exit(4);
}
console.log('BASELINE_VALIDATE_OK');
