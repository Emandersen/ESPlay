# Faceplate log

[Index](../INDEX.md) · Filled in [step 2](../steps/02-bench-faceplate.md) · See also: [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md)

## Summary

| Field | Value |
|---|---|
| Radio Ford part number / date code | |
| Variant (6000CD square/oval, Sony, nav); expected 6000CD BS7T-18C815-AD, oval | |
| Display type (LCD / VFD), segmented or dot-matrix (K11), colour | Red; **looks black when off** [M, owner 2026-11-25]. LCD / VFD / LED not yet known. The display PCB side can't be reached without forcing the board out (owner: not done) |
| Characters / icons available | |
| Driver chip(s) and markings (photo) | **IC1 = Freescale MC68HRC908JL3E** (marking `MC68HRC98JL3E / CDWE / 2L19ECTGZ1051`), 28-pin SOIC, RC-oscillator variant [M, photo 2026-11-25; part decoded per [NXP fact sheet](https://NXP.com/docs/en/fact-sheet/908JK1JK3JL3F.pdf)]. 8-bit HC08 MCU, 4 KB flash, 128 B RAM, 23 I/O, 12-ch ADC, 7 KBI pins, 2-ch timer, **no UART/SPI/I2C hardware, no LCD driver**, runs at 5 V (8 MHz) or 3 V (4 MHz) [S, [MC68HC908JL3E Family Data Sheet Rev. 4](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf)]. **No other chip on the visible side of the board** [M, owner]; the display side was not inspected |
| Driver on faceplate or main board | Neither: no driver chip on the faceplate or main-board PCBs (both sides photographed) [M, photos 2026-11-26]. The display is a **separate 6-pin module** (`VP7S7F-ASY105A-AB`) connecting at 6 pads by R181 (pad 1 nearest R181, pad 2 = GND [M]); driver probably inside the module [I]. Display pad map [M, display removed, unpowered]: **1 = 3** (joined, ~1 Ω) → **IC1 pin 16 (PTD0/ADC11) via ~1 kΩ** (20k range; diode mode ~990 mV; ~1.9 V one way to GND, OL the other); **2 GND**; **4 = J1 12 via ~150 Ω**; **5 = J1 11 via ~150 Ω**; **6 = unknown** (no low reading to GND, J1 3/5-8, any IC1 leg or Q3/Q103/Q104/Q171; no diode reading to GND). Meaning [I]: 1/3 = a display control/sense line from IC1 (PTD0 is I/O or ADC per the [datasheet](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf) pin table) — the ~1.9 V is probably IC1's protection diodes seen through 1 kΩ; 6 = probably display supply or backlight fed through a part not yet probed. J1 pins 3 and 5-8 do not reach the pads at 200 Ω [M]. No chip or blob visible on the display module [M, owner]. Two signal lines suggest a 2-wire serial link (clock + data) to a driver inside the module [I] |
| Faceplate has its own microcontroller? | **Yes: IC1** (above). Probably keys/encoder/LEDs and a software serial link to the main board over pins 4, 9, 10, 13 [I] |
| Connector type (FFC / FPC / board-to-board / wires), pin count, pitch (mm, calipers) | White SMD header, **14 contacts in one row**, solder tails alternating front/back [M, photo]; pitch not measured (≈1.25 mm guess [U]). Pin 1 = end nearest IC1. Main-board side: **14-wire grey ribbon, red = pin 1, straight-through** (ribbon pins 1, 2, 14 ~1 Ω to main-board GND; pin 3 ~4.2 kΩ to GND both ways) [M, 2026-11-26] |
| Logic level (3.3 V / 5 V); expected 3.3 V [I] | **Mixed 3.3 V / 5 V [M, 2026-11-27]:** J1-3 (IC1 pin 7), J1-6 and J1-7 read **3.06–3.09 V** steady; J1-13 (IC1 IRQ, driven by main board V850) reads **3.3 V**; but display lines **J1-11, 12** and IC1 lines **J1-9, 10** idle at **4.9 V** (and **J1-4** at **4.3 V**), so 5 of the 6 data lines are **5 V logic** (require 10k/20k voltage dividers to ESP32; J1-13 uses 10 kΩ series only). (Note: J1-8 `red-up` tap wire detached before measurement, so whether J1-8 carries a 5 V rail is still [U]) |
| Supplies needed (V, mA) | J1-3 = **3.07 V** steady; J1-6 = **3.07–3.09 V** steady; J1-7 = **3.06–3.07 V** steady; J1-5 = **12.05 V** (lights off) / **11.49 V** (lights on, dim max) / **11.55 V** (lights on, dim min) [M, 2026-11-27]; J1-8 unmeasured (tap wire detached) [U] |
| Backlight type (LED/bulb) and supply | |
| Buttons: matrix / ladder / serial from a faceplate MCU | |
| Knobs: rotary encoders (A/B) or pots | |
| Wakes on bench without CAN? (if yes, the desk-bus replay is skipped, [Q23](../open-questions.md#questions)) | |
| Bench wake: which of this car's captured frames were replayed (capture folder, IDs, rates) | |
| Radio info shown by presets 1+6 (part number, firmware, serial) | |
| Protocol (SPI / I2C / custom), clock rate | |
| Radio cavity: width, height, depth, cage tabs, mounting points, usable space behind the faceplate ([Q30](../open-questions.md#questions)) | |

## Connector pin table

Fill V powered and the DMM class **before** attaching any ESP32 wire ([step 2](../steps/02-bench-faceplate.md#powered-bench-session-before-gutting)). Classes [I]: supply/idle logic, raw LCD drive (steady fraction), active data/clock, 5 V (divider), LED rail 8-14 V, VFD 20-35 V (never connect).

Unpowered continuity map, owner 2026-11-25/26, faceplate only (radio main board intact, kept). Pin 1 = the connector end nearest IC1. Resistance on the 200 / 2000 / 20k ranges (lead resistance ≈ 0.9 Ω); "diode" = diode test, red on pin 1 (GND), black on the pin, reading in mV, then swapped. IC1 pin names from the [datasheet, Fig. 1-2](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf) [S]. Meanings are [I] until the powered session.

| Pin | Function (guess → confirmed) | V unpowered | V powered | DMM class | Ω to GND | Connects to | Tap (series R / divider / none) | Signal (file, level, rate) | Label |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **GND** | 0 V | 0 V | GND | 1.0 Ω | IC1 pin 3 (VSS), 1.0 Ω; common with radio metal frame [M] | Common GND (via 2/14/frame) | | [M] |
| 2 | **GND** | 0 V | 0 V | GND | 0.9 Ω | IC1 pin 3 (VSS), 0.9 Ω; **same GND as radio metal frame/chassis [M, 2026-11-27]** | Common GND (no R) | | [M] |
| 3 | **IC1 supply** (3.07 V confirmed) | 0 V | **3.07 V** (off / max / min) | Steady supply (~3.1 V) | ~4.2 kΩ (ribbon attached) | IC1 pin 7 (VDD), 3.2 Ω (≈2 Ω above leads: small series R or ferrite [I]) | none (supply) | | [M] |
| 4 | Signal IC1 ↔ main board [I] | 0 V | **4.3 V** | 5 V-class idle logic | OL | IC1 pin 15 (PTB4/ADC4) via **1 kΩ** | **10 kΩ / 20 kΩ divider** → GPIO36 | | [M] |
| 5 | **~12 V power / backlight rail** [M] | 0 V | **12.05 V** (lights off) / **11.49 V** (dim max) / **11.55 V** (dim min) | 8–14 V rail (never connect) | OL | Not IC1 (OL on all 28 legs, 20k); not joined to 6/7/8; diode OL both ways | **none (12 V — do not connect)** | | [M] |
| 6 | **~3.1 V steady rail** [M] | 0 V | **3.07 V** (off) / **3.07 V** (max) / **3.09 V** (min) | Steady supply (~3.1 V) | OL | Same as pin 5 | none (supply) | | [M] |
| 7 | **~3.1 V steady rail** [M] | 0 V | **3.06 V** (off) / **3.07 V** (max) / **3.07 V** (min) | Steady supply (~3.1 V) | OL | Same as pin 5 | none (supply) | | [M] |
| 8 | Display / 5 V line? (tap wire detached before measurement) [U] | 0 V | not measured (tap detached) [U] | [U] | OL | Same as pin 5 | none | | [M/U] |
| 9 | Signal IC1 ↔ main board (interrupt-capable) [I] | 0 V | **4.9 V** | 5 V idle logic | OL | IC1 pin 2 (PTA0/KBI0) via **150 Ω** | **10 kΩ / 20 kΩ divider** → GPIO39 | | [M] |
| 10 | Signal IC1 ↔ main board [I] | 0 V | **4.9 V** | 5 V idle logic | OL | IC1 pin 12 (PTB5/ADC5) via **150 Ω** | **10 kΩ / 20 kΩ divider** → GPIO32 | | [M] |
| 11 | **Display signal** → display pad 5 via ~150 Ω (R181/R182) [M] | 0 V | **4.9 V** (jumps on key/dial activity) | Active 5 V data/clock | OL | Not IC1; diode 1058 mV (GND→pin), OL swapped; **~150 Ω to display pad 5** | **10 kΩ / 20 kΩ divider** → GPIO34 | | [M] |
| 12 | **Display signal** → display pad 4 via ~150 Ω (R181/R182) [M] | 0 V | **4.9 V** (jumps on key/dial activity) | Active 5 V data/clock | OL | Not IC1; diode 1196 mV, OL swapped; **~150 Ω to display pad 4** | **10 kΩ / 20 kΩ divider** → GPIO35 | | [M] |
| 13 | Main board → IC1 interrupt ("data coming"/wake) [I] | 0 V | **3.3 V** | 3.3 V idle logic | OL | IC1 pin 1 (IRQ) via **1 kΩ** | **10 kΩ series only** → GPIO25 | | [M] |
| 14 | **GND** | 0 V | 0 V | GND | 0.9 Ω | IC1 pin 3 (VSS), 0.9 Ω | Common GND (no R) | | [M] |

## J1 tap wires (2026-11-26) & 4-wire probing harness (2026-11-28)

Dupont leads soldered on faceplate J1, top side (**male Dupont pins `♂` at the free ends** [M]); pin 1 not wired (same GND as 2, 14, and the radio's metal frame/chassis [M]). Same-colour pairs: the even pin (12, 8) is the wire pointing towards the larger side of the PCB. Unpowered checks (200 Ω): each wire ↔ its pin ~1 Ω, all neighbours OL, all signals ↔ GND OL, 14 ↔ 2 ~1 Ω, blue ↔ blue and red ↔ red OL — **39/39 passed** [M]. Note: J1-8 (`red-up`) detached at its J1 solder joint before the 2026-11-27 car session and was removed to prevent shorts.

| J1 pin | Wire (male `♂` end) | Measured V (2026-11-27) [M] | Use in the in-car session |
|---|---|---|---|
| 14, 2 | black | 0 V (same GND as metal radio frame) | GND (no resistor) |
| 13 | orange | **3.3 V** | ESP32 `GPIO 25` (`pin5`) via **10 kΩ inline only** |
| 12 | blue (points up) | **4.9 V** (jumps on key/dial) | ESP32 via **10k/20k divider** — display pad 4 |
| 11 | blue | **4.9 V** (jumps on key/dial) | ESP32 via **10k/20k divider** — display pad 5 |
| 10 | yellow | **4.9 V** | ESP32 via **10k/20k divider** — IC1 PTB5 |
| 9 | white | **4.9 V** | ESP32 via **10k/20k divider** — IC1 PTA0/KBI0 |
| 8 | red (points up) | detached before measurement [U] | skipped |
| 7 | red | **3.06–3.07 V** steady (off/max/min) | power rail (do not connect to ESP32) |
| 6 | green | **3.07–3.09 V** steady (off/max/min) | power rail (do not connect to ESP32) |
| 5 | grey | **12.05 V** (off) / **11.49 V** (max) / **11.55 V** (min) | **~12 V rail — never connect to ESP32** |
| 4 | brown | **4.3 V** | ESP32 via **10k/20k divider** — IC1 PTB4 |
| 3 | purple | **3.07 V** steady (off/max/min) | IC1 VDD supply (do not connect to ESP32) |

### 4-wire soldered `♀ ↔ ♀` probing harness (2026-11-28) [M]

Because both the J1 tap wires and the ESP32 dev-board headers have **male pins (`♂`)** and 9× `10 kΩ` resistors were on hand, a reusable **4-wire Female-to-Female (`♀ ↔ ♀`) probing harness** was soldered and verified on the desk using **7× `10 kΩ` resistors** (leaving 2 spares) — **9/9 ohm checks passed** [M, 2026-11-28]:

| Harness wire (`♀ ↔ ♀`) | Circuit | Desk DMM readings [M] | ESP32 `♀` end ( stays connected) | Radio J1 `♀` end (3-run plan in car) |
|---|---|---|---|---|
| **Divider A (`Purple`)** | `10 kΩ` inline + `2× 10 kΩ` (`20 kΩ`) to `Black GND` | Inline = **8.7 kΩ**; **Taped ESP32 `♀` → GND = 19.6 kΩ**; **Untaped J1 `♀` → GND = 31 kΩ** | **Taped `♀`** → **`GPIO 34`** (`pin0`) | **Untaped `♀`** → Run A: `J1-11 (Blue)` · Run B: `J1-9 (White)` · Run C: `J1-4 (Brown)` |
| **Divider B (`Yellow`)** | `10 kΩ` inline + `2× 10 kΩ` (`20 kΩ`) to `Black GND` | Inline = **9.4 kΩ**; **Taped ESP32 `♀` → GND = 19.6 kΩ**; **Untaped J1 `♀` → GND = 29.5 kΩ** | **Taped `♀`** → **`GPIO 35`** (`pin1`) | **Untaped `♀`** → Run A: `J1-12 (Blue-up)` · Run B: `J1-10 (Yellow)` · Run C: `J1-9 (White)` |
| **3.3 V Line (`Orange`)** | `10 kΩ` inline only (no GND leg) | Inline = **9.1 kΩ**; to GND = **OL** | **`GPIO 25`** (`pin5`) | **`J1-13 (Orange)`** (stays connected for all runs) |
| **Common GND (`Black`)** | `0 Ω` straight through + catches both `20 kΩ` pull-downs | End-to-end = **1.1 Ω** | **`ESP32 GND`** | **`J1-2` or `J1-14 (Black)`** (stays connected for all runs) |

## Signal captures

Method ([Q29](../open-questions.md#questions), answered 2026-11-25; no logic analyser, [F16](../decisions.md#made)): an ESP32 as a sampler with the **ok-home/logic_analyzer** ESP-IDF component (16 ch, up to 40 MHz, about 50 000 samples, so set a trigger [S, [README](https://github.com/ok-home/logic_analyzer)]), files opened in PulseView; plus the ESP32's own **UART RX** for long streams if the link is UART. Never through the TXS0108E.

| File (.bin / .sr / UART log) | Action (boot, key, knob, text change, dimming replay) | Lines captured | Tool / sample rate / trigger | Notes |
|---|---|---|---|---|
| | | | | |

## Photos

| File | What |
|---|---|
| [faceplate-rear-shield-window-ic1-connector.jpg](../hardware/photos/faceplate-rear-shield-window-ic1-connector.jpg) | Faceplate PCB rear through the shield window (shield stamped VP7S7F-18923-BC): IC1, 47 µF/16 V cap, RN2/RN3, 14-pin connector |
| [faceplate-ic1-mc68hrc908jl3e.jpg](../hardware/photos/faceplate-ic1-mc68hrc908jl3e.jpg) | IC1 marking close-up, MC68HRC98JL3E |
| [faceplate-14pin-connector.jpg](../hardware/photos/faceplate-14pin-connector.jpg) | 14-pin connector side view (Q3, R24, C160, R160 nearby) |
| [faceplate-back-j1-14pin.jpg](../hardware/photos/faceplate-back-j1-14pin.jpg) | Back side: J1 14-pin connector, transistors Q3/Q103/Q104/Q171, spring contacts (2026-11-26) |
| [faceplate-back-ic1-transistors.jpg](../hardware/photos/faceplate-back-ic1-transistors.jpg) | Back side: IC1, test points TP300-TP308, CL1 pads, transistor group (2026-11-26) |
| [faceplate-back-ic1-lower.jpg](../hardware/photos/faceplate-back-ic1-lower.jpg) | Back side: IC1 and lower area, key-switch row (2026-11-26) |
| [faceplate-back-upper-label.jpg](../hardware/photos/faceplate-back-upper-label.jpg) | Back side: upper area, key switches, J1 top (2026-11-26) |
| [display-module-back-6pin.jpg](../hardware/photos/display-module-back-6pin.jpg) | Display module, back: white housing, 6 pins at one end (2026-11-26) |
| [display-module-label-vp7s7f-asy105a-ab.jpg](../hardware/photos/display-module-label-vp7s7f-asy105a-ab.jpg) | Display frame print MAJ050T001A M11G28704 VP7S7F-ASY105A-AB |
| [display-module-housing-yh-bl06083.jpg](../hardware/photos/display-module-housing-yh-bl06083.jpg) | Housing moulding P9384 YH-BL06083 4 / MAKROLON 2858 |
| [faceplate-j1-connection-diagram.svg](../hardware/photos/faceplate-j1-connection-diagram.svg) | Diagram: main board ↔ J1 ↔ IC1 / display pads (2026-11-26) |
| [faceplate-back-j1-annotated.jpg](../hardware/photos/faceplate-back-j1-annotated.jpg) | Annotated: J1 pin ends, transistors, dial contacts, holder springs, CL1, IC1 |
| [faceplate-back-display-annotated.jpg](../hardware/photos/faceplate-back-display-annotated.jpg) | Annotated: IC1, display pads (pad 1), R181/R182, test points |
| [display-module-annotated.jpg](../hardware/photos/display-module-annotated.jpg) | Annotated: display module, 6 pins |
| [mainboard-ic900-closeup-annotated.jpg](../hardware/photos/mainboard-ic900-closeup-annotated.jpg) | Annotated: IC900 / Y900 / J602 / IC701 |
| [mainboard-underside-ribbon-annotated.jpg](../hardware/photos/mainboard-underside-ribbon-annotated.jpg) | Annotated: main-board underside, ribbon socket legs |
| [mainboard-underside-ribbon-socket.jpg](../hardware/photos/mainboard-underside-ribbon-socket.jpg), [-top](../hardware/photos/mainboard-underside-top.jpg), [-centre](../hardware/photos/mainboard-underside-centre.jpg), [-bottom-ribbon](../hardware/photos/mainboard-underside-bottom-ribbon.jpg), [-upper-left](../hardware/photos/mainboard-underside-upper-left.jpg) | Main board underside, unannotated originals |
| [faceplate-label-is3911ab02989.jpg](../hardware/photos/faceplate-label-is3911ab02989.jpg) | Label BC1: IS3911AB02989 "Island Bezel Satin" (2026-11-26) |
