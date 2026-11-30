#!/usr/bin/env python3
"""
Camera-based LCD segment calibrator for the Ford 6000 CD display (PCF8576, 40-byte RAM).

Serves http://127.0.0.1:8767 (localhost counts as a secure context, so getUserMedia works).
It drives the faceplate through the live dashboard (faceplate_dashboard.py on :8766),
which must already be running and connected to the ESP32.

Flow (all in the browser):
  1. Dark frame (all RAM bytes 0x00)
  2. Lamp-test frame (all RAM bytes 0xFF)  -> shows the real layout of the glass
  3. Sweep every RAM bit that is NOT already a known character / clock segment,
     one bit at a time, capture a frame, compare against the dark frame and
     record the bounding box of the new lit pixels.
Frames and results are written to probe/faceplate-emu/calib/ so they can be inspected.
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

CALIB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calib")
DASH_URL = "http://127.0.0.1:8766"


def known_bit_mask():
    """Return a 40-element list of byte masks for bits already used by characters or the clock."""
    saved = fd.FONT_14SEG.get("#")
    fd.FONT_14SEG["#"] = "6EEEE"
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


def candidates():
    mask = known_bit_mask()
    out = []
    for byte in range(40):
        for bit in range(8):
            if not (mask[byte] >> bit) & 1:
                out.append([byte, bit])
    return out, mask


def send_lcd(b40):
    hex80 = "".join(f"{b:02X}" for b in b40)
    req = urllib.request.Request(
        DASH_URL + "/api/cmd",
        data=json.dumps({"cmd": f"!LCD {hex80}"}).encode(),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=3).read()


HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>6000 CD LCD camera calibrator</title>
<style>
 body{background:#0d1117;color:#e6edf3;font-family:system-ui,sans-serif;margin:0;padding:16px}
 .row{display:flex;gap:16px;flex-wrap:wrap}
 video,canvas{background:#000;border:2px solid #30363d;border-radius:8px;max-width:640px;width:100%}
 button{background:#1f2631;color:#e6edf3;border:1px solid #30363d;border-radius:6px;padding:9px 14px;font-weight:600;cursor:pointer;margin:4px 4px 4px 0}
 button.p{background:#38bdf8;color:#0f172a;border-color:#38bdf8}
 pre{background:#090c10;border:1px solid #30363d;border-radius:8px;padding:10px;height:240px;overflow:auto;font-size:.8rem}
 select{background:#1f2631;color:#e6edf3;border:1px solid #30363d;padding:8px;border-radius:6px}
</style></head><body>
<h2>Ford 6000 CD LCD camera calibrator</h2>
<p>Aim the camera at the red LCD window so it fills most of the frame, then press the buttons in order.
The dashboard on :8766 must be running.</p>
<div class="row">
 <div><video id="vid" autoplay playsinline muted></video><br>
  <select id="camSel"></select>
  <button onclick="startCam()">Start camera</button></div>
 <div><canvas id="cv" width="640" height="360"></canvas></div>
</div>
<div>
 <button class="p" onclick="shotFixed('dark')">1. Dark frame</button>
 <button class="p" onclick="shotFixed('lamp')">2. Lamp-test frame</button>
 <button class="p" onclick="sweep()">3. Sweep unknown bits</button>
 <button onclick="stopFlag=true">Stop</button>
</div>
<pre id="log"></pre>
<script>
let stream=null, stopFlag=false, dark=null;
const vid=document.getElementById('vid'), cv=document.getElementById('cv'), ctx=cv.getContext('2d',{willReadFrequently:true});
const logEl=document.getElementById('log');
function log(m){logEl.textContent+=m+'\n';logEl.scrollTop=logEl.scrollHeight;}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));

async function listCams(){
  try{
    const devs=(await navigator.mediaDevices.enumerateDevices()).filter(d=>d.kind==='videoinput');
    const sel=document.getElementById('camSel'); sel.innerHTML='';
    devs.forEach((d,i)=>{const o=document.createElement('option');o.value=d.deviceId;o.textContent=d.label||('camera '+i);sel.appendChild(o);});
  }catch(e){}
}
async function startCam(){
  if(stream) stream.getTracks().forEach(t=>t.stop());
  const id=document.getElementById('camSel').value;
  const c={video:{width:{ideal:1280},height:{ideal:720}}};
  if(id) c.video.deviceId={exact:id};
  stream=await navigator.mediaDevices.getUserMedia(c);
  vid.srcObject=stream; await vid.play(); await listCams(); log('camera started '+vid.videoWidth+'x'+vid.videoHeight);
}
function grab(){
  ctx.drawImage(vid,0,0,cv.width,cv.height);
  return ctx.getImageData(0,0,cv.width,cv.height);
}
function redScore(img){ // per-pixel "redness"
  const d=img.data, out=new Float32Array(d.length/4);
  for(let i=0,j=0;i<d.length;i+=4,j++) out[j]=d[i]-(d[i+1]+d[i+2])/2;
  return out;
}
async function setLcd(b40){
  await fetch('/api/lcd',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({bytes:b40})});
  await sleep(450);
}
async function upload(name){
  const blob=await new Promise(r=>cv.toBlob(r,'image/jpeg',0.92));
  await fetch('/api/save?name='+encodeURIComponent(name),{method:'POST',body:blob});
}
async function shotFixed(kind){
  if(!stream){log('start the camera first');return;}
  await setLcd(new Array(40).fill(kind==='lamp'?255:0));
  await sleep(300);
  const img=grab(); await upload(kind);
  if(kind==='dark') dark=redScore(img);
  log('saved '+kind+'.jpg');
}
async function sweep(){
  if(!stream){log('start the camera first');return;}
  if(!dark){await shotFixed('dark');}
  stopFlag=false;
  const {cands}=await (await fetch('/api/candidates')).json();
  log('sweeping '+cands.length+' unknown bits');
  const results=[];
  for(let k=0;k<cands.length&&!stopFlag;k++){
    const [byte,bit]=cands[k];
    const b40=new Array(40).fill(0); b40[byte]=1<<bit;
    await setLcd(b40);
    const img=grab(), cur=redScore(img);
    let n=0,minx=1e9,miny=1e9,maxx=-1,maxy=-1,sum=0;
    for(let i=0;i<cur.length;i++){
      const dlt=cur[i]-dark[i];
      if(dlt>45){n++;sum+=dlt;const x=i%cv.width,y=(i/cv.width)|0;
        if(x<minx)minx=x;if(x>maxx)maxx=x;if(y<miny)miny=y;if(y>maxy)maxy=y;}
    }
    const lit=n>25;
    if(lit){await upload(`bit_b${byte}_${bit}`);}
    results.push({byte,bit,lit,pixels:n,bbox:lit?[minx,miny,maxx,maxy]:null});
    log(`B${byte} bit${bit}: ${lit?('LIT px='+n+' bbox='+[minx,miny,maxx,maxy]):'-'}`);
  }
  await fetch('/api/results',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(results)});
  log('sweep done, results saved to calib/results.json');
}
listCams();
</script></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = urlparse(self.path)
        if p.path == "/api/candidates":
            c, mask = candidates()
            self._json({"cands": c, "known_mask": mask})
        else:
            body = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        p = urlparse(self.path)
        n = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(n) if n else b""
        os.makedirs(CALIB_DIR, exist_ok=True)
        if p.path == "/api/lcd":
            try:
                send_lcd(json.loads(raw)["bytes"])
                self._json({"ok": True})
            except Exception as e:  # dashboard not running etc.
                self._json({"ok": False, "error": str(e)}, 500)
        elif p.path == "/api/save":
            name = parse_qs(p.query).get("name", ["frame"])[0]
            name = "".join(c for c in name if c.isalnum() or c in "_-")
            with open(os.path.join(CALIB_DIR, name + ".jpg"), "wb") as f:
                f.write(raw)
            self._json({"ok": True})
        elif p.path == "/api/results":
            with open(os.path.join(CALIB_DIR, "results.json"), "wb") as f:
                f.write(raw)
            self._json({"ok": True})
        else:
            self._json({"ok": False}, 404)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--http-port", type=int, default=8767)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    c, _ = candidates()
    print(f"LCD camera calibrator on http://127.0.0.1:{args.http_port} ({len(c)} unknown bits to sweep)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
