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
10. Before relying on external claims, pass `protocols/research-gate.md`. Search snippets are discovery only; implementation requires grade A or B evidence.
11. If research contradicts the active plan, stop, mark it BLOCKED, preserve work without merge/deploy, and switch to the corrected path inside the authorized scope.

Machine-readable policy: `.council/duty-policy.json`.

At the start of every Baseline task, before proposing an action, run `npm run entry` from the repository root (or `node scripts/context-entry.mjs` if npm is unavailable), read its complete output, then verify dated claims against live sources. If entry exits nonzero, repair the missing files before continuing. This procedure loads bounded context only; it does not grant authority over every source named in the briefing.
