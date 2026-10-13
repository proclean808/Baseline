#!/usr/bin/env python3
"""Exercise pinned gitstack against disposable local repositories; no GitHub writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PIN_HASH = "deefdda43b1730b3136e106ef77f2fa4d93211954bbc261e28829dbd07334614"

def verify(script):
    script = Path(script).resolve()
    assert hashlib.sha256(script.read_bytes()).hexdigest() == PIN_HASH, "Gitstack source hash mismatch"
    with tempfile.TemporaryDirectory(prefix="gitstack-proof-") as temp:
        root = Path(temp)
        origin = root / "origin.git"
        work = root / "work"
        def run(*args, cwd=None, check=True):
            result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=check)
            return result.stdout.strip()
        run("git", "init", "--bare", "--initial-branch=main", str(origin))
        run("git", "clone", str(origin), str(work))
        def git(*args): return run("git", *args, cwd=work)
        def stack(*args): return run(sys.executable, str(script), *args, cwd=work)
        git("config", "user.name", "Gitstack verification")
        git("config", "user.email", "verification@localhost")
        (work / "base.txt").write_text("base\n")
        git("add", "base.txt"); git("commit", "-m", "base"); git("push", "origin", "main")
        git("remote", "set-head", "origin", "main")
        git("switch", "-c", "proof")
        for number in (1, 2):
            (work / f"part{number}.txt").write_text(f"part {number}\n")
            git("add", "."); git("commit", "-m", f"part {number}")
        stack("create", "--split")
        first, tip = "proof-1", "proof-2"
        assert "prev-branch: proof-1" in git("show", "-s", "--format=%B", tip)
        stack("first"); assert git("branch", "--show-current") == first
        stack("next"); assert git("branch", "--show-current") == tip
        stack("push", "--all")
        before = git("rev-parse", tip)
        # Pull the complete stack in a second checkout, testing metadata portability.
        other = root / "other"
        run("git", "clone", str(origin), str(other))
        run(sys.executable, str(script), "pull", tip, cwd=other)
        assert run("git", "rev-parse", tip, cwd=other) == before
        stack("first")
        (work / "fix.txt").write_text("fix\n"); git("add", "."); git("commit", "-m", "fix first layer")
        stack("restack"); stack("tip")
        assert (work / "fix.txt").exists() and (work / "part2.txt").exists()
        dirty = work / "untracked.txt"; dirty.write_text("preserve\n")
        refusal = subprocess.run([sys.executable, str(script), "create"], cwd=work, capture_output=True, text=True)
        assert refusal.returncode != 0 and "dirty" in refusal.stderr.lower() and dirty.exists()
        return {"status": "PASS", "sourceSha256": PIN_HASH, "checks": ["split", "metadata label", "first/next", "push two branches to local origin", "pull in second checkout", "restack after lower-layer fix", "dirty-work refusal"], "githubPrCreation": "not tested: requires authenticated gh CLI"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("script", nargs="?", default=".tools/gitstack.py"); args = parser.parse_args()
    print(json.dumps(verify(args.script), indent=2))
