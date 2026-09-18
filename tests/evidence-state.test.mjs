import test from 'node:test';
import assert from 'node:assert/strict';
import {
  emptyEvidenceState,
  reduceEvidenceEvent,
  rebuildEvidenceState,
  classifyEvidenceAnswer,
} from '../packages/evidence-state/index.mjs';

const place = (overrides = {}) => ({
  event_id: 'e1', idempotency_key: 'k1', action: 'PLACE', occurred_at: '2026-09-18T17:00:00Z',
  verification_status: 'PASS', identity_status: 'STABLE', evidence_status: 'QUALIFYING',
  evidence_ref: 'sha256:abc', location: { room: 'office', surface: 'desk' }, ...overrides,
});

const motion = (action, overrides = {}) => ({
  event_id: action === 'PICK_UP' ? 'e2' : 'e3', idempotency_key: action === 'PICK_UP' ? 'k2' : 'k3',
  action, occurred_at: action === 'PICK_UP' ? '2026-09-18T17:01:00Z' : '2026-09-18T17:02:00Z',
  verification_status: 'PASS', identity_status: 'STABLE', evidence_status: 'QUALIFYING', ...overrides,
});

test('qualified placement proposes confirmed location but never canonicalizes', () => {
  const r = reduceEvidenceEvent(emptyEvidenceState(), place());
  assert.equal(r.state.status, 'CONFIRMED_AT_LOCATION');
  assert.deepEqual(r.state.current_location, { room: 'office', surface: 'desk' });
  assert.equal(r.canonical, false);
});

test('weak placement cannot overwrite trusted location', () => {
  const strong = reduceEvidenceEvent(emptyEvidenceState(), place()).state;
  const weak = reduceEvidenceEvent(strong, place({
    event_id: 'e2', idempotency_key: 'k2', occurred_at: '2026-09-18T17:03:00Z',
    evidence_status: 'WEAK', location: { room: 'garage', surface: 'floor' },
  })).state;
  assert.deepEqual(weak.current_location, { room: 'office', surface: 'desk' });
  assert.equal(weak.status, 'CONFIRMED_AT_LOCATION');
});

test('pickup invalidates current location while preserving historical placement', () => {
  let state = reduceEvidenceEvent(emptyEvidenceState(), place()).state;
  state = reduceEvidenceEvent(state, motion('PICK_UP')).state;
  assert.equal(state.status, 'IN_TRANSIT');
  assert.equal(state.current_location, null);
  assert.deepEqual(state.last_confirmed_placement.location, { room: 'office', surface: 'desk' });
  assert.equal(classifyEvidenceAnswer(state).class, 'UNKNOWN');
});

test('transport loss only downgrades an object that is already in transit', () => {
  const lifecycle = {
    event_id: 'lc1', idempotency_key: 'lk1', action: 'TRACK_LOST', occurred_at: '2026-09-18T17:05:00Z',
    lifecycle_authority: 'AUTHORIZED',
  };
  const placed = reduceEvidenceEvent(emptyEvidenceState(), place()).state;
  const stillPlaced = reduceEvidenceEvent(placed, lifecycle).state;
  assert.equal(stillPlaced.status, 'CONFIRMED_AT_LOCATION');

  const moving = reduceEvidenceEvent(placed, motion('PICK_UP')).state;
  const lost = reduceEvidenceEvent(moving, { ...lifecycle, idempotency_key: 'lk2' }).state;
  assert.equal(lost.status, 'UNKNOWN');
  assert.equal(classifyEvidenceAnswer(lost).class, 'HISTORICAL');
});

test('ambiguous identity is retained but not promoted', () => {
  const r = reduceEvidenceEvent(emptyEvidenceState(), place({ identity_status: 'AMBIGUOUS' }));
  assert.equal(r.state.status, 'UNKNOWN');
  assert.equal(classifyEvidenceAnswer(r.state).class, 'AMBIGUOUS');
});

test('idempotency key makes duplicate delivery a no-op', () => {
  const first = reduceEvidenceEvent(emptyEvidenceState(), place());
  const second = reduceEvidenceEvent(first.state, place());
  assert.equal(second.disposition, 'DUPLICATE_IGNORED');
  assert.equal(second.state.history.length, 1);
});

test('late arrival rebuild produces deterministic state', () => {
  const events = [motion('PICK_UP'), place()];
  const rebuilt = rebuildEvidenceState(events);
  assert.deepEqual(rebuilt.ordered_event_ids, ['e1', 'e2']);
  assert.equal(rebuilt.state.status, 'IN_TRANSIT');
  assert.equal(rebuilt.state.current_location, null);
});

test('unauthorized lifecycle event cannot mutate state', () => {
  const placed = reduceEvidenceEvent(emptyEvidenceState(), place()).state;
  const moving = reduceEvidenceEvent(placed, motion('PICK_UP')).state;
  const r = reduceEvidenceEvent(moving, {
    event_id: 'lc2', idempotency_key: 'lk2', action: 'SESSION_ENDED', occurred_at: '2026-09-18T17:05:00Z',
    lifecycle_authority: 'NONE',
  });
  assert.equal(r.state.status, 'IN_TRANSIT');
  assert.equal(r.disposition, 'RETAINED_NOT_PROMOTED');
});
