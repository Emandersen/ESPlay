# Decisions

[Index](INDEX.md) · See also: [Open questions](open-questions.md) · [Overview](overview.md)

## Made

Treat these as fixed unless the owner changes them.

| # | Decision | Why / notes | Where |
|---|---|---|---|
| F1 | Keep stock faceplate, display, buttons, knobs, cover; everything else in the radio goes | Stock look | [Overview](overview.md) |
| F2 | ESP32 **emulates the factory radio on MM-CAN** (the radio's bus, A9/A10) so Convers+ keeps working | Added 2026-11-16; replaces "accept the loss". Bus name corrected from "MS-CAN" on 2026-11-24 (Mk4 sources: the radio is on MM-CAN [S, community]) | [Convers+ emulation](emulation/convers-plus-emulation.md) |
| F3 | Main MCU: **classic ESP32** (WROOM-32E / WROVER-E family) | Only mature chip with Classic Bluetooth (A2DP + HFP) | [ESP32](hardware/esp32.md) |
| F4 | Bought **one** extra board: ESP32 TypeC CH340C 30-pin (ZAVE store); PSRAM none expected (D0WD chip), not verified | PSRAM not needed to start; the PCB can add it later | [Inventory](hardware/inventory.md) |
| F5 | ESP32 powered from the laptop (on battery) during probing, ground tied to car ground | No 12 V converter needed for probing | [Step 1D](steps/01d-can-listen.md) |
| F6 | Probe with multimeter test leads and Dupont pins; **back-probing allowed**: Dupont pins slid in from the wire side of a connector, no force (owner, 2026-11-25; the old "no back-probe pins" only meant none were bought) | Owner's choice; don't force probes | [Safety](safety.md) |
| F7 | No HS-CAN, no second CAN controller for now; one TWAI on the radio's **MM-CAN** only | The radio lives on MM-CAN [S, community] (125 kbps like MS-CAN; corrected 2026-11-24) | [CAN bus](car/can-bus.md) |
| F8 | Staging: breadboard (bench) → soldered perfboard (car) → **fully custom PCB** last | Learn first, design last | [Overview](overview.md#build-staging), [Baseboard](hardware/baseboard-pcb.md) |
| F9 | Final PCB is a carrier/baseboard: power input, protection, buck, filters, CAN transceiver, level shifting, faceplate connector, socket for the ESP32 (dev board or bare module on breakout), 6-pin flash header with EN/BOOT buttons | Replaces separate buck modules | [Baseboard](hardware/baseboard-pcb.md) |
| F10 | Flashing on the final board via a header (USB-UART adapter, or another ESP32 dev board with its own chip held in reset), no USB chip on the baseboard; OTA later | Simpler board | [ESP32](hardware/esp32.md#flashing) |
| F11 | Will not design a custom ADAU1452 board; any ADAU DSP is a finished board plugged onto the PCB via connectors | Too complex | [Audio and DSP](hardware/audio-dsp.md) |
| F12 | All speakers active in the end state (no passive crossovers), 6 channels plus 1 mono sub; DSP/tuning before the amps, amps just amplify | Owner's goal | [Speakers and sub](hardware/speakers-and-sub.md) |
| F13 | Sub: JBL CS1214 12" (250 W RMS), sealed box rebuilt from the wood of the existing ported box, near-flush in the rear wheel-arch area of the estate | Owner's plan | [Speakers and sub](hardware/speakers-and-sub.md) |
| F14 | ELM327 clone is for general car work: read/clear codes, baseline before and after radio removal | Not a project tool beyond that | [Step 1A](steps/01a-look-and-remove.md) |
| F15 | CAN modules soldered pins-up for Dupont wiring (prototype only) | Fine for probing | [CAN transceiver](hardware/can-transceiver.md) |
| F16 | **No logic analyser, permanently.** Not bought and will not be bought (owner, stated 2026-11-24; confirmed final 2026-11-24). Do not propose buying one. Supersedes the "24 MHz logic analyser, still to buy" item in the source catalog | Faceplate capture instead: an owned ESP32 as a sampler (Q29, answered 2026-11-25) | [Q29](open-questions.md#questions), [Step 2](steps/02-bench-faceplate.md) |
| F17 | Firmware in **ESP-IDF** (C/C++), **no Rust**, **no Arduino, also not for bench tests**. **Classic ESP32 only for now** | Owner's choice (stated 2026-11-24); bench-test part answered 2026-11-24 (Q32, resolves K3). ESP32-S3 mentions elsewhere (D6, D7) are later options, not current work | [Firmware architecture](firmware/architecture.md), [Q32](open-questions.md#questions) |
| F18 | **Everything is removed from the stock radio except the button PCB** (the faceplate); the DIY PCB is **mounted inside the radio cavity**, behind the stock faceplate | Owner's plan (stated 2026-11-24); mounting answered 2026-11-24 (Q30, resolves K4). Replaces "built on the radio's bottom baseplate" | [Baseboard](hardware/baseboard-pcb.md#where-it-lives), [Q30](open-questions.md#questions) |
| F19 | **Desk-bus transmit allowed before stage C.** The "transmits nothing until stage C" rule covers the **car's** bus only; an isolated desk bus (ESP32s + transceivers, 120 Ω each end, no car connected) may carry transmit tests (step 0, stage B) | Owner (stated 2026-11-24); resolves Q31/K2 | [Safety](safety.md), [Emulation stages](emulation/convers-plus-emulation.md#staged-gates), [Q31](open-questions.md#questions) |
| F20 | **Hijack the original red display (a must).** No TFT or other replacement display. The ESP32 drives the stock display; its protocol is decoded in [step 2](steps/02-bench-faceplate.md) from captures of the live link (radio powered, before gutting) | Owner (stated 2026-11-25). Supersedes the colour-TFT replacement idea recorded in the separate fordESP repo (owner idea of 2026-11-06), which was never part of these docs ([K24](open-questions.md#conflicts-between-sources)). Sharpens F1 | [Faceplate](car/faceplate-display.md), [Step 2](steps/02-bench-faceplate.md), [Inventory](hardware/inventory.md#decided-against--skipped) |

## Open

The car or the bench decides these.

| # | Decision | Decided by | Outcomes |
|---|---|---|---|
| D1 | Resistive vs CAN radio plug | **Source answer: CAN plug** (A14/A16 not populated on the Mondeo Mk4; ignition MM 0x285, illumination 0x287/0x289; SWC still a B6/B8 ladder) [S, community, [Radio variants and amp](car/radio-variants-and-amp.md#resistive-vs-can-plug-d1)]. [Step 1C](steps/01c-voltage.md) confirms by measurement (A16 0 V with ignition on); then move to "Made" | Expected: decode ignition and dimming from CAN, ADC on the SWC ladder, optional C21 pin 17 ignition tap; wake design in [Power](hardware/power.md#wake-and-sleep) |
| D2 | Factory amp present? | [Step 1A](steps/01a-look-and-remove.md) check under the light switch / OBD compartment and the boot fuse FC9; [1B](steps/01b-resistance.md) speaker ohms (3-6 Ω). Expected: **none** on a 6000CD car (the only FL factory amp is the PSS amp) [S/I] | Bypass or feed it; speaker wiring plan |
| D3 | Faceplate protocol speed and driver location (the ESP32 drives the stock display either way, [F20](#made)) | [Step 2](steps/02-bench-faceplate.md) teardown + signal capture (capture method: ESP32 sampler, [Q29](open-questions.md#questions)) | ESP32 alone, or a second MCU for the faceplate (second ESP32 over UART; Pico 2 only if timing needs PIO) |
| D4 | Call quality on one ESP32 | [Step 4](steps/04-in-car-integration.md) road test | Stay single chip, or add a Bluetooth module with DSP (BM83/QCC class) |
| D5 | How far Convers+ emulation gets | Emulation stages B to F. Stage F is limited: Convers+ reportedly shows no BT track text, only MP3 (CD/USB) text [S, MH] | Full source + text, or interim presence-only / source-only |
| D6 | Audio chain | Budget and [step 5](steps/05-audio-dsp.md) | (a) 4 ch first: ADAU1701 board (only with a valid clocking scheme, [Audio and DSP](hardware/audio-dsp.md#clocking-who-is-i2s-master)) or I2S DACs, stock 4 speaker pairs; (b) ADAU1452 + CS42448/AD1938 board, 8 out (cheap AliExpress boards about DKK 180-190 + shipping, quality mixed); (c) second ESP32 (S3) doing software DSP into DACs (clock sync is the main risk; later option, F17). Leaning: start at 4 ch, upgrade to 8 |
| D7 | One ESP32 or two on the final board | D3 + D4 + CPU/heap measurements in [step 3](steps/03-bench-emulation.md) | One classic ESP32 does BT + CAN + faceplate, or split BT/audio from CAN/faceplate over UART |
| D8 | Mic: reuse factory mic (C12) or new | [Step 1C](steps/01c-voltage.md) bias check, mic location. With loop plug 8G9T-14N000-CB (6000CD, no BT) the roof mic does not reach C10/C12 [S, community] | Factory electret with bias, or a new mic: INMP441 I2S (**omnidirectional** [S, secondary]) or MAX9814 analog with a directional capsule (still to be chosen [U]) |

When a decision is made, move it to "Made" with the date and a link to the evidence in the [logs](logs/measurement-log.md).
