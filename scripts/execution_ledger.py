#!/usr/bin/env python3
"""Private local evidence metadata; no command execution, grants, or model internals.

Hashes detect edits relative to a retained head hash. They are not signatures and
cannot detect a complete rewrite or suffix deletion without an external anchor.
Phase labels are actor assertions, not authorization or independent verification.
"""
import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import uuid

PHASES = frozenset({"OBSERVED", "PROPOSED", "AUTHORIZED", "EXECUTED", "VERIFIED", "BLOCKED", "FAILED"})
ZERO = "0" * 64
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
FIELDS = {"schema", "event_id", "actor_id", "task_id", "phase", "parent", "seq", "timestamp", "prev_hash", "evidence", "hash"}


class LedgerError(ValueError):
    pass


def identifier(value, name):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise LedgerError(f"Invalid {name}: use a nonempty identifier, maximum 128 characters")
    return value


def event_uuid(value):
    try:
        if not isinstance(value, str) or str(uuid.UUID(value)) != value:
            raise ValueError
    except (ValueError, AttributeError):
        raise LedgerError("Invalid event UUID") from None


def digest(event):
    data = {k: v for k, v in event.items() if k != "hash"}
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def evidence_digest(path):
    """Hash regular-file bytes without copying them into the ledger."""
    target = Path(path).expanduser().absolute()
    fd = os.open(target, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise LedgerError("Evidence must be a regular file")
        value = hashlib.sha256()
        while chunk := os.read(fd, 1024 * 1024):
            value.update(chunk)
        return {"path": str(target), "sha256": value.hexdigest()}
    finally:
        os.close(fd)


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise LedgerError("Duplicate JSON field")
        result[key] = value
    return result


def validate(data, expected_head=None, check_evidence=False):
    events = []
    known = set()
    previous = ZERO
    if data and not data.endswith(b"\n"):
        raise LedgerError("Incomplete ledger record")
    for line in data.splitlines():
        try:
            event = json.loads(line, object_pairs_hook=no_duplicate_keys)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise LedgerError("Invalid ledger JSON") from exc
        if not isinstance(event, dict) or set(event) != FIELDS:
            raise LedgerError("Unexpected ledger fields")
        if event["schema"] != "baseline.execution-evidence.v1":
            raise LedgerError("Unsupported schema")
        identifier(event["actor_id"], "actor_id")
        identifier(event["task_id"], "task_id")
        event_uuid(event["event_id"])
        if event["event_id"] in known:
            raise LedgerError("Duplicate event ID")
        if not isinstance(event["phase"], str) or event["phase"] not in PHASES:
            raise LedgerError("Invalid phase")
        if type(event["seq"]) is not int or event["seq"] != len(events) + 1:
            raise LedgerError("Sequence mismatch")
        if event["prev_hash"] != previous:
            raise LedgerError("Hash chain mismatch")
        if event["parent"] is not None and (not isinstance(event["parent"], str) or event["parent"] not in known):
            raise LedgerError("Parent must reference an earlier event")
        timestamp = event["timestamp"]
        try:
            if not isinstance(timestamp, str) or not timestamp.endswith("Z"):
                raise ValueError
            parsed = dt.datetime.fromisoformat(timestamp[:-1] + "+00:00")
            if parsed.utcoffset() != dt.timedelta(0):
                raise ValueError
        except (TypeError, ValueError):
            raise LedgerError("Invalid UTC timestamp") from None
        evidence = event["evidence"]
        if evidence is not None:
            if not isinstance(evidence, dict) or set(evidence) != {"path", "sha256"}:
                raise LedgerError("Invalid evidence fields")
            if not isinstance(evidence["path"], str) or not Path(evidence["path"]).is_absolute():
                raise LedgerError("Evidence path must be absolute")
            if not isinstance(evidence["sha256"], str) or not HEX.fullmatch(evidence["sha256"]):
                raise LedgerError("Invalid evidence digest")
            if check_evidence and evidence_digest(evidence["path"]) != evidence:
                raise LedgerError("Evidence bytes changed")
        if not isinstance(event["hash"], str) or not HEX.fullmatch(event["hash"]) or event["hash"] != digest(event):
            raise LedgerError("Record digest mismatch")
        known.add(event["event_id"])
        previous = event["hash"]
        events.append(event)
    if expected_head is not None:
        if not isinstance(expected_head, str) or not HEX.fullmatch(expected_head):
            raise LedgerError("Invalid expected head hash")
        if expected_head != previous:
            raise LedgerError("Expected head mismatch")
    return events


def private_file(directory_fd, name, create):
    flags = os.O_RDWR | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0)
    if create:
        flags |= os.O_CREAT
    fd = os.open(name, flags, 0o600, dir_fd=directory_fd)
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        os.close(fd)
        raise LedgerError("Ledger state must be regular files without hard links")
    if create:
        os.fchmod(fd, 0o600)
    elif stat.S_IMODE(info.st_mode) != 0o600:
        os.close(fd)
        raise LedgerError("Ledger file permissions must be 0600")
    return fd


