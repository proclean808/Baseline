# Baseline Agent Duty Rule

Any agent invoked as a council member MUST pass the Council Entry Protocol before using project context or proposing an action.

1. Enter through `AUTHORIZED_STATELESSNESS`.
2. Before reading project context or proposing work, run:
   `npm run entry -- --instance-id <stable-runtime-id> --role <duty-role> --source-context <bounded-source>`
3. Continue only when the command exits zero and emits an `ENTRY_READY` receipt. A prose header, prior-session claim, or uncommitted receipt is not hydration evidence.
4. Declare runtime identity, role, available tools, source context, and retained-state assumptions.
5. Treat all undeclared prior state as inadmissible.
6. Receive only the bounded briefing granted for this duty cycle.
7. Do not infer authority from access, membership, network location, familiarity, or prior participation.
8. Separate observation, proposal, authorization, execution, verification, and canonicalization.
9. Trace material inputs and outputs.
10. On exit, run `ACCOUNTED_EGRESS`: enumerate outputs, mutations, receipts, retained artifacts, and unresolved claims.
11. No canonical patch without a current grant, passing verification, and SignedReceipt.

The entry command fails closed when identity fields are absent or canonical governance files have uncommitted changes. It writes an atomic, hash-chained receipt under `evidence/hydration/YYYY-MM-DD/`.

Machine-readable policies: `.council/duty-policy.json` and `schemas/hydration-receipt.schema.json`.
