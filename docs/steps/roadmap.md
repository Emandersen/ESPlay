# Roadmap (steps in order)

[Index](../INDEX.md) · See also: [Status](../status.md) · [Safety](../safety.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md)

Work through the steps in order. Each step page lists what it depends on, the docs it uses, its tasks, what to record and its exit criteria. **Rule:** don't buy hardware for step N+1 until step N's exit criteria pass ([Overview](../overview.md#rule-for-every-phase)).

This table is the single place where step status is tracked.

| Step | Page | Depends on | Status |
|---|---|---|---|
| 0 | [Desk prep, parts and tools](00-desk-prep.md) | — | in progress |
| 1A | [Look, film Convers+, remove radio](01a-look-and-remove.md) | 0 | **mostly done 2026-11-25** (Convers+ filmed, unit ID, code 6701, no DTCs, no amp; car-side CAN tap + readings still pending) |
| 1B | [Resistance checks](01b-resistance.md) | 1A | partial (grounds/12 V colour measured; A9↔A10 ~60 Ω not yet obtained — deferred) |
| 1C | [Voltage checks (confirms D1: CAN plug per Mk4 sources)](01c-voltage.md) | 1B | partial (A15 ≈12 V confirmed; rest deferred) |
| 1D | [Listen to MM-CAN, radio unplugged](01d-can-listen.md) | 1C, sniffer firmware, desk zero-transmit checks | **deferred 2026-11-25** (probe fine on car, but CAN tap made no contact — 0 frames) |
| 1E | [CAN capture with the stock radio fitted (emulation stage A)](01e-y-harness-capture.md) | 1D | **deferred 2026-11-25** |
| 2 | [Bench: faceplate teardown and protocol (decides D3), radio cavity measurements](02-bench-faceplate.md) | 1A (radio out intact); powered session later needs 1D/1E wake frames | **done 2026-11-28 (except cavity dimensions)** — unpowered teardown (2026-11-26), in-car J1 voltage checks (2026-11-27), and **189 in-car J1 logic analyzer captures & full protocol decode completed 2026-11-28 [M]** ([Faceplate log](../logs/faceplate-log.md)); **D3 settled → [F24](../decisions.md#made)** |
| 3 | [Bench: drive faceplate, Bluetooth, CAN rehearsal (stage B)](03-bench-emulation.md) | 2 (done for faceplate), 1E (for CAN stage B later) | **next** (Phase 2: drive faceplate on bench + Bluetooth core app; CAN stage B deferred to Phase 3) |
| 4 | [In-car integration on perfboard (stages C-F)](04-in-car-integration.md) | 3 | todo |
| 5 | [Audio, DSP, amps, speakers](05-audio-dsp.md) | 4 | todo |
| 6 | [Final custom PCB and polish](06-final-pcb-polish.md) | 5, 2 | todo |

Convers+ emulation stages map onto steps: A = 1E, B = 3, C-F = 4 ([staged gates](../emulation/convers-plus-emulation.md#staged-gates)).

## Revised execution order (owner, 2026-11-25)

**Why:** the first car session got the radio ID, a working code (6701) and some readings, but the **CAN tap at A9/A10 made no contact** (0 frames; ~60 Ω never obtained — a back-probe contact problem, not a rig fault). The faceplate (step 2) is the **highest-uncertainty, zero-public-info unknown and needs no CAN**, so it is pulled forward ([F21](../decisions.md#made)). This **re-sequences** the step table above / the probing-order table below; it **cancels no step**, and the architecture is unchanged.

| Phase | What | Needs car / CAN? | Maps to |
|---|---|---|---|
| **1 (done 2026-11-28)** | Faceplate teardown → in-car J1 voltages & 189 captures → gate **G1** settled (**D3 → [F24](../decisions.md#made)**) | Done in car (listen-only, nothing transmitted) | [Step 2](02-bench-faceplate.md) |
| **2 (now)** | **Bench Faceplate Emulation & Core App:** unplug the 14-wire J1 ribbon from the stock main board (keep main board intact for Phase 3!), power the faceplate on the desk (`J1-3` = 3.1–3.3 V, `J1-5` = 12 V LED supply), drive the stock red display (`0x70` I²C on `J1-11/12`), read all 25 buttons & control dimmer PWM (`0x40` I²C + `IRQ` on `J1-9/10/13`), read the rotary dial (`J1-6/7/8`), map the 14-segment character bitmaps, and test the 2-ESP32 split (`ESP32 #2` faceplate + Wi-Fi/BLE config server ↔ `ESP32 #1` Bluetooth A2DP/HFP). Also measure radio cavity dimensions ([Q30](../open-questions.md#questions)) | No | [Step 3](03-bench-emulation.md) (faceplate + BT) |
| **3 (next)** | **MM-CAN Capture & Convers+ Emulation:** refit the 14-wire ribbon to the stock main board, connect a reliable `A9/A10` MM-CAN tap (pull A-block insert / 2.8 mm terminal / Quadlock pigtail), capture 1D/1E (= stage A), then verify Convers+ emulation stages B–F | **Yes** | [1D](01d-can-listen.md)/[1E](01e-y-harness-capture.md), [emulation](../emulation/convers-plus-emulation.md#staged-gates), [Step 4](04-in-car-integration.md) |
| **4 (final)** | **Design & Order Final 2-Board Universal PCBA Stack ([F25](../decisions.md#made)):** since all audio/DSP/amp (`1..4× TAS5825M` 8-ch digital Class-D DSP amps + `PCM5122` Sub RCA DAC + `12 V → 24 V` boost) and interface/CAN/extension circuits are integrated onto **Board 1** and **Board 2** via JLCPCB PCBA (with only large through-hole parts hand-soldered), design and order the final 2-board stack once CAN & cavity dimensions are verified, then install in the radio cavity + sealed JBL sub ([Step 5](05-audio-dsp.md)/[Step 6](06-final-pcb-polish.md)) | Yes | [Step 5](05-audio-dsp.md)–[6](06-final-pcb-polish.md) |

**Fixing the CAN tap for Phase 3** (today's blocker): pull the **A-block insert** out of the car-side frame via its **red locking slide** (the PSS-retrofit trick, [Quadlock pinout](../car/quadlock-pinout.md#block-a-16-pins-black) harness-slack note) to expose the terminals for a solid clip; or use a tap that actually fits the **2.8 mm** terminal, not a loose 0.64 mm Dupont; or a **Quadlock pigtail** adapter ([Inventory](../hardware/inventory.md#still-to-buy)). Prove contact with the **~60 Ω** reading before trusting the sniffer; bus must be awake.

> **Hard gate unchanged:** the radio is **not gutted** until the full CAN capture (1E) and any stock-board-dependent faceplate capture are done ([checklist](#complete-before-gutting-one-shot-checklist)). The probing-order table below is the original end-to-end plan; the phases above re-sequence it.

## Probing order (owner-approved plan, 2026-11-25)

The CAN tap is at the radio: **Quadlock A9 (CAN-H) / A10 (CAN-L) on MM-CAN, by poking pins into the car-side Quadlock** (block A has 2.8 mm sockets: pins that fit snugly without forcing, don't spread the socket). No OBD port, no OBD breakout, no T-cable or Y-harness. The faceplate link is internal to the radio, so it is sniffed **on the bench**; only CAN/Convers+ behaviour needs the car.

| # | What | Where | Step | One-shot? |
|---|---|---|---|---|
| 1 | Code card, meter fuses (fuse diagram optional) | Desk | [0](00-desk-prep.md) | No |
| 2 | Desk-bus checks: sniffer receives at 125k; **ACK-error proof** with a normal-mode sender; D/CTX pin = 3.3 V | Desk (isolated bus, [F19](../decisions.md#made)) | [0](00-desk-prep.md) | No |
| 3 | Film Convers+ on every source; presets 1+6 screen and label photo; all four speakers play; DTC baseline before any unplugging | Car | [1A](01a-look-and-remove.md) | **Yes** |
| 4 | Remove the radio; photograph plugs, label, rear, cavity | Car | [1A](01a-look-and-remove.md) | No |
| 5 | Car-side resistance and voltage | Car | [1B](01b-resistance.md), [1C](01c-voltage.md) | No |
| 6 | Radio-unplugged CAN baseline, incl. the sleep run (bus and bitrate confirmed first) | Car | [1D](01d-can-listen.md) | No |
| 7 | Radio plugged back in: **full CAN capture**, scenarios 1-17 incl. the 1-hour mode, sleep and radio-unplugged runs; radio-on Quadlock readings (B2, A15, white-FAKRA phantom) | Car | [1E](01e-y-harness-capture.md) | **Yes** |
| 8 | Remove the radio **intact** | Car | — | No |
| 9 | Open the radio unpowered: photos, chips, ribbon pin count/pitch, continuity map | Bench | [2](02-bench-faceplate.md#unpowered-teardown-bench) | No |
| 10 | **Powered bench session:** A15 12 V / A12 GND, desk ESP32 replays this car's wake frames on the isolated desk bus, DMM classification, sampler captures; optional 0x287 dimming replay | Bench | [2](02-bench-faceplate.md#powered-bench-session-before-gutting) | **Yes** |
| 11 | **(Chosen as primary, owner 2026-11-26)** in-car faceplate session: radio out of the cavity but still connected, real cluster wakes it, nothing transmitted | Car | [2](02-bench-faceplate.md#fallback-in-car-faceplate-session) | **Yes** |
| 12 | Markings (amp IC etc.); keep the main board bagged | Bench | [2](02-bench-faceplate.md) | No |
| 13 | **Gut** the radio, only after the checklist below is complete | Bench | — | — |

## Complete before gutting (one-shot checklist)

> **Every item needs the stock radio working. Tick all of them before the radio is gutted.**

- [x] Convers+ filmed on every source ([1A](01a-look-and-remove.md) A2) — **done 2026-11-25** (`docs/hardware/photos/convers_reference.mp4`)
- [x] Presets 1+6 info screen photographed, and the label photographed ([1A](01a-look-and-remove.md) A2b, A7/A8) — **done 2026-11-25** (10 photos in `docs/hardware/photos/`, `BS7T-18C815-AF`, serial `V014474`, code `6701` confirmed)
- [ ] All four speakers play (balance/fader sweep) ([1A](01a-look-and-remove.md) A2c)
- [x] DTCs read before any unplugging ([1A](01a-look-and-remove.md) A3) — **done 2026-11-25** (0 stored DTCs)
- [ ] Full CAN capture with the radio fitted: all 17 scenarios, incl. the sleep run, the radio-unplugged run and the 1-hour mode ([1E](01e-y-harness-capture.md#capture-scenarios-ordered))
- [ ] Radio-on Quadlock readings: B2 on/off, A15 under load, white-FAKRA phantom voltage ([1E](01e-y-harness-capture.md#radio-on-quadlock-readings))
- [x] The whole powered faceplate session, before gutting ([2](02-bench-faceplate.md#fallback-in-car-faceplate-session)) — **done in-car 2026-11-27/28 [M]** (DC voltages across 3 dimmer states + 189 logic analyzer captures across all 27 controls & dimmer sweep; all J1 protocols decoded, **D3 → [F24](../decisions.md#made)**)

Can wait (the car side stays): the radio-unplugged baseline ([1D](01d-can-listen.md)), car-side resistance and voltage, A15 after sleep, sleep current, loop-plug suffix, SWC ladder values, cavity dimensions, an EEPROM read (if the gutted main board is kept) [I].

## Dependency map

```mermaid
flowchart TD
  S0[0 desk prep] --> S1A[1A look + remove]
  S1A --> S1B[1B resistance] --> S1C[1C voltage] --> S1D[1D CAN listen]
  S1D --> S1E[1E CAN capture, radio fitted = stage A]
  S1A --> S2[2 bench faceplate]
  S1E --> S2
  S1E --> EMU[Convers+ emulation stages B-F]
  S2 --> S3[3 bench emulation = stage B]
  EMU --> S3
  S3 --> S4[4 in-car integration = stages C-F]
  S4 --> S5[5 audio + DSP]
  S5 --> S6[6 final PCB + polish]
  S2 --> S6
```
