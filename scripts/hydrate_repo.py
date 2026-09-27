#!/usr/bin/env python3
"""Deterministically traverse the Git-tracked Baseline tree and emit a hydration receipt."""
import argparse, datetime, hashlib, hmac, json, os, pathlib, subprocess, sys

def git(root, *args):
    p=subprocess.run(["git","-C",str(root),*args],text=True,capture_output=True)
    if p.returncode: raise SystemExit("HYDRATION_BLOCKED git "+" ".join(args)+": "+p.stderr.strip())
    return p.stdout

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent)
    ap.add_argument("--model-id", required=True)
    ap.add_argument("--receipt", type=pathlib.Path, required=True)
    a=ap.parse_args()
    root=a.root.resolve()
    head=git(root,"rev-parse","HEAD").strip()
    paths=[p for p in git(root,"ls-files","-z").split("\0") if p]
    if not paths: raise SystemExit("HYDRATION_BLOCKED no tracked files")
    files=[]
    corpus=hashlib.sha256()
    for rel in sorted(paths):
        path=root/rel
        if not path.is_file(): raise SystemExit(f"HYDRATION_BLOCKED tracked path unavailable: {rel}")
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        files.append({"path":rel,"sha256":digest})
        corpus.update(rel.encode()+b"\0"+digest.encode()+b"\n")
    receipt={
      "schema":"baseline.hydration.v1","model_id":a.model_id,"repo_commit_sha":head,
      "file_count":len(files),"files":files,"corpus_sha256":corpus.hexdigest(),
      "timestamp":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "status":"HYDRATED"
    }
    key=os.environ.get("BASELINE_RECEIPT_KEY","")
    if key:
        canonical=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode()
        receipt["signature"]={"alg":"HMAC-SHA256","value":hmac.digest(key.encode(),canonical,"sha256").hex()}
    else:
        receipt["signature"]=None
        receipt["status"]="HYDRATED_UNSIGNED"
    a.receipt.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.receipt.with_suffix(a.receipt.suffix+".tmp")
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,"w") as f: json.dump(receipt,f,indent=2); f.write("\n")
    os.replace(tmp,a.receipt)
    print(f'{receipt["status"]} model={a.model_id} head={head} files={len(files)} corpus={receipt["corpus_sha256"]} receipt={a.receipt}')
    if receipt["status"]!="HYDRATED": return 3
    return 0

if __name__=="__main__": sys.exit(main())
