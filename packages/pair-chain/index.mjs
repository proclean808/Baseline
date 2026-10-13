// pair-chain/v1 — repo-as-bus handoff between two agent seats and a worker seat.
//
// No agent links to another: each seat appends typed, hash-chained turn records to
// a shared chain and reads the others'. This module validates and appends turns and
// replays a chain to check integrity. It performs no network or device I/O, holds
// no secrets, and authorizes nothing — only a seat=worker turn may assert an
// executed receipt, and authority/verification remain with Logic Lattice / Sentry.

import { createHash } from 'node:crypto';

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

export class PairChain {
  constructor(chain_id) {
    if (!chain_id) throw new ChainError('invalid_chain', 'chain_id required');
    this.chain_id = chain_id;
    this.turns = [];
    this.halted = false;
  }

  _bodyHash(body) { return sha256(canon(body)); }

  // Append a turn. Enforces: contiguous seq, hash-chain link, single writer per seq,
  // worker-only receipts, no secrets in body, and halt finality.
  append({ seat, kind, body = null, parent = null, turn_id = null, ts = null }) {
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
    const body_sha256 = this._bodyHash(body);
    const rec = {
      turn_id: turn_id ?? `${this.chain_id}:${seq}`,
      chain_id: this.chain_id, seq, seat, kind, parent,
      body, body_sha256, prev_sha256, ts: ts ?? Date.now(),
    };
    this.turns.push(rec);
    if (kind === 'halt') this.halted = true;
    return { ...rec };
  }

  // Replay from records (e.g. read back from the repo). Verifies seq contiguity and
  // the hash chain; returns {ok, break_at, reason}.
  static verify(records) {
    if (!Array.isArray(records)) throw new ChainError('invalid_records', 'records must be an array');
    let prev = EMPTY_SHA;
    for (let i = 0; i < records.length; i++) {
      const r = records[i];
      if (r.seq !== i) return { ok: false, break_at: i, reason: `seq ${r.seq} != expected ${i}` };
      if (r.prev_sha256 !== prev) return { ok: false, break_at: i, reason: 'hash-chain break' };
      if (r.kind === 'receipt' && r.seat !== 'worker') return { ok: false, break_at: i, reason: 'non-worker receipt' };
      const expect = sha256(canon(r.body));
      if (r.body_sha256 !== expect) return { ok: false, break_at: i, reason: 'body hash mismatch' };
      prev = r.body_sha256;
      if (r.kind === 'halt' && i !== records.length - 1) return { ok: false, break_at: i + 1, reason: 'turn after halt' };
    }
    return { ok: true, length: records.length };
  }

  records() { return this.turns.map((t) => ({ ...t })); }
  head() { return this.turns.length ? { ...this.turns[this.turns.length - 1] } : null; }
}

export default { CONTRACT, PairChain, ChainError, SEATS, KINDS };
