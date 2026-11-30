#!/usr/bin/env python3
"""
Live Web Dashboard, Text Writer & Segment Mapper for the Ford 6000 CD Faceplate Bench Emulator.
Connects to the ESP32 on /dev/ttyUSB0 (115200 baud) and serves an interactive UI on http://127.0.0.1:8766.
"""
import argparse
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import serial

# 5-nibble (15-bit) 14-segment character font decoded from the 19 in-car Run A captures
# Nibble format: [N0, N1, N2, N3, N4] (each nibble uses bits 3,2,1 = 0x8, 0x4, 0x2)
#   N0: 0x4=B (top-right vert), 0x2=C (bot-right vert), 0x8=DP/dot
#   N1: 0x8=M (bot-right diag), 0x4=J (top-right diag), 0x2=G2 (mid-right horiz)
#   N2: 0x8=I (top-center vert), 0x4=A (top horiz),     0x2=colon/dot
#   N3: 0x8=K (bot-left diag),  0x4=H (top-left diag),  0x2=G1 (mid-left horiz)
#   N4: 0x8=D (bot horiz),      0x4=F (top-left vert),  0x2=E (bot-left vert)
# Uppercase glyphs generated 2026-11-30 from the measured segment map (tools/lcd_segment_calibrator.py):
# N2 bit 8 = lower centre vertical (L), N2 bit 2 = upper centre vertical (I). Symbols are standard shapes, not photo-checked.
FONT_14SEG = {
    " ": "00000",
    "A": "62426",
    "B": "62E08",
    "C": "0040E",
    "D": "60E08",
    "E": "0242E",
    "F": "02426",
    "G": "2240E",
    "H": "62026",
    "I": "00E08",
    "J": "6000A",
    "K": "0C026",
    "L": "0000E",
    "M": "64046",
    "N": "68046",
    "O": "6040E",
    "P": "42426",
    "Q": "6840E",
    "R": "4A426",
    "S": "2242C",
    "T": "00E00",
    "U": "6000E",
    "V": "04086",
    "W": "68086",
    "X": "0C0C0",
    "Y": "04840",
    "Z": "04488",
    "0": "6040E",
    "1": "60000",
    "2": "4242A",
    "3": "62428",
    "4": "62024",
    "5": "2242C",
    "6": "2242E",
    "7": "60400",
    "8": "6242E",
    "9": "6242C",
    "-": "02020",
    "_": "00008",
    "=": "02028",
    "/": "04080",
    "\\": "08040",
    "*": "0EAE0",
    "+": "02A20",
    "<": "0C000",
    ">": "000C0",
    "[": "0040E",
    "]": "60408",
    "!": "00200",
    "?": "42C00",
    "|": "00A00",
    # Lowercase 14-segment glyphs (a-z)
    "a": "2222A",
    "b": "2202E",
    "c": "0202A",
    "d": "6202A",
    "e": "000AA",
    "f": "02A20",
    "g": "6242C",
    "h": "22026",
    "i": "00200",
    "j": "2000A",
    "k": "0CA00",
    "l": "00A00",
    "m": "22222",
    "n": "22022",
    "o": "2202A",
    "p": "42426",
    "q": "62424",
    "r": "00022",
    "s": "2202C",
    "t": "0202E",
    "u": "2000A",
    "v": "00082",
    "w": "28082",
    "x": "0C0C0",
    "y": "6202C",
    "z": "000A8",
}

# Clock digit table, measured 2026-11-30 with tools/lcd_clock_calibrator.py (each bit's segment was
# located on the glass). CLOCK_DIGITS[position][digit] = {RAM byte: bit mask}. D1 is the hours-tens
# position and can only draw "1" (segments B+C) and "2"; the other digits cannot be drawn exactly there.
CLOCK_DIGITS = {
    "D1": {
        "1": {15: 0xC0},
        "2": {15: 0x60},
    },
    "D2": {
        "0": {15: 0x0A, 16: 0xCA}, "1": {16: 0x0A}, "2": {15: 0x08, 16: 0xE2}, "3": {16: 0xEA},
        "4": {15: 0x02, 16: 0x2A}, "5": {15: 0x02, 16: 0xE8}, "6": {15: 0x0A, 16: 0xE8},
        "7": {16: 0x4A}, "8": {15: 0x0A, 16: 0xEA}, "9": {15: 0x02, 16: 0xEA},
    },
    "D3": {
        "0": {17: 0xAC, 18: 0xA0}, "1": {18: 0xA0}, "2": {17: 0x8E, 18: 0x20}, "3": {17: 0x0E, 18: 0xA0},
        "4": {17: 0x22, 18: 0xA0}, "5": {17: 0x2E, 18: 0x80}, "6": {17: 0xAE, 18: 0x80},
        "7": {17: 0x04, 18: 0xA0}, "8": {17: 0xAE, 18: 0xA0}, "9": {17: 0x2E, 18: 0xA0},
    },
    "D4": {
        "0": {18: 0x0A, 19: 0xCA}, "1": {19: 0x0A}, "2": {18: 0x08, 19: 0xE2}, "3": {19: 0xEA},
        "4": {18: 0x02, 19: 0x2A}, "5": {18: 0x02, 19: 0xE8}, "6": {18: 0x0A, 19: 0xE8},
        "7": {19: 0x4A}, "8": {18: 0x0A, 19: 0xEA}, "9": {18: 0x02, 19: 0xEA},
    },
}
COLON_BIT = (17, 6)


def encode_clock_5bytes(clock_str, colon_on=True):
    """
    Encode 'HH:MM' or 'HHMM' into RAM bytes 15..19 (10 hex chars). A space or a digit the position
    cannot draw (anything but 1 or 2 in the hours-tens position) leaves that digit blank.
    """
    c = clock_str.replace(":", "")
    c = (c.rjust(4) if len(c) < 4 else c[:4])
    out = [0] * 5
    for pos, ch in zip(("D1", "D2", "D3", "D4"), c):
        for byte, mask in CLOCK_DIGITS[pos].get(ch, {}).items():
            out[byte - 15] |= mask
    if colon_on:
        out[COLON_BIT[0] - 15] |= 1 << COLON_BIT[1]
    return "".join(f"{b:02X}" for b in out)


