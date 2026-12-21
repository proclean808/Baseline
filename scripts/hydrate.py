#!/usr/bin/env python3
"""Generate a local, read-only Baseline hydration snapshot. Python 3.9+."""
import json
import subprocess
from pathlib import Path
from datetime import datetime, timezone

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def main():
    root = Path(git("rev-parse", "--show-toplevel"))
    def run(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
    paths = run("ls-files").splitlines()
    snapshot = {
        "schema": "pf1.hydration/0.1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "commit": run("rev-parse", "HEAD"),
        "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(run("status", "--porcelain")),
        "packages": sorted({p.split("/")[1] for p in paths if p.startswith("packages/") and len(p.split("/")) > 2}),
        "tracked_file_count": len(paths),
        "readme_present": "README.md" in paths,
        "limitations": ["Local Git metadata only", "No credentials or file contents exported", "No deployment or runtime health claims"]
    }
    print(json.dumps(snapshot, indent=2))
if __name__ == "__main__":
    main()
