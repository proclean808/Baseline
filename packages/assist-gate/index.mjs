export function emptyAssistGate() {
  return {
    state: 'IDLE',
    request_id: null,
    model_input_open: true,
    model_output_open: true,
    listener_generation: 0,
    last_transition_at: null,
  };
}

function clone(value) {
  return structuredClone(value);
}

function stamp(state, event) {
  state.last_transition_at = event.occurred_at ?? null;
  return state;
}

export function prepareAssistRequest({ trusted_session_id, model_arguments = {} }) {
  if (!trusted_session_id) return { allowed: false, reason: 'TRUSTED_SESSION_REQUIRED' };
  if ('session_id' in model_arguments || 'trusted_session_id' in model_arguments) {
    return { allowed: false, reason: 'MODEL_MAY_NOT_SET_SESSION_ID' };
  }
  return { allowed: true, session_id: trusted_session_id };
}

export function transitionAssistGate(inputState, event) {
  const state = clone(inputState ?? emptyAssistGate());
  if (!event?.type) throw new TypeError('assist event type is required');

  switch (event.type) {
    case 'REQUEST_CONFIRMED':
      if (!event.request_id) throw new TypeError('request_id is required');
      state.state = 'REQUESTED';
      state.request_id = event.request_id;
      state.model_input_open = false;
      state.model_output_open = false;
      return { state: stamp(state, event), action: 'CLOSE_MODEL_GATE' };

    case 'HELPER_ACCEPTED':
      if (state.state !== 'REQUESTED' || event.request_id !== state.request_id) {
        return { state, action: 'IGNORE_NONAUTHORITATIVE_ACCEPT' };
      }
      state.state = 'ACTIVE';
      state.model_input_open = false;
      state.model_output_open = false;
      return { state: stamp(state, event), action: 'KEEP_MODEL_GATE_CLOSED' };

    case 'POLL_FAILURE':
      return { state: stamp(state, event), action: 'FAIL_CLOSED' };

    case 'REQUEST_EXPIRED':
    case 'HELPER_ENDED':
      if (state.state === 'IDLE') return { state, action: 'NOOP' };
      if (event.request_id && event.request_id !== state.request_id) {
        return { state, action: 'IGNORE_MISMATCHED_TERMINAL_EVENT' };
      }
      state.state = 'IDLE';
      state.request_id = null;
      state.model_input_open = true;
      state.model_output_open = true;
      state.listener_generation += 1;
      return { state: stamp(state, event), action: 'OPEN_FRESH_MODEL_GATE' };

    default:
      throw new TypeError(`unknown assist event: ${event.type}`);
  }
}

export function routeAssistMedia(state, media) {
  if (media?.participant_role === 'HELPER') {
    return { inference_allowed: false, reason: 'HELPER_MEDIA_EXCLUDED' };
  }
  if (!state.model_input_open) {
    return { inference_allowed: false, reason: 'HUMAN_ASSIST_GATE_CLOSED' };
  }
  return { inference_allowed: true, reason: 'MODEL_GATE_OPEN' };
}
