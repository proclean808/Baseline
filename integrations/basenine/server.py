#!/usr/bin/env python3
"""BaseNine MCP stdio gateway for Baseline hydration. No model execution."""
import json
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]
VERSION = "2025-11-25"
MAX_LINE = 262144
TOOLS = [
    {"name": "basenine.hydrate", "title": "Hydrate Baseline agent",
     "description": "Pull current Git state and return a bounded role briefing; no execution authority.",
     "inputSchema": {"type": "object", "properties": {"agent": {"type": "string", "enum": ["codex", "claude", "gemini", "grok"]}},
                     "required": ["agent"], "additionalProperties": False}},
    {"name": "basenine.model_routes", "title": "Inspect model routes",
     "description": "Report provider integration status; does not invoke a model.",
     "inputSchema": {"type": "object", "additionalProperties": False}},
]


def result(value, *, is_error=False):
    return {"content": [{"type": "text", "text": json.dumps(value, sort_keys=True)}], "isError": is_error}


def hydrate(args):
    if set(args) != {"agent"} or args["agent"] not in ("codex", "claude", "gemini", "grok"):
        return result({"status": "BLOCKED", "reason": "invalid agent"}, is_error=True)
    p = subprocess.run([sys.executable, str(REPO / "scripts" / "agent-entry.py"),
                        "--agent", args["agent"]], cwd=REPO, text=True,
                       capture_output=True, timeout=30)
    if p.returncode or len(p.stdout.encode("utf-8")) > 32768:
        return result({"status": "BLOCKED", "reason": "entry failed or exceeded bound"}, is_error=True)
    try:
        data = json.loads(p.stdout)
    except ValueError:
        return result({"status": "BLOCKED", "reason": "invalid entry JSON"}, is_error=True)
    if (data.get("status") != "ENTRY_BRIEFING_LOADED" or data.get("agent") != args["agent"]
            or data.get("execution_authority") != "NONE"):
        return result({"status": "BLOCKED", "reason": "entry contract mismatch"}, is_error=True)
    return result(data)


def dispatch(msg, phase):
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": -32600, "message": "Invalid Request"}}, phase
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize" and mid is not None and phase == 0:
        if not isinstance(msg.get("params"), dict) or "protocolVersion" not in msg["params"]:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": "Invalid params"}}, phase
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": VERSION, "capabilities": {"tools": {}},
            "serverInfo": {"name": "basenine", "title": "BaseNine Baseline MCP", "version": "0.1.0"},
            "instructions": "Hydration returns context only. Model routes are unconnected. No execution authority."}}, 1
    if method == "notifications/initialized" and mid is None and phase == 1:
        return None, 2
    if mid is None:
        return None, phase
    if phase != 2:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": "Not initialized"}}, phase
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}, phase
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}, phase
    if method == "tools/call":
        params = msg.get("params", {})
        if not isinstance(params, dict) or not isinstance(params.get("arguments", {}), dict):
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": "Invalid params"}}, phase
        name, args = params.get("name"), params.get("arguments", {})
        if name == "basenine.hydrate":
            payload = hydrate(args)
        elif name == "basenine.model_routes" and not args:
            payload = result({"status": "UNCONNECTED", "providers": ["grok", "codex", "claude", "gemini", "local"],
                              "execution_authority": "NONE"})
        else:
            payload = result({"status": "BLOCKED", "reason": "unknown tool or arguments"}, is_error=True)
        return {"jsonrpc": "2.0", "id": mid, "result": payload}, phase
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "Method not found"}}, phase


def main():
    phase = 0
    for line in sys.stdin.buffer:
        if len(line) > MAX_LINE:
            print(json.dumps({"jsonrpc": "2.0", "id": None,
                              "error": {"code": -32600, "message": "Request too large"}}), flush=True)
            continue
        try:
            response, phase = dispatch(json.loads(line), phase)
        except (ValueError, KeyError, TypeError, subprocess.TimeoutExpired, OSError):
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32603, "message": "Internal error"}}
        if response is not None:
            print(json.dumps(response, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
