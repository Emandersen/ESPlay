# ESP32

[Index](../INDEX.md) · See also: [Pin plan](../firmware/pin-plan.md) · [Firmware architecture](../firmware/architecture.md) · [Bluetooth](../firmware/bluetooth.md) · [Baseboard](baseboard-pcb.md) · [Inventory](inventory.md)

## Why the classic ESP32 ([F3](../decisions.md#made))

| Need | Classic ESP32 | Notes |
|---|---|---|
| Classic Bluetooth (A2DP music, HFP calls) | Yes (BT 4.2 BR/EDR + LE) | S3, C3, C6, H2 are **BLE only** [S] |
| CAN | 1 TWAI controller, no CAN FD, external transceiver needed [S] | Enough for the radio's MM-CAN only |
| I2S | 2 ports [S] | TDM is not supported on the classic ESP32 in ESP-IDF (no `SOC_I2S_SUPPORTS_TDM` in the esp32 [soc_caps.h](https://github.com/espressif/esp-idf/blob/master/components/soc/esp32/include/soc/soc_caps.h), present for ESP32-S3) [S], so 2 stereo outputs max. MCLK output is only possible on GPIO0, GPIO1 or GPIO3 [S] [ESP-IDF I2S](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/i2s.html) |
| CPU / RAM | 2× LX6 240 MHz, 520 KB SRAM | PSRAM only on WROVER |
| Software maturity | Best (ESP-IDF, Arduino, Bluetooth components) | |

Other Classic-BT chips: **ESP32-S31** (in production since Jul 2026, ESP-IDF preview only, A2DP/HFP unverified: revisit for a later PCB) and **ESP32-E22** (announced, not usable yet). The ESP32-S3 is fine as a *second* chip (CAN, faceplate, BLE nav, software DSP) but not for A2DP/HFP. **For now the project uses the classic ESP32 only** (owner, 2026-11-24, [F17](../decisions.md#made)); S3 options elsewhere are later options.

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

Note: randomnerdtutorials calls 40 mA the "absolute maximum" per GPIO and lists GPIO4 as a strapping pin [S, secondary, [randomnerdtutorials](https://randomnerdtutorials.com/esp32-pinout-reference-gpios/)]. The datasheet lists 40 mA as a typical source current at VOH ≥ 2.64 V, not an absolute maximum, and lists only GPIO0, 2, 5, 12 (MTDI) and 15 (MTDO) as strapping pins (Table 3-1). Use the datasheet ([K19](../open-questions.md#conflicts-between-sources)).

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

Both ESP32 boards are **used interchangeably** (owner, 2026-11-27: the earlier idea of dedicating one ESP32 permanently as the CAN probe was scrapped; either board can be flashed with the sniffer, sampler, desk-sender, or prototype firmware as needed).

| Board | Notes |
|---|---|
| Older ESP32 CH340 dev board (30 pins, [Q24](../open-questions.md#questions)), micro-USB | MAC `c8:f0:9e:30:5b:00`; interchangeable |
| New ESP32 TypeC CH340C 30-pin (ZAVE), USB-C | MAC `40:22:d8:ff:43:50`; interchangeable |

### Identified on the desk (2026-11-24)

Measured 2026-11-24 with esptool (`esptool.py flash_id`) and USB descriptors, two boards connected. Both boards: **ESP32-D0WD-V3, chip revision v3.0**, dual core 240 MHz, Wi-Fi + BT, **4 MB flash**, 40 MHz crystal, **CH340 USB-serial** (measured on the desk; not a car measurement). **PSRAM: none expected** on D0WD modules [I], **not verified** (check, e.g. with a PSRAM-enabled ESP-IDF boot log, only if it ever matters [I]). Both show up as CH340 (USB ID 1a86:7523) with no unique serial number, and `/dev/ttyUSB0/1` swap between replugs: **identify boards by MAC**.

| MAC | Flash maker ID | CH340 bcdDevice | Which board | Role |
|---|---|---|---|---|
| `c8:f0:9e:30:5b:00` | 0x5E | 81.33 | **Older CH340 board** (micro-USB, 2026-11-25) | Interchangeable (2026-11-27) |
| `40:22:d8:ff:43:50` | 0xC4 | 2.64 | **New ZAVE board** (USB-C, 2026-11-25) | Interchangeable (2026-11-27) |

Matched 2026-11-25: the owner unplugged the ZAVE board and esptool read `c8:f0:9e:30:5b:00` on the board left connected ([Q34](../open-questions.md#questions)). The MAC is a permanent ID: Espressif's base MAC is "pre-programmed into the ESP32 eFuse in the factory" [S, [ESP-IDF misc system API](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/misc_system_api.html)], so it is the same on any PC or USB port. Firmware can override the MAC it uses, but `esptool.py read_mac` reads the eFuse value, so it always identifies the board. `probe/tools/desk-check.sh` finds the boards by these MACs.

The owner could not find a GPIO4 pin on either board (stated 2026-11-24); on the **probe/desk wiring only**, TWAI RX is wired to **GPIO33** on both. This is not the production board's CAN pin: the production pin assignment stays as in the [Pin plan](../firmware/pin-plan.md#proposed-assignment) (TWAI RX GPIO4). The probe wiring diagram is not polished yet (owner, 2026-11-24).

Board notes: avoid "32U" variants (need an external antenna); "FT232" labels on some listings are likely wrong; 30-pin vs 38-pin is just which GPIOs are broken out.

## PSRAM

Not needed to start. If memory gets tight with BT + CAN + faceplate ([step 3](../steps/03-bench-emulation.md) measures it, [Q26](../open-questions.md#questions)), the final PCB can use a WROVER-E module. It has the same 38-pad order as WROOM-32E with pads 27/28 (GPIO16/17) NC because the PSRAM uses them [S], but **the module is longer: WROVER-E 18.0 × 31.4 mm vs WROOM-32E 18.0 × 25.5 mm** [S] ([WROVER-E datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-wrover-e_esp32-wrover-ie_datasheet_en.pdf), [WROOM-32E datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf)). Whether the pad positions coincide exactly: check both land patterns before relying on a swap [U]. Lay the PCB out for the larger outline and antenna keep-out ([Baseboard](baseboard-pcb.md)). **Keep GPIO16/17 unused** so that swap stays possible ([Pin plan](../firmware/pin-plan.md)).

## Flashing

- On dev boards the CH340/CH340C is only a USB-to-serial bridge (flashing + serial monitor). The classic ESP32 has no native USB.
- Flash mode: GPIO0 (BOOT) held low while EN (reset) is released. Dev boards do this automatically via DTR/RTS.
- On the final PCB ([F10](../decisions.md#made)): a **6-pin header** (3V3, GND, TX, RX, EN, IO0) plus EN and BOOT buttons. Flash with:
  - a CH340G/CP2102 USB-UART adapter set to 3.3 V (without DTR/RTS: hold BOOT, tap EN, release BOOT), or
  - another ESP32 dev board's USB chip, with that board's own ESP32 held in reset (EN tied to GND), wired TX→TX, RX→RX (the dev board's labels refer to its ESP32, so they pass straight through).
- The USB-UART adapter must drive **3.3 V logic** (ESP32 RX pin max VDD + 0.3 V [S]).
- When flashing on the baseboard, power from the board's 5 V and leave the adapter's 3V3 disconnected (no two 3.3 V sources). Espressif's DevKitC guide: power the board from exactly one of USB, the 5V pin or the 3V3 pin, "otherwise the board and/or the power supply source can be damaged" [S] [DevKitC guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html). Whether the ZAVE/CH340 clones have a diode between USB 5 V and the 5V pin is [U]: inspect the board (look for an SS14/1N5819-class diode) before feeding 5V while USB is connected.
- The dev-board LDO is likely an AMS1117-3.3 (common on CH340 boards, not confirmed for the ZAVE board [U]): input abs max 15 V, dropout ≤ 1.3 V at 0.8 A [S] [AMS1117](http://www.advanced-monolithic.com/pdf/ds1117.pdf), so its 5 V pin needs ≥ about 4.6 V under load [I].
- Later: OTA over Wi-Fi, at standstill only (Wi-Fi disturbs Bluetooth).

## Alternatives looked at

| Option | Verdict |
|---|---|
| ESP8266 | No Bluetooth. No |
| Raspberry Pi Pico W / 2 W (CYW43439) | A2DP works via BTstack, **SCO/HFP unsupported** (BTstack author, May 2025). CAN only via can2040 (PIO software CAN) or external MCP2515. Not the main chip |
| Pico 2 / RP2350 as faceplate co-processor | Only if faceplate timing needs PIO (D3) |
| Waveshare RP2350-CAN | Exists; same Bluetooth limits |
| XIAO ESP32-S3 | BLE only; listing price was for headers. Not bought |
| Dedicated BT module (BM83, QCC30xx) | Fallback if call quality fails (D4) |
