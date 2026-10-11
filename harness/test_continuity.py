import json
import hashlib
import hmac
import sys
from continuity import encode
from pathlib import Path
import subprocess
import tempfile
import unittest
from continuity import Harness, REQUIRED, FIELDS

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for p in REQUIRED:
            file = self.root / p
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text('{}')
        subprocess.run(['git','init','-q',str(self.root)], check=True)
        subprocess.run(['git','-C',str(self.root),'add','.'], check=True)
        subprocess.run(['git','-C',str(self.root),'-c','user.name=test','-c','user.email=test@example.com','commit','-qm','fixture'], check=True)
        self.h = Harness(self.root, str(self.root / 'runtime.db'))
        self.addCleanup(self.h.db.close)
    def enter(self, name='a'):
        return self.h.enter(name,'codex','2026-10-02T09:49:08-07:00',[])
    def test_missing_entry(self):
        with self.assertRaises(ValueError): self.h.record('a','EXECUTE',{},0)
    def test_changed_source(self):
        self.enter()
        (self.root/'README.md').write_text('changed')
        with self.assertRaises(ValueError): self.h.record('a','EXECUTE',{},0)
    def test_missing_source(self):
        (self.root/'AGENTS.md').unlink()
        with self.assertRaises(FileNotFoundError): self.enter()
    def test_escape(self):
        with self.assertRaises(ValueError): self.h.enter('a', 'x', '2026-10-02T09:49:08-07:00', ['../outside'])
    def test_duplicate_session(self):
        self.enter()
        with self.assertRaises(Exception): self.enter()
        self.assertEqual(len(self.h.export()),1)
    def test_checkpoint_restoration(self):
        self.enter()
        state = {k: [] for k in FIELDS}
        state['objective'] = 'implement'
        state['next_action'] = 'verify'
        self.h.record('a','EXIT',state,0)
        with self.assertRaises(ValueError): self.h.record('a','OBSERVE',{},1)
        self.assertEqual(self.enter('b')['checkpoint'],state)
    def test_incomplete_egress(self):
        self.enter()
        with self.assertRaises(ValueError): self.h.record('a','EXIT',{},0)
        self.assertEqual(len(self.h.export()),1)
    def test_conflicting_writers(self):
        self.enter()
        second = Harness(self.root,str(self.root/'runtime.db'))
        self.addCleanup(second.db.close)
        self.h.record('a','OBSERVE',{},0)
        with self.assertRaises(ValueError): second.record('a','OBSERVE',{},0)
    def test_tampering(self):
        self.enter()
        self.h.db.execute("UPDATE events SET data='{}'")
        with self.assertRaises(ValueError): self.h.export()
    def test_expiry(self):
        self.enter()
        data = json.loads(self.h.db.execute('SELECT data FROM sessions').fetchone()[0])
        data['expires']='2000-01-01T00:00:00+00:00'
        self.h.db.execute('UPDATE sessions SET data=?',(json.dumps(data),))
        with self.assertRaises(ValueError): self.h.record('a','OBSERVE',{},0)
    def test_timestamp(self):
        with self.assertRaises(ValueError): self.h.enter('a','x','2026-10-02T09:49:08',[])
    def grant(self, argv, id='g1'):
        key = b'x'*32
        body = {'id':id, 'session':'a', 'argv':argv, 'repo':str(self.root),
                'head':self.h.active('a')['snapshot']['head'], 'expires':'2099-01-01T00:00:00+00:00'}
        return {'body':body,'signature':hmac.new(key,encode(body).encode(),hashlib.sha256).hexdigest()}, key
    def test_signed_execution_and_replay(self):
        self.enter()
        argv = [sys.executable,'-c','print(42)']
        grant,key = self.grant(argv)
        receipt = self.h.run('a',argv,grant,key)
        self.assertEqual(receipt['payload']['returncode'],0)
        with self.assertRaises(Exception): self.h.run('a',argv,grant,key)
    def test_wrong_command(self):
        self.enter()
        grant,key = self.grant(['echo','ok'])
        with self.assertRaises(ValueError): self.h.run('a',['echo','bad'],grant,key)
    def test_bad_signature(self):
        self.enter()
        grant,key = self.grant(['echo','ok'])
        with self.assertRaises(ValueError): self.h.run('a',['echo','ok'],grant,b'y'*32)
    def test_unknown_blocks_execution(self):
        self.enter()
        self.h.db.execute("INSERT INTO executions VALUES ('crash','a','RUNNING')")
        grant,key = self.grant(['echo','ok'])
        with self.assertRaises(ValueError): self.h.run('a',['echo','ok'],grant,key)

    def test_work_isolation(self):
        self.h.enter('a','codex','2026-10-02T09:49:08-07:00',[], 'one')
        self.h.record('a','EXIT',{k:[] for k in FIELDS},0)
        entered = self.h.enter('b','codex','2026-10-02T09:49:08-07:00',[], 'two')
        self.assertIsNone(entered['checkpoint'])

    def test_seventeen_instances(self):
        for n in range(17): self.enter(str(n))
        self.assertEqual(len(self.h.export()),17)

if __name__=='__main__': unittest.main()
