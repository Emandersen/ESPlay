#!/usr/bin/env python3
import serial
import time
import sys

port = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0

s = serial.Serial(port, 115200, timeout=0.1)
# Send 's' and 'a' to check pin status and trigger lamp test
time.sleep(0.2)
s.write(b"s1a")
t0 = time.time()
while time.time() - t0 < dur:
    line = s.readline()
    if line:
        sys.stdout.write(line.decode("utf-8", errors="replace"))
        sys.stdout.flush()
s.close()
