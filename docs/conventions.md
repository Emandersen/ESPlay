# Working conventions

[Index](INDEX.md) · See also: [Safety](safety.md)

This page documents how evidence is labelled across the project, how documentation stays synchronized with bench and vehicle findings, and how files are organized in the repository.

## Evidence labels

Every technical claim in the documentation carries an evidence label. A guess or community lead is never upgraded to a confirmed fact without direct measurement on this car or a primary datasheet reference.

| Label | Meaning |
|---|---|
| **[S]** | Sourced: verified in a cited document or datasheet (see [Sources](reference/sources.md)) |
| **[I]** | Inferred: deduced logically from sources or indirect measurements |
| **[U]** | Unverified: background knowledge or not yet checked against primary documentation |
| **[M]** | Measured: directly measured or captured on this car or radio hardware |
| unknown | Not yet determined |

Pin numbers and CAN bus details from Mondeo Mk4 community documentation or other Ford models are treated as `[S]` leads and remain `[U]` for this specific vehicle until directly measured (`[M]`). **A measured value always overrides a community lead.**

Qualifiers on `[S]` indicate the strength of a source:
- **`[S, community]`** — a community wiki or forum thread (such as the Mondeo Mk4 wiki, key `W`).
- **`[S, snippet]`** — only a search-result snippet was visible because the page itself could not be fetched.
- **`[S, secondary]`** — a distributor summary or third-party overview where the primary manufacturer datasheet was not opened.

## Updating the docs

- Every documentation update is logged with a dated one-line summary in the [Changelog](CHANGELOG.md) (`- YYYY-MM-DD — what changed (file.md)`).
- When new hardware measurements or signal captures are taken, update the corresponding log ([Measurement log](logs/measurement-log.md), [CAN capture log](logs/can-capture-log.md), or [Faceplate log](logs/faceplate-log.md)), the relevant hardware/car reference pages, [Open questions](open-questions.md), [Status](status.md), and the [Roadmap](steps/roadmap.md).
- When an architectural or hardware question is settled, record the outcome in [Decisions](decisions.md) with the date and a link to the supporting evidence.
- When measurements or hardware findings contradict existing documentation, flag the discrepancy explicitly and record unresolved differences under [Open questions and conflicts](open-questions.md#conflicts-between-sources).
- Pin assignments, board layouts and test or bring-up setups in the docs are exploratory maps of how the parts will talk to each other, not final design choices. Treat any GPIO number, header pinout or resistor-to-chip assignment as a proposal (`[I]`) until it is fixed in the PCB design; only datasheet facts (`[S]`) and measurements (`[M]`) are firm.
- Every documentation file must be linked from [INDEX.md](INDEX.md) so there are no orphaned pages.
- Write all documentation, status pages, and logs in clear, natural engineering prose. Integrate file paths, component designators (such as `IC1`, `J1`, `R181`), voltages, and capture references directly into readable sentences or structured tables.

## Project file layout (outside `docs/`)

```
docs/                       permanent project documentation (source of truth)
Status.html                 interactive project progress dashboard (light/dark mode)
faceplate-status.html       complete 14-pin J1 pinout and decoded I2C protocol reference
firmware/                   replacement-radio ESP-IDF project with its own Nix flake
probe/                      CAN and logic-analyzer probing environment (Nix flake with ESP-IDF,
                            can-utils, SavvyCAN, socat, canpy, and can-up / can-down helpers)
probe/sniffer/              listen-only CAN sniffer firmware (ESP-IDF, SLCAN @ 460800 baud)
probe/desk-sender/          isolated desk-bus test sender (ESP-IDF; never used near the car)
probe/sampler/              16-channel DMA logic analyzer firmware (ok-home/logic_analyzer)
probe/sampler/tools/        live_dashboard.py (port 8765 interactive capture UI) and CLI tools
probe/faceplate-emu/        bench firmware that drives the stock faceplate from an ESP32 (calib/ holds LCD calibration outputs)
probe/tools/                capture.py (CAN recording), soakcheck.py, desk-check.sh, serlog.py
probe/test-runs/            raw desk-test logs (gitignored; results summarized in docs/)
captures/                   immutable raw CAN and logic-analyzer capture archives
analysis/                   Python protocol decoders and capture analysis scripts, plus the LCD segment map (`lcd_manual_map_2026-11-30.json`)
tools/probe-report/         HTML checklist generator for unpowered continuity and diode probing
report-YYYY-MM-DD-*.html    temporary bench/car interactive checklist reports (gitignored)
```

- `firmware/` and `probe/` provide independent Nix flakes (`nix develop`) with pinned ESP-IDF toolchains and Python environments.
- **Captures are immutable.** Raw files under `captures/` are never edited, renamed, or deleted. All decoding and post-processing lives in `analysis/`.
- Key analysis results (decoded protocols, pinouts, and CAN IDs) are summarized in `docs/` ([Faceplate log](logs/faceplate-log.md), [CAN bus](car/can-bus.md), [CAN capture log](logs/can-capture-log.md#decoded-ids)) with references to the capture folder names.

## Hard safety boundaries

1. **Never** run or connect code that transmits on CAN, LIN, UART, I2C, or SPI toward the car, or switches the TWAI controller out of listen-only mode, until the project reaches in-car emulation Stage C ([Convers+ emulation](emulation/convers-plus-emulation.md#staged-verification-gates)).
2. Never transmit on HS-CAN (500 kbps) under any circumstances.
3. Never transmit a CAN ID or payload that was not captured directly from this car's stock radio. CAN IDs from other Ford vehicles are reference leads only.
4. No FORScan writes, no UDS write/security-access/flash services, and no module reprogramming.
5. Never probe yellow SRS (airbag) connectors, ABS/ESP wiring, or immobiliser circuits.
6. Every wiring hookup must specify the expected voltages, exact pins/GPIOs, current limits, and series/divider protection.
7. Follow all procedures in [Safety](safety.md).

## Quick reference index

| Topic | Documentation |
|---|---|
| Project summary and architecture | [Overview](overview.md) |
| Current milestone and next steps | [Status](status.md) and [Roadmap](steps/roadmap.md) |
| Architectural choices and rationale | [Decisions](decisions.md) |
| Unresolved questions and source conflicts | [Open questions](open-questions.md) |
| Radio connector pinout | [Quadlock pinout](car/quadlock-pinout.md) and [Measurement log](logs/measurement-log.md) |
| Faceplate `J1` pinout and decoded I²C protocols | [Faceplate log](logs/faceplate-log.md) and [Faceplate and display](car/faceplate-display.md) |
| Infotainment CAN bus and frame leads | [CAN bus](car/can-bus.md) and [CAN capture log](logs/can-capture-log.md) |
| ESP32 GPIO assignments | [Pin plan](firmware/pin-plan.md) |
| Parts and hardware specs | [Inventory](hardware/inventory.md) |
| Definitions and abbreviations | [Glossary](reference/glossary.md) |
