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

## Mandatory session hydration (all Baseline CLI agents)

At the beginning of every new session or resumed duty cycle in this repository, make the entry declarations above and establish the bounded duty grant. Then run `python3 scripts/agent-entry.py --agent YOUR_AGENT_ID`. This single command pulls Git with fast-forward only, loads the current `state/briefing.json`, and reads the mailbox addressed to that agent. Record the Git HEAD and observation receipt IDs in your entry declaration. If pull or briefing fails, declare the context stale and stop before proposing or acting. Re-read after another agent publishes an update. Never treat an open model conversation as automatically synchronized with Git.

The instruction files are entry hooks; the repo is the external state. An agent that did not load the current briefing has not passed the Baseline entry gate. Publishing a proposal or observation still does not grant execution or canonical authority.

## Bounded assignment and duty trace

`state/assignments.json` supplies each registered agent with a role, today's task, skills to apply, knowledge paths, and explicit external memory references. The entry command returns that assignment, targeted mailbox, and up to 20 prior trace events for that agent. Check the listed sources before acting; the assignment does not grant execution. After each material phase record a self-reported event with `python3 scripts/agent-trace.py record --agent YOUR_AGENT_ID --task TASK_ID --phase OBSERVE --summary "what happened" --evidence PATH_OR_RECEIPT`. Use phase names in `.council/duty-policy.json`. Publish receipts through the repo transport. Run `python3 scripts/agent-trace.py board` to refresh `state/trace-board.html`. The trace board is evidence navigation, not a verification or authorization gate.
