# Council Entry / Exit Protocol

## Purpose

Create a clean-room duty cycle for stateless or semi-stateful agents so prior context, hidden assumptions, credentials, authority, or agenda cannot silently cross the boundary.

## Entry: AUTHORIZED_STATELESSNESS

The agent is admitted only after declaring:

- actor/runtime identity;
- assigned council role;
- tools/capabilities available this run;
- sources explicitly granted for this run;
- any retained-state assumptions that cannot be proven absent.

Everything else is treated as **inadmissible prior state**.

The Sentry then provides the bounded duty briefing. Access to material does not confer permission to mutate it.

## Duty-cycle separation

`OBSERVE -> PROPOSE -> AUTHORIZE -> EXECUTE -> VERIFY -> CANONICALIZE`

No phase inherits the authority of another phase. A proposer cannot self-authorize; an executor cannot self-verify; verification alone cannot write canonical state.

## Exit: ACCOUNTED_EGRESS

Before leaving the duty cycle, account for:

- outputs produced;
- mutations attempted or completed;
- evidence and receipts generated;
- artifacts retained by the runtime;
- unresolved or stale claims;
- any confidential material copied into a new location.

Anything not accounted for is a failed egress check.

## Security analogy

Entry is a clean-room search: no undeclared baggage crosses inward.
Exit is an assay: no valuable material, authority, provenance, or IP crosses outward without accounting.
