#!/usr/bin/env python3
"""
Decode Run C (J1-9 SDA only, since we have the exact clock timing from Run B!)
and Run A (J1-11/12 Display Bus I2C frames).
"""
import json

SESSION_PATH = "/home/apollo/projects/ESP32-hijack/probe/sampler/tools/live_session.json"

def load_samples(filepath):
    with open(filepath, "rb") as f:
        raw = f.read()
    s = [raw[i] | (raw[i + 1] << 8) for i in range(0, len(raw) - 1, 2)]
    ch0 = [(x >> 0) & 1 for x in s]  # GPIO 34 Purple
    ch1 = [(x >> 1) & 1 for x in s]  # GPIO 35 Yellow
    ch5 = [(x >> 5) & 1 for x in s]  # GPIO 25 Orange
    return ch0, ch1, ch5

def main():
    with open(SESSION_PATH) as f:
        st = json.load(f)

    # First, get the exact clock sample indices (midpoints of the 55 SCL HIGH pulses)
    # from the clean Run B captures (#48 CD_AUX for 0x80 write, and #49 RADIO for 0x81 read)!
    _, scl_80, _ = load_samples([c for c in st["captures"] if c["id"] == 48][0]["filepath"])
    _, scl_81, _ = load_samples([c for c in st["captures"] if c["id"] == 49][0]["filepath"])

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

    p80 = get_scl_pulses(scl_80)
    p81 = get_scl_pulses(scl_81)
    print(f"Template 0x80 has {len(p80)} SCL pulses; Template 0x81 has {len(p81)} SCL pulses.")

    print("\n=== RUN C DECODING (Yellow GPIO 35 = J1-9 SDA, using Run B clock templates) ===")
    for cap in st["captures"]:
        if cap["run_code"] != "RunC" or cap["control_id"] == "IDLE_BASELINE":
            continue
        ch0, sda, irq = load_samples(cap["filepath"])
        # Sample sda at p80 midpoints and p81 midpoints
        bits80 = "".join(str(sda[m]) for (_, _, m) in p80[:54])
        bits81 = "".join(str(sda[m]) for (_, _, m) in p81[:54])
        # Decode 9-bit I2C words
        def to_i2c(bits):
            out = []
            for k in range(0, 54, 9):
                b = bits[k:k+9]
                val = int(b[:8], 2)
                ack = "A" if b[8] == "0" else "N"
                out.append(f"{val:02X}{ack}")
            return "-".join(out)
        w80 = to_i2c(bits80)
        w81 = to_i2c(bits81)
        irq_edges = [(t, irq[t]) for t in range(1, len(irq)) if irq[t] != irq[t - 1]]
        # Pick whichever template has valid ACKs and checksum!
        best = w80 if "N" not in w80[:15] else w81
        print(f"#{cap['id']:03d} {cap['control_id']:12s} | {best:28s} (80:{w80} | 81:{w81}) | IRQ:{irq_edges}")

    print("\n=== RUN A DISPLAY BUS DECODING (Purple=J1-11 SDA, Yellow=J1-12 SCL) ===")
    unique_a_frames = {}
    for cap in st["captures"]:
        if cap["run_code"] != "RunA" or cap["control_id"] == "IDLE_BASELINE" or not cap["status"].startswith("OK"):
            continue
        sda, scl, irq = load_samples(cap["filepath"])
        pulses = get_scl_pulses(scl)
        bits = "".join(str(sda[m]) for (_, _, m) in pulses)
        # Check if there are gaps between pulses (multiple frames in one capture)
        frames = []
        cur_f = []
        for idx, (tr, tf, m) in enumerate(pulses):
            if idx > 0 and (tr - pulses[idx - 1][1]) > 50:
                frames.append("".join(cur_f))
                cur_f = []
            cur_f.append(str(sda[m]))
        if cur_f:
            frames.append("".join(cur_f))
        f_summary = []
        for fbits in frames:
            # Try 9-bit I2C decoding on the 469-bit frame! (Wait: 469 = 52 * 9 + 1!)
            i2c_bytes = []
            for k in range(0, len(fbits) - 8, 9):
                chunk = fbits[k:k+9]
                val = int(chunk[:8], 2)
                ack = "A" if chunk[8] == "0" else "N"
                i2c_bytes.append(f"{val:02X}{ack}")
            rem = fbits[(len(fbits)//9)*9:]
            hdr = "-".join(i2c_bytes[:10]) + f" ... ({len(fbits)}b, rem={rem})"
            f_summary.append(hdr)
            if len(fbits) == 469:
                full_hex = "-".join(i2c_bytes)
                unique_a_frames.setdefault(full_hex, []).append(f"#{cap['id']}_{cap['control_id']}")
        print(f"#{cap['id']:02d} {cap['control_id']:12s} | {len(frames)} frame(s): {f_summary[0] if f_summary else ''}")

    print(f"\n=== UNIQUE 469-BIT (52-BYTE I2C) DISPLAY FRAMES IN RUN A ({len(unique_a_frames)} unique) ===")
    for idx, (fhex, caps_list) in enumerate(unique_a_frames.items(), 1):
        print(f"\nFrame #{idx} (seen in {', '.join(caps_list)}):")
        print(f"  {fhex}")

if __name__ == "__main__":
    main()
