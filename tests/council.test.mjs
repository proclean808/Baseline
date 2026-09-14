import test from 'node:test';
import assert from 'node:assert/strict';
import { admitCouncilman, accountEgress } from '../packages/council-protocol/index.mjs';

test('fail-closed when entry declaration is incomplete', () => {
  const r = admitCouncilman({ actor_id: 'gpt' });
  assert.equal(r.admitted, false);
  assert.ok(r.missing.length > 0);
});

test('admits bounded council duty without implicit authority', () => {
  const r = admitCouncilman({
    actor_id: 'gpt-5.6-sol', role: 'councilman', runtime: 'chat',
    available_tools: [], granted_sources: [], retained_state_assumptions: []
  });
  assert.equal(r.admitted, true);
  assert.equal(r.authority, 'NONE_UNTIL_GRANTED');
});

test('egress fails closed if accounting is incomplete', () => {
  const r = accountEgress({ outputs: [], mutations: [] });
  assert.equal(r.passed, false);
});

test('egress passes when all accounting buckets are present', () => {
  const r = accountEgress({ outputs: [], mutations: [], receipts: [], retained_artifacts: [], unresolved_claims: [] });
  assert.equal(r.passed, true);
});
