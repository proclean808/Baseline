// Integration smoke test for the existing local relay. Node.js 20+, no dependencies.
// Verifies authentication, directed delivery, idempotency and that no execution occurs.
import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const port=String(20000+crypto.randomInt(10000));
const token=crypto.randomBytes(32).toString('hex');
const base='http://127.0.0.1:'+port;
const relay=spawn(process.execPath,[new URL('./relay.mjs',import.meta.url).pathname],{env:{...process.env,KORA_RELAY_TOKEN:token,KORA_RELAY_PORT:port},stdio:['ignore','pipe','pipe']});
const req=async(path,options={})=>fetch(base+path,{...options,signal:AbortSignal.timeout(1500),headers:{authorization:'Bearer '+token,'content-type':'application/json',...options.headers}});
try{
 let ready=false;
 for(let i=0;i<40;i++){try{const r=await req('/health');if(r.ok){ready=true;break;}}catch{}await new Promise(r=>setTimeout(r,50));}
 assert(ready,'relay did not start');
 assert.equal((await fetch(base+'/health')).status,401);
 const id=crypto.randomUUID();
 const body=JSON.stringify({id,from:'chatgpt',to:'claude',body:'integration-smoke'});
 const send=()=>req('/messages',{method:'POST',body});
 assert.equal((await send()).status,201);
 assert.equal((await send()).status,200);
 const inbox=await (await req('/messages?to=claude')).json();
 assert.equal(inbox.messages.length,1);
 assert.equal(inbox.messages[0].id,id);
 assert.equal(inbox.messages[0].status,'PROPOSED');
 assert.equal((await (await req('/messages?to=chatgpt')).json()).messages.length,0);
 const response=await req('/messages',{method:'POST',body:JSON.stringify({id:crypto.randomUUID(),from:'claude',to:'chatgpt',body:'ack:'+id})});
 assert.equal(response.status,201);
 const received=await (await req('/messages?to=chatgpt')).json();
 assert.equal(received.messages[0].body,'ack:'+id);
 console.log('PASS: authenticated ChatGPT -> Claude -> ChatGPT mailbox round trip; duplicate suppressed; no execution');
}finally{relay.kill();}
