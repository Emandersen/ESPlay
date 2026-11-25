# Step 1E: Capture the stock radio's CAN traffic (emulation stage A)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1D](01d-can-listen.md) · Next: [Step 2](02-bench-faceplate.md)

**Depends on:** [Step 1D](01d-can-listen.md) (same rig, bus and bitrate confirmed). Nothing to buy: no Y-harness, T-cable or OBD breakout is used (owner, 2026-11-25).
**Uses:** [Convers+ emulation](../emulation/convers-plus-emulation.md) · [CAN bus](../car/can-bus.md) · [Sniffer spec](../firmware/can-sniffer-spec.md) · [CAN capture log](../logs/can-capture-log.md) · [Measurement log](../logs/measurement-log.md#radio-on-readings-step-1e) · [Safety](../safety.md#can-bus)

**Goal:** record everything the stock radio says on **MM-CAN** (its bus, A9/A10), so the ESP32 can reproduce it. This is **emulation stage A** and the most important capture in the project. It also yields this car's own wake frames (0x285 etc.) that the [step 2](02-bench-faceplate.md) bench session replays on the desk bus. **One-shot:** it must be complete before the radio is gutted ([checklist](roadmap.md#complete-before-gutting-one-shot-checklist)).

> **Safety:** listen-only, TXD tied to 3V3, no terminator on the module, ESP32 on USB from the laptop on battery (no 12 V lead). Never HS-CAN. Zero-transmit checks as in [step 1D](01d-can-listen.md#zero-transmit-checks-before-connecting-to-the-car).

## Setup

Stock radio **fitted and working**, plugged into the car-side Quadlock. ESP32 + CAN module (listen-only) on **A9/A10, by poking pins into the car-side Quadlock** with the radio still connected (owner, 2026-11-25). The pins are Dupont pins slid in **from the wire side** (back-probing, [F6](../decisions.md#made); [K23](../open-questions.md#conflicts-between-sources) settled); whether the radio can sit pulled out of the cavity while still connected is [Q36](../open-questions.md#questions). Module wiring as in [step 1D](01d-can-listen.md#wiring) (TWAI RX GPIO33; D/TXD to 3V3).

**Caution:** slide each pin along the wire until it touches the terminal; no force, and don't push the terminal back out of the housing [I].

Before recording: confirm the bus and bitrate exactly as in [step 1D](01d-can-listen.md#confirm-the-bus-and-bitrate-listen-only-safe) (125k only; 0x285 every 125 ms; 0x287/0x289 every 200 ms; 0x048 seen = MS-CAN, not MM-CAN; watch `bus_err` and `state`, not `rx_err`). With the radio on, the ACM set should also appear (0x1E9, 0x2D5, 0x2D8-0x2DC, 0x2E3, 0x4D0, NM 0x50C [S leads, [CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)]).

## Capture scenarios (ordered)

Radio **fitted and working**. One file each, 10 s idle before and after, marker key at every action, **film the Convers+ screen in sync** so video time lines up with markers.

1. **Car asleep → unlock → driver door open** (bus wake-up, first frames, NM ring start-up)
2. **Ignition off → ACC → on → off**, twice (the unpublished 0x285 ACC value)
3. **Engine crank and run** (do radio frames drop out during the crank?)
4. **Radio off / on** with the power key; then **radio on without ignition** (the **1-hour mode** [S, W [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)]: record the whole hour, or until it switches off) and **radio off by ignition off**
5. **Volume** up/down, slow and fast, plus **mute**, from the knob **and** the steering wheel (SWC is a B6/B8 ladder, but Convers+ may show a volume popup that comes over CAN [I])
6. **Every source**: FM, AM, CD (audio CD, **MP3 CD** with long ID3 tags), AUX (cable plugged/unplugged), BT if fitted
7. **FM station change** with RDS PS/RT and without, incl. a long scrolling radiotext; preset store/recall; seek/scan; TA/news on/off
8. **CD track change**, FF/REW, random/repeat; long CD-text
9. **Every front-panel button**, one by one: presets 1-6 short/long, MENU, SOUND (bass/treble/balance/fader), CLOCK, RADIO, CD/AUX, phone key, eject, anything else on the face
10. **Convers+ menus** from the steering-wheel pad: every audio entry, source select (0x1F2/0x1EE?), phone menu, settings
11. **Phone/voice keys** on the wheel (probably not wired to the radio; capture anyway); a phone call if a factory BT module is fitted
12. **Dimmer** sweep min → max with the lights on; lights off/on/auto (0x287/0x289 byte order, [K12](../open-questions.md#conflicts-between-sources))
13. **Doors/chimes**: each door, the seatbelt chime, key-in, lights-on warning
14. **Reverse** (0x433), **handbrake**
15. **Radio info view**: presets 1+6 for about 10 s; photograph it (no CAN expected)
16. **Sleep**: ignition off, key out, locked, all doors shut, **record ≥ 30 min** until the bus is silent (IPC 15-min timeout + NM shutdown) [S, W]
17. **Radio unplugged** (ignition on): which IDs vanish; cluster messages; then plug back in (radio code!) and record what returns

The radio-unplugged repeats of 1, 2, 10, 12, 13 and 16 are in [step 1D](01d-can-listen.md#capture-scenarios-radio-unplugged) ([Q9](../open-questions.md#questions)). Frames that vanish when the radio is unplugged are the radio's own [I].

## Radio-on Quadlock readings

Taken **by poking at the radio connection, with the radio still connected** and on (multimeter, one probe at a time, black on a body bolt; back-probed from the wire side, [F6](../decisions.md#made)). Record in the [Measurement log](../logs/measurement-log.md#radio-on-readings-step-1e).

- [ ] **B2** (SW A+): radio on vs off ([Q35](../open-questions.md#questions)). Load current only if comfortable (≤ 400 mA rating [S, W]).
- [ ] **A15** with the radio on (under load).
- [ ] **White FAKRA phantom voltage:** radio on, white lead unplugged at the radio, DMM from the socket's centre pin to its shell with a thin probe; **don't bridge centre and shell** [I]. Current unknown [U].

## Analysis (offline)

Diff fitted vs unplugged; table of radio-origin IDs, rates, payloads; ISO-TP text frames; cluster replies (ID + 8 pattern). Check the [Mondeo Mk4 ID leads](../car/can-bus.md#mondeo-mk4-id-leads) against this car. Method in [Convers+ emulation](../emulation/convers-plus-emulation.md#analysis); results into the [CAN capture log](../logs/can-capture-log.md#decoded-ids).

## Exit criteria

All 17 scenarios recorded; radio-on readings logged; table of radio-origin IDs with rate and payload meaning (observed/inferred), and at least one decoded text frame. That passes **stage A**. Then remove the radio intact for the [step 2](02-bench-faceplate.md) bench session.
