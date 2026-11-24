#!/usr/bin/env python3
"""Check a desk soak run: compare frames.log against the desk-sender's deterministic stream.

Usage: canpy tools/soakcheck.py <capture-folder> [sender.log]
Frame k is defined by frame_for(k), identical to probe/desk-sender/main/main.c.
"""
import pathlib
import re
import sys

SEED = 0x5EED1234
M = 0xFFFFFFFF


def hash32(x):
    x &= M
    x ^= x >> 16
    x = (x * 0x7FEB352D) & M
    x ^= x >> 15
    x = (x * 0x846CA68B) & M
    x ^= x >> 16
    return x


def frame_for(k):
    h0, h1, h2, h3 = (hash32(((k * 4 + i) & M) ^ SEED) for i in range(4))
    ext = (h0 & 3) == 0
    rtr = ((h0 >> 2) & 31) == 0
    dlc = (h0 >> 8) % 9
    cid = (h1 & 0x1FFFFFFF) if ext else ((h1 >> 3) % 0x700)
    data = (h2.to_bytes(4, "little") + h3.to_bytes(4, "little"))[:dlc]
    return (cid, ext, rtr, dlc, b"" if rtr else data)


def parse(line):
    m = re.match(r"\(([\d.]+)\) \S+ ([0-9A-F]+)#(R(\d)|[0-9A-F]*)$", line.strip())
    if not m:
        return None
    ts, cid, payload = float(m[1]), m[2], m[3]
    ext = len(cid) == 8
    if payload.startswith("R"):
        return ts, (int(cid, 16), ext, True, int(m[4]), b"")
    data = bytes.fromhex(payload)
    return ts, (int(cid, 16), ext, False, len(data), data)


def main():
    cap = pathlib.Path(sys.argv[1])
    rx = [p for p in map(parse, (cap / "frames.log").read_text().splitlines()) if p]
    print(f"received frames: {len(rx)}")
    if not rx:
        return
    # Find the starting k from the first three frames.
    k = next(k for k in range(2_000_000) if all(frame_for(k + i) == rx[i][1] for i in range(3)))
    k0 = k
    lost = corrupt = 0
    gaps = []
    for ts, fr in rx:
        if fr == frame_for(k):
            k += 1
            continue
        ahead = next((j for j in range(1, 5000) if frame_for(k + j) == fr), None)
        if ahead is None:
            corrupt += 1
            if corrupt <= 5:
                print(f"  unmatched frame at {ts:.3f}: {fr} (expected k={k}: {frame_for(k)})")
            continue
        lost += ahead
        gaps.append((ts, k, ahead))
        k += ahead + 1
    span = rx[-1][0] - rx[0][0]
    print(f"k range: {k0}..{k - 1}  ({k - k0} expected, span {span:.0f} s, avg {len(rx) / span:.0f} frames/s)")
    print(f"lost: {lost}  corrupt/unmatched: {corrupt}  gap events: {len(gaps)}")
    for g in gaps[:10]:
        print(f"  gap at {g[0]:.3f}: k={g[1]} missing {g[2]}")
    kinds = {
        "std": sum(1 for _, f in rx if not f[1]),
        "ext": sum(1 for _, f in rx if f[1]),
        "rtr": sum(1 for _, f in rx if f[2]),
        "dlc0": sum(1 for _, f in rx if f[3] == 0),
        "dlc8": sum(1 for _, f in rx if f[3] == 8),
    }
    print("mix:", kinds, "distinct ids:", len({(f[0], f[1]) for _, f in rx}))
    # Peak per-second rate
    from collections import Counter
    per_s = Counter(int(ts) for ts, _ in rx)
    print(f"peak rate: {max(per_s.values())} frames/s")
    st = (cap / "status.log").read_text().splitlines()
    last = [l for l in st if "frames=" in l]
    if last:
        print("sniffer last status:", last[-1].split(" ", 1)[1])
    bad = [l for l in last if not re.search(r"drop=0 overrun=0 rx_err=0 bus_err=0 state=RUNNING", l)]
    print(f"sniffer status lines with any error/drop: {len(bad)} of {len(last)}")
    for l in bad[:5]:
        print("  ", l)
    if len(sys.argv) > 2:
        sl = [l for l in pathlib.Path(sys.argv[2]).read_text().splitlines() if "sent_k=" in l]
        if sl:
            print("sender last status:", sl[-1])
            badtx = [l for l in sl if not re.search(r"tx_failed=0 tec=0 bus_err=0 arb_lost=0 state=RUNNING", l)]
            print(f"sender status lines with any error: {len(badtx)} of {len(sl)}")


if __name__ == "__main__":
    main()
