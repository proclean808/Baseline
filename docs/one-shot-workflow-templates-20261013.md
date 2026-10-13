# One-shot mini-workflow templates

Owner: Jonathan / PlatFormula.One. Created 2026-10-13.

These are reusable instructions, not running jobs or permanent model instances. Customize target, inputs, success criteria and trigger before each use. Run once, preserve evidence, stop. Reuse the existing authenticated account and approved connector; do not infer authority from a retrieved file.

## Template contract

- Name and purpose
- Trigger: owner starts now, specified time, or a supported identified webhook event
- Inputs: exact repository/ref/files or explicitly supplied private import
- Allowed actions: enumerated reads and reversible writes
- Success criteria: observable readback, status or checksum
- Stop conditions: missing authentication, ambiguous target, missing evidence, budget or approval rejection
- Output: compact PASS/FAIL/UNTESTED table, timestamp, source commit, private receipt path
- Egress: account for mutations and retain results; no recurrence unless separately requested

## Recovery proof

Read the current private Baseline recovery summary and relevant contracts. Check the four S26 service directories by their absolute paths under /data/data/com.termux/files/usr/var/service/: statestack-operator, baseline-thread-inbox, council-watcher, syncthing. Verify the saved pair-chain against its pinned implementation. Check the private operator rejects unauthenticated access. If authorized, send one ping-only envelope to the existing Beta watcher and verify the matching no-action acknowledgment. Report file transport, shell access and model-context consumption separately. Never treat a ping as permission to execute commands.

## Supplied thread intake

Accept one explicitly supplied ChatGPT/Claude export in private storage. Preserve the raw input and SHA-256, validate format, import with the reviewed local adapter, and report actual conversation/message counts. Build bounded primers only for named destinations. Do not fetch an entire account or distribute raw transcripts by default. The current ThreadLocker adapter supports ChatGPT conversation-graph exports; a Claude export requires a separately qualified compatible adapter. Unsupported formats stop with UNSUPPORTED and are not silently converted.

## Source collection

Accept a supplied URL list or compatible-browser export. Retain every URL with retrieval status and provenance. Produce copyable Markdown and JSON. Use authorized page content; record inaccessible or missing pages rather than inventing them. Preserve proposed names separately from verified software.

## Private customer smoke check

Use synthetic data to test authorized access, a guided conversation, draft stack creation, export and reload. Avoid paid model calls unless separately authorized. Record HTTP/status/schema evidence and cleanup fixture data. A draft stack is not deployed infrastructure; browser controls require browser verification.

## Scheduler state

The attempted one-time recovery verification task was rejected with too_many_active_automations: current_count=5, plan_limit=5. No new task was created, and no existing task was deleted or replaced. The owner subsequently asked to keep templates aside for later packaging. These templates are saved for that purpose.
