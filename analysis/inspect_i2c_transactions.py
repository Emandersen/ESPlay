#!/usr/bin/env python3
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

def main():
    with open(SESSION_PATH) as f:
        st = json.load(f)

    for cid in (47, 48, 49, 59, 61, 62, 63, 66, 77, 78):
        cap = [c for c in st["captures"] if c["id"] == cid][0]
        sda, scl, irq = load_samples(cap["filepath"])
        ctl = cap["control_id"]
        print(f"\n=== #{cid} {ctl} (initial SDA={sda[0]} SCL={scl[0]} IRQ={irq[0]}) ===")
        # Build stream of events: START, STOP, IRQ, and BIT (on SCL high interval without START/STOP)
        i = 1
        n = len(scl)
        bits = []
        while i < n:
            if irq[i] != irq[i - 1]:
                if bits:
                    print(f"  BITS ({len(bits)}): {''.join(bits)}")
                    bits = []
                print(f"  t={i:5d} us: IRQ {irq[i-1]}->{irq[i]}")
            if scl[i] == 1 and scl[i - 1] == 1 and sda[i] != sda[i - 1]:
                if bits:
                    print(f"  BITS ({len(bits)}): {''.join(bits)}")
                    bits = []
                cond = "START" if sda[i] == 0 else "STOP"
                print(f"  t={i:5d} us: {cond}")
            if scl[i - 1] == 0 and scl[i] == 1:
                t_rise = i
                j = i + 1
                inner_conds = []
                while j < n and scl[j] == 1:
                    if irq[j] != irq[j - 1]:
                        inner_conds.append((j, f"IRQ {irq[j-1]}->{irq[j]}"))
                    if sda[j] != sda[j - 1]:
                        inner_conds.append((j, "START" if sda[j] == 0 else "STOP"))
                    j += 1
                t_fall = j
                if not inner_conds:
                    mid = (t_rise + t_fall) // 2
                    bits.append(str(sda[mid]))
                else:
                    if bits:
                        # format 9-bit I2C bytes
                        b9 = [f"{int( ''.join(bits[k:k+8]), 2 ):02X}{'A' if bits[k+8]=='0' else 'N'}" for k in range(0, len(bits)-8, 9)]
                        print(f"  BITS ({len(bits)}): {'-'.join(b9)} (raw={''.join(bits)})")
                        bits = []
                    for tj, cname in inner_conds:
                        print(f"  t={tj:5d} us: {cname} (inside SCL high {t_rise}..{t_fall})")
                i = j
            else:
                i += 1
        if bits:
            b9 = [f"{int( ''.join(bits[k:k+8]), 2 ):02X}{'A' if bits[k+8]=='0' else 'N'}" for k in range(0, len(bits)-8, 9)]
            print(f"  BITS ({len(bits)}): {'-'.join(b9)} (raw={''.join(bits)})")

if __name__ == "__main__":
    main()
