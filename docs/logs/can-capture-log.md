# CAN capture log

[Index](../INDEX.md) · Used in the [MM-CAN passive baseline](../steps/01d-can-listen.md) and the [MM-CAN traffic capture](../steps/01e-y-harness-capture.md) · See also: [Sniffer spec](../firmware/can-sniffer-spec.md) · [CAN bus](../car/can-bus.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md)

`probe/tools/capture.py` writes each recording to `captures/YYYYMMDD_HHMM_<label>/` (`frames.log` in candump format, `marks.log`, `status.log`, `meta.md`) and pre-fills the block below into `meta.md`; fill in the rest by hand ([Sniffer spec](../firmware/can-sniffer-spec.md#desktop-recording-tool-probetoolscapturepy)). Captures are immutable: never edit `frames.log`, `marks.log` or `status.log`.

## meta.md template

```markdown
# Capture: <label>
- Date/time:
- Procedure: passive baseline (radio unplugged) or traffic capture (radio fitted), scenario #
- Bus: MM-CAN (the radio's bus), 125 kbps, tapped at A9/A10 with pins in the car-side Quadlock (radio unplugged / connected); pin type:
- Bus identity: 0x285 ~125 ms: yes/no; 0x287/0x289 ~200 ms: yes/no; 0x048 seen (= MS-CAN, stop): yes/no
- Firmware: sniffer <version>, listen-only, TXD tied to 3V3: yes
- Ignition state:
- Stock radio: plugged in / unplugged
- Engine: off / running
- Port / board MAC:
- Duration:
- Frames (recovered after a stray serial byte; rejected lines):
- Errors / drops reported (last sniffer status line: `bus_err`, `state`, drops; `rx_err` is always 0 in listen-only):

## Actions (marker key → action → time; keys and times are in marks.log)
| Marker | Action | t (s) |
|---|---|---|
| 1 | | |

## Observations
- Cluster showed:
- Anything unexpected:
```

## Index of captures

| Folder | Step | Scenario | Radio | Notes |
|---|---|---|---|---|
| | | | | |

## Decoded IDs

Fill as analysis progresses. This is the docs copy of the decoded table for this car (Mondeo Mk4 leads and other-Ford leads stay in [CAN bus](../car/can-bus.md#mondeo-mk4-id-leads); compare each decoded ID with them).

| ID | Origin (radio / cluster / GEM / other) | Rate (ms) | Length | Meaning | Status (observed / inferred) |
|---|---|---|---|---|---|
| | | | | | |
