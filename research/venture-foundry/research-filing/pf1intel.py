#!/usr/bin/env python3
"""PF1 research evidence filing: local SQLite, source-first and reproducible."""
import argparse
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCHEMA = '''
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS entities(id INTEGER PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, canonical_url TEXT UNIQUE, description TEXT NOT NULL DEFAULT '', bucket TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'candidate', created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS aliases(id INTEGER PRIMARY KEY, entity_id INTEGER NOT NULL REFERENCES entities(id), alias TEXT NOT NULL, UNIQUE(entity_id,alias));
CREATE TABLE IF NOT EXISTS sources(id INTEGER PRIMARY KEY, url TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', source_type TEXT NOT NULL, observed_at TEXT NOT NULL, content_hash TEXT, UNIQUE(url,observed_at));
CREATE TABLE IF NOT EXISTS observations(id INTEGER PRIMARY KEY, entity_id INTEGER NOT NULL REFERENCES entities(id), source_id INTEGER NOT NULL REFERENCES sources(id), statement TEXT NOT NULL, evidence_status TEXT NOT NULL, captured_at TEXT NOT NULL, UNIQUE(entity_id,source_id,statement));
CREATE TABLE IF NOT EXISTS links(id INTEGER PRIMARY KEY, subject_id INTEGER NOT NULL REFERENCES entities(id), predicate TEXT NOT NULL, object_id INTEGER NOT NULL REFERENCES entities(id), source_id INTEGER REFERENCES sources(id), note TEXT NOT NULL DEFAULT '', UNIQUE(subject_id,predicate,object_id));
CREATE TABLE IF NOT EXISTS search_runs(id INTEGER PRIMARY KEY, provider TEXT NOT NULL, query TEXT NOT NULL, started_at TEXT NOT NULL, outcome TEXT NOT NULL, details TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS idx_entities_bucket ON entities(bucket);
CREATE INDEX IF NOT EXISTS idx_observations_entity ON observations(entity_id);
CREATE INDEX IF NOT EXISTS idx_links_subject ON links(subject_id);
'''
BUCKETS = {'venture-studio','agent-control','investor-readiness','research-discovery','mobile-device','execution-infrastructure','partners','name-collision','other'}
EVIDENCE = {'source-claimed','source-inspected','independently-tested','proposed','unknown','contradicted'}

def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def canonical(raw):
    try: p = urllib.parse.urlsplit(raw.strip())
    except ValueError: raise ValueError('Invalid URL') from None
    if p.scheme.lower() not in ('https','http') or not p.hostname or p.username is not None or p.password is not None: raise ValueError('URL must be HTTP(S) without credentials')
    try: port = p.port
    except ValueError: raise ValueError('Invalid URL port') from None
    host=p.hostname.lower(); netloc=host + ((':'+str(port)) if port and port not in (80,443) else '')
    path=re.sub('/+', '/', p.path).rstrip('/')
    # GitHub identifies repositories case-insensitively; leave other providers case-sensitive.
    if host == 'github.com':
        parts=path.split('/')
        if len(parts)>=3:
            parts[1]=parts[1].lower(); parts[2]=re.sub(r'\.git$', '', parts[2], flags=re.I).lower(); path='/'.join(parts)
    query=urllib.parse.parse_qsl(p.query, keep_blank_values=True)
    query=[(k,v) for k,v in query if not (k.lower().startswith('utm_') or k.lower() in ('ref','source','fbclid','gclid'))]
    return urllib.parse.urlunsplit((p.scheme.lower(),netloc,path,urllib.parse.urlencode(query,doseq=True),''))

def connect(path):
    conn=sqlite3.connect(path,timeout=10); conn.row_factory=sqlite3.Row; conn.execute('PRAGMA foreign_keys=ON'); conn.execute('PRAGMA busy_timeout=10000'); conn.executescript(SCHEMA); return conn