@contextlib.contextmanager
def locked_file(state_dir, create):
    directory = Path(state_dir).expanduser().absolute()
    if create:
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0))
    lock_fd = ledger_fd = None
    try:
        if create:
            os.fchmod(directory_fd, 0o700)
        elif stat.S_IMODE(os.fstat(directory_fd).st_mode) != 0o700:
            raise LedgerError("State directory permissions must be 0700")
        lock_fd = private_file(directory_fd, ".lock", create)
        fcntl.flock(lock_fd, fcntl.LOCK_EX if create else fcntl.LOCK_SH)
        ledger_fd = private_file(directory_fd, "events.jsonl", create)
        yield ledger_fd
    finally:
        if ledger_fd is not None:
            os.close(ledger_fd)
        if lock_fd is not None:
            os.close(lock_fd)
        os.close(directory_fd)


def read_bytes(fd):
    os.lseek(fd, 0, os.SEEK_SET)
    chunks = []
    while chunk := os.read(fd, 1024 * 1024):
        chunks.append(chunk)
    return b"".join(chunks)


def record(state_dir, actor, task, phase, parent=None, evidence_path=None):
    identifier(actor, "actor_id")
    identifier(task, "task_id")
    if not isinstance(phase, str) or phase not in PHASES:
        raise LedgerError("Invalid phase")
    if parent is not None:
        event_uuid(parent)
    evidence = evidence_digest(evidence_path) if evidence_path is not None else None
    with locked_file(state_dir, True) as fd:
        events = validate(read_bytes(fd))
        if parent is not None and not any(event["event_id"] == parent for event in events):
            raise LedgerError("Parent must reference an earlier event")
        event = {
            "schema": "baseline.execution-evidence.v1",
            "event_id": str(uuid.uuid4()), "actor_id": actor, "task_id": task,
            "phase": phase, "parent": parent, "seq": len(events) + 1,
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
            "prev_hash": events[-1]["hash"] if events else ZERO, "evidence": evidence,
        }
        event["hash"] = digest(event)
        pending = json.dumps(event, sort_keys=True, separators=(",", ":")).encode() + b"\n"
        os.lseek(fd, 0, os.SEEK_END)
        while pending:
            written = os.write(fd, pending)
            if written <= 0:
                raise LedgerError("Append failed")
            pending = pending[written:]
        os.fsync(fd)
    return event


def verify(state_dir, expected_head=None, check_evidence=False):
    with locked_file(state_dir, False) as fd:
        events = validate(read_bytes(fd), expected_head, check_evidence)
    return {"status": "CHAIN_VALID", "event_count": len(events),
            "head_hash": events[-1]["hash"] if events else ZERO,
            "evidence_checked": check_evidence, "authenticated": False,
            "authorization_verified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, default=Path.home() / ".local/share/baseline/private/execution-evidence")
    commands = parser.add_subparsers(dest="operation", required=True)
    append = commands.add_parser("record")
    append.add_argument("--actor", required=True)
    append.add_argument("--task", required=True)
    append.add_argument("--phase", required=True, choices=sorted(PHASES))
    append.add_argument("--parent")
    append.add_argument("--evidence-path", type=Path)
    check = commands.add_parser("verify")
    check.add_argument("--expected-head")
    check.add_argument("--check-evidence", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.operation == "record":
            event = record(args.state_dir, args.actor, args.task, args.phase, args.parent, args.evidence_path)
            result = {"status": "RECORDED", "event_id": event["event_id"], "seq": event["seq"], "head_hash": event["hash"], "authenticated": False}
        else:
            result = verify(args.state_dir, args.expected_head, args.check_evidence)
    except (LedgerError, OSError) as exc:
        print(f"LEDGER_FAILED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
