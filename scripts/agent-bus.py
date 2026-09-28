#!/usr/bin/env python3
"""Append-only, typed agent mailbox for Baseline. No action execution."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone
from uuid import uuid4

REPO = Path(__file__).resolve().parents[1]
MESSAGES = REPO / "state" / "messages"
RECEIPTS = REPO / "state" / "acks"
ID = re.compile(r"^[a-zA-Z0-9_.-]{1,64}$")


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, sort_keys=True, indent=2)
        f.write("\n")


def parse():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    send = sub.add_parser("send")
    send.add_argument("--from-agent", required=True)
    send.add_argument("--to-agent", required=True)
    send.add_argument("--kind", choices=["Choice", "Score", "Null"], required=True)
    send.add_argument("--value", default="")
    recv = sub.add_parser("inbox")
    recv.add_argument("--agent", required=True)
    ack = sub.add_parser("ack")
    ack.add_argument("--agent", required=True)
    ack.add_argument("--id", required=True)
    return p.parse_args()


def checked(value):
    if not ID.fullmatch(value):
        raise SystemExit("Invalid agent or message ID")
    return value


def send(a):
    sender, target = checked(a.from_agent), checked(a.to_agent)
    if a.kind == "Null" and a.value:
        raise SystemExit("Null must have an empty value")
    if a.kind == "Choice" and (not a.value or len(a.value) > 500):
        raise SystemExit("Choice requires 1–500 characters")
    if a.kind == "Score":
        try:
            score = float(a.value)
        except ValueError as e:
            raise SystemExit("Score must be a number in [0,1]") from e
        if not 0 <= score <= 1:
            raise SystemExit("Score must be in [0,1]")
    else:
        score = None
    mid = uuid4().hex
    body = {"schema": "baseline.agent-message.v1", "id": mid,
            "from": sender, "to": target, "kind": a.kind,
            "value": score if a.kind == "Score" else (a.value if a.kind == "Choice" else None),
            "created_at": now(), "classification": "PROPOSAL_UNAUTHORIZED"}
    save(MESSAGES / (mid + ".json"), body)
    print(json.dumps({"written": "state/messages/" + mid + ".json", "id": mid}))


def inbox(a):
    target = checked(a.agent)
    items = [json.loads(p.read_text()) for p in sorted(MESSAGES.glob("*.json"))]
    print(json.dumps([m for m in items if m.get("to") == target], indent=2))


def ack(a):
    target, mid = checked(a.agent), checked(a.id)
    path = MESSAGES / (mid + ".json")
    if not path.is_file():
        raise SystemExit("Unknown message ID")
    raw = path.read_bytes()
    msg = json.loads(raw)
    if msg["to"] != target:
        raise SystemExit("Message is addressed to another agent")
    rec = {"schema": "baseline.agent-ack.v1", "message_id": mid,
           "agent": target, "message_sha256": hashlib.sha256(raw).hexdigest(),
           "acknowledged_at": now(), "classification": "OBSERVED_UNVERIFIED"}
    out = RECEIPTS / (mid + "-" + target + ".json")
    save(out, rec)
    print(json.dumps({"ack": str(out.relative_to(REPO)), "message_id": mid}))


if __name__ == "__main__":
    args = parse()
    {"send": send, "inbox": inbox, "ack": ack}[args.command](args)
