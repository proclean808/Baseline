# MEMO donor qualification

Upstream: `NadChern/nvidia_hack_seattle`

Frozen reference: `bf978e7982709fcb2303ae9a678b026c4b9e04b4`

## Why it is in the donor registry

MEMO is a useful architectural donor for Baseline because it separates model inference from authoritative state. The upstream design uses structured application memory, deterministic guards, evidence-bounded object state, explicit human-assist handoff, and local-first multimodal services.

## Admission decision

**QUALIFIED AS REFERENCE-ONLY.**

No root `LICENSE` file was present when qualified. Therefore:

- no upstream implementation code is vendored into Baseline;
- no upstream source is modified or redistributed here;
- the repository is used for architecture inspection, interface comparison, and test-pattern extraction only;
- any future code-level adoption requires an explicit license or permission record.

## Candidate primitives to reimplement behind Baseline contracts

1. Evidence-bounded state reducer: perception output is candidate evidence, not canonical state.
2. Object-state semantics: confirmed, historical, ambiguous, unknown.
3. AI/human handoff state machine: suspend model ingest during trusted-person assistance and reacquire with a fresh subscription.
4. Media/session boundary: device identity and room/session authority stay outside model control.
5. Fixture-first validation: exercise media, APIs, failure handling, and contracts without silently invoking hosted models.
6. Hardware compatibility gate: record exact model revisions, runtime stack, memory pressure, latency, and coexistence before admission.

## Baseline boundary

MEMO remains a donor. Logic Lattice remains the authority plane; Reactive Sentry remains canonical admission; Evidence Ledger remains the proof surface. No donor component receives implicit authority.
