#!/usr/bin/env python3
"""
Live J1 Capture Dashboard & Interactive 6000CD Faceplate Mapper
Runs on http://127.0.0.1:8765
- Shows an interactive replica of the Ford 6000CD oval faceplate + real photo.
- Clicking ANY button on the virtual faceplate immediately arms the ESP32
  logic analyzer (/dev/ttyUSB0 @ 921600), waits for you to press that button
  on the real radio, saves `captures/cap_<run>_<control>.bin`, marks that
  faceplate button GREEN on screen, and auto-saves everything to:
    probe/sampler/tools/live_session.json
  so the AI agent can read/monitor every capture directly from disk with ZERO copy-pasting!
"""
import datetime
import glob
import http.server
import json
import os
import socketserver
import threading
import time
import serial

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", ".."))
PHOTO_PATH = os.path.join(PROJECT_ROOT, "docs", "hardware", "photos", "radio-info-screen-7-cs7d14assb.jpg")
CAP_DIR = os.path.join(BASE_DIR, "captures")
STATE_FILE = os.path.join(BASE_DIR, "live_session.json")
os.makedirs(CAP_DIR, exist_ok=True)

STATE_LOCK = threading.Lock()
SERIAL_LOCK = threading.Lock()

DEFAULT_STATE = {
    "updated_at": "",
    "active_run": "RunA",
    "active_run_desc": "Run A (Display Bus: Untaped Purple->J1-11 Blue, Untaped Yellow->J1-12 Blue-up, Orange->J1-13, Black->GND)",
    "default_trg": "34",
    "default_edg": "2",
    "default_clk": 1000000,
    "k11_observation": "11x 14-segment starburst character cells on left + 4-digit 7-seg clock on right (visible in photos)",
    "notes": "",
    "mapped_controls": {},
    "captures": [],
    "events": [],
}


def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in DEFAULT_STATE.items():
                    if k not in data:
                        data[k] = v
                return data
        except Exception:
            pass
    return json.loads(json.dumps(DEFAULT_STATE))


def save_state(state, event_msg=None):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    state["updated_at"] = now
    if event_msg:
        state.setdefault("events", []).append({"time": now, "event": event_msg})
        state["events"] = state["events"][-100:]
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATE_FILE)


with STATE_LOCK:
    st = load_state()
    if not st.get("updated_at"):
        save_state(st, "Live 6000CD Faceplate Mapper initialized")


