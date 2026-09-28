#!/usr/bin/env python3
"""Parse one authorized email into an idempotent Baseline task envelope."""
import argparse
import email
from email import policy
from email.utils import parseaddr
import hashlib
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone

REPO = Path(__file__).resolve().parents[1]
TASKS = REPO / "state" / "tasks"
SUBJECT = re.compile(r"^\[BASELINE WAKE\]\s*(.+)$", re.I)
MAX_BYTES = 256_000


def ingest(raw, approved, verified):
    if len(raw) > MAX_BYTES:
        raise SystemExit("REJECTED: message exceeds limit")
    msg = email.message_from_bytes(raw, policy=policy.default)
    sender = parseaddr(msg.get("From", ""))[1].casefold()
    if verified.casefold() != approved.casefold() or sender != verified.casefold():
        raise SystemExit("REJECTED: sender not verified and approved")
    match = SUBJECT.match(str(msg.get("Subject", "")))
    if not match:
        raise SystemExit("REJECTED: subject lacks [BASELINE WAKE]")
    body = msg.get_body(preferencelist=("plain",))
    if body is None or body.get_content_disposition() == "attachment":
        raise SystemExit("REJECTED: no plain text instruction")
    instructions = body.get_content().strip()
    if not instructions or len(instructions) > 50_000:
        raise SystemExit("REJECTED: invalid instruction length")
    source_hash = hashlib.sha256(raw).hexdigest()
    message_id = str(msg.get("Message-ID", "")).strip()
    task_id = hashlib.sha256((message_id or source_hash).encode()).hexdigest()[:32]
    task = {"schema": "baseline.wake-task.v1", "id": task_id,
            "status": "QUEUED_UNAUTHORIZED", "source": "email",
            "source_sha256": source_hash, "message_id": message_id,
            "sender": sender, "title": match.group(1).strip()[:200],
            "instructions": instructions,
            "received_at": datetime.now(timezone.utc).isoformat(),
            "briefing": "state/briefing.json",
            "entry_protocol": "protocols/COUNCIL_ENTRY_EXIT.md"}
    TASKS.mkdir(parents=True, exist_ok=True)
    path = TASKS / (task_id + ".json")
    try:
        with path.open("x", encoding="utf-8") as f:
            json.dump(task, f, sort_keys=True, indent=2)
            f.write("\n")
    except FileExistsError:
        existing = json.loads(path.read_text())
        if existing["source_sha256"] != source_hash:
            raise SystemExit("REJECTED: Message-ID collision with different content")
        print("DUPLICATE", path.relative_to(REPO))
        return
    print("QUEUED", path.relative_to(REPO))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--approved-sender", required=True)
    p.add_argument("--verified-sender", required=True,
                   help="Authenticated sender supplied by a trusted mail receiver")
    p.add_argument("--file", type=Path, help="RFC822 .eml; default is stdin")
    a = p.parse_args()
    ingest(a.file.read_bytes() if a.file else sys.stdin.buffer.read(),
           a.approved_sender, a.verified_sender)


if __name__ == "__main__":
    main()
