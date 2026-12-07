import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { posix } from 'node:path';
const hash = value => createHash('sha256').update(value).digest('hex');
function scoped(path) {
  if (typeof path !== 'string' || !path || path.startsWith('/') || path.includes('\\') || path.split('/').some(p => !p || p === '.' || p === '..')) throw Error('invalid repository-relative scope');
  return path;
}
function validate(receipt, commit, scope, canonicalHash) {
  const { receipt_hash, ...payload } = receipt;
  if (payload.status !== 'ENTRY_READY' || payload.repository !== 'proclean808/Baseline' || payload.commit !== commit || payload.source_context !== scope || !payload.instance_id || !payload.role || hash(JSON.stringify(payload)) !== receipt_hash) throw Error('invalid or mismatched hydration receipt');
  for (const p of ['AGENTS.md','.council/duty-policy.json','protocols/COUNCIL_ENTRY_EXIT.md','schemas/council-duty.schema.json']) if (payload.canonical_sha256?.[p] !== canonicalHash(p)) throw Error('governance hash mismatch: ' + p);
}
if (process.argv[2] === '--self-test') {
  const scope='docs/operations', commit='a'.repeat(40), h=hash('fixture');
  const payload={status:'ENTRY_READY',repository:'proclean808/Baseline',commit,source_context:scope,instance_id:'test',role:'test',canonical_sha256:Object.fromEntries(['AGENTS.md','.council/duty-policy.json','protocols/COUNCIL_ENTRY_EXIT.md','schemas/council-duty.schema.json'].map(p=>[p,h]))};
  const receipt={...payload,receipt_hash:hash(JSON.stringify(payload))};
  validate(receipt,commit,scope,()=>h);
  assert.throws(()=>validate(receipt,commit,'other',()=>h));
  assert.throws(()=>validate(receipt,'b'.repeat(40),scope,()=>h));
  assert.throws(()=>validate({...receipt,role:'tampered'},commit,scope,()=>h));
  assert.throws(()=>validate(receipt,commit,scope,()=>hash('different')));
  for(const bad of ['/tmp','a/../b','a//b','a\\b']) assert.throws(()=>scoped(bad));
  console.log('PASS: 9 continuity checks (synthetic fixture; not an execution grant)');
} else {
  try {
    const [, , receiptPath, rawScope, rawHandoff] = process.argv;
    const scope=scoped(rawScope), handoff=scoped(rawHandoff);
    if(!handoff.startsWith(scope+'/')) throw Error('handoff outside selected scope');
    const root=execFileSync('git',['rev-parse','--show-toplevel'],{encoding:'utf8'}).trim();
    const git=(...args)=>execFileSync('git',args,{cwd:root,maxBuffer:1024*1024});
    const commit=git('rev-parse','HEAD').toString().trim();
    const receipt=JSON.parse(readFileSync(receiptPath,'utf8'));
    validate(receipt,commit,scope,p=>hash(git('show',commit+':'+p)));
    const docs=[];
    for(let d=scope;;d=posix.dirname(d)) { for(const name of ['AGENTS.override.md','AGENTS.md']) { const path=d==='.'?name:d+'/'+name; try { docs.unshift({path,content:git('show',commit+':'+path).toString()}); break; } catch {} } if(d==='.') break; }
    const content=git('show',commit+':'+handoff).toString();
    console.log(JSON.stringify({status:'BRIEF_READY',commit,scope,receipt_id:receipt.receipt_id,instructions:docs,handoff:{path:handoff,content},authority:'none; independent grant required'},null,2));
  } catch(e) { console.error('BRIEF_BLOCKED: '+e.message); process.exitCode=2; }
}
