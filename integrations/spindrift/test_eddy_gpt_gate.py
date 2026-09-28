"""Meaningful fail-closed checks for the EddyGPT proposal brake."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

FILE = Path(__file__).with_name("eddy_gpt_gate.py")
spec = importlib.util.spec_from_file_location("eddy_gpt_gate", FILE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class DriftGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "state").mkdir()
        self.briefing = b'{"current_goal":"two phone hello"}\n'
        (self.repo / "state" / "briefing.json").write_bytes(self.briefing)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=Test",
                        "-c", "user.email=test@example.invalid", "commit", "--allow-empty",
                        "-qm", "fixture"], check=True)
        head = subprocess.check_output(["git", "-C", str(self.repo), "rev-parse", "HEAD"], text=True).strip()
        utterance = "Send a hello to the S25 and report the receipt"
        self.task = {"task_id": "t1", "origin_session": "voice-1", "utterance": utterance,
                     "utterance_sha256": hashlib.sha256(utterance.encode()).hexdigest(),
                     "anchor": "hello to the S25", "objective": "Send S25 a hello message",
                     "expected_outcome": "S25 publishes one receipt", "target_device_id": "S25",
                     "capability": "hello", "base_git_head": head,
                     "briefing_sha256": hashlib.sha256(self.briefing).hexdigest(),
                     "iteration": 0, "max_iterations": 2, "prior_fingerprints": []}

    def test_valid_request_is_only_a_proposal(self):
        errors, fingerprint = gate.validate(self.task, self.repo)
        self.assertEqual(errors, [])
        self.assertEqual(len(fingerprint), 64)

    def test_unanchored_voice_intent_blocks(self):
        self.task["anchor"] = "send the trade"
        self.assertIn("UNANCHORED_INTENT", gate.validate(self.task, self.repo)[0])

    def test_stale_context_blocks(self):
        self.task["base_git_head"] = "0" * 40
        self.task["briefing_sha256"] = "0" * 64
        errors, _ = gate.validate(self.task, self.repo)
        self.assertIn("STALE_GIT_HEAD", errors)
        self.assertIn("STALE_BRIEFING", errors)

    def test_repeat_or_unbounded_recursion_blocks(self):
        _, fingerprint = gate.validate(self.task, self.repo)
        self.task["prior_fingerprints"] = [fingerprint]
        self.assertIn("REPEATED_TASK", gate.validate(self.task, self.repo)[0])
        self.task["iteration"] = 2
        self.assertIn("LOOP_BUDGET_EXCEEDED", gate.validate(self.task, self.repo)[0])

    def test_bad_target_and_missing_parent_block(self):
        self.task["target_device_id"] = ["S26", "S25"]
        self.task["iteration"] = 1
        errors, _ = gate.validate(self.task, self.repo)
        self.assertIn("UNKNOWN_DEVICE", errors)
        self.assertIn("MISSING_PARENT_TASK", errors)

    def test_cli_returns_specific_correction_without_authority(self):
        self.task["anchor"] = "send a trade"
        path = self.repo / "voice.json"
        path.write_text(json.dumps(self.task))
        p = subprocess.run(["python3", str(FILE), "--input", str(path), "--repo", str(self.repo)],
                           text=True, capture_output=True)
        self.assertEqual(p.returncode, 2)
        result = json.loads(p.stdout)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertIn("exact phrase", result["correction_hint"])
        self.assertEqual(result["anti_drift_gates"]["intent"], "BLOCKED")
        self.assertEqual(result["anti_drift_gates"]["state"], "PASS")
        self.assertEqual(result["anti_drift_gates"]["execution_authorization"], "UNCONNECTED")
        self.assertEqual(result["execution_authority"], "NONE")


if __name__ == "__main__":
    unittest.main()
