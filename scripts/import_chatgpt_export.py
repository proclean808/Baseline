#!/usr/bin/env python3
"""Import an official ChatGPT conversations.json or export ZIP into local JSONL."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile

MAX_JSON_BYTES = 512 * 1024 * 1024

def load_export(path):
    path = Path(path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            entries = [e for e in archive.infolist() if Path(e.filename).name == "conversations.json"]
            if len(entries) != 1:
                raise ValueError("ZIP must contain exactly one conversations.json")
            entry = entries[0]
            if entry.file_size > MAX_JSON_BYTES:
                raise ValueError("conversations.json exceeds 512 MiB")
            payload = archive.read(entry)
    else:
        if path.stat().st_size > MAX_JSON_BYTES:
            raise ValueError("conversations.json exceeds 512 MiB")
        payload = path.read_bytes()
    conversations = json.loads(payload)
    if not isinstance(conversations, list):
        raise ValueError("Expected a list of conversations")
    return conversations, hashlib.sha256(payload).hexdigest()

def export_rows(conversations):
    for conversation in conversations:
        if not isinstance(conversation, dict):
            continue
        conversation_id = conversation.get("id") or conversation.get("conversation_id")
        if not conversation_id:
            continue
        mapping = conversation.get("mapping") or {}
        if not isinstance(mapping, dict):
            continue
        for node_id, node in mapping.items():
            if not isinstance(node, dict):
                continue
            message = node.get("message")
            if not isinstance(message, dict):
                continue
            author = message.get("author") or {}
            content = message.get("content") or {}
            yield {
                "source": "chatgpt_official_export",
                "conversation_id": conversation_id,
                "conversation_title": conversation.get("title"),
                "conversation_created_at": conversation.get("create_time"),
                "message_id": message.get("id") or node_id,
                "parent_id": node.get("parent"),
                "role": author.get("role") if isinstance(author, dict) else None,
                "created_at": message.get("create_time"),
                "content": content,
                "metadata": message.get("metadata") or {},
            }

def write_atomic(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".threadlocker-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            for row in rows:
                output.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            output.flush()
            os.fsync(output.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="ChatGPT export ZIP or conversations.json")
    parser.add_argument("--output", type=Path, required=True, help="Private local JSONL output")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output must differ")
    conversations, digest = load_export(args.input)
    rows = list(export_rows(conversations))
    ids = {(row["conversation_id"], row["message_id"]) for row in rows}
    if len(ids) != len(rows):
        parser.error("duplicate conversation/message IDs in export")
    write_atomic(args.output, rows)
    print(json.dumps({"conversations": len(conversations), "messages": len(rows),
                      "source_sha256": digest, "output": str(args.output)}))

if __name__ == "__main__":
    main()
