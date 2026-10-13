// pair-chain/v1 — repo-as-bus handoff between two agent seats and a worker seat.
//
// No agent links to another: each seat appends typed, hash-chained turn records to
// a shared chain and reads the others'. This module validates and appends turns and
// replays a chain to check integrity. It performs no network or device I/O, holds
// no secrets, and authorizes nothing.
//
// THREE DISTINCT CHECKS — do not conflate:
//   1. Integrity    — records unmodified and contiguous (hash chain + seq).
//   2. Authorship   — a receipt was actually written by the worker, proven by an
//                     Ed25519 signature over the turn verified against a trusted
//                     worker key. A self-declared seat field is NOT authorship.
//   3. Execution    — that the claimed action really happened. NOT established here;
//                     it requires execution evidence checked downstream (Logic
//                     Lattice / Reactive Sentry). A valid, authenticated chain still
//                     does not prove the device did anything.

import { createHash, generateKeyPairSync, sign as edSign, verify as edVerify } from 'node:crypto';

export const CONTRACT = 'pair-chain/v1';
export const SEATS = new Set(['claude', 'chatgpt', 'worker']);
export const KINDS = new Set(['propose', 'receipt', 'note', 'handoff', 'halt']);
const EMPTY_SHA = createHash('sha256').update('').digest('hex');
const SECRETISH = /(^|[^A-Za-z0-9])(sk-|ghp_|gho_|xox[baprs]-|eyJ[A-Za-z0-9_-]{10}|AKIA[0-9A-Z]{12}|-----BEGIN)/;

export class ChainError extends Error {
  constructor(code, message, extra = {}) { super(message); this.code = code; this.extra = extra; }
}

function sha256(s) { return createHash('sha256').update(s).digest('hex'); }
function canon(body) { return JSON.stringify(body ?? null, Object.keys(body ?? {}).sort()); }

// Deterministic signable string over the turn's identity-bearing fields (not sig).
function signable(rec) {
  return JSON.stringify({
    chain_id: rec.chain_id, seq: rec.seq, seat: rec.seat, kind: rec.kind,
    parent: rec.parent ?? null, body_sha256: rec.body_sha256,
    prev_sha256: rec.prev_sha256, ts: rec.ts,
  });
}

// Convenience for tests/deployment: make a seat keypair. Real keys are provisioned
// out of band; private keys never enter a turn or the repo.
export function newSeatKey() {
  const { publicKey, privateKey } = generateKeyPairSync('ed25519');
  return {
    privateKey,
    publicKeyPem: publicKey.export({ type: 'spki', format: 'pem' }).toString(),
  };
}

export class PairChain {
  constructor(chain_id) {
    if (!chain_id) throw new ChainError('invalid_chain', 'chain_id required');
    this.chain_id = chain_id;
    this.turns = [];
    this.halted = false;
  }

  // Append a turn. Enforces contiguous seq, hash-chain link, worker-only receipt
  // *kind*, no secrets, halt finality. If `signer` ({privateKey, key_id}) is given,
  // the turn is signed; a receipt SHOULD be signed so its authorship is provable.
  append({ seat, kind, body = null, parent = null, turn_id = null, ts = null, signer = null }) {
    if (this.halted) throw new ChainError('halted', 'chain is halted; start a new chain_id');
    if (!SEATS.has(seat)) throw new ChainError('bad_seat', `unknown seat ${seat}`);
    if (!KINDS.has(kind)) throw new ChainError('bad_kind', `unknown kind ${kind}`);
    if (kind === 'receipt' && seat !== 'worker') {
      throw new ChainError('not_executor', 'only seat=worker may write an executed receipt');
    }
    const bodyStr = canon(body);
    if (SECRETISH.test(bodyStr)) throw new ChainError('secret_in_body', 'turn body contains a secret-looking value');

    const seq = this.turns.length;
    const prev_sha256 = seq === 0 ? EMPTY_SHA : this.turns[seq - 1].body_sha256;
    const rec = {
      turn_id: turn_id ?? `${this.chain_id}:${seq}`,
      chain_id: this.chain_id, seq, seat, kind, parent,
      body, body_sha256: sha256(bodyStr), prev_sha256, ts: ts ?? Date.now(),
      key_id: signer?.key_id ?? null, sig: null,
    };
    if (signer?.privateKey) {
      rec.sig = edSign(null, Buffer.from(signable(rec)), signer.privateKey).toString('base64');
    }
    this.turns.push(rec);
    if (kind === 'halt') this.halted = true;
    return { ...rec };
  }

  // Replay read-back records. Always checks integrity. If `trustedKeys` is given
  // ({seat|key_id -> publicKeyPem}), also checks AUTHORSHIP: every receipt must
  // carry a valid signature from a key bound to seat=worker. Returns authenticated
  // false (not an error) when no keys are supplied, so callers never mistake a
  // structurally valid chain for an authorship- or execution-proven one.
  static verify(records, { trustedKeys = null, requireSignedReceipts = true } = {}) {
    if (!Array.isArray(records)) throw new ChainError('invalid_records', 'records must be an array');
    let prev = EMPTY_SHA;
    for (let i = 0; i < records.length; i++) {
      const r = records[i];
      if (r.seq !== i) return { ok: false, authenticated: false, break_at: i, reason: `seq ${r.seq} != expected ${i}` };
      if (r.prev_sha256 !== prev) return { ok: false, authenticated: false, break_at: i, reason: 'hash-chain break' };
      if (r.kind === 'receipt' && r.seat !== 'worker') return { ok: false, authenticated: false, break_at: i, reason: 'non-worker receipt kind' };
      if (r.body_sha256 !== sha256(canon(r.body))) return { ok: false, authenticated: false, break_at: i, reason: 'body hash mismatch' };
      if (r.kind === 'halt' && i !== records.length - 1) return { ok: false, authenticated: false, break_at: i + 1, reason: 'turn after halt' };
      prev = r.body_sha256;
    }
    if (!trustedKeys) {
      return { ok: true, authenticated: false, length: records.length,
        note: 'integrity only; receipt authorship NOT verified (no trusted keys supplied), and execution is never proven by the chain' };
    }
    // Authorship: a receipt must be signed by a key whose seat is worker.
    const workerPems = new Set(
      Object.entries(trustedKeys).filter(([seat]) => seat === 'worker').map(([, pem]) => pem),
    );
    for (let i = 0; i < records.length; i++) {
      const r = records[i];
      if (r.kind !== 'receipt') continue;
      if (!r.sig) {
        if (requireSignedReceipts) return { ok: false, authenticated: false, break_at: i, reason: 'unsigned receipt' };
        continue;
      }
      const pem = r.key_id && trustedKeys[r.key_id] ? trustedKeys[r.key_id] : trustedKeys.worker;
      const okSig = !!pem && workerPems.has(pem) &&
        edVerify(null, Buffer.from(signable(r)), pem, Buffer.from(r.sig, 'base64'));
      if (!okSig) return { ok: false, authenticated: false, break_at: i, reason: 'receipt signature not from a trusted worker key' };
    }
    return { ok: true, authenticated: true, length: records.length,
      note: 'integrity + receipt authorship verified; execution-actually-happened still requires downstream evidence' };
  }

  records() { return this.turns.map((t) => ({ ...t })); }
  head() { return this.turns.length ? { ...this.turns[this.turns.length - 1] } : null; }
}

export default { CONTRACT, PairChain, ChainError, SEATS, KINDS, newSeatKey };
