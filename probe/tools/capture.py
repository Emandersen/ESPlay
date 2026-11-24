#!/usr/bin/env python3
"""Record CAN frames from the ESP32-hijack sniffer (SLCAN, listen-only) into a capture folder.

Usage (inside `nix develop` in probe/):
    canpy tools/capture.py --port /dev/ttyUSB1 --label 1D_idle [--duration 60] [--expect-mac c8:f0:9e:30:5b:00]

Writes <root>/captures/YYYYMMDD_HHMM_<label>/:
    frames.log  candump log format: "(epoch.usec) slcan0 ID#DATA" (works with canplayer, cantools,
                python-can, SavvyCAN import)
    marks.log   one line per marker: "(epoch.usec) <key> device_t_us=<n>"
    status.log  the sniffer's once-a-second status lines, with host time
    meta.md     template from docs/logs/can-capture-log.md, partly filled in

Markers: while recording, every key you press is sent to the sniffer and logged with device time
(press 1 = "volume up", etc.; write down what each key meant in meta.md). Ctrl-C stops.
Captures are immutable once written: never edit frames.log.

The sniffer is listen-only in firmware and hardware; this script only sends the SLCAN setup
commands C, S4 (125 kbit/s), Z1 (timestamps), L (listen-only open) and M<key> (marker).
"""
import argparse
import datetime as dt
import os
import pathlib
import select
import sys
import termios
import time
import tty

import serial

ROOT = pathlib.Path(__file__).resolve().parents[2]


BAUD = 460800  # must match SERIAL_BAUD in probe/sniffer/main/main.c
HEXCHARS = set("0123456789ABCDEF")


def open_port(port):
    # DTR/RTS released; note the OS still pulses them on open, which resets most devkits.
    s = serial.Serial()
    s.port = port
    s.baudrate = BAUD
    s.timeout = 0.05
    s.dtr = False
    s.rts = False
    s.open()
    return s


def _parse_strict(line):
    """Exact-length SLCAN frame with Z1 timestamp, or None."""
    if len(line) < 9 or line[0] not in "tTrR" or not HEXCHARS.issuperset(line[1:]):
        return None
    ext = line[0] in "TR"
    rtr = line[0] in "rR"
    n = 8 if ext else 3
    dlc = int(line[1 + n], 16)
    if dlc > 8 or (ext and int(line[1 : 1 + n], 16) > 0x1FFFFFFF) or (not ext and int(line[1 : 1 + n], 16) > 0x7FF):
        return None
    p = 2 + n + (0 if rtr else 2 * dlc)
    if len(line) != p + 4:
        return None
    data = b"" if rtr else bytes.fromhex(line[2 + n : p])
    return int(line[1 : 1 + n], 16), ext, rtr, dlc, data, int(line[p:], 16)


def parse_slcan(line):
    """'t1238DEADBEEF00112233abcd' -> ((id, ext, rtr, dlc, data_bytes, ms), recovered) or (None, False).

    The serial link from the ESP32 occasionally inserts one stray byte in front of a line
    (desk tests 2026-11-24: about 1 line in 10,000-25,000). Such a line is recovered by dropping
    that byte, but only if the rest is an exact-length valid frame; anything else is rejected.
    """
    fr = _parse_strict(line)
    if fr:
        return fr, False
    if len(line) > 1 and line[0] in HEXCHARS:
        fr = _parse_strict(line[1:])
        if fr:
            return fr, True
    return None, False


def candump_line(ts, can_id, ext, rtr, dlc, data, iface="slcan0"):
    cid = f"{can_id:08X}" if ext else f"{can_id:03X}"
    payload = f"R{dlc}" if rtr else data.hex().upper()
    return f"({ts:.6f}) {iface} {cid}#{payload}\n"


class Clock:
    """Maps the sniffer's 16-bit ms timestamps (uptime % 60000) to host epoch time."""

    def __init__(self, host_ref, dev_ref_ms):
        self.host_ref = host_ref
        self.dev_ref_ms = dev_ref_ms

    def epoch(self, ms, host_now):
        est = self.dev_ref_ms + (host_now - self.host_ref) * 1000.0  # device uptime estimate
        n = round((est - ms) / 60000.0)
        dev_ms = ms + 60000 * n
        return self.host_ref + (dev_ms - self.dev_ref_ms) / 1000.0


