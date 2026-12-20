import io, json, sqlite3, tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pf1intel import canonical, connect, add_entity, add_source, observe, import_bundle, search, entity_view, github_search, import_hermes

class FilingTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.conn=connect(str(Path(self.tmp.name)/'file.db'))
 def tearDown(self): self.conn.close();self.tmp.cleanup()
 def test_dedup_github_url_and_preserve_alias(self):
  x,new=add_entity(self.conn,'Original','project','https://github.com/Owner/Repo.git?utm_source=abc','other'); y,created=add_entity(self.conn,'Alias','project','https://github.com/owner/repo/','other')
  self.assertTrue(new);self.assertFalse(created);self.assertEqual(x,y);self.assertEqual(entity_view(self.conn,x)['aliases'],['Alias'])
 def test_distinct_same_names_not_merged(self):
  a,_=add_entity(self.conn,'Astra','project','https://one.example/astra','name-collision');b,_=add_entity(self.conn,'Astra','project','https://two.example/astra','name-collision');self.assertNotEqual(a,b);self.assertEqual(len(search(self.conn,'Astra')),2)
 def test_provenance_and_conflicts_coexist(self):
  e,_=add_entity(self.conn,'Candidate','project','https://github.com/o/a','other');s=add_source(self.conn,'https://github.com/o/a/LICENSE',observed_at='2026-12-19T00:00:00Z');observe(self.conn,e,s,'License is MIT','source-inspected');observe(self.conn,e,s,'License unclear','contradicted');v=entity_view(self.conn,e);self.assertEqual(len(v['observations']),2);self.assertIn('LICENSE',v['observations'][0]['url'])
 def test_failed_bundle_rolls_back(self):
  bundle={'schema':'pf1.research.bundle/1','entities':[{'key':'a','name':'ok','bucket':'other'},{'key':'b','name':'bad','bucket':'not-real'}]}
  with self.assertRaises(ValueError):
   with self.conn: import_bundle(self.conn,bundle)
  self.assertEqual(self.conn.execute('select count(*) from entities').fetchone()[0],0)
 def test_literal_search_and_url_safety(self):
  add_entity(self.conn,'100 percent','project',None,'other');self.assertEqual(len(search(self.conn,'%')),0)
  with self.assertRaises(ValueError): canonical('https://secret:password@example.org/path')
  with self.assertRaises(ValueError): canonical('file:///private')
 def test_github_incomplete_and_metadata(self):
  data={'total_count':101,'incomplete_results':False,'items':[{'full_name':'Acme/Thing','html_url':'https://github.com/Acme/Thing','stargazers_count':1,'license':{'spdx_id':'MIT'}}]}
  class Mock:
   def __enter__(self):return io.BytesIO(json.dumps(data).encode())
   def __exit__(self,*args):pass
  x=github_search('search',opener=lambda req,timeout:Mock());self.assertTrue(x['incomplete']);self.assertEqual(x['items'][0]['license'],'MIT')
 def test_hermes_round_trip_is_idempotent(self):
  items=[{'identifier':'official/research/a','source':'official','description':'Research a topic'}]
  first=import_hermes(self.conn,items,'2026-12-20T00:00:00Z');second=import_hermes(self.conn,items,'2026-12-20T00:00:00Z');self.assertEqual(first['created'],1);self.assertEqual(second['existing'],1);self.assertEqual(len(search(self.conn,'research/a')),1)
 def test_missing_entity_fails(self):
  with self.assertRaises(ValueError):entity_view(self.conn,999)
if __name__=='__main__':unittest.main()
