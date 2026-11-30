#!/usr/bin/env python3
"""
Status-icon calibrator for the Ford 6000 CD red LCD (TP, TA-D, NEWS, the round disc icon).

Serves http://127.0.0.1:8771. The manual bit check found 23 icon bits that light something. This
tool lights them one at a time on the real glass so you can:
  * confirm or change the name of each bit (TP, TA, D, NEWS, TP_BOX, DISC1..6, ...),
  * for ring pieces, click on a round schematic where the piece sits (it stores the angle and radius),
  * light a whole named icon (all bits with that name) to check combinations such as TA + D = TA-D.
"Build ICON_BITS" prints the dict for faceplate_dashboard.py, plus the ring-piece positions.
Result file: probe/faceplate-emu/calib/icon_map.json. Light commands go through the dashboard on :8766.
"""
import argparse
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

CALIB_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calib"))
SAVE_FILE = os.path.join(CALIB_DIR, "icon_map.json")
DASH_URL = "http://127.0.0.1:8766"


def dash_post(path, obj):
    req = urllib.request.Request(DASH_URL + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=3).read())


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>6000 CD icon calibrator</title>
<style>
 :root{--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#38bdf8;--ok:#3fb950;--bad:#f85149;--mv:#f0b429}
 *{box-sizing:border-box} body{background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;margin:0;padding:14px;font-size:14px}
 h1{font-size:1.15rem;margin:0 0 8px} h2{font-size:.95rem;margin:0 0 8px;color:var(--acc)}
 .layout{display:grid;grid-template-columns:minmax(300px,440px) 1fr;gap:14px;align-items:start} @media(max-width:1000px){.layout{grid-template-columns:1fr}}
 .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px}
 button{background:#1f2631;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:6px 10px;font-weight:600;cursor:pointer;margin:3px 3px 3px 0}
 button.p{background:var(--acc);color:#0f172a;border-color:var(--acc)} button.no{background:var(--bad);color:#1a0505;border-color:var(--bad)}
 input[type=text]{background:#0d1117;color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:7px;width:100%}
 .chip{display:inline-block;padding:2px 9px;border-radius:99px;font-size:.78rem;border:1px solid var(--line);margin-right:6px}
 .chip.ok{color:var(--ok);border-color:var(--ok)} .chip.bad{color:var(--bad);border-color:var(--bad)}
 .mut{color:var(--mut)} .small{font-size:.8rem} .big{font-size:1.4rem;font-weight:800}
 table{border-collapse:collapse;width:100%;font-size:.82rem} th,td{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left}
 tr.cur{background:#1f2f45} tr{cursor:pointer} textarea{width:100%;height:230px;background:#090c10;color:var(--fg);border:1px solid var(--line);border-radius:6px;font:12px monospace}
 svg{width:100%;max-width:340px;background:#07090d;border:1px solid var(--line);border-radius:10px;display:block;margin:0 auto;cursor:crosshair}
 .names button.on{background:#1f6f3a;border-color:var(--ok)}
</style></head><body>
<h1>Ford 6000 CD icon calibrator <span id="chip" class="chip">dashboard ?</span><span id="prog" class="chip">0 / 23</span></h1>
<div class="layout">
 <div>
  <div class="card"><h2>1 · Current icon bit</h2>
   <div class="big" id="curName">-</div>
   <div class="mut small" id="curWhere"></div>
   <p class="small">Only this bit is lit. <b>Pick its name</b> (or type one), or press &ldquo;Nothing lit&rdquo;. For a ring piece press <b>Ring piece</b>, then click on the round schematic where it lit.</p>
   <div class="names" id="presets"></div>
   <input type="text" id="custom" placeholder="other name, then Enter" onkeydown="if(event.key==='Enter')setName($('custom').value)">
   <div style="margin-top:6px">
    <button class="p" onclick="armRing()" id="ringBtn">Ring piece: click on the schematic</button>
    <button class="no" onclick="setName('')">Nothing lit</button>
    <button onclick="resetRing()">Reset ring placements</button>
    <button onclick="step(-1)">&#9664; Back</button><button onclick="step(1)">Next &#9654;</button>
    <button onclick="lightCur()">Light again</button>
   </div>
  </div>
  <div class="card"><h2>2 · Light a whole icon</h2>
   <div class="small mut">Click a name to light every bit with that name, TA_L alone reads TA-L; TA_L + L_TO_D reads TA-D. OTHER_12_3 is unidentified: check what it lights.</div>
   <div id="groups"></div>
   <button onclick="lightAllIcons()">All icons</button><button onclick="clearLcd()">Clear</button>
  </div>
 </div>
 <div>
  <div class="card"><h2>Round-icon schematic (click where a ring piece lit)</h2>
   <svg id="ring" viewBox="0 0 300 300"></svg>
   <div class="small mut" style="text-align:center;margin-top:4px">angle is measured clockwise from the top; yellow dots = placed ring pieces, white = current</div>
  </div>
  <div class="card"><h2>Icon bits</h2>
   <label class="small"><input type="checkbox" id="allBits" onchange="rebuild()"> include the 17 bits that lit nothing</label>
   <table><thead><tr><th>RAM</th><th>Name</th><th>Position</th></tr></thead><tbody id="rows"></tbody></table>
   <div style="margin-top:6px"><button class="p" onclick="buildOut()">Build ICON_BITS</button></div>
   <textarea id="out" placeholder="ICON_BITS and ring positions appear here"></textarea>
  </div>
 </div>
</div>
<script>
const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg';
// bits that lit something in the manual check, with their provisional names
const LIT=[[12,3,'OTHER_12_3'],[12,2,'TP'],[12,1,'TA_L'],[21,6,'NEWS'],[21,5,'L_TO_D'],[20,2,'DISC1'],[20,1,'DISC2'],[20,3,'DISC3'],[20,6,'DISC4'],[20,5,'DISC5'],[20,7,'DISC6'],
 [13,7,'RING_L'],[13,6,'RING_L'],[13,5,'RING_L'],[13,3,'RING_L'],[13,2,'RING_L'],[13,1,'RING_L'],
 [14,7,'RING_R'],[14,6,'RING_R'],[14,5,'RING_R'],[14,3,'RING_R'],[14,2,'RING_R'],[14,1,'RING_R']];
const NOTHING=[[12,0],[13,4],[13,0],[14,4],[14,0],[20,4],[20,0],[21,7],[21,4],[39,7],[39,6],[39,5],[39,4],[39,3],[39,2],[39,1],[39,0]];
const PRESETS=['TP','OTHER_12_3','TA_L','L_TO_D','NEWS','DISC1','DISC2','DISC3','DISC4','DISC5','DISC6'];
let list=[], idx=0, recs={}, ringArmed=false; // recs["byte.bit"] = {name,x,y,angle,r}
const key=b=>b[0]+'.'+b[1];
async function api(p,b){const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:undefined);return r.json();}
async function lcd(b40){const r=await api('/api/lcd',{bytes:b40});if(!r.ok)$('curWhere').textContent='LCD error: '+(r.error||'dashboard down');return r.ok;}
function maskOf(pairs){const b=new Array(40).fill(0);pairs.forEach(([by,bt])=>b[by]|=1<<bt);return b;}
function rebuild(){list=LIT.map(x=>[x[0],x[1]]);if($('allBits').checked)NOTHING.forEach(x=>list.push(x));paint();}
function nameOf(b){const r=recs[key(b)];return(r&&r.name!==undefined)?r.name:'';}
function paintRing(){
  const s=$('ring');s.innerHTML='';
  const mk=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);s.appendChild(e);return e;};
  mk('circle',{cx:150,cy:150,r:130,fill:'none',stroke:'#3a424e','stroke-width':2});mk('circle',{cx:150,cy:150,r:85,fill:'none',stroke:'#2a313c','stroke-width':1,'stroke-dasharray':'4 4'});
  [[1,-45],[2,0],[3,45]].forEach(([n,y])=>{const t=mk('text',{x:105,y:155+y,fill:'#556',font_size:20,'text-anchor':'middle'});t.textContent=n;t.setAttribute('font-size','20');});
  [[4,-45],[5,0],[6,45]].forEach(([n,y])=>{const t=mk('text',{x:195,y:155+y,fill:'#556','text-anchor':'middle'});t.textContent=n;t.setAttribute('font-size','20');});
  list.forEach(b=>{const r=recs[key(b)];if(r&&r.x!==undefined){const cur=list[idx]&&key(list[idx])===key(b);mk('circle',{cx:r.x,cy:r.y,r:cur?8:6,fill:cur?'#fff':'#f0b429',stroke:'#000'});}});
}
function paint(){
  const done=LIT.filter(x=>nameOf(x)!==''||recs[key(x)]).length;$('prog').textContent=LIT.length+' bits';$('prog').className='chip ok';
  $('presets').innerHTML=PRESETS.map(n=>`<button class="${list[idx]&&nameOf(list[idx])===n?'on':''}" onclick="setName('${n}')">${n}</button>`).join('');
  $('rows').innerHTML=list.map((b,i)=>{const r=recs[key(b)],pos=r&&r.angle!==undefined?(Math.round(r.angle)+'&deg; '+(r.r<0.65?'inner':'outer')):'';
    return `<tr class="${i===idx?'cur':''}" onclick="gotoBit(${i})"><td>${b[0]}.${b[1]}</td><td><b>${nameOf(b)||'(not named yet)'}</b></td><td>${pos}</td></tr>`;}).join('');
  const names=[...new Set(list.map(nameOf).filter(Boolean))];
  $('groups').innerHTML=names.map(n=>`<button onclick="lightGroup('${n.replace(/'/g,'')}')">${n} (${list.filter(b=>nameOf(b)===n).length})</button>`).join('');
  const cur=list[idx];if(cur){$('curName').textContent='Bit '+cur[0]+'.'+cur[1]+'  ('+(idx+1)+' of '+list.length+')';$('curWhere').textContent='Now named: '+(nameOf(cur)||'(not named yet)');}
  paintRing();
}
async function lightCur(){const b=list[idx];if(b)await lcd(maskOf([b]));}
function gotoBit(i){ringArmed=false;$('ringBtn').textContent='Ring piece: click on the schematic';idx=Math.max(0,Math.min(list.length-1,i));paint();lightCur();}
function step(d){gotoBit(idx+d);}
async function save(){await api('/api/iconmap',{recs,saved:new Date().toISOString()});}
async function setName(n){const b=list[idx];if(!b)return;const r=recs[key(b)]||{};r.name=n.trim();recs[key(b)]=r;await save();$('custom').value='';if(idx<list.length-1)gotoBit(idx+1);else paint();}
async function resetRing(){ // remove every placed ball; pieces named by a placement go back to their default name
  if(!confirm('Remove all placed ring-piece balls?'))return;
  for(const k of Object.keys(recs)){const r=recs[k];delete r.x;delete r.y;delete r.angle;delete r.r;if(r.name==='RING')delete r.name;if(!Object.keys(r).length)delete recs[k];}
  await save();paint();$('curWhere').textContent='All ring placements removed.';
}
function armRing(){ringArmed=true;$('ringBtn').textContent='Now click the schematic where this piece lit...';}
$('ring').addEventListener('click',async e=>{
  const b=list[idx];if(!b)return;
  if(!ringArmed){$('curWhere').textContent='To place a ring piece, press "Ring piece" first, then click the schematic.';return;}const bb=$('ring').getBoundingClientRect(),x=(e.clientX-bb.left)/bb.width*300,y=(e.clientY-bb.top)/bb.height*300;
  const dx=x-150,dy=y-150,ang=(Math.atan2(dx,-dy)*180/Math.PI+360)%360,rr=Math.hypot(dx,dy)/130;
  const r=recs[key(b)]||{};r.x=x;r.y=y;r.angle=ang;r.r=rr;if(!r.name||r.name==='RING_L'||r.name==='RING_R')r.name='RING';recs[key(b)]=r;await save();
  ringArmed=false;$('ringBtn').textContent='Ring piece: click on the schematic';if(idx<list.length-1)gotoBit(idx+1);else paint();
});
function lightGroup(n){const pairs=list.filter(b=>nameOf(b)===n);lcd(maskOf(pairs));$('curWhere').textContent='Lit all '+pairs.length+' bit(s) named '+n;}
function lightAllIcons(){lcd(maskOf(list.filter(b=>nameOf(b)!=='')));$('curWhere').textContent='All named icon bits lit';}
function clearLcd(){lcd(new Array(40).fill(0));}
function buildOut(){
  const g={},ring=[];list.forEach(b=>{const n=nameOf(b);if(!n)return;(g[n]=g[n]||[]).push(b);const r=recs[key(b)];if(r&&r.angle!==undefined)ring.push({bit:key(b),angle:Math.round(r.angle),radius:r.r<0.65?'inner':'outer'});});
  const lines=['ICON_BITS = {'];Object.keys(g).forEach(n=>lines.push('    "'+n+'": ['+g[n].map(b=>'('+b[0]+', '+b[1]+')').join(', ')+'],'));lines.push('}');
  if(ring.length){lines.push('','# ring piece positions: angle clockwise from top, inner/outer ring');ring.sort((a,b)=>a.angle-b.angle).forEach(r=>lines.push('#   bit '+r.bit+': '+r.angle+' deg, '+r.radius));}
  $('out').value=lines.join('\n');
}
async function ping(){try{const r=await api('/api/ping');$('chip').textContent=r.ok?'dashboard :8766 ok':'dashboard: '+(r.why||'down');$('chip').className='chip '+(r.ok?'ok':'bad');}catch(e){$('chip').className='chip bad';}}
(async()=>{
  try{const s=await api('/api/iconmap');if(s&&s.recs)recs=s.recs;}catch(e){}
  rebuild();ping();setInterval(ping,4000);gotoBit(0);
})();
</script></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, ctype, code=200):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(json.dumps(obj).encode(), "application/json", code)

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/api/ping":
            try:
                st = json.loads(urllib.request.urlopen(DASH_URL + "/api/state", timeout=1).read())
                self._json({"ok": bool(st.get("connected")),
                            "why": "" if st.get("connected") else "ESP32 serial not connected"})
            except Exception:
                self._json({"ok": False, "why": "dashboard on :8766 not running"})
        elif p == "/api/iconmap":
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, "rb") as f:
                    self._send(f.read(), "application/json")
            else:
                self._json({})
        else:
            self._send(HTML.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        p = urlparse(self.path).path
        n = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(n) if n else b""
        try:
            if p == "/api/lcd":
                b40 = [int(b) for b in json.loads(raw)["bytes"]]
                if len(b40) != 40 or any(not 0 <= b <= 255 for b in b40):
                    raise ValueError("need 40 bytes in 0..255")
                out = dash_post("/api/cmd", {"cmd": "!LCD " + "".join(f"{b:02X}" for b in b40)})
                if not out.get("ok"):
                    raise RuntimeError(out.get("error", "dashboard refused the LCD frame"))
                self._json({"ok": True})
            elif p == "/api/iconmap":
                json.loads(raw)
                os.makedirs(CALIB_DIR, exist_ok=True)
                with open(SAVE_FILE, "wb") as f:
                    f.write(raw)
                self._json({"ok": True})
            else:
                self._json({"ok": False}, 404)
        except Exception as e:
            self._json({"ok": False, "error": str(e)}, 500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--http-port", type=int, default=8771)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    print(f"LCD icon calibrator on http://127.0.0.1:{args.http_port} (map saved to {SAVE_FILE})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
