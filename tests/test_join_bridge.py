import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import urllib.parse

spec = importlib.util.spec_from_file_location("join_bridge", Path(__file__).parents[1] / "scripts" / "join_bridge.py")
join = importlib.util.module_from_spec(spec)
spec.loader.exec_module(join)

KEY = "test-private-api-key-not-real"
DEVICE = "verified_device_123"


class Response:
    status = 200

    def __init__(self, value):
        self.data = json.dumps(value).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit):
        return self.data[:limit]


class Client:
    def __init__(self, response=None, error=None):
        self.response, self.error = response, error
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        if self.error:
            raise self.error
        return self.response


class JoinBridgeTests(unittest.TestCase):
    def test_encoding_and_minimum_notification_surface(self):
        text = "A&B + café? x=y #safe"
        request = join.make_request("notify", KEY + "&x=y", DEVICE, text)
        parsed = urllib.parse.urlsplit(request.full_url)
        self.assertEqual(parsed.scheme, "https")
        self.assertEqual(parsed.netloc, "joinjoaomgcd.appspot.com")
        self.assertEqual(urllib.parse.parse_qs(parsed.query), {
            "apikey": [KEY + "&x=y"], "deviceId": [DEVICE], "title": [join.TITLE], "text": [text]})
        self.assertEqual(request.get_method(), "GET")

    def test_missing_credential_never_calls_network(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(join, "call") as call:
            with contextlib.redirect_stderr(io.StringIO()) as error:
                self.assertEqual(join.main(["list-devices"]), 1)
            self.assertIn("credential", error.getvalue())
            call.assert_not_called()

    def test_private_file_enforces_mode_regular_and_no_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "key"
            path.write_text(KEY + "\n")
            path.chmod(0o600)
            self.assertEqual(join.credential(path), KEY)
            path.chmod(0o644)
            with self.assertRaises(join.JoinError):
                join.credential(path)
            path.chmod(0o600)
            alias = Path(tmp) / "alias"
            alias.symlink_to(path)
            with self.assertRaises(join.JoinError):
                join.credential(alias)
            with self.assertRaises(join.JoinError):
                join.credential(tmp)

    def test_key_bounds_and_controls(self):
        for value in ("", "with space", "bad\nkey", "x" * 4097):
            with self.subTest(value=value[:10]), patch.dict(os.environ, {"JOIN_API_KEY": value}, clear=True):
                with self.assertRaises(join.JoinError):
                    join.credential()

    def test_exact_device_and_notification_bounds(self):
        for device in ("group.all", "Group_android", "a,b", "", "a&deviceId=b"):
            with self.subTest(device=device), self.assertRaises(join.JoinError):
                join.make_request("notify", KEY, device, "Test")
        for text in ("", "x" * 161, "has\nnewline", "\x00"):
            with self.subTest(text=text[:12]), self.assertRaises(join.JoinError):
                join.make_request("notify", KEY, DEVICE, text)
        join.make_request("notify", KEY, DEVICE, "x" * 160)

    def test_allowlist_mismatch_never_calls_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "allowlist"
            path.write_text(DEVICE)
            path.chmod(0o600)
            with patch.dict(os.environ, {"JOIN_API_KEY": KEY}), patch.object(join, "call") as call:
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(join.main(["notify", "--allowlist-file", str(path), "--device-id", "other", "--text", "Test"]), 1)
                call.assert_not_called()

    def test_success_not_claimed_as_delivery(self):
        client = Client(Response({"success": True}))
        self.assertEqual(join.call("notify", KEY, DEVICE, "Test", client), {"success": True})
        self.assertEqual(client.requests[0][1], 15)

    def test_inventory_projection_and_key_redaction(self):
        raw = {"records": [{"deviceId": DEVICE, "deviceName": "S26 " + KEY,
               "deviceType": 1, "apiLevel": 36, "regId": "registration-token",
               "userAccount": "private@example.test", "unexpected": KEY}]}
        output = join.device_inventory(raw, KEY)
        encoded = json.dumps(output)
        for sensitive in (KEY, "registration-token", "private@example.test", "regId", "unexpected"):
            self.assertNotIn(sensitive, encoded)
        self.assertEqual(output[0]["deviceName"], "S26 [redacted]")

    def test_long_reflected_credential_redacted_before_truncation(self):
        key = "s" * 300
        result = join.device_inventory({"records": [{"deviceName": key}]}, key)
        self.assertEqual(result, [{"deviceName": "[redacted]"}])

    def test_error_redaction_http_transport_and_api(self):
        url = join.BASE + "?apikey=" + KEY
        cases = [
            Client(error=urllib.error.HTTPError(url, 403, KEY, {}, None)),
            Client(error=urllib.error.URLError(url)),
            Client(Response({"success": False, "errorMessage": url})),
            Client(Response({"success": True, "userAuthError": True, "errorMessage": KEY})),
        ]
        for client in cases:
            with self.subTest(client=client):
                try:
                    join.call("list", KEY, opener=client)
                except join.JoinError as exc:
                    self.assertNotIn(KEY, str(exc))
                    self.assertNotIn("https://", str(exc))
                else:
                    self.fail("Expected safe error")

    def test_redirect_refused(self):
        with self.assertRaisesRegex(join.JoinError, "redirect refused"):
            join.NoRedirect().redirect_request(None, None, 302, KEY, {}, "https://other.test/?key=" + KEY)

    def test_invalid_and_oversized_response(self):
        for data in (b"not JSON", b"[]", b"x" * (join.LIMIT + 1)):
            response = Response({})
            response.data = data
            with self.subTest(data=data[:12]), self.assertRaises(join.JoinError):
                join.call("list", KEY, opener=Client(response))


if __name__ == "__main__":
    unittest.main()
