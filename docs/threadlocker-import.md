# ThreadLocker: ChatGPT export importer

The importer reads an **official ChatGPT account export ZIP** containing exactly one `conversations.json`, or that JSON file itself. It does not download history from ChatGPT. It converts the conversation graph into private local JSONL, preserving IDs, parent links, roles, timestamps, and content structures.

## S26 Termux: location and command

1. In the ChatGPT Android app, choose **Settings → Data Controls → Export Data**. When the export email or SMS arrives, download its ZIP on the **S26**. Android ordinarily places it in **Downloads**, exposed to Termux as `$HOME/storage/downloads/` after storage permission is granted.
2. If `~/storage/downloads` does not exist, run `termux-setup-storage` and approve Android's file permission.
3. Locate the exact ZIP filename with `ls -lh ~/storage/downloads/*.zip`. Rename the downloaded official export to `chatgpt-export.zip` using Android Files, or substitute its real name in the command below.
4. Run:

```bash
cd ~/Baseline
python3 scripts/import_chatgpt_export.py "$HOME/storage/downloads/chatgpt-export.zip" --output private/threadlocker/messages.jsonl
```

The ZIP can stay in Downloads. The output is `~/Baseline/private/threadlocker/messages.jsonl`; `private/` is excluded from Git. The command prints conversation and message counts plus a SHA-256 of the source `conversations.json`.

The file named `/storage/emulated/0/Download/ChatGPT-ThreadLocker.zip` observed on the S26 on 2026-09-27 is a small project handoff with `README.md`, `exports/`, `manifests/`, and `sources/`. It has **no `conversations.json`** and is not an input for this importer. Twenty ZIP files in the S26 Downloads folder were checked at top level; none contained `conversations.json`.

Limit: one `conversations.json` up to 512 MiB. Some larger exports use numbered conversation JSON files, which this importer does not yet support. Attachments and other providers are not ingested. Re-running atomically replaces the JSONL output from the specified export.
