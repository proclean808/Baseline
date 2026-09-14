const LIMITS = Object.freeze({ NEUTRAL: 0, FIRST: 1, SECOND: 3, THIRD: 6, FOURTH: 12 });
const ORDER = Object.freeze(['NEUTRAL','FIRST','SECOND','THIRD','FOURTH']);

export function preflight(agent) {
  const required = [
    'council_admitted','grant_valid','capability_declared','context_within_budget',
    'latency_within_envelope','queue_within_envelope','verification_capacity_available'
  ];
  const failed = required.filter((k) => agent?.[k] !== true);
  return { passed: failed.length === 0, failed };
}

export function canJoin({ gear, activeAgents, agent }) {
  if (!(gear in LIMITS)) return { allowed: false, reason: 'UNKNOWN_GEAR' };
  const check = preflight(agent);
  if (!check.passed) return { allowed: false, reason: 'PREFLIGHT_FAILED', failed: check.failed };
  if (activeAgents >= LIMITS[gear]) return { allowed: false, reason: 'GEAR_CAPACITY' };
  return { allowed: true };
}

export function governTransition({ currentGear, requestedGear, health }) {
  if (!(currentGear in LIMITS) || !(requestedGear in LIMITS)) {
    return { accepted: false, gear: 'NEUTRAL', reason: 'UNKNOWN_GEAR' };
  }

  const faults = [
    ['queue_pressure', health?.queue_pressure],
    ['latency_breach', health?.latency_breach],
    ['verification_lag', health?.verification_lag],
    ['stale_context', health?.stale_context],
    ['agent_desync', health?.agent_desync],
    ['error_rate_breach', health?.error_rate_breach]
  ].filter(([,v]) => v === true).map(([k]) => k);

  if (faults.length) {
    const current = ORDER.indexOf(currentGear);
    const downshifted = ORDER[Math.max(0, current - 1)];
    return { accepted: true, gear: downshifted, reason: 'AUTOMATIC_DOWNSHIFT', faults };
  }

  const current = ORDER.indexOf(currentGear);
  const requested = ORDER.indexOf(requestedGear);
  if (requested > current) {
    const ready = health?.all_active_agents_synced === true &&
      health?.backpressure_clear === true &&
      health?.verification_headroom_positive === true;
    if (!ready) return { accepted: false, gear: currentGear, reason: 'UPSHIFT_BLOCKED' };
  }

  return { accepted: true, gear: requestedGear, reason: 'TRANSITION_OK' };
}

export function mutationAllowed(gear) {
  return gear === 'THIRD' || gear === 'FOURTH';
}

export const GEAR_LIMITS = LIMITS;