def add_entity(c,name,kind,url,bucket,description='',status='candidate',aliases=()):
    if bucket not in BUCKETS: raise ValueError('Unknown bucket: '+bucket)
    if not name.strip() or not kind.strip(): raise ValueError('Name and kind are required')
    url=canonical(url) if url else None
    if not url:
        existing=c.execute('SELECT * FROM entities WHERE canonical_url IS NULL AND name=? AND kind=?',(name.strip(),kind.strip())).fetchone()
        if existing: return existing['id'],False
    if url:
        existing=c.execute('SELECT * FROM entities WHERE canonical_url=?',(url,)).fetchone()
        if existing:
            if name.casefold()!=existing['name'].casefold(): c.execute('INSERT OR IGNORE INTO aliases(entity_id,alias) VALUES(?,?)',(existing['id'],name.strip()))
            return existing['id'],False
    cur=c.execute('INSERT INTO entities(name,kind,canonical_url,description,bucket,status,created_at) VALUES(?,?,?,?,?,?,?)',(name.strip(),kind.strip(),url,description,bucket,status,now()))
    eid=cur.lastrowid
    for alias in aliases: c.execute('INSERT OR IGNORE INTO aliases(entity_id,alias) VALUES(?,?)',(eid,alias))
    return eid,True

def add_source(c,url,title='',source_type='primary',observed_at=None,content_hash=None):
    u=canonical(url); t=observed_at or now()
    c.execute('INSERT OR IGNORE INTO sources(url,title,source_type,observed_at,content_hash) VALUES(?,?,?,?,?)',(u,title,source_type,t,content_hash))
    return c.execute('SELECT id FROM sources WHERE url=? AND observed_at=?',(u,t)).fetchone()['id']

def observe(c,entity_id,source_id,statement,status):
    if status not in EVIDENCE: raise ValueError('Unknown evidence status: '+status)
    if not statement.strip(): raise ValueError('Observation must not be empty')
    c.execute('INSERT OR IGNORE INTO observations(entity_id,source_id,statement,evidence_status,captured_at) VALUES(?,?,?,?,?)',(entity_id,source_id,statement.strip(),status,now()))

def search(c,term):
    # LIKE metacharacters are escaped: searches are literal.
    v='%'+term.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')+'%'
    return c.execute("SELECT DISTINCT e.* FROM entities e LEFT JOIN aliases a ON a.entity_id=e.id LEFT JOIN observations o ON o.entity_id=e.id WHERE e.name LIKE ? ESCAPE '\\' OR e.description LIKE ? ESCAPE '\\' OR e.canonical_url LIKE ? ESCAPE '\\' OR a.alias LIKE ? ESCAPE '\\' OR o.statement LIKE ? ESCAPE '\\' ORDER BY e.name",(v,)*5).fetchall()

def github_search(query,pages=1,token=None,opener=urllib.request.urlopen):
    if not query.strip(): raise ValueError('Search query required')
    if not 1 <= pages <= 10: raise ValueError('Pages must be between 1 and 10')
    items=[]; incomplete=False; totals=[]
    for page in range(1,pages+1):
        q=urllib.parse.urlencode({'q':query,'per_page':100,'page':page})
        headers={'Accept':'application/vnd.github+json','User-Agent':'pf1-intelligence/1.0','X-GitHub-Api-Version':'2022-11-28'}
        if token: headers['Authorization']='Bearer '+token
        req=urllib.request.Request('https://api.github.com/search/repositories?'+q,headers=headers)
        try:
            with opener(req,timeout=20) as resp: data=json.load(resp)
        except urllib.error.HTTPError as e:
            raise RuntimeError('GitHub search failed: HTTP '+str(e.code)+'; check rate limits or credentials') from None
        except urllib.error.URLError as e: raise RuntimeError('GitHub search unavailable: '+str(e.reason)) from None
        results=data.get('items',[]); totals.append(data.get('total_count',0)); incomplete |= bool(data.get('incomplete_results'))
        for x in results:
            items.append({'name':x['full_name'],'url':canonical(x['html_url']),'description':x.get('description') or '', 'license':(x.get('license') or {}).get('spdx_id') or 'unknown','stars':x.get('stargazers_count'), 'updated_at':x.get('updated_at'),'archived':bool(x.get('archived'))})
        if len(results)<100: break
    total=totals[-1] if totals else 0
    return {'provider':'github_repository_search','query':query,'total_reported':total,'returned':len(items),'incomplete':incomplete or total>len(items),'items':items}