# Punctuation mark that follows a character cell (the "8" bit of nibble N0), measured 2026-11-30:
# C1 dot, C3/C7/C8 comma, C9/C10 colon. Other cells have no mark.
PUNCT_CELLS = {0: ".", 2: ",", 6: ",", 7: ",", 8: ":", 9: ":"}

# Named status-icon bits (byte, bit) in the 40-byte LCD RAM, named by hand on the glass 2026-11-30 with
# tools/lcd_icon_calibrator.py. Each numbered disc 1..6 is three bits: the number itself plus a left and a
# right half circle; with all three lit it reads as one round disc. NUMn = number only, LEFTn / RIGHTn =
# one half, DISCn = number + both halves.
_NUM = {1: (20, 2), 2: (20, 1), 3: (20, 3), 4: (20, 6), 5: (20, 5), 6: (20, 7)}
_LEFT = {3: (13, 7), 1: (13, 6), 2: (13, 5), 6: (14, 7), 4: (14, 6), 5: (14, 5)}
_RIGHT = {3: (13, 3), 1: (13, 2), 2: (13, 1), 6: (14, 3), 4: (14, 2), 5: (14, 1)}
ICON_BITS = {
    "NEWS": [(12, 3)], "TP": [(12, 2)], "TA_L": [(12, 1)], "BOX_AROUND_TP": [(21, 6)], "L_TO_D": [(21, 5)],
}
for _n in range(1, 7):
    ICON_BITS[f"NUM{_n}"] = [_NUM[_n]]
    ICON_BITS[f"LEFT{_n}"] = [_LEFT[_n]]
    ICON_BITS[f"RIGHT{_n}"] = [_RIGHT[_n]]
    ICON_BITS[f"DISC{_n}"] = [_NUM[_n], _LEFT[_n], _RIGHT[_n]]


def parse_cells(text):
    """Split text into 12 (char, mark) cells. A '.', ',' or ':' directly after a character is drawn
    as that cell's punctuation mark when the cell has one; otherwise it takes a cell of its own."""
    chars, marks = [], []
    for ch in text.upper():
        if chars and ch in ".,:" and PUNCT_CELLS.get(len(chars) - 1) == ch and not marks[-1]:
            marks[-1] = True
            continue
        if len(chars) < 12:
            chars.append(ch)
            marks.append(False)
    while len(chars) < 12:
        chars.append(" ")
        marks.append(False)
    return chars, marks


def encode_text_to_40bytes(text, colon_on=True, clock_str="15:19", icons_mask=0, icon_names=()):
    """
    Encode a 12-character string (rendered in crisp factory all-caps A-Z / 0-9 + symbols)
    plus the 4-digit clock into the 40-byte (80-nibble) Ford 6000 CD PCF8576 RAM layout.
    """
    chars, marks = parse_cells(text)
    n = ["0"] * 80

    clk = encode_clock_5bytes(clock_str, colon_on)
    for i, ch in enumerate(clk):
        n[30 + i] = ch

    cells = []
    for c, mk in zip(chars, marks):
        g = FONT_14SEG.get(c, "00000")
        if mk:  # punctuation mark = bit 8 of the cell's first nibble
            g = "%X" % (int(g[0], 16) | 8) + g[1:]
        cells.append(g)

    # Cell 1 (leftmost): n[20:25] forward
    n[20:25] = list(cells[0])
    # Cell 2: n[15:20] forward
    n[15:20] = list(cells[1])
    # Cell 3: n[1]=N0, n[0]=N1, n[12]=N2, n[13]=N3, n[14]=N4
    c3 = cells[2]
    n[1], n[0], n[12], n[13], n[14] = c3[0], c3[1], c3[2], c3[3], c3[4]
    # Cell 4: n[2:7] reversed
    n[2:7] = list(cells[3][::-1])
    # Cell 5: n[7:12] reversed
    n[7:12] = list(cells[4][::-1])
    # Cell 6: n[68:73] reversed
    n[68:73] = list(cells[5][::-1])
    # Cell 7: n[73:78] reversed
    n[73:78] = list(cells[6][::-1])
    # Cell 8: n[63:68] forward
    n[63:68] = list(cells[7])
    # Cell 9: n[58:63] forward
    n[58:63] = list(cells[8])
    # Cell 10: n[53:58] forward
    n[53:58] = list(cells[9])
    # Cell 11: n[48:53] forward
    n[48:53] = list(cells[10])
    # Cell 12 (rightmost): n[43:48] forward
    n[43:48] = list(cells[11])

    hex_str = "".join(n)
    b40 = [int(hex_str[i:i+2], 16) for i in range(0, 80, 2)]
    for name in icon_names:
        for byte, bit in ICON_BITS.get(name, []):
            b40[byte] |= 1 << bit
    hex_str = "".join(f"{b:02X}" for b in b40)
    return hex_str, b40

STATE = {
    "connected": False,
    "port": "/dev/ttyUSB0",
    "active_buttons": [],
    "last_button": "None",
    "last_rx_frame": "—",
    "last_tx_frame": "81-50-1E-64-1F-F1",
    "heartbeats": 0,
    "volume": 10,
    "last_rotary_dir": "—",
    "disp_pwm": 0x1E,
    "btn_pwm": 0x64,
    "pwr_state": 0x1F,
    "screen_name": "HALLO WORLD",
    "custom_text": "HALLO WORLD",
    "clock_text": "15:19",
    "lcd_acks": 52,
    "custom_lcd": encode_text_to_40bytes("HALLO WORLD")[1],
    "logs": [],
}
LOCK = threading.Lock()
SER = None

