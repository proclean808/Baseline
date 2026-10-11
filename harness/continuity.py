"""Baseline continuity gate. Local receipts are evidence, never execution grants."""
import argparse
import datetime as dt
import hashlib
import hmac
import os
import json
from pathlib import Path
import sqlite3
import subprocess
import uuid

REQUIRED = ['README.md', 'AGENTS.md', '.council/duty-policy.json',
            'protocols/COUNCIL_ENTRY_EXIT.md', 'evidence/ledger/README.md']
FIELDS = ['objective', 'completed', 'unresolved', 'blockers', 'next_action',
          'outputs', 'mutations', 'receipts', 'retained_artifacts', 'unresolved_claims']

def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))

def digest(value):
    return hashlib.sha256(value).hexdigest()

class Harness:
    def __init__(self, repo, database):
        self.repo = Path(repo).resolve()
        self.db = sqlite3.connect(database, timeout=30, isolation_level=None)
        self.db.execute('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, data TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, data TEXT NOT NULL, hash TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS executions (id TEXT PRIMARY KEY, session TEXT, status TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS checkpoints (seq INTEGER PRIMARY KEY, session TEXT, work TEXT, data TEXT NOT NULL)')

    def snapshot(self, sources):
        head = subprocess.check_output(['git', '-C', str(self.repo), 'rev-parse', 'HEAD'], text=True).strip()
        files, contents = {}, {}
        for name in sorted(set(REQUIRED + sources)):
            path = (self.repo / name).resolve()
            if not path.is_relative_to(self.repo):
                raise ValueError('source escapes repository')
            raw = path.read_bytes()
            files[name] = digest(raw)
            contents[name] = raw.decode('utf-8')
        return {'head': head, 'files': files}, contents

    def event(self, phase, session, payload):
        row = self.db.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        item = {'id': str(uuid.uuid4()), 'at': dt.datetime.now(dt.timezone.utc).isoformat(),
                'phase': phase, 'session': session, 'previous': row[0] if row else None,
                'payload': payload, 'authority': 'LOCAL_EVIDENCE_ONLY'}
        raw = encode(item)
        self.db.execute('INSERT INTO events(data,hash) VALUES (?,?)', (raw, digest(raw.encode())))
        return item

    def enter(self, session, actor, opened_at, sources, work="default"):
        opened = dt.datetime.fromisoformat(opened_at)
        if opened.tzinfo is None or opened > dt.datetime.now(dt.timezone.utc):
            raise ValueError('opening time needs timezone and must not be future')
        if not session or not actor:
            raise ValueError('identity required')
        snap, contents = self.snapshot(sources)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            previous = self.db.execute('SELECT data FROM checkpoints WHERE work=? ORDER BY seq DESC LIMIT 1', (work,)).fetchone()
            data = {'work': work, 'actor': actor, 'opened_at': opened_at, 'sources': sources,
                    'snapshot': snap, 'status': 'ACTIVE', 'revision': 0,
                    'expires': (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)).isoformat()}
            self.db.execute('INSERT INTO sessions VALUES (?,?)', (session, encode(data)))
            receipt = self.event('ENTRY', session, data)
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise
        return {'opening': 'THREAD OPENED: ' + opened_at, 'receipt': receipt,
                'briefing': contents, 'checkpoint': json.loads(previous[0]) if previous else None}

    def active(self, session):
        row = self.db.execute('SELECT data FROM sessions WHERE id=?', (session,)).fetchone()
        if not row:
            raise ValueError('NO HYDRATION RECEIPT')
        data = json.loads(row[0])
        if data['status'] != 'ACTIVE' or dt.datetime.fromisoformat(data['expires']) <= dt.datetime.now(dt.timezone.utc):
            raise ValueError('session closed or expired')
        snap, _ = self.snapshot(data['sources'])
        if snap != data['snapshot']:
            raise ValueError('STALE HYDRATION: re-enter with a new session ID')
        return data

    def record(self, session, phase, payload, revision):
        if phase not in ['OBSERVE', 'PROPOSE', 'EXECUTE', 'VERIFY', 'FAILURE', 'EXIT']:
            raise ValueError('unsupported phase; canonicalization is external')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            data = self.active(session)
            if revision != data['revision']:
                raise ValueError('revision conflict')
            if phase == 'EXIT':
                if self.db.execute("SELECT 1 FROM executions WHERE status='RUNNING' AND session=?", (session,)).fetchone():
                    raise ValueError('unresolved execution prevents accounted exit')
                if any(k not in payload for k in FIELDS):
                    raise ValueError('incomplete accounted egress')
                self.db.execute('INSERT INTO checkpoints(session,work,data) VALUES (?,?,?)', (session, data['work'], encode(payload)))
                data['status'] = 'CLOSED'
            data['revision'] += 1
            self.db.execute('UPDATE sessions SET data=? WHERE id=?', (encode(data), session))
            receipt = self.event(phase, session, payload)
            self.db.execute('COMMIT')
            return {'receipt': receipt, 'revision': data['revision']}
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def run(self, session, argv, grant, key, timeout=60):
        # The trusted executor owns key; the model must not own its signer.
        if not argv or not isinstance(argv, list) or not all(isinstance(x, str) for x in argv):
            raise ValueError('argv must be nonempty string list')
        if len(key) < 32 or not 0 < timeout <= 300:
            raise ValueError('key or timeout invalid')
        body = grant['body']
        signature = hmac.new(key, encode(body).encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, grant['signature']):
            raise ValueError('INVALID SIGNED GRANT')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            data = self.active(session)
            if (body['session'] != session or body['argv'] != argv or
                body['repo'] != str(self.repo) or body['head'] != data['snapshot']['head'] or
                dt.datetime.fromisoformat(body['expires']) <= dt.datetime.now(dt.timezone.utc)):
                raise ValueError('grant scope or freshness mismatch')
            if self.db.execute("SELECT 1 FROM executions WHERE status='RUNNING'").fetchone():
                raise ValueError('ORDER UNKNOWN: unresolved execution blocks new execution')
            self.db.execute('INSERT INTO executions VALUES (?,?,?)', (body['id'], session, 'RUNNING'))
            self.event('EXECUTION_STARTED', session, {'grant_id': body['id'], 'argv': argv})
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise
        try:
            # Output is directed to private temporary files to avoid unlimited RAM use.
            import tempfile
            with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
                result = subprocess.run(argv, cwd=self.repo, stdout=out, stderr=err, timeout=timeout,
                                        env={k:v for k,v in os.environ.items() if k != 'BASELINE_GRANT_KEY'})
                def file_hash(file):
                    file.seek(0)
                    sha = hashlib.sha256()
                    while chunk := file.read(65536): sha.update(chunk)
                    return sha.hexdigest()
                evidence = {'returncode': result.returncode, 'stdout_sha256': file_hash(out),
                            'stderr_sha256': file_hash(err), 'grant_id': body['id']}
        except BaseException:
            # Timeout/interrupt may have left child effects. Do not clear RUNNING.
            self.db.execute('BEGIN IMMEDIATE')
            self.event('EXECUTION_UNKNOWN', session, {'grant_id': body['id']})
            self.db.execute('COMMIT')
            raise
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute("UPDATE executions SET status='FINISHED' WHERE id=?", (body['id'],))
            receipt = self.event('EXECUTION_FINISHED', session, evidence)
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise
        return receipt

    def export(self):
        previous = None
        result = []
        for raw, expected in self.db.execute('SELECT data,hash FROM events ORDER BY seq'):
            value = json.loads(raw)
            if digest(raw.encode()) != expected or value['previous'] != previous:
                raise ValueError('ledger integrity failure')
            previous = expected
            result.append({'event': value, 'sha256': expected})
        return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', required=True)
    p.add_argument('--db', required=True)
    sub = p.add_subparsers(dest='command', required=True)
    enter = sub.add_parser('enter')
    enter.add_argument('--session', required=True)
    enter.add_argument('--actor', required=True)
    enter.add_argument('--opened-at', required=True)
    enter.add_argument('--work', required=True)
    enter.add_argument('--source', action='append', default=[])
    record = sub.add_parser('record')
    record.add_argument('--session', required=True)
    record.add_argument('--phase', required=True)
    record.add_argument('--revision', required=True, type=int)
    record.add_argument('--payload', required=True, help='JSON file')
    run = sub.add_parser('run')
    run.add_argument('--session', required=True)
    run.add_argument('--grant', required=True)
    run.add_argument('--timeout', type=int, default=60)
    run.add_argument('argv', nargs=argparse.REMAINDER)
    sub.add_parser('export')
    args = p.parse_args()
    h = Harness(args.repo, args.db)
    if args.command == 'enter':
        result = h.enter(args.session, args.actor, args.opened_at, args.source, args.work)
    elif args.command == 'record':
        result = h.record(args.session, args.phase, json.loads(Path(args.payload).read_text()), args.revision)
    elif args.command == 'run':
        key = bytes.fromhex(os.environ['BASELINE_GRANT_KEY'])
        argv = args.argv[1:] if args.argv[:1] == ['--'] else args.argv
        result = h.run(args.session, argv, json.loads(Path(args.grant).read_text()), key, args.timeout)
    else:
        result = h.export()
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
