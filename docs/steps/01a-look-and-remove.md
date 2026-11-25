# Step 1A: Look, film Convers+, check for amp, remove radio

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 0](00-desk-prep.md) · Next: [Step 1B](01b-resistance.md)

**Depends on:** [Step 0](00-desk-prep.md) (code card in hand).
**Uses:** [Radio variants and amp](../car/radio-variants-and-amp.md) · [Quadlock pinout](../car/quadlock-pinout.md) · [Faceplate](../car/faceplate-display.md) · [Safety](../safety.md) · [Measurement log](../logs/measurement-log.md)

**Goal:** record what the stock system does, find out the variant and whether a factory amp exists, and get the radio out undamaged.

## Needs

Code card, phone camera, ELM327, laptop/phone app for the ELM327. Tools for removing the radio: the owner's call (2026-11-25).

## Tasks

- [ ] **A1. Code** in hand (from step 0). No card: do **A2b first** (photograph the serial), get the code from a Ford dealer from serial + VIN, and only then unplug anything ([Q2](../open-questions.md#questions)).
- [ ] **A2. Film Convers+** with the radio on: FM, CD (an MP3 CD too, if you have one), AUX, Bluetooth (if any), change stations, change tracks, steering-wheel buttons, the audio menu in the cluster. This is the reference for what emulation must reproduce. Save as `hardware/photos/convers_reference.mp4`.
- [ ] **A2b. Radio info:** hold **presets 1 and 6 for about 10 s** and photograph what the display shows (part number / firmware / serial on Sony; serial on the Galaxy 6000CD [S]). Note whether the display is segmented or dot-matrix ([K11](../open-questions.md#conflicts-between-sources)).
- [ ] **A2c. Speakers:** with the stock radio, sweep balance and fader and check **all four speakers play**, so later faults aren't blamed on the build [I]. Part of the [complete-before-gutting checklist](roadmap.md#complete-before-gutting-one-shot-checklist).
- [ ] **A3. ELM327 baseline:** read and save stored fault codes **before** any change ([Q17](../open-questions.md#questions)). Unplug the dongle afterwards.
- [ ] **A4. Factory amp check:** look **behind the small wallet / OBD compartment under the light switch** (driver-side lower dash), where the only FL factory amp (PSS) sits [S, community]; it is **not** in the boot. In the boot, check the rear fuse box: is **FC9 (20 A, PSS amp)** fitted? Photograph. Factory amp yes/no ([Q10](../open-questions.md#questions), D2). Expected on a 6000CD car: none [S/I].
- [ ] **A5. Note** whether the car has the factory Bluetooth/voice module (phone pairing menu, a mic in the headliner, a USB socket in the glovebox) ([Q13](../open-questions.md#questions), [Q15](../open-questions.md#questions)). The module sits above the glovebox in front of the passenger airbag: **visual check only** ([Safety](../safety.md#car-and-wiring)).
- [ ] **A6. Remove the radio** with the 4 release keys per a Mk4 removal guide (trim off, plugs, aerial; see the fordbook.ru guide in [Sources](../reference/sources.md#car-wiring-and-radio)). Disconnect the battery only if the guide requires it, code in hand. Before unplugging, check how far the radio comes out of the cavity with the Quadlock and both FAKRA leads still connected ([Q36](../open-questions.md#questions)). Keep the radio intact: it is plugged back in for the [1E](01e-y-harness-capture.md) capture and powered on the bench in [step 2](02-bench-faceplate.md) before any gutting.
- [ ] **A7. Photograph:** both plugs from both sides, the label, the faceplate front, the back of the radio (Quadlock plus black and white FAKRA expected), the cavity and its cage/mounting points ([Q30](../open-questions.md#questions)). Read the moulded numbers to find pin 1 and blocks A/B/C ([Q3](../open-questions.md#questions)). Check whether it's the 40-pin A/B/C or a 17-pin variant, and which B/C cavities are populated.
- [ ] **A8. Read the label:** Ford part number, type text ([Q1](../open-questions.md#questions)). Expected: 6000CD BS7T-18C815-AD [I].
- [ ] **A9.** With the radio unplugged and ignition on: note what the cluster shows (messages, lamps; the radio menu entries are expected to vanish [S]) ([Q18](../open-questions.md#questions)). Then ELM327 read again.

## Record

In the [Measurement log](../logs/measurement-log.md#observations-step-1a): part number, plug type, pin 1 orientation, factory amp, BT module, cluster behaviour without radio, DTCs before/after.

## Exit criteria

Radio out; variant and plug type known; amp question answered; reference video exists.

## Safety

No yellow (SRS) connectors. Photograph before unplugging. Don't lever the faceplate. Radio code in hand before any power loss. Full rules: [Safety](../safety.md#car-and-wiring).
