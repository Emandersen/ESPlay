# ESP32 pin plan (classic ESP32, 30-pin dev board)

[Index](../INDEX.md) · See also: [ESP32](../hardware/esp32.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Audio and DSP](../hardware/audio-dsp.md) · [Faceplate](../car/faceplate-display.md) · [Power](../hardware/power.md) · [Baseboard](../hardware/baseboard-pcb.md)

**Status: proposal [U].** Use it from the first breadboard so the final PCB keeps the same pins and firmware doesn't change. Faceplate pins stay TBD until [step 2](../steps/02-bench-faceplate.md). All GPIOs are 3.3 V logic and not 5 V tolerant ([Level shifters](../hardware/level-shifters.md)).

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

## Proposed assignment

| Function | GPIO | Notes |
|---|---|---|
| TWAI RX ← CAN module R/RXD | 4 | |
| TWAI TX → CAN module D/TXD | 27 | Via the **kill-switch jumper**. During probing: not connected |
| I2S0 BCLK | 26 | To DAC/DSP |
| I2S0 WS / LRCK | 25 | |
| I2S0 DOUT | 13 | |
| I2S1 BCLK | 32 | Second stereo DAC or I2S mic (tentative) |
| I2S1 WS | 33 | |
| I2S1 DIN (mic) | 35 | Input only, fits a mic |
| I2S1 DOUT (second DAC) | 14 | Tentative; 14 toggles at boot [S, secondary], keep amps muted at boot |
| I2C SDA (DSP/codec control) | 21 | |
| I2C SCL | 22 | |
| Faceplate SPI SCK | 18 | TBD after step 2 |
| Faceplate SPI MOSI | 23 | TBD |
| Faceplate SPI MISO / spare | 19 | TBD |
| Faceplate CS / strobe | 5 | Strap pin (pull-up, SDIO timing only) [S]; outputs PWM at boot [S, secondary] → hold the faceplate in reset or ignore activity until the firmware takes the pin |
| Ignition sense (divider, only if the C21 pin 17 wire tap is used; normally ignition is MM-CAN 0x285) | 34 | ADC1, input only, no internal pull resistors [S]; divider 68k/10k + clamp per [Power](../hardware/power.md#component-rules); 100 nF at the pin |
| Illumination sense | 36 (VP) | ADC1. Probably unused: the Mk4 has no illumination wire at the plug (A14 not populated); dimming comes from MM-CAN 0x287/0x289 [S] |
| SWC ladder sense (B6, ref B8) | 39 (VN) | ADC1. **Needed:** the Mk4 SWC is a resistor ladder on B6/B8 even on the CAN plug [S]. Pull-up value and range to be set from the measured ladder (idle ~5 kΩ, lowest 54 Ω) [I] |
| Amp remote (to MOSFET gate) | 12 | Add a 10k pull-down: keeps amps off at boot **and** satisfies the strap (GPIO12 must be low at reset). Gate drive: 3.3 V logic. Use a logic-level switch rated for automotive 12 V (see [Power](../hardware/power.md)); BSS138 (VGS(th) 0.8-1.5 V, VDS 50 V, ID 0.22 A [S] [onsemi](https://www.onsemi.com/pdf/datasheet/bss138-d.pdf)) is fine to pull a P-MOSFET gate low, not to carry the remote current itself [I] |
| Status LED / mute | 2 | Must be low/floating at reset. ≤ 10 mA (≥ 330 Ω series); onboard LED on GPIO2 is board-specific [U]: check the ZAVE board |
| Spare | 15 | Strap pin, outputs at boot; use for a button input with care |

Faceplate buttons and encoders need more inputs than are left: expect them over the faceplate's own serial link, a resistor ladder on an ADC pin, or an I/O expander (I2C on 21/22). If the faceplate needs many raw lines, that is a reason for a second MCU (D3).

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
