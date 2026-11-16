// CLI for the local Claude <-> ChatGPT handoff mailbox (Node 20+).
// Commands: health | inbox claude|chatgpt | send claude|chatgpt claude|chatgpt "message"
// Env: KORA_RELAY_TOKEN, optional KORA_RELAY_URL (defaults to loopback).
import crypto from 'node:crypto';
const [action,from,to,...words]=process.argv.slice(2);
const base=process.env.KORA_RELAY_URL||'http://127.0.0.1:8789';
const token=process.env.KORA_RELAY_TOKEN;
if(!token || token.length<32)throw Error('KORA_RELAY_TOKEN missing or too short');
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base)&&!/^https:\/\//.test(base))throw Error('Use loopback HTTP or HTTPS relay URL');
let route,method='GET',body;
if(action==='health')route='/health';
else if(action==='inbox'&&['claude','chatgpt'].includes(from))route='/messages?to='+from;
else if(action==='send'&&['claude','chatgpt'].includes(from)&&['claude','chatgpt'].includes(to)&&from!==to&&words.length){
 route='/messages';method='POST';body=JSON.stringify({id:crypto.randomUUID(),from,to,body:words.join(' ')});
}else throw Error('Usage: health | inbox <claude|chatgpt> | send <from> <to> <message>');
const r=await fetch(base+route,{method,headers:{authorization:'Bearer '+token,'content-type':'application/json'},body,signal:AbortSignal.timeout(10000)});
const response=await r.text();console.log(response);if(!r.ok)process.exitCode=1;
