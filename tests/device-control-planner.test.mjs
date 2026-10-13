import { test } from 'node:test';
import assert from 'node:assert/strict';
import { proposalsFromReceipt, PlannerError } from '../packages/device-control/planner.mjs';

const receipt = (over = {}) => ({
  id: 'g1', schema: 'autodroid.receipt.v1', status: 'planned',
  plan: { status: 'planned', risk: 'low', steps: ['Open the settings app', 'Tap the wifi row', 'ponder quietly'] },
  ...over,
});

test('a planned receipt yields proposals, all unauthorized, each with a band', () => {
  const r = proposalsFromReceipt(receipt());
  assert.equal(r.forwarded, true);
  assert.ok(r.proposals.length >= 2);
  for (const p of r.proposals) {
    assert.equal(p.authorized, false);
    assert.ok(['LOW', 'INTERMEDIATE', 'HIGH', 'PROHIBITED'].includes(p.band));
    assert.match(p.origin, /^autodroid:g1$/);
  }
});

test('app.open and ui.tap map; a non-action step is surfaced as unmapped, never guessed', () => {
  const r = proposalsFromReceipt(receipt());
  const caps = r.proposals.map((p) => p.capability);
  assert.ok(caps.includes('app.open'));
  assert.ok(caps.includes('ui.tap'));
  assert.equal(r.unmapped_steps.length, 1);
  assert.match(r.unmapped_steps[0].step, /ponder/);
});

test('shell step maps to shell.exec at its HIGH band', () => {
  const r = proposalsFromReceipt(receipt({ plan: { status: 'planned', risk: 'high', steps: ['run a shell command'] } }));
  assert.equal(r.proposals[0].capability, 'shell.exec');
  assert.equal(r.proposals[0].band, 'HIGH');
  assert.equal(r.proposals[0].authorized, false);
});

test('a rejected or needs_clarification receipt forwards nothing', () => {
  for (const status of ['rejected', 'needs_clarification']) {
    const r = proposalsFromReceipt(receipt({ status, plan: { status, risk: 'low', steps: ['tap ok'] } }));
    assert.equal(r.forwarded, false);
    assert.equal(r.proposals.length, 0);
  }
});

test('a wrong-schema object is refused', () => {
  assert.throws(() => proposalsFromReceipt({ schema: 'something.else' }), PlannerError);
  assert.throws(() => proposalsFromReceipt(null), PlannerError);
});