def import_bundle(c,bundle):
    ids={}; stats={'created':0,'existing':0,'observations':0,'links':0}
    if bundle.get('schema')!='pf1.research.bundle/1': raise ValueError('Unsupported bundle schema')
    for item in bundle.get('entities',[]):
        key=item['key']
        if key in ids: raise ValueError('Duplicate bundle key: '+key)
        eid,created=add_entity(c,item['name'],item.get('kind','project'),item.get('url'),item.get('bucket','other'),item.get('description',''),item.get('status','candidate'),item.get('aliases',[])); ids[key]=eid; stats['created' if created else 'existing']+=1
        for o in item.get('observations',[]):
            sid=add_source(c,o['url'],o.get('title',''),o.get('source_type','primary'),o.get('observed_at'))
            before=c.total_changes; observe(c,eid,sid,o['statement'],o.get('status','source-claimed')); stats['observations']+=c.total_changes-before
    for edge in bundle.get('links',[]):
        if edge['from'] not in ids or edge['to'] not in ids: raise ValueError('Unknown link endpoint')
        sid=add_source(c,edge['source']) if edge.get('source') else None
        before=c.total_changes; c.execute('INSERT OR IGNORE INTO links(subject_id,predicate,object_id,source_id,note) VALUES(?,?,?,?,?)',(ids[edge['from']],edge['predicate'],ids[edge['to']],sid,edge.get('note','')));stats['links']+=c.total_changes-before
    return stats

def import_registry(c, text, source_url, observed_at):
    """Index repository links from the existing markdown as leads; never assert verified claims."""
    sid=add_source(c,source_url,'PF1 competitive intelligence registry','internal-registry',observed_at)
    made=existing=observations=0
    for number,line in enumerate(text.splitlines(),1):
        for raw in re.findall(r'https?://github\.com/[^\s)\]>"\']+',line,flags=re.I):
            url=canonical(raw.rstrip('.,;:'))
            parts=urllib.parse.urlsplit(url).path.strip('/').split('/')
            if len(parts)<2: continue
            root='https://github.com/'+parts[0]+'/'+parts[1]
            eid,created=add_entity(c,parts[0]+'/'+parts[1],'github-repository',root,'research-discovery')
            made+=int(created);existing+=int(not created)
            statement='Registry line '+str(number)+': '+line.strip()[:800]
            before=c.total_changes; observe(c,eid,sid,statement,'source-claimed');observations+=c.total_changes-before
    return {'created':made,'existing':existing,'observations':observations,'scope':'GitHub repository links; other URLs remain in original registry'}

def import_hermes(c, items, observed_at):
    """File Hermes skill-search output without installing or inventing source URLs."""
    if not isinstance(items,list): raise ValueError('Hermes output must be a JSON array')
    sid=add_source(c,'https://github.com/NousResearch/hermes-agent','Hermes skills search','installed-tool',observed_at)
    created=existing=0
    for x in items:
        if not isinstance(x,dict) or not x.get('identifier') or not x.get('source'): raise ValueError('Hermes result missing identifier/source')
        name=str(x['source'])+'/'+str(x['identifier'])
        eid,is_new=add_entity(c,name,'hermes-skill',None,'research-discovery',str(x.get('description','')))
        created+=int(is_new);existing+=int(not is_new)
        observe(c,eid,sid,'Hermes search result; source='+str(x['source'])+'; identifier='+str(x['identifier'])+'; description='+str(x.get('description','')), 'source-claimed')
    return {'created':created,'existing':existing,'returned':len(items),'source':'installed Hermes search; resolve original source before reuse'}

