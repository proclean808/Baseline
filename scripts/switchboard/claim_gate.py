#!/usr/bin/env python3
"""Local, dependency-free claim classifier. This is NOT an execution verifier."""
import argparse, hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

CLAIM_RE = re.compile(r"\b(done|pushed|deployed|tested|installed|created|verified|completed|live|current)\b", re.I)
URL_RE = re.compile(r"https?://[^\s<>]+", re.I)
def classify(message, evidence=None):
    evidence = evidence or []
    claims = [{"term":m.group(0), "offset":m.start(), "status":"UNVERIFIED"}
              for m in CLAIM_RE.finditer(message)]
    # Deliberately never trust model-provided receipts or promote claims here.
    return {"timestamp_utc":datetime.now(timezone.utc).isoformat(),
            "payload_sha256":hashlib.sha256(message.encode()).hexdigest(),
            "source_urls_claimed":URL_RE.findall(message),
            "claims":claims,"status":"UNVERIFIED" if claims else "NO_COMPLETION_CLAIM",
            "receipt_count_accepted":0,
            "note":"Only independent hub adapters may mint or validate receipts."}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",required=True)
    p.add_argument("--destination",default="ledger")
    p.add_argument("--ledger",default=str(Path.home()/"Documents/AI_Brain/switchboard/ledger.jsonl"))
    p.add_argument("--text",help="Text to scan; defaults to stdin")
    a=p.parse_args()
    msg=a.text if a.text is not None else sys.stdin.read()
    result=classify(msg)
    result.update(source=a.source,destination=a.destination)
    path=Path(a.ledger).expanduser()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a",encoding="utf8") as f:
        f.write(json.dumps(result,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
