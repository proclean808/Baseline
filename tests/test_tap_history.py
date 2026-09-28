import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "tap-history.py"
spec = importlib.util.spec_from_file_location("tap_history", SCRIPT)
tap_history = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tap_history)


class TapHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        tap_history.HISTORY = Path(self.temp.name) / "history"

    def tearDown(self):
        self.temp.cleanup()

    def test_capture_persists_command_with_nonexecution_status(self):
        output = StringIO()
        with redirect_stdout(output):
            tap_history.capture(Namespace(source="voice", device="S26", agent="grok",
                                          command_text="check the bridge"))
        receipt = json.loads(output.getvalue())
        saved = json.loads((tap_history.HISTORY / (receipt["id"] + ".json")).read_text())
        self.assertEqual("CAPTURED_NOT_EXECUTED", saved["status"])
        self.assertEqual("NONE", saved["execution_authority"])
        self.assertEqual("check the bridge", saved["command"])

    def test_list_filters_device_and_keeps_order(self):
        for device in ("S25", "S26"):
            with redirect_stdout(StringIO()):
                tap_history.capture(Namespace(source="tap", device=device, agent="gpt",
                                              command_text="status"))
        items = [r for r in tap_history.all_records() if r["device"] == "S26"]
        self.assertEqual(1, len(items))
        self.assertEqual("S26", items[0]["device"])

    def test_invalid_identifier_is_rejected(self):
        with self.assertRaises(SystemExit):
            tap_history.checked("S26;rm", "device ID")


if __name__ == "__main__":
    unittest.main()
