// device-control/v1 — adapter contract, routing resolution, and effect-envelope
// validation for heterogeneous Android device-control donors.
//
// This module is transport-agnostic and performs no device I/O itself. A donor
// adapter is any object satisfying `validateAdapter`; it is driven only through
// `proposeEffect`, which refuses to call an adapter for a capability the adapter
// has not declared, and stamps every result with the routing band that governs
// whether the effect may be accepted downstream (Logic Lattice / Reactive Sentry).

import contract from './contract.json' with { type: 'json' };

export const CONTRACT = contract.contract;
export const OBSERVE = new Set(contract.capabilities.observe);
export const ACTUATE = new Set(contract.capabilities.actuate);
export const ALL_CAPS = new Set([...OBSERVE, ...ACTUATE]);
export const BANDS = contract.routing.bands;
export const FLOORS = contract.routing.mandatory_floors;
const BAND_ORDER = { LOW: 0, INTERMEDIATE: 1, HIGH: 2, PROHIBITED: 3 };

export class ContractError extends Error {
  constructor(code, message, extra = {}) {
    super(message);
    this.code = code;
    this.extra = extra;
  }
}

// An adapter declares what it genuinely implements. A capability outside ALL_CAPS
// is rejected here so a donor cannot widen the surface by asserting its own.
export function validateAdapter(adapter) {
  for (const f of ['adapter_id', 'donor', 'transport', 'supports', 'probe']) {
    if (!(f in adapter)) throw new ContractError('invalid_adapter', `adapter missing ${f}`);
  }
  if (!Array.isArray(adapter.supports) || adapter.supports.length === 0) {
    throw new ContractError('invalid_adapter', 'supports must be a non-empty array');
  }
  const unknown = adapter.supports.filter((c) => !ALL_CAPS.has(c));
  if (unknown.length) throw new ContractError('invalid_adapter', 'undeclared capabilities', { unknown });
  if (typeof adapter.invoke !== 'function') {
    throw new ContractError('invalid_adapter', 'adapter.invoke must be a function');
  }
  return { adapter_id: adapter.adapter_id, donor: adapter.donor, supports: [...adapter.supports] };
}

// Resolve the routing band for a capability: the higher (stricter) of the default
// band and any mandatory floor. A floor can only raise, never lower.
export function resolveBand(capability) {
  if (!ALL_CAPS.has(capability)) throw new ContractError('unknown_capability', capability);
  const base = BANDS[capability] ?? 'HIGH';
  const floor = FLOORS[capability];
  if (!floor) return base;
  return BAND_ORDER[floor] > BAND_ORDER[base] ? floor : base;
}

function normalizeEnvelope(capability, adapter, request_id, raw) {
  const e = raw && typeof raw === 'object' ? raw : {};
  const status = ['ok', 'denied', 'unsupported', 'failed', 'unknown'].includes(e.status)
    ? e.status : 'unknown';
  // Transport success is not a verified outcome: ok with no stated outcome is unknown.
  let outcome = ['observed', 'actuated', 'refused', 'no_effect', 'unknown'].includes(e.outcome)
    ? e.outcome : 'unknown';
  if (status !== 'ok' && outcome === 'unknown' && status === 'denied') outcome = 'refused';
  return {
    capability,
    adapter_id: adapter.adapter_id,
    request_id,
    status,
    outcome,
    challenge_echo: e.challenge_echo ?? null,
    observed: e.observed ?? null,
    error: e.error ?? null,
    ms: typeof e.ms === 'number' ? e.ms : null,
  };
}

// Drive an adapter for one capability. Does NOT authorize — it attaches the
// governing band and returns a normalized envelope for the authority layer.
export async function proposeEffect(adapter, capability, args = {}, opts = {}) {
  validateAdapter(adapter);
  if (!ALL_CAPS.has(capability)) throw new ContractError('unknown_capability', capability);
  const band = resolveBand(capability);
  const request_id = opts.request_id ?? `${adapter.adapter_id}:${capability}:${Date.now()}`;

  if (!adapter.supports.includes(capability)) {
    return {
      band,
      proposed: true,
      authorized: false,
      envelope: {
        capability, adapter_id: adapter.adapter_id, request_id,
        status: 'unsupported', outcome: 'no_effect',
        challenge_echo: null, observed: null,
        error: `adapter ${adapter.adapter_id} does not declare ${capability}`, ms: 0,
      },
    };
  }

  let raw;
  try {
    raw = await adapter.invoke({ capability, args, request_id, challenge: opts.challenge ?? null });
  } catch (err) {
    raw = { status: 'failed', outcome: 'unknown', error: String(err && err.message ? err.message : err) };
  }
  return {
    band,
    proposed: true,
    authorized: false, // authority is granted elsewhere; never here
    envelope: normalizeEnvelope(capability, adapter, request_id, raw),
  };
}

export default { CONTRACT, validateAdapter, resolveBand, proposeEffect, OBSERVE, ACTUATE, ALL_CAPS };
