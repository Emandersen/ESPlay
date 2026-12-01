# Faceplate log

[Index](../INDEX.md) · Recorded during the [Faceplate teardown and J1 protocol decode](../steps/02-bench-faceplate.md) · See also: [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md)

## Summary

| Field | Value |
|---|---|
| Radio Ford part number / date code | **Visteon `BS7T-18C815-AF`**, serial **`V014474`**, dealer-fit `30.11.2011`, unlock code **`6701`** `[M, 2026-11-25]` |
| Variant | **6000 CD oval** (faceplate PCB `IS3911AB02989` "Island Bezel Satin", main board `VPAELF-14A608-AD / PWB17133`) `[M]` |
| Display type and colour | **Red transmissive segmented LCD** (`VP7S7F-ASY105A-AB` / `MAJ050T001A`), **looks black when unpowered** `[M, 2026-11-25/28]`. Confirmed segmented rather than dot-matrix |
| Characters and status icons | **12× 14-segment alphanumeric starburst character cells** + **4-digit 7-segment clock** + status icons (blinking colon `:`, decimal points; TP, TA-D/TA-L, NEWS and a round disc icon with numbers 1–6 `[M, 2026-11-30]`) `[M, photos + Run A captures 2026-11-28]`; cell count corrected from 11 to 12 on the bench 2026-11-30, see [LCD RAM layout](../car/faceplate-display.md#lcd-ram-layout-bench-decode-2026-11-30) |
| Faceplate microcontroller | **`IC1` = Freescale `MC68HRC908JL3E`** (marking `MC68HRC98JL3E / CDWE / 2L19ECTGZ1051`), 28-pin SOIC, RC-oscillator variant `[M, photo 2026-11-25; part decoded per` [NXP fact sheet](https://NXP.com/docs/en/fact-sheet/908JK1JK3JL3F.pdf)`]`. 8-bit HC08 MCU, 4 KB flash, 128 B RAM, 23 I/O, 12-ch ADC, 7 KBI pins, 2-ch timer, **no UART/SPI/I2C hardware, no LCD driver**, runs at 5 V (8 MHz) or 3 V (4 MHz) `[S,` [MC68HC908JL3E Family Data Sheet Rev. 4](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf)`]`. **No other IC on the faceplate PCB** `[M]` |
| Display driver location | **Inside the removable 6-pin display module (`VP7S7F-ASY105A-AB`)**: responds at **7-bit I²C address `0x38` (`0x70` Write)** with standard **NXP `PCF8576C` / `PCA8576C` / `PCF85176` universal 40×4 LCD segment driver** command framing (`70-80-C8-80-00-80-E0-80-F8-80-F0-40` + 40 segment bytes) `[M, 2026-11-28]` `[S, NXP PCF8576C datasheet]`. Unpowered display pad map `[M]`: **pads 1 and 3** are joined (`~1 Ω`) and connect to **`IC1` pin 16 (`PTD0/ADC11`) via `~1 kΩ`** (display backlight PWM control from `IC1` `[I]`); **pad 2 = GND**; **pad 4 = `J1-12` (`SCL`) via `~150 Ω` (`R182`)**; **pad 5 = `J1-11` (`SDA`) via `~150 Ω` (`R181`)**; **pad 6 = backlight/supply** (fed from `J1` power rails via faceplate switching transistors) `[M/I]` |
| Role of faceplate MCU `IC1` | Scans all **25 pushbuttons** and drives **button + display backlight PWM**, communicating with the main board over a **`~2.4 kHz` software I²C link on `J1-9 (SDA)` and `J1-10 (SCL)`** plus active-LOW **`J1-13 (IRQ)`** `[M, 2026-11-28]` |
| Connector `J1` and ribbon cable | White SMD header, **14 contacts in a single row**, solder tails alternating front/back `[M, photo]`; pin 1 is the end nearest `IC1`. Main-board side: **14-wire grey ribbon, red stripe = pin 1, straight-through** (ribbon pins 1, 2, 14 read `~1 Ω` to main-board GND; pin 3 reads `~4.2 kΩ` to GND in both directions) `[M, 2026-11-26]` |
| Logic levels | **Mixed 3.3 V and 5 V `[M, 2026-11-27/28]`:** `J1-3` (`IC1` VDD), `J1-6` (Encoder A), and `J1-7` (Encoder B) read **3.06–3.09 V**; `J1-13` (`IC1` IRQ, driven by the main-board V850 MCU) reads **3.3 V**; display I²C lines **`J1-11 (SDA)`, `J1-12 (SCL)`** and `IC1` I²C lines **`J1-9 (SDA)`, `J1-10 (SCL)`** idle at **4.9 V** (with **`J1-4`** at **4.3 V** steady HIGH) |
| Power rails required | **`J1-3`** = **3.07 V** steady (`IC1` VDD supply); **`J1-5`** = **12.05 V** (lights off) / **11.49 V** (lights on, dim max) / **11.55 V** (lights on, dim min) (`~12 V` LED backlight supply rail) `[M, 2026-11-27]` |
| Backlight and dimming | **LEDs behind the buttons (green per a pre-facelift forum post `[S]`; the colour on this unit is not confirmed `[U]`) + red LED backlight behind the display**, powered from **`J1-5` (`~12 V` rail)** and PWM-dimmed locally by **`IC1`** in response to the 6-byte main-board command **`81-50-<BtnPWM>-<DispPWM>-<State>-<Chk>`** on `J1-9/10`; byte 2 dims the buttons and byte 3 dims the LCD `[M, bench 2026-11-30]` (`0x1E, 0x64` lights off; `0x05..0x0C, 0x12..0x2A` across the dash dimmer sweep; state `0x1F` = ON, `0x13` = OFF/standby) `[M, 2026-11-28]` |
| Pushbuttons | **25 pushbuttons scanned by `IC1` and transmitted over `J1-9 (SDA)` / `J1-10 (SCL)` (`~2.4 kHz` I²C)**: 24 matrix buttons map to unique single bits in **`80-40-<B0>-<B1>-<B2>-<Chk>`** (`Chk = (0x40+B0+B1+B2)&0xFF`), **`EJECT`** sends **`80-43-00-00-00-43`**, and button release sends **`80-40-00-00-00-40`**; the main board acknowledges by pulling `J1-13 (IRQ)` LOW and sending **`81-70-00-00-00-70`** `[M, 2026-11-28]` |
| Center rotary volume knob | **Direct mechanical quadrature rotary encoder (bypasses `IC1`)**: **Phase A = `J1-6 (Green)`**, **Phase B = `J1-7 (Red)`** (`3.07 V` weak pull-ups on the main board, switching to GND for `12–24 ms` per detent when rotated) `[M, 2026-11-28]`; **Push switch (`ON/OFF`) = `J1-8 (Red-up)`** `[I]` |
| Bench wake requirement | The faceplate itself has no CAN connection; once the 14-wire `J1` ribbon is unplugged from the stock main board, the faceplate is powered and driven directly via `J1` |
| Radio info screen (presets `1+6`) | Documented in the [Measurement log](measurement-log.md#vehicle-inspection-observations-2026-11-25-m) (`BS7T-18C815-AF`, serial `V014474`, 10 photos in `docs/hardware/photos/`) `[M, 2026-11-25]` |
| Interface summary | **Two I²C buses + direct quadrature encoder `[M, 2026-11-28]`:** (1) **Display bus (`J1-11 SDA`, `J1-12 SCL`)**: `~125 kHz` I²C to slave `0x70` (`PCF8576`-class), 52 bytes (`469` clocks = `938` edges) per frame; (2) **`IC1` key/dimmer bus (`J1-9 SDA`, `J1-10 SCL`, `J1-13 IRQ`)**: `~2.4 kHz` I²C (`55` clocks = `110` edges, 6 bytes with checksum) + active-LOW 3.3 V `IRQ`; (3) **Rotary dial (`J1-6 A`, `J1-7 B`, `J1-8 Push`)**: direct 3.07 V mechanical switch contacts to GND |
| Radio cavity dimensions | Measured roughly on `2026-12-01` `[M]`, see the [Measurement log](measurement-log.md#radio-case-and-stock-main-board-dimensions-2026-12-01-m) |

## Connector `J1` pin table

Before connecting any ESP32 GPIO to a live faceplate line, each pin's DC voltage was measured in the car to classify it (`0 V` ground, `3.1–3.3 V` supply/logic, `4.3–4.9 V` 5 V-class logic requiring a voltage divider, or `12 V` backlight supply rail that must never touch an ESP32 pin).

Unpowered continuity measurements were taken on the detached faceplate (with the radio main board left intact) on 2026-11-25–26. Pin 1 is the connector pin closest to `IC1`. Resistance measurements were taken across the 200 Ω, 2 kΩ, and 20 kΩ multimeter ranges, accounting for `~0.9 Ω` of probe lead resistance. Diode-mode measurements were taken with the red probe on pin 1 (`GND`) and the black probe on the target pin (recording forward voltage drop in `mV`), and then with the probes reversed. `IC1` pin names follow Figure 1-2 of the [Freescale MC68HC908JL3E datasheet](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf) `[S]`.

| Pin | Function | V unpowered | V powered | Electrical class | Ω to GND | Connects to | Probing tap | Captured signal | Label |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **GND** | 0 V | 0 V | GND | 1.0 Ω | `IC1` pin 3 (`VSS`), 1.0 Ω; common with radio metal frame `[M]` | Common GND (via 2/14/frame) | 0 V reference | `[M]` |
| 2 | **GND** | 0 V | 0 V | GND | 0.9 Ω | `IC1` pin 3 (`VSS`), 0.9 Ω; **same GND as radio metal frame/chassis `[M, 2026-11-27]`** | Common GND (no R) | 0 V reference | `[M]` |
| 3 | **`IC1` VDD supply** (`3.07 V` confirmed) | 0 V | **3.07 V** (off / max / min) | Steady supply (`~3.1 V`) | ~4.2 kΩ (ribbon attached) | `IC1` pin 7 (`VDD`), 3.2 Ω (`≈2 Ω` above lead resistance: small series resistor or ferrite `[I]`) | none (supply) | Steady 3.07 V supply | `[M]` |
| 4 | **`IC1` `PTB4` status/sense** (steady HIGH, 0 edges) `[M]` | 0 V | **4.3 V** | 5 V-class idle logic | OL | `IC1` pin 15 (`PTB4/ADC4`) via **1 kΩ** | **10 kΩ / 20 kΩ divider** | Steady HIGH (100% HIGH, 0 edges across Run C `cap_80..117` & `#181..189`) | `[M]` |
| 5 | **`~12 V` backlight power supply rail** `[M]` | 0 V | **12.05 V** (lights off) / **11.49 V** (dim max) / **11.55 V** (dim min) | 8–14 V rail (never connect) | OL | Bypasses `IC1` (`OL` on all 28 legs at 20 kΩ); not joined to 6/7/8; diode `OL` both ways | **none (12 V — do not connect)** | `~12 V` LED supply (PWM-switched on faceplate by `IC1` via `81-50` commands) | `[M]` |
| 6 | **Rotary Volume Encoder Phase A** `[M]` | 0 V | **3.07 V** (off) / **3.07 V** (max) / **3.09 V** (min) | 3.1 V weak pull-up switch contact | OL | Center rotary encoder Phase A contact to GND (bypasses `IC1`) | **10 kΩ inline (`Orange`) → `GPIO25`** | `cap_188_RunB_dial_cw`: **26 edges**, 52.0% HIGH, `~12 ms` quadrature pulses to GND | `[M]` |
| 7 | **Rotary Volume Encoder Phase B** `[M]` | 0 V | **3.06 V** (off) / **3.07 V** (max) / **3.07 V** (min) | 3.1 V weak pull-up switch contact | OL | Center rotary encoder Phase B contact to GND (bypasses `IC1`) | **10 kΩ inline (`Orange`) → `GPIO25`** | `cap_181..189`: **18–41 edges**, 46–58% HIGH, `14–24 ms` quadrature pulses to GND | `[M]` |
| 8 | **Rotary Volume Knob Push Switch (`ON/OFF`)** `[I]` | 0 V | not measured (tap detached) `[U]` | 3.1 V switch contact `[I]` | OL | Center rotary knob push switch (bypasses `IC1`; pressing triggers `81-50-1E-64-13-E5` standby on `J1-9/10`) | none (tap detached) | Triggered standby state `0x13` in `cap_137, 138` | `[I]` |
| 9 | **`IC1` Software I²C Data (`SDA`)** `[M]` | 0 V | **4.9 V** | 5 V open-drain I²C | OL | `IC1` pin 2 (`PTA0/KBI0`) via **150 Ω** | **10 kΩ / 20 kΩ divider** → `GPIO34/35` | `cap_47..180`: **`~2.4 kHz` I²C SDA** (`80-40-B0-B1-B2-Chk` keys, `80-43` eject, `80-22` heartbeat, `81-50` dimmer, `81-70` ACK) | `[M]` |
| 10 | **`IC1` Software I²C Clock (`SCL`)** `[M]` | 0 V | **4.9 V** | 5 V open-drain I²C | OL | `IC1` pin 12 (`PTB5/ADC5`) via **150 Ω** | **10 kΩ / 20 kΩ divider** → `GPIO35` | `cap_47..79, 120..180`: **`~2.4 kHz` I²C SCL**, exactly **55 clock pulses (110 edges)** per 6-byte transaction (`~22.5 ms`) | `[M]` |
| 11 | **Display Module I²C Data (`SDA`)** `[M]` | 0 V | **4.9 V** (fluctuates on key/dial activity) | Active 5 V I²C SDA | OL | Bypasses `IC1`; diode `1058 mV` (GND→pin), `OL` swapped; **`~150 Ω` (`R181`) to display pad 5** | **10 kΩ / 20 kΩ divider** → `GPIO34` | `cap_04..45`: **`~125 kHz` I²C SDA** to addr `0x70` (`PCF8576`-class), 52 bytes (12B cmd hdr + 40B segment RAM) | `[M]` |
| 12 | **Display Module I²C Clock (`SCL`)** `[M]` | 0 V | **4.9 V** (fluctuates on key/dial activity) | Active 5 V I²C SCL | OL | Bypasses `IC1`; diode `1196 mV` (GND→pin), `OL` swapped; **`~150 Ω` (`R182`) to display pad 4** | **10 kΩ / 20 kΩ divider** → `GPIO35` | `cap_04..45`: **`~125 kHz` I²C SCL** (`3 µs` H / `5 µs` L), exactly **469 clock pulses (938 edges)** per 52-byte frame (`~3.75 ms`) | `[M]` |
| 13 | **Stock main board → `IC1` Interrupt (`IRQ`, active-LOW)** `[M]` | 0 V | **3.3 V** | 3.3 V active-LOW IRQ | OL | `IC1` pin 1 (`IRQ`) via **1 kΩ** | **10 kΩ series only** → `GPIO25` | `cap_04..180`: idles HIGH (`3.3 V`); pulled LOW by main board `~300 µs` before every `0x81` transaction (`81-50` dimmer/power, `81-70` key ACK) | `[M]` |
| 14 | **GND** | 0 V | 0 V | GND | 0.9 Ω | `IC1` pin 3 (`VSS`), 0.9 Ω | Common GND (no R) | 0 V reference | `[M]` |

## `J1` tap wires (2026-11-26) and 4-wire probing harness (2026-11-28)

Dupont leads were soldered onto the top side of faceplate header `J1` (**male Dupont pins `♂` at the free ends** `[M]`). Pin 1 was left unwired because it shares a common ground plane with pins 2, 14, and the radio's metal chassis `[M]`. Where two wires share a colour (`Blue` on pins 11/12 and `Red` on pins 7/8), the even-numbered pin (12 or 8) is the wire routed upward toward the taller edge of the PCB. Unpowered continuity and isolation checks on the 200 Ω range confirmed `~1 Ω` from each wire to its connector pin, `OL` between all adjacent pins, `OL` from all signal pins to `GND`, `~1 Ω` between pins 14 and 2, and `OL` between the two blue wires and the two red wires—passing all **39/39 checks** `[M]`. Note: `J1-8` (`red-up`) detached at its solder joint before the 2026-11-27 car session and was removed to prevent accidental shorts.

| J1 pin | Wire (male `♂` end) | Measured V (2026-11-27) `[M]` | Probing role in the car |
|---|---|---|---|
| 14, 2 | black | 0 V (same GND as metal radio frame) | GND (no resistor) |
| 13 | orange | **3.3 V** | ESP32 `GPIO 25` (`pin5`) via **10 kΩ inline only** |
| 12 | blue (points up) | **4.9 V** (fluctuates on key/dial) | ESP32 via **10k/20k divider** — display pad 4 (`SCL`) |
| 11 | blue | **4.9 V** (fluctuates on key/dial) | ESP32 via **10k/20k divider** — display pad 5 (`SDA`) |
| 10 | yellow | **4.9 V** | ESP32 via **10k/20k divider** — `IC1` `PTB5` (`SCL`) |
| 9 | white | **4.9 V** | ESP32 via **10k/20k divider** — `IC1` `PTA0/KBI0` (`SDA`) |
| 8 | red (points up) | detached before measurement `[U]` | skipped during in-car capture |
| 7 | red | **3.06–3.07 V** steady (off/max/min) | Rotary encoder Phase B (`10 kΩ` series tap) |
| 6 | green | **3.07–3.09 V** steady (off/max/min) | Rotary encoder Phase A (`10 kΩ` series tap) |
| 5 | grey | **12.05 V** (off) / **11.49 V** (max) / **11.55 V** (min) | **`~12 V` backlight supply rail — never connect to ESP32** |
| 4 | brown | **4.3 V** | ESP32 via **10k/20k divider** — `IC1` `PTB4` |
| 3 | purple | **3.07 V** steady (off/max/min) | `IC1` VDD supply (do not connect to ESP32 GPIO) |

### 4-wire soldered `♀ ↔ ♀` probing harness (2026-11-28) `[M]`

Because both the `J1` tap wires and the ESP32 dev-board headers have **male pins (`♂`)** and nine `10 kΩ` through-hole resistors were on hand, a reusable **4-wire Female-to-Female (`♀ ↔ ♀`) probing harness** was built and verified on the bench using **seven `10 kΩ` resistors** (leaving two spares)—passing all **9/9 resistance checks** `[M, 2026-11-28]`:

| Harness wire (`♀ ↔ ♀`) | Circuit | Desk DMM readings `[M]` | ESP32 `♀` end (stays connected) | Radio J1 `♀` end (3-run plan in car) |
|---|---|---|---|---|
| **Divider A (`Purple`)** | `10 kΩ` inline + `2× 10 kΩ` (`20 kΩ`) to `Black GND` | Inline = **8.7 kΩ**; **Taped ESP32 `♀` → GND = 19.6 kΩ**; **Untaped J1 `♀` → GND = 31 kΩ** | **Taped `♀`** → **`GPIO 34`** (`pin0`) | **Untaped `♀`** → Run A: `J1-11 (Blue)` · Run B: `J1-9 (White)` · Run C: `J1-4 (Brown)` |
| **Divider B (`Yellow`)** | `10 kΩ` inline + `2× 10 kΩ` (`20 kΩ`) to `Black GND` | Inline = **9.4 kΩ**; **Taped ESP32 `♀` → GND = 19.6 kΩ**; **Untaped J1 `♀` → GND = 29.5 kΩ** | **Taped `♀`** → **`GPIO 35`** (`pin1`) | **Untaped `♀`** → Run A: `J1-12 (Blue-up)` · Run B: `J1-10 (Yellow)` · Run C: `J1-9 (White)` |
| **3.3 V Line (`Orange`)** | `10 kΩ` inline only (no GND leg) | Inline = **9.1 kΩ**; to GND = **OL** | **`GPIO 25`** (`pin5`) | **`J1-13 (Orange)`** (plus `J1-6/7` rotary dial in captures `#181..189`) |
| **Common GND (`Black`)** | `0 Ω` straight through + common return for both `20 kΩ` legs | End-to-end = **1.1 Ω** | **`ESP32 GND`** | **`J1-2` or `J1-14 (Black)`** (stays connected for all runs) |

## Signal captures (2026-11-28, in-car `J1` session — 187 captures) `[M]`

### Capture setup

Because a dedicated hardware logic analyzer was not used, signals were captured using an ESP32 running `probe/sampler` (built on the `ok-home/logic_analyzer` ESP-IDF component in 16-channel DMA mode, `chn=16`, recording 40,000 samples / 80,000 bytes per `.bin` file). Captures were coordinated via `probe/sampler/tools/live_dashboard.py` on `http://127.0.0.1:8765`. All 187 raw `.bin` captures and `live_session.json` are archived in `captures/faceplate_j1_2026-11-28/` (the files are numbered `cap_02` to `cap_189`, and `cap_01` and `cap_102` do not exist, so the archive holds 187 captures rather than 189), and the protocol decoders live in `analysis/decode_all_runs.py`, `analysis/decode_irq_runb.py`, `analysis/decode_j1_captures.py`, `analysis/inspect_i2c_transactions.py`, and `analysis/summarize_display_frames.py`.

| Capture Batch / Files | Action | Lines Captured (`GPIO 34 / 35 / 25`) | Sample Rate / Trigger | Key Findings `[M]` |
|---|---|---|---|---|
| `cap_02..03_RunA_idle_baseline` | Idle baseline (radio on, no keys touched) | `J1-11 (Blue)`, `J1-12 (Blue-up)`, `J1-13 (Orange)` | `1 MHz` (40 ms), immediate (`trg=-1`) | All 3 lines idle 100% HIGH (`0 edges`) |
| `cap_04..45_RunA_*` (42 captures across all 27 controls) | Display bus refresh during button & dial actions | `J1-11 (SDA)`, `J1-12 (SCL)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 34` falling (`edg=2`) | **`J1-12` = `~125 kHz` I²C SCL**, **`J1-11` = I²C SDA**. Every display frame has **469 SCL pulses (938 edges = 52 bytes × 9 bits + 1 STOP, `~3.75 ms`)**: fixed 12-byte NXP `PCF8576`-compatible command header `70-80-C8-80-00-80-E0-80-F8-80-F0-40` (slave addr `0x70` = 7-bit `0x38` Write) + 40-byte segment bitmap (bytes 15..19 = 4-digit 7-seg clock + blinking colon bit `0x40` at byte 17) |
| `cap_46_RunB_idle_baseline`, `cap_118..119`, `cap_153` | Idle baseline on `IC1` bus | `J1-9 (White)`, `J1-10 (Yellow)`, `J1-13 (Orange)` | `1 MHz` / `200 kHz`, immediate (`trg=-1`) | All 3 lines idle 100% HIGH (`0 edges` when between 1 s heartbeats) |
| `cap_47..79_RunB_*` (33 captures across all 27 controls) | Button presses & periodic polls on `IC1` bus | `J1-9 (SDA)`, `J1-10 (SCL)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 34` falling (`edg=2`) | **`J1-10` = `~2.4 kHz` I²C SCL**, **`J1-9` = I²C SDA**. Every frame has **55 SCL pulses (110 edges = 6 bytes × 9 bits + 1 STOP, `~22.5 ms`)** with 8-bit sum checksum `Chk = (Byte1+Byte2+Byte3+Byte4)&0xFF`. Decoded 11 buttons + periodic `80-22-07-02-08-33` and `81-50-1E-64-1F-F1` |
| `cap_80..117_RunC_*` (38 captures across all 27 controls) | `J1-4 (Brown)` vs `J1-9 (White)` + `J1-13 (Orange)` | `J1-4 (PTB4)`, `J1-9 (SDA)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 35` falling (`edg=2`) | **`J1-4 (Brown)` stays 100% steady HIGH (`0 edges` in all 38 captures)**; `J1-9` decoded 6 additional buttons (`KEY_4`, `KEY_7`, `KEY_8`, `KEY_HASH`, `R_LOW4`) using the Run B clock template |
| `cap_120..152_RunB_*` (33 captures) | `J1-13 (IRQ)`-triggered captures on `IC1` bus | `J1-9 (SDA)`, `J1-10 (SCL)`, `J1-13 (IRQ)` | `1 MHz` (40 ms), `GPIO 25` falling (`edg=2`) | Proved **`J1-13 (IRQ)` is driven LOW by the main board** `~300 µs` before every `0x81` command (`81-50` illumination/state, `81-70` key ACK). Decoded `RADIO` (`80-40-00-80-00-C0`) and `DIAL_PUSH` standby command **`81-50-1E-64-13-E5`** (`0x1F` ON → `0x13` OFF) |
| `cap_154..180_RunB_*` (27 captures) | Multi-frame 200 ms (`200 kHz`) & **2.0 s (`20 kHz`)** captures of remaining buttons & dash dimmer wheel sweep | `J1-9 (SDA)`, `J1-10 (SCL)`, `J1-13 (IRQ)` | `200 kHz` / `20 kHz`, `GPIO 34` falling (`edg=2`) | Completed all 25 pushbuttons (`KEY_1`, `KEY_2`, `KEY_3`, `KEY_9`, `KEY_0`, `SEEK_NEXT`, `R_MID3`, `EJECT` = `80-43-00-00-00-43`, key release = `80-40-00-00-00-40`) + full **dash dimmer wheel sweep (`cap_172, 173`)**: `81-50-<BtnPWM>-<DispPWM>-1F-<Chk>` smoothly steps byte 2 (`<BtnPWM>`) `0x05..0x0C` (and `0x1D/0x1E` max) and byte 3 (`<DispPWM>`) `0x12..0x2A` (and `0x62/0x64` max) |
| `cap_181..189_RunB_dial_*` (9 captures) | Direct rotary volume encoder probing on `J1-4`, `J1-6`, `J1-7` | `J1-4 (Brown)`, `J1-6 (Green)`, `J1-7 (Red)` | `20 kHz` (2.0 s), immediate (`trg=-1`) | Confirmed **`J1-6 (Green)` = Rotary Encoder Phase A** (`cap_188`: 26 edges, 52% HIGH, `~12 ms` pulses to GND) and **`J1-7 (Red)` = Rotary Encoder Phase B** (`cap_181..189`: 18–41 edges, 46–58% HIGH, `14–24 ms` pulses to GND) with weak 3.07 V main-board pull-ups (pulled low by a 20 kΩ pull-down, works cleanly with the 10 kΩ series `Orange` wire) |

### Complete 25-Button & Command Protocol Table (`J1-9 SDA`, `J1-10 SCL`, `J1-13 IRQ`, `~2.4 kHz` I²C) `[M]`

Every frame on `J1-9/10` is **6 bytes (`[Addr, Cmd, D0, D1, D2, Chk]`, 55 SCL pulses = 110 edges)** where `Chk = (Cmd + D0 + D1 + D2) & 0xFF`:
- **24 Matrix Buttons (`80-40-<B0>-<B1>-<B2>-<Chk>`):**
  - **`B0` (Byte 0):** `0x80` = **`KEY_2`** (`#166`) · `0x40` = **`KEY_1`** (`#155`) · `0x20` = **`CLOCK` (`R_TOP1`)** (`#71`) · `0x10` = **`CD/AUX`** (`#48`) · `0x08` = **`KEY_3`** (`#168`) · `0x04` = **`KEY_6`** (`#56`) · `0x02` = **`KEY_5`** (`#55`) · `0x01` = **`TA` (`R_TOP2`)** (`#73`)
  - **`B1` (Byte 1):** `0x80` = **`RADIO`** (`#124`) · `0x40` = **`KEY_4`** (`#100`) · `0x20` = **`KEY_9`** (`#169`) · `0x10` = **`KEY_STAR (*)`** (`#57`) · `0x08` = **`RIGHT 3` (`R_MID3`)** (`#177`) · `0x04` = **`SOUND`** (`#50`) · `0x02` = **`KEY_7`** (`#103`) · `0x01` = **`SEEK_NEXT (►)`** (`#175`)
  - **`B2` (Byte 2):** `0x80` = **`SEEK_PREV (◄)`** (`#63`) · `0x40` = **`RIGHT 4` (`R_LOW4`)** (`#116`) · `0x20` = **`MENU`** (`#51`) · `0x10` = **`KEY_8`** (`#110`) · `0x08` = **`KEY_HASH (# i)`** (`#112`) · `0x04` = **`KEY_0`** (`#174`) · `0x02` = **`PHONE_END (📵)`** (`#78`) · `0x01` = **`PHONE_ANS (📞)`** (`#52`)
- **Top `⏏ EJECT` Button:** **`80-43-00-00-00-43`** (`#164, #165`)
- **Button Release (all keys up):** **`80-40-00-00-00-40`** (`#164..177`)
- **Periodic `IC1` → Main Board Heartbeat (~1 s):** **`80-22-07-02-08-33`**
- **Main Board → `IC1` Key ACK (`J1-13 IRQ` pulled LOW):** **`81-70-00-00-00-70`**
- **Main Board → `IC1` Illumination & Power State (`J1-13 IRQ` pulled LOW, ~1 s & on dimmer change):** **`81-50-<BtnPWM>-<DispPWM>-<State>-<Chk>`** (`<BtnPWM>` = `0x1E` lights off, `0x1D` lights on max, `0x05..0x0C` dimmer sweep, range `0x00..0x1E`; `<DispPWM>` = `0x64` lights off, `0x62` lights on max, `0x12..0x2A` dimmer sweep, range `0x00..0x64`; roles confirmed on the bench 2026-11-30; `<State>` = `0x1F` Radio ON, `0x13` Radio OFF/standby)

## Photos

| File | Description |
|---|---|
| [faceplate-rear-shield-window-ic1-connector.jpg](../hardware/photos/faceplate-rear-shield-window-ic1-connector.jpg) | Faceplate PCB rear viewed through the shield window (shield stamped `VP7S7F-18923-BC`): `IC1`, 47 µF/16 V capacitor, `RN2/RN3`, and 14-pin connector `J1` |
| [faceplate-ic1-mc68hrc908jl3e.jpg](../hardware/photos/faceplate-ic1-mc68hrc908jl3e.jpg) | Close-up of `IC1` marking (`MC68HRC98JL3E`) |
| [faceplate-14pin-connector.jpg](../hardware/photos/faceplate-14pin-connector.jpg) | Side view of 14-pin connector `J1` (`Q3`, `R24`, `C160`, `R160` nearby) |
| [faceplate-back-j1-14pin.jpg](../hardware/photos/faceplate-back-j1-14pin.jpg) | Back side of faceplate PCB: `J1` 14-pin header, transistors `Q3/Q103/Q104/Q171`, and rotary dial spring contacts (2026-11-26) |
| [faceplate-back-ic1-transistors.jpg](../hardware/photos/faceplate-back-ic1-transistors.jpg) | Back side: `IC1`, test points `TP300–TP308`, `CL1` pads, and transistor group (2026-11-26) |
| [faceplate-back-ic1-lower.jpg](../hardware/photos/faceplate-back-ic1-lower.jpg) | Back side: `IC1`, lower PCB area, and key-switch row (2026-11-26) |
| [faceplate-back-upper-label.jpg](../hardware/photos/faceplate-back-upper-label.jpg) | Back side: upper PCB area, key switches, and top of `J1` (2026-11-26) |
| [display-module-back-6pin.jpg](../hardware/photos/display-module-back-6pin.jpg) | Back of removable display module showing the white housing and 6 terminal pins at one end (2026-11-26) |
| [display-module-label-vp7s7f-asy105a-ab.jpg](../hardware/photos/display-module-label-vp7s7f-asy105a-ab.jpg) | Display frame stamp `MAJ050T001A M11G28704 VP7S7F-ASY105A-AB` |
| [display-module-housing-yh-bl06083.jpg](../hardware/photos/display-module-housing-yh-bl06083.jpg) | Display housing moulding `P9384 YH-BL06083 4 / MAKROLON 2858` |
| [faceplate-j1-connection-diagram.svg](../hardware/photos/faceplate-j1-connection-diagram.svg) | Architecture diagram showing main board ↔ `J1` ↔ `IC1` and display module pads (2026-11-26) |
| [faceplate-back-j1-annotated.jpg](../hardware/photos/faceplate-back-j1-annotated.jpg) | Annotated photo: `J1` pin ends, switching transistors, rotary dial contacts, display holder springs, `CL1`, and `IC1` |
| [faceplate-back-display-annotated.jpg](../hardware/photos/faceplate-back-display-annotated.jpg) | Annotated photo: `IC1`, display module pads (pad 1), series resistors `R181/R182`, and test points |
| [display-module-annotated.jpg](../hardware/photos/display-module-annotated.jpg) | Annotated photo of the 6-pin display module |
| [mainboard-ic900-closeup-annotated.jpg](../hardware/photos/mainboard-ic900-closeup-annotated.jpg) | Annotated main-board close-up: `IC900` / `Y900` / `J602` / `IC701` |
| [mainboard-underside-ribbon-annotated.jpg](../hardware/photos/mainboard-underside-ribbon-annotated.jpg) | Annotated main-board underside showing the 14-wire ribbon socket solder joints |
| [mainboard-underside-ribbon-socket.jpg](../hardware/photos/mainboard-underside-ribbon-socket.jpg), [-top](../hardware/photos/mainboard-underside-top.jpg), [-centre](../hardware/photos/mainboard-underside-centre.jpg), [-bottom-ribbon](../hardware/photos/mainboard-underside-bottom-ribbon.jpg), [-upper-left](../hardware/photos/mainboard-underside-upper-left.jpg) | Unannotated reference photos of the main-board underside |
| [faceplate-label-is3911ab02989.jpg](../hardware/photos/faceplate-label-is3911ab02989.jpg) | Faceplate barcode label `BC1`: `IS3911AB02989` "Island Bezel Satin" (2026-11-26) |

## Bench session with the ESP32 (2026-11-30) `[M]`

The faceplate was driven from an ESP32 with the main board unplugged. Wiring, the corrected protocol roles, and the LCD RAM layout are in [Faceplate and display](../car/faceplate-display.md#bench-bring-up-with-the-esp32-2026-11-30). Results in short:

| Item | Result |
|---|---|
| `IC1` link (`J1-9/10/13`) | ESP32 is I²C slave, `IC1` clocks every transaction. Both `0x81` reads and `0x80` writes complete with every byte ACKed |
| Display link (`J1-11/12`) | Bit-banged master at about `25 kHz` (`20 µs` half period), 52/52 ACKs, frame resent about once per second |
| Buttons | All 25 report correctly and the key ACK `81-70-00-00-00-70` is accepted |
| Rotary knob | Rotation works on `GPIO 32/33` with internal pull-ups. Push does not, because the `J1-8` wire is detached |
| Dimming | Byte 2 = button LEDs, byte 3 = red LCD (swapped versus the in-car inference) |
| Voltage | `J1-9..12` read at most `3.3 V` with the main board unplugged, so no level shifters are needed on the bench |
| LCD bit check | All 320 RAM bits were lit one by one and judged by eye: 193 correct, 98 nothing, 29 elsewhere (`analysis/lcd_manual_map_2026-11-30.json`). Follow-up tools then located every character segment, the clock digits and all status icons (`TP`, `TA-L`, `NEWS`, box around `TP`, round disc icons 1–6 as number plus two halves) and the dashboard font, clock and icons were rebuilt from them, see [LCD RAM layout](../car/faceplate-display.md#lcd-ram-layout-bench-decode-2026-11-30). The automatic camera sweep was dropped |
