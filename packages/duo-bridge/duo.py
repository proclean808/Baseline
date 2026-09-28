#!/usr/bin/env python3
"""Paired phone bridge that records observed receipts in the Baseline repo."""
import argparse
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("DUO_PORT", "18425"))
REPO = Path(os.environ.get("BASELINE_ROOT", str(Path(__file__).resolve().parents[2])))
ROOT = REPO / ".local" / "duo"
STATE = ROOT / "state.json"
KEY = ROOT / "pair.key"
PID = ROOT / "server.pid"


def write(path, data, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp-" + secrets.token_hex(4))
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.chmod(tmp, mode)
    os.replace(tmp, path)


def read(path):
    return json.loads(path.read_text())


def mac(key, obj):
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hmac.new(key, payload, hashlib.sha256).hexdigest()


def key_bytes():
    return base64.urlsafe_b64decode(read(KEY)["key"])


def init(label):
    if STATE.exists():
        print("EXISTING", read(STATE)["node"], read(STATE)["label"])
        return
    write(STATE, {"node": secrets.token_hex(16), "label": label,
                  "revision": 0, "peers": {}})
    print("CREATED", read(STATE)["node"], label)


def pair(value):
    if KEY.exists():
        print("PAIR_KEY_ALREADY_SET; no overwrite")
        return
    if value is None:
        value = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
    try:
        raw = base64.urlsafe_b64decode(value)
    except Exception as exc:
        raise SystemExit("invalid pair code") from exc
    if len(raw) != 32:
        raise SystemExit("pair code must encode 32 bytes")
    write(KEY, {"key": value})
    print("PAIR_CODE=" + value)
    print("Copy this code to the second phone; keep it private.")


def addresses():
    ips = set()
    try:
        name = socket.gethostname()
        ips.update(x[4][0] for x in socket.getaddrinfo(name, None, socket.AF_INET))
    except OSError:
        pass
    for dest in ("192.168.49.1", "8.8.8.8"):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect((dest, 80))
                ips.add(s.getsockname()[0])
        except OSError:
            pass
    print("CANDIDATE_IPS=" + ",".join(sorted(ip for ip in ips if not ip.startswith("127."))))
    print("Use the Wi-Fi or hotspot IP reachable from the other phone.")


def evidence(kind, body):
    out = REPO / "state" / "inbox" / (str(time.time_ns()) + "-" + kind + ".json")
    write(out, {"classification": "OBSERVED_UNVERIFIED", "source": "duo-bridge",
                "record": body}, 0o644)
    return str(out)


def publish():
    """Publish only new observation receipts; leave canonical state untouched."""
    if not (REPO / ".git").exists():
        raise SystemExit("BLOCKED: Baseline is not a git checkout: " + str(REPO))
    files = sorted(str(p.relative_to(REPO)) for sub in ("inbox", "messages", "acks", "tasks", "trace")
                   for p in (REPO / "state" / sub).glob("*.json"))
    if not files:
        raise SystemExit("BLOCKED: no messages or observed receipts to publish")
    def git(*args):
        return subprocess.run(["git", "-C", str(REPO), *args],
            text=True, capture_output=True, check=True)
    try:
        git("add", "--", *files)
        staged = git("diff", "--cached", "--name-only").stdout.splitlines()
        if any(p not in files for p in staged):
            raise SystemExit("BLOCKED: unrelated staged changes; unstage them first")
        if not staged:
            print("NO_NEW_RECEIPTS")
            return
        git("commit", "-m", "Record agent messages, trace, and duo observations")
        branch = git("branch", "--show-current").stdout.strip()
        if not branch:
            raise SystemExit("BLOCKED: detached HEAD; commit retained locally")
        git("push", "origin", branch)
        print("PUBLISHED_OBSERVATIONS", branch, *staged)
    except subprocess.CalledProcessError as exc:
        raise SystemExit("BLOCKED: git " + " ".join(exc.cmd[3:]) + ": " + exc.stderr.strip()) from exc


def brief():
    """Emit a bounded, explicit briefing for a new CLI agent duty cycle."""
    seed = read(REPO / "state" / "briefing.json")
    observations = []
    for path in sorted((REPO / "state" / "inbox").glob("*.json"))[-20:]:
        observations.append({"path": str(path.relative_to(REPO)),
                             "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                             "data": read(path)})
    print(json.dumps({"entry": "AUTHORIZED_STATELESSNESS",
        "briefing": seed, "observations_not_canonical": observations,
        "authorization": "NONE_GRANT_REQUIRED_FOR_ACTIONS"}, indent=2))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("REQUEST", self.address_string(), fmt % args, flush=True)

    def do_POST(self):
        if self.path != "/v1/hello":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 4096:
                raise ValueError("invalid body length")
            req = json.loads(self.rfile.read(length))
            sig = req.pop("signature")
            if not hmac.compare_digest(sig, mac(key_bytes(), req)):
                raise ValueError("pair authentication failed")
            if req.get("type") != "hello" or not isinstance(req.get("nonce"), str):
                raise ValueError("invalid hello")
            if len(req["nonce"]) != 32 or len(req.get("node", "")) != 32:
                raise ValueError("invalid identifiers")
            state = read(STATE)
            if req["node"] == state["node"]:
                raise ValueError("same node; cross-device test failed")
            used = ROOT / "nonces" / req["nonce"]
            if used.exists():
                raise ValueError("replayed nonce")
            write(used, {"node": req["node"]})
            state["revision"] += 1
            state["peers"][req["node"]] = {"ip": self.client_address[0],
                "label": req.get("label", ""), "last_seen": time.time()}
            write(STATE, state)
            receipt = {"type": "hello_receipt", "nonce": req["nonce"],
                "server_node": state["node"], "client_node": req["node"],
                "revision": state["revision"], "timestamp": time.time()}
            evidence("inbound", receipt)
            payload = json.dumps({**receipt, "signature": mac(key_bytes(), receipt)}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            self.send_error(403, str(exc))


def serve():
    if not (KEY.exists() and STATE.exists()):
        raise SystemExit("run init and pair first")
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("LISTENING", PORT, read(STATE)["node"], flush=True)
    server.serve_forever()


def start():
    if not (KEY.exists() and STATE.exists()):
        raise SystemExit("run init and pair first")
    if PID.exists():
        try:
            os.kill(int(PID.read_text()), 0)
            print("ALREADY_RUNNING", PID.read_text().strip())
            return
        except (ProcessLookupError, ValueError):
            pass
    with open(ROOT / "server.log", "a") as log:
        proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "serve"],
            stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    PID.write_text(str(proc.pid) + "\n")
    time.sleep(.3)
    if proc.poll() is not None:
        raise SystemExit("server failed; read " + str(ROOT / "server.log"))
    print("STARTED", proc.pid, "PORT", PORT)
    addresses()


def hello(host):
    import urllib.request
    if not (KEY.exists() and STATE.exists()):
        raise SystemExit("run init and pair first")
    state = read(STATE)
    body = {"type": "hello", "node": state["node"],
            "label": state["label"], "nonce": secrets.token_hex(16)}
    data = json.dumps({**body, "signature": mac(key_bytes(), body)}).encode()
    url = "http://" + host + ("" if ":" in host else ":" + str(PORT)) + "/v1/hello"
    with urllib.request.urlopen(urllib.request.Request(url, data=data,
             headers={"Content-Type": "application/json"}), timeout=5) as response:
        result = json.load(response)
    sig = result.pop("signature")
    if not hmac.compare_digest(sig, mac(key_bytes(), result)):
        raise SystemExit("FAIL: invalid response authentication")
    if result.get("nonce") != body["nonce"] or result.get("client_node") != body["node"]:
        raise SystemExit("FAIL: response does not match request")
    if result.get("server_node") == body["node"]:
        raise SystemExit("FAIL: same node")
    state["peers"][result["server_node"]] = {"ip": host,
        "last_seen": time.time(), "remote_revision": result["revision"]}
    state["revision"] += 1
    write(STATE, state)
    path = evidence("outbound", result)
    print("CROSS_NODE_HELLO_PASS", json.dumps(result, sort_keys=True))
    print("LOCAL_EVIDENCE=" + path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["init", "pair", "start", "serve", "hello", "status", "addresses", "publish", "brief"])
    p.add_argument("value", nargs="?")
    a = p.parse_args()
    if a.command == "init": init(a.value or "unlabeled")
    elif a.command == "pair": pair(a.value)
    elif a.command == "start": start()
    elif a.command == "serve": serve()
    elif a.command == "hello": hello(a.value or "127.0.0.1")
    elif a.command == "status": print(json.dumps(read(STATE), indent=2))
    elif a.command == "addresses": addresses()
    elif a.command == "publish": publish()
    elif a.command == "brief": brief()


if __name__ == "__main__":
    main()
