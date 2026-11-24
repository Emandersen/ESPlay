# CAN capture log

[Index](../INDEX.md) · Used in steps [1D](../steps/01d-can-listen.md) and [1E](../steps/01e-y-harness-capture.md) · See also: [Sniffer spec](../firmware/can-sniffer-spec.md) · [CAN bus](../car/can-bus.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md)

Copy the block below into `captures/YYYYMMDD_HHMM_<label>/meta.md` for each recording. Captures are immutable: never edit `frames.csv`.

## meta.md template

```markdown
# Capture: <label>
- Date/time:
- Step: 1D / 1E (scenario #)
- Bus: MM-CAN (the radio's bus), 125 kbps, tapped at A9/A10 via <Dupont / Y-harness> or OBD 1/8
- Firmware: sniffer <version>, listen-only, TXD tied to 3V3: yes, Rs tied to 3V3: yes / no / not broken out
- Ignition state:
- Stock radio: plugged in / unplugged
- Engine: off / running
- Duration:
- Errors / drops reported:

## Actions (marker key → action → time)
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
