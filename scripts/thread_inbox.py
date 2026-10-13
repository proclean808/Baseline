#!/usr/bin/env python3
"""Private, offline ChatGPT export inbox and explicitly selected seat primers."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import time
import zipfile

MAX_BYTES = 512 * 1024 * 1024
PART = re.compile(r"conversations(?:_\d+)?\.json$")
SEAT = re.compile(r"[a-zA-Z0-9_-]{1,64}$")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".pending-")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def load(path):
    """Read JSON payloads only, never extract arbitrary ZIP entries."""
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("source exceeds size limit")
    source_hash = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            source_hash.update(chunk)
    payloads = []
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            entries = [e for e in archive.infolist() if PART.fullmatch(Path(e.filename).name)]
            if not entries:
                raise ValueError("not a ChatGPT export: no conversation JSON")
            if len({e.filename for e in entries}) != len(entries):
                raise ValueError("duplicate ZIP entry")
            if sum(e.file_size for e in entries) > MAX_BYTES:
                raise ValueError("uncompressed JSON exceeds size limit")
            for entry in sorted(entries, key=lambda e: e.filename):
                with archive.open(entry) as stream:
                    data = stream.read(MAX_BYTES + 1)
                if len(data) > MAX_BYTES:
                    raise ValueError("JSON exceeds size limit")
                payloads.append(data)
    else:
        payloads = [path.read_bytes()]
    conversations = []
    for data in payloads:
        value = json.loads(data)
        if not isinstance(value, list):
            raise ValueError("expected list of conversations")
        conversations.extend(value)
    ids = set()
    for conv in conversations:
        if not isinstance(conv, dict):
            raise ValueError("invalid conversation object")
        cid = conv.get("id") or conv.get("conversation_id")
        if not isinstance(cid, str) or not cid or cid in ids:
            raise ValueError("missing or duplicate conversation ID")
        ids.add(cid)
        mapping = conv.get("mapping")
        if not isinstance(mapping, dict):
            raise ValueError("missing conversation graph")
        if conv.get("current_node") is not None and not isinstance(conv["current_node"], str):
            raise ValueError("invalid selected node")
        for nid, node in mapping.items():
            if not isinstance(node, dict):
                raise ValueError("invalid graph node")
            if node.get("message") is not None and not isinstance(node["message"], dict):
                raise ValueError("invalid graph message")
            parent = node.get("parent")
            if parent is not None and (not isinstance(parent, str) or parent not in mapping):
                raise ValueError("graph references missing parent")
        done = set()
        for start in mapping:
            trail = set()
            current = start
            while current is not None and current not in done:
                if current in trail:
                    raise ValueError("graph ancestry cycle")
                trail.add(current)
                current = mapping[current].get("parent")
            done.update(trail)
    return conversations, source_hash.hexdigest()


def text_content(message):
    content = message.get("content") or {}
    if not isinstance(content, dict):
        return "[structured content retained in raw snapshot]"
    parts = content.get("parts") or []
    if not isinstance(parts, list):
        return "[structured content retained in raw snapshot]"
    return "\n".join(p if isinstance(p, str) else "[non-text part retained in raw snapshot]" for p in parts)


def timestamp(message):
    value = message.get("create_time")
    return value if isinstance(value, (float, int)) and math.isfinite(value) else float("inf")


def primer(conv, digest, max_messages=40, max_chars=24000):
    """Only the selected ancestry, when exported; never merge alternate answers."""
    mapping = conv["mapping"]
    selected = conv.get("current_node")
    nodes = []
    warning = None
    if selected in mapping:
        seen = set()
        while selected is not None:
            if selected in seen:
                raise ValueError("conversation graph contains ancestry cycle")
            seen.add(selected)
            node = mapping[selected]
            nodes.append((selected, node))
            selected = node.get("parent")
        nodes.reverse()
    else:
        warning = "No valid current_node: chronological alternatives included with parent IDs; selection unknown."
        nodes = sorted(mapping.items(), key=lambda item: (timestamp(item[1].get("message") or {}), item[0]))
    messages = [(nid, node) for nid, node in nodes if isinstance(node.get("message"), dict)]
    messages = messages[-max_messages:]
    budget = max_chars
    bounded = []
    for nid, node in reversed(messages):
        message = node["message"]
        text = text_content(message)
        used = min(len(text), budget)
        bounded.append({"node_id": nid, "parent_id": node.get("parent"),
                        "message_id": message.get("id"), "created_at": message.get("create_time"),
                        "role": message.get("author", {}).get("role") if isinstance(message.get("author"), dict) else None,
                        "text": text[:used], "truncated": used < len(text)})
        budget -= used
        if budget <= 0:
            break
    return {"schema": "threadlocker.primer.v1", "authority": "context_only",
            "conversation_id": conv.get("id") or conv.get("conversation_id"),
            "snapshot_sha256": digest, "current_node": conv.get("current_node"),
            "selection_warning": warning, "total_graph_nodes": len(mapping),
            "primary_path_message_count": len([1 for _, n in nodes if isinstance(n.get("message"), dict)]),
            "messages": list(reversed(bounded)), "includes_all_content": False}


def connect(state):
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(state, 0o700)
    db = sqlite3.connect(state / "index.sqlite3")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS sources (digest TEXT PRIMARY KEY, imported_at REAL, conversations INTEGER);
    CREATE TABLE IF NOT EXISTS snapshots (digest TEXT PRIMARY KEY, conversation_id TEXT, imported_at REAL, nodes INTEGER);
    CREATE TABLE IF NOT EXISTS latest_received (conversation_id TEXT PRIMARY KEY, digest TEXT);
    """)
    os.chmod(state / "index.sqlite3", 0o600)
    return db


