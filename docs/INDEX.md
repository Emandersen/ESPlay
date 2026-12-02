# ESP32-hijack docs: index

The permanent source of truth for the Ford Mondeo Mk4 (2011/2012 Titanium, Denmark) radio hijack: keep the stock faceplate and buttons (the button PCB), gut the rest of the radio, and build an ESP32 (ESP-IDF) radio inside the radio cavity that also emulates the factory radio on MM-CAN (the radio's bus) for the Convers+ cluster.

**Start here:** [Overview](overview.md) → [Status](status.md) → [Safety](safety.md) → the current phase in the [Roadmap](steps/roadmap.md).

## Project

| Doc | What it holds |
|---|---|
| [Overview](overview.md) | Car facts, goal, target architecture, the three primary reverse-engineering unknowns, build staging |
| [Status](status.md) | Where the project is now, completed milestones, and remaining tasks |
| [Decisions](decisions.md) | Architecture and hardware decisions made so far, plus decisions still open |
| [Open questions and conflicts](open-questions.md) | Technical questions and source conflicts tracked across the build |
| [Safety rules](safety.md) | Car, multimeter, CAN bus and power safety; when to stop; undo order |
| [Working conventions](conventions.md) | Evidence labels, how docs are updated, and repository file layout |
| [Features](features.md) | Feature list ranked by value for effort |
| [Changelog](CHANGELOG.md) | Dated log of docs changes |

## Build and Probing Phases (in order)

| Doc | What it holds |
|---|---|
| [Roadmap](steps/roadmap.md) | Execution order, dependencies, status of every phase, probing sequence, and complete-before-gutting checklist |
| [Desk prep](steps/00-desk-prep.md) | Radio unlock code, fuses, soldering, terminator check, sniffer firmware, zero-transmit checks, sampler setup, and tools |
| [Vehicle inspection and radio removal](steps/01a-look-and-remove.md) | Film Convers+, DTC baseline, amplifier check, remove the radio, and inspect the label and Quadlock harness |
| [Harness resistance checks](steps/01b-resistance.md) | Ground, speaker, CAN-pair and steering-wheel control resistance on the car-side Quadlock plug |
| [Harness voltage checks](steps/01c-voltage.md) | Voltage checks confirming the CAN-type harness and A15 battery-saver behavior |
| [MM-CAN passive baseline](steps/01d-can-listen.md) | Listen-only MM-CAN baseline with the radio unplugged: A9/A10 tap, bus and bitrate verification, zero-transmit checks, and unplugged scenarios |
| [MM-CAN traffic capture](steps/01e-y-harness-capture.md) | Capture the stock radio's CAN traffic across ordered scenarios and record radio-on Quadlock measurements |
| [Faceplate teardown and J1 protocol decode](steps/02-bench-faceplate.md) | Faceplate teardown, powered probing session, ESP32 logic sampler, tapping rules, J1 pinout and protocol decode, and radio cavity measurements |
| [Bench faceplate and Bluetooth prototype](steps/03-bench-emulation.md) | Breadboard prototype: drive the stock faceplate from an ESP32, test Bluetooth audio and metadata, and rehearse CAN emulation |
| [In-car prototype integration](steps/04-in-car-integration.md) | Three-board prototype in the car, staged Convers+ CAN emulation, hands-free call testing, and parasitic drain verification |
| [Audio, DSP and amplifiers](steps/05-audio-dsp.md) | Digital Class-D DSP amplifiers, active door speakers, and trunk subwoofer integration |
| [Final 2-board PCBA and enclosure polish](steps/06-final-pcb-polish.md) | Custom 2-board PCBA stack inside the radio cavity, software features, and vehicle inspection notes |

## Car (what is in the Mondeo)

| Doc | What it holds |
|---|---|
| [Quadlock pinout](car/quadlock-pinout.md) | Full Mk4 pin table for blocks A/B/C (Mk4 FL colours, gauges, populated pins), connector and terminal part numbers, mating-part sources, design rules (A13, B2), and known pin conflicts |
| [CAN bus](car/can-bus.md) | Radio on MM-CAN, bus table, terminators, A9/A10 tap point (OBD and CD-changer as reference), Mondeo Mk4 ID leads, Fiesta leads flagged as not matching, TWAI errata, and sleep/wake behavior |
| [Faceplate and display](car/faceplate-display.md) | Driving the stock red segmented display, faceplate and main-board teardown findings, mixed 3.3 V / 5 V logic, CAN dimming, and decoded J1 protocols |
| [Radio variants and amp](car/radio-variants-and-amp.md) | CAN-type harness details, head unit part numbers and identification, factory amplifier check, fuses, antenna, and Bluetooth module |

## Hardware (what we build with)

| Doc | What it holds |
|---|---|
| [Inventory](hardware/inventory.md) | Owned, ordered, still to buy, and decided against |
| [ESP32](hardware/esp32.md) | Why the classic ESP32, electrical limits, family table, boards in hand (esptool IDs), flashing, and alternatives |
| [CAN transceiver](hardware/can-transceiver.md) | SN65HVD230 pins and electrical data, Rs listen-only mode, terminator check, listen-only guarantee, and final-PCB transceiver candidates |
| [Level shifters](hardware/level-shifters.md) | TXS0108E data and limits, why active shifters must not tap a live link, and why the faceplate needs no level shifting (it runs at 3.3 V) |
| [Power](hardware/power.md) | What the car provides (A15, F21, grounds), power tree, 12 V stress levels, protection rules, wake/sleep (`0x285`, 15 min timeout, C21 tap), and amp-remote sequencing |
| [Audio and DSP](hardware/audio-dsp.md) | All-digital `I²S + I²C` audio architecture on Main board (`TI TAS5830` 8-channel Class-D DSP amplifiers + `TI PCM5122` subwoofer DAC), channel limits, and clocking |
| [Speakers and sub](hardware/speakers-and-sub.md) | Stock Mk4 speaker fit (8 × 4 Ω, 165 mm, 4 ch), tweeter wiring, 8+1 active channel plan, and JBL CS1214 sealed subwoofer |
| [Baseboard and final PCB](hardware/baseboard-pcb.md) | Universal 2-Board PCBA stack contents, radio-cavity mounting, and why it is ordered after bench and cavity verification |
| [Prototype PCBs](hardware/prototype-pcbs.md) | The three prototype boards and the DAB+ board: mechanical stack, board-to-board cables, grounding, harnesses, manufacturing rules, KiCad netlists and the design review |
| [Power board](hardware/power-board.md) | Main board 2: protection, hot-swap limiter, two-phase boost, overvoltage latch, 5 V buck, connectors, start-up sequence, layout and bring-up |
| [Amplifier board](hardware/amplifier-board.md) | Main board 1: ESP32 #1 socket, four TAS5830, PCM5122, logic buffer, fan switch, connectors, heatsink, layout and bring-up |
| [Faceplate board](hardware/faceplate-board.md) | ESP32 #2 socket, TCAN1043H listen-only CAN, wake and stay-on, faceplate J1, backlight and B2 switches, car connector, layout |
| [DAB+ board](hardware/dab-board.md) | Separate shielded DAB+ receiver: what it needs, the J13 header, antenna choice and layout rules |
| [Power board notes](hardware/design-notes/power-board-notes.md) | Full engineering notes for Main board 2: requirements, every calculation, net list, complete parts list with order numbers, layout detail, decision log, open points and part research with sources |
| [Amplifier board notes](hardware/design-notes/amplifier-board-notes.md) | Full engineering notes for Main board 1: TAS5830, PCM5122, buffer, fan switch, DAB+ header, interference footprints, calculations, parts list, layout coordinates, register settings and part research |
| [Faceplate board notes](hardware/design-notes/faceplate-board-notes.md) | Full engineering notes for the Faceplate board: TCAN1043H-Q1, wake, faceplate J1, B2 and backlight switches, calculations, parts list, layout and part research |
| [Cables and harnesses](hardware/design-notes/cables-and-harnesses.md) | Every board-to-board cable and adapter harness pin by pin, Molex numbering, ground scheme, and the ESP32 dev-board header pinouts and socket maps |
| [Design review](hardware/design-notes/design-review.md) | Netlist review findings, second sources for all three boards, DAB+ interface notes, and the open items with their final status |

## Firmware

| Doc | What it holds |
|---|---|
| [Firmware architecture](firmware/architecture.md) | Dual-ESP32 modular split (`ESP32 #1` audio/Bluetooth core and `ESP32 #2` faceplate, CAN, and Wi-Fi/BLE DSP host), FreeRTOS tasks, central state, modes, and timing constraints |
| [Pin plan](firmware/pin-plan.md) | GPIO assignments for both ESP32s, restricted and strapping pins, ADC and MCLK limits, and CAN sniffer / faceplate sampler wiring |
| [CAN sniffer spec](firmware/can-sniffer-spec.md) | Listen-only sniffer requirements (SLCAN 460800, probe RX GPIO33, 125 kbps only, `bus_err` monitoring), desktop capture tools, desk soak tests, and zero-transmit proof |
| [Bluetooth](firmware/bluetooth.md) | Profiles and libraries, call-quality considerations, and bench test plan |
| [Navigation prompts](firmware/navigation.md) | Turn-by-turn prompts from an Android app over BLE |

## Emulation

| Doc | What it holds |
|---|---|
| [Convers+ emulation](emulation/convers-plus-emulation.md) | Capture → diff → replay methodology, Convers+ menu and text leads, capture scenarios, staged gates A–F, and strict transmit safety rules |

## Logs (measurements and captures from the car and bench)

| Doc | What it holds |
|---|---|
| [Measurement log](logs/measurement-log.md) | Multimeter readings and vehicle inspection observations, plus radio-on Quadlock checks |
| [CAN capture log](logs/can-capture-log.md) | `meta.md` template per capture, capture index, and decoded CAN IDs for this car |
| [Faceplate log](logs/faceplate-log.md) | Faceplate teardown summary, 14-pin J1 connector table, 187 in-car logic analyzer captures, decoded protocols, and reference photos |

## Reference

| Doc | What it holds |
|---|---|
| [Glossary](reference/glossary.md) | Terms and abbreviations used across the documentation |
| [Sources](reference/sources.md) | Every source URL with what it contributed and documentation provenance |
| [Legal notes (Denmark)](reference/legal-denmark.md) | Phone use, hands-free rules, vehicle inspection (syn) / type approval, and EMC notes (not legal advice) |
