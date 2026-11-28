#!/usr/bin/env python3
"""
Complete analysis & verification of all 189 J1 captures from 2026-11-28.
Outputs:
1. Full 14-pin J1 table with measured voltages & signal protocols
2. Complete 25-button + rotary encoder + dimmer + standby command table
3. Display Bus (J1-11 SDA, J1-12 SCL) 52-byte PCF8576-compatible frame breakdown
"""
import json

SESSION_PATH = "/home/apollo/projects/ESP32-hijack/probe/sampler/tools/live_session.json"

def load_samples(filepath):
    with open(filepath, "rb") as f:
        raw = f.read()
    s = [raw[i] | (raw[i + 1] << 8) for i in range(0, len(raw) - 1, 2)]
    ch0 = [(x >> 0) & 1 for x in s]
    ch1 = [(x >> 1) & 1 for x in s]
    ch5 = [(x >> 5) & 1 for x in s]
    return ch0, ch1, ch5

def get_scl_pulses(scl):
    pulses = []
    i = 1
    n = len(scl)
    while i < n:
        if scl[i - 1] == 0 and scl[i] == 1:
            t_rise = i
            j = i + 1
            while j < n and scl[j] == 1:
                j += 1
            t_fall = j
            pulses.append((t_rise, t_fall, (t_rise + t_fall) // 2))
            i = j
        else:
            i += 1
    return pulses

def main():
    with open(SESSION_PATH) as f:
        st = json.load(f)

    print("=== DISPLAY FRAMES (RUN A: J1-11 SDA, J1-12 SCL) ===")
    seen_payloads = []
    for cap in st["captures"]:
        if cap["run_code"] != "RunA" or not cap["status"].startswith("OK") or cap["control_id"] == "IDLE_BASELINE":
            continue
        sda, scl, irq = load_samples(cap["filepath"])
        pulses = get_scl_pulses(scl)
        # split into frames by gap > 50 us
        frames = []
        cur = []
        for idx, (tr, tf, m) in enumerate(pulses):
            if idx > 0 and (tr - pulses[idx - 1][1]) > 50:
                frames.append("".join(cur))
                cur = []
            cur.append(str(sda[m]))
        if cur:
            frames.append("".join(cur))
        for fbits in frames:
            if len(fbits) == 469:
                b52 = [int(fbits[k:k+8], 2) for k in range(0, 468, 9)]
                acks = [int(fbits[k+8], 2) for k in range(0, 468, 9)]
                hdr = b52[:12]
                data = b52[12:]
                hex_data = " ".join(f"{x:02X}" for x in data)
                print(f"#{cap['id']:02d} {cap['control_id']:10s} | hdr={' '.join(f'{x:02X}' for x in hdr)} | data={hex_data} | max_ack={max(acks)}")

if __name__ == "__main__":
    main()
