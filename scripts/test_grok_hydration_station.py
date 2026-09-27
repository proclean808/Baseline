import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).with_name("grok-hydration-station.py")


class HydrationStationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "scripts").mkdir()
        (self.repo / "bin").mkdir()
        shutil.copy2(SOURCE, self.repo / "scripts" / SOURCE.name)
        (self.repo / "AGENTS.md").write_text("Fixture rules\n")
        self.entry = self.repo / "scripts" / "agent-entry.py"
        self.entry.write_text("import json\nprint(json.dumps({\"status\":\"ENTRY_BRIEFING_LOADED\",\"agent\":\"grok\",\"execution_authority\":\"NONE\",\"git_head\":\"abc\",\"briefing\":{\"goal\":\"hello\"}}))\n")
        self.grok = self.repo / "bin" / "grok"
        self.grok.write_text("#!/usr/bin/env python3\nimport json,os,sys\nopen(os.environ['CAPTURE'], 'w').write(json.dumps(sys.argv[1:]))\n")
        self.grok.chmod(0o755)
        self.capture = self.repo / "capture.json"
        self.env = dict(os.environ, PATH=str(self.repo / "bin") + os.pathsep + os.environ["PATH"],
                        CAPTURE=str(self.capture))

    def run_gate(self):
        return subprocess.run(["python3", str(self.repo / "scripts" / SOURCE.name),
                               "--prompt", "Propose a hello to S25"], env=self.env,
                              text=True, capture_output=True)

    def test_hydrated_context_reaches_real_binary_boundary(self):
        p = self.run_gate()
        self.assertEqual(p.returncode, 0, p.stderr)
        args = json.loads(self.capture.read_text())
        self.assertIn("--no-memory", args)
        self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
        self.assertIn('"execution_authority": "NONE"', args[args.index("-p") + 1])
        self.assertIn("Propose a hello to S25", args[args.index("-p") + 1])

    def test_failed_entry_never_launches_grok(self):
        self.entry.write_text("raise SystemExit(2)\n")
        p = self.run_gate()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("HYDRATION_BLOCKED", p.stderr)
        self.assertFalse(self.capture.exists())

    def test_wrong_agent_never_launches_grok(self):
        self.entry.write_text('print("{\\\"status\\\":\\\"ENTRY_BRIEFING_LOADED\\\",\\\"agent\\\":\\\"codex\\\",\\\"execution_authority\\\":\\\"NONE\\\",\\\"git_head\\\":\\\"abc\\\"}")\n')
        p = self.run_gate()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("entry contract mismatch", p.stderr)
        self.assertFalse(self.capture.exists())


if __name__ == "__main__":
    unittest.main()
