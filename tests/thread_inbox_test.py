"""Behavioral tests: graph integrity, alternatives, privacy, repeat intake, and watchdog."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "thread_inbox.py"
spec = importlib.util.spec_from_file_location("thread_inbox", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def conversation(cid="conv1", text="selected answer"):
    def node(parent, role, body, time):
        return {"parent": parent, "children": [], "message": {"id": body, "author": {"role": role},
                "create_time": time, "content": {"parts": [body], "content_type": "text"}}}
    return {"id": cid, "title": "private title", "current_node": "b", "mapping": {
        "root": {"message": None, "parent": None, "children": ["u"]},
        "u": node("root", "user", "question", 1),
        "a": node("u", "assistant", "discarded alternative", 2),
        "b": node("u", "assistant", text, 3)}}


class InboxTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.inbox = self.root / "inbox"
        self.inbox.mkdir()
        self.state = self.root / "private"
        self.db = mod.connect(self.state)
        self.args = argparse.Namespace(conversation=["conv1"], seat=["seat-1", "seat-2", "seat-3", "seat-4", "seat-5"],
                                       max_messages=40, max_chars=24000)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def write(self, conversations):
        path = self.inbox / "conversations.json"
        path.write_text(json.dumps(conversations))
        return path

    def test_branch_raw_graph_and_five_seat_delivery(self):
        original = conversation()
        self.write([original])
        receipt = mod.scan(self.inbox, self.state, self.db, self.args)[0]
        self.assertEqual(receipt["imported_conversations"], 1)
        self.assertEqual(receipt["distributed_primers"], 5)
        snapshot = next((self.state / "snapshots").glob("*.json"))
        self.assertEqual(json.loads(snapshot.read_text()), original)
        contexts = list((self.state / "seats").glob("*/context/*.json"))
        self.assertEqual(len(contexts), 5)
        self.assertEqual(len({p.read_bytes() for p in contexts}), 1)
        primer = json.loads(contexts[0].read_text())
        self.assertEqual([m["node_id"] for m in primer["messages"]], ["u", "b"])
        self.assertNotIn("discarded alternative", contexts[0].read_text())
        self.assertEqual(snapshot.stat().st_mode & 0o777, 0o600)
        self.assertEqual(contexts[0].stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700)

    def test_idempotence_and_updated_snapshot(self):
        self.write([conversation()])
        mod.scan(self.inbox, self.state, self.db, self.args)
        again = mod.scan(self.inbox, self.state, self.db, self.args)[0]
        self.assertTrue(again["duplicate"])
        self.write([conversation(text="updated answer")])
        mod.scan(self.inbox, self.state, self.db, self.args)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0], 2)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM sources").fetchone()[0], 2)

    def test_numbered_zip_parts_and_no_zip_extraction(self):
        path = self.inbox / "account.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("exports/conversations_1.json", json.dumps([conversation()]))
            z.writestr("exports/conversations_2.json", json.dumps([conversation("other")]))
            z.writestr("../../escaped.txt", "never extracted")
        rows = mod.scan(self.inbox, self.state, self.db, self.args)
        self.assertEqual(rows[0]["imported_conversations"], 2)
        self.assertEqual(rows[0]["distributed_primers"], 5)
        self.assertFalse((self.root / "escaped.txt").exists())

    def test_missing_parent_and_cycle_fail_before_index_mutation(self):
        bad = conversation()
        bad["mapping"]["b"]["parent"] = "missing"
        self.write([bad])
        self.assertIn("error", mod.scan(self.inbox, self.state, self.db, self.args)[0])
        bad["mapping"]["b"]["parent"] = "b"
        self.write([bad])
        self.assertIn("error", mod.scan(self.inbox, self.state, self.db, self.args)[0])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM sources").fetchone()[0], 0)

    def test_watch_waits_for_stable_source_then_processes_once(self):
        self.write([conversation()])
        stable = {}
        self.assertEqual(mod.scan(self.inbox, self.state, self.db, self.args, stable), [])
        self.assertEqual(len(mod.scan(self.inbox, self.state, self.db, self.args, stable)), 1)
        self.assertEqual(mod.scan(self.inbox, self.state, self.db, self.args, stable), [])
        self.write([conversation(text="updated")])
        self.assertEqual(mod.scan(self.inbox, self.state, self.db, self.args, stable), [])
        self.assertEqual(len(mod.scan(self.inbox, self.state, self.db, self.args, stable)), 1)

    def test_missing_selection_never_shares_whole_account(self):
        self.write([conversation()])
        self.args.conversation = []
        self.args.seat = []
        receipt = mod.scan(self.inbox, self.state, self.db, self.args)[0]
        self.assertEqual(receipt["distributed_primers"], 0)
        self.assertFalse((self.state / "seats").exists())

    def test_bounded_context_and_unknown_selection(self):
        conv = conversation(text="x" * 100)
        limited = mod.primer(conv, "a" * 64, max_messages=40, max_chars=10)
        self.assertEqual(sum(len(m["text"]) for m in limited["messages"]), 10)
        self.assertTrue(limited["messages"][0]["truncated"])
        conv["current_node"] = "unknown"
        alternate = mod.primer(conv, "a" * 64)
        self.assertIsNotNone(alternate["selection_warning"])
        self.assertEqual(len(alternate["messages"]), 3)

    def test_duplicate_ids_in_parts_rejected(self):
        with zipfile.ZipFile(self.inbox / "account.zip", "w") as z:
            for n in range(2):
                z.writestr(f"conversations_{n}.json", json.dumps([conversation()]))
        self.assertIn("error", mod.scan(self.inbox, self.state, self.db, self.args)[0])

    def test_tampered_snapshot_refuses_distribution(self):
        self.write([conversation()])
        mod.scan(self.inbox, self.state, self.db, self.args)
        contexts = list((self.state / "seats").glob("*/context/*.json"))
        original_contexts = {p: p.read_bytes() for p in contexts}
        snapshot = next((self.state / "snapshots").glob("*.json"))
        altered = json.loads(snapshot.read_bytes())
        altered["mapping"]["b"]["message"]["content"]["parts"] = ["tampered answer"]
        snapshot.write_bytes(mod.canonical(altered))
        with self.assertRaisesRegex(ValueError, "snapshot integrity failure"):
            mod.distribute(self.state, self.db, self.args.conversation, self.args.seat, 40, 24000)
        self.assertEqual({p: p.read_bytes() for p in contexts}, original_contexts)


if __name__ == "__main__":
    unittest.main()
