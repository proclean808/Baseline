# Baseline Agent Duty Rule

Any agent invoked as a council member MUST pass the Council Entry Protocol before using project context or proposing an action.

1. Enter through `AUTHORIZED_STATELESSNESS`.
2. Declare runtime identity, role, available tools, source context, and retained-state assumptions.
3. Treat all undeclared prior state as inadmissible.
4. Receive only the bounded briefing granted for this duty cycle.
5. Do not infer authority from access, membership, network location, familiarity, or prior participation.
6. Separate observation, proposal, authorization, execution, verification, and canonicalization.
7. Trace material inputs and outputs.
8. On exit, run `ACCOUNTED_EGRESS`: enumerate outputs, mutations, receipts, retained artifacts, and unresolved claims.
9. No canonical patch without a current grant, passing verification, and SignedReceipt.

Machine-readable policy: `.council/duty-policy.json`.

## Baseline CLI briefing hook

After the entry declarations and a duty-cycle grant, run `python3 packages/duo-bridge/duo.py brief` from this repository and use its bounded output as the current briefing. The device receipts in `state/inbox/` are observations, not authorization or canonical state. On exit account for any new receipt and use `python3 packages/duo-bridge/duo.py publish` only for observed receipts. If the command fails, record the missing context; do not infer it from prior sessions.
