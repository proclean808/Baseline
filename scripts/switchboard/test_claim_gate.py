import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("gate",Path(__file__).with_name("claim_gate.py"))
gate=importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
class GateTests(unittest.TestCase):
    def test_claim_never_self_verifies(self):
        result=gate.classify("Done. Deployed https://example.com", [{"model_says":"verified"}])
        self.assertEqual(result["status"],"UNVERIFIED")
        self.assertEqual(result["receipt_count_accepted"],0)
        self.assertEqual(len(result["claims"]),2)
    def test_no_claim(self):
        self.assertEqual(gate.classify("Hello")["status"],"NO_COMPLETION_CLAIM")
    def test_hash_deterministic(self):
        self.assertEqual(gate.classify("abc")["payload_sha256"],__import__("hashlib").sha256(b"abc").hexdigest())
if __name__=="__main__":unittest.main()
