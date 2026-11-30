#!/usr/bin/env python3
"""
Camera-assisted segment calibrator for the Ford 6000 CD red LCD (PCF8576-class, 40 bytes of RAM).

Serves http://127.0.0.1:8767 (localhost is a secure context, so getUserMedia works).
LCD frames go out through the live dashboard (faceplate_dashboard.py on :8766), which owns
the serial port and must already be running.

Browser flow:
  1. Dark frame     all 40 RAM bytes 0x00
  2. Lamp frame     all 40 RAM bytes 0xFF; the lit area becomes the region of interest and
                    the photo becomes the layout map that results are drawn on
  3. Sweep          one RAM bit at a time (unknown bits only, or all 320); each frame is
                    compared with the dark frame and the lit pixels are located
  4. Review         click a marker or row, light that bit on the real glass, type a label
                    (TP, TA-D, NEWS, ...) or place it by hand if the camera missed it
  5. Save           calib/segmap.json plus contact sheets (calib/contact_*.jpg) to read

Everything lands in probe/faceplate-emu/calib/. Nothing here talks to the car or any CAN bus.
"""
import argparse
import json
import os
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import faceplate_dashboard as fd  # noqa: E402

CALIB_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calib"))
DASH_URL = "http://127.0.0.1:8766"
STATUS = {"phase": "idle"}  # last progress report posted by the page


def known_bit_mask():
    """40 byte masks of the RAM bits already used by character cells or the clock digits."""
    saved = fd.FONT_14SEG.get("#")
    fd.FONT_14SEG["#"] = "6EEEE"  # all 14 segments of a cell (the 15th bit is the dot)
    mask = [0] * 40
    for clk in ("18:88", "28:88"):
        _, b40 = fd.encode_text_to_40bytes("#" * 12, colon_on=True, clock_str=clk)
        for i, b in enumerate(b40):
            mask[i] |= b
    if saved is None:
        del fd.FONT_14SEG["#"]
    else:
        fd.FONT_14SEG["#"] = saved
    return mask


