import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Multiplexer, MuxError } from '../packages/multiplexer/index.mjs';

function sess(id, over = {}) {
  return { session_id: id, principal: 'operator', model_or_app: `model-${id}`,
    credential_ref: `vault://handle/${id}`, declared_scope: 'chat', ...over };
}

test('check-in registers a session with no authority and no secret', () => {
  const m = new Multiplexer();
  const r = m.checkIn(sess('a'));
  assert.equal(r.state, 'open');
  assert.equal(r.authority, 'NONE_UNTIL_GRANTED');
});

test('a raw-secret credential_ref is refused at check-in', () => {
  const m = new Multiplexer();
  assert.throws(() => m.checkIn(sess('a', { credential_ref: 'sk-live-abc123' })), /raw secret/);
});

test('an unauthorized route is held, not delivered, and never self-authorized', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a')); m.checkIn(sess('b'));
  const r = m.route({ from: 'a', to: 'b', kind: 'ask' });
  assert.equal(r.delivered, false);
  assert.match(r.note, /cannot grant/);
  assert.equal(m.openSessions().find((s) => s.session_id === 'b').routes_received, 0);
});

test('an authorized route is delivered and counted', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a')); m.checkIn(sess('b'));
  const r = m.route({ from: 'a', to: 'b', kind: 'ask', authorized: true });
  assert.equal(r.delivered, true);
  assert.equal(m.openSessions().find((s) => s.session_id === 'b').routes_received, 1);
});

test('routing to an unknown or checked-out session is refused', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a'));
  assert.throws(() => m.route({ from: 'a', to: 'ghost', kind: 'ask', authorized: true }), /target/);
  m.checkIn(sess('b')); m.checkOut('b');
  assert.throws(() => m.route({ from: 'a', to: 'b', kind: 'ask', authorized: true }), /target/);
});

test('a secret-looking route payload is refused', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a')); m.checkIn(sess('b'));
  assert.throws(
    () => m.route({ from: 'a', to: 'b', kind: 'ask', authorized: true, payload: { token: 'ghp_deadbeef' } }),
    /secret/,
  );
});

test('authority does not transfer sideways: b stays NONE after a routes to it', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a')); m.checkIn(sess('b'));
  m.route({ from: 'a', to: 'b', kind: 'delegate', authorized: true });
  assert.equal(m.openSessions().find((s) => s.session_id === 'b').authority, 'NONE_UNTIL_GRANTED');
});

test('check-out accounts for routes and closes the session', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a')); m.checkIn(sess('b'));
  m.route({ from: 'a', to: 'b', kind: 'ask', authorized: true });
  const rec = m.checkOut('a', { unresolved: ['pending-reply'] });
  assert.equal(rec.routes_emitted, 1);
  assert.deepEqual(rec.unresolved, ['pending-reply']);
  assert.equal(m.openSessions().some((s) => s.session_id === 'a'), false);
});

test('duplicate open check-in is refused', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a'));
  assert.throws(() => m.checkIn(sess('a')), MuxError);
});

test('the journal traces every check-in, route, and check-out in order', () => {
  const m = new Multiplexer();
  m.checkIn(sess('a')); m.checkIn(sess('b'));
  m.route({ from: 'a', to: 'b', kind: 'ask', authorized: true });
  m.checkOut('a');
  const kinds = m.trace().map((e) => e.kind);
  assert.deepEqual(kinds, ['CHECK_IN', 'CHECK_IN', 'ROUTE', 'CHECK_OUT']);
});
