# Current status

[Index](INDEX.md) · See also: [Roadmap](steps/roadmap.md) (per-step status) · [Inventory](hardware/inventory.md)

This page is project progress (what was done on the car or bench). Changes to the docs themselves go in the [Changelog](CHANGELOG.md). Measurements go in the [logs](logs/measurement-log.md), not here.

## Where the project is (2026-11-26)

- **Phase:** step 2 **unpowered teardown complete** (2026-11-26): main board, faceplate and display mapped unpowered ([Faceplate](car/faceplate-display.md), [Faceplate log](logs/faceplate-log.md)); radio still apart. CAN capture still deferred.
- **Probe rig plan (owner, 2026-11-24):** one fixed probe rig is used, unchanged, through the whole reverse engineering: probe ESP32 (ZAVE board, MAC `40:22:d8:ff:43:50`) + SN65HVD230 module "CAR" (CTX tied to 3V3, RX on GPIO33), listen-only sniffer. Order: (1) desk CAN test between two ESP32s (**passed; CAN probe rig done and set aside 2026-11-25**); (2) TXS0108E as a probe: **researched 2026-11-25, not used for tapping** (pull-ups, edge accelerators and auto-direction drive the tapped line); faceplate taps use series resistors or 10k/20k dividers ([Level shifters](hardware/level-shifters.md#not-for-tapping-a-live-link)); (3) probe the car (a separate session).
- **Probing plan approved (owner, 2026-11-25):** CAN tap at Quadlock A9/A10 by poking pins into the car-side Quadlock (no OBD, no Y-harness/T-cable); full CAN capture with the radio fitted first, then remove the radio intact, then the powered faceplate session on the bench (wake by desk-bus replay of this car's frames), and only then gut it. Order and the one-shot checklist: [Roadmap](steps/roadmap.md#probing-order-owner-approved-plan-2026-11-25). The stock red display is hijacked, no TFT ([F20](decisions.md#made)).
- **Done:** CAN probe rig: listen-only SLCAN sniffer, `capture.py`, desk sender; 1 h soak passed with 0 of 2,038,216 frames lost. R2 removed from the "CAR" module 2026-11-25 and the desk test re-passed (33,361 frames, 0 lost, 0 bus errors) ([Sniffer spec](firmware/can-sniffer-spec.md#bench-test-before-the-car)). The probe ESP32 + "CAR" module are set aside unchanged for the car.
- **Session 2026-11-25 (first car session):** radio removed; identified as Ford **6000 CD**, Visteon, part `BS7T-18C815-AF`, serial `V014474` (⚠ casing MODEL "CD345 - MCA PREMIUM" conflict, unresolved [Q1](open-questions.md#questions)); **radio code `6701` confirmed working [M]**; no stored DTCs; **no factory amp**; no Convers+ phone-pairing menu (mic present); grounds A11/A12 = BK/BU [M]; **A15 +12 V = plain grey [M]** (differs from the sourced BN/RD lead). Probe rig verified on the car (board `40:22…`, listen-only, 125 k) **but the CAN tap read 0 frames / 0 bus-errors = no contact on the live pair** (back-probe contact problem, not a rig fault; the ~60 Ω was never obtained either). **Radio refitted, car whole.** Detail: [Measurement log](logs/measurement-log.md#observations-step-1a).
- **PLAN CHANGE (owner, 2026-11-25, now recorded as [F21](decisions.md#made); phases in the [roadmap revised order](steps/roadmap.md#revised-execution-order-owner-2026-11-25)):** after the CAN-contact trouble, the **CAN capture (1D/1E) is deferred**. New order: do the **step-2 faceplate teardown first** (bench, unpowered → ESP32-driven prototype), which needs **no CAN**; the prototype's power/"ignition" comes from a **fused 12 V**, not the bus. **CAN capture + Convers+ emulation become a later, separate milestone.** Gutting the radio still waits for the full CAN capture ([complete-before-gutting checklist](steps/roadmap.md#complete-before-gutting-one-shot-checklist)).
- **Next (owner, 2026-11-26):** the **in-car powered faceplate session** ([step 2 fallback](steps/02-bench-faceplate.md#fallback-in-car-faceplate-session)), chosen as the primary route: radio out of the cavity but plugged in, ignition on, nothing transmitted; no bench supply or CAN capture needed. All remaining faceplate testing is on the J1 link. Prep: (1) **done 2026-11-26:** Dupont wires soldered on **faceplate J1, top side**, pins 2-14 (pin 1 skipped, same GND as 2/14); colour map in the [Faceplate log](logs/faceplate-log.md#j1-tap-wires-2026-11-26); 39/39 continuity/bridge checks passed [M]; (2) series resistors **10 kΩ** for the first capture (only value on hand) instead of 1-2.2 kΩ, 1 kΩ pack to order; (3) sampler firmware **built 2026-11-26** (`probe/sampler`, ok-home/logic_analyzer CLI; channel map J1 11/12/4/9/10/13 → GPIO34/35/36/39/32/25 in its README); desk test pending; (4) in the car: DC volts on all wired J1 pins first, **pins 3 and 5-8 in three states (headlights off / on + dimmer max / on + dimmer min)** — a pin that follows the dimmer is the illumination supply; if none moves, dimming is sent as data; connect the ESP32 only to lines ≤ 3.3 V (5 V → 10k / 2×10k divider). **J1 is the complete faceplate interface** (owner, 2026-11-26): the ESP32 replaces the main board on J1, so it must reproduce (a) the **data** on 4, 9, 10, 11, 12, 13 (copy the protocols) and (b) the **power** the main board puts on 3 and 5-8 (same voltage, dimmed if the main board dims it). What happens inside the faceplate (e.g. display pad 6) does not need to be traced. D3 is still open until the captures.
- **Blocked:** the faceplate *powered* session needs a bench supply (still to buy) and, to wake the radio, either the (deferred) CAN capture to replay or an in-car wake. The **unpowered teardown is not blocked** — it can start tonight.
- **Faceplate capture method:** answered ([Q29](open-questions.md#questions), 2026-11-25): an owned ESP32 as a sampler (ok-home/logic_analyzer) plus UART RX if the link is UART; no logic analyser ([F16](decisions.md#made)).

## Done

| Date | What |
|---|---|
| 2026-11-06 | First research report (feasibility, CAN leads, Bluetooth, navigation, parts, legal) |
| 2026-11-07 | Shopping lists for probing and build kits (now superseded by [Inventory](hardware/inventory.md)) |
| 2026-11-16 | ESP32 family comparison; decided on one classic ESP32 TypeC CH340C 30-pin board |
| 2026-11-16 | AliExpress order placed (see [Inventory](hardware/inventory.md)) |
| 2026-11-16 | Wiring diagrams file, layout plan, probing guide written |
| 2026-11-16 | **Fixed requirement:** ESP32 must emulate the factory radio so Convers+ keeps working |
| 2026-11-16 | Noted that the faceplate display looks segmented |
| 2026-11-19 | Audio research: I2S DAC vs DSP board vs software DSP; looked at ADAU1452 + CS42448 boards |
| 2026-11-24 | Soldering level shifters and CAN modules |
| 2026-11-24 | Catalog (mondeo-catalog) created; converted into this `docs/` set the same day |
| 2026-11-24 | Both ESP32 boards identified with esptool (ESP32-D0WD-V3 rev v3.0, 4 MB flash, CH340); MACs matched to boards on 2026-11-25; **roles then finalised/swapped 2026-11-25**: ZAVE = `40:22:d8:ff:43:50` (**PROBE/sniffer, listen-only**), older = `c8:f0:9e:30:5b:00` (**BENCH desk sender**) — see `probe/tools/desk-check.sh` ([Q34](open-questions.md#questions)) |
| 2026-11-24 | Owner answered Q30 (only the button PCB is kept; DIY PCB inside the radio cavity) and Q32 (ESP-IDF only, classic ESP32 only for now) |
| by 2026-11-24 | Logic analyser not bought and will not be bought, final ([F16](decisions.md#made)) |
| 2026-11-24 | Probe rig wired on the desk (RX GPIO33, probe CTX tied to 3V3 with a Dupont Y-lead); listen-only SLCAN sniffer, desk sender and `probe/tools/capture.py` written |
| 2026-11-24 | Desk CAN tests passed: 30 s, 2 min and a **1 h soak (2,038,216 frames, 0 lost, 0 corrupt, 0 sniffer/sender errors, peak 1,495 frames/s)**; serial stray-byte issue found and handled in `capture.py` ([Sniffer spec](firmware/can-sniffer-spec.md#bench-test-before-the-car)) |
| 2026-11-25 | R2 (120 Ω) desoldered from the "CAR" module; desk test re-passed (33,361 frames, 0 lost, 0 bus errors). CAN probe rig marked done and set aside for the car |
| 2026-11-25 | **First in-car session.** Filmed Convers+ (reference video, local); radio out; unit = 6000 CD / Visteon `BS7T-18C815-AF`, serial `V014474`; **code `6701` confirmed working on the radio**; no stored DTCs; no factory amp; no Convers+ pairing menu (mic present); measured grounds A11/A12 = BK/BU and A15 +12 V = plain grey (not BN/RD). 10 label/screen photos + 2 connector photos added to `hardware/photos/`. Probe board (`40:22…`, listen-only, 125 k) verified on the car but the CAN tap made **no contact** (0 frames / 0 bus-err); ~60 Ω not obtained. **Radio refitted, car whole.** |
| 2026-11-25 | **Plan change (owner):** CAN capture (1D/1E) deferred after the contact trouble; **faceplate bench teardown moved first** — it needs no CAN (prototype powered from a fused 12 V). CAN + Convers+ emulation now a later, separate milestone. |
| 2026-11-25 | Desk zero-transmit checks done (owner; readings not recorded). Older board counted: 30 pins (Q24) |
| 2026-11-26 | **Faceplate unpowered teardown** (step 2): faceplate MCU **IC1 = MC68HRC908JL3E** (no LCD driver); 14-pin connector mapped with the multimeter: GND 1/2/14, IC1 power 3, IC1 signals 4/9/10/13 (1 kΩ / 150 Ω), pins 5-8 and 11/12 bypass IC1; display driver not found on the visible side ([Faceplate log](logs/faceplate-log.md)). Owner confirmed the self-built radio; stock-radio CD-changer / CD-drive routes rejected ([F22](decisions.md#made)) |
| 2026-11-26 | **Main board + display mapped (unpowered):** main MCU V850ES/SJ3 (3.3 V), NXP 70184SC, Toshiba TC94A34FG CD processor; no display driver on either board; 14-wire ribbon straight-through (red = pin 1); display = separate 6-pin module VP7S7F-ASY105A-AB; J1 11/12 → display pads 5/4 via 150 Ω, IC1 PTD0 → pads 1/3 via 1 kΩ, pad 6 unknown. Owner chose the in-car powered session as the next step |

## Not done yet (high level)

- Radio code: **solved** — serial **V014474**, code **6701**, **confirmed working on the radio 2026-11-25 [M]** (physical card never found, not needed) ([Q2](open-questions.md#questions))
- Convers+ video recorded? **Yes (2026-11-25)**, `docs/hardware/photos/convers_reference.mp4` (local only, gitignored)
- Radio removed and label read? Label read from photos (part BS7T-18C815-AF, serial V014474); radio not yet physically removed from the cavity
- Any multimeter reading? (no)
- CAN probe rig: done and desk-tested (R2 removed 2026-11-25); not yet used on the car
- Bench supply (not bought; needed for the step-2 bench session)
- Faceplate sampler (ok-home/logic_analyzer on the non-probe ESP32) not yet set up ([Q29](open-questions.md#questions))
- Desk-bus replay mode for waking the radio on the bench (not written)
- DSP / audio chain choice (open, [D6](decisions.md#open))

## How to update

When a task finishes: add a dated line under "Done", change its status in the [Roadmap](steps/roadmap.md), and put any readings in the [logs](logs/measurement-log.md). Follow [Working conventions](conventions.md#updating-the-docs) (ask before editing docs, log the change in the [Changelog](CHANGELOG.md)).
