# BaseLine

**Platformula.ONE BaseLine** is the local-first, policy-governed monorepo control-plane chassis.

The production system may coordinate many isolated Repo Nodes. This monorepo versions and tests the reusable contracts, policies, governor, council protocol, mission runtime, evidence structures, adapters, and operator surface that those nodes share.

## Architecture class

Current, testable class:

> **Governed event-driven monorepo control plane**

Target category:

> **Governed reactive monorepo**

“Reactive” is earned only when signed repository and runtime events drive bounded impact analysis, fail-closed admission, policy-authorized execution, independent verification, and evidence-backed canonicalization. Event arrival never grants mutation authority.

## Core separation

```text
SIGNAL
  -> CORRELATE
  -> ADMIT
  -> PROPOSE
  -> AUTHORIZE
  -> EXECUTE
  -> VERIFY
  -> COMMIT-GATE
  -> PREPARE-RECEIPT
  -> ATOMIC-COMMIT(PATCH + RECEIPT)
```

- **Reactive Central Sentry** correlates signals and enforces pre-existing admission, quarantine, and hold rules. It cannot create policy, issue grants, execute mutations, verify its own work, or write canonical state.
- **Logic Lattice** is the policy-decision authority. It may issue signed, scoped, expiring execution and commit grants.
- **Synchronization Governor** controls epochs, phase barriers, queues, retries, revocation, and backpressure. It cannot widen a grant.
- **FireDrive** is the internal execution-runtime codename. It executes only a valid grant in an isolated target and cannot write canonical refs.
- **Independent Verifier** observes postconditions without mutation authority.
- **Evidence Ledger** records hash-linked decisions, artifacts, verification results, and receipts. It does not authorize or execute.

## Invariants

- Fabric membership does not imply reachability.
- Reachability does not imply authority.
- Authority does not imply mutation.
- An event does not imply a proposal.
- A proposal does not imply a grant.
- Execution does not imply acceptance.
- Verification does not imply canonicalization.
- A claim does not become canonical without a current commit grant, passing independent verification, and a prepared and validated SignedReceipt committed atomically with the CanonicalPatch.
- CanonicalPatch commit and SignedReceipt publication are one indivisible operation; failure of either commits neither.
- Silo A does not confer authority to Silo A'.
- No agent enters Council duty with undeclared retained state.
- No agent exits with unaccounted confidential material or unreceipted mutations.

## Packages

- `packages/council-protocol` — clean-room admission and audited egress.
- `packages/logic-lattice` — policy decision and signed-grant contract.
- `packages/reactive-sentry` — signal correlation and admission-enforcement boundary.
- `packages/multiplexer` — session/model/app routing without authority collapse.
- `packages/mission-runtime` — domain-neutral mission-package interface.
- `packages/evidence-ledger` — trace, evidence, and receipt structures.
- `apps/cockpit` — operator surface placeholder.
- `templates/*` — mission-package templates.

## PAL layer

- **PAL** — Program-Aided Language Models: models translate intent into a program; a deterministic runtime performs the work.
- **FabricPAL** — program synthesis and planning. Its output is always a proposal.
- **ProPAL** — persistent product harness around interchangeable models, governed project state, execution, verification, and retained outcomes.

See `docs/ADR-0001-governed-event-driven-monorepo.md` for the terminology and authority contract.