def dash_post(path, obj):
    req = urllib.request.Request(
        DASH_URL + path,
        data=json.dumps(obj).encode(),
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(req, timeout=3).read()


def send_lcd(b40):
    out = json.loads(dash_post("/api/cmd", {"cmd": "!LCD " + "".join(f"{b:02X}" for b in b40)}))
    if not out.get("ok"):
        raise RuntimeError(out.get("error", "dashboard refused the LCD frame"))


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>6000 CD LCD calibrator</title>
<style>
 :root{--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#38bdf8;--ok:#3fb950;--warn:#f0b429;--bad:#f85149}
 *{box-sizing:border-box}
 body{background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;margin:0;padding:14px;font-size:14px}
 h1{font-size:1.15rem;margin:0 0 10px} h2{font-size:.95rem;margin:0 0 8px;color:var(--acc)}
 .grid{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:14px;align-items:start}
 @media(max-width:1000px){.grid{grid-template-columns:1fr}}
 .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px}
 video,canvas{background:#000;border:1px solid var(--line);border-radius:6px;width:100%;display:block}
 button{background:#1f2631;color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:7px 11px;font-weight:600;cursor:pointer;margin:3px 3px 3px 0}
 button.p{background:var(--acc);color:#0f172a;border-color:var(--acc)} button:disabled{opacity:.45;cursor:default}
 input,select{background:#0d1117;color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:5px 7px}
 input[type=number]{width:70px} input.lab{width:110px}
 .chip{display:inline-block;padding:2px 9px;border-radius:99px;font-size:.78rem;border:1px solid var(--line);margin-right:6px}
 .chip.ok{color:var(--ok);border-color:var(--ok)} .chip.bad{color:var(--bad);border-color:var(--bad)}
 .mut{color:var(--mut)} .small{font-size:.8rem}
 #stage{position:relative;cursor:crosshair} #ov{position:absolute;left:0;top:0;width:100%;height:100%;border:0;background:transparent}
 table{border-collapse:collapse;width:100%;font-size:.82rem} th,td{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left}
 tr.sel{background:#1f2f45} tr:hover{background:#1a2230} .tbl{max-height:320px;overflow:auto}
 progress{width:100%;height:10px} #log{height:130px;overflow:auto;background:#090c10;border:1px solid var(--line);border-radius:6px;padding:6px;font:12px monospace;white-space:pre-wrap}
</style></head><body>
<h1>Ford 6000 CD LCD calibrator <span id="chipDash" class="chip">dashboard ?</span><span id="chipCam" class="chip">camera off</span></h1>
<div class="grid">
 <div>
  <div class="card"><h2>1 · Camera</h2>
   <video id="vid" autoplay playsinline muted></video>
   <div style="margin-top:6px"><select id="camSel"></select> <button onclick="run(startCam)">Start camera</button></div>
   <div class="small">Live brightness of the brightest pixels: <b id="peak">-</b> / 255 <span class="mut">(want 150+ with the lamp frame lit)</span></div>
   <div id="camctl"></div>
   <p class="small mut">Fill the frame with the LCD window and keep the camera still for the whole run. Dim the room lights; leave the buttons dark.</p>
  </div>
  <div class="card"><h2>2 · Capture and sweep</h2>
   <button class="p" style="font-size:1.05rem;padding:11px 18px" onclick="run(autoRun)">&#9654; Start auto run (camera, dark, lamp, sweep, save)</button><br>
   <span class="small mut">Position the camera so the lit LCD is in view (it does not need to fill the frame), then press once.</span><br>
   <button onclick="run(shotDark)">A. Dark frame</button>
   <button onclick="run(shotLamp)">B. Lamp frame + region</button><br>
   <label class="small">Sweep <select id="scope"><option value="unknown">unknown bits only</option><option value="all">all 320 bits</option></select></label><br>
   <label class="small">Colour threshold <input id="thr" type="number" value="40" min="3" max="200"> <span class="mut">(auto-set from the lamp frame)</span></label>
   <label class="small">Min pixels <input id="minpx" type="number" value="10" min="1" max="2000"></label><br>
   <button onclick="run(sweep)">C. Sweep bits</button>
   <button onclick="stopFlag=true">Stop</button>
   <button onclick="run(restoreText)">Restore text</button>
   <div id="phase" style="font-weight:700;margin:6px 0">idle</div>
   <progress id="prog" value="0" max="1"></progress>
   <div id="log"></div>
  </div>
 </div>
 <div>
  <div class="card"><h2>3 · Layout map (lamp photo, markers from the sweep)</h2>
   <div id="stage"><canvas id="map" width="960" height="270"></canvas><canvas id="ov" width="960" height="270"></canvas></div>
   <div class="small mut" style="margin-top:6px">Yellow = unknown bit that lit, green = labelled, grey = already-known character/clock bit, red ring = selected.
    Select a row, then click the map to place or move its marker by hand.
    <label><input type="checkbox" id="showKnown" onchange="draw()"> show known bits</label></div>
  </div>
  <div class="card"><h2>4 · Bits</h2>
   <label class="small">Show <select id="filt" onchange="renderTable()"><option value="unk">unknown lit</option><option value="lab">labelled</option><option value="lit">all lit</option><option value="dark">no response</option><option value="all">everything</option></select></label>
   <button onclick="saveAll()" class="p">Save segmap + contact sheets</button>
   <span id="saveMsg" class="small mut"></span>
   <div class="tbl"><table><thead><tr><th>Bit</th><th>Seen</th><th>px</th><th>Where (x,y)</th><th>Label</th><th></th></tr></thead><tbody id="rows"></tbody></table></div>
  </div>
 </div>
</div>
<script>
const $=id=>document.getElementById(id), sleep=ms=>new Promise(r=>setTimeout(r,ms));
const vid=$('vid'), grabCv=document.createElement('canvas'), gctx=grabCv.getContext('2d',{willReadFrequently:true});
const map=$('map'), mctx=map.getContext('2d'), ov=$('ov'), octx=ov.getContext('2d');
let stream=null, stopFlag=false, dark=null, roi=null, lampImg=null, known=null, sel=null, lampP=60;
let results={};            // key "byte.bit" -> {byte,bit,lit,px,bbox,cx,cy,label,manual,known}
const key=(b,t)=>b+'.'+t;
function log(m){const l=$('log');l.textContent+=m+'\n';l.scrollTop=l.scrollHeight;fetch('/api/log',{method:'POST',body:m}).catch(()=>{});}
let lastStatus=0;
function report(phase,msg,done,total,force){ // progress for the page and for the status endpoint
  $('phase').textContent=phase+(msg?': '+msg:'');
  const now=Date.now(); if(!force&&now-lastStatus<400)return; lastStatus=now;
  fetch('/api/status',{method:'POST',body:JSON.stringify({phase,msg,done,total,t:now})}).catch(()=>{});
}
async function run(fn){try{await fn();}catch(e){log('ERROR: '+(e&&e.message||e));report('error',String(e&&e.message||e),0,0,true);}}

async function ping(){
  try{const r=await (await fetch('/api/ping')).json();$('chipDash').textContent=r.ok?'dashboard :8766 ok':'dashboard down';$('chipDash').className='chip '+(r.ok?'ok':'bad');}
  catch(e){$('chipDash').className='chip bad';}
}
setInterval(ping,4000); ping();

async function listCams(){
  try{const devs=(await navigator.mediaDevices.enumerateDevices()).filter(d=>d.kind==='videoinput');
    const s=$('camSel'); const cur=s.value; s.innerHTML='';
    devs.forEach((d,i)=>{const o=document.createElement('option');o.value=d.deviceId;o.textContent=d.label||('camera '+i);s.appendChild(o);});
    if(cur)s.value=cur;}catch(e){}
}
async function startCam(){
  try{
    if(stream)stream.getTracks().forEach(t=>t.stop());
    const id=$('camSel').value, c={video:{width:{ideal:1280},height:{ideal:720}}};
    if(id)c.video.deviceId={exact:id};
    stream=await navigator.mediaDevices.getUserMedia(c);
    vid.srcObject=stream; await vid.play(); await listCams(); await sleep(1200);
    grabCv.width=vid.videoWidth; grabCv.height=vid.videoHeight;
    $('chipCam').textContent='camera '+vid.videoWidth+'x'+vid.videoHeight; $('chipCam').className='chip ok'; await buildCamControls();
    log('camera started');
  }catch(e){log('camera error: '+e.message);$('chipCam').className='chip bad';}
}
function peakRed(){ // brightness of the brightest 0.2% of pixels (red channel), 0..255
  const d=grab().data, hist=new Uint32Array(256); for(let i=0;i<d.length;i+=4)hist[d[i]]++;
  let acc=0; const tot=d.length/4; for(let v=255;v>=0;v--){acc+=hist[v];if(acc>tot*0.002)return v;}
  return 0;
}
async function applyCam(tr,adv){try{await tr.applyConstraints({advanced:[adv]});return true;}catch(e){log('camera refused '+JSON.stringify(adv)+': '+e.message);return false;}}
async function autoExpose(){ // raise exposure, then gain/brightness, until the lit segments are bright. Never lowers anything.
  const tr=stream.getVideoTracks()[0], caps=tr.getCapabilities?tr.getCapabilities():{}, s=tr.getSettings();
  log('camera settings: '+JSON.stringify(s));
  let p=peakRed(); log('start peak red '+p);
  if(p>=150)return;
  if(caps.exposureTime&&caps.exposureMode&&caps.exposureMode.includes('manual')){
    let et=s.exposureTime||caps.exposureTime.min*50;
    for(let k=0;k<8&&p<150;k++){
      et=Math.min(caps.exposureTime.max,Math.max(et,caps.exposureTime.min)*Math.max(1.3,230/Math.max(p,3)));
      await applyCam(tr,{exposureMode:'manual',exposureTime:et}); await sleep(700); p=peakRed();
      log('exposureTime '+Math.round(et)+' -> peak '+p); if(et>=caps.exposureTime.max)break;
    }
  } else log('no manual exposureTime on this camera');
  for(const n of ['exposureCompensation','brightness','gain','iso']){ // then the other brightness controls, to their maximum
    if(p>=150)break; const c=caps[n]; if(!c||c.max===undefined)continue;
    if(await applyCam(tr,{[n]:c.max})){await sleep(700);p=peakRed();log(n+' -> '+c.max+' -> peak '+p);}
  }
  log(p>=150?'exposure ok (peak '+p+')':'WARNING: still dim (peak '+p+'). Move the laptop closer, shade stray light, or use the camera sliders.');
}
async function buildCamControls(){
  const tr=stream.getVideoTracks()[0], caps=tr.getCapabilities?tr.getCapabilities():{}, s=tr.getSettings(), box=$('camctl'); box.innerHTML='';
  log('camera controls available: '+(Object.keys(caps).join(', ')||'none'));
  for(const n of ['exposureTime','exposureCompensation','brightness','gain','iso','contrast']){
    const c=caps[n]; if(!c||c.max===undefined)continue;
    const row=document.createElement('div'); row.className='small';
    row.innerHTML=n+' <input type="range" min="'+c.min+'" max="'+c.max+'" step="'+(c.step||1)+'" value="'+(s[n]??c.min)+'" style="width:170px"> <span>'+(s[n]??'')+'</span>';
    const inp=row.querySelector('input'), sp=row.querySelector('span');
    inp.oninput=async()=>{sp.textContent=inp.value;const adv={[n]:+inp.value};if(n==='exposureTime'&&caps.exposureMode&&caps.exposureMode.includes('manual'))adv.exposureMode='manual';await applyCam(tr,adv);};
    box.appendChild(row);
  }
}
let busyRun=false;
setInterval(()=>{if(stream&&vid.videoWidth&&!busyRun){try{$('peak').textContent=peakRed();}catch(e){}}},800);
async function lockExposure(){ // best effort: fixed exposure/white balance/focus so frames compare fairly
  try{
    const tr=stream.getVideoTracks()[0], caps=tr.getCapabilities?tr.getCapabilities():{}, s=tr.getSettings(), adv={};
    if(caps.exposureMode&&caps.exposureMode.includes('manual')){adv.exposureMode='manual';if(s.exposureTime)adv.exposureTime=s.exposureTime;}
    if(caps.whiteBalanceMode&&caps.whiteBalanceMode.includes('manual')){adv.whiteBalanceMode='manual';if(s.colorTemperature)adv.colorTemperature=s.colorTemperature;}
    if(caps.focusMode&&caps.focusMode.includes('manual')){adv.focusMode='manual';if(s.focusDistance)adv.focusDistance=s.focusDistance;}
    if(Object.keys(adv).length){await tr.applyConstraints({advanced:[adv]});log('camera locked: '+Object.keys(adv).join(', '));}
    else log('camera has no manual exposure control; relying on dark-frame subtraction');
  }catch(e){log('camera lock not applied: '+e.message);}
}
function grab(){gctx.drawImage(vid,0,0,grabCv.width,grabCv.height);return gctx.getImageData(0,0,grabCv.width,grabCv.height);}
function redScore(img){const d=img.data,o=new Float32Array(d.length/4);for(let i=0,j=0;i<d.length;i+=4,j++)o[j]=d[i]-(d[i+1]+d[i+2])/2;return o;}
async function grabAvg(n=3){ // average n frames to cut sensor noise
  let acc=null;
  for(let k=0;k<n;k++){const s=redScore(grab());if(!acc)acc=s;else for(let i=0;i<s.length;i++)acc[i]+=s[i];await sleep(70);}
  for(let i=0;i<acc.length;i++)acc[i]/=n; return acc;
}
async function setLcd(b40,wait=500){
  const r=await fetch('/api/lcd',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({bytes:b40})});
  if(!(await r.json()).ok)throw new Error('dashboard rejected LCD frame (is :8766 running?)');
  await sleep(wait);
}
async function upload(name,src){
  const blob=await new Promise(r=>src.toBlob(r,'image/jpeg',0.92));
  await fetch('/api/save?name='+encodeURIComponent(name),{method:'POST',body:blob});
}
function needCam(){if(!stream)throw new Error('start the camera first');return false;}

async function shotDark(){
  if(needCam())return;
  await setLcd(new Array(40).fill(0),700); dark=await grabAvg(4);
  gctx.drawImage(vid,0,0); await upload('dark',grabCv); log('dark frame stored');
}
async function shotLamp(){
  if(needCam())return; if(!dark)await shotDark();
  await setLcd(new Array(40).fill(255),700);
  const cur=await grabAvg(4), W=grabCv.width, H=grabCv.height;
  const pos=[]; for(let i=0;i<cur.length;i++){const d=cur[i]-dark[i];if(d>6)pos.push(d);}
  if(pos.length<200)throw new Error('lamp frame shows almost no change ('+pos.length+' px). Is the LCD in view and the dashboard connected?');
  pos.sort((a,b)=>a-b); const P=pos[Math.floor(pos.length*0.98)]; lampP=P;
  const T=Math.max(10,Math.min(60,Math.round(0.3*P))); $('thr').value=T;
  log('lamp brightness p98='+Math.round(P)+' -> colour threshold '+T+(P<25?' (dim: darken the room or move closer)':''));
  let minx=W,miny=H,maxx=-1,maxy=-1,n=0;
  for(let i=0;i<cur.length;i++){if(cur[i]-dark[i]>T){n++;const x=i%W,y=(i/W)|0;if(x<minx)minx=x;if(x>maxx)maxx=x;if(y<miny)miny=y;if(y>maxy)maxy=y;}}
  if(n<200)throw new Error('lamp region too small ('+n+' px)');
  const mx=(maxx-minx)*0.03,my=(maxy-miny)*0.06;
  roi={x:Math.max(0,minx-mx),y:Math.max(0,miny-my),w:Math.min(W,maxx+mx)-Math.max(0,minx-mx),h:Math.min(H,maxy+my)-Math.max(0,miny-my)};
  gctx.drawImage(vid,0,0); lampImg=document.createElement('canvas'); lampImg.width=W; lampImg.height=H; lampImg.getContext('2d').drawImage(grabCv,0,0);
  await upload('lamp',grabCv); log('lamp frame stored, region '+Math.round(roi.w)+'x'+Math.round(roi.h)+' px, '+n+' px lit');
  fitMap(); draw();
}
function fitMap(){ // size the map canvases to the ROI aspect ratio
  if(!roi)return; const w=960,h=Math.max(120,Math.round(w*roi.h/roi.w));
  for(const c of [map,ov]){c.width=w;c.height=h;}
}
function toMap(nx,ny){return [nx*map.width,ny*map.height];}
function draw(){
  mctx.fillStyle='#000';mctx.fillRect(0,0,map.width,map.height);
  if(lampImg&&roi)mctx.drawImage(lampImg,roi.x,roi.y,roi.w,roi.h,0,0,map.width,map.height);
  octx.clearRect(0,0,ov.width,ov.height);
  const showK=$('showKnown').checked;
  for(const r of Object.values(results)){
    if(r.cx==null)continue; if(r.known&&!showK&&!r.label)continue;
    const [x,y]=toMap(r.cx,r.cy);
    octx.beginPath();octx.arc(x,y,r.label?6:5,0,7);
    octx.fillStyle=r.label?'#3fb950':(r.known?'rgba(139,148,158,.7)':'#f0b429');octx.fill();
    octx.strokeStyle='#000';octx.lineWidth=1;octx.stroke();
    if(r.label){octx.fillStyle='#fff';octx.font='bold 13px sans-serif';octx.fillText(r.label,x+8,y-6);}
  }
  if(sel&&results[sel]&&results[sel].cx!=null){const [x,y]=toMap(results[sel].cx,results[sel].cy);octx.beginPath();octx.arc(x,y,12,0,7);octx.strokeStyle='#f85149';octx.lineWidth=3;octx.stroke();}
}
ov.addEventListener('click',e=>{
  if(!sel||!results[sel]){log('select a row first');return;}
  const b=ov.getBoundingClientRect(); const r=results[sel];
  r.cx=(e.clientX-b.left)/b.width; r.cy=(e.clientY-b.top)/b.height; r.manual=true; r.lit=r.lit||'manual';
  draw(); renderTable(); persist();
});

async function sweep(){
  if(needCam())return; if(!roi){log('take the dark and lamp frames first (A, B)');return;}
  stopFlag=false;
  const all=$('scope').value==='all', T=+$('thr').value, MINPX=+$('minpx').value, W=grabCv.width;
  const bits=[];
  for(let b=0;b<40;b++)for(let t=0;t<8;t++){const k=!!((known[b]>>t)&1);if(all||!k)bits.push([b,t,k]);}
  log('sweeping '+bits.length+' bits'); $('prog').max=bits.length; $('prog').value=0;
  const thumbs=[];
  for(let n=0;n<bits.length&&!stopFlag;n++){
    const [byte,bit,k]=bits[n]; const b40=new Array(40).fill(0); b40[byte]=1<<bit;
    try{await setLcd(b40,480);}catch(e){log(e.message);break;}
    const cur=await grabAvg(3); let c=0,sx=0,sy=0,sw=0,x0=1e9,y0=1e9,x1=-1,y1=-1;
    const rx0=roi.x|0, ry0=roi.y|0, rx1=Math.ceil(roi.x+roi.w), ry1=Math.ceil(roi.y+roi.h);
    for(let y=ry0;y<ry1;y++)for(let x=rx0;x<rx1;x++){const i=y*W+x,d=cur[i]-dark[i];if(d>T){c++;sx+=x*d;sy+=y*d;sw+=d;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}}
    const lit=c>=MINPX, old=results[key(byte,bit)]||{};
    const r={byte,bit,known:k,lit,px:c,label:old.label||'',manual:false};
    if(lit){r.cx=(sx/sw-roi.x)/roi.w; r.cy=(sy/sw-roi.y)/roi.h; r.bbox=[(x0-roi.x)/roi.w,(y0-roi.y)/roi.h,(x1-roi.x)/roi.w,(y1-roi.y)/roi.h];
      if(!k)thumbs.push(makeTile(cur,r,c));}
    else if(old.manual){r.cx=old.cx;r.cy=old.cy;r.manual=true;r.lit='manual';}
    results[key(byte,bit)]=r; $('prog').value=n+1;
    report('sweep','B'+byte+' bit'+bit+' ('+(n+1)+'/'+bits.length+')',n+1,bits.length);
    if(lit)log('B'+byte+' bit'+bit+(k?' (known)':' NEW')+' px='+c);
    if(n%12===0){draw();renderTable();}
  }
  log(stopFlag?'sweep stopped':'sweep done'); draw(); renderTable(); persist();
  await contactSheets(thumbs); await restoreText();
  report(stopFlag?'stopped':'sweep finished','',bits.length,bits.length,true);
}
async function autoRun(){
  busyRun=true; try{await autoRunInner();}finally{busyRun=false;}
}
async function autoRunInner(){
  report('auto','starting camera',0,0,true);
  await startCam(); if(!stream)throw new Error('camera did not start (permission denied or busy)');
  report('auto','settling exposure on the lit LCD',0,0,true);
  await setLcd(new Array(40).fill(255),1500); await autoExpose(); await lockExposure();
  report('auto','dark frame',0,0,true); await shotDark();
  report('auto','lamp frame',0,0,true); await shotLamp();
  await sweep();
  persist(); report('done','results in calib/segmap.json and contact sheets',0,0,true);
  document.title='DONE - 6000 CD LCD calibrator';
}
function makeTile(cur,r,c){ // dim lamp photo for context + this bit's difference image, amplified to full scale
  const rw=Math.round(roi.w), rh=Math.round(roi.h), W=grabCv.width, rx=Math.round(roi.x), ry=Math.round(roi.y);
  const src=document.createElement('canvas'); src.width=rw; src.height=rh; const sc=src.getContext('2d'), im=sc.createImageData(rw,rh);
  for(let y=0;y<rh;y++)for(let x=0;x<rw;x++){const i=(ry+y)*W+rx+x, v=Math.max(0,Math.min(1,(cur[i]-dark[i])/(lampP||60)))*255, o=(y*rw+x)*4;
    im.data[o]=v;im.data[o+1]=v*0.85;im.data[o+2]=v*0.3;im.data[o+3]=255;}
  sc.putImageData(im,0,0);
  const t=document.createElement('canvas'); t.width=360; t.height=Math.round(360*rh/rw); const tc=t.getContext('2d');
  tc.filter='brightness(0.6)'; tc.drawImage(lampImg,roi.x,roi.y,roi.w,roi.h,0,0,t.width,t.height); tc.filter='none';
  tc.globalCompositeOperation='lighter'; tc.drawImage(src,0,0,t.width,t.height); tc.globalCompositeOperation='source-over';
  tc.strokeStyle='#39ff14'; tc.lineWidth=2;
  tc.strokeRect(r.bbox[0]*t.width-5,r.bbox[1]*t.height-5,(r.bbox[2]-r.bbox[0])*t.width+10,(r.bbox[3]-r.bbox[1])*t.height+10);
  tc.fillStyle='#fff'; tc.font='bold 16px monospace'; tc.fillText('B'+r.byte+' bit'+r.bit+' px'+c,6,18);
  return t;
}
async function contactSheets(thumbs){
  const per=12,cols=3; let page=0;
  for(let s=0;s<thumbs.length;s+=per){
    const part=thumbs.slice(s,s+per),th=part[0].height,rows=Math.ceil(part.length/cols);
    const c=document.createElement('canvas');c.width=cols*364;c.height=rows*(th+4);const x=c.getContext('2d');x.fillStyle='#222';x.fillRect(0,0,c.width,c.height);
    part.forEach((t,i)=>x.drawImage(t,(i%cols)*364,((i/cols)|0)*(th+4)));
    await upload('contact_'+(++page),c);
  }
  if(thumbs.length)log('saved '+page+' contact sheet(s) of '+thumbs.length+' unknown lit bits (calib/contact_N.jpg)');
}
async function restoreText(){try{await fetch('/api/restore',{method:'POST'});}catch(e){}}

function renderTable(){
  const f=$('filt').value, rows=[];
  for(const r of Object.values(results).sort((a,b)=>a.byte-b.byte||a.bit-b.bit)){
    const lit=!!r.lit;
    if(f==='unk'&&!(lit&&!r.known))continue; if(f==='lab'&&!r.label)continue; if(f==='lit'&&!lit)continue; if(f==='dark'&&lit)continue;
    rows.push(r);
  }
  $('rows').innerHTML=rows.map(r=>{const k=key(r.byte,r.bit);
    return `<tr class="${sel===k?'sel':''}" onclick="pick('${k}')"><td>B${r.byte}.${r.bit}${r.known?' <span class=mut>known</span>':''}</td><td>${r.lit?(r.manual?'manual':'yes'):'no'}</td><td>${r.px??''}</td>
      <td>${r.cx!=null?r.cx.toFixed(3)+', '+r.cy.toFixed(3):''}</td>
      <td><input class="lab" list="labs" value="${(r.label||'').replace(/"/g,'')}" onclick="event.stopPropagation()" onchange="setLabel('${k}',this.value)"></td>
      <td><button onclick="event.stopPropagation();show('${k}')">Light it</button></td></tr>`;}).join('')
    +'<datalist id="labs"><option>TP</option><option>TA-D</option><option>TA-L</option><option>NEWS</option><option>CD</option><option>PHONE</option><option>DP</option><option>COLON</option><option>AF</option><option>PTY</option></datalist>';
}
function pick(k){sel=k;renderTable();draw();}
function setLabel(k,v){results[k].label=v.trim();draw();persist();}
async function show(k){pick(k);const r=results[k],b40=new Array(40).fill(0);b40[r.byte]=1<<r.bit;try{await setLcd(b40,0);}catch(e){log(e.message);}}
function payload(){return {roi,known,results:Object.values(results),saved:new Date().toISOString()};}
function persist(){try{localStorage.setItem('lcd_calib',JSON.stringify(payload()));}catch(e){}
  fetch('/api/results',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload())});}
async function saveAll(){persist();$('saveMsg').textContent='saved calib/segmap.json '+new Date().toLocaleTimeString();}
async function restore(){
  known=(await (await fetch('/api/known')).json()).mask;
  let st=null; try{st=await (await fetch('/api/results')).json();}catch(e){}
  if(!st||!st.results){try{st=JSON.parse(localStorage.getItem('lcd_calib')||'null');}catch(e){}}
  if(st&&st.results){roi=st.roi;results={};st.results.forEach(r=>results[key(r.byte,r.bit)]=r);
    const im=new Image();im.onload=()=>{lampImg=document.createElement('canvas');lampImg.width=im.width;lampImg.height=im.height;lampImg.getContext('2d').drawImage(im,0,0);fitMap();draw();};im.src='/calib/lamp.jpg?'+Date.now();
    log('restored '+Object.keys(results).length+' saved bit results');}
  if(!Object.keys(results).length){for(let b=0;b<40;b++)for(let t=0;t<8;t++)results[key(b,t)]={byte:b,bit:t,known:!!((known[b]>>t)&1),lit:false,px:0,label:''};}
  renderTable();draw();listCams();
}
restore().then(()=>{if(new URLSearchParams(location.search).get('auto')==='1')run(autoRun);});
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
        p = urlparse(self.path)
        if p.path == "/api/known":
            self._json({"mask": known_bit_mask()})
        elif p.path == "/api/ping":
            try:
                st = json.loads(urllib.request.urlopen(DASH_URL + "/api/state", timeout=1).read())
                self._json({"ok": bool(st.get("connected")),
                            "why": "" if st.get("connected") else "ESP32 serial not connected"})
            except Exception:
                self._json({"ok": False})
        elif p.path == "/api/status":
            self._json(STATUS)
        elif p.path == "/api/results":
            f = os.path.join(CALIB_DIR, "segmap.json")
            if os.path.exists(f):
                with open(f, "rb") as fh:
                    self._send(fh.read(), "application/json")
            else:
                self._json({})
        elif p.path.startswith("/calib/"):
            name = os.path.basename(p.path)
            f = os.path.join(CALIB_DIR, name)
            if name.endswith(".jpg") and os.path.exists(f):
                with open(f, "rb") as fh:
                    self._send(fh.read(), "image/jpeg")
            else:
                self._json({"ok": False}, 404)
        else:
            self._send(HTML.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        p = urlparse(self.path)
        n = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(n) if n else b""
        os.makedirs(CALIB_DIR, exist_ok=True)
        try:
            if p.path == "/api/lcd":
                b40 = json.loads(raw)["bytes"]
                if len(b40) != 40 or any(not 0 <= int(b) <= 255 for b in b40):
                    raise ValueError("need 40 bytes in 0..255")
                send_lcd([int(b) for b in b40])
                self._json({"ok": True})
            elif p.path == "/api/log":
                with open(os.path.join(CALIB_DIR, "run.log"), "a", encoding="utf-8") as f:
                    f.write(raw.decode("utf-8", "replace") + "\n")
                self._json({"ok": True})
            elif p.path == "/api/status":
                STATUS.clear()
                STATUS.update(json.loads(raw))
                self._json({"ok": True})
            elif p.path == "/api/restore":
                dash_post("/api/text", {"text": "ESPLAY", "clock": "12:00"})
                self._json({"ok": True})
            elif p.path == "/api/save":
                name = parse_qs(p.query).get("name", ["frame"])[0]
                name = "".join(c for c in name if c.isalnum() or c in "_-")
                with open(os.path.join(CALIB_DIR, name + ".jpg"), "wb") as f:
                    f.write(raw)
                self._json({"ok": True})
            elif p.path == "/api/results":
                json.loads(raw)  # reject garbage before it replaces a good file
                with open(os.path.join(CALIB_DIR, "segmap.json"), "wb") as f:
                    f.write(raw)
                self._json({"ok": True})
            else:
                self._json({"ok": False}, 404)
        except Exception as e:  # dashboard not running, bad payload, ...
            self._json({"ok": False, "error": str(e)}, 500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--http-port", type=int, default=8767)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    mask = known_bit_mask()
    unknown = sum(8 - bin(b).count("1") for b in mask)
    print(f"LCD calibrator on http://127.0.0.1:{args.http_port} ({unknown} unknown bits, results in {CALIB_DIR})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