def command(s, cmd, wait=0.3):
    s.write(cmd.encode() + b"\r")
    s.flush()
    end = time.time() + wait
    buf = b""
    while time.time() < end:
        buf += s.read(4096)
    return buf.decode(errors="replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--duration", type=float, default=0, help="seconds; 0 = until Ctrl-C")
    ap.add_argument("--expect-mac", help="refuse to record unless the sniffer banner shows this MAC")
    ap.add_argument("--out-root", default=str(ROOT / "captures"), help="default: <project>/captures")
    a = ap.parse_args()

    s = open_port(a.port)
    command(s, "C")
    if "\a" in command(s, "S4"):
        sys.exit("sniffer refused S4 (125 kbit/s)")
    command(s, "Z1")
    reply = command(s, "L", wait=0.5)
    banner = next((l for l in reply.split("\r") if "SNIFFER" in l), None)
    if not banner or "LISTEN-ONLY" not in banner:
        sys.exit(f"{a.port}: no listen-only sniffer banner (is this the probe board?). Got: {reply!r}")
    if a.expect_mac and a.expect_mac.lower() not in banner.lower():
        sys.exit(f"wrong board: {banner}")

    start = dt.datetime.now()
    out = pathlib.Path(a.out_root) / f"{start:%Y%m%d_%H%M}_{a.label}"
    out.mkdir(parents=True, exist_ok=False)
    frames_f = open(out / "frames.log", "w")
    marks_f = open(out / "marks.log", "w")
    status_f = open(out / "status.log", "w")
    status_f.write(f"{time.time():.6f} {banner.strip()}\n")

    # Sync clocks with a marker: device uptime (us) at about this host time.
    clock = None
    s.write(b"M@\r")
    t_sync = time.time()

    tty_in = sys.stdin.isatty()
    old = termios.tcgetattr(sys.stdin) if tty_in else None
    if tty_in:
        tty.setcbreak(sys.stdin.fileno())
    print(f"recording to {out}  (keys = markers, Ctrl-C = stop)", file=sys.stderr)

    nframes = nbad = nrecovered = 0
    last_status = ""
    buf = b""
    pending = []  # frames seen before the clock sync line
    t_end = time.time() + a.duration if a.duration else None
    stdin_open = True
    try:
        while t_end is None or time.time() < t_end:
            if stdin_open:
                r, _, _ = select.select([sys.stdin], [], [], 0)
                if r:
                    ch = os.read(sys.stdin.fileno(), 1).decode(errors="replace")
                    if not ch:
                        stdin_open = False
                    elif ch.isprintable() and ch != " ":
                        s.write(f"M{ch}\r".encode())
            buf += s.read(8192)
            *lines, buf = buf.split(b"\r")
            now = time.time()
            for raw in lines:
                line = raw.decode(errors="replace").strip("\n\a")
                if len(line) > 1 and line[0] in HEXCHARS and line[1] == "#":
                    line = line[1:]  # stray byte in front of a status/marker line
                if line.startswith("# MARK"):
                    parts = line.split()
                    key, t_us = parts[2], int(parts[3].split("=")[1])
                    if key == "@" and clock is None:
                        clock = Clock((t_sync + now) / 2, t_us / 1000.0)
                        for p in pending:
                            frames_f.write(candump_line(clock.epoch(p[5], p[6]), *p[:5]))
                        pending.clear()
                        continue
                    host_ts = clock.host_ref + (t_us / 1000.0 - clock.dev_ref_ms) / 1000.0 if clock else now
                    marks_f.write(f"({host_ts:.6f}) {key} device_t_us={t_us}\n")
                    marks_f.flush()
                    print(f"\rMARK {key} at {dt.datetime.fromtimestamp(host_ts):%H:%M:%S.%f}"[:-3], file=sys.stderr)
                elif line.startswith("#"):
                    status_f.write(f"{now:.6f} {line}\n")
                    last_status = line
                elif line in ("", "\a"):
                    continue
                else:
                    fr, recovered = parse_slcan(line)
                    if fr is None:
                        nbad += 1
                        status_f.write(f"{now:.6f} BAD {line!r}\n")
                        continue
                    if recovered:
                        nrecovered += 1
                        status_f.write(f"{now:.6f} RECOVERED {line!r}\n")
                    nframes += 1
                    if clock is None:
                        pending.append((*fr[:5], fr[5], now))
                    else:
                        frames_f.write(candump_line(clock.epoch(fr[5], now), *fr[:5]))
    except KeyboardInterrupt:
        pass
    finally:
        if tty_in:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
        command(s, "C", wait=0.1)
        for f in (frames_f, marks_f, status_f):
            f.close()

    dur = time.time() - start.timestamp()
    (out / "meta.md").write_text(
        f"""# Capture: {a.label}
- Date/time: {start:%Y-%m-%d %H:%M:%S}
- Step: 1D / 1E (scenario #)
- Bus: MM-CAN (the radio's bus), 125 kbps, tapped at A9/A10 via <Dupont / Y-harness> or OBD 1/8
- Firmware: {banner.strip().lstrip('# ')}
- TXD tied to 3V3: yes / no; Rs tied to 3V3: yes / no / not broken out
- Ignition state:
- Stock radio: plugged in / unplugged
- Engine: off / running
- Port / board MAC: {a.port}
- Duration: {dur:.0f} s
- Frames: {nframes} (recovered after a stray serial byte: {nrecovered}; rejected lines: {nbad})
- Errors / drops reported (last sniffer status line): {last_status.lstrip('# ') or 'none received'}

## Actions (marker key → action → time; keys and times are in marks.log)
| Marker | Action | t (s) |
|---|---|---|
| 1 | | |

## Observations
- Cluster showed:
- Anything unexpected:
"""
    )
    print(f"\n{nframes} frames ({nrecovered} recovered), {nbad} rejected lines -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
