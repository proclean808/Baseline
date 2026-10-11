#!/usr/bin/env python3
"""PlatFormula.One Council entry: bounded context and evidence receipt, no authority grant."""
import argparse, datetime, hashlib, json, os, pathlib, subprocess, sys, tempfile

CANONICAL = ["AGENTS.md", ".council/duty-policy.json", "docs/CONTEXT.md", "protocols/COUNCIL_ENTRY_EXIT.md", "scripts/context-entry.mjs", "plugins/baseline-duty/lib/hydrate-core.mjs"]

def sha(data): return hashlib.sha256(data).hexdigest()
def block(message): raise SystemExit("BLOCKED: " + message)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default=str(pathlib.Path(__file__).resolve().parents[1]))
    ap.add_argument("--actor",required=True)
    ap.add_argument("--runtime",required=True)
    ap.add_argument("--role",required=True)
    ap.add_argument("--tools",default="none")
    ap.add_argument("--sources",default="Baseline canonical briefing")
    ap.add_argument("--retained-state",default="unverified")
    args=ap.parse_args()
    root=pathlib.Path(args.root).resolve()
    if not (root/".git").exists(): block("not a Git checkout")
    for name in CANONICAL:
        if not (root/name).is_file(): block("missing "+name)
    policy=json.loads((root/".council/duty-policy.json").read_text())
    if policy.get("entry_state")!="AUTHORIZED_STATELESSNESS" or policy.get("exit_state")!="ACCOUNTED_EGRESS": block("policy mismatch")
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=root,text=True,capture_output=True,check=True).stdout.strip()
    status=subprocess.run(["git","status","--porcelain","--",*CANONICAL],cwd=root,text=True,capture_output=True,check=True).stdout
    if status.strip(): block("canonical files dirty")
    result=subprocess.run(["node","scripts/context-entry.mjs","--format=json",
        "--actor="+args.actor,"--runtime="+args.runtime,"--role="+args.role,
        "--tools="+args.tools,"--retained="+args.retained_state],cwd=root,text=True,capture_output=True,timeout=90)
    try: hydration=json.loads(result.stdout)
    except json.JSONDecodeError: block("invalid hydration response: "+result.stderr[-500:])
    if result.returncode or not hydration.get("ok"): block("context entry failed: "+"; ".join(hydration.get("failures",[])))
    hashes={name:sha((root/name).read_bytes()) for name in CANONICAL}
    record={"schema":"platformula.one/council-entry/v1","state":"ENTRY_READY","authority_granted":False,
        "actor_id":args.actor,"runtime":args.runtime,"role":args.role,"available_tools":args.tools,
        "granted_sources":args.sources,"retained_state_assumptions":args.retained_state,
        "commit":head,"canonical_sha256":hashes,"briefing_sha256":sha(hydration["brief"].encode()),
        "hydration_receipt":hydration["receipt"],
        "timestamp":datetime.datetime.now(datetime.timezone.utc).isoformat()}
    state=pathlib.Path.home()/".local/state/PlatFormula.One/council"
    state.mkdir(parents=True,exist_ok=True,mode=0o700)
    os.chmod(state,0o700)
    fd,tmp=tempfile.mkstemp(prefix=".entry-",dir=state)
    try:
        with os.fdopen(fd,"w") as f: json.dump(record,f,indent=2);f.write("\n")
        os.chmod(tmp,0o600)
        dest=state/(sha((args.actor+"|"+args.runtime).encode())[:20]+".json")
        os.replace(tmp,dest)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    sys.stdout.write(hydration["brief"]+"\nENTRY_READY: no authority granted.\n")
    print("PLATFORMULA.ONE_ENTRY_PASS",str(dest),"AUTHORITY=NONE")
if __name__=="__main__":
    main()
