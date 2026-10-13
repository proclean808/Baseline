// voice-control/v1 — STT front of the control plane.
//
// Transcribes an audio span to text with a confidence and FAILS CLOSED: only a
// status=ok transcript at or above the confidence floor is forwardable to an
// intent layer. Everything else forwards nothing. This module performs no device
// actuation and holds no credentials; a transcript is an observation, not a
// command and not an authorization.

import contract from './contract.json' with { type: 'json' };

export const CONTRACT = contract.contract;
export const DEFAULT_FLOOR = contract.fail_closed.default_floor;

export class VoiceError extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

export function validateSttAdapter(a) {
  for (const f of ['adapter_id', 'engine', 'offline', 'license', 'models', 'transcribe']) {
    if (!(f in a)) throw new VoiceError('invalid_adapter', `stt adapter missing ${f}`);
  }
  if (typeof a.transcribe !== 'function') throw new VoiceError('invalid_adapter', 'transcribe must be a function');
  return { adapter_id: a.adapter_id, engine: a.engine, offline: !!a.offline, license: a.license };
}

function normalize(adapter, request_id, raw) {
  const r = raw && typeof raw === 'object' ? raw : {};
  let status = ['ok', 'low_confidence', 'empty', 'failed', 'unknown'].includes(r.status) ? r.status : 'unknown';
  const text = typeof r.text === 'string' ? r.text : '';
  const confidence = typeof r.confidence === 'number' ? r.confidence : null;
  if (status === 'ok' && (!text || text.trim() === '')) status = 'empty';
  return {
    adapter_id: adapter.adapter_id, request_id, status, text,
    confidence, lang: r.lang ?? null, ms: typeof r.ms === 'number' ? r.ms : null,
    error: r.error ?? null,
  };
}

// Transcribe one audio span and apply the fail-closed gate. Returns the STT
// result plus `forwardable` (only true for ok >= floor) and the `transcript`
// that an intent layer may use (null unless forwardable).
export async function transcribe(adapter, audio, opts = {}) {
  validateSttAdapter(adapter);
  const floor = typeof opts.floor === 'number' ? opts.floor : DEFAULT_FLOOR;
  const request_id = opts.request_id ?? `${adapter.adapter_id}:stt:${Date.now()}`;
  let raw;
  try {
    raw = await adapter.transcribe({ audio, request_id });
  } catch (err) {
    raw = { status: 'failed', error: String(err && err.message ? err.message : err) };
  }
  const res = normalize(adapter, request_id, raw);
  let forwardable = false;
  if (res.status === 'ok') {
    if (res.confidence === null || res.confidence < floor) {
      res.status = 'low_confidence'; // unknown confidence fails toward closed
    } else {
      forwardable = true;
    }
  }
  return { ...res, floor, forwardable, transcript: forwardable ? res.text : null };
}

export default { CONTRACT, DEFAULT_FLOOR, validateSttAdapter, transcribe, VoiceError };
