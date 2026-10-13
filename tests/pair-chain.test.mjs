import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PairChain, ChainError } from '../packages/pair-chain/index.mjs';

test('a clean propose -> receipt -> propose chain builds and verifies', () => {
  const c = new PairChain('chain-1');
  c.append({ seat: 'claude', kind: 'propose', body: { step: 'open settings' } });
  c.append({ seat: 'worker', kind: 'receipt', body: { outcome: 'actuated', ok: true } });
  c.append({ seat: 'chatgpt', kind: 'propose', body: { step: 'read wifi' } });
  const v = PairChain.verify(c.records());
  assert.equal(v.ok, true);
  assert.equal(v.length, 3);
});

test('each turn hash-links to its predecessor body', () => {
  const c = new PairChain('chain-h');
  const a = c.append({ seat: 'claude', kind: 'propose', body: { n: 1 } });
  const b = c.append({ seat: 'chatgpt', kind: 'note', body: { n: 2 } });
  assert.equal(b.prev_sha256, a.body_sha256);
});

test('only the worker seat may write an executed receipt', () => {
  const c = new PairChain('chain-2');
  c.append({ seat: 'claude', kind: 'propose', body: { step: 'x' } });
  assert.throws(() => c.append({ seat: 'chatgpt', kind: 'receipt', body: { outcome: 'actuated' } }),
    /only seat=worker/);
});

test('a secret-looking body is refused', () => {
  const c = new PairChain('chain-3');
  assert.throws(() => c.append({ seat: 'claude', kind: 'propose', body: { key: 'sk-live-ABCDEF0123' } }),
    /secret/);
});

test('a halt turn is final: nothing appends after it', () => {
  const c = new PairChain('chain-4');
  c.append({ seat: 'claude', kind: 'propose', body: { step: 'x' } });
  c.append({ seat: 'claude', kind: 'halt', body: { reason: 'stop' } });
  assert.throws(() => c.append({ seat: 'chatgpt', kind: 'propose', body: { step: 'y' } }), /halted/);
});

test('verify catches a tampered body', () => {
  const c = new PairChain('chain-5');
  c.append({ seat: 'claude', kind: 'propose', body: { step: 'original' } });
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true } });
  const recs = c.records();
  recs[0].body = { step: 'tampered' };
  const v = PairChain.verify(recs);
  assert.equal(v.ok, false);
  assert.equal(v.break_at, 0);
  assert.match(v.reason, /body hash/);
});

test('verify catches a seq gap / dropped turn', () => {
  const c = new PairChain('chain-6');
  c.append({ seat: 'claude', kind: 'propose', body: { a: 1 } });
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true } });
  c.append({ seat: 'chatgpt', kind: 'propose', body: { b: 2 } });
  const recs = c.records();
  recs.splice(1, 1); // drop the middle turn
  const v = PairChain.verify(recs);
  assert.equal(v.ok, false);
});

test('verify catches a forged non-worker receipt in read-back records', () => {
  const c = new PairChain('chain-7');
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true } });
  const recs = c.records();
  recs[0].seat = 'chatgpt'; // forge the seat; body hash still recomputed clean
  const v = PairChain.verify(recs);
  assert.equal(v.ok, false);
  assert.match(v.reason, /non-worker receipt/);
});

test('head reflects the latest turn; empty chain has null head', () => {
  const c = new PairChain('chain-8');
  assert.equal(c.head(), null);
  c.append({ seat: 'claude', kind: 'propose', body: { s: 1 } });
  assert.equal(c.head().seq, 0);
});

test('a chain needs an id', () => {
  assert.throws(() => new PairChain(''), ChainError);
});

test('nested body tampering is detected including arrays and Unicode', () => {
  const c = new PairChain('nested-integrity');
  c.append({ seat: 'chatgpt', kind: 'propose', body: { target: { action: 'observe', args: [{ label: 'α' }] } } });
  const records = c.records();
  records[0].body.target.args[0].label = 'β';
  assert.equal(PairChain.verify(records).ok, false);
  assert.equal(PairChain.verify(c.records()).ok, true);
});

test('nested object insertion order does not change the canonical body hash', () => {
  const a = new PairChain('order-a');
  const b = new PairChain('order-b');
  const x = a.append({ seat: 'chatgpt', kind: 'note', body: { target: { z: 2, a: { y: 3, x: 4 } }, list: [1, 2] } });
  const y = b.append({ seat: 'chatgpt', kind: 'note', body: { list: [1, 2], target: { a: { x: 4, y: 3 }, z: 2 } } });
  assert.equal(x.body_sha256, y.body_sha256);
});

