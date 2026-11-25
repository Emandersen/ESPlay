# ESP32-hijack docs: index

The permanent source of truth for the Ford Mondeo Mk4 (2011/2012 Titanium, Denmark) radio hijack: keep the stock faceplate and buttons (the button PCB), gut the rest of the radio, and build an ESP32 (ESP-IDF) radio inside the radio cavity that also emulates the factory radio on MM-CAN (the radio's bus) for the Convers+ cluster.

**Start here:** [Overview](overview.md) → [Status](status.md) → [Safety](safety.md) → the current step in the [Roadmap](steps/roadmap.md). Project rules: [ADMIN_RULES.md](../ADMIN_RULES.md).

## Project

| Doc | What it holds |
|---|---|
| [Overview](overview.md) | Car facts, goal, target architecture, the three big unknowns, build staging |
| [Status](status.md) | Where the project is now, done log, what is not done yet |
| [Decisions](decisions.md) | Decisions made (F1-F20) and decisions still open (D1-D8) |
| [Open questions and conflicts](open-questions.md) | Questions Q1-Q37 with the step that answers each, plus source conflicts K1-K26 |
| [Safety rules](safety.md) | Car, multimeter, CAN bus and power safety; when to stop; undo order |
| [Working conventions](conventions.md) | Evidence labels, how docs are updated, file layout, rules for AI agents |
| [Features](features.md) | Feature list ranked by value for effort |
| [Changelog](CHANGELOG.md) | Dated log of docs changes |

## Steps (in order)

| Doc | What it holds |
|---|---|
| [Roadmap](steps/roadmap.md) | Step order, dependencies, status of every step, probing order, complete-before-gutting checklist, dependency map |
| [Step 0: Desk prep](steps/00-desk-prep.md) | Code card, fuses, soldering, terminator check, sniffer firmware, zero-transmit checks, sampler set-up, tools |
| [Step 1A: Look and remove](steps/01a-look-and-remove.md) | Film Convers+, DTC baseline, amp check, remove the radio, read label and plug |
| [Step 1B: Resistance](steps/01b-resistance.md) | Ground, speaker, CAN-pair and SWC resistance on the car-side plug |
| [Step 1C: Voltage](steps/01c-voltage.md) | Voltage checks that confirm the CAN plug (D1), A15 battery-saver check |
| [Step 1D: CAN listen](steps/01d-can-listen.md) | Listen-only MM-CAN baseline with the radio unplugged: A9/A10 tap, bus and bitrate check, zero-transmit checks, unplugged scenarios |
| [Step 1E: CAN capture, radio fitted](steps/01e-y-harness-capture.md) | Capture the stock radio's CAN traffic, ordered scenarios 1-17, radio-on Quadlock readings (emulation stage A) |
| [Step 2: Bench faceplate](steps/02-bench-faceplate.md) | Faceplate teardown, powered bench session (desk-bus wake), ESP32 sampler, tapping rules, pinout and protocol (D3, F20); radio cavity measurements |
| [Step 3: Bench emulation](steps/03-bench-emulation.md) | Breadboard: drive the faceplate, Bluetooth, CAN rehearsal (stage B) |
| [Step 4: In-car integration](steps/04-in-car-integration.md) | Perfboard in the car, emulation stages C-F, call and drain tests |
| [Step 5: Audio and DSP](steps/05-audio-dsp.md) | DSP, amps, speakers, sub; 4 ch first, then active |
| [Step 6: Final PCB and polish](steps/06-final-pcb-polish.md) | Custom PCB in the radio cavity, features, insurer/syn |

## Car (what is in the Mondeo)

| Doc | What it holds |
|---|---|
| [Quadlock pinout](car/quadlock-pinout.md) | Full Mk4 pin table for blocks A/B/C (Mk4 FL colours, gauges, populated pins), connector and terminal part numbers, mating-part sources, design rules (A13, B2), known pin conflicts |
| [CAN bus](car/can-bus.md) | Radio on MM-CAN, bus table, terminators, A9/A10 tap point (OBD and CD-changer as reference), Mondeo Mk4 ID leads, Fiesta leads flagged as not matching, TWAI errata, sleep/wake |
| [Faceplate and display](car/faceplate-display.md) | Stock red display hijacked (F20), what is known about the display, radio internals (Galaxy 6000CD), probably-3.3 V logic, CAN dimming, driver-location fork, D3 options |
| [Radio variants and amp](car/radio-variants-and-amp.md) | CAN plug (D1), head unit part numbers and identification, factory amp (D2), fuses, antenna, BT module |

## Hardware (what we build with)

| Doc | What it holds |
|---|---|
| [Inventory](hardware/inventory.md) | Owned, ordered, still to buy, and decided against |
| [ESP32](hardware/esp32.md) | Why the classic ESP32, electrical limits, family table, boards in hand (esptool IDs), flashing, alternatives |
| [CAN transceiver](hardware/can-transceiver.md) | SN65HVD230 pins and electrical data, Rs listen-only mode, terminator check, listen-only guarantee, final-PCB transceiver candidates |
| [Level shifters](hardware/level-shifters.md) | TXS0108E data and limits, not for tapping a live link, button-PCB shifter choice (only if the faceplate is 5 V) |
| [Power](hardware/power.md) | What the car provides (A15, F21, grounds), power tree, 12 V stress levels, protection rules, wake/sleep (0x285, 15 min timeout, C21 tap), amp-remote sequencing |
| [Audio and DSP](hardware/audio-dsp.md) | I2S basics, channel limits, DSP board candidates and requirements, I2S clocking |
| [Speakers and sub](hardware/speakers-and-sub.md) | Stock Mk4 speaker fit (8 × 4 Ω, 165 mm, 4 ch), tweeter wiring, active channel plan, JBL CS1214 sealed sub |
| [Baseboard and final PCB](hardware/baseboard-pcb.md) | Final carrier PCB contents, radio-cavity mounting, why it is designed last |

## Firmware

| Doc | What it holds |
|---|---|
| [Firmware architecture](firmware/architecture.md) | ESP-IDF tasks, central state, modes, timing constraints |
| [Pin plan](firmware/pin-plan.md) | GPIO assignment proposal, restricted and strapping pins, ADC and MCLK limits, sniffer and faceplate-sampler wiring |
| [CAN sniffer spec](firmware/can-sniffer-spec.md) | Listen-only sniffer requirements (SLCAN 460800, probe RX GPIO33, 125k only, `bus_err` not `rx_err`), laptop side, desk tests, zero-transmit proof |
| [Bluetooth](firmware/bluetooth.md) | Profiles and libraries, call-quality risks, bench test plan |
| [Navigation prompts](firmware/navigation.md) | Turn-by-turn prompts from an Android app over BLE |

## Emulation

| Doc | What it holds |
|---|---|
| [Convers+ emulation](emulation/convers-plus-emulation.md) | Capture → diff → replay plan, Convers+ menu and text leads, capture scenarios, stages A-F (stage F BT-text limit), transmit rules |

## Logs (templates, fill in on the car or bench)

| Doc | What it holds |
|---|---|
| [Measurement log](logs/measurement-log.md) | Multimeter readings and observations for steps 1A-1C, radio-on readings (1E) |
| [CAN capture log](logs/can-capture-log.md) | meta.md template per capture, capture index, decoded IDs for this car |
| [Faceplate log](logs/faceplate-log.md) | Faceplate summary, connector pin table, signal captures, photos |

## Reference

| Doc | What it holds |
|---|---|
| [Glossary](reference/glossary.md) | Terms and abbreviations used in the docs |
| [Sources](reference/sources.md) | Every source URL with what it gave; provenance of these docs |
| [Legal notes (Denmark)](reference/legal-denmark.md) | Phone use, hands-free, syn/type approval, EMC (not legal advice) |
