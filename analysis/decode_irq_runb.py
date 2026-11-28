#!/usr/bin/env python3
"""
Decode all Run B (especially the new IRQ-triggered captures #118+) and Run C captures!
"""
import json

SESSION_PATH = "/home/apollo/projects/ESP32-hijack/probe/sampler/tools/live_session.json"

def load_samples(filepath):
    with open(filepath, "rb") as f:
        raw = f.read()
    s = [raw[i] | (raw[i + 1] << 8) for i in range(0, len(raw) - 1, 2)]
    ch0 = [(x >> 0) & 1 for x in s]  # GPIO 34 Purple (J1-9 SDA in Run B)
    ch1 = [(x >> 1) & 1 for x in s]  # GPIO 35 Yellow (J1-10 SCL in Run B)
    ch5 = [(x >> 5) & 1 for x in s]  # GPIO 25 Orange (J1-13 IRQ)
    return ch0, ch1, ch5

def decode_i2c_transactions(sda, scl, irq):
    """
    Find all I2C transactions in (sda, scl) by detecting START/STOP or clock bursts,
    and decode each 9-bit byte (8 bits MSB-first + 1 ACK bit) sampled at the midpoint of each SCL HIGH pulse.
    """
    n = len(scl)
    txs = []
    cur_bits = []
    cur_start = None
    i = 1
    while i < n:
        if scl[i] == 1 and scl[i - 1] == 1 and sda[i] != sda[i - 1]:
            if cur_bits:
                txs.append((cur_start, "".join(cur_bits)))
                cur_bits = []
            if sda[i] == 0:
                cur_start = i
        if scl[i - 1] == 0 and scl[i] == 1:
            t_rise = i
            j = i + 1
            inner_cond = None
            while j < n and scl[j] == 1:
                if sda[j] != sda[j - 1]:
                    inner_cond = (j, "START" if sda[j] == 0 else "STOP")
                j += 1
            t_fall = j
            if inner_cond is None:
                if cur_start is None:
                    cur_start = t_rise
                mid = (t_rise + t_fall) // 2
                cur_bits.append(str(sda[mid]))
            else:
                if cur_bits:
                    txs.append((cur_start, "".join(cur_bits)))
                    cur_bits = []
                if inner_cond[1] == "START":
                    cur_start = inner_cond[0]
                else:
                    cur_start = None
            i = j
        else:
            i += 1
    if cur_bits:
        txs.append((cur_start, "".join(cur_bits)))

    formatted = []
    for t0, bstr in txs:
        if len(bstr) < 9:
            continue
        words = []
        for k in range(0, len(bstr) - 8, 9):
            chunk = bstr[k:k+9]
            val = int(chunk[:8], 2)
            ack = "A" if chunk[8] == "0" else "N"
            words.append(f"{val:02X}{ack}")
        rem = len(bstr) % 9
        rem_s = f"+{bstr[-rem:]}" if rem else ""
        formatted.append(f"@{t0}us:{'-'.join(words)}{rem_s}")
    return formatted

def main():
    with open(SESSION_PATH) as f:
        st = json.load(f)

    print(f"Total captures in live_session.json: {len(st['captures'])}")
    print("\n=== NEW IRQ-TRIGGERED RUN B CAPTURES (#118+) ===")
    for cap in st["captures"]:
        if cap["id"] < 153:
            continue
        if not cap["status"].startswith("OK"):
            print(f"#{cap['id']:03d} {cap['control_id']:12s} | {cap['status']}")
            continue
        sda, scl, irq = load_samples(cap["filepath"])
        txs = decode_i2c_transactions(sda, scl, irq)
        irq_edges = [(t, irq[t]) for t in range(1, len(irq)) if irq[t] != irq[t - 1]]
        print(f"#{cap['id']:03d} {cap['control_id']:12s} (clk={cap['clk']} trg={cap['trg']}) | {' | '.join(txs)} | IRQ:{irq_edges[:4]}")

if __name__ == "__main__":
    main()
