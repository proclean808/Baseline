import {createServer} from 'node:http';
import {randomUUID, timingSafeEqual} from 'node:crypto';
const token=process.env.KLINK_TOKEN;
if(!token || token.length<32) throw Error('Set KLINK_TOKEN (32+ characters)');
const sessions=new Map();
const stages=['ingest','plan','execute','verify'];
function authorized(req){const a=Buffer.from(req.headers.authorization||''),b=Buffer.from('Bearer '+token);return a.length===b.length&&timingSafeEqual(a,b)}
createServer(async(req,res)=>{
const send=(status,data)=>{res.writeHead(status,{'content-type':'application/json','cache-control':'no-store'});res.end(JSON.stringify(data))};
if(req.url==='/health')return send(200,{status:'ok',mode:'local',adapters:'not configured'});
if(!authorized(req))return send(401,{error:'unauthorized'});
try{
if(req.method==='POST'&&req.url==='/sessions'){if(sessions.size>=100)return send(429,{error:'capacity'});const id=randomUUID();sessions.set(id,{id,stage:0,events:[]});return send(201,sessions.get(id))}
const m=/^\/sessions\/([a-f0-9-]+)$/.exec(req.url||'');if(!m||!sessions.has(m[1]))return send(404,{error:'not found'});
const s=sessions.get(m[1]);if(req.method==='GET')return send(200,s);
if(req.method!=='POST')return send(405,{error:'method'});
let body='';for await(const c of req){body+=c;if(body.length>16384)return send(413,{error:'too large'})}
const v=JSON.parse(body);if(s.stage>=4||v.stage!==stages[s.stage])return send(409,{error:'invalid transition'});
if(s.stage>=2)return send(503,{error:'execution and verification adapters not configured'});
if(typeof v.input!=='string'||!v.input.trim())return send(400,{error:'input required'});
s.events.push({stage:v.stage,input:v.input,at:new Date().toISOString(),status:'submitted'});s.stage++;return send(200,s);
}catch{return send(400,{error:'invalid request'})}
}).listen(8787,'127.0.0.1');