PRESETS = {
    0: ("RADIO (AUX)", [
        0xC0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x06, 0x00, 0x0E,
        0x62, 0x42, 0x62, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xAA, 0xE8,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    ]),
    1: ("FM 96.3 P1", [
        0x2E, 0x82, 0x42, 0x60, 0x00, 0x00, 0x42, 0x86, 0x24, 0x2C,
        0x00, 0x00, 0x02, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xAA, 0xE8,
        0x00, 0x06, 0x00, 0x00, 0x42, 0x42, 0x60, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    ]),
    2: ("FM MANUAL", [
        0x2E, 0x82, 0x42, 0x60, 0x00, 0x00, 0x42, 0x86, 0x24, 0x2C,
        0x00, 0x00, 0x02, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xAA, 0xE8,
        0x00, 0x00, 0x00, 0xC6, 0x00, 0x00, 0x06, 0xC0, 0x00, 0x68,
        0x04, 0x66, 0x24, 0x26, 0x00, 0x00, 0x06, 0x40, 0x46, 0x00
    ]),
    3: ("MUTE", [
        0x00, 0xE2, 0x42, 0x00, 0x00, 0x00, 0xE0, 0x06, 0x00, 0x0E,
        0x64, 0x04, 0x62, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xA0, 0x4A,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    ]),
    4: ("DATE 28/11/26", [
        0x40, 0x00, 0x00, 0x60, 0x00, 0x06, 0x08, 0x06, 0x24, 0x2E,
        0x42, 0x42, 0xA2, 0x00, 0x00, 0xC2, 0xE8, 0x40, 0xA2, 0xEA,
        0x00, 0x00, 0x00, 0xC6, 0x00, 0x00, 0x06, 0xC0, 0x00, 0x00,
        0x00, 0x02, 0x24, 0x2E, 0x08, 0x04, 0x0A, 0x24, 0x24, 0x00
    ]),
    5: ("ALL SEGMENTS ON", [0xFF] * 40),
    6: ("BLANK (ALL OFF)", [0x00] * 40),
}

def add_log(msg):
    ts = time.strftime("%H:%M:%S")
    STATE["logs"].append(f"[{ts}] {msg}")
    if len(STATE["logs"]) > 80:
        STATE["logs"] = STATE["logs"][-80:]

def parse_serial_line(line):
    line = line.strip()
    if not line:
        return
    with LOCK:
        if "HEARTBEAT:" in line:
            STATE["heartbeats"] += 1
            m = re.search(r"([0-9A-F]{2}(?:-[0-9A-F]{2}){5})", line)
            if m:
                STATE["last_rx_frame"] = m.group(1)
        elif "BUTTON DOWN:" in line:
            btns = re.findall(r"\[([A-Z0-9_/*<>#]+)\]", line.split("BUTTON DOWN:")[1])
            STATE["active_buttons"] = btns
            if btns:
                STATE["last_button"] = ", ".join(btns)
            m = re.search(r"raw=([0-9A-F]{2}(?:-[0-9A-F]{2}){5})", line)
            if m:
                STATE["last_rx_frame"] = m.group(1)
            add_log(line)
        elif "BUTTON RELEASE" in line:
            STATE["active_buttons"] = []
            m = re.search(r"raw=([0-9A-F]{2}(?:-[0-9A-F]{2}){5})", line)
            if m:
                STATE["last_rx_frame"] = m.group(1)
            add_log(line)
        elif "Slave-Read 0x81 OK:" in line:
            m = re.search(r"([0-9A-F]{2}(?:-[0-9A-F]{2}){5})", line)
            if m:
                STATE["last_tx_frame"] = m.group(1)
        elif "[ROTARY KNOB]" in line:
            m = re.search(r"Volume = (\d+)", line)
            if m:
                STATE["volume"] = int(m.group(1))
            STATE["last_rotary_dir"] = "CW (+)" if "CLOCKWISE (VOL +)" in line else "CCW (-)"
            add_log(line)
        elif "[LCD 0x70]" in line:
            m = re.search(r"Updated screen -> (.+?) \(ACKs: (\d+)/52\)", line)
            if m:
                if m.group(1) != "CUSTOM_40B":
                    STATE["screen_name"] = m.group(1)
                STATE["lcd_acks"] = int(m.group(2))
            add_log(line)
        elif "[DIMMER]" in line or "[POWER]" in line or "Ready!" in line:
            add_log(line)

def send_uart_cmd(cmd_str):
    """Write one command line to the ESP32. Returns False (and drops the port so the worker
    reconnects) if the USB serial link is gone."""
    global SER
    try:
        if SER and SER.is_open:
            SER.write((cmd_str.strip() + "\n").encode("utf-8"))
            return True
    except Exception:
        with LOCK:
            STATE["connected"] = False
        try:
            SER.close()
        except Exception:
            pass
    return False


