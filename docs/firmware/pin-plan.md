# ESP32 pin plan (classic ESP32, 30-pin dev board)

[Index](../INDEX.md) · See also: [ESP32](../hardware/esp32.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Audio and DSP](../hardware/audio-dsp.md) · [Faceplate](../car/faceplate-display.md) · [Power](../hardware/power.md) · [Baseboard](../hardware/baseboard-pcb.md)

**Status: updated 2026-11-28 after Step 2 J1 protocol decode ([F24](../decisions.md#made)) and the 2-Board Universal Architecture ([F25](../decisions.md#made)).** All GPIOs are 3.3 V logic and not 5 V tolerant ([Level shifters](../hardware/level-shifters.md)). Under **[F25](../decisions.md#made)**, pin duties split cleanly across **`ESP32 #1` (Board 1: Audio / Classic BT / Mic / DSP-Amp Core)** and **`ESP32 #2` (Board 2: Faceplate J1 / Car Extremities / Wi-Fi+BLE Config Host / Extension Bus)**.

## Restricted pins

| GPIO | Restriction |
|---|---|
| 6-11 | Do not use: internal SPI flash |
| 16, 17 | Do not use: PSRAM on WROVER modules; keep free so a WROVER can be dropped in later |
| 1, 3 | Do not use: UART0 (flashing + serial log) |
| 0 | Do not use: BOOT strap (button) |
| 34, 35, 36, 39 | Input only: fine for sensing, can't drive outputs (used below as inputs) |

Strapping pins (sampled at reset, ESP32 datasheet v5.3 §3) [S] [datasheet](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf):

| GPIO | Internal default | Function at reset | Rule for this design |
|---|---|---|---|
| 0 | pull-up (1) | 0 = download mode (with GPIO2 = 0) | Do not use (BOOT button) |
| 2 | pull-down (0) | must be 0 or floating to enter download mode | Output after boot only; nothing that pulls it high at reset |
| 12 (MTDI) | pull-down (0) | 1 = VDD_SDIO from 1.8 V LDO → 3.3 V flash browns out, boot fails | Must be low at reset: 10 kΩ pull-down, no load that pulls up |
| 15 (MTDO) | pull-up (1) | 0 = silences the boot log on U0TXD; also SDIO timing | Leave high at reset |
| 5 | pull-up (1) | SDIO slave timing only | Harmless for boot; still keep the default level |

Hold time: strapping levels must be valid for ≥ 1 ms after CHIP_PU (EN) goes high [S] Table 3-2.

Boot glitches: GPIO1, 3, 5, 14, 15 (and 6-11) change state or output PWM during boot [S, secondary: [randomnerdtutorials](https://randomnerdtutorials.com/esp32-pinout-reference-gpios/) pin reference, single source; not in the Espressif datasheet text]. Anything on 5/14/15 (faceplate CS, second DAC data, spare) must tolerate toggling for the first ~100 ms, or be gated (e.g. the amps muted, the faceplate held in reset) [I].

GPIO36/39 errata: while SAR ADC1/ADC2 or the AMP is powered on, GPIO36 and GPIO39 inputs are pulled down for about 80 ns (affects rev v3.0/v3.1, no fix) [S] [ESP32 errata](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/) (GPIO-3.11). Fine for analog sensing; do not use 36/39 as edge-interrupt digital inputs.

ADC: use ADC1 only (GPIO32-39). ADC2 is shared with Wi-Fi; with Wi-Fi started, ADC2 reads fail (ESP_ERR_TIMEOUT in ESP-IDF v4.4) [S] [ESP-IDF v4.4 ADC](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-reference/peripherals/adc.html). Accurate range at 12 dB attenuation: 150-2450 mV; above about 2450 mV accuracy degrades [S] (same page + datasheet Table 4-3 note). Put 100 nF from each ADC pin to GND (the datasheet characterises the ADC with an external 100 nF) [S].

Per-pin current: design ≤ 10 mA per GPIO [I] (datasheet capability ≈ 40 mA source / 28 mA sink typical, cumulative abs max 1200 mA [S]; [ESP32](../hardware/esp32.md#electrical-limits-esp32-d0wd-v3)).

I2S MCLK: on the classic ESP32 it can only be output on GPIO0, 1 or 3 [S] [ESP-IDF I2S](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/i2s.html), and all three are reserved above. So any DAC/codec/DSP must run without MCLK from the ESP32 (PCM5102A: internal PLL from BCK [S]; DSP/codec boards: own crystal or ASRC). See [Audio and DSP](../hardware/audio-dsp.md#clocking-who-is-i2s-master).

## Proposed assignment (2-ESP32 Split, [F24](../decisions.md#made) & [F25](../decisions.md#made))

### Board 1 — `ESP32 #1` (Audio, Classic BT Audio, Mic & DSP/Amp Core)

| Function | GPIO | Notes |
|---|---|---|
| `I2S0` BCLK → `1..4× TAS5825M` & `PCM5122` Sub DAC (or bench `PCM5102A`) | 26 | 3-wire stereo `I2S0` master (no MCLK needed; chips use internal PLL from BCLK [S]) |
| `I2S0` WS / LRCK | 25 | Shared across all `TAS5825M` amps + `PCM5122` Sub DAC |
| `I2S0` DOUT | 13 | Shared stereo PCM data out |
| `I2S1` BCLK (Mic) | 32 | Digital `I²S` microphone (`INMP441`) or `I²S` mic ADC |
| `I2S1` WS (Mic) | 33 | |
| `I2S1` DIN (Mic data in) | 35 | Input only, fits a mic |
| `I²C` SDA (DSP/Amp control: `TAS5825M` `0x4C..0x4F` + `PCM5122` `0x4A`) | 21 | Configures 8-ch active crossovers, 15-band EQ, delays, limiters & Sub RCA modulation |
| `I²C` SCL | 22 | |
| Inter-board `UART2` RX ← `ESP32 #2` (Board 2) | 18 | Receives volume/DSP/EQ updates, button actions & track commands from Board 2 |
| Inter-board `UART2` TX → `ESP32 #2` (Board 2) | 19 | Sends `AVRCP` track title/artist, call status & amp telemetry to Board 2 |
| Amp `/PDN` / Mute & Sub Amp Remote enable | 12 | 10 kΩ pull-down keeps amps muted/off at boot **and** satisfies the MTDI boot strap (`GPIO12 = 0`) [S] |
| Amp `/FAULT` & `/WARN` sense ← `TAS5825M` | 34 | Input-only monitor for thermal/clipping warning |

### Board 2 — `ESP32 #2` (Faceplate J1, Car Extremities, Wi-Fi/BLE Config Host & Extension Bus)

| Function | GPIO | Notes |
|---|---|---|
| **Display `I²C` SDA (`J1-11 Blue`, `~125 kHz` to `0x70` `PCF8576`)** | 21 | Via 3.3 V ↔ 5 V open-drain shifter (`BSS138` / `TXS0108E`) [M, 2026-11-28] |
| **Display `I²C` SCL (`J1-12 Blue-up`, `~125 kHz`, 469 clocks/frame)** | 22 | Via 3.3 V ↔ 5 V open-drain shifter [M] |
| **Faceplate `IC1` `I²C` SDA (`J1-9 White`, `~2.4 kHz` 6-byte frames)** | 18 | Via 3.3 V ↔ 5 V open-drain shifter (`80-40` keys, `81-50` dimmer PWM) [M] |
| **Faceplate `IC1` `I²C` SCL (`J1-10 Yellow`, `~2.4 kHz`, 55 clocks/frame)** | 19 | Via 3.3 V ↔ 5 V open-drain shifter [M] |
| **Faceplate `IC1` `IRQ` (`J1-13 Orange`, active-LOW `3.3 V`)** | 23 | Direct `3.3 V` output via `1 kΩ` (pulled LOW ~300 µs before `0x81` dimmer/ACK frames) [M] |
| **Rotary Volume Knob Phase A (`J1-6 Green`, `3.07 V` switch to GND)** | 34 | Input-only (`PCNT` quadrature channel A, `10 kΩ` pull-up to `3.3 V`, no 5 V shifter needed) [M] |
| **Rotary Volume Knob Phase B (`J1-7 Red`, `3.07 V` switch to GND)** | 35 | Input-only (`PCNT` quadrature channel B, `10 kΩ` pull-up to `3.3 V`) [M] |
| **Rotary Volume Knob Push (`J1-8 Red-up`, `ON/OFF` switch to GND)** | 32 | GPIO input with pull-up to `3.3 V` [I] |
| **SWC ladder sense (`Quadlock B6`, ref `B8`)** | 39 (VN) | `ADC1` input with RC filter + clamp (compatible with active Wi-Fi Web Server on `ESP32 #2`, since `ADC1` does not conflict with Wi-Fi!) [S] |
| **TWAI CAN RX ← CAN transceiver (`Quadlock A9/A10` MM-CAN)** | 4 | Can be enabled or programmed OFF in firmware ([F25](../decisions.md#made)) |
| **TWAI CAN TX → CAN transceiver (via hardware kill-switch jumper)** | 27 | Disconnected during listen-only probing |
| **Inter-board `UART` TX/RX ↔ `ESP32 #1` (Board 1) & Extension Bus (`SPI / GPIO / ADC1`)** | 13, 14, 25, 26, 33, 36 | Exposed on the Board 1 link and **Board 2 Extension Module Bus** (for a 3rd ESP32 / TFT screen / sensors) |
| **`B2 SW A+` antenna amp switch & backlight rail control** | 12 | 10 kΩ pull-down at reset (MTDI strap) |

## Probing wiring (sniffer)

The full car-side wiring for the sniffer (including A9/A10 and ground) is in [step 1D](../steps/01d-can-listen.md#wiring). ESP32 side:

| ESP32 | CAN module |
|---|---|
| 3V3 | 3V3 |
| GND | GND (and to car body ground) |
| **GPIO33** | R / RXD (CRX). GPIO4 is not broken out on the desk boards (owner, 2026-11-24; [ESP32](../hardware/esp32.md#identified-on-the-desk-2026-11-24)). **Probe wiring only, not the production CAN pin** (owner, 2026-11-24): the production TWAI RX stays GPIO4 as above. The probe wiring diagram is not polished yet |
| (nothing; GPIO27 unwired) | D / TXD → **tie to 3V3** (preferred; the chip's internal pull-up is only ~100 kΩ [S]) ([CAN transceiver](../hardware/can-transceiver.md#listen-only-guarantee-two-layers)) |
| (nothing) | Rs: left as the module has it (Rs layer not used, owner 2026-11-25; [CAN transceiver](../hardware/can-transceiver.md#rs-pin-pin-8-modes)) |

Record in [Status](../status.md) if the actual wiring differs.

## Faceplate sampler wiring (step 2)

For the ESP32 used as a sampler on the live faceplate link ([step 2](../steps/02-bench-faceplate.md#capture-tool-q29)); not the production faceplate pins (those stay TBD above).
- Prefer the input-only **GPIO34/35/36/39** plus ordinary GPIOs; avoid the straps 0/2/5/12/15 and the flash pins 6-11 ([Restricted pins](#restricted-pins)).
- Every channel through a 1-2.2 kΩ series resistor (≤ 3.3 V lines) or a 10k/20k divider (5 V lines); nothing above 6 V; ESP32 powered first; one short ground wire to the radio ground [I].
- If the link is UART: an ESP32 UART RX on an input-only pin (GR used GPIO34/35) [S, GR].