def entity_view(c,eid):
    row=c.execute('SELECT * FROM entities WHERE id=?',(eid,)).fetchone()
    if not row: raise ValueError('Entity not found')
    return {'entity':dict(row),'aliases':[r['alias'] for r in c.execute('SELECT alias FROM aliases WHERE entity_id=?',(eid,))], 'observations':[dict(r) for r in c.execute('SELECT o.statement,o.evidence_status,o.captured_at,s.url,s.title,s.observed_at FROM observations o JOIN sources s ON s.id=o.source_id WHERE o.entity_id=? ORDER BY o.id',(eid,))], 'links':[dict(r) for r in c.execute('SELECT a.name subject,l.predicate,b.name object,l.note FROM links l JOIN entities a ON a.id=l.subject_id JOIN entities b ON b.id=l.object_id WHERE l.subject_id=? OR l.object_id=? ORDER BY l.id',(eid,eid))]}

def main(argv=None):
    p=argparse.ArgumentParser(description='PF1 source-backed research filing and graph');p.add_argument('--db',default='pf1-research.sqlite3');sp=p.add_subparsers(dest='cmd',required=True)
    sp.add_parser('init');i=sp.add_parser('import');i.add_argument('file'); ir=sp.add_parser('import-registry');ir.add_argument('file');ir.add_argument('--source-url',required=True);ir.add_argument('--observed-at',required=True); ih=sp.add_parser('import-hermes');ih.add_argument('file');ih.add_argument('--observed-at',required=True);a=sp.add_parser('add');a.add_argument('name');a.add_argument('--url');a.add_argument('--kind',default='project');a.add_argument('--bucket',choices=sorted(BUCKETS),default='other');a.add_argument('--description',default='');q=sp.add_parser('search');q.add_argument('term');v=sp.add_parser('show');v.add_argument('id',type=int);g=sp.add_parser('github');g.add_argument('query');g.add_argument('--pages',type=int,default=1);g.add_argument('--bucket',choices=sorted(BUCKETS),default='research-discovery');g.add_argument('--save',action='store_true');sp.add_parser('export');arg=p.parse_args(argv)
    try:
        with connect(arg.db) as c:
            if arg.cmd=='init': result={'database':arg.db,'status':'ready'}
            elif arg.cmd=='import':
                with open(arg.file,encoding='utf8') as f: result=import_bundle(c,json.load(f))
            elif arg.cmd=='import-registry':
                with open(arg.file,encoding='utf8') as f: result=import_registry(c,f.read(),arg.source_url,arg.observed_at)
            elif arg.cmd=='import-hermes':
                with open(arg.file,encoding='utf8') as f: result=import_hermes(c,json.load(f),arg.observed_at)
            elif arg.cmd=='add':
                eid,created=add_entity(c,arg.name,arg.kind,arg.url,arg.bucket,arg.description);result={'id':eid,'created':created}
            elif arg.cmd=='search': result=[dict(x) for x in search(c,arg.term)]
            elif arg.cmd=='show': result=entity_view(c,arg.id)
            elif arg.cmd=='export': result={'schema':'pf1.research.export/1','entities':[entity_view(c,r['id']) for r in c.execute('SELECT id FROM entities ORDER BY id')]}
            elif arg.cmd=='github':
                result=github_search(arg.query,arg.pages,os.environ.get('GITHUB_TOKEN'));c.execute('INSERT INTO search_runs(provider,query,started_at,outcome,details) VALUES(?,?,?,?,?)',('github',arg.query,now(),'ok',json.dumps({'returned':result['returned'],'incomplete':result['incomplete']})))
                if arg.save:
                    created=0
                    for x in result['items']:
                        eid,is_new=add_entity(c,x['name'],'github-repository',x['url'],arg.bucket,x['description']);created+=is_new
                        sid=add_source(c,x['url'],x['name'],'github-repository');observe(c,eid,sid,'GitHub search metadata: '+json.dumps({k:x[k] for k in ('license','stars','updated_at','archived')},sort_keys=True),'source-claimed')
                    result['created']=created
            print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,sqlite3.Error,RuntimeError,json.JSONDecodeError) as e:
        print('Error: '+str(e),file=sys.stderr);return 1
    return 0
if __name__=='__main__': sys.exit(main())
