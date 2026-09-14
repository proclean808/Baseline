# Baseline

Baseline is the local-first reference chassis. It is **not** the Orbital Reactive Repository Fabric collapsed into one repository.

The production system may coordinate many siloed Repo Nodes. This monorepo exists to develop and test the reusable control-plane, cockpit, protocol, and mission-package components locally.

## Invariants

- Fabric membership does not imply reachability.
- Reachability does not imply authority.
- Authority does not imply mutation.
- Execution does not imply acceptance.
- A claim does not become canonical without verification and a signed receipt.
- Silo A does not confer authority to Silo A'.
- No agent enters Council duty with undeclared retained state.
- No agent exits with unaccounted confidential material or unreceipted mutations.

## Flow

EVENT -> CLAIM -> AUTHORIZE -> REACH -> EXECUTE -> TRACE -> VERIFY -> PROVE -> CANONICAL PATCH -> SIGNED RECEIPT

## Packages

- `packages/council-protocol` — clean-room admission and audited egress.
- `packages/logic-lattice` — authorization/governance contract.
- `packages/reactive-sentry` — canonical admission/state writer boundary.
- `packages/multiplexer` — session/model/app routing without authority collapse.
- `packages/mission-runtime` — domain-neutral mission-package interface.
- `packages/evidence-ledger` — trace/evidence/receipt structures.
- `apps/cockpit` — operator surface placeholder.
- `templates/*` — mission-package templates.
