# Hardware inventory

[Index](../INDEX.md) · See also: [ESP32](esp32.md) · [Decisions](../decisions.md)

Owned, ordered and still to buy. This replaces the old "Shopping lists - probing kit and build kit" (2026-11-07). Prices in DKK as paid or seen; 1 EUR ≈ 7.46 DKK.

## Owned before the project

| Item | Use | Notes |
|---|---|---|
| ESP32 dev board, CH340 (older) | Sacrificial CAN sniffer for probing; later the "fake cluster" | ESP32-D0WD-V3 rev v3.0, 4 MB flash, 40 MHz crystal, CH340 (esptool, 2026-11-24, [ESP32](esp32.md#identified-on-the-desk-2026-11-24)); PSRAM none expected, not verified. Pin count unknown: count them, 30 or 38 ([Q24](../open-questions.md#questions)). MAC `c8:f0:9e:30:5b:00`; this is the PROBE board with the listen-only sniffer ([Q34](../open-questions.md#questions)) |
| 2× LM-series buck converter (LM2596 class) | Bench / perfboard 12 V → 5 V | 40 V operating / 45 V abs max (TI LM2596) [S]; bench and perfboard only, not load-dump safe ([Power](power.md#component-rules)) |
| 600-piece resistor kit | 68k + 10k ignition divider (if a wire tap is used; not 47k + 10k, [Power](power.md#component-rules)), pull-ups, series resistors | |
| Multimeter | All probing | |
| Soldering gear | | In use |
| Laptop | Flashing, serial logging; powers the ESP32 while probing | Run it on battery |
| JBL CS1214 12" sub (250 W RMS) + large ported box | Mono sub | Box to be rebuilt sealed ([Speakers and sub](speakers-and-sub.md)) |

## Ordered 2026-11-16 (AliExpress), now arriving / arrived

| Item | Qty | Paid (DKK) | Use |
|---|---|---|---|
| ESP32 TypeC CH340C 30-pin (ZAVE Official Store), classic ESP32 | 1 | 47.06 | Main development board (BT, CAN, faceplate). Measured 2026-11-24 with esptool: ESP32-D0WD-V3 rev v3.0, dual core 240 MHz, Wi-Fi + BT, 40 MHz crystal, 4 MB flash, CH340; PSRAM none expected on D0WD, not verified. MAC `40:22:d8:ff:43:50`; currently the desk-only sender, never to the car with that firmware ([Q34](../open-questions.md#questions), [ESP32](esp32.md#identified-on-the-desk-2026-11-24)) |
| SN65HVD230 CAN transceiver module (3.3 V) | 2 | 53.54 | Probing + prototype CAN. **Soldered pins-up** for Dupont. Labelled "CAR" (probe, CTX tied to 3V3) and "BENCH" (desk sender) |
| TXS0108E 8-ch level shifter | 2 | 32.46 | Faceplate lines if 5 V. Being soldered |
| Dupont jumper kit, 40-pin | 1 | 26.88 | Probing and breadboard |
| Multimeter test leads (10 A) | 1 | 15.98 | Probing (use the V/Ω socket for volts) |
| ELM327 mini V2.1 | 1 | 27.05 | Read/clear fault codes; unplug when parked |
| **Total** | | **≈ 203** | |

## Still to buy

| Item | Needed for | Priority | Notes |
|---|---|---|---|
| **Quadlock Y-harness** (or mating connector to build a tap) | [Step 1E](../steps/01e-y-harness-capture.md) capture with stock radio | **High, blocks 1E** | Candidate: **ACV "T-Kabel Ford 40-pin Quadlock" (m/f)**, listed for Mondeo 06/2003-08/2014, about €28 [S, snippet, [masori.de](https://masori.de/en/products/t-kabel-ford-40pin-quadlock)]; also gives mating halves for the final PCB adapter lead [I] ([Quadlock pinout](../car/quadlock-pinout.md#connector-and-parts)). Check the plug variant (40-pin A/B/C) first |
| Breadboard (full size) + jumper wires | [Step 3](../steps/03-bench-emulation.md) | Medium | Logic only, no 12 V |
| Bench supply with current limit (or 12 V adapter + current-limited buck like XL4015/DPS3005) | [Step 2](../steps/02-bench-faceplate.md) | Medium | 13.8 V, start at 1 A, never above 16 V. XL4015 8-36 V in [S]; DPS3005 6-40 V in [S, secondary: listing]; feed from a ≤ 24 V adapter |
| Faceplate signal capture tool | [Step 2](../steps/02-bench-faceplate.md) | Open | Not a logic analyser ([F16](../decisions.md#made)); method open, [Q29](../open-questions.md#questions) |
| Inline fuse holders + mini blade fuses, add-a-fuse tap | Step 4 | Later | |
| TVS: **SMBJ33A** (VC 53.3 V) or **SM8S33A(HM3)** for unclamped load dump [S]; never a VBR < 35 V part on the input [S, ADI]. Schottky diodes, Schottky clamp to 3V3 (e.g. BAT54S [U]) + 100 nF for the ADC | Step 4 / PCB | Later | See [Power](power.md#component-rules) |
| LM74700-Q1 + N-MOSFET (reverse polarity) [S] | Step 4 / PCB | Later | Or a series Schottky |
| ESD2CAN24-Q1 (CAN ESD) [S] | PCB | Later | [CAN transceiver](can-transceiver.md#final-pcb-notes) |
| High-side switch for the B2 SW A+ output (well under 400 mA) | Step 4 / PCB | Later | Part not chosen [U]; [Quadlock pinout](../car/quadlock-pinout.md#block-b-12-pins--xy-black) |
| **TPS54360** buck (4.5-60 V in, 65 V abs max, 3.5 A) [S] | Step 4 / PCB | Later | Load-dump margin. (LM2678 dropped: it is an 8-40 V part [S]) |
| Perfboard, female headers | Step 4 | Later | Modules plug in |
| FFC/FPC breakout boards | Step 2/3 | After pitch measured | |
| 6-pin header, tactile buttons for EN/BOOT, ESD parts | PCB | Later | |
| Mic: INMP441 (I2S, **omnidirectional**, 1.62-3.63 V, SNR 61 dBA, −26 dBFS) [S, secondary: TDK datasheet via [Digi-Key copy](https://www.digikey.cn/htmldatasheets/production/1431884/0/0/1/inmp441-datasheet.html) / [Farnell](https://uk.farnell.com/tdk-invensense/inmp441acez/mic-mems-omni-dir-9lga/dp/2070709) "MIC MEMS OMNI-DIR"] or MAX9814 (2.7-5.5 V, AGC, gain 40/50/60 dB, 2 V mic bias; directivity set by the capsule used) [S] [MAX9814](https://www.analog.com/en/products/max9814.html). A truly directional capsule is still to be chosen [U]. Shielded lead | Step 4 call test | Later | Unless factory mic reused (D8) |
| OBD2 pigtail breakout | Optional | Low | Second tap for the radio's **MM-CAN on pins 1/8** [S, community lead]; MS-CAN is on 3/11 [S] |
| CH340G / CP2102 USB-UART adapter | Flashing bare modules on the PCB | Later | 3.3 V jumper; no DTR/RTS means manual EN/BOOT |
| DSP board (see [Audio and DSP](audio-dsp.md)) | Step 5 | Later | Candidate: ADAU1452 + CS42448 6in8out, AliExpress 1005012872817134, DKK 188.71 + 106.15 shipping (seen 2026-11-19). Consider two (spare) |
| Amps (multi-channel class-D, RCA in, remote) + sub amp | Step 5 | Later | |
| Speaker wire for extra runs, possibly new drivers | Step 5 | Later | |
| Ground-loop isolator | Step 5 | Only if hum | |
| Custom PCB (JLCPCB/PCBWay) | Step 6 | Last | |
| Isolated CAN transceiver (ISO1050 / ADM3053), or TCAN1043-Q1 / TJA1043 (non-isolated, ±58 V bus, silent mode + INH wake) [S] | Step 6 | Optional | |
| Bluetooth module with DSP (BM83 / QCC30xx) | Fallback for D4 | Only if calls fail | |
| Second ESP32 (S3 or classic) | D3/D6/D7 | Optional | |

## Decided against / skipped

- **Logic analyser** (the source list had a 24 MHz 8-ch USB unit, sigrok fx2lafw, about DKK 60-90): not bought and will not be bought, final ([F16](../decisions.md#made)). Capture methods must use owned tools (ESP32s, multimeter).
- Back-probe pins, grabber clips (owner's choice, [F6](../decisions.md#made)).
- candleLight/CANable (the ESP32 is the sniffer).
- MCP2515 / HS-CAN ([F7](../decisions.md#made)).
- XIAO ESP32-S3 (listing price was misleading: headers only; no Classic BT).
- ESP8266 (no Bluetooth).
- Pico W/2 W as main chip (no HFP).
- PCM5102A-only plan (superseded by the DSP plan, still an option for 2-4 ch).
- MAX98357A (2.5-5.5 V, 3.2 W into 4 Ω at 5 V class-D speaker amp [S] [MAX98357A](https://www.analog.com/en/products/max98357a.html): wrong part for line out).
- LM2678 as the "60 V-class" buck: it is an 8-40 V / 45 V abs max part [S] [TI LM2678](https://www.ti.com/lit/ds/symlink/lm2678.pdf).
- Arduino / pschatzmann ESP32-A2DP for bench tests: ESP-IDF only ([F17](../decisions.md#made), Q32).