def pick_port(preferred):
    """Use the requested port if it exists, else the first /dev/ttyUSB* or /dev/ttyACM* (the
    ESP32 re-enumerates as ttyUSB1, ttyUSB2, ... after a USB drop)."""
    import glob
    import os
    if os.path.exists(preferred):
        return preferred
    found = sorted(glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*"))
    return found[0] if found else preferred

def serial_worker(port):
    global SER
    while True:
        try:
            use = pick_port(port)
            SER = serial.Serial(use, 115200, timeout=0.1)
            with LOCK:
                STATE["connected"] = True
                add_log(f"Connected to ESP32 on {use}")
            # Send initial HALLO WORLD on connect!
            time.sleep(0.15)
            hex80, _ = encode_text_to_40bytes(STATE["custom_text"])
            send_uart_cmd(f"!LCD {hex80}")
            while True:
                raw = SER.readline()
                if raw:
                    parse_serial_line(raw.decode("utf-8", errors="replace"))
        except Exception:
            with LOCK:
                STATE["connected"] = False
            time.sleep(1.0)

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ford 6000 CD — Live Bench Faceplate Controller &amp; Text Display</title>
<style>
  :root {
    --bg: #0d1117;
    --panel: #161b22;
    --card: #1f2631;
    --line: #30363d;
    --fg: #e6edf3;
    --mut: #8b949e;
    --red-lcd: #ff2a1f;
    --red-bg: #2a0705;
    --green-led: #22c55e;
    --acc: #38bdf8;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 20px;
    background: var(--bg);
    color: var(--fg);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  .wrap { max-width: 1240px; margin: 0 auto; }
  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--line);
    padding-bottom: 12px;
    margin-bottom: 18px;
  }
  h1 { font-size: 1.4rem; margin: 0; }
  .badge {
    padding: 4px 10px;
    border-radius: 16px;
    font-size: 0.82rem;
    font-weight: 700;
  }
  .badge.ok { background: rgba(34,197,94,0.2); color: #4ade80; border: 1px solid #22c55e; }
  .badge.err { background: rgba(239,68,68,0.2); color: #f87171; border: 1px solid #ef4444; }

  /* Live Text Writer Banner */
  .text-writer-box {
    background: linear-gradient(135deg, #1b2536, #141a24);
    border: 2px solid var(--acc);
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 20px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.4);
  }
  .text-input-row {
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
    margin-top: 8px;
  }
  input.big-lcd-input {
    flex: 1;
    min-width: 240px;
    background: var(--red-bg);
    color: var(--red-lcd);
    border: 2px solid #7f1d1d;
    border-radius: 8px;
    padding: 10px 16px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 1.45rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    text-shadow: 0 0 8px rgba(255,42,31,0.7);
  }
  input.big-lcd-input:focus {
    outline: none;
    border-color: var(--red-lcd);
  }

  /* Virtual 6000 CD Oval Faceplate */
  .faceplate-shell {
    background: linear-gradient(145deg, #272c33, #191c20);
    border: 3px solid #48515e;
    border-radius: 110px;
    padding: 22px 44px;
    margin-bottom: 22px;
    box-shadow: 0 14px 36px rgba(0,0,0,0.6), inset 0 2px 6px rgba(255,255,255,0.1);
  }
  .fp-top-row {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 18px;
    margin-bottom: 14px;
  }
  .slot-bar {
    width: 340px;
    height: 12px;
    background: #090b0e;
    border-radius: 6px;
    border: 1px solid #3c4450;
  }
  .fp-main-grid {
    display: grid;
    grid-template-columns: 190px 1fr 190px;
    gap: 20px;
    align-items: center;
  }
  .fp-side-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .fp-center-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
  }
  .lcd-window {
    width: 100%;
    max-width: 520px;
    background: var(--red-bg);
    border: 3px solid #111;
    border-radius: 10px;
    padding: 12px 18px;
    color: var(--red-lcd);
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    text-shadow: 0 0 10px rgba(255, 42, 31, 0.8);
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: inset 0 0 18px rgba(0,0,0,0.85);
  }
  .lcd-main-text { font-size: 1.45rem; font-weight: 800; letter-spacing: 0.1em; white-space: pre; }
  .lcd-clock-text { font-size: 1.25rem; font-weight: 700; }

  .knob-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
    width: 100%;
  }
  .rotary-knob {
    width: 84px;
    height: 84px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #4b5563, #1f242b);
    border: 4px solid #6b7280;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.85rem;
    box-shadow: 0 6px 16px rgba(0,0,0,0.6);
    transition: transform 0.15s ease;
  }
  .fp-presets-row {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
    width: 100%;
    max-width: 540px;
    margin-top: 6px;
  }
  .fp-btn {
    background: #22272e;
    border: 1px solid #485260;
    color: #b4f8c8;
    border-radius: 8px;
    padding: 9px 6px;
    font-size: 0.78rem;
    font-weight: 700;
    text-align: center;
    text-shadow: 0 0 6px rgba(34, 197, 94, 0.55);
    transition: all 0.08s ease;
    user-select: none;
  }
  .fp-btn.active {
    background: #16a34a !important;
    color: #ffffff !important;
    border-color: #86efac !important;
    box-shadow: 0 0 18px #22c55e, inset 0 0 8px #fff;
    transform: scale(1.06);
  }

  .cols-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    margin-bottom: 18px;
  }
  @media (max-width: 900px) {
    .cols-2, .fp-main-grid { grid-template-columns: 1fr; }
    .faceplate-shell { border-radius: 24px; padding: 16px; }
  }
  .panel {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 16px;
  }
  .panel h2 { font-size: 1.05rem; margin: 0 0 12px; border-bottom: 1px solid var(--line); padding-bottom: 6px; }

  .slider-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }
  .slider-row label { width: 210px; font-size: 0.9rem; font-weight: 600; }
  .slider-row input[type="range"] { flex: 1; accent-color: var(--acc); }
  .slider-val { width: 95px; font-family: monospace; font-size: 0.88rem; text-align: right; }

  .btn-bar { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }
  button.ctrl {
    cursor: pointer;
    background: var(--card);
    border: 1px solid var(--line);
    color: var(--fg);
    padding: 8px 13px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 0.85rem;
  }
  button.ctrl:hover { border-color: var(--acc); }
  button.ctrl.primary { background: var(--acc); color: #0f172a; border-color: var(--acc); font-weight: 700; }
  button.ctrl.danger { background: #991b1b; color: #fff; border-color: #dc2626; }

  .byte-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(125px, 1fr));
    gap: 6px;
    max-height: 320px;
    overflow-y: auto;
    padding: 4px;
  }
  .byte-box {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 6px;
    font-family: monospace;
    font-size: 0.78rem;
  }
  .byte-hdr { display: flex; justify-content: space-between; margin-bottom: 4px; color: var(--mut); }
  .bit-row { display: flex; gap: 2px; }
  .bit-btn {
    flex: 1;
    text-align: center;
    padding: 3px 0;
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 3px;
    cursor: pointer;
    font-size: 0.72rem;
    color: var(--mut);
  }
  .bit-btn.on {
    background: var(--red-lcd);
    color: #fff;
    border-color: #fca5a5;
    font-weight: 700;
  }
  pre.log-box {
    background: #090c10;
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 10px;
    height: 210px;
    overflow-y: auto;
    font-size: 0.8rem;
    margin: 0;
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Ford 6000 CD — Live Bench Faceplate Controller &amp; Custom Text Writer</h1>
      <div style="color:var(--mut);font-size:0.88rem">Real-time hardware control over <code>/dev/ttyUSB0</code> · Type any 11-character text below to display it on the physical red LCD!</div>
    </div>
    <div id="connBadge" class="badge ok">ESP32 Connected</div>
  </header>

  <!-- Live Custom Text Writer -->
  <div class="text-writer-box">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap">
      <strong style="font-size:1.05rem;color:var(--acc)">Live 11-Character Red LCD Text Writer (<code>0x70 PCF8576</code> 14-Segment Starburst Display)</strong>
      <span style="font-size:0.82rem;color:var(--mut)">Updates physical red LCD live as you type!</span>
    </div>
    <div class="text-input-row">
      <input type="text" id="liveTextInput" class="big-lcd-input" maxlength="24" value="HALLO WORLD" placeholder="12 CHARS..." oninput="sendLiveText()">
      <input type="text" id="liveClockInput" class="big-lcd-input" style="max-width:155px;flex:0 0 155px;text-align:center" maxlength="5" value="15:19" placeholder="HH:MM" oninput="sendLiveText()">
      <button class="ctrl primary" style="padding:13px 16px;font-size:0.92rem" onclick="syncLocalClock()">Sync Local Time</button>
      <button class="ctrl" style="padding:13px 16px;font-size:0.92rem" onclick="toggleIconsTest()">All Icons ON/OFF</button>
    </div>
    <div class="btn-bar" style="margin-top:10px;margin-bottom:4px">
      <span style="font-size:0.82rem;color:var(--acc);font-weight:700;align-self:center;margin-right:4px">Status Icon Finder (TP / TA-D / NEWS / Round Badges):</span>
      <button class="ctrl" onclick="stepIconCandidate(-1)">◀ Prev Icon Bit</button>
      <button class="ctrl primary" onclick="stepIconCandidate(1)">Next Icon Bit ▶</button>
      <span id="iconProbeLabel" style="font-family:monospace;font-size:0.85rem;padding:6px 10px;background:var(--card);border-radius:6px;align-self:center">Icon Probe: Off</span>
    </div>
    <div class="btn-bar" style="margin-top:6px;margin-bottom:4px" id="iconBar">
      <span style="font-size:0.82rem;color:var(--acc);font-weight:700;align-self:center;margin-right:4px">Named icons (toggle):</span>
    </div>
    <div class="btn-bar" style="margin-bottom:4px">
      <span style="font-size:0.82rem;color:var(--mut);align-self:center;margin-right:4px">Punctuation sits after cells 1 (.) 3 7 8 (,) 9 10 (:) &mdash; type it right after the character:</span>
      <button class="ctrl" onclick="setQuickText('A.BC,DEFG,H,I:J:KL')">Punctuation test</button>
      <button class="ctrl" id="clkTestBtn" onclick="clockTest()">Clock digit test</button>
      <span id="clkTestLabel" style="font-family:monospace;font-size:0.85rem;align-self:center"></span>
    </div>
    <div class="btn-bar" style="margin-bottom:0">
      <span style="font-size:0.82rem;color:var(--mut);align-self:center;margin-right:4px">Quick Text &amp; Symbols:</span>
      <button class="ctrl" onclick="setQuickText('HALLO WORLD')">HALLO WORLD</button>
      <button class="ctrl" onclick="setQuickText('<ESPLAY MK4>')">&#x3C;ESPLAY MK4&#x3E;</button>
      <button class="ctrl" onclick="setQuickText('*BLUETOOTH*')">*BLUETOOTH*</button>
      <button class="ctrl" onclick="setQuickText('FORD MONDEO')">FORD MONDEO</button>
      <button class="ctrl" onclick="setQuickText('VOL --- +10')">VOL --- +10</button>
      <button class="ctrl" onclick="setQuickText('28/11/2026')">28/11/2026</button>
    </div>
  </div>

  <!-- Virtual 6000 CD Oval Faceplate -->
  <div class="faceplate-shell">
    <div class="fp-top-row">
      <div class="fp-btn" data-btn="CD/AUX" style="width:90px">CD / AUX</div>
      <div class="slot-bar"></div>
      <div class="fp-btn" data-btn="EJECT" style="width:90px">⏏ EJECT</div>
    </div>

    <div class="fp-main-grid">
      <!-- Left Button Cluster -->
      <div class="fp-side-col">
        <div class="fp-btn" data-btn="RADIO">RADIO</div>
        <div class="fp-btn" data-btn="SOUND">SOUND</div>
        <div class="fp-btn" data-btn="KEY_1">1</div>
        <div class="fp-btn" data-btn="KEY_2">2</div>
        <div class="fp-btn" data-btn="KEY_3">3</div>
        <div class="fp-btn" data-btn="KEY_4">4</div>
        <div class="fp-btn" data-btn="KEY_5">5</div>
        <div class="fp-btn" data-btn="KEY_6">6</div>
      </div>

      <!-- Center LCD & Rotary Volume Knob -->
      <div class="fp-center-col">
        <div class="lcd-window" id="lcdWindow">
          <div class="lcd-main-text" id="lcdText">HALLO WORLD</div>
          <div class="lcd-clock-text">VOL <span id="volText">10</span>/30</div>
        </div>

        <div class="knob-row">
          <div class="fp-btn" data-btn="SEEK_PREV" style="width:90px">◄ SEEK</div>
          <div class="rotary-knob" id="rotaryKnob">
            <div>VOLUME</div>
            <div id="knobDir" style="font-size:0.75rem;color:var(--acc)">10 / 30</div>
          </div>
          <div class="fp-btn" data-btn="SEEK_NEXT" style="width:90px">SEEK ►</div>
        </div>

        <div class="fp-presets-row">
          <div class="fp-btn" data-btn="KEY_7">7</div>
          <div class="fp-btn" data-btn="KEY_8">8</div>
          <div class="fp-btn" data-btn="KEY_9">9</div>
          <div class="fp-btn" data-btn="KEY_STAR">*</div>
          <div class="fp-btn" data-btn="KEY_0">0</div>
          <div class="fp-btn" data-btn="KEY_HASH"># i</div>
        </div>
      </div>

      <!-- Right Button Cluster -->
      <div class="fp-side-col">
        <div class="fp-btn" data-btn="CLOCK">CLOCK</div>
        <div class="fp-btn" data-btn="TA">TA</div>
        <div class="fp-btn" data-btn="MENU">MENU</div>
        <div class="fp-btn" data-btn="RIGHT_3">R_MID3</div>
        <div class="fp-btn" data-btn="PHONE_ANS">📞 ANS</div>
        <div class="fp-btn" data-btn="PHONE_END">📵 END</div>
        <div class="fp-btn" data-btn="RIGHT_4" style="grid-column:span 2">RIGHT 4</div>
      </div>
    </div>
  </div>

  <div class="cols-2">
    <!-- Left Panel: Illumination PWM & Screen Presets -->
    <div class="panel">
      <h2>1 · Backlight PWM Dimming &amp; Power State (<code>81-50-&lt;BtnPWM&gt;-&lt;DispPWM&gt;-&lt;State&gt;-&lt;Chk&gt;</code>)</h2>
      <div class="slider-row">
        <label>Button Backlight LEDs (<code>Byte 2: 0x00..0x1E</code>):</label>
        <input type="range" id="dispSlider" min="0" max="30" value="30" oninput="sendPwm()">
        <div class="slider-val" id="dispVal">0x1E (100%)</div>
      </div>
      <div class="slider-row">
        <label>Red LCD Display Backlight (<code>Byte 3: 0x00..0x64</code>):</label>
        <input type="range" id="btnSlider" min="0" max="100" value="100" oninput="sendPwm()">
        <div class="slider-val" id="btnVal">0x64 (100%)</div>
      </div>
      <div class="btn-bar">
        <button class="ctrl primary" onclick="setPower(0x1F)">Power State: ON (0x1F)</button>
        <button class="ctrl danger" onclick="setPower(0x13)">Power State: Standby OFF (0x13)</button>
      </div>

      <h2 style="margin-top:20px">2 · Raw Captured Car Display Frames (<code>0x70 PCF8576</code>)</h2>
      <div class="btn-bar">
        <button class="ctrl" onclick="setScreen(0)">1: AUX</button>
        <button class="ctrl" onclick="setScreen(1)">2: FM 96.3 P1</button>
        <button class="ctrl" onclick="setScreen(2)">3: FM MANUAL</button>
        <button class="ctrl" onclick="setScreen(3)">4: MUTE</button>
        <button class="ctrl" onclick="setScreen(4)">5: DATE 28/11/26</button>
        <button class="ctrl primary" onclick="setScreen(5)">LAMP TEST (All 320 ON)</button>
        <button class="ctrl" onclick="setScreen(6)">CLEAR (All OFF)</button>
      </div>

      <div style="margin-top:14px;font-size:0.86rem;color:var(--mut)">
        <div>• Last <code>IC1 → ESP32</code> Frame: <code id="rxFrame">—</code> (Heartbeats: <span id="hbCount">0</span>)</div>
        <div>• Last <code>ESP32 → IC1</code> Frame: <code id="txFrame">—</code></div>
        <div>• Last Physical Button Pressed: <strong id="lastBtn" style="color:#4ade80">None</strong></div>
      </div>
    </div>

    <!-- Right Panel: Live Serial Log -->
    <div class="panel">
      <h2>3 · Live Hardware Event Log (<code>/dev/ttyUSB0</code>)</h2>
      <pre class="log-box" id="logBox">Waiting for events...</pre>
    </div>
  </div>

  <!-- Interactive 40-Byte (320-Segment) LCD Bitmap Mapper -->
  <div class="panel">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px">
      <h2 style="margin:0;border:none">4 · Interactive 40-Byte (320-Segment) LCD RAM Mapper (<code>0x70</code>)</h2>
      <div class="btn-bar" style="margin:0">
        <button class="ctrl" onclick="stepSingleBit(-1)">◀ Prev Bit</button>
        <button class="ctrl primary" onclick="stepSingleBit(1)">Next Bit ▶</button>
        <span id="walkLabel" style="font-family:monospace;font-size:0.85rem;padding:6px 8px;background:var(--card);border-radius:6px">Bit Walker: Idle</span>
        <button class="ctrl" onclick="fillAllCustom(0x00)">Zero All 40B</button>
        <button class="ctrl" onclick="fillAllCustom(0xFF)">Fill All 40B (0xFF)</button>
      </div>
    </div>
    <div class="byte-grid" id="byteGrid"></div>
  </div>
</div>

<script>
  let customBytes = new Array(40).fill(0);
  let pwrState = 0x1F;
  let walkBitIndex = -1;
  let initializedGrid = false;
  let textTimer = null;

  let iconsOn = false;
  let iconCandIdx = -1;

  // Build ordered list of all non-character / Backplane-3 (bit 4 & bit 0) icon candidate bits
  const ICON_CANDIDATES = [];
  (function buildIconCandidates() {
    const dedicatedBytes = new Set([13, 14, 20, 27, 28, 39]);
    // 1. Known active icon bits from captures (Byte 0 bits 7,6; Byte 12 bit 5; Byte 21 bits 5,6,7; Byte 27 bits 7,6; Byte 39)
    const priority = [
      [0,7],[0,6],[0,5], [6,3],[6,2],[6,1], [12,5],[12,6],[12,7],
      [20,7],[20,6],[20,5],[20,3],[20,2],[20,1],
      [21,7],[21,6],[21,5], [27,7],[27,6],[27,5],[27,3],[27,2],[27,1],
      [28,7],[28,6],[28,5],[28,3],[28,2],[28,1],
      [39,7],[39,6],[39,5],[39,3],[39,2],[39,1],
      [13,7],[13,6],[13,5],[13,3],[13,2],[13,1],
      [14,7],[14,6],[14,5],[14,3],[14,2],[14,1]
    ];
    const seen = new Set();
    for (const [b, bit] of priority) {
      seen.add(`${b}:${bit}`);
      ICON_CANDIDATES.push([b, bit, 'Dedicated Icon Byte']);
    }
    // 2. Backplane 3 bits (bit 4 = 0x10 and bit 0 = 0x01) across all 40 bytes
    for (let b = 0; b < 40; b++) {
      for (const bit of [4, 0]) {
        const k = `${b}:${bit}`;
        if (!seen.has(k)) {
          seen.add(k);
          ICON_CANDIDATES.push([b, bit, 'Backplane 3 (0x10/0x01)']);
        }
      }
    }
  })();

  function stepIconCandidate(delta) {
    iconsOn = false;
    if (iconCandIdx < 0) iconCandIdx = 0;
    else iconCandIdx = (iconCandIdx + delta + ICON_CANDIDATES.length) % ICON_CANDIDATES.length;
    const [b, bit, desc] = ICON_CANDIDATES[iconCandIdx];
    document.getElementById('iconProbeLabel').textContent =
      `#${iconCandIdx+1}/${ICON_CANDIDATES.length}: Byte ${b} Bit ${bit} (0x${(1<<bit).toString(16).toUpperCase().padStart(2,'0')}) — ${desc}`;
    sendLiveText(b, bit);
  }

  function setQuickText(txt) {
    const inp = document.getElementById('liveTextInput');
    inp.value = txt;
    sendLiveText();
  }

  function syncLocalClock() {
    const now = new Date();
    const hh = now.getHours().toString().padStart(2, '0');
    const mm = now.getMinutes().toString().padStart(2, '0');
    document.getElementById('liveClockInput').value = `${hh}:${mm}`;
    sendLiveText();
  }

  function toggleIconsTest() {
    iconCandIdx = -1;
    iconsOn = !iconsOn;
    document.getElementById('iconProbeLabel').textContent = iconsOn ? 'All Icon Bits ON' : 'Icon Probe: Off';
    sendLiveText();
  }

  const ICON_NAMES = ['NEWS','TP','BOX_AROUND_TP','TA_L','L_TO_D','DISC1','DISC2','DISC3','DISC4','DISC5','DISC6'];
  const activeIcons = new Set();
  (function buildIconBar() {
    const bar = document.getElementById('iconBar');
    ICON_NAMES.forEach(n => {
      const b = document.createElement('button');
      b.className = 'ctrl'; b.textContent = n; b.dataset.icon = n;
      b.onclick = () => { activeIcons.has(n) ? activeIcons.delete(n) : activeIcons.add(n); b.classList.toggle('primary', activeIcons.has(n)); sendLiveText(); };
      bar.appendChild(b);
    });
    const all = document.createElement('button'); all.className = 'ctrl'; all.textContent = 'ALL';
    all.onclick = () => { ICON_NAMES.forEach(n => activeIcons.add(n)); bar.querySelectorAll('[data-icon]').forEach(x => x.classList.add('primary')); sendLiveText(); };
    const none = document.createElement('button'); none.className = 'ctrl'; none.textContent = 'NONE';
    none.onclick = () => { activeIcons.clear(); bar.querySelectorAll('[data-icon]').forEach(x => x.classList.remove('primary')); sendLiveText(); };
    bar.appendChild(all); bar.appendChild(none);
  })();

  let clockTesting = false;
  async function clockTest() {
    if (clockTesting) { clockTesting = false; return; }
    clockTesting = true;
    document.getElementById('clkTestBtn').textContent = 'Stop clock test';
    const steps = ['10:00','11:11','12:22','13:33','14:44','15:55','16:06','17:17','18:28','19:39','20:40',' 0:50'];
    for (const c of steps) {
      if (!clockTesting) break;
      document.getElementById('liveClockInput').value = c;
      document.getElementById('clkTestLabel').textContent = 'showing ' + c;
      sendLiveText();
      await new Promise(r => setTimeout(r, 1700));
    }
    clockTesting = false;
    document.getElementById('clkTestBtn').textContent = 'Clock digit test';
    document.getElementById('clkTestLabel').textContent = '';
  }

  function sendLiveText(extraByte = -1, extraBit = -1) {
    const txt = document.getElementById('liveTextInput').value || '';
    const clk = document.getElementById('liveClockInput').value || '15:19';
    clearTimeout(textTimer);
    textTimer = setTimeout(() => {
      fetch('/api/text', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ text: txt, clock: clk, icons: iconsOn, icon_names: Array.from(activeIcons) })
      }).then(r => r.json()).then(d => {
        if (d.bytes) {
          customBytes = d.bytes;
          if (extraByte >= 0 && extraBit >= 0) {
            customBytes[extraByte] |= (1 << extraBit);
            pushCustomLcd();
          }
          renderByteGrid();
        }
      });
    }, 40);
  }

  function buildByteGrid() {
    const grid = document.getElementById('byteGrid');
    grid.innerHTML = '';
    for (let b = 0; b < 40; b++) {
      const box = document.createElement('div');
      box.className = 'byte-box';
      const hdr = document.createElement('div');
      hdr.className = 'byte-hdr';
      hdr.innerHTML = `<span>B${b.toString().padStart(2,'0')}</span><strong id="bhex-${b}">00</strong>`;
      box.appendChild(hdr);

      const row = document.createElement('div');
      row.className = 'bit-row';
      for (let bit = 7; bit >= 0; bit--) {
        const btn = document.createElement('div');
        btn.className = 'bit-btn';
        btn.id = `bit-${b}-${bit}`;
        btn.textContent = bit;
        btn.onclick = () => toggleBit(b, bit);
        row.appendChild(btn);
      }
      box.appendChild(row);
      grid.appendChild(box);
    }
    initializedGrid = true;
    renderByteGrid();
  }

  function renderByteGrid() {
    if (!initializedGrid) return;
    for (let b = 0; b < 40; b++) {
      const val = customBytes[b] || 0;
      const hexEl = document.getElementById(`bhex-${b}`);
      if (hexEl) hexEl.textContent = val.toString(16).toUpperCase().padStart(2, '0');
      for (let bit = 7; bit >= 0; bit--) {
        const btn = document.getElementById(`bit-${b}-${bit}`);
        if (btn) {
          if ((val >> bit) & 1) btn.classList.add('on');
          else btn.classList.remove('on');
        }
      }
    }
  }

  function toggleBit(b, bit) {
    customBytes[b] ^= (1 << bit);
    renderByteGrid();
    pushCustomLcd();
  }

  function fillAllCustom(val) {
    walkBitIndex = -1;
    document.getElementById('walkLabel').textContent = 'Bit Walker: Idle';
    for (let i = 0; i < 40; i++) customBytes[i] = val;
    renderByteGrid();
    pushCustomLcd();
  }

  function stepSingleBit(delta) {
    if (walkBitIndex < 0) walkBitIndex = 0;
    else walkBitIndex = (walkBitIndex + delta + 320) % 320;
    for (let i = 0; i < 40; i++) customBytes[i] = 0;
    const b = Math.floor(walkBitIndex / 8);
    const bit = 7 - (walkBitIndex % 8);
    customBytes[b] = (1 << bit);
    document.getElementById('walkLabel').textContent = `Byte ${b} Bit ${bit} (mask 0x${(1<<bit).toString(16).toUpperCase().padStart(2,'0')})`;
    renderByteGrid();
    pushCustomLcd();
  }

  function pushCustomLcd() {
    const hex = customBytes.map(x => x.toString(16).toUpperCase().padStart(2, '0')).join('');
    fetch('/api/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ cmd: `!LCD ${hex}` })
    });
  }

  let pwmTimer = null;
  function sendPwm() {
    const d = parseInt(document.getElementById('dispSlider').value, 10);
    const b = parseInt(document.getElementById('btnSlider').value, 10);
    document.getElementById('dispVal').textContent = `0x${d.toString(16).toUpperCase().padStart(2,'0')} (${Math.round(d/30*100)}%)`;
    document.getElementById('btnVal').textContent = `0x${b.toString(16).toUpperCase().padStart(2,'0')} (${b}%)`;
    clearTimeout(pwmTimer);
    pwmTimer = setTimeout(() => {
      fetch('/api/cmd', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ cmd: `!PWM ${d.toString(16)} ${b.toString(16)} ${pwrState.toString(16)}` })
      });
    }, 60);
  }

  function setPower(st) {
    pwrState = st;
    sendPwm();
  }

  function setScreen(idx) {
    fetch('/api/screen', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ idx })
    }).then(r => r.json()).then(d => {
      if (d.bytes) {
        customBytes = d.bytes;
        renderByteGrid();
      }
    });
  }

  async function pollState() {
    try {
      const r = await fetch('/api/state');
      const st = await r.json();
      const badge = document.getElementById('connBadge');
      if (st.connected) {
        badge.className = 'badge ok';
        badge.textContent = `ESP32 Live (${st.port})`;
      } else {
        badge.className = 'badge err';
        badge.textContent = 'Reconnecting...';
      }
      document.getElementById('lcdText').textContent = st.screen_name;
      document.getElementById('volText').textContent = st.volume;
      document.getElementById('knobDir').textContent = `${st.volume} / 30 (${st.last_rotary_dir})`;
      document.getElementById('rxFrame').textContent = st.last_rx_frame;
      document.getElementById('txFrame').textContent = st.last_tx_frame;
      document.getElementById('hbCount').textContent = st.heartbeats;
      document.getElementById('lastBtn').textContent = st.last_button;

      const activeSet = new Set(st.active_buttons || []);
      document.querySelectorAll('.fp-btn').forEach(el => {
        const id = el.getAttribute('data-btn');
        if (activeSet.has(id)) el.classList.add('active');
        else el.classList.remove('active');
      });

      const logBox = document.getElementById('logBox');
      const newLogs = (st.logs || []).join('\n');
      if (logBox.textContent !== newLogs) {
        logBox.textContent = newLogs;
        logBox.scrollTop = logBox.scrollHeight;
      }
    } catch (e) {}
  }

  buildByteGrid();
  setInterval(pollState, 120);
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/state":
            with LOCK:
                payload = json.dumps(STATE).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(payload)
        else:
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        data = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
        if parsed.path == "/api/cmd":
            cmd = data.get("cmd", "")
            ok = send_uart_cmd(cmd) if cmd else True
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}' if ok else b'{"ok":false,"error":"serial link down"}')
        elif parsed.path == "/api/text":
            txt = str(data.get("text", ""))[:24]
            clk = str(data.get("clock", STATE.get("clock_text", "15:19")))[:5]
            icons = bool(data.get("icons", False))
            names = [n for n in data.get("icon_names", []) if n in ICON_BITS]
            hex80, b40 = encode_text_to_40bytes(txt, colon_on=True, clock_str=clk, icon_names=names)
            if icons:
                # Set Backplane 3 (0x11) icon bits and dedicated icon bytes (13, 14, 20, 27, 28, 39)
                for idx in range(40):
                    if idx not in (15, 16, 17, 18, 19):
                        b40[idx] |= 0x11
                for idx in (13, 14, 20, 27, 28, 39):
                    b40[idx] = 0xFF
                hex80 = "".join(f"{b:02X}" for b in b40)
            send_uart_cmd(f"!LCD {hex80}")
            with LOCK:
                STATE["custom_text"] = txt.upper()
                STATE["clock_text"] = clk
                STATE["screen_name"] = f"{txt.upper()} [{clk}]" if txt.strip() else f"(BLANK) [{clk}]"
                STATE["custom_lcd"] = b40
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "hex": hex80, "bytes": b40}).encode("utf-8"))
        elif parsed.path == "/api/screen":
            idx = int(data.get("idx", 0))
            send_uart_cmd(f"!SCR {idx}")
            name, b40 = PRESETS.get(idx, PRESETS[0])
            with LOCK:
                STATE["screen_name"] = name
                STATE["custom_lcd"] = list(b40)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "bytes": b40}).encode("utf-8"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="/dev/ttyUSB0")
    ap.add_argument("--http-port", type=int, default=8766)
    args = ap.parse_args()
    STATE["port"] = args.port

    t = threading.Thread(target=serial_worker, args=(args.port,), daemon=True)
    t.start()

    srv = ThreadingHTTPServer(("127.0.0.1", args.http_port), Handler)
    print(f"Faceplate Live Dashboard listening on http://127.0.0.1:{args.http_port} (ESP32 port {args.port})")
    srv.serve_forever()

if __name__ == "__main__":
    main()
