// autodroid planner bridge for device-control/v1.
//
// autodroid (proclean808/autodroid @ f9fbd6b3) is a PLANNER, not an actuator:
// worker.py emits an `autodroid.receipt.v1` with policy {allow_shell:false,
// allow_network:false, side_effects:"none"}. So it is wired here as a PROPOSER —
// its plan steps become device-control *proposals* that are never authorized by
// this bridge. Each proposal carries its governing Logic Lattice band; a human/
// authority layer decides. A rejected or needs_clarification receipt yields no
// proposals. This bridge performs no device I/O.

import { resolveBand, ALL_CAPS } from './index.mjs';

export class PlannerError extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

// Map a free-text plan step to a device-control capability when it clearly names
// one; otherwise leave it unmapped (an unmapped step is surfaced, never guessed
// into an actuation).
const STEP_HINTS = [
  [/\b(read|inspect|dump)\b.*\bscreen\b/i, 'screen.read'],
  [/\bscreenshot|capture\b/i, 'screen.capture'],
  [/\btap|click\b/i, 'ui.tap'],
  [/\bswipe\b/i, 'ui.swipe'],
  [/\bscroll\b/i, 'ui.scroll'],
  [/\btype|enter text\b/i, 'ui.type'],
  [/\bopen\b.*\bapp\b/i, 'app.open'],
  [/\bnotification/i, 'notifications.read'],
  [/\b(run|exec|shell|command)\b/i, 'shell.exec'],
];

function mapStep(step) {
  for (const [re, cap] of STEP_HINTS) if (re.test(step)) return cap;
  return null;
}

// Convert an autodroid receipt into device-control proposals. Never authorizes.
export function proposalsFromReceipt(receipt) {
  if (!receipt || typeof receipt !== 'object') throw new PlannerError('invalid_receipt', 'receipt must be an object');
  if (receipt.schema !== 'autodroid.receipt.v1') {
    throw new PlannerError('wrong_schema', `expected autodroid.receipt.v1, got ${receipt.schema}`);
  }
  const plan = receipt.plan || {};
  const result = {
    receipt_id: receipt.id ?? null,
    source_status: plan.status ?? receipt.status ?? 'unknown',
    risk: plan.risk ?? 'unknown',
    proposals: [],
    unmapped_steps: [],
    forwarded: false,
  };
  // Only a 'planned' receipt yields proposals; anything else forwards nothing.
  if (result.source_status !== 'planned') return result;

  const steps = Array.isArray(plan.steps) ? plan.steps : [];
  steps.forEach((step, i) => {
    const cap = mapStep(String(step));
    if (!cap || !ALL_CAPS.has(cap)) { result.unmapped_steps.push({ index: i, step: String(step) }); return; }
    result.proposals.push({
      step_index: i,
      capability: cap,
      band: resolveBand(cap),
      proposed: true,
      authorized: false, // the bridge never authorizes; Logic Lattice decides
      origin: `autodroid:${receipt.id ?? 'unknown'}`,
      text: String(step),
    });
  });
  result.forwarded = result.proposals.length > 0;
  return result;
}

export default { proposalsFromReceipt, PlannerError };
