#!/usr/bin/env python3
"""Append-only history for commands captured by the mobile assistant.

This records text and routing metadata only. It does not transcribe binary audio,
execute a command, or grant an agent authority to act.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from uuid import uuid4

REPO = Path(__file__).resolve().parents[1]
HISTORY = REPO / "state" / "tap-history"
ID = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
SOURCES = ("voice", "tap", "share")
STATUSES = ("CAPTURED_NOT_EXECUTED", "ROUTED_PENDING", "COMPLETED", "FAILED", "CANCELLED")


def checked(value, label):
    if not ID.fullmatch(value):
        raise SystemExit("Invalid " + label + " (use 1-64 letters, numbers, '.', '_' or '-')")
    return value


def all_records():
    records = []
    for path in HISTORY.glob("*.json"):
        item = json.loads(path.read_text(encoding="utf-8"))
        if item.get("schema") == "baseline.tap-history.v1":
            records.append(item)
    return sorted(records, key=lambda x: (x["captured_at"], x["id"]))


def capture(args):
    text = args.command_text.strip()
    if not text or len(text) > 2000:
        raise SystemExit("Command text must contain 1-2000 characters")
    record = {
        "schema": "baseline.tap-history.v1",
        "id": uuid4().hex,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "source": args.source,
        "device": checked(args.device, "device ID"),
        "agent": checked(args.agent, "agent ID"),
        "command": text,
        "status": "CAPTURED_NOT_EXECUTED",
        "execution_authority": "NONE",
    }
    HISTORY.mkdir(parents=True, exist_ok=True)
    target = HISTORY / (record["id"] + ".json")
    with target.open("x", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"id": record["id"], "path": "state/tap-history/" + target.name,
                      "status": record["status"]}))


def show(args):
    records = all_records()
    if args.device:
        records = [r for r in records if r["device"] == args.device]
    if args.agent:
        records = [r for r in records if r["agent"] == args.agent]
    if args.limit:
        records = records[-args.limit:]
    print(json.dumps(records, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description="TapHistory mobile command receipt log")
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("capture", help="record command text; does not execute it")
    add.add_argument("--source", choices=SOURCES, required=True)
    add.add_argument("--device", required=True, help="for example S25 or S26")
    add.add_argument("--agent", required=True, help="assigned agent/model route")
    add.add_argument("--command-text", required=True)
    listing = sub.add_parser("list", help="show persisted command receipts")
    listing.add_argument("--device")
    listing.add_argument("--agent")
    listing.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.action == "capture":
        capture(args)
    else:
        if args.limit is not None and args.limit < 1:
            parser.error("--limit must be at least 1")
        show(args)


if __name__ == "__main__":
    main()
