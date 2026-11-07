import json, sqlite3, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
DB=Path(__file__).parent/"private"/"founders.sqlite"
def intake(data):
    required=("founder","company","intent")
    if any(not isinstance(data.get(k),str) or not data[k].strip() for k in required):
        raise ValueError("Founder, company and intent are required")
    if any(len(data[k])>4000 for k in required): raise ValueError("Field too long")
    profile={k:data[k].strip() for k in required}
    profile["assistant"]="Joyce"
    profile["created_at"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
    profile["agent"]={"name":"Joyce","company":profile["company"],"mission":profile["intent"],"authority":"draft-only","sources":["founder intake"]}
    profile["pitch"]=f'{profile["company"]} is building toward this founder-stated goal: {profile["intent"]}. Founder: {profile["founder"]}. Market size, traction and financial claims require evidence.'
    DB.parent.mkdir(mode=0o700,exist_ok=True)
    with sqlite3.connect(DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS profiles(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
        cur=db.execute("INSERT INTO profiles(payload) VALUES (?)",(json.dumps(profile),))
        profile["id"]=cur.lastrowid
    return profile
def answer(profile, question):
    q=question.lower()
    if any(w in q for w in ("revenue","traction","valuation","market size","investor")):
        return {"answer":"Not established by supplied evidence.","sources":[],"status":"unresolved"}
    return {"answer":profile["company"]+": "+profile["intent"],"sources":["founder intake #"+str(profile["id"])],"status":"founder-stated"}
HTML="""<!doctype html><meta name="viewport" content="width=device-width"><title>Joyce | PlatFormula.One</title>
<style>body{max-width:640px;margin:40px auto;padding:20px;background:#101824;color:#eee;font:18px system-ui}input,textarea,button{display:block;width:95%;padding:12px;margin:14px 0}pre{white-space:pre-wrap}</style>
<h1>Welcome. I’m Joyce.</h1><p>Let’s capture your company’s direction.</p>
<form id="f"><input name="founder" placeholder="Founder name" required><input name="company" placeholder="Company identity" required><textarea name="intent" placeholder="What are you building, and for whom?" required></textarea><button>Create company profile</button></form>
<pre id="out"></pre><form id="q" hidden><input name="question" placeholder="Ask an investor question" required><button>Ask Joyce</button></form>
<script>let profile;const out=document.getElementById('out');document.getElementById('f').onsubmit=async e=>{e.preventDefault();let r=await fetch('/intake',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});profile=await r.json();out.textContent=JSON.stringify(profile,null,2);document.getElementById('q').hidden=!r.ok};document.getElementById('q').onsubmit=async e=>{e.preventDefault();let r=await fetch('/qa',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:profile.id,question:new FormData(e.target).get('question')})});out.textContent=JSON.stringify(await r.json(),null,2)}</script>"""
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path!="/": self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.end_headers();self.wfile.write(HTML.encode())
    def do_POST(self):
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size>16000: raise ValueError("Request too large")
            data=json.loads(self.rfile.read(size))
            if self.path=="/intake":result=intake(data)
            elif self.path=="/qa":
                with sqlite3.connect(DB) as db:row=db.execute("SELECT payload FROM profiles WHERE id=?",(int(data["id"]),)).fetchone()
                if not row:raise ValueError("Profile missing")
                profile=json.loads(row[0]);profile["id"]=data["id"]
                result=answer(profile,str(data["question"]))
            else:self.send_error(404);return
            body=json.dumps(result).encode();self.send_response(200)
        except (ValueError,KeyError,TypeError,sqlite3.Error) as e:
            body=json.dumps({"error":str(e)}).encode();self.send_response(400)
        self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(body)
if __name__=="__main__":HTTPServer(("127.0.0.1",18080),Handler).serve_forever()
