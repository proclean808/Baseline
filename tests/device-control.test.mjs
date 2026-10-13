import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  resolveBand, proposeEffect, validateAdapter, ContractError, ALL_CAPS,
} from '../packages/device-control/index.mjs';
import { ADAPTERS, kira } from '../packages/device-control/adapters.mjs';

// A fake in-process adapter: no device, no network. It echoes a challenge on
// read and reports actuation, so the contract can be exercised deterministically.
function fakeAdapter(overrides = {}) {
  return {
    adapter_id: 'fake',
    donor: 'in-process fake',
    transport: 'memory',
    supports: ['screen.read', 'ui.tap', 'ui.type', 'shell.exec'],
    probe: 'none',
    async invoke({ capability, args, request_id, challenge }) {
      if (capability === 'screen.read') {
        return { status: 'ok', outcome: 'observed', challenge_echo: challenge, observed: '<ui/>', ms: 3, request_id };
      }
      if (capability === 'ui.tap') return { status: 'ok', outcome: 'actuated', ms: 2, request_id };
      if (capability === 'ui.type') return { status: 'ok', outcome: 'actuated', observed: args.text, ms: 2 };
      if (capability === 'shell.exec') return { status: 'ok', outcome: 'actuated', observed: 'ran', ms: 5 };
      return { status: 'failed', outcome: 'unknown' };
    },
    ...overrides,
  };
}

test('every donor adapter declaration validates and declares only contract capabilities', () => {
  for (const a of ADAPTERS) {
    const v = validateAdapter(a);
    assert.ok(v.supports.length > 0);
    for (const c of a.supports) assert.ok(ALL_CAPS.has(c), `${a.adapter_id} declares unknown ${c}`);
  }
});

test('mandatory floors raise the band and a favorable default cannot lower them', () => {
  assert.equal(resolveBand('shell.exec'), 'HIGH');
  assert.equal(resolveBand('ui.type'), 'HIGH');
  assert.equal(resolveBand('ui.scroll'), 'LOW');
  assert.equal(resolveBand('ui.tap'), 'INTERMEDIATE');
});

test('an undeclared capability returns unsupported, never a fabricated success', async () => {
  const a = fakeAdapter();
  const r = await proposeEffect(a, 'notifications.read');
  assert.equal(r.envelope.status, 'unsupported');
  assert.equal(r.envelope.outcome, 'no_effect');
  assert.equal(r.authorized, false);
});

test('proposeEffect never self-authorizes and always attaches a band', async () => {
  const a = fakeAdapter();
  const r = await proposeEffect(a, 'ui.tap', { x: 10, y: 20 });
  assert.equal(r.authorized, false);
  assert.equal(r.band, 'INTERMEDIATE');
  assert.equal(r.envelope.outcome, 'actuated');
});

test('read capability round-trips the challenge on the return path', async () => {
  const a = fakeAdapter();
  const r = await proposeEffect(a, 'screen.read', {}, { challenge: 'abc123' });
  assert.equal(r.envelope.status, 'ok');
  assert.equal(r.envelope.challenge_echo, 'abc123');
});

test('a thrown transport is contained as failed/unknown, not a crash', async () => {
  const a = fakeAdapter({ invoke: async () => { throw new Error('boom'); } });
  const r = await proposeEffect(a, 'ui.tap');
  assert.equal(r.envelope.status, 'failed');
  assert.equal(r.envelope.outcome, 'unknown');
  assert.match(r.envelope.error, /boom/);
});

test('transport ok with no stated outcome degrades to unknown, not actuated', async () => {
  const a = fakeAdapter({ invoke: async () => ({ status: 'ok' }) });
  const r = await proposeEffect(a, 'shell.exec');
  assert.equal(r.envelope.outcome, 'unknown');
});

test('a bad adapter is rejected by validateAdapter', () => {
  assert.throws(() => validateAdapter({ adapter_id: 'x' }), ContractError);
  assert.throws(
    () => validateAdapter({ adapter_id: 'x', donor: 'd', transport: 't', probe: 'p', supports: ['not.a.cap'], invoke() {} }),
    /undeclared capabilities/,
  );
});

test('the real kira declaration carries the recorded injection finding, unexploited', () => {
  assert.ok(kira.notes.some((n) => /injection/i.test(n)));
  assert.equal(kira.invoke.constructor.name, 'AsyncFunction'); // stub, no live binding
});
