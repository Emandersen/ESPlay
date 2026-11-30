# MM-CAN traffic capture with the stock radio fitted (Emulation Stage A)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [MM-CAN passive baseline](01d-can-listen.md) · Next: [Faceplate teardown and J1 protocol decode](02-bench-faceplate.md)

**Prerequisites:** [MM-CAN passive baseline](01d-can-listen.md) (same listen-only sniffer rig, `~60 Ω` tap contact and `125 kbps` MM-CAN identity confirmed).
**References:** [Convers+ emulation](../emulation/convers-plus-emulation.md) · [CAN bus](../car/can-bus.md) · [CAN sniffer spec](../firmware/can-sniffer-spec.md) · [CAN capture log](../logs/can-capture-log.md) · [Measurement log](../logs/measurement-log.md#radio-on-quadlock-readings-phase-3) · [Safety](../safety.md#can-bus)

**Goal:** Record every MM-CAN message transmitted by the stock Ford 6000 CD head unit across all operating modes so `ESP32 #2` can reproduce them for the Convers+ instrument cluster (**Emulation Stage A**). This capture must be completed before the stock radio main board is retired ([complete-before-gutting checklist](roadmap.md#complete-before-gutting-checklist)).

> **Safety:** Listen-only firmware, `D/TXD` tied to `3.3 V`, no 120 Ω terminator on the `"CAR"` transceiver module, and the ESP32 powered over USB from a battery-powered laptop. Never connect to HS-CAN.

## Setup

Reconnect the 14-wire `J1` ribbon cable to the stock radio main board and plug the complete stock radio into the car-side Quadlock harness. Tap `A9` (`MM-CAN H`) and `A10` (`MM-CAN L`) using a 40-pin Quadlock pigtail or 2.8 mm terminal tap verified at `~60 Ω` unpowered. Confirm `125 kbps` reception (`0x285` at 125 ms, `0x287/0x289` at 200 ms, `bus_err = 0`, `state = RUNNING`). With the stock radio powered on, the ACM periodic frame set (`0x1E9`, `0x2D5`, `0x2D8–0x2DC`, `0x2E3`, `0x4D0`, and OSEK NM ring `0x50C` `[S]`) should appear alongside the cluster frames.

## Capture scenarios (ordered)

With the stock radio fitted and operating, record one capture folder per scenario (10 seconds of idle before and after each action, pressing a marker key at every transition) while **filming the Convers+ cluster screen in sync**:

1. **Car asleep → unlock → open driver door** (bus wake-up, initial frames, and NM ring startup).
2. **Ignition off → ACC → ignition on → off**, repeated twice (captures the `0x285` ACC byte transition).
3. **Engine crank and idle** (checks whether radio frames pause during starter cranking).
4. **Radio power off / on** via the center volume knob push switch; then **radio turned on with ignition off** (**1-hour mode** `[S]`) and turned off by ignition-off.
5. **Volume sweep** up/down (slow and fast) plus **mute**, both from the faceplate rotary knob and from the steering-wheel controls (`B6/B8`).
6. **Source switching:** cycle through FM, AM, CD (audio CD and an **MP3 CD** with ID3 track/artist tags), and AUX.
7. **FM tuner actions:** station change with and without RDS PS/RT text (including long scrolling radiotext), preset 1–6 store and recall, seek/scan, and TA traffic announcements on/off.
8. **CD playback actions:** track skip, fast-forward/rewind, random/repeat, and long CD-Text / ID3 title display.
9. **Every faceplate pushbutton** pressed sequentially: presets `1–6` (short and long press), `MENU`, `SOUND` (bass/treble/balance/fader), `CLOCK`, `RADIO`, `CD/AUX`, `PHONE_ANS`, `PHONE_END`, `TA`, and `EJECT`.
10. **Convers+ audio menus** navigated from the right-hand steering-wheel D-pad: audio menu entries, source selection (`0x1F2` / `0x1EE`), and settings.
11. **Steering-wheel phone/voice keys** pressed while logging MM-CAN.
12. **Dashboard dimmer wheel** swept from min to max with headlights on, plus headlights toggled off/on/auto (`0x287` / `0x289`).
13. **Doors and warning chimes:** open each door, trigger seatbelt/key-in/headlights-on chimes (verifying whether the radio or cluster generates each tone).
14. **Reverse gear** (`0x433`) and **handbrake** transitions.
15. **Preset `1+6` diagnostic view** held for ~10 seconds while logging MM-CAN.
16. **Bus sleep run:** ignition off, key out, doors closed and locked; **record for at least 30 minutes** until MM-CAN goes completely silent after the 15-minute IPC timeout.
17. **Radio unplugged comparison** (ignition on): log which CAN IDs vanish when the radio is unplugged and what returns when it is plugged back in and unlocked with code `6701`.

## Radio-on Quadlock readings

While the stock radio is connected and powered on, measure the following pins with a multimeter (one probe at a time, black lead on a chassis bolt) and record them in the [Measurement log](../logs/measurement-log.md#radio-on-quadlock-readings-phase-3):

- [ ] **`B2` (`SW A+`):** DC voltage with the stock radio switched ON vs OFF (confirms the switched +12 V antenna amplifier feed, rated `≤ 400 mA` `[S]`).
- [ ] **`A15` (+12 V supply):** DC voltage under load with the radio playing.
- [ ] **White FAKRA antenna connector:** With the white FAKRA coax unplugged from the rear of the radio, carefully measure DC phantom voltage from the socket's center pin to its outer shell without shorting them.

## Offline analysis and Stage A exit criteria

Diff the radio-fitted captures against the radio-unplugged baseline ([MM-CAN passive baseline](01d-can-listen.md)) to produce the complete table of radio-origin CAN IDs, periods, payload bitfields, ISO-TP multi-frame text transfers, and `ID + 8` cluster flow-control replies. Save analysis scripts in `analysis/` and summarize the confirmed ID table in the [CAN capture log](../logs/can-capture-log.md#decoded-ids).