test('nested secret-looking values are refused on append and replay', () => {
  const c = new PairChain('nested-secret');
  const body = { target: { list: [{ token: 'sk-live-synthetic-fixture' }] } };
  assert.throws(() => c.append({ seat: 'chatgpt', kind: 'propose', body }), /secret/);
  c.append({ seat: 'chatgpt', kind: 'note', body: { safe: true } });
  const records = c.records(); records[0].body = body;
  assert.match(PairChain.verify(records).reason, /secret/);
});

test('non-JSON values, sparse arrays, classes, accessors and cycles fail closed', () => {
  const c = new PairChain('invalid-json');
  const cycle = {}; cycle.loop = cycle;
  const getter = {}; Object.defineProperty(getter, 'value', { get() { throw new Error('getter must not execute'); }, enumerable: true });
  const hidden = {}; Object.defineProperty(hidden, 'secret', { value: 'hidden' });
  const symbol = { [Symbol('hidden')]: 'hidden' };
  for (const body of [undefined, NaN, Infinity, 1n, () => {}, Symbol('bad'), new Date(), cycle,
                      [,,], { x: undefined }, { x: () => {} }, getter, hidden, symbol]) {
    assert.throws(() => c.append({ seat: 'chatgpt', kind: 'note', body }), ChainError);
  }
  assert.equal(c.records().length, 0);
});

test('external body and readback mutations cannot change stored turns', () => {
  const c = new PairChain('copy-safety');
  const body = { target: { action: 'observe' } };
  const appended = c.append({ seat: 'chatgpt', kind: 'note', body });
  body.target.action = 'caller mutation'; appended.body.target.action = 'return mutation';
  const head = c.head(); head.body.target.action = 'head mutation';
  const records = c.records(); records[0].body.target.action = 'records mutation';
  assert.equal(c.head().body.target.action, 'observe');
  assert.equal(PairChain.verify(c.records()).ok, true);
});

test('replay rejects mixed chain IDs, invalid seats and kinds, repeated IDs and missing parents', () => {
  const c = new PairChain('shape-guard');
  c.append({ seat: 'chatgpt', kind: 'note', body: { a: 1 } });
  c.append({ seat: 'claude', kind: 'propose', body: { b: 2 } });
  for (const [key, value] of [['chain_id', 'different'], ['seat', 'unknown'], ['kind', 'unknown'],
                            ['turn_id', c.head().chain_id + ':0'], ['parent', 'missing'], ['ts', NaN]]) {
    const records = c.records(); records[1][key] = value;
    assert.equal(PairChain.verify(records).ok, false, key);
  }
  for (const bad of [null, 3, [], {}, { ...c.head(), extra: true }]) assert.equal(PairChain.verify([bad]).ok, false);
});

test('append refuses duplicate IDs, missing or forward parents, invalid timestamps and chain IDs', () => {
  for (const id of [null, 1, {}, 'contains spaces', 'x'.repeat(321)]) assert.throws(() => new PairChain(id), ChainError);
  const c = new PairChain('parents');
  c.append({ seat: 'chatgpt', kind: 'note', turn_id: 'first' });
  assert.throws(() => c.append({ seat: 'claude', kind: 'propose', turn_id: 'first' }), /already exists/);
  assert.throws(() => c.append({ seat: 'claude', kind: 'propose', parent: 'missing' }), /earlier turn/);
  assert.throws(() => c.append({ seat: 'claude', kind: 'propose', ts: -1 }), { code: 'invalid_timestamp' });
  assert.throws(() => c.append({ seat: 'claude', kind: 'propose', ts: Infinity }), { code: 'invalid_timestamp' });
  c.append({ seat: 'claude', kind: 'propose', parent: 'first' });
  assert.equal(PairChain.verify(c.records()).ok, true);
});

test('v1 does not authenticate valid metadata labels or timestamps', () => {
  const c = new PairChain('declared-limit');
  c.append({ seat: 'chatgpt', kind: 'note', body: { safe: true }, ts: 1 });
  const records = c.records(); records[0].seat = 'claude'; records[0].ts = 2;
  assert.equal(PairChain.verify(records).ok, true);
});
