#!/usr/bin/env python3
"""Validate, normalize and route capability intake manifests without importing upstream code."""
import argparse, json, pathlib, re, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
ALLOWED={"device-runtime":"proclean808/PhoneCLAW","mobile-workspace":"proclean808/PhoneCLAW","integration-generator":"proclean808/Baseline","workspace-multiplexing":"proclean808/Baseline","visual-verification":"proclean808/Baseline"}
def main():
 p=argparse.ArgumentParser();p.add_argument("--manifest",default="intake/2026-11-14/manifest.json");p.add_argument("--output",default="intake/generated");args=p.parse_args()
 src=(ROOT/args.manifest).resolve();out=(ROOT/args.output).resolve()
 if not src.is_relative_to(ROOT) or not out.is_relative_to(ROOT):raise ValueError("paths must remain inside repository")
 data=json.loads(src.read_text()); candidates=data["candidates"]; routed={};seen=set()
 for item in candidates:
  ident=item["id"]; bucket=item["bucket"]; target=item["target"]
  if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,63}",ident) or ident in seen:raise ValueError("invalid or duplicate ID")
  seen.add(ident)
  if bucket not in ALLOWED or target!=ALLOWED[bucket]:raise ValueError("unapproved routing "+ident)
  if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",item["upstream"]):raise ValueError("invalid upstream")
  routed.setdefault(target,[]).append({"id":ident,"bucket":bucket,"upstream":item["upstream"],"status":"awaiting-license-and-adapter-review","source_manifest":args.manifest})
 out.mkdir(parents=True,exist_ok=True)
 for target,items in sorted(routed.items()):
  name=target.replace("/","__")+".json"
  (out/name).write_text(json.dumps({"destination":target,"candidates":sorted(items,key=lambda x:x["id"]),"requires":["license-review","dependency-audit","contract-tests","signed-promotion"]},indent=2)+"\n")
 print(json.dumps({"validated":len(seen),"destinations":sorted(routed),"status":"staged-not-deployed"}))
if __name__=="__main__":
 try:main()
 except (ValueError,KeyError,TypeError) as e:print("Intake rejected:",e,file=sys.stderr);sys.exit(1)
