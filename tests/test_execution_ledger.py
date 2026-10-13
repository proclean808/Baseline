"""Meaningful evidence-chain, concurrent-append, privacy, and corruption checks."""
import importlib.util
import json
import multiprocessing
import os
from pathlib import Path
import stat
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/execution_ledger.py"
spec = importlib.util.spec_from_file_location("execution_ledger", SCRIPT)
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)


def append_worker(directory, actor):
    ledger.record(directory, actor, "concurrent-task", "EXECUTED")


class ExecutionLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / "private-state"

    def append(self, **kwargs):
        return ledger.record(self.state, "worker-1", "task-1", "OBSERVED", **kwargs)

    def bytes(self):
        return (self.state / "events.jsonl").read_bytes()

    def test_append_parent_unique_events_and_permissions(self):
        first = self.append()
        second = ledger.record(self.state, "worker-2", "task-1", "VERIFIED", parent=first["event_id"])
        report = ledger.verify(self.state, expected_head=second["hash"])
        self.assertEqual(report["event_count"], 2)
        self.assertFalse(report["authenticated"])
        self.assertFalse(report["authorization_verified"])
        self.assertNotEqual(first["event_id"], second["event_id"])
        self.assertEqual(second["prev_hash"], first["hash"])
        self.assertEqual(stat.S_IMODE(self.state.stat().st_mode), 0o700)
        for name in (".lock", "events.jsonl"):
            self.assertEqual(stat.S_IMODE((self.state / name).stat().st_mode), 0o600)

    def test_rejects_empty_invalid_and_unknown_parent(self):
        for actor, task, phase in [("", "task", "OBSERVED"), ("worker", "", "OBSERVED"),
                                   (None, "task", "OBSERVED"), ("worker", "task", "SHIP"),
                                   ("worker\nsecret", "task", "OBSERVED")]:
            with self.assertRaises(ledger.LedgerError):
                ledger.record(self.state, actor, task, phase)
        with self.assertRaises(ledger.LedgerError):
            self.append(parent="00000000-0000-0000-0000-000000000001")
        self.assertEqual(ledger.verify(self.state)["event_count"], 0)

    def test_detects_tampering_and_refuses_append(self):
        self.append()
        target = self.state / "events.jsonl"
        event = json.loads(target.read_text())
        event["phase"] = "AUTHORIZED"
        target.write_text(json.dumps(event) + "\n")
        before = target.read_bytes()
        with self.assertRaisesRegex(ledger.LedgerError, "digest"):
            ledger.verify(self.state)
        with self.assertRaises(ledger.LedgerError):
            self.append()
        self.assertEqual(target.read_bytes(), before)

    def test_sequence_parent_and_prev_hash_enforced_even_if_rehashed(self):
        for field, value in [("seq", 2), ("seq", True), ("prev_hash", "1" * 64),
                             ("parent", "00000000-0000-0000-0000-000000000001")]:
            event = self.append()
            event[field] = value
            event["hash"] = ledger.digest(event)
            with self.assertRaises(ledger.LedgerError):
                ledger.validate((json.dumps(event) + "\n").encode())

    def test_evidence_only_stores_path_hash_and_detects_changed_bytes(self):
        evidence = self.root / "evidence.json"
        evidence.write_text('SECRET_SENTINEL_not_a_real_key')
        event = self.append(evidence_path=evidence)
        self.assertEqual(set(event["evidence"]), {"path", "sha256"})
        self.assertNotIn(b"SECRET_SENTINEL", self.bytes())
        self.assertTrue(ledger.verify(self.state, check_evidence=True)["evidence_checked"])
        evidence.write_text("modified evidence")
        self.assertEqual(ledger.verify(self.state)["status"], "CHAIN_VALID")
        with self.assertRaisesRegex(ledger.LedgerError, "Evidence bytes"):
            ledger.verify(self.state, check_evidence=True)

    def test_truncation_detected_with_retained_head_anchor(self):
        first = self.append()
        second = self.append()
        (self.state / "events.jsonl").write_text(json.dumps(first) + "\n")
        self.assertEqual(ledger.verify(self.state)["event_count"], 1)
        with self.assertRaisesRegex(ledger.LedgerError, "Expected head"):
            ledger.verify(self.state, expected_head=second["hash"])

    def test_partial_duplicate_and_unexpected_fields_rejected(self):
        event = self.append()
        with self.assertRaisesRegex(ledger.LedgerError, "Incomplete"):
            ledger.validate(self.bytes().rstrip(b"\n"))
        with self.assertRaisesRegex(ledger.LedgerError, "Duplicate JSON"):
            ledger.validate(b'{"seq":1,"seq":1}\n')
        event["message"] = "excluded input"
        event["hash"] = ledger.digest(event)
        with self.assertRaisesRegex(ledger.LedgerError, "Unexpected"):
            ledger.validate((json.dumps(event) + "\n").encode())

    def test_private_permissions_and_symlinks_fail_closed(self):
        self.append()
        target = self.state / "events.jsonl"
        os.chmod(target, 0o644)
        with self.assertRaisesRegex(ledger.LedgerError, "0600"):
            ledger.verify(self.state)
        self.append()
        actual = self.root / "other"
        target.rename(actual)
        target.symlink_to(actual)
        with self.assertRaises(OSError):
            self.append()
        alternate = self.root / "state-link"
        alternate.symlink_to(self.state, target_is_directory=True)
        with self.assertRaises(OSError):
            ledger.record(alternate, "worker", "task", "OBSERVED")

    def test_concurrent_writers_keep_complete_chain(self):
        self.append()
        ctx = multiprocessing.get_context("fork")
        processes = [ctx.Process(target=append_worker, args=(self.state, f"worker-{i}")) for i in range(8)]
        for process in processes:
            process.start()
        for process in processes:
            process.join(10)
            self.assertEqual(process.exitcode, 0)
        self.assertEqual(ledger.verify(self.state)["event_count"], 9)

    def test_cli_rejects_payload_serialization(self):
        with self.assertRaises(SystemExit) as error:
            ledger.main(["record", "--actor", "worker", "--task", "task", "--phase", "OBSERVED", "--message", "secret"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
