// PlatFormula.One local agent handoff relay. Node.js 20+. No external dependencies.
// Both AI clients use their authorized Desktop Commander terminal on the SAME host.
// This relay is a mailbox, NOT a direct Claude/ChatGPT API or autonomous agent invocation.
// Bind to loopback only. Set KORA_RELAY_TOKEN to a random secret.
import http from 'node:http';
import crypto from 'node:crypto';
const token=process.env.KORA_RELAY_TOKEN;
if(!token || token.length<32) { console.error('Set KORA_RELAY_TOKEN (>=32 characters)'); process.exit(1); }
const port=Number(process.env.KORA_RELAY_PORT||8789);
const queue=[]; const seen=new Set(); const MAX=1000;
const reply=(res,code,data)=>{res.writeHead(code,{'content-type':'application/json','cache-control':'no-store'});res.end(JSON.stringify(data));};
const server=http.createServer(async(req,res)=>{
 const provided=(req.headers.authorization||'').replace(/^Bearer /,'');
 const a=Buffer.from(provided),b=Buffer.from(token);
 if(a.length!==b.length || !crypto.timingSafeEqual(a,b))return reply(res,401,{error:'unauthorized'});
 const url=new URL(req.url,'http://localhost');
 if(req.method==='GET'&&url.pathname==='/health')return reply(res,200,{ok:true,queued:queue.length});
 if(req.method==='GET'&&url.pathname==='/messages'){
  const recipient=url.searchParams.get('to');
  if(!['claude','chatgpt'].includes(recipient))return reply(res,400,{error:'to must be claude or chatgpt'});
  return reply(res,200,{messages:queue.filter(m=>m.to===recipient)});
 }
 if(req.method==='POST'&&url.pathname==='/messages'){
  let raw='';try{for await(const chunk of req){raw+=chunk;if(raw.length>16384)throw Error('too large');}
   const m=JSON.parse(raw);
   if(!['claude','chatgpt'].includes(m.from)||!['claude','chatgpt'].includes(m.to)||m.from===m.to||typeof m.body!=='string'||m.body.length>8000||typeof m.id!=='string'||!/^[-_a-zA-Z0-9]{8,100}$/.test(m.id))return reply(res,400,{error:'invalid message'});
   if(seen.has(m.id))return reply(res,200,{accepted:true,duplicate:true});
   const item={id:m.id,from:m.from,to:m.to,body:m.body,receivedAt:new Date().toISOString(),status:'PROPOSED'};
   queue.push(item);seen.add(m.id);while(queue.length>MAX){const old=queue.shift();seen.delete(old.id);}
   return reply(res,201,{accepted:true,id:m.id,status:'PROPOSED'});
  }catch(e){return reply(res,400,{error:'invalid request'});}
 }
 return reply(res,404,{error:'not found'});
});
server.listen(port,'127.0.0.1',()=>console.log('KORA relay listening on 127.0.0.1:'+port));
