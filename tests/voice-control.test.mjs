import { test } from 'node:test';
import assert from 'node:assert/strict';
import { transcribe, validateSttAdapter, DEFAULT_FLOOR, VoiceError } from '../packages/voice-control/index.mjs';
import { vosk, STT_ADAPTERS } from '../packages/voice-control/adapters.mjs';

function fakeStt(result) {
  return { adapter_id: 'fake', engine: 'test', offline: true, license: 'MIT', models: [],
    async transcribe() { return result; } };
}

test('vosk declaration validates, is offline and Apache-2.0', () => {
  const v = validateSttAdapter(vosk);
  assert.equal(v.offline, true);
  assert.equal(v.license, 'Apache-2.0');
  assert.equal(STT_ADAPTERS.length, 1);
});

test('a high-confidence transcript is forwardable', async () => {
  const r = await transcribe(fakeStt({ status: 'ok', text: 'open settings', confidence: 0.9 }), 'AUDIO');
  assert.equal(r.forwardable, true);
  assert.equal(r.transcript, 'open settings');
});

test('below the floor fails closed: low_confidence, nothing forwarded', async () => {
  const r = await transcribe(fakeStt({ status: 'ok', text: 'open settings', confidence: 0.3 }), 'AUDIO');
  assert.equal(r.status, 'low_confidence');
  assert.equal(r.forwardable, false);
  assert.equal(r.transcript, null);
});

test('unknown confidence fails toward closed', async () => {
  const r = await transcribe(fakeStt({ status: 'ok', text: 'tap ok' }), 'AUDIO');
  assert.equal(r.forwardable, false);
  assert.equal(r.status, 'low_confidence');
});

test('empty transcript is status empty and not forwardable', async () => {
  const r = await transcribe(fakeStt({ status: 'ok', text: '   ', confidence: 0.99 }), 'AUDIO');
  assert.equal(r.status, 'empty');
  assert.equal(r.forwardable, false);
});

test('a thrown engine is contained as failed, not a crash', async () => {
  const a = { adapter_id: 'x', engine: 'e', offline: true, license: 'MIT', models: [],
    async transcribe() { throw new Error('mic lost'); } };
  const r = await transcribe(a, 'AUDIO');
  assert.equal(r.status, 'failed');
  assert.equal(r.forwardable, false);
});

test('the stub vosk adapter is not forwardable (no live binding)', async () => {
  const r = await transcribe(vosk, 'AUDIO');
  assert.equal(r.status, 'unknown');
  assert.equal(r.forwardable, false);
});

test('an explicit floor override is honored', async () => {
  const r = await transcribe(fakeStt({ status: 'ok', text: 'go', confidence: 0.7 }), 'AUDIO', { floor: 0.95 });
  assert.equal(r.forwardable, false);
  assert.equal(r.floor, 0.95);
});

test('a bad adapter is rejected', () => {
  assert.throws(() => validateSttAdapter({ adapter_id: 'x' }), VoiceError);
  assert.ok(DEFAULT_FLOOR > 0 && DEFAULT_FLOOR < 1);
});
