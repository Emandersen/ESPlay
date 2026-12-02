# ESP32

[Index](../INDEX.md) · See also: [Pin plan](../firmware/pin-plan.md) · [Firmware architecture](../firmware/architecture.md) · [Bluetooth](../firmware/bluetooth.md) · [Baseboard](baseboard-pcb.md) · [Inventory](inventory.md)

## Why the classic ESP32

| Need | Classic ESP32 | Notes |
|---|---|---|
| Classic Bluetooth (A2DP music, HFP calls) | Yes (BT 4.2 BR/EDR + LE) | S3, C3, C6, H2 are **BLE only** `[S]` |
| CAN | 1 TWAI controller, no CAN FD, external transceiver needed `[S]` | Enough for the radio's MM-CAN only |
| I2S | 2 ports `[S]` | TDM is not supported on the classic ESP32 in ESP-IDF (no `SOC_I2S_SUPPORTS_TDM` in the esp32 [soc_caps.h](https://github.com/espressif/esp-idf/blob/master/components/soc/esp32/include/soc/soc_caps.h), present for ESP32-S3) `[S]`, so 2 stereo outputs max. MCLK output is only possible on GPIO0, GPIO1 or GPIO3 `[S]` [ESP-IDF I2S](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/i2s.html) |
| CPU / RAM | 2× LX6 240 MHz, 520 KB SRAM | PSRAM only on WROVER |
| Software maturity | Best (ESP-IDF, Bluetooth components) | |

Other Classic-BT chips: **ESP32-S31** (in production since Jul 2026, ESP-IDF preview only, A2DP/HFP unverified: revisit for a later PCB) and **ESP32-E22** (announced, not usable yet). The ESP32-S3 is suitable as an auxiliary co-processor (CAN, faceplate, BLE nav, or external TFT display on Faceplate board's Extension Module Bus) but not for Classic Bluetooth `A2DP/HFP`. Both Main board (`ESP32 #1`) and Faceplate board (`ESP32 #2`) use the classic ESP32.

## Electrical limits (ESP32-D0WD-V3)

From the ESP32 Series Datasheet v5.3 [S] [datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf).

| Item | Value | Label |
|---|---|---|
| Supply (VDD3P3, VDD3P3_RTC, VDDA), chip with 3.3 V flash | 3.0-3.6 V, 3.3 V typ | [S] Table 5-2 |
| Absolute max on supply pins | −0.3 to 3.6 V | [S] Table 5-1 |
| External supply must deliver | ≥ 0.5 A | [S] Table 5-2 |
| Logic input high / low | VIH ≥ 0.75 × VDD (2.48 V at 3.3 V); VIL ≤ 0.25 × VDD (0.83 V) | [S] Table 5-3 |
| Max input voltage on a GPIO | VDD + 0.3 V (≈ 3.6 V). **Not 5 V tolerant** | [S] Table 5-3 (VIH max) |
| Output high / low | VOH ≥ 0.8 × VDD; VOL ≤ 0.1 × VDD | [S] |
| Source current per pin | ≈ 40 mA typ at max drive strength with VOH ≥ 2.64 V, falling to ≈ 29 mA as more pins source (VDD3P3_CPU / RTC domains); VDD_SDIO domain 20 mA typ | [S] Table 5-3 + note 2 |
| Sink current per pin | 28 mA typ (VOL = 0.495 V, max drive strength) | [S] |
| Cumulative IO output current | 1200 mA absolute max | [S] Table 5-1 |
| Internal pull-up / pull-down | ≈ 45 kΩ (not on GPIO34-39) | [S] |
| Design rule for this project | Keep each GPIO load ≤ 10 mA (LEDs via ≥ 330 Ω, MOSFET gates via 100 Ω-1 kΩ); the 40 mA / 28 mA figures are typical capability, not ratings | [I] |
| RF current peaks (3.3 V) | Wi-Fi TX 802.11b 19.5 dBm 240 mA; BT/BLE TX 0 dBm 130 mA; RX 95-100 mA | [S] Table 5-4 |
| ESD (chip) | HBM ±2000 V, CDM ±500 V. Pins taken off-board need external ESD protection | [S] Table 5-5 |

Note: randomnerdtutorials calls 40 mA the "absolute maximum" per GPIO and lists GPIO4 as a strapping pin `[S, secondary,` [randomnerdtutorials](https://randomnerdtutorials.com/esp32-pinout-reference-gpios/)`]`. The datasheet lists 40 mA as a typical source current at `VOH ≥ 2.64 V`, not an absolute maximum, and lists only `GPIO0, 2, 5, 12 (MTDI)` and `15 (MTDO)` as strapping pins (Table 3-1). The Espressif datasheet governs ([Open questions and source conflicts](../open-questions.md#conflicts-between-sources)).

## Family table (2026-11-16)

Sources: ESP32 chip guide 2026 (randomnerdtutorials), JLCPCB ESP32 versions guide ([Sources](../reference/sources.md#esp32-bluetooth-audio)).

| Chip | CPU | SRAM | Bluetooth | I2S | Status |
|---|---|---|---|---|---|
| ESP32 | 2× LX6 240 MHz | 520 KB | 4.2 Classic + LE | 2 | Mature |
| ESP32-S2 | 1× LX7 240 MHz | 320 KB | none | 1 | |
| ESP32-S3 | 2× LX7 240 MHz | 512 KB | LE 5 only | 2 | |
| ESP32-S31 | 2× RISC-V 320 MHz | 512 KB | LE 5.4 + Classic | n/p | Preview SDK |
| ESP32-C3 | 1× RISC-V 160 MHz | 400 KB | LE 5 | 1 | |
| ESP32-C5 | 1× RISC-V 240 MHz | 384 KB | LE 5 | 1 | Wi-Fi 6 dual-band |
| ESP32-C6 | 1× RISC-V 160 MHz | 512 KB | LE 5 | 1 | |
| ESP32-H2 | 1× RISC-V 96 MHz | 320 KB | LE 5 | 1 | No Wi-Fi |
| ESP32-P4 | 2× RISC-V 400 MHz | 768 KB | none | 3 | No radio |
| ESP32-E22 | 2× RISC-V 500 MHz | n/p | Classic + LE 5.4 | n/p | Announced |

## Boards in hand

The two development boards run any of the probing firmware (CAN sniffer, 16-channel DMA logic analyzer, desk sender), but their **headers differ** (silkscreen read on 2026-12-01 `[M]`): the micro-USB board is a 38-pin ESP32-DevKitC-style board, the USB-C ZAVE board a 30-pin DOIT-style board.

| Board | Header | Details |
|---|---|---|
| Older ESP32 CH340 dev board (micro-USB) | **38-pin** (2 × 19), same order as Espressif's ESP32-DevKitC V4 | Factory MAC `c8:f0:9e:30:5b:00`. Matches the prototype socket of **Main board 1** (ESP32 #1) |
| New ESP32 Type-C CH340C dev board (ZAVE, USB-C) | **30-pin** (2 × 15), DOIT DevKit V1 order | Factory MAC `40:22:d8:ff:43:50`. Matches the prototype socket of the **Faceplate board** (ESP32 #2) |

Header order, counted from the USB end towards the module `[M, 2026-12-01]`:

| Board | Left row | Right row |
|---|---|---|
| Micro-USB, 38-pin | 5V, CMD, D3, D2, 13, GND, 12, 14, 27, 26, 25, 33, 32, 35, 34, VN (39), VP (36), EN, 3V3 | CLK, SD0, SD1, 15, 2, 0, 4, 16, 17, 5, 18, 19, GND, 21, RX, TX, 22, 23, GND |
| ZAVE USB-C, 30-pin | VIN (5 V), GND, 13, 12, 14, 27, 26, 25, 33, 32, 35, 34, VN (39), VP (36), EN | 3V3, GND, 15, 2, 4, 16, 17, 5, 18, 19, 21, RX0, TX0, 22, 23 |

The 38-pin order matches Espressif's ESP32-DevKitC V4 header tables J2/J3 (which count from the module end) `[S,` [ESP32-DevKitC user guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html)`]`; on the micro-USB board the silkscreen "1" at the IO4 position is a worn "4". Row spacing, measured on 2026-12-01 from the same face of Dupont housings plugged onto each row: the micro-USB board is **`25.40 mm` (1.0″)** (read as `25.15 mm`) and the USB-C ZAVE board **`22.86 mm` (0.9″)** (read as `23.09 mm`); both readings sit about `0.24 mm` low, a consistent offset of the method, and round to the nearest `2.54 mm` multiple `[M]`. The prototype sockets use these values.

### Identified on the desk (2026-11-24)

Queried on 2026-11-24 via `esptool.py flash_id` and USB descriptors. Both boards use the **`ESP32-D0WD-V3` (silicon revision v3.0)** dual-core 240 MHz MCU with Wi-Fi + Classic Bluetooth, **4 MB flash**, a 40 MHz crystal, and a **CH340 USB-serial bridge** (USB ID `1a86:7523`). Because CH340 bridges report no unique USB serial string and `/dev/ttyUSB0` / `/dev/ttyUSB1` can swap on reconnect, tooling (`probe/tools/desk-check.sh` and `esp-info`) identifies each board by its permanent factory eFuse MAC address `[S,` [ESP-IDF misc system API](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/misc_system_api.html)`]`:

| Factory eFuse MAC | Flash maker ID | CH340 `bcdDevice` | Board | Role |
|---|---|---|---|---|
| `c8:f0:9e:30:5b:00` | `0x5E` | `81.33` | **Older CH340 board** (micro-USB) | Prototype ESP32 #1 (38-pin) |
| `40:22:d8:ff:43:50` | `0xC4` | `2.64` | **New ZAVE board** (USB-C) | Prototype ESP32 #2 (30-pin) |

**`GPIO4` is broken out on both boards** (corrected 2026-12-01; earlier docs said it was not). The **probing and desk-bus wiring** still routes TWAI CAN RX to **`GPIO33`** because that wiring already exists and works; see the [Pin plan](../firmware/pin-plan.md#proposed-assignment-dual-esp32-split-across-main-board-and-faceplate-board) for the prototype PCB assignment.

Board notes: avoid "32U" variants (need an external antenna); "FT232" labels on some listings are likely wrong; 30-pin vs 38-pin is which pins are broken out (the 38-pin board also brings out GPIO0 and the six flash pins, which must stay unconnected).

## PSRAM

**Decided 2026-12-01: ESP32 #1 (amplifier side) gets PSRAM via a `WROVER-E`; ESP32 #2 (Faceplate) stays `WROOM-32E`.** Bluetooth audio, hands-free, DSP control and DAB+ mixing on ESP32 #1 benefit from the extra RAM; `GPIO16/17` are given up on ESP32 #1 for it. **The prototype will most likely run on the WROOM micro-USB board without PSRAM** (2026-12-02), so the prototype firmware has to fit in the internal 520 KB SRAM; Wi-Fi is off on ESP32 #1, which frees a large share of it `[I]`. If it runs short, Espressif's **ESP32-DevKitC-VE** (`WROVER-E`, 8 MB flash, 8 MB PSRAM) drops into the same 38-pin socket, with `GPIO16/17` "reserved for internal use" `[S,` [ESP32-DevKitC user guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html)`]`. On the product board the `WROVER-E` footprint is used for ESP32 #1. It shares the same 38-pad pinout order as `WROOM-32E` with pads 27/28 (`GPIO16/17`) unconnected externally because the internal PSRAM uses them `[S]`, though **the module is longer: `WROVER-E` measures `18.0 × 31.4 mm` vs `WROOM-32E` at `18.0 × 25.5 mm`** `[S]` ([WROVER-E datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-wrover-e_esp32-wrover-ie_datasheet_en.pdf), [WROOM-32E datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf)). Lay the PCB out with clearance for the larger outline and antenna keep-out ([Baseboard and final PCB](baseboard-pcb.md)), and **keep `GPIO16/17` unused** so a drop-in swap remains possible ([Pin plan](../firmware/pin-plan.md)).

## Flashing

- On dev boards the CH340/CH340C is only a USB-to-serial bridge (flashing + serial monitor). The classic ESP32 has no native USB.
- Flash mode: `GPIO0 (BOOT)` held low while `EN` (reset) is released. Dev boards do this automatically via `DTR/RTS`.
- On the final PCBs: a **6-pin header** (`3V3, GND, TX, RX, EN, IO0`) plus `EN` and `BOOT` tactile buttons. Flash with:
  - a CH340G/CP2102 USB-UART adapter set to 3.3 V (without DTR/RTS: hold BOOT, tap EN, release BOOT), or
  - another ESP32 dev board's USB chip, with that board's own ESP32 held in reset (EN tied to GND), wired TX→TX, RX→RX (the dev board's labels refer to its ESP32, so they pass straight through).
- The USB-UART adapter must drive **3.3 V logic** (ESP32 RX pin max VDD + 0.3 V [S]).
- When flashing on the baseboard, power from the board's 5 V and leave the adapter's 3V3 disconnected (no two 3.3 V sources). Espressif's DevKitC guide: power the board from exactly one of USB, the 5V pin or the 3V3 pin, "otherwise the board and/or the power supply source can be damaged" [S] [DevKitC guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html). Whether the ZAVE/CH340 clones have a diode between USB 5 V and the 5V pin is [U]: inspect the board (look for an SS14/1N5819-class diode) before feeding 5V while USB is connected.
- The dev-board LDO is likely an AMS1117-3.3 (common on CH340 boards, not confirmed for the ZAVE board [U]): input abs max 15 V, dropout ≤ 1.3 V at 0.8 A [S] [AMS1117](http://www.advanced-monolithic.com/pdf/ds1117.pdf), so its 5 V pin needs ≥ about 4.6 V under load [I].
- Later: OTA over Wi-Fi on `ESP32 #2` only, at standstill. `ESP32 #1` keeps Wi-Fi off and is flashed over its dev board's USB port.

## Alternatives looked at

| Option | Verdict |
|---|---|
| ESP8266 | No Bluetooth. No |
| Raspberry Pi Pico W / 2 W (CYW43439) | A2DP works via BTstack, **SCO/HFP unsupported** (BTstack author, May 2025). CAN only via can2040 (PIO software CAN) or external MCP2515. Not the main chip |
| Pico 2 / RP2350 as faceplate co-processor | Not needed; `ESP32 #2` drives both `J1` I²C buses and the rotary encoder directly ([Decisions](../decisions.md#settled-decisions)) |
| Waveshare RP2350-CAN | Exists; same Bluetooth limits |
| XIAO ESP32-S3 | BLE only; listing price was for headers. Not bought |
| Dedicated BT module (BM83, QCC30xx) | Fallback only if ESP32 `HFP` call quality proves insufficient on `ESP32 #1` ([Decisions](../decisions.md#open-decisions-to-be-settled-by-bench-or-vehicle-testing)) |
