# ADR-0001: Governed event-driven monorepo terminology

- Status: Proposed
- Date: 2026-09-17
- Scope: Platformula.ONE BaseLine
- Decision type: Architecture and naming

## Context

BaseLine is more than a passive source tree, but calling the repository itself a “reactive repository” creates two errors:

1. In current software practice, “reactive repository” commonly means a non-blocking database repository interface.
2. A file or runtime event must never imply permission to mutate canonical state.

The architecture therefore separates event response, policy decision, execution, verification, and canonicalization.

## Decision

Use the following current architecture class:

> **Governed event-driven monorepo control plane**

Use the following target category only after its operational properties are qualified:

> **Governed reactive monorepo**

The house-qualified working identity is **Platformula.ONE BaseLine**. Plain **BaseLine** is the internal chassis name, not a claim of exclusive rights in the generic word “baseline.”

## Naming stack

| Term | Role | Authority |
| --- | --- | --- |
| Platformula.ONE | House brand and product umbrella | None by name |
| BaseLine | Canonical development chassis and system-of-record interface | Holds canonical state; does not decide policy |
| Reactive Central Sentry | Signal correlation, risk context, admission enforcement, quarantine/hold | No grant, execution, verification, or canonical-write authority |
| Logic Lattice | Policy decision point | Sole issuer of signed execution and commit grants |
| Synchronization Governor | Epoch, concurrency, phase, queue, retry, and backpressure controller | Cannot create policy or widen grants |
| AlphaDroid | Outer admission gate | Admission only; no mutation authority |
| FireDrive | Internal codename for isolated execution runtime | Executes only an exact ExecutionGrant |
| Independent Verifier | Read-only postcondition assurance | PASS, FAIL, or INCONCLUSIVE; no mutation authority |
| BetaDroid | Final canonical commit enforcement gate | Enforces an exact CommitGrant; cannot broaden it |
| Evidence Ledger | Append-only decision and evidence record | Records; never decides or executes |
| FabricPAL | Program-Aided Language Model synthesis layer | Produces ProgramSpec proposals only |
| ProPAL | Persistent product/personal harness | Retains context and outcomes; no implicit authority |

## Governed reaction loop

```text
signed signal
  -> Reactive Central Sentry correlation
  -> AlphaDroid admission
  -> proposal / FabricPAL ProgramSpec
  -> Logic Lattice ExecutionGrant
  -> Governor-bound epoch
  -> FireDrive isolated execution
  -> independent verification
  -> Logic Lattice CommitGrant
  -> BetaDroid exact pre-commit enforcement
  -> prepare immutable SignedReceipt candidate
  -> validate receipt signature, evidence bindings, grant, target ref, and expected base state
  -> atomic commit { CanonicalPatch + exact SignedReceipt publication }
  -> post-commit event
```

The receipt candidate is prepared before mutation, but it becomes the authoritative receipt only if the atomic commit succeeds. Any signing, validation, base-state, patch, or publication failure aborts the transaction and leaves canonical state unchanged. Neither BetaDroid nor the Evidence Ledger may substitute, regenerate, or alter the receipt inside the commit.

## Required semantic separations

```text
EVENT != PROPOSAL
PROPOSAL != GRANT
ADMISSION != MUTATION AUTHORITY
EXECUTION AUTHORITY != COMMIT AUTHORITY
EXECUTED != VERIFIED
VERIFIED != CANONICAL
NO RECEIPT != CANONICALIZATION
PATCH COMMIT <=> RECEIPT COMMIT
LOG != EVIDENCE
LOGICAL CENTRALIZATION != SINGLE FAILURE DOMAIN
```

## “Reactive” qualification gate

BaseLine may claim the governed reactive-monorepo category only when evidence demonstrates:

- signed events and replay-safe identifiers;
- bounded queues and backpressure;
- dependency or blast-radius impact analysis;
- fail-closed admission;
- policy-authorized execution and canonical commit;
- isolated execution;
- independent postcondition verification;
- idempotent replay and conflict handling;
- append-only evidence and signed receipts;
- atomic CanonicalPatch commit and exact SignedReceipt publication with rollback on either failure;
- tested recovery and degraded-mode behavior;
- measured responsiveness, resilience, and capacity envelopes.

Until those gates pass, **governed event-driven monorepo control plane** is the accurate designation.

## Public-name constraints

The component words **Baseline**, **FireDrive**, **Sentry**, **Reflex**, **RepoDrive**, and **Reactive Repository** are commercially or technically crowded. They remain internal or descriptive terms. External positioning must be house-qualified under **Platformula.ONE** until formal clearance establishes otherwise.

## Consequences

- Core documentation no longer embeds a future deployment domain in the present product identity.
- Reactive Central Sentry cannot be implemented as policy authority or canonical writer.
- Logic Lattice remains the policy-decision authority.
- FireDrive cannot write canonical refs.
- Models, FabricPAL, and ProPAL remain proposal/context layers.
- The repository can add new execution locations or transports without renaming the core.
