# Capture: badlines
- Date/time: 2026-11-24 20:16:40
- Step: 1D / 1E (scenario #)
- Bus: MS-CAN, 125 kbps, tapped at A9/A10 via <Dupont / Y-harness>
- Firmware: ESP32-hijack SNIFFER slcan mode=LISTEN-ONLY bitrate=125000(S4 only) rx=GPIO33 tx=GPIO27(not wired) mac=c8:f0:9e:30:5b:00
- TXD: tied to 3V3 on the probe module (CAR): yes / no
- Port: /dev/ttyUSB1
- Ignition state:
- Stock radio: plugged in / unplugged
- Engine: off / running
- Duration: 70 s
- Frames: 37325 (unparsable lines: 12)
- Errors / drops reported (last sniffer status): t=71.0s frames=37666 drop=0 overrun=0 rx_err=0 bus_err=0 state=RUNNING ids=2048

## Actions (marker key -> action -> time): keys are in marks.log
| Marker | Action | t (s) |
|---|---|---|
| 1 | | |

## Observations
- Cluster showed:
- Anything unexpected:
