import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).with_name("server.py")


class BaseNineWireTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "integrations" / "basenine").mkdir(parents=True)
        (self.root / "scripts").mkdir()
        shutil.copy2(SOURCE, self.root / "integrations" / "basenine" / "server.py")
        self.entry = self.root / "scripts" / "agent-entry.py"
        self.entry.write_text('import json,sys\nprint(json.dumps({"status":"ENTRY_BRIEFING_LOADED","agent":sys.argv[-1],"execution_authority":"NONE","git_head":"abc"}))\n')

    def wire(self, messages):
        p = subprocess.run(["python3", str(self.root / "integrations" / "basenine" / "server.py")],
                           input="\n".join(json.dumps(x) for x in messages) + "\n",
                           text=True, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return [json.loads(line) for line in p.stdout.splitlines()]

    def intro(self):
        return [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                            "clientInfo": {"name": "fixture", "version": "1"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"}]

    def test_handshake_tools_and_bounded_hydration(self):
        out = self.wire(self.intro() + [
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "basenine.hydrate", "arguments": {"agent": "grok"}}}])
        self.assertEqual(out[0]["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual({t["name"] for t in out[1]["result"]["tools"]},
                         {"basenine.hydrate", "basenine.model_routes"})
        value = json.loads(out[2]["result"]["content"][0]["text"])
        self.assertEqual(value["agent"], "grok")
        self.assertEqual(value["execution_authority"], "NONE")

    def test_no_tools_before_initialized_notification(self):
        out = self.wire([{"jsonrpc": "2.0", "method": "notifications/initialized"},
                         {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}])
        self.assertEqual(out[0]["error"]["message"], "Not initialized")

    def test_entry_failure_blocks_and_routes_are_unconnected(self):
        self.entry.write_text("raise SystemExit(2)\n")
        out = self.wire(self.intro() + [
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "basenine.hydrate", "arguments": {"agent": "grok"}}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "basenine.model_routes", "arguments": {}}}])
        self.assertTrue(out[1]["result"]["isError"])
        routes = json.loads(out[2]["result"]["content"][0]["text"])
        self.assertEqual(routes["status"], "UNCONNECTED")


if __name__ == "__main__":
    unittest.main()
