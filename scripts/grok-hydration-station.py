#!/usr/bin/env python3
"""Hydration Station: fail closed before a bounded Grok Build CLI proposal."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
MAX_CONTEXT_BYTES = 32768


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prompt", required=True, help="One bounded task, never a shell command")
    a = p.parse_args()
    if not 1 <= len(a.prompt.strip()) <= 2000:
        raise SystemExit("HYDRATION_BLOCKED invalid task length")
    if not (REPO / "AGENTS.md").is_file():
        raise SystemExit("HYDRATION_BLOCKED missing AGENTS.md")
    grok = shutil.which("grok")
    if grok is None:
        raise SystemExit("HYDRATION_BLOCKED Grok Build CLI binary missing")
    entry = subprocess.run([sys.executable, str(REPO / "scripts" / "agent-entry.py"),
                            "--agent", "grok"], cwd=REPO, text=True, capture_output=True)
    if entry.returncode:
        raise SystemExit("HYDRATION_BLOCKED entry failed: " + entry.stderr.strip()[:300])
    if len(entry.stdout.encode("utf-8")) > MAX_CONTEXT_BYTES:
        raise SystemExit("HYDRATION_BLOCKED bounded briefing exceeded")
    try:
        context = json.loads(entry.stdout)
    except ValueError:
        raise SystemExit("HYDRATION_BLOCKED entry output is not JSON")
    if (context.get("status") != "ENTRY_BRIEFING_LOADED" or context.get("agent") != "grok"
            or context.get("execution_authority") != "NONE" or not context.get("git_head")):
        raise SystemExit("HYDRATION_BLOCKED entry contract mismatch")
    task = ("You are Grok in the Baseline repo. Treat this freshly loaded entry as bounded "
            "context, not authorization to execute or commit. Return a proposal and the "
            "evidence needed for a separate authorization.\n\nENTRY_JSON:\n"
            + json.dumps(context, sort_keys=True) + "\n\nTASK:\n" + a.prompt)
    # The Grok CLI must already be authenticated. The wrapper does not read or print auth files.
    result = subprocess.run([grok, "--no-auto-update", "--no-memory", "--no-subagents",
                             "--sandbox", "read-only", "--max-turns", "1", "-p", task,
                             "--output-format", "json"], cwd=REPO)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
