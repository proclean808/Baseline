#!/usr/bin/env python3
"""Append-only local event receipts and a read-only visual trace board."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import subprocess
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT / "state" / "trace"
ID = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
PHASES = ("OBSERVE", "PROPOSE", "AUTHORIZE", "EXECUTE", "VERIFY", "CANONICALIZE", "ACCOUNTED_EGRESS")

def checked(s):
    if not ID.fullmatch(s):
        raise SystemExit("Invalid ID")
    return s

def events():
    result = []
    for path in sorted(TRACE.glob("*.json")):
        event = json.loads(path.read_text(encoding="utf-8"))
        if event.get("schema") == "baseline.trace.v1":
            result.append(event)
    return sorted(result, key=lambda e: (e["at"], e["id"]))

def record(a):
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=True).stdout.strip()
    event = {"schema":"baseline.trace.v1", "id":uuid4().hex, "at":datetime.now(timezone.utc).isoformat(),
             "agent":checked(a.agent), "task":checked(a.task), "phase":a.phase, "summary":a.summary,
             "evidence":a.evidence, "git_head":head, "classification":"SELF_REPORTED_UNVERIFIED"}
    if not a.summary.strip() or len(a.summary) > 1000 or any(len(x)>500 for x in a.evidence):
        raise SystemExit("Invalid summary or evidence length")
    TRACE.mkdir(parents=True, exist_ok=True)
    with (TRACE / (event["id"] + ".json")).open("x", encoding="utf-8") as f:
        json.dump(event, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"event_id":event["id"],"path":"state/trace/"+event["id"]+".json"}))

def board(a):
    rows = events()
    cards = {}
    for e in rows:
        cards[(e["agent"], e["task"])] = e
    card_html = "".join("<article><h2>"+escape(agent)+" · "+escape(task)+"</h2><p><b>"+
        escape(e["phase"])+"</b> · "+escape(e["at"])+"</p><p>"+escape(e["summary"])+
        "</p><small>HEAD "+escape(e["git_head"][:12])+"</small></article>"
        for (agent,task),e in sorted(cards.items()))
    timeline = "".join("<tr><td>"+escape(e["at"])+"</td><td>"+escape(e["agent"])+
        "</td><td>"+escape(e["task"])+"</td><td>"+escape(e["phase"])+
        "</td><td>"+escape(e["summary"])+"</td><td>"+escape(", ".join(e["evidence"]))+"</td></tr>" for e in rows)
    page = '<!doctype html><html lang="en"><meta charset="utf-8"><title>Baseline trace</title><style>body{font:16px system-ui;margin:2rem auto;max-width:1100px;color:#18243a;background:#f6f8fb}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}article{padding:1rem;background:white;border:1px solid #d7deeb;border-radius:8px}table{border-collapse:collapse;width:100%;background:white}td,th{padding:.6rem;border:1px solid #d7deeb;text-align:left;vertical-align:top}small{color:#53627a}</style><h1>Baseline duty trace</h1><p>Self-reported events; a trace entry is not authorization or independent verification. Refresh after publishing receipts.</p><section>'+card_html+'</section><h2>Event timeline</h2><table><thead><tr><th>UTC</th><th>Agent</th><th>Task</th><th>Phase</th><th>Summary</th><th>Evidence</th></tr></thead><tbody>'+timeline+'</tbody></table></html>'
    out = Path(a.output) if a.output else ROOT / "state" / "trace-board.html"
    out.write_text(page, encoding="utf-8")
    print(out)

def main():
    p = argparse.ArgumentParser()
    subs = p.add_subparsers(dest="command",required=True)
    r = subs.add_parser("record")
    r.add_argument("--agent",required=True)
    r.add_argument("--task",required=True)
    r.add_argument("--phase",choices=PHASES,required=True)
    r.add_argument("--summary",required=True)
    r.add_argument("--evidence",action="append",default=[])
    b = subs.add_parser("board")
    b.add_argument("--output")
    a = p.parse_args()
    (record if a.command=="record" else board)(a)

if __name__ == "__main__":
    main()
