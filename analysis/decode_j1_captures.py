#!/usr/bin/env python3
"""
Deep protocol decoder for Ford 6000CD (Visteon BS7T-18C815-AF) Faceplate J1 bus.
Analyzes Run A (J1-11/12 Display Bus), Run B (J1-9/10 IC1 Key/Dial Bus), and Run C (J1-4/9).
"""
import json
import os

SESSION_PATH = "/home/apollo/projects/ESP32-hijack/probe/sampler/tools/live_session.json"

def load_samples(filepath):
    with open(filepath, "rb") as f:
        raw = f.read()
    s = [raw[i] | (raw[i + 1] << 8) for i in range(0, len(raw) - 1, 2)]
    ch0 = [(x >> 0) & 1 for x in s]  # GPIO 34 Purple
    ch1 = [(x >> 1) & 1 for x in s]  # GPIO 35 Yellow
    ch5 = [(x >> 5) & 1 for x in s]  # GPIO 25 Orange
    return ch0, ch1, ch5

def analyze_i2c_or_sync(sda, scl, irq=None):
    """
    Decode a 2-wire synchronous bus (SDA=ch0, SCL=ch1) looking for:
    - I2C START (SDA falls while SCL is HIGH) and STOP (SDA rises while SCL is HIGH)
    - Clock pulses (SCL falling->rising->falling), sampling SDA at midpoint of SCL HIGH
      and also checking if SDA changes while SCL is HIGH or LOW.
    """
    n = len(scl)
    events = []
    # Find SCL high intervals and low intervals
    i = 1
    while i < n:
        # Check SDA edge while SCL == 1
        if scl[i] == 1 and scl[i - 1] == 1 and sda[i] != sda[i - 1]:
            if sda[i] == 0:
                events.append(("START", i))
            else:
                events.append(("STOP", i))
        # Check SCL rising edge
        if scl[i - 1] == 0 and scl[i] == 1:
            t_rise = i
            # find when SCL falls again
            j = i + 1
            while j < n and scl[j] == 1:
                if sda[j] != sda[j - 1]:
                    events.append(("START" if sda[j] == 0 else "STOP", j))
                j += 1
            t_fall = j
            mid = (t_rise + t_fall) // 2
            events.append(("BIT", t_rise, t_fall - t_rise, sda[mid], sda[t_rise], sda[min(n - 1, t_fall)]))
            i = j
        else:
            i += 1
    return events

def main():
    with open(SESSION_PATH) as f:
        st = json.load(f)

    print("=================================================================")
    print("PART 1: RUN B (J1-9 SDA / J1-10 SCL / J1-13 IRQ) DETAILED TIMING")
    print("=================================================================")
    # Let's inspect #48 CD_AUX and #49 RADIO in detail first
    for target_id in (48, 49, 50, 51, 52):
        cap = [c for c in st["captures"] if c["id"] == target_id][0]
        sda, scl, irq = load_samples(cap["filepath"])
        print(f"\n--- Capture #{cap['id']} {cap['control_id']} ---")
        # Print all edges on sda, scl, irq for the first 3000 us
        for t in range(1, min(4500, len(scl))):
            if sda[t] != sda[t-1] or scl[t] != scl[t-1] or irq[t] != irq[t-1]:
                ds = f"SDA:{sda[t-1]}->{sda[t]}" if sda[t] != sda[t-1] else "        "
                dc = f"SCL:{scl[t-1]}->{scl[t]}" if scl[t] != scl[t-1] else "        "
                di = f"IRQ:{irq[t-1]}->{irq[t]}" if irq[t] != irq[t-1] else ""
                print(f"  t={t:5d} us | {ds} | {dc} | (now SDA={sda[t]} SCL={scl[t]} IRQ={irq[t]}) {di}")

    print("\n=================================================================")
    print("PART 2: ALL RUN B CAPTURES — I2C / BYTE DECODING")
    print("=================================================================")
    for cap in st["captures"]:
        if cap["run_code"] != "RunB" or cap["control_id"] == "IDLE_BASELINE":
            continue
        sda, scl, irq = load_samples(cap["filepath"])
        evs = analyze_i2c_or_sync(sda, scl, irq)
        # Format bitstream and START/STOP tokens
        tokens = []
        cur_bits = []
        for e in evs:
            if e[0] in ("START", "STOP"):
                if cur_bits:
                    tokens.append("".join(str(b) for b in cur_bits))
                    cur_bits = []
                tokens.append(e[0][0]) # 'S' or 'P'
            elif e[0] == "BIT":
                cur_bits.append(e[3])
        if cur_bits:
            tokens.append("".join(str(b) for b in cur_bits))

        # Also convert any 9-bit (8 data + 1 ACK) chunks into hex!
        hex_chunks = []
        for tok in tokens:
            if tok in ("S", "P"):
                hex_chunks.append(tok)
            else:
                # group by 9 bits (I2C byte + ACK) or 8 bits
                b9 = []
                for k in range(0, len(tok), 9):
                    chunk = tok[k:k+9]
                    if len(chunk) == 9:
                        val = int(chunk[:8], 2)
                        ack = "A" if chunk[8] == "0" else "N"
                        b9.append(f"{val:02X}{ack}")
                    else:
                        b9.append(chunk)
                hex_chunks.append("-".join(b9))
        irq_edges = [(t, irq[t]) for t in range(1, len(irq)) if irq[t] != irq[t-1]]
        print(f"#{cap['id']:02d} {cap['control_id']:12s} | I2C-9bit: {' '.join(hex_chunks):45s} | raw: {' '.join(tokens)} | IRQ:{irq_edges}")

if __name__ == "__main__":
    main()
