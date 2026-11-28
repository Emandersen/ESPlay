# Faceplate log

[Index](../INDEX.md) · Filled in [step 2](../steps/02-bench-faceplate.md) · See also: [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md)

## Summary

| Field | Value |
|---|---|
| Radio Ford part number / date code | **Visteon `BS7T-18C815-AF`**, serial **`V014474`**, dealer-fit `30.11.2011`, code **`6701`** [M, 2026-11-25] |
| Variant (6000CD square/oval, Sony, nav); expected 6000CD BS7T-18C815-AD, oval | **6000 CD oval** (faceplate PCB `IS3911AB02989` "Island Bezel Satin", main board `VPAELF-14A608-AD / PWB17133`) [M] |
| Display type (LCD / VFD), segmented or dot-matrix (K11), colour | **Red transmissive segmented LCD** (`VP7S7F-ASY105A-AB` / `MAJ050T001A`), **looks black when off** [M, 2026-11-25/28]. **Resolves [K11](../open-questions.md#conflicts-between-sources):** segmented (not dot-matrix) |
| Characters / icons available | **11× 14-segment alphanumeric starburst character cells** on the left + **4-digit 7-segment clock** on the right + status icons (colon `:`, decimal points, CD/phone/traffic indicators) [M, photos + Run A captures 2026-11-28] |
| Driver chip(s) and markings (photo) | **IC1 = Freescale MC68HRC908JL3E** (marking `MC68HRC98JL3E / CDWE / 2L19ECTGZ1051`), 28-pin SOIC, RC-oscillator variant [M, photo 2026-11-25; part decoded per [NXP fact sheet](https://NXP.com/docs/en/fact-sheet/908JK1JK3JL3F.pdf)]. 8-bit HC08 MCU, 4 KB flash, 128 B RAM, 23 I/O, 12-ch ADC, 7 KBI pins, 2-ch timer, **no UART/SPI/I2C hardware, no LCD driver**, runs at 5 V (8 MHz) or 3 V (4 MHz) [S, [MC68HC908JL3E Family Data Sheet Rev. 4](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf)]. **No other chip on the visible side of the board** [M, owner] |
| Driver on faceplate or main board | **Inside the removable 6-pin display module (`VP7S7F-ASY105A-AB`)**: responds at **7-bit I²C address `0x38` (`0x70` Write)** with exact **NXP `PCF8576C` / `PCA8576C` / `PCF85176` universal 40×4 LCD segment driver** command framing (`70-80-C8-80-00-80-E0-80-F8-80-F0-40` + 40 segment bytes) [M, 2026-11-28] [S, NXP PCF8576C datasheet]. Display pad map [M, display removed, unpowered]: **1 = 3** (joined, ~1 Ω) → **IC1 pin 16 (PTD0/ADC11) via ~1 kΩ** (display backlight/control from IC1 [I]); **2 = GND**; **4 = J1-12 (`SCL`) via ~150 Ω (`R182`)**; **5 = J1-11 (`SDA`) via ~150 Ω (`R181`)**; **6 = backlight/supply** (fed from J1 power rails via faceplate transistors) [M/I] |
| Faceplate has its own microcontroller? | **Yes: IC1 (`MC68HRC908JL3E`)**. Scans all **25 pushbuttons** and drives **button + display backlight PWM**, talking to the main board over a **`~2.4 kHz` software I²C link on `J1-9 (SDA)` and `J1-10 (SCL)`** plus active-LOW **`J1-13 (IRQ)`** [M, 2026-11-28] |
| Connector type (FFC / FPC / board-to-board / wires), pin count, pitch (mm, calipers) | White SMD header, **14 contacts in one row**, solder tails alternating front/back [M, photo]; pitch not measured (≈1.25 mm guess [U]). Pin 1 = end nearest IC1. Main-board side: **14-wire grey ribbon, red = pin 1, straight-through** (ribbon pins 1, 2, 14 ~1 Ω to main-board GND; pin 3 ~4.2 kΩ to GND both ways) [M, 2026-11-26] |
| Logic level (3.3 V / 5 V); expected 3.3 V [I] | **Mixed 3.3 V / 5 V [M, 2026-11-27/28]:** `J1-3` (IC1 VDD), `J1-6` (Encoder A) and `J1-7` (Encoder B) read **3.06–3.09 V**; `J1-13` (IC1 IRQ, driven by main board V850) reads **3.3 V**; display I²C lines **`J1-11 (SDA)`, `J1-12 (SCL)`** and IC1 I²C lines **`J1-9 (SDA)`, `J1-10 (SCL)`** idle at **4.9 V** (and **`J1-4`** at **4.3 V** steady HIGH) |
| Supplies needed (V, mA) | **J1-3** = **3.07 V** steady (IC1 VDD supply); **J1-5** = **12.05 V** (lights off) / **11.49 V** (lights on, dim max) / **11.55 V** (lights on, dim min) (~12 V LED backlight supply rail) [M, 2026-11-27] |
| Backlight type (LED/bulb) and supply | **Green LEDs behind buttons + red LED backlight behind display**, powered from **`J1-5` (~12 V rail)** and PWM-dimmed by **`IC1`** in response to 6-byte main-board command **`81-50-<DispPWM>-<BtnPWM>-<State>-<Chk>`** on `J1-9/10` (`0x1E, 0x64` lights off; `0x05..0x0C, 0x12..0x2A` across dimmer wheel sweep; state `0x1F` = ON, `0x13` = OFF/standby) [M, 2026-11-28] |
| Buttons: matrix / ladder / serial from a faceplate MCU | **25 pushbuttons scanned by `IC1` and sent over `J1-9 (SDA)` / `J1-10 (SCL)` (`~2.4 kHz` I²C)**: 24 matrix buttons map to unique single bits in **`80-40-<B0>-<B1>-<B2>-<Chk>`** (`Chk = (0x40+B0+B1+B2)&0xFF`), **`EJECT`** sends **`80-43-00-00-00-43`**, and button release sends **`80-40-00-00-00-40`**; main board ACKs with **`81-70-00-00-00-70`** after pulling `J1-13 (IRQ)` LOW [M, 2026-11-28] |
| Knobs: rotary encoders (A/B) or pots | **Direct mechanical quadrature rotary encoder (bypasses `IC1`)**: **Phase A = `J1-6 (Green)`**, **Phase B = `J1-7 (Red)`** (`3.07 V` weak pull-ups on main board, switch to GND for `12–24 ms` per detent when spun) [M, 2026-11-28]; **Push switch (`ON/OFF`) = `J1-8 (Red-up)`** [I] |
| Wakes on bench without CAN? (if yes, the desk-bus replay is skipped, [Q23](../open-questions.md#questions)) | Bypassed by the in-car powered faceplate session (2026-11-27/28); after unplugging the J1 ribbon from the main board, the faceplate itself has no CAN connection and is powered/driven directly on J1 |
| Bench wake: which of this car's captured frames were replayed (capture folder, IDs, rates) | N/A (woken in-car by the real cluster with nothing transmitted, 2026-11-27/28) |
| Radio info shown by presets 1+6 (part number, firmware, serial) | Shown in [Measurement log](measurement-log.md#observations-step-1a) (`BS7T-18C815-AF`, serial `V014474`, 10 photos in `docs/hardware/photos/`) [M, 2026-11-25] |
| Protocol (SPI / I2C / custom), clock rate | **Two I²C buses + direct quadrature encoder [M, 2026-11-28]:** (1) **Display bus (`J1-11 SDA`, `J1-12 SCL`)**: `~125 kHz` I²C to slave `0x70` (`PCF8576`-class), 52 bytes (`469` clocks = `938` edges) per frame; (2) **`IC1` key/dimmer bus (`J1-9 SDA`, `J1-10 SCL`, `J1-13 IRQ`)**: `~2.4 kHz` I²C (`55` clocks = `110` edges, 6 bytes with checksum) + active-LOW 3.3 V `IRQ`; (3) **Rotary dial (`J1-6 A`, `J1-7 B`, `J1-8 Push`)**: direct 3.07 V mechanical switch contacts to GND |
| Radio cavity: width, height, depth, cage tabs, mounting points, usable space behind the faceplate ([Q30](../open-questions.md#questions)) | Still to measure with ruler/calipers |

## Connector pin table

Fill V powered and the DMM class **before** attaching any ESP32 wire ([step 2](../steps/02-bench-faceplate.md#powered-bench-session-before-gutting)). Classes [I]: supply/idle logic, raw LCD drive (steady fraction), active data/clock, 5 V (divider), LED rail 8-14 V, VFD 20-35 V (never connect).

Unpowered continuity map, owner 2026-11-25/26, faceplate only (radio main board intact, kept). Pin 1 = the connector end nearest IC1. Resistance on the 200 / 2000 / 20k ranges (lead resistance ≈ 0.9 Ω); "diode" = diode test, red on pin 1 (GND), black on the pin, reading in mV, then swapped. IC1 pin names from the [datasheet, Fig. 1-2](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf) [S]. Meanings are [I] until the powered session.

| Pin | Function (guess → confirmed) | V unpowered | V powered | DMM class | Ω to GND | Connects to | Tap (series R / divider / none) | Signal (file, level, rate) | Label |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **GND** | 0 V | 0 V | GND | 1.0 Ω | IC1 pin 3 (VSS), 1.0 Ω; common with radio metal frame [M] | Common GND (via 2/14/frame) | 0 V reference | [M] |
| 2 | **GND** | 0 V | 0 V | GND | 0.9 Ω | IC1 pin 3 (VSS), 0.9 Ω; **same GND as radio metal frame/chassis [M, 2026-11-27]** | Common GND (no R) | 0 V reference | [M] |
| 3 | **IC1 VDD supply** (3.07 V confirmed) | 0 V | **3.07 V** (off / max / min) | Steady supply (~3.1 V) | ~4.2 kΩ (ribbon attached) | IC1 pin 7 (VDD), 3.2 Ω (≈2 Ω above leads: small series R or ferrite [I]) | none (supply) | Steady 3.07 V supply | [M] |
| 4 | **IC1 PTB4 status/sense** (steady HIGH, 0 edges) [M] | 0 V | **4.3 V** | 5 V-class idle logic | OL | IC1 pin 15 (PTB4/ADC4) via **1 kΩ** | **10 kΩ / 20 kΩ divider** | Steady HIGH (100% HIGH, 0 edges across Run C `cap_80..117` & `#181..189`) | [M] |
| 5 | **~12 V backlight power supply rail** [M] | 0 V | **12.05 V** (lights off) / **11.49 V** (dim max) / **11.55 V** (dim min) | 8–14 V rail (never connect) | OL | Not IC1 (OL on all 28 legs, 20k); not joined to 6/7/8; diode OL both ways | **none (12 V — do not connect)** | ~12 V LED supply (PWM-switched on faceplate by IC1 via `81-50` commands) | [M] |
| 6 | **Rotary Volume Encoder Phase A** [M] | 0 V | **3.07 V** (off) / **3.07 V** (max) / **3.09 V** (min) | 3.1 V weak pull-up switch contact | OL | Center rotary encoder phase A contact to GND (bypasses IC1) | **10 kΩ inline (`Orange`) → GPIO25** | `cap_188_RunB_dial_cw`: **26 edges**, 52.0% HIGH, ~12 ms quadrature pulses to GND | [M] |
| 7 | **Rotary Volume Encoder Phase B** [M] | 0 V | **3.06 V** (off) / **3.07 V** (max) / **3.07 V** (min) | 3.1 V weak pull-up switch contact | OL | Center rotary encoder phase B contact to GND (bypasses IC1) | **10 kΩ inline (`Orange`) → GPIO25** | `cap_181..187`: **18–41 edges**, 46–58% HIGH, 14–24 ms quadrature pulses to GND | [M] |
| 8 | **Rotary Volume Knob Push Switch (`ON/OFF`)** [I] | 0 V | not measured (tap detached) [U] | 3.1 V switch contact [I] | OL | Center rotary knob push switch (bypasses IC1; pressing triggers `81-50-1E-64-13-E5` standby on J1-9/10) | none (tap detached) | Triggered standby state `0x13` in `cap_137, 138` | [I] |
| 9 | **`IC1` Software I²C Data (`SDA`)** [M] | 0 V | **4.9 V** | 5 V open-drain I²C | OL | IC1 pin 2 (PTA0/KBI0) via **150 Ω** | **10 kΩ / 20 kΩ divider** → GPIO34/35 | `cap_47..180`: **~2.4 kHz I²C SDA** (`80-40-B0-B1-B2-Chk` keys, `80-43` eject, `80-22` heartbeat, `81-50` dimmer, `81-70` ACK) | [M] |
| 10 | **`IC1` Software I²C Clock (`SCL`)** [M] | 0 V | **4.9 V** | 5 V open-drain I²C | OL | IC1 pin 12 (PTB5/ADC5) via **150 Ω** | **10 kΩ / 20 kΩ divider** → GPIO35 | `cap_47..79, 120..180`: **~2.4 kHz I²C SCL**, exactly **55 clock pulses (110 edges)** per 6-byte transaction (~22.5 ms) | [M] |
| 11 | **Display Module I²C Data (`SDA`)** [M] | 0 V | **4.9 V** (jumps on key/dial activity) | Active 5 V I²C SDA | OL | Not IC1; diode 1058 mV (GND→pin), OL swapped; **~150 Ω (`R181`) to display pad 5** | **10 kΩ / 20 kΩ divider** → GPIO34 | `cap_04..45`: **~125 kHz I²C SDA** to addr `0x70` (`PCF8576`-class), 52 bytes (12B cmd hdr + 40B segment RAM) | [M] |
| 12 | **Display Module I²C Clock (`SCL`)** [M] | 0 V | **4.9 V** (jumps on key/dial activity) | Active 5 V I²C SCL | OL | Not IC1; diode 1196 mV, OL swapped; **~150 Ω (`R182`) to display pad 4** | **10 kΩ / 20 kΩ divider** → GPIO35 | `cap_04..45`: **~125 kHz I²C SCL** (`3 µs` H / `5 µs` L), exactly **469 clock pulses (938 edges)** per 52-byte frame (~3.75 ms) | [M] |
| 13 | **Main board → `IC1` Interrupt (`IRQ`, active-LOW)** [M] | 0 V | **3.3 V** | 3.3 V active-LOW IRQ | OL | IC1 pin 1 (IRQ) via **1 kΩ** | **10 kΩ series only** → GPIO25 | `cap_04..180`: idles HIGH (3.3 V); pulled LOW by main board ~300 µs before every `0x81` transaction (`81-50` dimmer/power, `81-70` key ACK) | [M] |
| 14 | **GND** | 0 V | 0 V | GND | 0.9 Ω | IC1 pin 3 (VSS), 0.9 Ω | Common GND (no R) | 0 V reference | [M] |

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

## Signal captures (2026-11-28, in-car J1 session — 189 captures) [M]

Method ([Q29](../open-questions.md#questions), answered 2026-11-25; no logic analyser, [F16](../decisions.md#made)): an ESP32 running `probe/sampler` (**ok-home/logic_analyzer** ESP-IDF component, 16-ch DMA mode `chn=16`, 40 000 samples = 80 000 bytes per `.bin`), orchestrated by `probe/sampler/tools/live_dashboard.py` (`http://127.0.0.1:8765`). All 189 raw `.bin` files and `live_session.json` are archived in `captures/faceplate_j1_2026-11-28/` (and `probe/sampler/tools/captures/`); decoder scripts are in `analysis/decode_all_runs.py`, `analysis/decode_irq_runb.py`, and `analysis/summarize_display_frames.py`.

| Capture Batch / Files | Action | Lines Captured (`GPIO 34 / 35 / 25`) | Sample Rate / Trigger | Key Findings [M] |
|---|---|---|---|---|
| `cap_02..03_RunA_idle_baseline` | Idle baseline (radio on, no keys touched) | `J1-11 (Blue)`, `J1-12 (Blue-up)`, `J1-13 (Orange)` | `1 MHz` (40 ms), immediate (`trg=-1`) | All 3 lines idle 100% HIGH (`0 edges`) |
| `cap_04..45_RunA_*` (42 captures across all 27 controls) | Display bus refresh during button & dial actions | `J1-11 (SDA)`, `J1-12 (SCL)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 34` falling (`edg=2`) | **`J1-12` = `~125 kHz` I²C SCL**, **`J1-11` = I²C SDA**. Every display frame has **469 SCL pulses (938 edges = 52 bytes × 9 bits + 1 STOP, ~3.75 ms)**: fixed 12-byte NXP `PCF8576`-compatible command header `70-80-C8-80-00-80-E0-80-F8-80-F0-40` (slave addr `0x70` = 7-bit `0x38` Write) + 40-byte segment bitmap (bytes 15..19 = 4-digit 7-seg clock + blinking colon bit `0x40` at byte 17) |
| `cap_46_RunB_idle_baseline`, `cap_118..119`, `cap_153` | Idle baseline on `IC1` bus | `J1-9 (White)`, `J1-10 (Yellow)`, `J1-13 (Orange)` | `1 MHz` / `200 kHz`, immediate (`trg=-1`) | All 3 lines idle 100% HIGH (`0 edges` when between 1 s heartbeats) |
| `cap_47..79_RunB_*` (33 captures across all 27 controls) | Button presses & periodic polls on `IC1` bus | `J1-9 (SDA)`, `J1-10 (SCL)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 34` falling (`edg=2`) | **`J1-10` = `~2.4 kHz` I²C SCL**, **`J1-9` = I²C SDA**. Every frame has **55 SCL pulses (110 edges = 6 bytes × 9 bits + 1 STOP, ~22.5 ms)** with 8-bit sum checksum `Chk = (Byte1+Byte2+Byte3+Byte4)&0xFF`. Decoded 11 buttons + periodic `80-22-07-02-08-33` and `81-50-1E-64-1F-F1` |
| `cap_80..117_RunC_*` (38 captures across all 27 controls) | `J1-4 (Brown)` vs `J1-9 (White)` + `J1-13 (Orange)` | `J1-4 (PTB4)`, `J1-9 (SDA)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 35` falling (`edg=2`) | **`J1-4 (Brown)` stays 100% steady HIGH (`0 edges` in all 38 captures)**; `J1-9` decoded 6 additional buttons (`KEY_4`, `KEY_7`, `KEY_8`, `KEY_HASH`, `R_LOW4`) using the Run B clock template |
| `cap_120..152_RunB_*` (33 captures) | `J1-13 (IRQ)`-triggered captures on `IC1` bus | `J1-9 (SDA)`, `J1-10 (SCL)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 25` falling (`edg=2`) | Proved **`J1-13 (IRQ)` is driven LOW by the main board** ~300 µs before every `0x81` command (`81-50` illumination/state, `81-70` key ACK). Decoded `RADIO` (`80-40-00-80-00-C0`) and `DIAL_PUSH` standby command **`81-50-1E-64-13-E5`** (`0x1F` ON → `0x13` OFF) |
| `cap_154..180_RunB_*` (27 captures) | Multi-frame 200 ms (`200 kHz`) & **2.0 s (`20 kHz`)** captures of remaining buttons & dash dimmer wheel sweep | `J1-9 (SDA)`, `J1-10 (SCL)`, `J1-13 (IRQ)` | `200 kHz` / `20 kHz`, `GPIO 34` falling (`edg=2`) | Completed all 25 pushbuttons (`KEY_1`, `KEY_2`, `KEY_3`, `KEY_9`, `KEY_0`, `SEEK_NEXT`, `R_MID3`, `EJECT` = `80-43-00-00-00-43`, key release = `80-40-00-00-00-40`) + full **dash dimmer wheel sweep (`cap_172, 173`)**: `81-50-<DispPWM>-<BtnPWM>-1F-<Chk>` smoothly steps `<DispPWM>` `0x05..0x0C` (and `0x1D/0x1E` max) and `<BtnPWM>` `0x12..0x2A` (and `0x62/0x64` max) |
| `cap_181..189_RunB_dial_*` (9 captures) | Direct rotary volume encoder probing on `J1-4`, `J1-6`, `J1-7` | `J1-4 (Brown)`, `J1-6 (Green)`, `J1-7 (Red)` | `20 kHz` (2.0 s), immediate (`trg=-1`) | Confirmed **`J1-6 (Green)` = Rotary Encoder Phase A** (`cap_188`: 26 edges, 52% HIGH, ~12 ms pulses to GND) and **`J1-7 (Red)` = Rotary Encoder Phase B** (`cap_181..187`: 18–41 edges, 46–58% HIGH, 14–24 ms pulses to GND) with weak 3.07 V main-board pull-ups (pulled low by a 20 kΩ pull-down, works cleanly with 10 kΩ series `Orange` wire) |

### Complete 25-Button & Command Protocol Table (`J1-9 SDA`, `J1-10 SCL`, `J1-13 IRQ`, `~2.4 kHz` I²C) [M]

Every frame on `J1-9/10` is **6 bytes (`[Addr, Cmd, D0, D1, D2, Chk]`, 55 SCL pulses = 110 edges)** where `Chk = (Cmd + D0 + D1 + D2) & 0xFF`:
- **24 Matrix Buttons (`80-40-<B0>-<B1>-<B2>-<Chk>`):**
  - **`B0` (Byte 0):** `0x80` = **`KEY_2`** (`#166`) · `0x40` = **`KEY_1`** (`#155`) · `0x20` = **`CLOCK` (`R_TOP1`)** (`#71`) · `0x10` = **`CD/AUX`** (`#48`) · `0x08` = **`KEY_3`** (`#168`) · `0x04` = **`KEY_6`** (`#56`) · `0x02` = **`KEY_5`** (`#55`) · `0x01` = **`TA` (`R_TOP2`)** (`#73`)
  - **`B1` (Byte 1):** `0x80` = **`RADIO`** (`#124`) · `0x40` = **`KEY_4`** (`#100`) · `0x20` = **`KEY_9`** (`#169`) · `0x10` = **`KEY_STAR (*)`** (`#57`) · `0x08` = **`RIGHT 3` (`R_MID3`)** (`#177`) · `0x04` = **`SOUND`** (`#50`) · `0x02` = **`KEY_7`** (`#103`) · `0x01` = **`SEEK_NEXT (►)`** (`#175`)
  - **`B2` (Byte 2):** `0x80` = **`SEEK_PREV (◄)`** (`#63`) · `0x40` = **`RIGHT 4` (`R_LOW4`)** (`#116`) · `0x20` = **`MENU`** (`#51`) · `0x10` = **`KEY_8`** (`#110`) · `0x08` = **`KEY_HASH (# i)`** (`#112`) · `0x04` = **`KEY_0`** (`#174`) · `0x02` = **`PHONE_END (📵)`** (`#78`) · `0x01` = **`PHONE_ANS (📞)`** (`#52`)
- **Top `⏏ EJECT` Button:** **`80-43-00-00-00-43`** (`#164, #165`)
- **Button Release (all keys up):** **`80-40-00-00-00-40`** (`#164..177`)
- **Periodic `IC1` → Main Board Heartbeat (~1 s):** **`80-22-07-02-08-33`**
- **Main Board → `IC1` Key ACK (`J1-13 IRQ` pulled LOW):** **`81-70-00-00-00-70`**
- **Main Board → `IC1` Illumination & Power State (`J1-13 IRQ` pulled LOW, ~1 s & on dimmer change):** **`81-50-<DispPWM>-<BtnPWM>-<State>-<Chk>`** (`<DispPWM>` = `0x1E` lights off, `0x1D` lights on max, `0x05..0x0C` dimmer sweep; `<BtnPWM>` = `0x64` lights off, `0x62` lights on max, `0x12..0x2A` dimmer sweep; `<State>` = `0x1F` Radio ON, `0x13` Radio OFF/standby)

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
