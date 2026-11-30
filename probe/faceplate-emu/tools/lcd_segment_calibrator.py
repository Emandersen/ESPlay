#!/usr/bin/env python3
"""
Segment-position calibrator for the Ford 6000 CD red LCD character cells.

Serves http://127.0.0.1:8769. The 12 character cells all use the same 14 segment bits
(N0: 4,2  N1: 8,4,2  N2: 8,4,2  N3: 8,4,2  N4: 8,4,2). The manual bit check already proved
which bits light a segment; this tool finds WHICH segment of the character each bit is.

Flow: pick one cell, the page lights its 14 bits one at a time on the real glass, and you click
the matching slot on a 14-segment diagram (top bar, upper-right vertical, ...). Then:
  * "Verify" mode: click a slot in the diagram to light the bit assigned to it,
  * test text: render real letters on all 12 cells through the map and compare with the glass,
  * "Font table": prints a FONT_14SEG dict (char -> 5 nibble hex digits) built from the map.
The result is saved to probe/faceplate-emu/calib/segment_map.json.
Light/clear commands go through the live dashboard on :8766 (it owns the serial port).
"""
import argparse
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

CALIB_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calib"))
SAVE_FILE = os.path.join(CALIB_DIR, "segment_map.json")
DASH_URL = "http://127.0.0.1:8766"


