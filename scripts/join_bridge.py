#!/usr/bin/env python3
"""Private Join device inventory and single-device notifications; standard library only."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://joinjoaomgcd.appspot.com/_ah/api/"
ENDPOINTS = {"list": "registration/v1/listDevices", "notify": "messaging/v1/sendPush"}
DEVICE_ID = re.compile(r"[A-Za-z0-9_-]{1,128}\Z")
LIMIT = 1024 * 1024
TITLE = "PlatFormula.One status"


class JoinError(ValueError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise JoinError("Join redirect refused")


def private_text(path):
    """Read an owned regular file with exact 0600 permissions, without following symlinks."""
    try:
        fd = os.open(Path(path).expanduser(), os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except (OSError, ValueError, TypeError):
        raise JoinError("Private file unavailable") from None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600 or info.st_uid != os.getuid():
            raise JoinError("Private file must be owned by this user with mode 0600")
        content = os.read(fd, 4097)
        if len(content) > 4096:
            raise JoinError("Private file is too large")
        try:
            return content.decode("utf-8").strip()
        except UnicodeDecodeError:
            raise JoinError("Private file encoding invalid") from None
    finally:
        os.close(fd)


def credential(key_file=None):
    value = private_text(key_file) if key_file else os.environ.get("JOIN_API_KEY", "")
    if not isinstance(value, str) or not value or len(value) > 4096 or any(ord(c) < 33 or ord(c) == 127 for c in value):
        raise JoinError("A valid private Join API credential is required")
    return value


def allowed_device(path):
    value = private_text(path)
    if not DEVICE_ID.fullmatch(value) or value.lower().startswith("group"):
        raise JoinError("Allowlist must contain one exact device ID; groups and lists are refused")
    return value


def make_request(action, key, device=None, text=None):
    if action not in ENDPOINTS:
        raise JoinError("Unsupported Join operation")
    params = {"apikey": key}
    if action == "notify":
        if not isinstance(device, str) or not DEVICE_ID.fullmatch(device) or device.lower().startswith("group"):
            raise JoinError("One exact device ID is required")
        if not isinstance(text, str) or not 1 <= len(text) <= 160 or any(not c.isprintable() for c in text):
            raise JoinError("Notification text must contain 1 to 160 printable characters")
        params.update(deviceId=device, title=TITLE, text=text)
    return urllib.request.Request(BASE + ENDPOINTS[action] + "?" + urllib.parse.urlencode(params),
                                  headers={"Accept": "application/json", "User-Agent": "PlatFormula.One-Join-Bridge/1"})


def call(action, key, device=None, text=None, opener=None):
    request = make_request(action, key, device, text)
    # Disable environment proxies so credentials go only to the fixed HTTPS vendor host.
    client = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with client.open(request, timeout=15) as response:
            if not 200 <= response.status < 300:
                raise JoinError("Join returned an unsuccessful HTTP status")
            payload = response.read(LIMIT + 1)
        if len(payload) > LIMIT:
            raise JoinError("Join response exceeded the size limit")
        result = json.loads(payload)
    except JoinError:
        raise
    except urllib.error.HTTPError:
        # Never include reason, response body, URL, or repr(exception): they can reflect the key.
        raise JoinError("Join HTTP request failed") from None
    except (urllib.error.URLError, OSError, ValueError, TypeError):
        raise JoinError("Join request or response invalid") from None
    if not isinstance(result, dict) or result.get("success") is not True or result.get("userAuthError") is True:
        raise JoinError("Join rejected the operation")
    return result


def device_inventory(result, key):
    """Projection excludes registration tokens, account identifiers, and unexpected fields."""
    records = result.get("records")
    if not isinstance(records, list):
        raise JoinError("Join device inventory invalid")
    output = []
    for record in records:
        if not isinstance(record, dict):
            raise JoinError("Join device record invalid")
        item = {}
        for field in ("deviceId", "deviceName", "deviceType", "apiLevel", "model"):
            value = record.get(field)
            if type(value) is int and field in {"deviceType", "apiLevel"}:
                item[field] = value
            elif isinstance(value, str):
                value = value.replace(key, "[redacted]")
                item[field] = "".join(c for c in value if c.isprintable())[:128]
        output.append(item)
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description="Private Join inventory and notification bridge")
    parser.add_argument("--key-file", help="Owned mode-0600 file containing the API key; otherwise JOIN_API_KEY")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list-devices")
    notify = commands.add_parser("notify")
    notify.add_argument("--allowlist-file", required=True, help="Owned mode-0600 file containing one exact device ID")
    notify.add_argument("--device-id", required=True)
    notify.add_argument("--text", required=True, help="Non-sensitive printable notification, maximum 160 characters")
    args = parser.parse_args(argv)
    try:
        key = credential(args.key_file)
        if args.command == "list-devices":
            result = {"devices": device_inventory(call("list", key), key)}
        else:
            device = allowed_device(args.allowlist_file)
            if args.device_id != device:
                raise JoinError("Requested device is not allowlisted")
            call("notify", key, device, args.text)
            result = {"status": "accepted", "deviceId": device}
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except JoinError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
