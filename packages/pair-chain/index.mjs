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
const VALID_SEATS = new Set(SEATS);
const VALID_KINDS = new Set(KINDS);
const EMPTY_SHA = createHash('sha256').update('').digest('hex');
const SECRETISH = /(^|[^A-Za-z0-9])(sk-|ghp_|gho_|xox[baprs]-|eyJ[A-Za-z0-9_-]{10}|AKIA[0-9A-Z]{12}|-----BEGIN)/;

export class ChainError extends Error {
  constructor(code, message, extra = {}) { super(message); this.code = code; this.extra = extra; }
}

function sha256(s) { return createHash('sha256').update(s).digest('hex'); }
const IDENTIFIER = /^[A-Za-z0-9][A-Za-z0-9._:/-]{0,319}$/;
const FIELDS = ['turn_id', 'chain_id', 'seq', 'seat', 'kind', 'parent', 'body', 'body_sha256', 'prev_sha256', 'ts'].sort();

function identifier(value, name) {
  if (typeof value !== 'string' || !IDENTIFIER.test(value)) throw new ChainError('invalid_identifier', `${name} must be a bounded identifier`);
}

// Recursive, lossless JSON canonicalization. The former replacer array filtered
// nested keys, leaving nested values unhashed and absent from secret checks.
function canon(value, ancestors = new Set()) {
  if (value === null) return 'null';
  if (typeof value === 'string' || typeof value === 'boolean') return JSON.stringify(value);
  if (typeof value === 'number' && Number.isFinite(value)) return JSON.stringify(value);
  if (typeof value !== 'object') throw new ChainError('invalid_body', 'body must contain only finite JSON values');
  if (ancestors.has(value)) throw new ChainError('invalid_body', 'cyclic body is not JSON');
  const array = Array.isArray(value);
  if (!array && Object.getPrototypeOf(value) !== Object.prototype && Object.getPrototypeOf(value) !== null) {
    throw new ChainError('invalid_body', 'body objects must be plain JSON objects');
  }
  const descriptors = Object.getOwnPropertyDescriptors(value);
  const keys = Reflect.ownKeys(descriptors).filter(key => !(array && key === 'length'));
  if (keys.some(key => typeof key !== 'string' || !descriptors[key].enumerable || !('value' in descriptors[key]))) {
    throw new ChainError('invalid_body', 'body must not contain symbols, accessors, or hidden fields');
  }
  if (array && (keys.length !== value.length || keys.some((key, i) => key !== String(i)))) {
    throw new ChainError('invalid_body', 'body arrays must be dense without extra properties');
  }
  ancestors.add(value);
  try {
    return array
      ? '[' + keys.map(key => canon(descriptors[key].value, ancestors)).join(',') + ']'
      : '{' + keys.sort().map(key => JSON.stringify(key) + ':' + canon(descriptors[key].value, ancestors)).join(',') + '}';
  } finally { ancestors.delete(value); }
}

function copy(record) { return record === null ? null : JSON.parse(JSON.stringify(record)); }

function checkedBody(body) {
  const encoded = canon(body);
  if (SECRETISH.test(encoded)) throw new ChainError('secret_in_body', 'turn body contains a secret-looking value');
  return encoded;
}

export class PairChain {
  constructor(chain_id) {
    identifier(chain_id, 'chain_id');
    this.chain_id = chain_id;
    this.turns = [];
    this.halted = false;
  }

  _bodyHash(body) { return sha256(canon(body)); }

