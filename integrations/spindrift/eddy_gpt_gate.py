#!/usr/bin/env python3
"""EddyGPT: deterministic voice-to-proposal drift brake. Never executes tools."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ID = re.compile(r"^[a-zA-Z0-9_.:-]{1,128}$")
CAPABILITIES = {"hello", "file_transfer", "repo_edit"}
DEVICES = {"S26", "S25"}
RECOVERY = {
    "UNANCHORED_INTENT": "Restate the requested action using an exact phrase from the voice transcript.",
    "UNKNOWN_DEVICE": "Choose exactly one registered target device: S26 or S25.",
    "UNKNOWN_CAPABILITY": "Select one declared capability: hello, file_transfer, or repo_edit.",
    "STALE_GIT_HEAD": "Rehydrate from the current Baseline commit before proposing again.",
    "STALE_BRIEFING": "Rehydrate from the current Baseline briefing before proposing again.",
    "REPEATED_TASK": "Stop this loop; inspect the last result before proposing a different correction.",
    "LOOP_BUDGET_EXCEEDED": "Stop this loop; request a new bounded task rather than retrying.",
}
GATE_ERRORS = {
    "transcript": {"INVALID_UTTERANCE", "TRANSCRIPT_HASH_MISMATCH"},
    "intent": {"UNANCHORED_INTENT", "INVALID_OBJECTIVE", "INVALID_EXPECTED_OUTCOME"},
    "state": {"STALE_GIT_HEAD", "GIT_UNAVAILABLE", "STALE_BRIEFING", "BRIEFING_UNAVAILABLE"},
    "routing": {"UNKNOWN_DEVICE", "UNKNOWN_CAPABILITY", "INVALID_TASK_ID", "INVALID_ORIGIN_SESSION"},
    "loop": {"LOOP_BUDGET_EXCEEDED", "MISSING_PARENT_TASK", "INVALID_PRIOR_FINGERPRINTS", "REPEATED_TASK"},
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(task, repo):
    reasons = []
    if not isinstance(task, dict):
        return ["INVALID_ENVELOPE"], None
    for field in ("task_id", "origin_session", "utterance", "utterance_sha256",
                  "anchor", "objective", "expected_outcome", "target_device_id",
                  "capability", "base_git_head", "briefing_sha256", "iteration",
                  "max_iterations", "prior_fingerprints"):
        if field not in task:
            reasons.append("MISSING_" + field.upper())
    if reasons:
        return reasons, None
    for field in ("task_id", "origin_session"):
        if not isinstance(task[field], str) or not ID.fullmatch(task[field]):
            reasons.append("INVALID_" + field.upper())
    utterance = task["utterance"]
    if not isinstance(utterance, str) or not 1 <= len(utterance.strip()) <= 2000:
        reasons.append("INVALID_UTTERANCE")
    elif task["utterance_sha256"] != digest(utterance.encode("utf-8")):
        reasons.append("TRANSCRIPT_HASH_MISMATCH")
    anchor = task["anchor"]
    if not isinstance(anchor, str) or len(anchor.strip()) < 3 or not isinstance(utterance, str) or anchor.casefold() not in utterance.casefold():
        reasons.append("UNANCHORED_INTENT")
    for field in ("objective", "expected_outcome"):
        val = task[field]
        if not isinstance(val, str) or not 8 <= len(val.strip()) <= 500:
            reasons.append("INVALID_" + field.upper())
    if not isinstance(task["target_device_id"], str) or task["target_device_id"] not in DEVICES:
        reasons.append("UNKNOWN_DEVICE")
    if not isinstance(task["capability"], str) or task["capability"] not in CAPABILITIES:
        reasons.append("UNKNOWN_CAPABILITY")
    iteration, limit = task["iteration"], task["max_iterations"]
    if type(iteration) is not int or type(limit) is not int or not 0 <= iteration < limit <= 8:
        reasons.append("LOOP_BUDGET_EXCEEDED")
    if type(iteration) is int and iteration > 0 and (not isinstance(task.get("parent_task_id"), str) or not ID.fullmatch(task["parent_task_id"])):
        reasons.append("MISSING_PARENT_TASK")
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, text=True,
                              capture_output=True, check=True).stdout.strip()
        if task["base_git_head"] != head:
            reasons.append("STALE_GIT_HEAD")
    except (subprocess.CalledProcessError, OSError):
        reasons.append("GIT_UNAVAILABLE")
    try:
        briefing = (repo / "state" / "briefing.json").read_bytes()
        json.loads(briefing)
        if task["briefing_sha256"] != digest(briefing):
            reasons.append("STALE_BRIEFING")
    except (OSError, ValueError):
        reasons.append("BRIEFING_UNAVAILABLE")
    fingerprint = None
    if not reasons:
        core = {k: task[k] for k in ("objective", "target_device_id", "capability", "base_git_head")}
        fingerprint = digest(json.dumps(core, sort_keys=True).encode("utf-8"))
        prior = task["prior_fingerprints"]
        if not isinstance(prior, list) or any(not isinstance(x, str) for x in prior):
            reasons.append("INVALID_PRIOR_FINGERPRINTS")
        elif fingerprint in prior:
            reasons.append("REPEATED_TASK")
    return reasons, fingerprint


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        task = json.loads(args.input.read_text(encoding="utf-8"))
        reasons, fingerprint = validate(task, args.repo.resolve())
    except (OSError, ValueError) as exc:
        reasons, fingerprint = ["INPUT_UNAVAILABLE: " + type(exc).__name__], None
    gates = {name: ("BLOCKED" if any(reason in errors for reason in reasons) else "PASS")
             for name, errors in GATE_ERRORS.items()}
    if reasons and all(value == "PASS" for value in gates.values()):
        gates["envelope"] = "BLOCKED"
    else:
        gates["envelope"] = "PASS"
    gates["execution_authorization"] = "UNCONNECTED"
    result = {"gate": "eddygpt.v1", "decision": "BLOCKED" if reasons else "PROPOSAL_ONLY",
              "reasons": reasons, "task_fingerprint": fingerprint,
              "correction_hint": next((RECOVERY[r] for r in reasons if r in RECOVERY), None),
              "anti_drift_gates": gates,
              "execution_authority": "NONE"}
    print(json.dumps(result, sort_keys=True))
    return 2 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
