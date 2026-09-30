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


## Required service-summary closure

After any substantive session, update the newest dated file matching `knowledge/operations/service-summary-YYYY-MM-DD.md` before ending duty. Record the actual work performed, attempts and failures, verified outcomes, sources and evidence IDs, current branch/commit/worktree, unresolved items, and the next executable steps. Separate observed facts from user-provided reports, inference, and unknowns. Never attribute an external change to an agent without an action receipt.

Run the relevant validation, append the Evidence Ledger event, commit and push the summary/evidence, then read back the remote commit and confirm the worktree state. The final response must cite the commit and summary path. Hydration selects the newest dated summary and blocks if none exists.

Host limit: Codex and Claude SessionStart hooks perform repo hydration. ChatGPT Work has no repo startup hook exposed in this runtime; at Work entry, explicitly open Baseline and run `node scripts/hydrate.mjs --format=brief` before continuing. No host may claim automatic transcript capture unless it has been implemented and tested.