def dash_post(path, obj):
    req = urllib.request.Request(DASH_URL + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=3).read())


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>6000 CD segment calibrator</title>
<style>
 :root{--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#38bdf8;--ok:#3fb950;--bad:#f85149;--mv:#f0b429}
 *{box-sizing:border-box} body{background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;margin:0;padding:14px;font-size:14px}
 h1{font-size:1.15rem;margin:0 0 8px} h2{font-size:.95rem;margin:0 0 8px;color:var(--acc)}
 .layout{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:14px;align-items:start} @media(max-width:1000px){.layout{grid-template-columns:1fr}}
 .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px}
 button,select{background:#1f2631;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:7px 12px;font-weight:600;cursor:pointer;margin:3px 3px 3px 0}
 button.p{background:var(--acc);color:#0f172a;border-color:var(--acc)} button.no{background:var(--bad);color:#1a0505;border-color:var(--bad)}
 input[type=text]{background:#0d1117;color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:7px;width:100%;font:16px monospace}
 .chip{display:inline-block;padding:2px 9px;border-radius:99px;font-size:.78rem;border:1px solid var(--line);margin-right:6px}
 .chip.ok{color:var(--ok);border-color:var(--ok)} .chip.bad{color:var(--bad);border-color:var(--bad)}
 .mut{color:var(--mut)} .small{font-size:.8rem} .big{font-size:1.5rem;font-weight:800}
 svg{width:100%;max-width:330px;background:#07090d;border:1px solid var(--line);border-radius:10px;display:block;margin:0 auto}
 .seg{stroke:#2a313c;stroke-width:15;stroke-linecap:round;cursor:pointer;fill:none} .seg:hover{stroke:#4a5666}
 .seg.used{stroke:#1f6f3a} .seg.dup{stroke:#9b2c2c} .seg.lit{stroke:#ff3b2f}
 .cc{padding:3px 8px;border-radius:6px;border:1px solid var(--line);cursor:pointer;font-size:.78rem;background:#1f2631}
 .cc.done{background:#1f6f3a;border-color:#3fb950} .cc.part{background:#5a4a12;border-color:#f0b429} .cc.cur{outline:2px solid #fff}
 .lbl{fill:#e6edf3;font:bold 13px monospace;pointer-events:none;text-anchor:middle}
 table{border-collapse:collapse;width:100%;font-size:.82rem} th,td{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left}
 tr.cur{background:#1f2f45} textarea{width:100%;height:210px;background:#090c10;color:var(--fg);border:1px solid var(--line);border-radius:6px;font:12px monospace}
</style></head><body>
<h1>Ford 6000 CD segment calibrator <span id="chip" class="chip">dashboard ?</span><span id="prog" class="chip">0 / 168</span></h1>
<div class="layout">
 <div>
  <div class="card"><h2>1 · Calibrate the 12 character cells in order</h2>
   <div id="strip" style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px"></div>
   <label class="small">Jump to cell <select id="cellSel" onchange="pickCell()"></select></label>
   <div class="big" id="curName">-</div>
   <div class="mut small" id="curWhere"></div>
   <p class="small">Only this one bit is lit on the glass. <b>Click the matching slot in the diagram</b> where it lit (the slots are the standard 14-segment layout). If nothing lit, press Skip.</p>
   <button class="no" onclick="skip()">Nothing lit (skip)</button>
   <button onclick="back()">&#9664; Back</button>
   <button onclick="lightCur()">Light again</button>
   <button onclick="restart()">Clear this cell</button><br>
   <button onclick="copyPrev()">Copy previous cell&rsquo;s answers here</button>
   <button onclick="fillRest()">Fill empty cells from this one</button>
  </div>
  <div class="card"><h2>2 · Verify and test</h2>
   <button class="p" id="verBtn" onclick="toggleVerify()">Verify mode: off</button>
   <span class="small mut">When on, clicking a slot lights the bit assigned to it, so you can check the map.</span>
   <div class="small" style="margin-top:8px">Text on all 12 cells (uses the map):</div>
   <input type="text" id="txt" maxlength="12" value="ABCDEFGHIJKL" oninput="showText()">
   <div style="margin-top:4px">
    <button onclick="setTxt('ABCDEFGHIJKL')">A-L</button><button onclick="setTxt('MNOPQRSTUVWX')">M-X</button>
    <button onclick="setTxt('YZ0123456789')">Y-9</button><button onclick="setTxt('HALLO WORLD')">HALLO WORLD</button>
    <button onclick="setTxt('ESPLAY MK4')">ESPLAY MK4</button><button onclick="clearLcd()">Clear</button>
   </div>
   <div class="small mut">If a letter looks wrong on the glass, the slot you clicked for one of its segments was probably off; fix it in the table on the right.</div>
  </div>
 </div>
 <div>
  <div class="card"><h2>14-segment diagram</h2>
   <svg id="dia" viewBox="0 0 200 300"></svg>
   <div class="small mut" style="text-align:center;margin-top:4px">dark = unassigned, green = assigned, red outline = two bits on one slot, bright red = lit now</div>
  </div>
  <div class="card"><h2>Assignments</h2>
   <table><thead><tr><th>Bit</th><th>RAM (byte.bit)</th><th>Slot</th><th></th></tr></thead><tbody id="rows"></tbody></table>
   <div style="margin-top:6px"><button class="p" onclick="buildFont()">Build font table</button> <span class="small mut" id="msg"></span></div>
   <textarea id="font" placeholder="FONT_14SEG appears here (char -> N0..N4 nibble digits)"></textarea>
  </div>
 </div>
</div>
<script>
const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg';
const nibBit=(n,b)=>[n>>1,(n&1)?b:b+4];
const CELLS=[[20,21,22,23,24],[15,16,17,18,19],[1,0,12,13,14],[6,5,4,3,2],[11,10,9,8,7],[72,71,70,69,68],
 [77,76,75,74,73],[63,64,65,66,67],[58,59,60,61,62],[53,54,55,56,57],[48,49,50,51,52],[43,44,45,46,47]];
const NIBVALS=[[4,2],[8,4,2],[8,4,2],[8,4,2],[8,4,2]];
const BITIDS=[]; NIBVALS.forEach((vs,j)=>vs.forEach(v=>BITIDS.push({id:'N'+j+'/'+v,j,v})));  // the 14 segment bits of a cell
// slots of a standard 14-segment character
const SLOTS={A:[40,25,160,25],D:[40,275,160,275],B:[172,40,172,138],C:[172,162,172,260],F:[28,40,28,138],E:[28,162,28,260],
 G1:[40,150,95,150],G2:[105,150,160,150],I:[100,42,100,135],L:[100,165,100,258],H:[45,44,88,130],J:[155,44,112,130],K:[45,256,88,170],M:[155,256,112,170]};
const NAMES={A:'top bar',B:'upper right',C:'lower right',D:'bottom bar',E:'lower left',F:'upper left',G1:'middle left',G2:'middle right',
 H:'upper-left diagonal',I:'upper centre vertical',J:'upper-right diagonal',K:'lower-left diagonal',L:'lower centre vertical',M:'lower-right diagonal'};
// standard 14-segment letter shapes (slots lit per character)
const GL={A:'A B C E F G1 G2',B:'A B C D G2 I L',C:'A D E F',D:'A B C D I L',E:'A D E F G1 G2',F:'A E F G1 G2',G:'A C D E F G2',H:'B C E F G1 G2',
 I:'A D I L',J:'B C D E',K:'E F G1 J M',L:'D E F',M:'B C E F H J',N:'B C E F H M',O:'A B C D E F',P:'A B E F G1 G2',Q:'A B C D E F M',
 R:'A B E F G1 G2 M',S:'A C D F G1 G2',T:'A I L',U:'B C D E F',V:'E F K J',W:'B C E F K M',X:'H J K M',Y:'H J L',Z:'A D J K',
 '0':'A B C D E F','1':'B C','2':'A B D E G1 G2','3':'A B C D G1 G2','4':'B C F G1 G2','5':'A C D F G1 G2','6':'A C D E F G1 G2','7':'A B C',
 '8':'A B C D E F G1 G2','9':'A B C D F G1 G2','-':'G1 G2','_':'D','/':'J K','\\':'H M','*':'H I J K L M G1 G2','+':'G1 G2 I L','=':'D G1 G2',
 '<':'J M','>':'H K','!':'I','?':'A B G2 L',' ':''};
let cell=0, idx=0, maps=Array.from({length:12},()=>({})), verify=false;   // maps[c]: bitId -> slot | null
let lastLit=null;
const M=()=>maps[cell];
async function api(p,b){const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:undefined);return r.json();}
async function lcd(b40){const r=await api('/api/lcd',{bytes:b40});if(!r.ok)$('curWhere').textContent='LCD error: '+(r.error||'dashboard down');return r.ok;}
function cellBit(c,bitId){const x=BITIDS.find(b=>b.id===bitId),n=CELLS[c][x.j];return nibBit(n,Math.log2(x.v));}
function maskOf(pairs){const b=new Array(40).fill(0);pairs.forEach(([by,bt])=>b[by]|=1<<bt);return b;}
function buildDiagram(){
  const s=$('dia'); s.innerHTML='';
  for(const [k,[x1,y1,x2,y2]] of Object.entries(SLOTS)){
    const l=document.createElementNS(NS,'line');l.setAttribute('x1',x1);l.setAttribute('y1',y1);l.setAttribute('x2',x2);l.setAttribute('y2',y2);
    l.setAttribute('class','seg');l.dataset.slot=k;l.onclick=()=>slotClick(k);s.appendChild(l);
    const t=document.createElementNS(NS,'text');t.setAttribute('class','lbl');t.setAttribute('x',(x1+x2)/2+(x1===x2?(x1>100?-17:17):0));t.setAttribute('y',(y1+y2)/2+(y1===y2?(y1<150?-14:22):4));t.textContent=k;s.appendChild(t);}
  paint();
}
function slotUsers(slot,c=cell){return Object.keys(maps[c]).filter(k=>maps[c][k]===slot);}
function cellDone(c){return BITIDS.filter(b=>b.id in maps[c]).length;}
function paint(){
  document.querySelectorAll('.seg').forEach(l=>{const u=slotUsers(l.dataset.slot);l.classList.toggle('used',u.length===1);l.classList.toggle('dup',u.length>1);l.classList.toggle('lit',lastLit===l.dataset.slot);});
  let total=0; for(let c=0;c<12;c++)total+=cellDone(c);
  $('prog').textContent=total+' / 168'; $('prog').className='chip '+(total===168?'ok':'');
  $('strip').innerHTML=maps.map((_,c)=>{const n=cellDone(c);return `<span class="cc ${n===14?'done':n?'part':''} ${c===cell?'cur':''}" onclick="gotoCell(${c})">C${c+1} ${n}/14</span>`;}).join('');
  $('cellSel').value=cell;
  const cur=idx<14?BITIDS[idx]:null;
  $('rows').innerHTML=BITIDS.map((b,i)=>{const pr=cellBit(cell,b.id);const sl=b.id in M()?(M()[b.id]||'(nothing)'):'';
    return `<tr class="${cur&&cur.id===b.id?'cur':''}" onclick="gotoBit(${i})"><td>${b.id}</td><td>${pr[0]}.${pr[1]}</td><td><b>${sl}</b> <span class="mut">${sl&&NAMES[sl]?NAMES[sl]:''}</span></td><td>${b.id in M()?'<button onclick="event.stopPropagation();unset('+i+')">clear</button>':''}</td></tr>`;}).join('');
  if(cur){const pr=cellBit(cell,cur.id);$('curName').textContent='Cell '+(cell+1)+' of 12 - bit '+cur.id+'  ('+(idx+1)+' of 14)';$('curWhere').textContent='RAM byte '+pr[0]+' bit '+pr[1]+'. Click the slot where it lit.';}
  else{$('curName').textContent='Cell '+(cell+1)+': all 14 bits answered';$('curWhere').textContent='Use verify mode and the test text, or jump to another cell.';}
}
// next unanswered position after (c,i), scanning forward through the cells and wrapping; null when everything is answered
function nextOpen(c,i){for(let k=1;k<=168;k++){const p=((c*14+i)+k+168)%168,cc=(p/14)|0,ii=p%14;if(!(BITIDS[ii].id in maps[cc]))return [cc,ii];}return null;}
function firstOpenFrom(c){for(let k=0;k<168;k++){const p=(c*14+k)%168,cc=(p/14)|0,ii=p%14;if(!(BITIDS[ii].id in maps[cc]))return [cc,ii];}return null;}
function advance(){const n=nextOpen(cell,idx);if(n){cell=n[0];idx=n[1];}else idx=14;paint();lightCur();}
async function lightCur(){if(idx>=14)return;const pr=cellBit(cell,BITIDS[idx].id);lastLit=null;await lcd(maskOf([pr]));}
async function slotClick(slot){
  if(verify){const ids=slotUsers(slot);lastLit=slot;await lcd(maskOf(ids.map(i=>cellBit(cell,i))));paint();$('curWhere').textContent=ids.length?('cell '+(cell+1)+' slot '+slot+' = bit(s) '+ids.join(', ')):('cell '+(cell+1)+' slot '+slot+' has no bit assigned');return;}
  if(idx>=14)return; M()[BITIDS[idx].id]=slot; await save(); advance();
}
async function skip(){if(idx>=14)return;M()[BITIDS[idx].id]=null;await save();advance();}
function back(){idx=Math.max(0,(idx>=14?14:idx)-1);paint();lightCur();}
function gotoBit(i){idx=i;paint();lightCur();}
function gotoCell(c){cell=c;const o=BITIDS.findIndex(b=>!(b.id in maps[c]));idx=o<0?14:o;paint();lightCur();}
async function unset(i){delete M()[BITIDS[i].id];await save();idx=i;paint();lightCur();}
async function restart(){if(!confirm('Clear all answers for cell '+(cell+1)+'?'))return;maps[cell]={};idx=0;await save();paint();lightCur();}
function pickCell(){gotoCell(+$('cellSel').value);}
async function copyPrev(){if(cell===0)return;maps[cell]=JSON.parse(JSON.stringify(maps[cell-1]));await save();idx=14;paint();$('curWhere').textContent='Copied cell '+cell+' into cell '+(cell+1)+'. Check it with verify mode or the test text.';}
async function fillRest(){if(!confirm('Copy this cell\'s answers into every cell that has no answers yet?'))return;for(let c=0;c<12;c++)if(cellDone(c)===0)maps[c]=JSON.parse(JSON.stringify(M()));await save();paint();}
function toggleVerify(){verify=!verify;$('verBtn').textContent='Verify mode: '+(verify?'ON (click a slot)':'off');}
async function save(){await api('/api/segmap',{maps,cell,saved:new Date().toISOString()});}
function glyphBits(c,ch){const pairs=[];(GL[ch]||'').split(' ').filter(Boolean).forEach(s=>slotUsers(s,c).forEach(id=>pairs.push(cellBit(c,id))));return pairs;}
async function showText(){
  const t=$('txt').value.toUpperCase().padEnd(12,' ').slice(0,12), pairs=[];
  for(let c=0;c<12;c++)pairs.push(...glyphBits(c,t[c]));
  await lcd(maskOf(pairs)); $('curWhere').textContent='showing "'+t.trim()+'" on all 12 cells';
}
function setTxt(t){$('txt').value=t;showText();}
function clearLcd(){lcd(new Array(40).fill(0));}
function fontFor(c){const out={};Object.keys(GL).forEach(ch=>{const nib=[0,0,0,0,0];
  GL[ch].split(' ').filter(Boolean).forEach(s=>slotUsers(s,c).forEach(id=>{const x=BITIDS.find(b=>b.id===id);nib[x.j]|=x.v;}));
  out[ch]=nib.map(v=>v.toString(16).toUpperCase()).join('');});return out;}
function buildFont(){
  const fonts=maps.map((_,c)=>fontFor(c)), ref=JSON.stringify(fonts[0]), differ=[];
  fonts.forEach((f,c)=>{if(JSON.stringify(f)!==ref)differ.push(c+1);});
  const fmt=f=>'{\n'+Object.keys(f).map(ch=>'    '+JSON.stringify(ch)+': "'+f[ch]+'",').join('\n')+'\n}';
  const empty=maps.map((m,c)=>cellDone(c)<14?c+1:null).filter(Boolean);
  let txt='';
  if(!differ.length)txt='FONT_14SEG = '+fmt(fonts[0]);
  else{txt='# Cells differ in their segment layout: one font per cell\nFONT_14SEG_BY_CELL = [\n'+fonts.map((f,c)=>'    # cell '+(c+1)+'\n    '+fmt(f).replace(/\n/g,'\n    ')+',').join('\n')+'\n]';}
  $('font').value=txt;
  $('msg').textContent=(differ.length?('Cells with a different layout than cell 1: '+differ.join(', ')+'. '):'All 12 cells share one layout. ')+(empty.length?('Cells not fully answered: '+empty.join(', ')+'.'):'');
}
async function ping(){try{const r=await api('/api/ping');$('chip').textContent=r.ok?'dashboard :8766 ok':'dashboard: '+(r.why||'down');$('chip').className='chip '+(r.ok?'ok':'bad');}catch(e){$('chip').className='chip bad';}}
(async()=>{
  for(let c=0;c<12;c++){const o=document.createElement('option');o.value=c;o.textContent='Cell '+(c+1);$('cellSel').appendChild(o);}
  try{const st=await api('/api/segmap');
    if(st&&st.maps)maps=st.maps; else if(st&&st.map&&st.cell!==undefined)maps[st.cell]=st.map;   // older single-cell save
  }catch(e){}
  buildDiagram(); ping(); setInterval(ping,4000);
  const o=firstOpenFrom(0); if(o){cell=o[0];idx=o[1];}else{cell=0;idx=14;}
  paint(); if(idx<14)lightCur();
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
        elif p == "/api/segmap":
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
            elif p == "/api/segmap":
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
    ap.add_argument("--http-port", type=int, default=8769)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    print(f"LCD segment calibrator on http://127.0.0.1:{args.http_port} (map saved to {SAVE_FILE})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
