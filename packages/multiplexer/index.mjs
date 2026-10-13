// multiplexer/v1 — session registry and route recorder.
//
// Routes many independent model/app/browser sessions through one surface WITHOUT
// collapsing identity, context, credentials, or authority. This module performs
// no network I/O and holds no secrets: a session carries a credential *reference*
// (a handle), never a secret value. It is a router and an audit boundary. It
// cannot authorize anything — `route()` only records and relays a message an
// authority layer already permitted; authority never transfers between sessions.

import contract from './contract.json' with { type: 'json' };

export const CONTRACT = contract.contract;
const SECRETISH = /^(sk-|ghp_|gho_|xox|eyJ|AKIA|-----BEGIN)/;

export class MuxError extends Error {
  constructor(code, message, extra = {}) { super(message); this.code = code; this.extra = extra; }
}

export class Multiplexer {
  constructor() {
    this.sessions = new Map();   // session_id -> record
    this.journal = [];           // ordered route + lifecycle records
  }

  _log(entry) { this.journal.push({ ...entry, seq: this.journal.length, ts: Date.now() }); return entry; }

  // CHECK_IN: open/register a session. Grants observation of this session only.
  checkIn(input) {
    for (const f of ['session_id', 'principal', 'model_or_app', 'credential_ref', 'declared_scope']) {
      if (!(f in input)) throw new MuxError('invalid_checkin', `missing ${f}`);
    }
    if (SECRETISH.test(String(input.credential_ref))) {
      throw new MuxError('secret_in_record', 'credential_ref looks like a raw secret; pass a handle');
    }
    if (this.sessions.has(input.session_id) && this.sessions.get(input.session_id).state === 'open') {
      throw new MuxError('duplicate_session', `${input.session_id} already checked in`);
    }
    const rec = {
      session_id: input.session_id,
      principal: input.principal,
      model_or_app: input.model_or_app,
      credential_ref: input.credential_ref, // a handle, never a secret
      declared_scope: input.declared_scope,
      state: 'open',
      authority: 'NONE_UNTIL_GRANTED',
      routes_emitted: 0,
      routes_received: 0,
    };
    this.sessions.set(input.session_id, rec);
    this._log({ kind: 'CHECK_IN', session_id: rec.session_id, principal: rec.principal, model_or_app: rec.model_or_app });
    return { ...rec };
  }

  // Record+relay one route. Does NOT authorize: `authorized` must already be true,
  // decided by the caller's authority layer. Authority is never inferred here and
  // never transfers from `from` to `to`.
  route({ from, to, kind, payload = null, correlation_id = null, authorized = false }) {
    const src = this.sessions.get(from);
    const dst = this.sessions.get(to);
    if (!src || src.state !== 'open') throw new MuxError('unknown_source', `source ${from} not open`);
    if (!dst || dst.state !== 'open') throw new MuxError('unknown_target', `target ${to} not open`);
    if (!kind) throw new MuxError('invalid_route', 'route kind required');
    for (const s of collectStrings(payload)) {
      if (SECRETISH.test(s)) throw new MuxError('secret_in_payload', 'route payload contains a secret-looking value');
    }
    const cid = correlation_id ?? `rt-${this.journal.length}-${from}->${to}`;
    const delivered = authorized === true;
    src.routes_emitted += 1;
    if (delivered) dst.routes_received += 1;
    this._log({
      kind: 'ROUTE', correlation_id: cid, from, to, route_kind: kind,
      authorized: delivered,
      // authority is observed, never conferred: a route cannot move it sideways
      delivery: delivered ? 'DELIVERED' : 'HELD_UNAUTHORIZED',
    });
    return { correlation_id: cid, from, to, kind, delivered,
      note: delivered ? null : 'held: no prior authorization supplied; multiplexer cannot grant it' };
  }

  // CHECK_OUT: account for the session on exit, mirroring ACCOUNTED_EGRESS.
  checkOut(session_id, egress = {}) {
    const rec = this.sessions.get(session_id);
    if (!rec || rec.state !== 'open') throw new MuxError('unknown_session', `${session_id} not open`);
    rec.state = 'closed';
    const record = {
      session_id,
      routes_emitted: rec.routes_emitted,
      routes_received: rec.routes_received,
      retained_context: egress.retained_context ?? 'none_declared',
      unresolved: egress.unresolved ?? [],
    };
    this._log({ kind: 'CHECK_OUT', ...record });
    return record;
  }

  openSessions() { return [...this.sessions.values()].filter((s) => s.state === 'open').map((s) => ({ ...s })); }
  trace() { return [...this.journal]; }
}

function* collectStrings(v) {
  if (typeof v === 'string') yield v;
  else if (Array.isArray(v)) for (const x of v) yield* collectStrings(x);
  else if (v && typeof v === 'object') for (const k of Object.keys(v)) { yield k; yield* collectStrings(v[k]); }
}

export default { CONTRACT, Multiplexer, MuxError };
