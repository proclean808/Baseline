# Private export inbox and seat context

`scripts/thread_inbox.py` consumes already downloaded official ChatGPT exports. It does not request exports, scrape accounts, fetch attachments, call models, launch seats, inspect hidden reasoning, or bypass blocked content. It uses Python's standard library and works with Termux Python without desktop dependencies.

## Intake

The existing `import_chatgpt_export.py` remains available unchanged. The new inbox supports `conversations.json` and `conversations_<number>.json` inside ZIPs when they contain the same list-of-conversations graph schema. Numbered support is schema-based, not an upstream promise that every export uses that filename. Other provider formats remain unsupported.

Raw conversation objects are retained unmodified as content-addressed snapshots. Null-message nodes, IDs, parent/child links, alternative branches, metadata and `current_node` are preserved. SQLite records every imported revision and the latest received snapshot per conversation. Latest received is an ingestion-order fact, not a claim that a later download has newer conversation content. Historical snapshots remain available when an older export is ingested afterward.

Watch mode requires identical size/mtime over two polls before ingesting; successful unchanged files are then skipped. A read whose size/mtime changes is rejected. ZIP entries are read directly and never extracted. Corrupt inputs, duplicate conversation IDs, missing parents and graph cycles are rejected without committing the source to the index. A failed transaction can leave an unindexed content-addressed raw snapshot; its contents never become selected context. Receipts log counts and hashes without message text or account titles.

Run intake once on either phone, using its local repository path:

```bash
python3 scripts/thread_inbox.py \
  --inbox "$HOME/storage/downloads" \
  --state "$HOME/.local/share/baseline/threadlocker"
```

State and private files are created with permissions 0700/0600. Keep this state outside Git, cloud drives and shared Android storage. Existing downloaded inputs remain in their original location. Unrelated ZIP files produce an error count and remain untouched; create a dedicated inbox to eliminate that noise. This command does not authorize transfer of private account exports to another system.

## Local distribution

Sharing requires explicit conversation IDs and seat labels. For example, add `--conversation CONVERSATION_ID --seat seat-1 --seat seat-2 --seat seat-3 --seat seat-4 --seat seat-5 --watch` to the command. No whole-account context is automatically sent to seats. The five labels identify local context folders; they are not five running AI instances. Any actual model execution needs a separately configured runtime and credentials.

Each selected conversation gets identical JSON primers under `seats/<seat>/context/<hash-of-conversation-id>.json`. Before distribution, raw snapshot bytes must match their indexed SHA-256; tampering refuses new output. Primers include snapshot SHA-256 and node/parent IDs. With a valid `current_node`, only its ancestor path is included, so regenerated alternatives are not presented as consecutive responses. Unknown selection produces an explicit warning and chronological alternatives tagged with parent IDs. Primers default to the most recent 40 path messages and 24,000 text characters. Structured content and older messages remain in raw snapshots; the primer declares its incomplete coverage. No synthesized or hidden reasoning is supplied.

The process lock prevents concurrent watchers sharing one state directory. A CLI caller must read `last_scan.json` and counts to distinguish an empty inbox, invalid files, and successful ingestion. Watch mode stays in the foreground; this module does not install an unverified Android boot service. Stop it with Ctrl+C. Android may suspend Termux; foreground notification/wake lock and service supervision are a separate operational concern.

## Verification and availability

`python3 -m unittest discover -s tests -p thread_inbox_test.py -v` exercises branch selection, complete raw graph retention, all five identical local primers, permissions, repeat intake/revision retention, ZIP traversal safety, numbered parts, graph failure, stable polling, and context size limits. `tests/thread-inbox.test.mjs` integrates these checks with the repository's Node test runner.

OpenAI's official export instructions were checked on 2026-10-13: [Exporting ChatGPT history and data](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data). Eligible personal plans support account export; managed Business/Enterprise/Healthcare workspaces use organization-managed data access. Arrival can take up to seven days; download links expire after 24 hours. There is no live account-history synchronization claim here. S25 connectivity, real export availability, and running-model consumption require separate target evidence.
