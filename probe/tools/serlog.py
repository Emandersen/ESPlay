#!/usr/bin/env python3
"""Log a serial port to a file with host timestamps (used for the desk-sender during soak tests).
Usage: canpy tools/serlog.py /dev/ttyUSBx out.log [seconds] [baud]"""
import sys, time, serial
port, path = sys.argv[1], sys.argv[2]
dur = float(sys.argv[3]) if len(sys.argv) > 3 else 0
s = serial.Serial(port, int(sys.argv[4]) if len(sys.argv) > 4 else 115200, timeout=0.2)
end = time.time() + dur if dur else None
buf = b""
with open(path, "w") as f:
    while end is None or time.time() < end:
        buf += s.read(4096)
        *lines, buf = buf.split(b"\n")
        for l in lines:
            f.write(f"{time.time():.3f} {l.decode(errors='replace').rstrip()}\n")
        f.flush()
