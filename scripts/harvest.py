#!/usr/bin/env python3
"""Baseline local-first donor inventory harness. No third-party dependencies."""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "resources" / "inventory"
CATALOG = INVENTORY / "catalog.jsonl"


def canonical_url(value: str) -> str:
    p = urlsplit(value.strip())
    host = (p.hostname or "").lower()
    netloc = host
    if p.port:
        netloc += f":{p.port}"
    path = p.path.rstrip("/") or "/"
    return urlunsplit((p.scheme.lower() or "https", netloc, path, p.query, ""))


def donor_id(source: str, url: str) -> str:
    key = f"{source}\n{canonical_url(url)}".encode()
    return "DNR-" + hashlib.sha256(key).hexdigest()[:16].upper()


def now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def init_inventory() -> None:
    INVENTORY.mkdir(parents=True, exist_ok=True)
    CATALOG.touch(exist_ok=True)
    print(json.dumps({"ok": True, "catalog": str(CATALOG.relative_to(ROOT))}))


def add(args) -> None:
    init_inventory()
    url = canonical_url(args.url)
    record = {
        "donor_id": donor_id(args.source, url),
        "source": args.source,
        "name": args.name,
        "canonical_url": url,
        "repository_url": canonical_url(args.repo) if args.repo else None,
        "description": args.description,
        "license": None,
        "tags": sorted(set(args.tag or [])),
        "observed_at": now(),
        "content_hash": None,
        "status": "OBSERVED",
        "taxonomy": sorted(set(args.taxonomy or [])),
        "matchups": [],
        "sift": {"last_checked_at": None, "signal_score": 0, "signals": []},
        "provenance": {"collector": "manual-seed", "source_url": url, "retrieved_at": now(), "raw_ref": None}
    }
    with CATALOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, separators=(",", ":"), sort_keys=True) + "\n")
    print(json.dumps({"ok": True, "donor_id": record["donor_id"]}))


def inventory() -> None:
    init_inventory()
    rows = 0
    ids = set()
    duplicates = []
    with CATALOG.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            rows += 1
            obj = json.loads(line)
            did = obj.get("donor_id")
            if did in ids:
                duplicates.append({"line": line_no, "donor_id": did})
            ids.add(did)
    print(json.dumps({"ok": not duplicates, "records": rows, "duplicates": duplicates}))


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("inventory")
    a = sub.add_parser("add")
    a.add_argument("--source", required=True)
    a.add_argument("--name", required=True)
    a.add_argument("--url", required=True)
    a.add_argument("--repo")
    a.add_argument("--description")
    a.add_argument("--tag", action="append")
    a.add_argument("--taxonomy", action="append")
    args = p.parse_args()
    {"init": init_inventory, "inventory": inventory, "add": lambda: add(args)}[args.cmd]()

if __name__ == "__main__":
    main()
