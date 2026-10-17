import test from 'node:test';
import assert from 'node:assert/strict';
import {
  emptyAssistGate,
  prepareAssistRequest,
  transitionAssistGate,
  routeAssistMedia,
} from '../packages/assist-gate/index.mjs';

test('model cannot provide trusted session identity', () => {
  assert.equal(prepareAssistRequest({ trusted_session_id: 'sess-1', model_arguments: { session_id: 'evil' } }).allowed, false);
  assert.deepEqual(prepareAssistRequest({ trusted_session_id: 'sess-1', model_arguments: {} }), {
    allowed: true, session_id: 'sess-1',
  });
});

test('authoritative request immediately closes model input and output', () => {
  const r = transitionAssistGate(emptyAssistGate(), {
    type: 'REQUEST_CONFIRMED', request_id: 'req-1', occurred_at: '2026-09-18T18:00:00Z',
  });
  assert.equal(r.state.state, 'REQUESTED');
  assert.equal(r.state.model_input_open, false);
  assert.equal(r.state.model_output_open, false);
});

test('poll failure never reopens a requested gate', () => {
  let state = transitionAssistGate(emptyAssistGate(), { type: 'REQUEST_CONFIRMED', request_id: 'req-1' }).state;
  state = transitionAssistGate(state, { type: 'POLL_FAILURE' }).state;
  assert.equal(state.state, 'REQUESTED');
  assert.equal(state.model_input_open, false);
});

test('accepted helper keeps gate closed', () => {
  let state = transitionAssistGate(emptyAssistGate(), { type: 'REQUEST_CONFIRMED', request_id: 'req-1' }).state;
  state = transitionAssistGate(state, { type: 'HELPER_ACCEPTED', request_id: 'req-1' }).state;
  assert.equal(state.state, 'ACTIVE');
  assert.equal(state.model_input_open, false);
  assert.equal(state.model_output_open, false);
});

test('helper media is excluded from inference regardless of gate state', () => {
  const route = routeAssistMedia(emptyAssistGate(), { participant_role: 'HELPER' });
  assert.deepEqual(route, { inference_allowed: false, reason: 'HELPER_MEDIA_EXCLUDED' });
});

test('helper end reopens with a fresh listener generation', () => {
  let state = transitionAssistGate(emptyAssistGate(), { type: 'REQUEST_CONFIRMED', request_id: 'req-1' }).state;
  state = transitionAssistGate(state, { type: 'HELPER_ACCEPTED', request_id: 'req-1' }).state;
  state = transitionAssistGate(state, { type: 'HELPER_ENDED', request_id: 'req-1' }).state;
  assert.equal(state.state, 'IDLE');
  assert.equal(state.model_input_open, true);
  assert.equal(state.listener_generation, 1);
});

test('mismatched terminal event cannot reopen another request', () => {
  let state = transitionAssistGate(emptyAssistGate(), { type: 'REQUEST_CONFIRMED', request_id: 'req-1' }).state;
  const r = transitionAssistGate(state, { type: 'HELPER_ENDED', request_id: 'req-2' });
  assert.equal(r.state.state, 'REQUESTED');
  assert.equal(r.state.model_input_open, false);
});
