#!/usr/bin/env python3
"""
Clock-digit calibrator for the Ford 6000 CD red LCD (four 7-segment digits in RAM bytes 15..19).

Serves http://127.0.0.1:8770. The manual bit check proved which clock bits light something; this
tool finds WHICH segment of the digit each bit is. For each digit the page lights its bits one at
a time on the real glass and you click the matching slot (A..G) on a 7-segment diagram.
Then you can verify with a test clock, and build a digit table for the dashboard.

Bits per digit (byte, bit), from the manual check of 2026-11-30:
  D1: 15.7 15.6 15.5                 (hours tens, only 3 bits)
  D2: 15.3 15.1 16.7 16.6 16.5 16.3 16.1
  D3: 17.7 17.5 17.3 17.2 17.1 18.7 18.5     (minutes tens)
  D4: 18.3 18.1 19.7 19.6 19.5 19.3 19.1
  colon: 17.6
The result is saved to probe/faceplate-emu/calib/clock_map.json.
Light/clear commands go through the live dashboard on :8766 (it owns the serial port).
"""
import argparse
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

CALIB_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calib"))
SAVE_FILE = os.path.join(CALIB_DIR, "clock_map.json")
DASH_URL = "http://127.0.0.1:8766"


def dash_post(path, obj):
    req = urllib.request.Request(DASH_URL + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=3).read())


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>6000 CD clock calibrator</title>
<style>
 :root{--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#38bdf8;--ok:#3fb950;--bad:#f85149}
 *{box-sizing:border-box} body{background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;margin:0;padding:14px;font-size:14px}
 h1{font-size:1.15rem;margin:0 0 8px} h2{font-size:.95rem;margin:0 0 8px;color:var(--acc)}
 .layout{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:14px;align-items:start} @media(max-width:1000px){.layout{grid-template-columns:1fr}}
 .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px}
 button{background:#1f2631;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:7px 12px;font-weight:600;cursor:pointer;margin:3px 3px 3px 0}
 button.p{background:var(--acc);color:#0f172a;border-color:var(--acc)} button.no{background:var(--bad);color:#1a0505;border-color:var(--bad)}
 input[type=text]{background:#0d1117;color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:7px;width:100%;font:18px monospace}
 .chip{display:inline-block;padding:2px 9px;border-radius:99px;font-size:.78rem;border:1px solid var(--line);margin-right:6px}
 .chip.ok{color:var(--ok);border-color:var(--ok)} .chip.bad{color:var(--bad);border-color:var(--bad)}
 .mut{color:var(--mut)} .small{font-size:.8rem} .big{font-size:1.5rem;font-weight:800}
 svg{width:100%;max-width:240px;background:#07090d;border:1px solid var(--line);border-radius:10px;display:block;margin:0 auto}
 .seg{stroke:#2a313c;stroke-width:15;stroke-linecap:round;cursor:pointer;fill:none} .seg:hover{stroke:#4a5666}
 .seg.used{stroke:#1f6f3a} .seg.dup{stroke:#9b2c2c} .seg.lit{stroke:#ff3b2f} .seg.pend{stroke:#f0b429}
 .lbl{fill:#e6edf3;font:bold 13px monospace;pointer-events:none;text-anchor:middle}
 table{border-collapse:collapse;width:100%;font-size:.82rem} th,td{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left}
 tr.cur{background:#1f2f45} textarea{width:100%;height:230px;background:#090c10;color:var(--fg);border:1px solid var(--line);border-radius:6px;font:12px monospace}
 .cc{padding:3px 9px;border-radius:6px;border:1px solid var(--line);cursor:pointer;font-size:.82rem;background:#1f2631}
 .cc.done{background:#1f6f3a;border-color:#3fb950} .cc.part{background:#5a4a12;border-color:#f0b429} .cc.cur{outline:2px solid #fff}
</style></head><body>
<h1>Ford 6000 CD clock calibrator <span id="chip" class="chip">dashboard ?</span><span id="prog" class="chip">0 / 24</span></h1>
<div class="layout">
 <div>
  <div class="card"><h2>1 · Map the four clock digits</h2>
   <div id="strip" style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px"></div>
   <div class="big" id="curName">-</div>
   <div class="mut small" id="curWhere"></div>
   <p class="small">Only this one bit is lit on the glass. <b>Click the slot on the diagram</b> where it lit (A top, B upper right, C lower right, D bottom, E lower left, F upper left, G middle). If nothing lit, press Skip. If <b>more than one segment</b> lit for this one bit, turn on &ldquo;Multiple segments&rdquo;, click every slot that lit, then press Confirm (or Enter).</p>
   <button class="no" onclick="skip()">Nothing lit (skip)</button>
   <button onclick="back()">&#9664; Back</button>
   <button onclick="lightCur()">Light again</button>
   <button id="multiBtn" onclick="toggleMulti()">Multiple segments: off</button>
   <button class="p" onclick="commit()">Confirm this bit (Enter)</button>
   <button onclick="restart()">Clear this digit</button>
   <button onclick="copyPrev()">Copy previous digit's answers here</button>
  </div>
  <div class="card"><h2>2 · Verify and test</h2>
   <button class="p" id="verBtn" onclick="toggleVerify()">Verify mode: off</button>
   <span class="small mut">When on, clicking a slot lights the bit assigned to it.</span>
   <div class="small" style="margin-top:8px">Show a clock on the glass (uses the map; colon is bit 17.6):</div>
   <input type="text" id="txt" maxlength="5" value="12:50" oninput="showClock()">
   <div style="margin-top:4px" id="quick"></div>
   <button class="p" onclick="runSweep()" id="sweepBtn">Run digit sweep (0-9 in every position)</button>
   <span class="small mut" id="sweepLbl"></span>
   <div class="small mut">If a digit looks wrong, the slot you clicked for one of its segments was probably off; fix it in the table on the right.</div>
  </div>
 </div>
 <div>
  <div class="card"><h2>7-segment diagram</h2>
   <svg id="dia" viewBox="0 0 140 240"></svg>
   <div class="small mut" style="text-align:center;margin-top:4px">dark = unassigned, green = assigned, red outline = two bits on one slot, bright red = lit now</div>
  </div>
  <div class="card"><h2>Assignments for this digit</h2>
   <table><thead><tr><th>Bit</th><th>RAM (byte.bit)</th><th>Slot</th><th></th></tr></thead><tbody id="rows"></tbody></table>
   <div style="margin-top:6px"><button class="p" onclick="buildTable()">Build digit table</button> <span class="small mut" id="msg"></span></div>
   <textarea id="out" placeholder="CLOCK_DIGITS appears here (digit -> {byte: mask}) for each position"></textarea>
  </div>
 </div>
</div>
<script>
const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg';
// bits of each digit, (byte, bit)
const DIG={D1:[[15,7],[15,6],[15,5]],
 D2:[[15,3],[15,1],[16,7],[16,6],[16,5],[16,3],[16,1]],
 D3:[[17,7],[17,5],[17,3],[17,2],[17,1],[18,7],[18,5]],
 D4:[[18,3],[18,1],[19,7],[19,6],[19,5],[19,3],[19,1]]};
const POS=['D1','D2','D3','D4'], COLON=[17,6];
const SLOTS={A:[30,25,110,25],B:[122,38,122,112],C:[122,128,122,202],D:[30,215,110,215],E:[18,128,18,202],F:[18,38,18,112],G:[30,120,110,120]};
const GL={'0':'A B C D E F','1':'B C','2':'A B D E G','3':'A B C D G','4':'B C F G','5':'A C D F G','6':'A C D E F G','7':'A B C','8':'A B C D E F G','9':'A B C D F G',' ':''};
let pos='D1', idx=0, maps={D1:{},D2:{},D3:{},D4:{}}, verify=false, lastLit=null, multi=false, pending=[];  // maps[pos]: "byte.bit" -> slot|null
const M=()=>maps[pos], key=b=>b[0]+'.'+b[1], bitsOf=p=>DIG[p];
async function api(p,b){const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:undefined);return r.json();}
async function lcd(b40){const r=await api('/api/lcd',{bytes:b40});if(!r.ok)$('curWhere').textContent='LCD error: '+(r.error||'dashboard down');return r.ok;}
function maskOf(pairs){const b=new Array(40).fill(0);pairs.forEach(([by,bt])=>b[by]|=1<<bt);return b;}
function buildDiagram(){
  const s=$('dia');s.innerHTML='';
  for(const [k,[x1,y1,x2,y2]] of Object.entries(SLOTS)){
    const l=document.createElementNS(NS,'line');l.setAttribute('x1',x1);l.setAttribute('y1',y1);l.setAttribute('x2',x2);l.setAttribute('y2',y2);
    l.setAttribute('class','seg');l.dataset.slot=k;l.onclick=()=>slotClick(k);s.appendChild(l);
    const t=document.createElementNS(NS,'text');t.setAttribute('class','lbl');t.setAttribute('x',(x1+x2)/2+(x1===x2?(x1>70?-17:17):0));t.setAttribute('y',(y1+y2)/2+(y1===y2?(y1<120?-13:24):4));t.textContent=k;s.appendChild(t);}
}
function slotsOf(p,b){const v=maps[p][key(b)];return Array.isArray(v)?v:(v?[v]:[]);}   // slots a bit lights (0, 1 or more)
function slotUsers(slot,p=pos){return bitsOf(p).filter(b=>slotsOf(p,b).includes(slot));}
function done(p){return bitsOf(p).filter(b=>key(b) in maps[p]).length;}
function paint(){
  document.querySelectorAll('.seg').forEach(l=>{const u=slotUsers(l.dataset.slot);l.classList.toggle('used',u.length===1);l.classList.toggle('dup',u.length>1);l.classList.toggle('lit',lastLit===l.dataset.slot);l.classList.toggle('pend',pending.includes(l.dataset.slot));});
  let tot=0;POS.forEach(p=>tot+=done(p));$('prog').textContent=tot+' / 24';$('prog').className='chip '+(tot===24?'ok':'');
  $('strip').innerHTML=POS.map(p=>{const n=done(p),m=bitsOf(p).length;return `<span class="cc ${n===m?'done':n?'part':''} ${p===pos?'cur':''}" onclick="gotoPos('${p}')">${p} ${n}/${m}</span>`;}).join('');
  const bs=bitsOf(pos),cur=idx<bs.length?bs[idx]:null;
  $('rows').innerHTML=bs.map((b,i)=>{const sa=slotsOf(pos,b),sl=key(b) in M()?(sa.length?sa.join(' + '):'(nothing)'):'';
    return `<tr class="${cur&&key(cur)===key(b)?'cur':''}" onclick="gotoBit(${i})"><td>${pos} #${i+1}</td><td>${b[0]}.${b[1]}</td><td><b>${sl}</b></td><td>${key(b) in M()?'<button onclick="event.stopPropagation();unset('+i+')">clear</button>':''}</td></tr>`;}).join('');
  if(cur){$('curName').textContent='Digit '+pos+' - bit '+(idx+1)+' of '+bs.length;$('curWhere').textContent='RAM byte '+cur[0]+' bit '+cur[1]+'. Click the slot where it lit.';}
  else{$('curName').textContent='Digit '+pos+': all bits answered';$('curWhere').textContent='Use verify mode and the test clock, or jump to another digit.';}
}
function nextOpen(p,i){ // next unanswered position after (p,i), scanning digits in order, wrapping
  const all=[];POS.forEach(pp=>bitsOf(pp).forEach((b,ii)=>all.push([pp,ii,b])));
  const cur=all.findIndex(x=>x[0]===p&&x[1]===i);
  for(let k=1;k<=all.length;k++){const x=all[(cur+k+all.length)%all.length];if(!(key(x[2]) in maps[x[0]]))return [x[0],x[1]];}
  return null;
}
function advance(){pending=[];const n=nextOpen(pos,idx);if(n){pos=n[0];idx=n[1];}else idx=bitsOf(pos).length;paint();lightCur();}
async function lightCur(){const bs=bitsOf(pos);if(idx>=bs.length)return;lastLit=null;await lcd(maskOf([bs[idx]]));paint();}
async function slotClick(slot){
  if(verify){const bs=slotUsers(slot);lastLit=slot;await lcd(maskOf(bs));paint();$('curWhere').textContent=bs.length?(pos+' slot '+slot+' = '+bs.map(key).join(', ')):(pos+' slot '+slot+' has no bit assigned');return;}
  const bs=bitsOf(pos);if(idx>=bs.length)return;
  if(multi){pending=pending.includes(slot)?pending.filter(x=>x!==slot):pending.concat(slot);paint();$('curWhere').textContent='Selected: '+(pending.join(' + ')||'none')+'. Press Confirm (Enter) when all lit slots are selected.';return;}
  M()[key(bs[idx])]=[slot];await save();advance();
}
async function commit(){const bs=bitsOf(pos);if(idx>=bs.length)return;
  if(!pending.length){$('curWhere').textContent='Nothing selected. Click the slot(s) that lit, or press Skip.';return;}
  M()[key(bs[idx])]=pending.slice();await save();advance();}
function toggleMulti(){multi=!multi;pending=[];$('multiBtn').textContent='Multiple segments: '+(multi?'ON (click all that lit, then Confirm)':'off');paint();}
async function skip(){const bs=bitsOf(pos);if(idx>=bs.length)return;M()[key(bs[idx])]=null;await save();advance();}
function back(){pending=[];idx=Math.max(0,Math.min(idx,bitsOf(pos).length)-1);paint();lightCur();}
function gotoBit(i){pending=[];idx=i;paint();lightCur();}
function gotoPos(p){pending=[];pos=p;const o=bitsOf(p).findIndex(b=>!(key(b) in maps[p]));idx=o<0?bitsOf(p).length:o;paint();lightCur();}
async function unset(i){delete M()[key(bitsOf(pos)[i])];await save();idx=i;paint();lightCur();}
async function restart(){if(!confirm('Clear all answers for '+pos+'?'))return;maps[pos]={};idx=0;await save();paint();lightCur();}
async function copyPrev(){ // only meaningful between digits with the same bit order (D2, D3, D4 have 7 bits)
  const i=POS.indexOf(pos);if(i<1||bitsOf(pos).length!==bitsOf(POS[i-1]).length)return;
  const prev=POS[i-1];maps[pos]={};bitsOf(prev).forEach((b,k)=>{const v=maps[prev][key(b)];if(v!==undefined)maps[pos][key(bitsOf(pos)[k])]=Array.isArray(v)?v.slice():v;});
  await save();idx=bitsOf(pos).length;paint();$('curWhere').textContent='Copied '+prev+' into '+pos+' by bit order. Check it with verify mode or the test clock.';}
function toggleVerify(){verify=!verify;$('verBtn').textContent='Verify mode: '+(verify?'ON (click a slot)':'off');}
async function save(){await api('/api/clockmap',{maps,pos,saved:new Date().toISOString()});}
function digitInfo(p,ch){ // bits to light for digit ch in position p, plus the slots that cannot be drawn exactly
  const need=new Set((GL[ch]||'').split(' ').filter(Boolean)),bits=[],covered=new Set();
  bitsOf(p).forEach(b=>{const sa=slotsOf(p,b);if(sa.length&&sa.every(x=>need.has(x))){bits.push(b);sa.forEach(x=>covered.add(x));}});
  return {bits,missing:[...need].filter(x=>!covered.has(x))};
}
function digitBits(p,ch){return digitInfo(p,ch).bits;}
async function showClock(){
  const raw=$('txt').value.replace(':',''),t=(' '+raw).slice(-4).padStart(4,' '),pairs=[COLON];
  POS.forEach((p,i)=>pairs.push(...digitBits(p,t[i])));
  await lcd(maskOf(pairs));$('curWhere').textContent='showing '+$('txt').value;
}
function tableFor(){ // CLOCK_DIGITS[pos][digit] = {byte: mask}
  const out={};POS.forEach(p=>{out[p]={};for(const d of Object.keys(GL)){if(d===' ')continue;const m={},info=digitInfo(p,d);
    info.bits.forEach(b=>{m[b[0]]=(m[b[0]]||0)|(1<<b[1]);});out[p][d]={m,missing:info.missing};}});return out;}
function buildTable(){
  const t=tableFor(),lines=['CLOCK_DIGITS = {'];
  POS.forEach(p=>{lines.push('    "'+p+'": {');for(const d of Object.keys(t[p])){const e=t[p][d],ks=Object.keys(e.m).sort((a,b)=>a-b);
    lines.push('        "'+d+'": {'+ks.map(k=>k+': 0x'+e.m[k].toString(16).toUpperCase().padStart(2,'0')).join(', ')+'},'+(e.missing.length?'  # cannot draw exactly: no usable bit for slot '+e.missing.join(','):''));}
    lines.push('    },');});
  lines.push('}','COLON_BIT = (17, 6)');$('out').value=lines.join('\n');
  const unans=POS.filter(p=>done(p)<bitsOf(p).length);$('msg').textContent=unans.length?('Digits not fully answered: '+unans.join(', ')):'built from the current map';
}
document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(multi&&e.key==='Enter'){e.preventDefault();commit();}});
let sweeping=false;
async function runSweep(){
  if(sweeping){sweeping=false;return;} sweeping=true;$('sweepBtn').textContent='Stop sweep';
  for(const d of '0123456789'){if(!sweeping)break;const pairs=[COLON];POS.forEach(p=>pairs.push(...digitBits(p,d)));
    await lcd(maskOf(pairs));$('sweepLbl').textContent='showing '+d+' in every position (D1 only if its map supports it)';await new Promise(r=>setTimeout(r,1800));}
  sweeping=false;$('sweepBtn').textContent='Run digit sweep (0-9 in every position)';$('sweepLbl').textContent='';
}
async function ping(){try{const r=await api('/api/ping');$('chip').textContent=r.ok?'dashboard :8766 ok':'dashboard: '+(r.why||'down');$('chip').className='chip '+(r.ok?'ok':'bad');}catch(e){$('chip').className='chip bad';}}
(async()=>{
  ['12:50','00:00','11:11','23:45','19:59','10:08'].forEach(c=>{const b=document.createElement('button');b.textContent=c;b.onclick=()=>{$('txt').value=c;showClock();};$('quick').appendChild(b);});
  try{const s=await api('/api/clockmap');if(s&&s.maps){maps=Object.assign(maps,s.maps);POS.forEach(p=>{for(const k of Object.keys(maps[p]))if(typeof maps[p][k]==='string')maps[p][k]=[maps[p][k]];});}}catch(e){}
  buildDiagram();ping();setInterval(ping,4000);
  const o=nextOpen('D4',DIG.D4.length-1);const first=POS.find(p=>done(p)<bitsOf(p).length);
  if(first){pos=first;idx=bitsOf(first).findIndex(b=>!(key(b) in maps[first]));}else{pos='D1';idx=bitsOf('D1').length;}
  paint();if(first)lightCur();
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
        elif p == "/api/clockmap":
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
            elif p == "/api/clockmap":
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
    ap.add_argument("--http-port", type=int, default=8770)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    print(f"LCD clock calibrator on http://127.0.0.1:{args.http_port} (map saved to {SAVE_FILE})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
