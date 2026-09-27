# ThreadLocker: ChatGPT export importer

Import an official ChatGPT data export ZIP, or its `conversations.json`, into a local JSONL file. It preserves the message graph through `message_id` and `parent_id`, including branches, non-text content structures, roles, timestamps, and source metadata. It does not infer which branch was shown in the UI.

```bash
python3 scripts/import_chatgpt_export.py ~/Downloads/chatgpt-export.zip --output ./private/threadlocker/messages.jsonl
```

The output is private local data. The repository ignores `private/`; do not commit export ZIPs, messages, credentials, or attachments. The importer does not call ChatGPT or fetch history. Request a ChatGPT data export in account settings and supply the resulting file. It reports a SHA-256 of the source JSON and row counts for reconciliation. This first pass does not ingest attachments or other providers. Run it again to atomically replace the output from the supplied export.
