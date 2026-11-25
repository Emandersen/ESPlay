# Current status

[Index](INDEX.md) · See also: [Roadmap](steps/roadmap.md) (per-step status) · [Inventory](hardware/inventory.md)

This page is project progress (what was done on the car or bench). Changes to the docs themselves go in the [Changelog](CHANGELOG.md). Measurements go in the [logs](logs/measurement-log.md), not here.

## Where the project is (2026-11-25)

- **Phase:** end of [step 0](steps/00-desk-prep.md). **Nothing has been measured on the car yet.**
- **Probe rig plan (owner, 2026-11-24):** one fixed probe rig is used, unchanged, through the whole reverse engineering: probe ESP32 (ZAVE board, MAC `40:22:d8:ff:43:50`) + SN65HVD230 module "CAR" (CTX tied to 3V3, RX on GPIO33), listen-only sniffer. Order: (1) desk CAN test between two ESP32s (**passed; CAN probe rig done and set aside 2026-11-25**); (2) TXS0108E as a probe: **researched 2026-11-25, not used for tapping** (pull-ups, edge accelerators and auto-direction drive the tapped line); faceplate taps use series resistors or 10k/20k dividers ([Level shifters](hardware/level-shifters.md#not-for-tapping-a-live-link)); (3) probe the car (a separate session).
- **Probing plan approved (owner, 2026-11-25):** CAN tap at Quadlock A9/A10 by poking pins into the car-side Quadlock (no OBD, no Y-harness/T-cable); full CAN capture with the radio fitted first, then remove the radio intact, then the powered faceplate session on the bench (wake by desk-bus replay of this car's frames), and only then gut it. Order and the one-shot checklist: [Roadmap](steps/roadmap.md#probing-order-owner-approved-plan-2026-11-25). The stock red display is hijacked, no TFT ([F20](decisions.md#made)).
- **Done:** CAN probe rig: listen-only SLCAN sniffer, `capture.py`, desk sender; 1 h soak passed with 0 of 2,038,216 frames lost. R2 removed from the "CAR" module 2026-11-25 and the desk test re-passed (33,361 frames, 0 lost, 0 bus errors) ([Sniffer spec](firmware/can-sniffer-spec.md#bench-test-before-the-car)). The probe ESP32 + "CAR" module are set aside unchanged for the car.
- **Next:** the remaining [step 0](steps/00-desk-prep.md) items (radio code card; the desk zero-transmit checks are done, owner 2026-11-25); then in-car probing, [step 1A](steps/01a-look-and-remove.md) to [1E](steps/01e-y-harness-capture.md).
- **Blocked:** nothing to buy for the CAN steps. Before the step-2 bench session: a bench supply (still to buy), the bench power lead ([Q37](open-questions.md#questions)), its fuse ([K26](open-questions.md#conflicts-between-sources)), and a replay mode in `probe/desk-sender`.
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
| 2026-11-25 | Desk zero-transmit checks done (owner; readings not recorded). Older board counted: 30 pins (Q24) |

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
