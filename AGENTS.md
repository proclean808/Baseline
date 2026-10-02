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

## Mandatory thread opening and hydration

For **every new thread or resumed work session that touches Baseline**, every agent follows this entry gate before giving substantive project guidance:

1. Start the first user-facing response with `THREAD OPENED: YYYY-MM-DD HH:mm:ss TZ`, using the exact opening time exposed by the runtime in the user's timezone. Do not reconstruct an earlier timestamp from the current clock. If the opening time is unavailable, label it `UNKNOWN`.
2. Read the current checkout's `README.md`, `AGENTS.md`, `.council/duty-policy.json`, `protocols/COUNCIL_ENTRY_EXIT.md`, and `evidence/ledger/README.md`.
3. Read task-relevant canonical files from the current checkout. Do not substitute chat recollection, Library search snippets, or another repository for these files.
4. Resolve the current Git HEAD with `git rev-parse HEAD`. Run `npm run thread:enter -- --opened-at <exact-ISO-8601-with-offset> --repo-commit <40-character-current-HEAD-SHA> --session-id <runtime-session-id> --actor <agent-id> --role <assigned-role> --runtime <runtime-name> --tool <tool-name> --source <task-relevant-repo-path>` with one `--tool` per available tool and one `--source` per additional file actually read. The command writes an ENTRY event to `evidence/ledger/events/YYYY/MM/YYYY-MM-DD.jsonl`, binding the supplied opening time, current Git HEAD, and SHA-256 digests of the baseline and task-specific source files.
5. If the checkout, required sources, or exact thread opening time cannot be established, record the missing field as `BLOCKED` or `UNKNOWN` and say so. Never claim hydration or durable persistence without the corresponding receipt and Git persistence evidence.

The opening timestamp identifies the conversation; the receipt timestamp identifies when the entry was recorded. They are separate fields. A local ledger write is pending until it has passed the repository's authorization, verification, SignedReceipt, and persistence process.
