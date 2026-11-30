#!/usr/bin/env python3
"""
Manual LCD bit calibrator for the Ford 6000 CD red LCD (PCF8576-class, 40 bytes = 320 RAM bits).

Serves http://127.0.0.1:8768. No camera and no automation: the page lights bits on the real
glass through the live dashboard (faceplate_dashboard.py on :8766, which owns the serial port)
and YOU look at the display and give a verdict for every bit.

Display order in the guide: character cells C1..C12 (left to right), the special-icon bits,
then the clock (D1, D2, D3 + colon, D4). Each of the 320 bits gets one verdict:
  ok     the bit lights what the tool says it lights
  none   nothing visible lights up
  moved  something lights up, but not where/what the tool says (write what in the note)
Verdicts are saved to probe/faceplate-emu/calib/manual_map.json after every click.
"""
import argparse
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

CALIB_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calib"))
SAVE_FILE = os.path.join(CALIB_DIR, "manual_map.json")
DASH_URL = "http://127.0.0.1:8766"


def dash_post(path, obj):
    req = urllib.request.Request(DASH_URL + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=3).read())


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>6000 CD LCD manual calibrator</title>
<style>
 :root{--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#38bdf8;--ok:#3fb950;--bad:#f85149;--mv:#f0b429}
 *{box-sizing:border-box} body{background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;margin:0;padding:14px;font-size:14px}
 h1{font-size:1.15rem;margin:0 0 8px} h2{font-size:.95rem;margin:0 0 8px;color:var(--acc)}
 .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px}
 button{background:#1f2631;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:7px 12px;font-weight:600;cursor:pointer;margin:3px 3px 3px 0}
 button.p{background:var(--acc);color:#0f172a;border-color:var(--acc)} button.ok{background:var(--ok);color:#04130a;border-color:var(--ok)}
 button.no{background:var(--bad);color:#1a0505;border-color:var(--bad)} button.mv{background:var(--mv);color:#1c1300;border-color:var(--mv)}
 input[type=text]{background:#0d1117;color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:7px;width:100%}
 .chip{display:inline-block;padding:2px 9px;border-radius:99px;font-size:.78rem;border:1px solid var(--line);margin-right:6px}
 .chip.ok{color:var(--ok);border-color:var(--ok)} .chip.bad{color:var(--bad);border-color:var(--bad)}
 .mut{color:var(--mut)} .small{font-size:.8rem}
 .nav button{padding:6px 9px;font-size:.8rem} .nav button.cur{outline:2px solid var(--acc)}
 .cur-box{font-size:1.4rem;font-weight:800} .big{font-size:2rem;font-weight:800;color:var(--acc)}
 #grid{display:flex;flex-direction:column;gap:5px} .row{display:flex;align-items:center;gap:6px}
 .row .nm{width:150px;font-size:.78rem;color:var(--mut)} .cells{display:flex;flex-wrap:wrap;gap:2px}
 .b{width:17px;height:17px;border-radius:3px;background:#2a313c;border:1px solid #3a424e;cursor:pointer}
 .b.ok{background:var(--ok)} .b.none{background:var(--bad)} .b.moved{background:var(--mv)} .b.cur{outline:2px solid #fff}
 .b.nib{margin-left:6px}
 .layout{display:grid;grid-template-columns:minmax(340px,520px) 1fr;gap:14px} @media(max-width:1000px){.layout{grid-template-columns:1fr}}
 kbd{background:#222;border:1px solid #444;border-radius:4px;padding:1px 5px;font-size:.8rem}
 textarea{width:100%;height:150px;background:#090c10;color:var(--fg);border:1px solid var(--line);border-radius:6px;font:12px monospace}
</style></head><body>
<h1>Ford 6000 CD LCD manual calibrator <span id="chip" class="chip">dashboard ?</span><span id="prog" class="chip">0 / 320</span></h1>
<div class="layout">
 <div>
  <div class="card"><h2>Current bit</h2>
   <div class="cur-box" id="curName">-</div>
   <div class="mut small" id="curWhere"></div>
   <div class="small" style="margin:6px 0">The tool lights <b>only this bit</b> on the glass. Look at the display, then answer:</div>
   <button class="ok" onclick="verdict('ok')">&#10003; Correct (Y)</button>
   <button class="no" onclick="verdict('none')">&#10007; Nothing lights (N)</button>
   <button class="mv" onclick="verdict('moved')">&#8618; Lights elsewhere (M)</button><br>
   <input type="text" id="note" placeholder="if elsewhere: what lit up and where (e.g. 'C4 top bar', 'TP icon', 'colon')" onkeydown="if(event.key==='Enter'){verdict('moved')}">
   <div style="margin-top:6px">
    <button onclick="step(-1)">&#9664; Prev (&larr;)</button><button onclick="step(1)">Next &#9654; (&rarr;)</button>
    <button onclick="lightCur()">Light again (L)</button>
    <button onclick="nextUnset()">Next unanswered (U)</button>
   </div>
   <div class="small mut">Keys: <kbd>Y</kbd> correct &middot; <kbd>N</kbd> nothing &middot; <kbd>M</kbd> elsewhere (then type, Enter) &middot; <kbd>&larr;</kbd><kbd>&rarr;</kbd> move &middot; <kbd>L</kbd> light again</div>
  </div>
  <div class="card"><h2>Light a whole element</h2>
   <div class="small mut">Shows what the tool believes belongs to one character / icon group / clock digit, all at once.</div>
   <div class="nav" id="elNav"></div>
   <div style="margin-top:6px">
    <button class="p" onclick="lightElement(false)">Light element: best-guess segments</button>
    <button onclick="lightElement(true)">Light element: every bit</button>
    <button onclick="lightAll()">Lamp test (all 320)</button>
    <button onclick="clearLcd()">Clear display</button>
   </div>
  </div>
  <div class="card"><h2>Results</h2>
   <button class="p" onclick="makeReport()">Build report to paste back</button>
   <button onclick="resetAll()">Reset all verdicts</button>
   <textarea id="report" placeholder="Report appears here"></textarea>
  </div>
 </div>
 <div class="card"><h2>All 320 bits (click to jump) <span class="small mut">grey = unanswered, green = correct, red = nothing, amber = elsewhere</span></h2><div id="grid"></div></div>
</div>
<script>
const $=id=>document.getElementById(id);
// ---- layout model -----------------------------------------------------------------
// Nibble n (0..79) lives in byte n>>1; even n = high nibble (bits 7..4), odd n = low nibble (bits 3..0).
const nibBit=(n,b)=>[n>>1,(n&1)?b:b+4]; // b = 0..3 -> [byte, bit]
// Character cell k -> physical nibble indices for its 5 nibbles N0..N4 (measured on the bench 2026-11-30)
const CELLS=[
 [20,21,22,23,24],[15,16,17,18,19],[1,0,12,13,14],[6,5,4,3,2],[11,10,9,8,7],[72,71,70,69,68],
 [77,76,75,74,73],[63,64,65,66,67],[58,59,60,61,62],[53,54,55,56,57],[48,49,50,51,52],[43,44,45,46,47]];
// Provisional segment names per nibble position and bit value (inferred, may be wrong)
const SEG=[{4:'B',2:'C',8:'DP'},{8:'M',4:'J',2:'G2'},{8:'I',4:'A',2:'L'},{8:'K',4:'H',2:'G1'},{8:'D',4:'F',2:'E'}];
const bits={}; // key "byte.bit" -> {byte,bit,el,name,guess}
const elements=[];
function addEl(id,title,list){elements.push({id,title,bits:list});}
function mk(byte,bit,el,name,guess){const k=byte+'.'+bit;bits[k]={byte,bit,el,name,guess};return k;}
CELLS.forEach((nibs,ci)=>{const list=[];
  nibs.forEach((n,j)=>{for(let b=3;b>=0;b--){const v=1<<b,[by,bt]=nibBit(n,b),nm=SEG[j][v];
    list.push(mk(by,bt,'C'+(ci+1),nm?('segment '+nm):'(no segment guessed)',!!nm));}});
  addEl('C'+(ci+1),'Char '+(ci+1),list);});
// special icons: nibbles that are not part of any character cell or the clock
const iconA=[], iconB=[], iconC=[];
[25,26,27,28,29].forEach(n=>{for(let b=3;b>=0;b--){const [by,bt]=nibBit(n,b);iconA.push(mk(by,bt,'ICON-A','icon bit (unknown)',true));}});
[40,41,42].forEach(n=>{for(let b=3;b>=0;b--){const [by,bt]=nibBit(n,b);iconB.push(mk(by,bt,'ICON-B','icon bit (unknown)',true));}});
[78,79].forEach(n=>{for(let b=3;b>=0;b--){const [by,bt]=nibBit(n,b);iconC.push(mk(by,bt,'ICON-C','icon bit (unknown)',true));}});
addEl('ICON-A','Icons A (bytes 12-14)',iconA); addEl('ICON-B','Icons B (bytes 20-21)',iconB); addEl('ICON-C','Icons C (byte 39)',iconC);
// clock: bytes 15..19 (n30..n39). 7-seg names where known from the car frames.
const ONES={7:'D',6:'A',5:'G',3:'C',1:'B'}; // bits of the "main" byte of the ones digits (0x80=D 0x40=A 0x20=G 0x08=C 0x02=B)
const PREV={3:'E',1:'F'};                     // bits of the preceding low nibble (0x08=E 0x02=F)
function clk(id,title,parts){const list=[];parts.forEach(([by,bt,nm,g])=>list.push(mk(by,bt,id,nm,g)));addEl(id,title,list);}
const d1=[],d2=[],d3=[],d4=[];
for(let bt=7;bt>=4;bt--)d1.push([15,bt,'D1 segment (unknown)',true]);
for(let bt=3;bt>=0;bt--)d2.push([15,bt,PREV[bt]?('D2 segment '+PREV[bt]):'D2 (no segment guessed)',!!PREV[bt]]);
for(let bt=7;bt>=0;bt--)d2.push([16,bt,ONES[bt]?('D2 segment '+ONES[bt]):'D2 (no segment guessed)',!!ONES[bt]]);
for(let bt=7;bt>=0;bt--)d3.push([17,bt,bt===6?'COLON':'D3 segment (unknown)',bt!==5&&bt!==4&&bt!==0]);
for(let bt=7;bt>=4;bt--)d3.push([18,bt,'D3 segment (unknown)',bt===7||bt===5]);
for(let bt=3;bt>=0;bt--)d4.push([18,bt,PREV[bt]?('D4 segment '+PREV[bt]):'D4 (no segment guessed)',!!PREV[bt]]);
for(let bt=7;bt>=0;bt--)d4.push([19,bt,ONES[bt]?('D4 segment '+ONES[bt]):'D4 (no segment guessed)',!!ONES[bt]]);
clk('CLK-D1','Clock digit 1 (byte 15 high)',d1); clk('CLK-D2','Clock digit 2 (byte 15 low + 16)',d2);
clk('CLK-D3','Clock digit 3 + colon (byte 17 + 18 high)',d3); clk('CLK-D4','Clock digit 4 (byte 18 low + 19)',d4);
const order=[]; elements.forEach(e=>e.bits.forEach(k=>order.push(k)));
// ---- state ------------------------------------------------------------------------
let state={}; // key -> {v:'ok'|'none'|'moved', note}
let cur=0, curEl=elements[0].id;
async function api(path,body){const r=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:undefined);return r.json();}
async function lcd(b40){const r=await api('/api/lcd',{bytes:b40});if(!r.ok)flash('LCD error: '+(r.error||'dashboard down'));return r.ok;}
function flash(m){$('curWhere').textContent=m;}
function mask(keys){const b=new Array(40).fill(0);keys.forEach(k=>{const x=bits[k];b[x.byte]|=1<<x.bit;});return b;}
async function lightCur(){const k=order[cur];await lcd(mask([k]));}
function elOf(k){return bits[k].el;}
function refreshHeader(){
  const k=order[cur],x=bits[k]; curEl=x.el;
  $('curName').innerHTML=x.el+' &mdash; '+x.name+(x.guess?'':' <span class="mut">(not guessed)</span>');
  $('curWhere').textContent='byte '+x.byte+', bit '+x.bit+'  (RAM mask 0x'+(1<<x.bit).toString(16).toUpperCase().padStart(2,'0')+')  ['+(cur+1)+' / 320]';
  const st=state[k]; $('note').value=st&&st.note?st.note:'';
  const done=Object.keys(state).length; $('prog').textContent=done+' / 320 answered'; $('prog').className='chip '+(done===320?'ok':'');
  document.querySelectorAll('#elNav button').forEach(b=>b.classList.toggle('cur',b.dataset.id===curEl));
  document.querySelectorAll('.b').forEach(b=>b.classList.toggle('cur',b.dataset.k===k));
}
function paintGrid(){
  const g=$('grid'); g.innerHTML='';
  elements.forEach(e=>{const row=document.createElement('div');row.className='row';row.innerHTML='<div class="nm">'+e.title+'</div>';
    const c=document.createElement('div');c.className='cells';
    e.bits.forEach((k,i)=>{const d=document.createElement('div');d.className='b'+(i%4===0&&i?' nib':'')+(state[k]?' '+state[k].v:'');d.dataset.k=k;
      d.title=e.id+' '+bits[k].name+' (byte '+bits[k].byte+' bit '+bits[k].bit+')'+(state[k]&&state[k].note?' - '+state[k].note:'');
      d.onclick=()=>jump(order.indexOf(k));c.appendChild(d);});
    row.appendChild(c);g.appendChild(row);});
}
function jump(i){cur=Math.max(0,Math.min(319,i));refreshHeader();lightCur();}
function step(d){jump(cur+d);}
function nextUnset(){for(let i=1;i<=320;i++){const j=(cur+i)%320;if(!state[order[j]]){jump(j);return;}}flash('All 320 bits answered.');}
async function verdict(v){
  const k=order[cur]; state[k]={v,note:$('note').value.trim()}; await save(); paintGrid();
  if(v==='moved'&&!state[k].note){$('note').focus();refreshHeader();return;}
  if(cur<319)jump(cur+1);else refreshHeader();
}
async function save(){try{localStorage.setItem('lcd_manual',JSON.stringify(state));}catch(e){}
  await api('/api/manual',{state,bits,order,saved:new Date().toISOString()});}
function lightElement(all){const e=elements.find(x=>x.id===curEl);const keys=all?e.bits:e.bits.filter(k=>bits[k].guess);lcd(mask(keys));flash('Lit '+keys.length+' bits of '+e.title+(all?' (every bit)':' (best guess)'));}
function lightAll(){lcd(new Array(40).fill(255));flash('Lamp test: all 320 bits on');}
function clearLcd(){lcd(new Array(40).fill(0));flash('Display cleared');}
function resetAll(){if(!confirm('Clear all 320 verdicts?'))return;state={};save();paintGrid();refreshHeader();}
function makeReport(){
  const lines=['LCD manual calibration report','ok: '+Object.values(state).filter(s=>s.v==='ok').length+', none: '+Object.values(state).filter(s=>s.v==='none').length+', moved: '+Object.values(state).filter(s=>s.v==='moved').length+', unanswered: '+(320-Object.keys(state).length),''];
  order.forEach(k=>{const s=state[k],x=bits[k];if(s&&s.v!=='ok')lines.push(x.el+' | byte '+x.byte+' bit '+x.bit+' | guessed: '+x.name+' | '+s.v+(s.note?' | '+s.note:''));});
  $('report').value=lines.join('\n'); navigator.clipboard&&navigator.clipboard.writeText($('report').value).catch(()=>{});
}
document.addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT')return; const k=e.key.toLowerCase();
  if(k==='y')verdict('ok'); else if(k==='n')verdict('none'); else if(k==='m'){e.preventDefault();$('note').focus();}
  else if(k==='arrowright'||k===' '){e.preventDefault();step(1);} else if(k==='arrowleft')step(-1); else if(k==='l')lightCur(); else if(k==='u')nextUnset();
});
async function ping(){try{const r=await api('/api/ping');$('chip').textContent=r.ok?'dashboard :8766 ok':'dashboard: '+(r.why||'down');$('chip').className='chip '+(r.ok?'ok':'bad');}catch(e){$('chip').className='chip bad';}}
(async()=>{
  const nav=$('elNav'); elements.forEach(e=>{const b=document.createElement('button');b.textContent=e.id;b.dataset.id=e.id;b.title=e.title;
    b.onclick=()=>{jump(order.indexOf(e.bits[0]));lightElement(false);};nav.appendChild(b);});
  try{const s=await api('/api/manual');if(s&&s.state)state=s.state;}catch(e){}
  if(!Object.keys(state).length){try{state=JSON.parse(localStorage.getItem('lcd_manual')||'{}');}catch(e){}}
  paintGrid();refreshHeader();ping();setInterval(ping,4000);
  const first=order.findIndex(k=>!state[k]); jump(first<0?0:first);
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
        elif p == "/api/manual":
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
            elif p == "/api/manual":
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
    ap.add_argument("--http-port", type=int, default=8768)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    print(f"LCD manual calibrator on http://127.0.0.1:{args.http_port} (verdicts saved to {SAVE_FILE})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
