const OBSERVATION_ACTIONS = new Set(['PLACE', 'PICK_UP', 'CARRY', 'SEEN']);
const LIFECYCLE_ACTIONS = new Set(['TRACK_LOST', 'SESSION_ENDED']);

export function emptyEvidenceState() {
  return {
    status: 'UNKNOWN',
    current_location: null,
    last_confirmed_placement: null,
    last_seen: null,
    processed_idempotency_keys: [],
    history: [],
    flags: [],
  };
}

function clone(value) {
  return structuredClone(value);
}

function stableIdentity(event) {
  return event.identity_status === 'STABLE';
}

function qualifyingEvidence(event) {
  return event.evidence_status === 'QUALIFYING';
}

function verified(event) {
  return event.verification_status === 'PASS';
}

function eventOrder(a, b) {
  const ta = Date.parse(a.occurred_at);
  const tb = Date.parse(b.occurred_at);
  if (!Number.isFinite(ta) || !Number.isFinite(tb)) {
    throw new TypeError('occurred_at must be an ISO-8601 timestamp');
  }
  return ta - tb || String(a.event_id).localeCompare(String(b.event_id));
}

function validateEvent(event) {
  const required = ['event_id', 'idempotency_key', 'action', 'occurred_at'];
  const missing = required.filter((key) => !event?.[key]);
  if (missing.length) throw new TypeError(`missing required event fields: ${missing.join(',')}`);
  if (!OBSERVATION_ACTIONS.has(event.action) && !LIFECYCLE_ACTIONS.has(event.action)) {
    throw new TypeError(`unknown evidence action: ${event.action}`);
  }
  eventOrder(event, event);
}

function recordHistory(state, event, disposition, reason) {
  state.history.push({
    event_id: event.event_id,
    idempotency_key: event.idempotency_key,
    action: event.action,
    occurred_at: event.occurred_at,
    disposition,
    reason,
  });
}

function rejectObservation(state, event) {
  if (!verified(event)) {
    recordHistory(state, event, 'RETAINED_NOT_PROMOTED', 'VERIFICATION_NOT_PASS');
    state.flags.push({ event_id: event.event_id, code: 'UNVERIFIED' });
    return true;
  }
  if (!stableIdentity(event)) {
    recordHistory(state, event, 'RETAINED_NOT_PROMOTED', 'IDENTITY_NOT_STABLE');
    state.flags.push({ event_id: event.event_id, code: 'IDENTITY_AMBIGUOUS' });
    return true;
  }
  if (event.action !== 'SEEN' && !qualifyingEvidence(event)) {
    recordHistory(state, event, 'RETAINED_NOT_PROMOTED', 'EVIDENCE_NOT_QUALIFYING');
    state.flags.push({ event_id: event.event_id, code: 'EVIDENCE_WEAK_OR_MISSING' });
    return true;
  }
  return false;
}

export function reduceEvidenceEvent(inputState, event) {
  validateEvent(event);
  const state = clone(inputState ?? emptyEvidenceState());

  if (state.processed_idempotency_keys.includes(event.idempotency_key)) {
    return { state, disposition: 'DUPLICATE_IGNORED', canonical: false };
  }
  state.processed_idempotency_keys.push(event.idempotency_key);

  if (OBSERVATION_ACTIONS.has(event.action) && rejectObservation(state, event)) {
    return { state, disposition: 'RETAINED_NOT_PROMOTED', canonical: false };
  }

  switch (event.action) {
    case 'PLACE': {
      if (!event.location || typeof event.location !== 'object') {
        recordHistory(state, event, 'RETAINED_NOT_PROMOTED', 'LOCATION_MISSING');
        state.flags.push({ event_id: event.event_id, code: 'LOCATION_MISSING' });
        return { state, disposition: 'RETAINED_NOT_PROMOTED', canonical: false };
      }
      const placement = {
        event_id: event.event_id,
        occurred_at: event.occurred_at,
        location: clone(event.location),
        evidence_ref: event.evidence_ref ?? null,
      };
      state.status = 'CONFIRMED_AT_LOCATION';
      state.current_location = clone(event.location);
      state.last_confirmed_placement = placement;
      state.last_seen = { event_id: event.event_id, occurred_at: event.occurred_at };
      recordHistory(state, event, 'STATE_PROPOSED', 'QUALIFIED_PLACEMENT');
      break;
    }
    case 'PICK_UP':
    case 'CARRY':
      state.status = 'IN_TRANSIT';
      state.current_location = null;
      state.last_seen = { event_id: event.event_id, occurred_at: event.occurred_at };
      recordHistory(state, event, 'STATE_PROPOSED', 'QUALIFIED_MOTION');
      break;
    case 'SEEN':
      state.last_seen = { event_id: event.event_id, occurred_at: event.occurred_at };
      recordHistory(state, event, 'STATE_PROPOSED', 'QUALIFIED_SIGHTING');
      break;
    case 'TRACK_LOST':
    case 'SESSION_ENDED':
      if (event.lifecycle_authority !== 'AUTHORIZED') {
        recordHistory(state, event, 'RETAINED_NOT_PROMOTED', 'LIFECYCLE_NOT_AUTHORIZED');
        state.flags.push({ event_id: event.event_id, code: 'UNAUTHORIZED_LIFECYCLE' });
        return { state, disposition: 'RETAINED_NOT_PROMOTED', canonical: false };
      }
      if (state.status === 'IN_TRANSIT') {
        state.status = 'UNKNOWN';
        state.current_location = null;
        recordHistory(state, event, 'STATE_PROPOSED', 'IN_TRANSIT_LIFECYCLE_LOSS');
      } else {
        recordHistory(state, event, 'NO_STATE_CHANGE', 'TRANSPORT_LOSS_IS_NOT_MOVEMENT_EVIDENCE');
      }
      break;
  }

  return { state, disposition: 'STATE_PROPOSED', canonical: false };
}

export function rebuildEvidenceState(events, seed = emptyEvidenceState()) {
  const ordered = [...events].sort(eventOrder);
  let state = clone(seed);
  for (const event of ordered) state = reduceEvidenceEvent(state, event).state;
  return { state, canonical: false, ordered_event_ids: ordered.map((event) => event.event_id) };
}

export function classifyEvidenceAnswer(state) {
  if (state.status === 'CONFIRMED_AT_LOCATION' && state.current_location) {
    return { class: 'CONFIRMED', location: clone(state.current_location) };
  }
  if (state.status === 'IN_TRANSIT') return { class: 'UNKNOWN', location: null };
  if (state.flags.some((flag) => flag.code === 'IDENTITY_AMBIGUOUS')) {
    return { class: 'AMBIGUOUS', location: null };
  }
  if (state.last_confirmed_placement) {
    return {
      class: 'HISTORICAL',
      location: clone(state.last_confirmed_placement.location),
      occurred_at: state.last_confirmed_placement.occurred_at,
    };
  }
  return { class: 'UNKNOWN', location: null };
}