def find_serial_port(preferred="/dev/ttyUSB0"):
    if os.path.exists(preferred):
        return preferred
    candidates = sorted(glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*"))
    if candidates:
        return candidates[0]
    return preferred


def analyze_bin(raw_bytes, clk_hz, chn=16):
    """Analyze 16-channel (2 bytes/sample little-endian) or 8-channel logic analyzer capture."""
    if chn == 16:
        samples = [raw_bytes[i] | (raw_bytes[i + 1] << 8) for i in range(0, len(raw_bytes) - 1, 2)]
    else:
        samples = list(raw_bytes)
    n = len(samples)
    if n == 0:
        return {"samples": 0, "channels": {}}

    channels = {
        0: {"name": "Ch0 · GPIO 34 (Purple Divider A)", "bit": 0},
        1: {"name": "Ch1 · GPIO 35 (Yellow Divider B)", "bit": 1},
        5: {"name": "Ch5 · GPIO 25 (Orange 3.3V IRQ)", "bit": 5},
    }
    out_ch = {}
    for ch_idx, info in channels.items():
        mask = 1 << info["bit"]
        vals = [1 if (b & mask) else 0 for b in samples]
        high_cnt = sum(vals)
        edges = 0
        first_edge = None
        last_edge = None
        min_pulse = None
        run_len = 1
        runs = []
        for i in range(1, n):
            if vals[i] != vals[i - 1]:
                edges += 1
                if first_edge is None:
                    first_edge = i
                last_edge = i
                runs.append(run_len)
                run_len = 1
            else:
                run_len += 1
        if len(runs) > 2:
            interior_runs = runs[1:]
            valid_runs = [r for r in interior_runs if r >= 2] or interior_runs
            min_pulse = min(valid_runs)
        elif runs:
            min_pulse = min(runs)

        buckets = 200
        step = max(1, n // buckets)
        spark = []
        for b_i in range(0, n, step):
            chunk = vals[b_i : b_i + step]
            if 0 in chunk and 1 in chunk:
                spark.append(2)
            else:
                spark.append(chunk[0])

        est_baud = round(clk_hz / min_pulse) if (min_pulse and min_pulse > 0) else 0
        out_ch[str(ch_idx)] = {
            "label": info["name"],
            "idle_level": "HIGH (1)" if vals[0] == 1 else "LOW (0)",
            "high_pct": round(100.0 * high_cnt / n, 1),
            "edges": edges,
            "first_edge_us": round(first_edge * 1e6 / clk_hz, 1) if first_edge is not None else None,
            "last_edge_us": round(last_edge * 1e6 / clk_hz, 1) if last_edge is not None else None,
            "min_pulse_us": round(min_pulse * 1e6 / clk_hz, 1) if min_pulse is not None else None,
            "est_max_rate_hz": est_baud,
            "spark": spark[:buckets],
        }
    return {
        "samples": n,
        "duration_ms": round(n * 1000.0 / clk_hz, 2),
        "clk_hz": clk_hz,
        "channels": out_ch,
    }


def run_esp32_capture(port, trg_gpio, edg, clk_hz, smp, tmo_sec, out_filepath):
    """Talks to ok-home/logic_analyzer CLI over UART0 at 921600 baud."""
    esp_cfg = {
        "pin0": "34",
        "pin1": "35",
        "pin2": "36",
        "pin3": "39",
        "pin4": "32",
        "pin5": "25",
        "pin6": "-1",
        "pin7": "-1",
        "pin8": "-1",
        "pin9": "-1",
        "pin10": "-1",
        "pin11": "-1",
        "pin12": "-1",
        "pin13": "-1",
        "pin14": "-1",
        "pin15": "-1",
        "trg": str(trg_gpio),
        "edg": str(edg),
        "smp": str(smp),
        "clk": str(clk_hz),
        "tmo": str(tmo_sec),
        "chn": "16",
        "ram": "0",
    }
    ser = serial.Serial(port, 921600, timeout=float(tmo_sec) + 8.0)
    try:
        ser.reset_input_buffer()
        for k, v in esp_cfg.items():
            line = json.dumps({"key": k, "msg": v}) + "\n"
            ser.write(line.encode("utf-8"))
        ser.write(b"endcfg\n")
        param = {}
        raw_data = b""
        status_msg = "Unknown"
        t_start = time.time()
        while time.time() - t_start < float(tmo_sec) + 10.0:
            raw_line = ser.readline()
            if not raw_line:
                status_msg = "Timeout waiting for ESP32 response"
                break
            cmd = raw_line.decode("utf-8", errors="replace")
            if cmd == "Start samples transfer\n":
                cnt = int(param.get("smp", smp))
                if param.get("chn") == "16":
                    cnt *= 2
                raw_data = ser.read(cnt)
                with open(out_filepath, "wb") as f:
                    f.write(raw_data)
                status_msg = f"OK ({len(raw_data)} bytes)"
                break
            elif "{" in cmd:
                try:
                    param.update(json.loads(cmd))
                except Exception:
                    pass
            elif "Start logic analyzer OK" in cmd:
                status_msg = "Armed"
            elif "Start logic analyzer error" in cmd:
                status_msg = "Error: invalid logic analyzer parameters"
                break
            elif "timeout" in cmd.lower():
                status_msg = "Trigger timeout (no edge seen on trigger pin in 20s)"
                break
        try:
            ser.write(b"getcfg\n")
            for _ in range(5):
                ser.readline()
        except Exception:
            pass
        return status_msg, raw_data
    finally:
        ser.close()


HTML_PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ford 6000CD Interactive Faceplate Mapper &amp; Live J1 Capture</title>
<style>
:root{--bg:#141413;--fg:#ecebe6;--mut:#a09f99;--card:#1f1f1d;--line:#383733;--ok:#2ecc71;--ok-bg:#132a1c;--warn:#f39c12;--warn-bg:#2c2010;--bad:#e74c3c;--bad-bg:#2d1513;--blue:#5dade2;--purp:#a569bd;--yel:#f1c40f;--org:#e67e22;--inp:#171715}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--fg);font:14.5px/1.48 system-ui,-apple-system,Segoe UI,sans-serif;margin:0 auto;max-width:1160px;padding:14px 14px 80px}
h1{font-size:1.4em;margin:0 0 3px}
h2{font-size:1.12em;margin:20px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap}
.sub,.mut{color:var(--mut)}
.topbar{position:sticky;top:0;z-index:30;background:var(--card);border:2px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0 14px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;box-shadow:0 6px 20px rgba(0,0,0,.5)}
.status-banner{font-weight:700;font-size:1.02em;padding:7px 13px;border-radius:7px;background:var(--ok-bg);color:var(--ok);border:1px solid var(--ok);flex:1}
.status-banner.armed{background:#3a1212;color:#ff8a80;border:2px solid #ff5252;font-size:1.08em;animation:pulse 0.65s infinite alternate}
.status-banner.err{background:var(--bad-bg);color:var(--bad);border-color:var(--bad)}
@keyframes pulse{from{transform:scale(1);opacity:1}to{transform:scale(1.01);opacity:0.7}}
.card{background:var(--card);border-radius:9px;padding:12px 15px;margin:10px 0;border:1px solid var(--line)}
.grid3{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:10px}
.btn{cursor:pointer;border:1px solid var(--line);background:var(--inp);color:var(--fg);padding:7px 12px;border-radius:6px;font:600 .88em system-ui,sans-serif;transition:.12s}
.btn:hover{border-color:var(--fg)}
.btn-run{text-align:left;padding:10px 12px;border-width:2px}
.btn-run.active{border-color:var(--ok);background:var(--ok-bg)}
input[type=text],select{background:var(--inp);color:var(--fg);border:1px solid var(--line);border-radius:5px;padding:6px 8px;font:inherit;width:100%}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;border:1px solid rgba(255,255,255,.4);vertical-align:middle;margin-right:5px}
.pill{display:inline-block;padding:2px 7px;border-radius:10px;font-size:.77em;font-weight:700}
.pill.ok{background:var(--ok-bg);color:var(--ok);border:1px solid var(--ok)}
.pill.warn{background:var(--warn-bg);color:var(--warn);border:1px solid var(--warn)}
.pill.bad{background:var(--bad-bg);color:var(--bad);border:1px solid var(--bad)}
svg.spark{width:100%;height:32px;background:#0d0d0c;border-radius:4px;display:block;margin-top:3px}

/* Interactive 6000CD Faceplate Replica */
.radio-shell{background:linear-gradient(180deg,#282826 0%,#1a1a18 100%);border:3px solid #444;border-radius:36px;padding:18px 16px 22px;max-width:940px;margin:10px auto;box-shadow:inset 0 2px 8px rgba(255,255,255,.08),0 8px 24px rgba(0,0,0,.6)}
.radio-top-row{display:flex;justify-content:center;align-items:center;gap:14px;margin-bottom:10px}
.cd-slot{height:10px;background:#090908;border:1px solid #3a3a38;border-radius:5px;width:62%;margin:0 auto 12px;box-shadow:inset 0 2px 4px #000}
.radio-body{display:grid;grid-template-columns:105px 1fr 105px;gap:14px;align-items:stretch}
.side-col{display:flex;flex-direction:column;gap:7px;justify-content:space-between}
.center-col{display:flex;flex-direction:column;gap:12px}
.lcd-screen{background:linear-gradient(180deg,#380904 0%,#240502 100%);border:3px solid #111;border-radius:8px;padding:10px 16px;color:#ff451a;font:700 1.45em/1.2 "Courier New",ui-monospace,monospace;letter-spacing:2px;display:flex;justify-content:space-between;align-items:center;text-shadow:0 0 8px rgba(255,69,26,.7);box-shadow:inset 0 2px 10px #000}
.lower-deck{display:grid;grid-template-columns:1fr 190px 1fr;gap:12px;align-items:center}
.keypad-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.knob-zone{display:flex;flex-direction:column;align-items:center;gap:8px}
.knob-ring{display:flex;align-items:center;gap:8px}
.vol-knob{width:88px;height:88px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#444,#181816 70%);border:5px solid #c0c0bc;color:#fff;font-weight:700;font-size:.82em;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;box-shadow:0 4px 12px rgba(0,0,0,.7);transition:.12s}
.vol-knob:hover{border-color:#ff5252;transform:scale(1.03)}
.seek-row{display:flex;gap:24px;margin-top:2px}
.rbtn{cursor:pointer;background:linear-gradient(180deg,#333330 0%,#222220 100%);color:#f0efe9;border:1.5px solid #555;border-radius:8px;padding:10px 8px;font:700 .92em system-ui,sans-serif;text-align:center;box-shadow:0 2px 4px rgba(0,0,0,.5);transition:.12s;position:relative;user-select:none}
.rbtn:hover{border-color:#fff;background:#3d3d39;transform:translateY(-1px)}
.rbtn:active{transform:translateY(1px)}
.rbtn.mapped-RunA{border-color:var(--ok);box-shadow:0 0 0 2px var(--ok),inset 0 0 8px rgba(46,204,113,.3)}
.rbtn.mapped-RunB{border-color:var(--warn);box-shadow:0 0 0 2px var(--warn),inset 0 0 8px rgba(243,156,18,.3)}
.rbtn.mapped-RunC{border-color:var(--blue);box-shadow:0 0 0 2px var(--blue),inset 0 0 8px rgba(93,173,226,.3)}
.rbtn.mapped-multi{border-color:var(--ok);background:linear-gradient(180deg,#1b4329 0%,#132a1c 100%)}
.rbtn .b-sub{display:block;font-size:.7em;color:var(--mut);font-weight:500;margin-top:2px}
.rbtn .b-badges{display:flex;gap:3px;justify-content:center;margin-top:3px;flex-wrap:wrap}
.b-dot{font-size:.65em;padding:0 4px;border-radius:4px;font-weight:700}
.b-dot.A{background:var(--ok);color:#000}
.b-dot.B{background:var(--warn);color:#000}
.b-dot.C{background:var(--blue);color:#000}
</style>
</head>
<body>

<h1>🎛️ Ford 6000CD Interactive Faceplate Mapper &amp; Live J1 Capture</h1>
<p class="sub">Click any button on the virtual radio below → it arms the ESP32 → press that button on the real radio! Every capture &amp; note auto-saves to <code>probe/sampler/tools/live_session.json</code> + <code>captures/*.bin</code> (zero copy-pasting!).</p>

<div class="topbar">
  <div id="banner" class="status-banner">● Ready — Select your current J1 wire hookup below, then click any radio button to arm &amp; capture!</div>
  <div class="mut" id="last-sync" style="font-size:.85em">Synced</div>
</div>

<!-- ===================================================================== -->
<h2>1 · Which J1 Wire Hookup Are Your 2 Untaped Divider Wires On?</h2>
<div class="grid3" id="run-selector">
  <button class="btn btn-run active" data-run="RunA" onclick="setRun('RunA', 'Run A (Display Bus: Purple->J1-11 Blue, Yellow->J1-12 Blue-up, Orange->J1-13)', '34')">
    <b style="color:var(--ok)">🟢 Run A · Display Bus (J1-11 &amp; J1-12)</b><br>
    <span class="mut" style="font-size:.85em">
      • Untaped Purple ♀ → <b>J1-11 (Blue)</b><br>
      • Untaped Yellow ♀ → <b>J1-12 (Blue-up)</b><br>
      • Orange ♀ → <b>J1-13</b> &nbsp;|&nbsp; Black ♀ → <b>J1-2/14</b>
    </span>
  </button>
  <button class="btn btn-run" data-run="RunB" onclick="setRun('RunB', 'Run B (Keys/Dial Pair 1: Purple->J1-9 White, Yellow->J1-10 Yellow, Orange->J1-13)', '34')">
    <b style="color:var(--warn)">🟠 Run B · IC1 Keys/Dial Pair 1 (J1-9 &amp; J1-10)</b><br>
    <span class="mut" style="font-size:.85em">
      • Untaped Purple ♀ → <b>J1-9 (White)</b><br>
      • Untaped Yellow ♀ → <b>J1-10 (Yellow)</b><br>
      • Orange ♀ → <b>J1-13</b> &nbsp;|&nbsp; Black ♀ → <b>J1-2/14</b>
    </span>
  </button>
  <button class="btn btn-run" data-run="RunC" onclick="setRun('RunC', 'Run C (Keys/Dial Pair 2: Purple->J1-4 Brown, Yellow->J1-9 White, Orange->J1-13)', '35')">
    <b style="color:var(--blue)">🔵 Run C · IC1 Keys/Dial Pair 2 (J1-4 &amp; J1-9)</b><br>
    <span class="mut" style="font-size:.85em">
      • Untaped Purple ♀ → <b>J1-4 (Brown)</b><br>
      • Untaped Yellow ♀ → <b>J1-9 (White)</b><br>
      • Orange ♀ → <b>J1-13</b> &nbsp;|&nbsp; Black ♀ → <b>J1-2/14</b>
    </span>
  </button>
</div>

<!-- Trigger settings bar -->
<div class="card" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;justify-content:space-between">
  <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;flex:2">
    <div>
      <label class="mut" style="font-size:.8em">Trigger Pin &amp; Edge:</label>
      <select id="cap-trg" style="width:auto;min-width:245px">
        <option value="34" selected>Trigger on Purple (GPIO 34 · Falling ↓)</option>
        <option value="35">Trigger on Yellow (GPIO 35 · Falling ↓)</option>
        <option value="25">Trigger on Orange (GPIO 25 · Falling ↓)</option>
        <option value="-1">Immediate Snapshot (no trigger wait)</option>
        <option value="34:1">Trigger on Purple (GPIO 34 · Rising ↑)</option>
        <option value="35:1">Trigger on Yellow (GPIO 35 · Rising ↑)</option>
        <option value="25:1">Trigger on Orange (GPIO 25 · Rising ↑)</option>
      </select>
    </div>
    <div>
      <label class="mut" style="font-size:.8em">Timeout:</label>
      <select id="cap-tmo" style="width:auto">
        <option value="5">5 sec</option>
        <option value="8" selected>8 sec (fast)</option>
        <option value="15">15 sec</option>
        <option value="20">20 sec</option>
      </select>
    </div>
    <div>
      <label class="mut" style="font-size:.8em">Sample Rate (40k samples):</label>
      <select id="cap-clk" style="width:auto">
        <option value="20000" selected>20 kHz (2.0 SEC window — best for keys/dial!)</option>
        <option value="10000">10 kHz (4.0 SEC window — ultra long!)</option>
        <option value="50000">50 kHz (800 ms window)</option>
        <option value="200000">200 kHz (200 ms)</option>
        <option value="500000">500 kHz (80 ms)</option>
        <option value="1000000">1 MHz (40 ms — best for Run A display)</option>
        <option value="2000000">2 MHz (20 ms)</option>
      </select>
    </div>
    <div style="flex:1;min-width:180px">
      <label class="mut" style="font-size:.8em">Optional Screen Text / Note:</label>
      <input type="text" id="cap-note" placeholder="e.g. FM1 96.5">
    </div>
  </div>
  <div style="display:flex;gap:6px;flex-wrap:wrap">
    <button class="btn" style="background:var(--ok-bg);border-color:var(--ok);color:var(--ok)" onclick="captureControl('IDLE_BASELINE', 'Idle Baseline (no buttons touched)', '-1')">📸 1. Capture Idle Baseline</button>
    <button class="btn" style="background:var(--warn-bg);border-color:var(--warn);color:var(--warn)" onclick="autoDetectTrigger()">🔍 Auto-Find Trigger Pin (tap any key)</button>
    <button class="btn" onclick="captureControl('DIMMER_SWEEP', 'Roll Dash Dimmer Wheel')">🔆 Dimmer Sweep</button>
  </div>
</div>

<!-- ===================================================================== -->
<h2>
  <span>2 · Full 3-Run Faceplate Map — Click Every Button on Run A, Run B, and Run C!</span>
  <span class="mut" style="font-size:.84em">
    🟢 Run A: <b id="cnt-RunA" style="color:var(--ok)">0</b>/27 &nbsp;·&nbsp;
    🟠 Run B: <b id="cnt-RunB" style="color:var(--warn)">0</b>/27 &nbsp;·&nbsp;
    🔵 Run C: <b id="cnt-RunC" style="color:var(--blue)">0</b>/27 &nbsp;·&nbsp;
    Total: <b id="mapped-cnt" style="color:#fff">0</b>/81
  </span>
</h2>

<div class="radio-shell">
  <!-- Top Eject button + CD Slot -->
  <div class="radio-top-row">
    <button class="rbtn" id="ctl-EJECT" style="width:180px;padding:6px 12px" onclick="captureControl('EJECT', 'Top Eject Button (⏏)')">
      ⏏ EJECT <span class="b-badges" id="bdg-EJECT"></span>
    </button>
  </div>
  <div class="cd-slot"></div>

  <div class="radio-body">
    <!-- Left Vertical Column (5 buttons) -->
    <div class="side-col">
      <button class="rbtn" id="ctl-CD_AUX" onclick="captureControl('CD_AUX', 'Left Col 1: CD / AUX')">
        CD / AUX <span class="b-badges" id="bdg-CD_AUX"></span>
      </button>
      <button class="rbtn" id="ctl-RADIO" onclick="captureControl('RADIO', 'Left Col 2: RADIO (AM/FM)')">
        RADIO <span class="b-badges" id="bdg-RADIO"></span>
      </button>
      <button class="rbtn" id="ctl-SOUND" onclick="captureControl('SOUND', 'Left Col 3: SOUND')">
        SOUND <span class="b-badges" id="bdg-SOUND"></span>
      </button>
      <button class="rbtn" id="ctl-MENU" onclick="captureControl('MENU', 'Left Col 4: MENU')">
        MENU <span class="b-badges" id="bdg-MENU"></span>
      </button>
      <button class="rbtn" id="ctl-PHONE_ANS" style="color:#52c47e" onclick="captureControl('PHONE_ANS', 'Left Col 5: Phone Answer (Green Handset)')">
        📞 ANS <span class="b-badges" id="bdg-PHONE_ANS"></span>
      </button>
    </div>

    <!-- Center Column: Red Display + Keypads + Rotary Dial -->
    <div class="center-col">
      <div class="lcd-screen">
        <span id="lcd-sim-text">FORD 6000 CD</span>
        <span>12:50</span>
      </div>

      <div class="lower-deck">
        <!-- Left 6-button keypad (1, 2, 5, 6, *, 9) -->
        <div class="keypad-grid">
          <button class="rbtn" id="ctl-KEY_1" onclick="captureControl('KEY_1', 'Keypad 1')">1 <span class="b-badges" id="bdg-KEY_1"></span></button>
          <button class="rbtn" id="ctl-KEY_2" onclick="captureControl('KEY_2', 'Keypad 2')">2 <span class="b-badges" id="bdg-KEY_2"></span></button>
          <button class="rbtn" id="ctl-KEY_5" onclick="captureControl('KEY_5', 'Keypad 5')">5 <span class="b-badges" id="bdg-KEY_5"></span></button>
          <button class="rbtn" id="ctl-KEY_6" onclick="captureControl('KEY_6', 'Keypad 6')">6 <span class="b-badges" id="bdg-KEY_6"></span></button>
          <button class="rbtn" id="ctl-KEY_STAR" onclick="captureControl('KEY_STAR', 'Keypad *')">* <span class="b-badges" id="bdg-KEY_STAR"></span></button>
          <button class="rbtn" id="ctl-KEY_9" onclick="captureControl('KEY_9', 'Keypad 9')">9 <span class="b-badges" id="bdg-KEY_9"></span></button>
        </div>

        <!-- Center Rotary Volume / Power Knob + Seek Left / Right -->
        <div class="knob-zone">
          <div class="knob-ring">
            <button class="rbtn" id="ctl-DIAL_CCW" style="padding:8px 7px;font-size:.82em" onclick="captureControl('DIAL_CCW', 'Turn Rotary Dial Counter-Clockwise (VOL -)')">
              ↺ CCW<span class="b-sub">VOL −</span><span class="b-badges" id="bdg-DIAL_CCW"></span>
            </button>
            <button class="vol-knob rbtn" id="ctl-DIAL_PUSH" onclick="captureControl('DIAL_PUSH', 'Push Center Rotary Knob (ON/OFF)')">
              <span>PUSH</span>
              <span style="font-size:.75em;color:var(--mut)">ON/OFF</span>
              <span class="b-badges" id="bdg-DIAL_PUSH"></span>
            </button>
            <button class="rbtn" id="ctl-DIAL_CW" style="padding:8px 7px;font-size:.82em" onclick="captureControl('DIAL_CW', 'Turn Rotary Dial Clockwise (VOL +)')">
              ↻ CW<span class="b-sub">VOL +</span><span class="b-badges" id="bdg-DIAL_CW"></span>
            </button>
          </div>
          <div class="seek-row">
            <button class="rbtn" id="ctl-SEEK_PREV" style="border-radius:20px;padding:7px 14px" onclick="captureControl('SEEK_PREV', 'Seek Left (◄)')">
              ◄ <span class="b-badges" id="bdg-SEEK_PREV"></span>
            </button>
            <button class="rbtn" id="ctl-SEEK_NEXT" style="border-radius:20px;padding:7px 14px" onclick="captureControl('SEEK_NEXT', 'Seek Right (►)')">
              ► <span class="b-badges" id="bdg-SEEK_NEXT"></span>
            </button>
          </div>
        </div>

        <!-- Right 6-button keypad (3, 4, 7, 8, 0, #i) -->
        <div class="keypad-grid">
          <button class="rbtn" id="ctl-KEY_3" onclick="captureControl('KEY_3', 'Keypad 3')">3 <span class="b-badges" id="bdg-KEY_3"></span></button>
          <button class="rbtn" id="ctl-KEY_4" onclick="captureControl('KEY_4', 'Keypad 4')">4 <span class="b-badges" id="bdg-KEY_4"></span></button>
          <button class="rbtn" id="ctl-KEY_7" onclick="captureControl('KEY_7', 'Keypad 7')">7 <span class="b-badges" id="bdg-KEY_7"></span></button>
          <button class="rbtn" id="ctl-KEY_8" onclick="captureControl('KEY_8', 'Keypad 8')">8 <span class="b-badges" id="bdg-KEY_8"></span></button>
          <button class="rbtn" id="ctl-KEY_0" onclick="captureControl('KEY_0', 'Keypad 0')">0 <span class="b-badges" id="bdg-KEY_0"></span></button>
          <button class="rbtn" id="ctl-KEY_HASH" onclick="captureControl('KEY_HASH', 'Keypad # i')"># i <span class="b-badges" id="bdg-KEY_HASH"></span></button>
        </div>
      </div>
    </div>

    <!-- Right Vertical Column (5 buttons) -->
    <div class="side-col">
      <button class="rbtn" id="ctl-R_TOP1" onclick="captureControl('R_TOP1', 'Right Col 1 (Top: CLOCK)')">
        CLOCK <span class="b-sub">Right 1</span><span class="b-badges" id="bdg-R_TOP1"></span>
      </button>
      <button class="rbtn" id="ctl-R_TOP2" onclick="captureControl('R_TOP2', 'Right Col 2 (TA / Traffic)')">
        TA <span class="b-sub">Right 2</span><span class="b-badges" id="bdg-R_TOP2"></span>
      </button>
      <button class="rbtn" id="ctl-R_MID3" onclick="captureControl('R_MID3', 'Right Col 3 (Middle)')">
        RIGHT 3 <span class="b-badges" id="bdg-R_MID3"></span>
      </button>
      <button class="rbtn" id="ctl-R_LOW4" onclick="captureControl('R_LOW4', 'Right Col 4')">
        RIGHT 4 <span class="b-badges" id="bdg-R_LOW4"></span>
      </button>
      <button class="rbtn" id="ctl-PHONE_END" style="color:#ff6b5b" onclick="captureControl('PHONE_END', 'Right Col 5: Phone Hangup (Red Handset)')">
        📵 END <span class="b-badges" id="bdg-PHONE_END"></span>
      </button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<h2>3 · Full Mapping Plan (All 27 Controls × All 3 Wire Runs = Complete Map)</h2>
<div class="card">
  <p class="mut" style="margin:0 0 6px">Buttons glow <b>BRIGHT GREEN</b> when they are captured on the <b>currently selected Run</b> (and keep small <code>✔A</code>, <code>✔B</code>, <code>✔C</code> badges as you complete each run):</p>
  <ol style="margin:2px 0 0 18px;padding:0">
    <li><b>🟢 Run A (Display Bus: <code>Untaped Purple → J1-11 Blue</code>, <code>Untaped Yellow → J1-12 Blue-up</code>, <code>Orange → J1-13</code>):</b>
      <br>• Click <b>"📸 1. Capture Idle Baseline"</b> first.
      <br>• Click through all 27 buttons/dial actions on the virtual faceplate above (pressing each button on the radio when the red banner says ARMED). Every button turns green with a <b><code>✔A</code></b> badge!
    </li>
    <li><b>🟠 Run B (Keys/Dial Pair 1: move <code>Untaped Purple → J1-9 White</code>, <code>Untaped Yellow → J1-10 Yellow</code>):</b>
      <br>• Click <b>"🟠 Run B"</b> at the top of the page (the buttons reset to un-highlighted for Run B while keeping their <code>✔A</code> badge).
      <br>• Click <b>"📸 1. Capture Idle Baseline"</b>, then click <b>"🔍 Auto-Find Trigger Pin"</b> while tapping any radio button so it locks onto the active trigger pin (`34`, `35`, or `25`), then click through all 27 controls to earn their <b><code>✔B</code></b> badges!
    </li>
    <li><b>🔵 Run C (Keys/Dial Pair 2: move <code>Untaped Purple → J1-4 Brown</code>, <code>Untaped Yellow → J1-9 White</code>):</b>
      <br>• Click <b>"🔵 Run C"</b> at the top of the page, click <b>"📸 1. Capture Idle Baseline"</b> (and <b>"🔍 Auto-Find Trigger Pin"</b> if needed), then click through all 27 controls to earn their <b><code>✔C</code></b> badges!
    </li>
  </ol>
</div>

<!-- ===================================================================== -->
<h2>4 · Live Notes for Agent &amp; Reference Photo</h2>
<div class="card">
  <div class="grid3" style="grid-template-columns: 2fr 1fr; align-items:center">
    <div>
      <label class="mut" style="font-size:.85em">Live message / note to Agent (auto-saves to <code>live_session.json</code> as you type):</label>
      <input type="text" id="notes-inp" placeholder="Type any observations, screen text, or questions here..." oninput="saveNotes()">
      <div style="margin-top:8px">
        <label class="mut" style="font-size:.85em">K11 Display Observation (already pre-filled from your photo showing 14-segment character cells + 4-digit clock):</label>
        <input type="text" id="k11-inp" oninput="saveNotes()">
      </div>
    </div>
    <div style="text-align:center">
      <a href="/photo.jpg" target="_blank"><img src="/photo.jpg" alt="Your 6000CD Faceplate" style="max-width:100%;max-height:110px;border-radius:6px;border:1px solid var(--line)"></a>
      <div class="mut" style="font-size:.75em">Your actual 6000CD front photo (click to enlarge)</div>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<h2>5 · Captured Waveforms &amp; Edge Counts (<span id="cap-count">0</span> captures saved to disk)</h2>
<div id="cap-list"></div>

<script>
const ALL_CONTROLS = [
  'EJECT','CD_AUX','RADIO','SOUND','MENU','PHONE_ANS',
  'KEY_1','KEY_2','KEY_5','KEY_6','KEY_STAR','KEY_9',
  'DIAL_CCW','DIAL_PUSH','DIAL_CW','SEEK_PREV','SEEK_NEXT',
  'KEY_3','KEY_4','KEY_7','KEY_8','KEY_0','KEY_HASH',
  'R_TOP1','R_TOP2','R_MID3','R_LOW4','PHONE_END'
];

let currentRunCode = 'RunA';
let stateData = {};

function setBanner(text, cls){
  const b = document.getElementById('banner');
  b.textContent = text;
  b.className = 'status-banner' + (cls ? ' ' + cls : '');
}

function setRun(code, fullLabel, defaultTrg){
  currentRunCode = code;
  document.querySelectorAll('#run-selector .btn-run').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.run === code);
  });
  if(defaultTrg) document.getElementById('cap-trg').value = defaultTrg;
  fetch('/api/update', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({active_run: code, active_run_desc: fullLabel, event: 'Switched wire hookup to ' + fullLabel})
  }).then(r => r.json()).then(renderState);
}

let noteTimer = null;
function saveNotes(){
  clearTimeout(noteTimer);
  noteTimer = setTimeout(() => {
    const k11 = document.getElementById('k11-inp').value;
    const notes = document.getElementById('notes-inp').value;
    fetch('/api/update', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({k11_observation: k11, notes: notes})
    }).then(r => r.json()).then(d => {
      document.getElementById('last-sync').textContent = 'Synced: ' + d.updated_at;
    });
  }, 250);
}

function captureControl(ctlId, ctlLabel, forceTrg){
  const extraNote = document.getElementById('cap-note').value.trim();
  const fullNote = extraNote ? (ctlLabel + ' | Screen: ' + extraNote) : ctlLabel;
  const trgRaw = forceTrg || document.getElementById('cap-trg').value;
  let trg = trgRaw, edg = '2';
  if(trgRaw.indexOf(':') !== -1){
    const parts = trgRaw.split(':');
    trg = parts[0];
    edg = parts[1];
  } else if(trgRaw === '-1'){
    edg = '1';
  }
  const clk = parseInt(document.getElementById('cap-clk').value, 10) || 1000000;
  const tmo = parseInt(document.getElementById('cap-tmo').value, 10) || 8;

  document.getElementById('lcd-sim-text').textContent = 'ARMED: ' + ctlId.slice(0, 10);
  if(trg === '-1'){
    setBanner('⚡ Capturing ' + ctlLabel + ' immediately (no trigger)...', 'armed');
  } else {
    setBanner('🔴 ARMED FOR [' + ctlLabel.toUpperCase() + '] on ' + currentRunCode + ' (GPIO ' + trg + ') — PRESS IT ON THE RADIO NOW! (' + tmo + 's window)', 'armed');
  }

  fetch('/api/capture', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      run_code: currentRunCode,
      control_id: ctlId,
      tag: ctlId.toLowerCase(),
      note: fullNote,
      trg: trg,
      edg: edg,
      clk: clk,
      tmo: tmo
    })
  }).then(r => r.json()).then(res => {
    if(res.ok){
      document.getElementById('lcd-sim-text').textContent = 'OK: ' + ctlId.slice(0, 11);
      setBanner('✔ Captured [' + ctlLabel + '] on ' + currentRunCode + ' → ' + res.capture.filename + ' (' + res.capture.summary_text + ')', '');
    } else {
      document.getElementById('lcd-sim-text').textContent = 'TIMEOUT / ERR';
      setBanner('⚠ [' + ctlLabel + ']: ' + (res.error || 'Timed out — click "🔍 Auto-Find Trigger Pin" or switch trigger to GPIO 35 / GPIO 25 / Immediate!'), 'err');
    }
    if(res.state) renderState(res.state);
  }).catch(err => {
    setBanner('⚠ Local server connection error: ' + err, 'err');
  });
}

async function autoDetectTrigger(){
  const pins = [
    {trg: '34', edg: '2', label: 'Purple (GPIO 34 · Falling ↓)'},
    {trg: '35', edg: '2', label: 'Yellow (GPIO 35 · Falling ↓)'},
    {trg: '25', edg: '2', label: 'Orange (GPIO 25 · Falling ↓)'}
  ];
  for(const p of pins){
    setBanner('🔍 Testing trigger on ' + p.label + ' (4s window) — TAP ANY RADIO BUTTON REPEATEDLY NOW!', 'armed');
    try {
      const r = await fetch('/api/capture', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          run_code: currentRunCode,
          control_id: 'TRIG_PROBE',
          tag: 'trig_probe_' + p.trg,
          note: 'Auto-find trigger probe on GPIO ' + p.trg,
          trg: p.trg,
          edg: p.edg,
          clk: 1000000,
          tmo: 4
        })
      });
      const res = await r.json();
      if(res.state) renderState(res.state);
      if(res.ok){
        document.getElementById('cap-trg').value = p.trg;
        setBanner('✔ Found active trigger on ' + p.label + '! Locked in for ' + currentRunCode + ' (' + res.capture.summary_text + ')', '');
        return;
      }
    } catch(e){}
  }
  setBanner('⚠ No falling edge triggered on 34, 35, or 25 in 4s — check idle levels using "📸 1. Capture Idle Baseline"!', 'err');
}

function drawSparkSvg(spark, color){
  if(!spark || !spark.length) return '';
  const w = 600, h = 28;
  const step = w / spark.length;
  let d = '';
  let yPrev = spark[0] === 0 ? 23 : 5;
  d += `M 0 ${yPrev}`;
  for(let i = 0; i < spark.length; i++){
    const x0 = (i * step).toFixed(1);
    const x1 = ((i + 1) * step).toFixed(1);
    if(spark[i] === 2){
      d += ` L ${x0} 5 L ${x0} 23 L ${x1} 5 L ${x1} 23`;
      yPrev = 23;
    } else {
      const y = spark[i] === 0 ? 23 : 5;
      if(y !== yPrev) d += ` L ${x0} ${y}`;
      d += ` L ${x1} ${y}`;
      yPrev = y;
    }
  }
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><path d="${d}" stroke="${color}" stroke-width="1.6" fill="none"/></svg>`;
}

function renderState(st){
  stateData = st;
  document.getElementById('last-sync').textContent = 'Synced: ' + (st.updated_at || '');
  if(st.active_run){
    currentRunCode = st.active_run;
    document.querySelectorAll('#run-selector .btn-run').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.run === currentRunCode);
    });
  }
  if(document.activeElement !== document.getElementById('k11-inp')){
    document.getElementById('k11-inp').value = st.k11_observation || '';
  }
  if(document.activeElement !== document.getElementById('notes-inp')){
    document.getElementById('notes-inp').value = st.notes || '';
  }

  // Update faceplate button badges & per-run counts
  const mapped = st.mapped_controls || {};
  let cntA = 0, cntB = 0, cntC = 0;
  ALL_CONTROLS.forEach(cid => {
    const btn = document.getElementById('ctl-' + cid);
    const bdg = document.getElementById('bdg-' + cid);
    if(!btn || !bdg) return;
    btn.classList.remove('mapped-RunA','mapped-RunB','mapped-RunC','mapped-multi');
    const runs = mapped[cid] || [];
    if(runs.includes('RunA')) cntA++;
    if(runs.includes('RunB')) cntB++;
    if(runs.includes('RunC')) cntC++;
    // Highlight button green if it has been captured on the CURRENTLY selected run!
    if(runs.includes(currentRunCode)){
      btn.classList.add('mapped-multi');
    }
    if(runs.length > 0){
      bdg.innerHTML = runs.map(r => {
        const short = r.replace('Run','');
        return `<span class="b-dot ${short}">✔${short}</span>`;
      }).join('');
    } else {
      bdg.innerHTML = '';
    }
  });
  document.getElementById('cnt-RunA').textContent = cntA;
  document.getElementById('cnt-RunB').textContent = cntB;
  document.getElementById('cnt-RunC').textContent = cntC;
  document.getElementById('mapped-cnt').textContent = (cntA + cntB + cntC);

  const caps = (st.captures || []).slice().reverse();
  document.getElementById('cap-count').textContent = caps.length;
  const colors = {'0': '#a569bd', '1': '#f1c40f', '5': '#e67e22'};
  const html = caps.map(c => {
    const chs = (c.analysis && c.analysis.channels) ? c.analysis.channels : {};
    const chRows = ['0','1','5'].map(cid => {
      const ch = chs[cid];
      if(!ch) return '';
      const hasEdges = ch.edges > 0;
      const badge = hasEdges
        ? `<span class="pill ok">${ch.edges} edges! (min pulse: ${ch.min_pulse_us} µs ≈ ${ch.est_max_rate_hz} Hz)</span>`
        : `<span class="pill warn">0 edges (steady ${ch.idle_level})</span>`;
      return `<div style="margin-top:5px">
        <div style="display:flex;justify-content:space-between;font-size:.84em">
          <b><span class="sw" style="background:${colors[cid]}"></span>${ch.label}</b>
          <span>Idle: ${ch.idle_level} (${ch.high_pct}% HIGH) &nbsp; ${badge}</span>
        </div>
        ${drawSparkSvg(ch.spark, colors[cid])}
      </div>`;
    }).join('');
    const stPill = c.status.indexOf('OK') === 0
      ? `<span class="pill ok">${c.status}</span>`
      : `<span class="pill bad">${c.status}</span>`;
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px">
        <div><b>${c.filename}</b> &nbsp; <span class="pill warn">${c.run_code}</span> &nbsp; <span class="pill ok">${c.control_id || 'manual'}</span> &nbsp; ${stPill}</div>
        <div class="mut" style="font-size:.84em">${c.time} · trg=${c.trg} edg=${c.edg} clk=${c.clk} Hz</div>
      </div>
      <div style="margin:3px 0"><b>Control / Screen:</b> ${c.note}</div>
      ${chRows}
    </div>`;
  }).join('');
  document.getElementById('cap-list').innerHTML = html || '<p class="mut">No captures yet — click any button on the virtual 6000CD faceplate above to capture!</p>';
}

fetch('/api/state').then(r => r.json()).then(renderState);
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/photo.jpg" and os.path.exists(PHOTO_PATH):
            with open(PHOTO_PATH, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/api/state":
            with STATE_LOCK:
                st = load_state()
            self._send_json(st)
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            req = json.loads(raw.decode("utf-8"))
        except Exception:
            req = {}

        if self.path == "/api/update":
            with STATE_LOCK:
                st = load_state()
                for k in ("active_run", "active_run_desc", "k11_observation", "notes"):
                    if k in req:
                        st[k] = req[k]
                save_state(st, req.get("event"))
            self._send_json(st)

        elif self.path == "/api/capture":
            run_code = req.get("run_code", "RunA")
            control_id = req.get("control_id", "MANUAL")
            tag = req.get("tag", control_id.lower())
            note = req.get("note", "")
            trg = str(req.get("trg", "-1"))
            edg = str(req.get("edg", "2"))
            clk = int(req.get("clk", 1000000))
            smp = 40000
            tmo = int(req.get("tmo", 8))

            with STATE_LOCK:
                st = load_state()
                idx = len(st.get("captures", [])) + 1

            ts = datetime.datetime.now().strftime("%H%M%S")
            safe_tag = "".join(c if c.isalnum() or c in "_-" else "_" for c in tag)[:24]
            filename = f"cap_{idx:02d}_{run_code}_{safe_tag}_{ts}.bin"
            filepath = os.path.join(CAP_DIR, filename)
            port = find_serial_port("/dev/ttyUSB0")

            try:
                with SERIAL_LOCK:
                    status_msg, raw_data = run_esp32_capture(port, trg, edg, clk, smp, tmo, filepath)
                analysis = analyze_bin(raw_data, clk)
                chs = analysis.get("channels", {})
                e0 = chs.get("0", {}).get("edges", 0)
                e1 = chs.get("1", {}).get("edges", 0)
                e5 = chs.get("5", {}).get("edges", 0)
                summary_text = f"Purple(34): {e0} edges, Yellow(35): {e1} edges, Orange(25): {e5} edges"
                ok = status_msg.startswith("OK")
                cap_entry = {
                    "id": idx,
                    "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "filename": filename,
                    "filepath": filepath,
                    "port": port,
                    "run_code": run_code,
                    "control_id": control_id,
                    "note": note,
                    "trg": trg,
                    "edg": edg,
                    "clk": clk,
                    "status": status_msg,
                    "summary_text": summary_text,
                    "analysis": analysis,
                }
                with STATE_LOCK:
                    st = load_state()
                    st.setdefault("captures", []).append(cap_entry)
                    if ok and control_id:
                        mc = st.setdefault("mapped_controls", {})
                        runs_for_ctl = mc.setdefault(control_id, [])
                        if run_code not in runs_for_ctl:
                            runs_for_ctl.append(run_code)
                    save_state(st, f"Capture {filename} [{control_id}]: {status_msg} — {summary_text}")
                self._send_json({"ok": ok, "capture": cap_entry, "state": st, "error": None if ok else status_msg})
            except Exception as e:
                err_msg = f"Serial error on {port}: {e}"
                with STATE_LOCK:
                    st = load_state()
                    save_state(st, err_msg)
                self._send_json({"ok": False, "error": err_msg, "state": st})
        else:
            self.send_error(404)


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    port = 8765
    srv = ThreadedHTTPServer(("127.0.0.1", port), Handler)
    print(f"Live 6000CD Faceplate Mapper running at http://127.0.0.1:{port}", flush=True)
    srv.serve_forever()
