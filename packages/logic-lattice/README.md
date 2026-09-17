# Logic Lattice

Logic Lattice is BaseLine’s policy-decision authority.

It deterministically normalizes a proposed action for policy evaluation and evaluates identity, delegation, capability scope, transitive composition risk, freshness, preconditions, approvals, reversibility, idempotency, conflicts, execution binding, and evidence requirements.

It may deny a request or issue a signed, scoped, expiring grant. It does not execute, verify, or canonicalize mutations.

Two grant classes remain distinct:

- **ExecutionGrant** — permits one bound executor to perform one bounded program against an isolated target.
- **CommitGrant** — permits one verified result to be applied to one target ref from one expected base state.

`EXECUTION AUTHORITY != COMMIT AUTHORITY`

`REACHABLE != AUTHORIZED != EXECUTED != ACCEPTED`

A proposer cannot self-authorize. An executor cannot self-verify. A verifier cannot canonicalize. No component may widen or roll a grant forward implicitly.
