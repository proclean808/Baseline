#!/usr/bin/env python3
"""One-shot two-phone mutual challenge and text exchange over a local TCP socket."""
import argparse
import datetime
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import socket
import struct

MAX_FRAME = 16384
PORT = 18424


def send(sock, obj):
    body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    if len(body) > MAX_FRAME:
        raise ValueError("frame too large")
    sock.sendall(struct.pack("!I", len(body)) + body)


def exact(sock, n):
    data = bytearray()
    while len(data) < n:
        part = sock.recv(n - len(data))
        if not part:
            raise ConnectionError("peer disconnected")
        data.extend(part)
    return bytes(data)


def receive(sock):
    size = struct.unpack("!I", exact(sock, 4))[0]
    if size > MAX_FRAME or size == 0:
        raise ValueError("invalid frame")
    obj = json.loads(exact(sock, size))
    if not isinstance(obj, dict):
        raise ValueError("invalid message")
    return obj


def exchange(sock, key, role, instance, line):
    local = {"v": 1, "role": role, "instance": instance, "nonce": secrets.token_hex(32)}
    send(sock, {"hello": local})
    peer = receive(sock).get("hello")
    if not isinstance(peer, dict) or peer.get("v") != 1 or peer.get("role") not in ("s25", "s26") or peer["role"] == role:
        raise ValueError("unexpected peer role or protocol")
    if not isinstance(peer.get("nonce"), str) or len(peer["nonce"]) != 64 or not isinstance(peer.get("instance"), str):
        raise ValueError("invalid peer declaration")
    ordered = sorted([local, peer], key=lambda x: x["role"])
    challenge = json.dumps(ordered, sort_keys=True, separators=(",", ":")).encode()
    session = hashlib.sha256(challenge).hexdigest()[:24]
    send(sock, {"proof": hmac.digest(key, b"mirror-v1:" + challenge + role.encode(), "sha256").hex()})
    actual = receive(sock).get("proof", "")
    expected = hmac.digest(key, b"mirror-v1:" + challenge + peer["role"].encode(), "sha256").hex()
    if not isinstance(actual, str) or not hmac.compare_digest(actual, expected):
        raise PermissionError("mirror code mismatch")
    send(sock, {"session": session, "text": line})
    reply = receive(sock)
    if reply.get("session") != session or not isinstance(reply.get("text"), str):
        raise ValueError("peer message invalid")
    return {"session": session, "local": local["role"], "peer": peer["role"],
            "peer_instance_claim": peer["instance"], "received": reply["text"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--listen", metavar="IP")
    mode.add_argument("--connect", metavar="IP")
    parser.add_argument("--role", choices=("s25", "s26"), required=True)
    parser.add_argument("--instance", default="human", help="Declared local chatbot label, not verified account identity")
    parser.add_argument("--message", default="Hello, mirror.")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    code = os.environ.get("MIRROR_CODE", "")
    if len(code) < 32:
        parser.error("MIRROR_CODE must be a shared, unpredictable value of at least 32 characters")
    key = code.encode()
    if args.listen:
        with socket.socket() as listener:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind((args.listen, args.port))
            listener.listen(1)
            print(f"LISTENING {args.listen}:{args.port}", flush=True)
            conn, address = listener.accept()
            with conn:
                conn.settimeout(10)
                result = exchange(conn, key, args.role, args.instance, args.message)
    else:
        with socket.create_connection((args.connect, args.port), timeout=10) as conn:
            address = conn.getpeername()
            conn.settimeout(10)
            result = exchange(conn, key, args.role, args.instance, args.message)
    result.update({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "peer_address": address[0], "status": "AUTHENTICATED_CODE_POSSESSION"})
    print(json.dumps(result, sort_keys=True))
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(args.receipt, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as output:
            json.dump(result, output, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
