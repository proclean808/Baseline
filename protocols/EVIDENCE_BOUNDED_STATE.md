# Evidence-Bounded State and Human Assist

This is a Baseline-native clean-room protocol derived from observed architectural behavior in the
MEMO NVIDIA Seattle donor frozen at `bf978e7982709fcb2303ae9a678b026c4b9e04b4`.

No upstream implementation code is incorporated here. The donor is reference-only until an
explicit license or permission is verified.

## Boundary

```text
SENSOR / ADAPTER
  -> CANDIDATE CLAIM
  -> VERIFICATION
  -> QUALIFIED OBSERVATION
  -> EVIDENCE STATE PROPOSAL
  -> LOGIC LATTICE AUTHORIZATION
  -> REACTIVE SENTRY COMMIT
  -> EVIDENCE LEDGER RECEIPT
```

A model score, candidate event, transport event, or reducer result is never canonical authority.

## Evidence-state rules

- Candidate observations are immutable inputs.
- Verification must pass before an observation may alter a proposed trusted state.
- Stable identity is required for object-specific mutation.
- Placement and motion events require qualifying evidence.
- Weak, missing, ambiguous, or unverified input is retained for audit but does not overwrite trusted state.
- `last_seen`, `last_confirmed_placement`, and current status are separate facts.
- Pickup/carry invalidates current location while preserving historical placement.
- A transport/session loss is not evidence that a confirmed-at-location object moved.
- A transport/session loss may downgrade an already in-transit object to unknown.
- Duplicate delivery is idempotent.
- Late events rebuild through deterministic timestamp + event-id ordering.
- Reducer output is a proposal only. `canonical=false` is structural, not advisory.

Answer classes are `CONFIRMED`, `HISTORICAL`, `AMBIGUOUS`, and `UNKNOWN`.

## Human-assist gate

```text
IDLE
  -- authoritative request confirmed --> REQUESTED
REQUESTED
  -- helper accepted ---------------> ACTIVE
REQUESTED
  -- expiry ------------------------> IDLE + fresh listener
ACTIVE
  -- helper ended ------------------> IDLE + fresh listener
```

In both `REQUESTED` and `ACTIVE`:

- model-bound audio is closed;
- model-generated audio is closed;
- polling/dependency failure fails closed;
- helper media is excluded from inference;
- the model cannot choose or override trusted session identity.

A mismatched terminal event cannot reopen another request. Reopening creates a fresh listener
generation so stale local subscriptions are not reused.

## Authority mapping

- `packages/evidence-state`: deterministic evidence-state proposals only.
- `packages/assist-gate`: deterministic AI/human handoff gating only.
- Logic Lattice: authorization and policy.
- Reactive Sentry: canonical-state admission.
- Evidence Ledger: receipts and proof.

Neither new package may bypass those boundaries.