def ingest(path, state, db, selections, seats, max_messages, max_chars):
    before = path.stat()
    conversations, source_digest = load(path)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError("source still changing")
    duplicate = db.execute("SELECT 1 FROM sources WHERE digest=?", (source_digest,)).fetchone() is not None
    imported = 0
    now = time.time()
    if not duplicate:
        with db:
            for conv in conversations:
                data = canonical(conv)
                digest = sha(data)
                # Validate selected ancestry before committing any index changes.
                primer(conv, digest, max_messages, max_chars)
                atomic(state / "snapshots" / (digest + ".json"), data)
                cid = conv.get("id") or conv.get("conversation_id")
                db.execute("INSERT OR IGNORE INTO snapshots VALUES (?, ?, ?, ?)", (digest, cid, now, len(conv["mapping"])))
                db.execute("INSERT OR REPLACE INTO latest_received VALUES (?, ?)", (cid, digest))
                imported += 1
            db.execute("INSERT INTO sources VALUES (?, ?, ?)", (source_digest, now, len(conversations)))
    distributed = distribute(state, db, selections, seats, max_messages, max_chars)
    return {"source_sha256": source_digest, "duplicate": duplicate, "imported_conversations": imported,
            "distributed_primers": distributed}


def distribute(state, db, selections, seats, max_messages, max_chars):
    count = 0
    for cid in selections:
        row = db.execute("SELECT digest FROM latest_received WHERE conversation_id=?", (cid,)).fetchone()
        if not row:
            continue
        digest = row[0]
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError("invalid snapshot digest in index")
        raw = (state / "snapshots" / (digest + ".json")).read_bytes()
        if sha(raw) != digest:
            raise ValueError("snapshot integrity failure")
        conv = json.loads(raw)
        data = canonical(primer(conv, digest, max_messages, max_chars))
        name = sha(cid.encode()) + ".json"
        for seat in seats:
            atomic(state / "seats" / seat / "context" / name, data)
            count += 1
    return count


def scan(inbox, state, db, args, stable=None):
    results = []
    processed = getattr(args, "_processed", {})
    args._processed = processed
    for path in sorted(inbox.iterdir()):
        if not path.is_file() or path.is_symlink() or (path.suffix.lower() != ".zip" and not PART.fullmatch(path.name)):
            continue
        stat = path.stat()
        signature = (stat.st_size, stat.st_mtime_ns)
        if stable is not None:
            previous = stable.get(str(path))
            stable[str(path)] = signature
            if previous != signature:
                continue
            if processed.get(str(path)) == signature:
                continue
        try:
            result = ingest(path, state, db, args.conversation, args.seat, args.max_messages, args.max_chars)
            results.append(result)
            processed[str(path)] = signature
        except (ValueError, OSError, zipfile.BadZipFile, RuntimeError) as exc:
            # Do not echo private filenames, titles, messages, or JSON parse fragments.
            results.append({"error": type(exc).__name__, "candidate_sha256": sha(str(path).encode())})
    return results


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inbox", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--conversation", action="append", default=[], help="Explicit conversation ID to share locally")
    parser.add_argument("--seat", action="append", default=[], help="Local seat label; no model process is launched")
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--interval", type=float, default=10)
    parser.add_argument("--max-messages", type=int, default=40)
    parser.add_argument("--max-chars", type=int, default=24000)
    args = parser.parse_args()
    if args.interval < 1 or args.max_messages < 1 or args.max_chars < 1:
        parser.error("limits must be positive; interval at least 1 second")
    if any(not SEAT.fullmatch(seat) for seat in args.seat):
        parser.error("seat labels must be simple identifiers")
    if args.seat and not args.conversation:
        parser.error("distribution requires explicit --conversation selection")
    if not args.inbox.is_dir():
        parser.error("inbox is unavailable")
    if args.state.is_symlink() or args.state.resolve() == args.inbox.resolve():
        parser.error("state must be a separate private directory")
    db = connect(args.state)
    lock = open(args.state / ".lock", "a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    stable = {} if args.watch else None
    try:
        while True:
            results = scan(args.inbox, args.state, db, args, stable)
            atomic(args.state / "last_scan.json", canonical({"at": time.time(), "results": results}))
            print(json.dumps({"scanned": len(results), "imported": sum(r.get("imported_conversations", 0) for r in results),
                              "errors": sum("error" in r for r in results),
                              "distributed": sum(r.get("distributed_primers", 0) for r in results)}), flush=True)
            if not args.watch:
                return 1 if any("error" in r for r in results) else 0
            time.sleep(args.interval)
    finally:
        db.close()
        lock.close()


if __name__ == "__main__":
    raise SystemExit(main())
