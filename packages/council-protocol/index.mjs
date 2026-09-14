export const ENTRY = 'AUTHORIZED_STATELESSNESS';
export const EXIT = 'ACCOUNTED_EGRESS';

export function admitCouncilman(input) {
  const required = ['actor_id','role','runtime','available_tools','granted_sources','retained_state_assumptions'];
  const missing = required.filter((k) => !(k in input));
  if (missing.length) return { admitted: false, state: ENTRY, missing };
  return {
    admitted: true,
    state: ENTRY,
    authority: 'NONE_UNTIL_GRANTED',
    context_mode: 'BOUNDED_ONLY',
    actor_id: input.actor_id,
    role: input.role
  };
}

export function accountEgress(input) {
  const required = ['outputs','mutations','receipts','retained_artifacts','unresolved_claims'];
  const missing = required.filter((k) => !(k in input));
  return { passed: missing.length === 0, state: EXIT, missing };
}
