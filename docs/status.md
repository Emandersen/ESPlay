# Current status

[Index](INDEX.md) · See also: [Roadmap](steps/roadmap.md) (per-step status) · [Inventory](hardware/inventory.md)

This page is project progress (what was done on the car or bench). Changes to the docs themselves go in the [Changelog](CHANGELOG.md). Measurements go in the [logs](logs/measurement-log.md), not here.

## Where the project is (2026-11-24)

- **Phase:** end of [step 0](steps/00-desk-prep.md). Parts for probing have arrived or are arriving. **Nothing has been measured on the car yet.**
- **Doing now:** soldering headers onto the TXS0108E level shifters and SN65HVD230 CAN modules. The CAN modules got **pins pointing up**, for Dupont jumpers (prototype and probing modules only; the final PCB carries the chips directly).
- **Next:** check whether the CAN modules have a 120 Ω terminator fitted and disable it for probing ([CAN transceiver](hardware/can-transceiver.md)); finish the CAN sniffer firmware, in progress in `probe/sniffer/` ([sniffer spec](firmware/can-sniffer-spec.md)); do [step 1A](steps/01a-look-and-remove.md) to [1D](steps/01d-can-listen.md).
- **Blocked:** [step 1E](steps/01e-y-harness-capture.md) waits for a Y-harness (not ordered; a candidate, the ACV "T-Kabel Ford 40-pin Quadlock", is listed in the [Inventory](hardware/inventory.md#still-to-buy)).
- **Open method question:** the faceplate protocol capture in [step 2](steps/02-bench-faceplate.md) was planned with a logic analyser; the owner decided not to buy one ([F16](decisions.md#made), [Q29](open-questions.md#questions)).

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
| 2026-11-24 | Both ESP32 boards identified with esptool (ESP32-D0WD-V3 rev v3.0, 4 MB flash, CH340); which MAC is which board still open ([Q34](open-questions.md#questions)) |
| 2026-11-24 | Owner answered Q30 (only the button PCB is kept; DIY PCB inside the radio cavity) and Q32 (ESP-IDF only, classic ESP32 only for now) |
| by 2026-11-24 | Logic analyser not bought and will not be bought, final ([F16](decisions.md#made)) |

## Not done yet (high level)

- Radio code card located? (unknown, [Q2](open-questions.md#questions))
- Convers+ video recorded? (no)
- Radio removed and label read? (no)
- Any multimeter reading? (no)
- CAN sniffer firmware (in progress, `probe/sniffer/`)
- Y-harness, bench supply (not bought)
- Faceplate capture method without a logic analyser ([Q29](open-questions.md#questions))
- DSP / audio chain choice (open, [D6](decisions.md#open))

## How to update

When a task finishes: add a dated line under "Done", change its status in the [Roadmap](steps/roadmap.md), and put any readings in the [logs](logs/measurement-log.md). Follow [Working conventions](conventions.md#updating-the-docs) (ask before editing docs, log the change in the [Changelog](CHANGELOG.md)).
