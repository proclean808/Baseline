#!/usr/bin/env python3
"""One fail-closed Baseline entry gate for any CLI model adapter."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
AGENT = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


def call(*cmd):
    p = subprocess.run(cmd, cwd=REPO, text=True, capture_output=True)
    if p.returncode:
        raise SystemExit("ENTRY_BLOCKED " + " ".join(cmd[:2]) + ": "
                         + (p.stderr or p.stdout).strip()[:500])
    return p.stdout.strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--agent", required=True)
    a = p.parse_args()
    if not AGENT.fullmatch(a.agent):
        raise SystemExit("ENTRY_BLOCKED invalid agent ID")
    if not (REPO / ".git").exists():
        raise SystemExit("ENTRY_BLOCKED Baseline is not a Git checkout")
    call("git", "pull", "--ff-only")
    head = call("git", "rev-parse", "HEAD")
    briefing = json.loads(call(sys.executable, "packages/duo-bridge/duo.py", "brief"))
    inbox = json.loads(call(sys.executable, "scripts/agent-bus.py", "inbox", "--agent", a.agent))
    print(json.dumps({"status": "ENTRY_BRIEFING_LOADED", "agent": a.agent,
                      "git_head": head, "briefing": briefing, "inbox": inbox,
                      "execution_authority": "NONE"}, indent=2))


if __name__ == "__main__":
    main()
