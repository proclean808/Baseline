import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PairChain, ChainError, newSeatKey } from '../packages/pair-chain/index.mjs';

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

// --- authorship (the review's central point): seat is not identity -----------

test('without trusted keys, a valid chain is integrity-only, authenticated:false', () => {
  const c = new PairChain('auth-0');
  c.append({ seat: 'claude', kind: 'propose', body: { s: 1 } });
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true } });
  const v = PairChain.verify(c.records());
  assert.equal(v.ok, true);
  assert.equal(v.authenticated, false);
  assert.match(v.note, /NOT verified|execution is never proven/);
});

test('a signed worker receipt authenticates against the trusted worker key', () => {
  const wk = newSeatKey();
  const c = new PairChain('auth-1');
  c.append({ seat: 'claude', kind: 'propose', body: { step: 'open settings' } });
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true },
    signer: { privateKey: wk.privateKey, key_id: 'worker-1' } });
  const v = PairChain.verify(c.records(), { trustedKeys: { worker: wk.publicKeyPem, 'worker-1': wk.publicKeyPem } });
  assert.equal(v.ok, true);
  assert.equal(v.authenticated, true);
});

test('a forged seat=worker receipt with no/other signature fails authorship', () => {
  const wk = newSeatKey();
  const attacker = newSeatKey();
  const c = new PairChain('auth-2');
  c.append({ seat: 'claude', kind: 'propose', body: { s: 1 } });
  // attacker writes a receipt claiming seat=worker, signed by a NON-worker key
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true },
    signer: { privateKey: attacker.privateKey, key_id: 'rogue' } });
  const v = PairChain.verify(c.records(), { trustedKeys: { worker: wk.publicKeyPem, rogue: attacker.publicKeyPem } });
  assert.equal(v.ok, false);
  assert.match(v.reason, /not from a trusted worker key/);
});

test('an unsigned receipt is rejected when signatures are required', () => {
  const wk = newSeatKey();
  const c = new PairChain('auth-3');
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true } }); // no signer
  const v = PairChain.verify(c.records(), { trustedKeys: { worker: wk.publicKeyPem } });
  assert.equal(v.ok, false);
  assert.match(v.reason, /unsigned receipt/);
});

test('tampering a signed receipt body breaks the signature check', () => {
  const wk = newSeatKey();
  const c = new PairChain('auth-4');
  c.append({ seat: 'worker', kind: 'receipt', body: { ok: true, n: 1 },
    signer: { privateKey: wk.privateKey, key_id: 'worker-1' } });
  const recs = c.records();
  recs[0].body = { ok: true, n: 999 };
  recs[0].body_sha256 = recs[0].body_sha256; // leave stale hash -> integrity catches first
  const v = PairChain.verify(recs, { trustedKeys: { worker: wk.publicKeyPem, 'worker-1': wk.publicKeyPem } });
  assert.equal(v.ok, false);
});
