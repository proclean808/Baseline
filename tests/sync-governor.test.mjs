import test from 'node:test';
import assert from 'node:assert/strict';
import { preflight, canJoin, governTransition, mutationAllowed } from '../packages/sync-governor/index.mjs';

const goodAgent = {
  council_admitted: true,
  grant_valid: true,
  capability_declared: true,
  context_within_budget: true,
  latency_within_envelope: true,
  queue_within_envelope: true,
  verification_capacity_available: true
};

const healthy = {
  all_active_agents_synced: true,
  backpressure_clear: true,
  verification_headroom_positive: true
};

test('preflight fails closed', () => {
  const r = preflight({ ...goodAgent, grant_valid: false });
  assert.equal(r.passed, false);
  assert.ok(r.failed.includes('grant_valid'));
});

test('gear limit prevents over-admission', () => {
  const r = canJoin({ gear: 'SECOND', activeAgents: 3, agent: goodAgent });
  assert.equal(r.allowed, false);
  assert.equal(r.reason, 'GEAR_CAPACITY');
});

test('upshift requires synchronization and verification headroom', () => {
  const blocked = governTransition({ currentGear: 'SECOND', requestedGear: 'THIRD', health: { ...healthy, verification_headroom_positive: false } });
  assert.equal(blocked.accepted, false);
  const ok = governTransition({ currentGear: 'SECOND', requestedGear: 'THIRD', health: healthy });
  assert.equal(ok.accepted, true);
  assert.equal(ok.gear, 'THIRD');
});

test('fault forces one-step downshift', () => {
  const r = governTransition({ currentGear: 'THIRD', requestedGear: 'FOURTH', health: { ...healthy, verification_lag: true } });
  assert.equal(r.gear, 'SECOND');
  assert.equal(r.reason, 'AUTOMATIC_DOWNSHIFT');
});

test('mutation remains disabled below third gear', () => {
  assert.equal(mutationAllowed('SECOND'), false);
  assert.equal(mutationAllowed('THIRD'), true);
});
