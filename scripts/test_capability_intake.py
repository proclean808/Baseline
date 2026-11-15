"""Contract tests for capability intake routing."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/capability_intake.py"
class IntakeTests(unittest.TestCase):
 def test_real_manifest_routes(self):
  with tempfile.TemporaryDirectory() as d:
   out=pathlib.Path(d)
   # Script intentionally constrains outputs to repository paths; use a repository-relative temporary destination.
   dest="intake/generated-test"
   try:
    result=subprocess.run([sys.executable,str(SCRIPT),"--output",dest],cwd=ROOT,capture_output=True,text=True)
    self.assertEqual(result.returncode,0,result.stderr)
    data=json.loads(result.stdout)
    self.assertEqual(data["validated"],5)
    self.assertEqual(data["status"],"staged-not-deployed")
    for target in data["destinations"]:
     queue=json.loads((ROOT/dest/(target.replace("/","__")+".json")).read_text())
     self.assertEqual(queue["destination"],target)
     self.assertTrue(all(x["status"]=="awaiting-license-and-adapter-review" for x in queue["candidates"]))
   finally:
    import shutil
    shutil.rmtree(ROOT/dest,ignore_errors=True)
if __name__=="__main__":unittest.main()
