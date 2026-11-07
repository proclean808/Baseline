import unittest,tempfile,pathlib,sqlite3,json
import joyce
class Acceptance(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();joyce.DB=pathlib.Path(self.tmp.name)/"profiles.sqlite"
 def tearDown(self):self.tmp.cleanup()
 def test_workflow(self):
  p=joyce.intake({"founder":"Jonathan","company":"PlatFormula.One","intent":"Coordinate founder work with accountable AI agents"})
  self.assertEqual(p["assistant"],"Joyce")
  self.assertEqual(p["agent"]["company"],"PlatFormula.One")
  self.assertIn("PlatFormula.One",p["pitch"])
  with sqlite3.connect(joyce.DB) as db:self.assertEqual(db.execute("SELECT count(*) FROM profiles").fetchone()[0],1)
  self.assertEqual(joyce.answer(p,"What are you building?")["status"],"founder-stated")
  self.assertEqual(joyce.answer(p,"What is revenue?")["status"],"unresolved")
 def test_reject_empty(self):
  with self.assertRaises(ValueError):joyce.intake({"founder":"","company":"x","intent":"x"})
 def test_reject_oversized(self):
  with self.assertRaises(ValueError):joyce.intake({"founder":"x"*4001,"company":"x","intent":"x"})
if __name__=="__main__":unittest.main()