  // Append a turn. Enforces: contiguous seq, hash-chain link, single writer per seq,
  // worker-only receipts, no secrets in body, and halt finality.
  append(turn) {
    if (!turn || typeof turn !== 'object' || Array.isArray(turn)) throw new ChainError('invalid_turn', 'turn must be an object');
    const { seat, kind, body = null, parent = null, turn_id = null, ts = null } = turn;
    if (this.halted) throw new ChainError('halted', 'chain is halted; start a new chain_id');
    if (!VALID_SEATS.has(seat)) throw new ChainError('bad_seat', 'unknown seat');
    if (!VALID_KINDS.has(kind)) throw new ChainError('bad_kind', 'unknown kind');
    if (Object.hasOwn(turn, 'body') && turn.body === undefined) throw new ChainError('invalid_body', 'undefined body is not JSON');
    if (kind === 'receipt' && seat !== 'worker') {
      throw new ChainError('not_executor', 'only seat=worker may write an executed receipt');
    }
    const bodyStr = checkedBody(body);

    const seq = this.turns.length;
    const prev_sha256 = seq === 0 ? EMPTY_SHA : this.turns[seq - 1].body_sha256;
    const id = turn_id ?? `${this.chain_id}:${seq}`;
    identifier(id, 'turn_id');
    if (this.turns.some(turn => turn.turn_id === id)) throw new ChainError('duplicate_turn', 'turn_id already exists');
    if (parent !== null && (typeof parent !== 'string' || !this.turns.some(turn => turn.turn_id === parent))) {
      throw new ChainError('invalid_parent', 'parent must reference an earlier turn_id');
    }
    const timestamp = ts ?? Date.now();
    if (!Number.isSafeInteger(timestamp) || timestamp < 0) throw new ChainError('invalid_timestamp', 'ts must be a nonnegative safe integer');
    const body_sha256 = sha256(bodyStr);
    const rec = {
      turn_id: id,
      chain_id: this.chain_id, seq, seat, kind, parent,
      body: JSON.parse(bodyStr), body_sha256, prev_sha256, ts: timestamp,
    };
    this.turns.push(rec);
    if (kind === 'halt') this.halted = true;
    return copy(rec);
  }

  // Replay from records (e.g. read back from the repo). Verifies seq contiguity and
  // the hash chain; returns {ok, break_at, reason}.
  static verify(records) {
    if (!Array.isArray(records)) throw new ChainError('invalid_records', 'records must be an array');
    let prev = EMPTY_SHA;
    let chain = null;
    const ids = new Set();
    for (let i = 0; i < records.length; i++) {
      const r = records[i];
      if (!r || typeof r !== 'object' || Array.isArray(r)) return { ok: false, break_at: i, reason: 'invalid turn record' };
      try { canon(r); } catch (error) {
        if (!(error instanceof ChainError)) throw error;
        return { ok: false, break_at: i, reason: 'invalid JSON turn record' };
      }
      if (Object.keys(r).sort().join('|') !== FIELDS.join('|')) return { ok: false, break_at: i, reason: 'invalid turn fields' };
      try {
        identifier(r.chain_id, 'chain_id'); identifier(r.turn_id, 'turn_id');
        if (chain === null) chain = r.chain_id;
        if (r.chain_id !== chain) return { ok: false, break_at: i, reason: 'mixed chain IDs' };
        if (ids.has(r.turn_id)) return { ok: false, break_at: i, reason: 'duplicate turn ID' };
        if (r.parent !== null && (typeof r.parent !== 'string' || !ids.has(r.parent))) return { ok: false, break_at: i, reason: 'invalid parent reference' };
        checkedBody(r.body);
      } catch (error) {
        if (!(error instanceof ChainError)) throw error;
        return { ok: false, break_at: i, reason: error.message };
      }
      if (!VALID_SEATS.has(r.seat)) return { ok: false, break_at: i, reason: 'unknown seat' };
      if (!VALID_KINDS.has(r.kind)) return { ok: false, break_at: i, reason: 'unknown kind' };
      if (!Number.isSafeInteger(r.ts) || r.ts < 0) return { ok: false, break_at: i, reason: 'invalid timestamp' };
      if (r.seq !== i) return { ok: false, break_at: i, reason: `seq ${r.seq} != expected ${i}` };
      if (r.prev_sha256 !== prev) return { ok: false, break_at: i, reason: 'hash-chain break' };
      if (r.kind === 'receipt' && r.seat !== 'worker') return { ok: false, break_at: i, reason: 'non-worker receipt' };
      const expect = sha256(canon(r.body));
      if (r.body_sha256 !== expect) return { ok: false, break_at: i, reason: 'body hash mismatch' };
      prev = r.body_sha256;
      ids.add(r.turn_id);
      if (r.kind === 'halt' && i !== records.length - 1) return { ok: false, break_at: i + 1, reason: 'turn after halt' };
    }
    return { ok: true, length: records.length };
  }

  records() { return this.turns.map(copy); }
  head() { return this.turns.length ? copy(this.turns[this.turns.length - 1]) : null; }
}

export default { CONTRACT, PairChain, ChainError, SEATS, KINDS };
