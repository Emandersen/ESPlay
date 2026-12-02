# ESP32 pin plan (classic ESP32: 38-pin DevKitC socket and WROVER-E for ESP32 #1, 30-pin DOIT socket and WROOM-32E for ESP32 #2)

[Index](../INDEX.md) · See also: [ESP32](../hardware/esp32.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Audio and DSP](../hardware/audio-dsp.md) · [Faceplate and display](../car/faceplate-display.md) · [Power](../hardware/power.md) · [Baseboard and final PCB](../hardware/baseboard-pcb.md)

**Status: updated 2026-12-01 with the prototype PCB assignment** (after the `J1` faceplate protocol decode of 2026-11-28). All ESP32 GPIOs operate at `3.3 V` logic and are not 5 V tolerant ([Level shifters](../hardware/level-shifters.md)). Under the 2-board architecture, GPIO duties divide cleanly across **`ESP32 #1` (Main board: Audio / Classic BT / Mic / DSP-Amp Core)** and **`ESP32 #2` (Faceplate board: Faceplate `J1` / Car Extremities / Wi-Fi+BLE Config Host / Extension Bus)**.

> **Prototype assignment, checked against the netlists.** The GPIO numbers below are the ones wired on the prototype PCBs ([Prototype PCBs](../hardware/prototype-pcbs.md)), including the inter-board `UART` on both ends and the shared amplifier power-down line. The product board keeps the same assignment unless the prototype shows a problem. Datasheet facts such as the `TAS5830` `I²C` addresses are firm; which chip gets which address is a layout choice.

## Restricted pins

| GPIO | Restriction |
|---|---|
| 6-11 | Do not use: internal SPI flash |
| 16, 17 | Do not use: PSRAM on WROVER modules. ESP32 #1 uses a `WROVER-E` (decided 2026-12-01), so they are gone there; kept free on ESP32 #2 too |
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

Boot glitches: GPIO1, 3, 5, 14, 15 (and 6-11) change state or output PWM during boot [S, secondary: [randomnerdtutorials](https://randomnerdtutorials.com/esp32-pinout-reference-gpios/) pin reference, single source; not in the Espressif datasheet text]. Anything on 5/14/15 (on ESP32 #1: fan power, fan tach and fan PWM; on ESP32 #2: transceiver standby, UART TX and the stay-on line) must tolerate toggling for the first ~100 ms, or be gated (e.g. the amps muted, the faceplate held in reset) [I].

GPIO36/39 errata: while SAR ADC1/ADC2 or the AMP is powered on, GPIO36 and GPIO39 inputs are pulled down for about 80 ns (affects rev v3.0/v3.1, no fix) [S] [ESP32 errata](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/) (GPIO-3.11). Fine for analog sensing; do not use 36/39 as edge-interrupt digital inputs.

ADC: use ADC1 only (GPIO32-39). ADC2 is shared with Wi-Fi; with Wi-Fi started, ADC2 reads fail (ESP_ERR_TIMEOUT in ESP-IDF v4.4) [S] [ESP-IDF v4.4 ADC](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-reference/peripherals/adc.html). Accurate range at 12 dB attenuation: 150-2450 mV; above about 2450 mV accuracy degrades [S] (same page + datasheet Table 4-3 note). Put 100 nF from each ADC pin to GND (the datasheet characterises the ADC with an external 100 nF) [S].

Per-pin current: design ≤ 10 mA per GPIO [I] (datasheet capability ≈ 40 mA source / 28 mA sink typical, cumulative abs max 1200 mA [S]; [ESP32](../hardware/esp32.md#electrical-limits-esp32-d0wd-v3)).

I2S MCLK: on the classic ESP32 it can only be output on GPIO0, 1 or 3 [S] [ESP-IDF I2S](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/i2s.html), and all three are reserved above. So any DAC/codec/DSP must run without MCLK from the ESP32 (PCM5102A: internal PLL from BCK [S]; DSP/codec boards: own crystal or ASRC). See [Audio and DSP](../hardware/audio-dsp.md#target-architecture-2026-11-28-all-digital-i²s--i²c-audio-backplane-on-main-board).

## Bench GPIOs used for the faceplate (2026-11-30) `[M]`

The bench firmware `probe/faceplate-emu` works with these pins, all at `3.3 V` with internal pull-ups and no shifters:

| Function | GPIO |
|---|---|
| `IC1` SDA / SCL (`J1-9` / `J1-10`, ESP32 is I²C slave) | 18 / 19 |
| `IC1` IRQ (`J1-13`) | 23 |
| `J1-4` sense | 27 |
| Display SDA / SCL (`J1-11` / `J1-12`) | 21 / 22 |
| Encoder A / B (`J1-6` / `J1-7`) | 32 / 33 |
| Knob push (`J1-8`), once the wire is re-soldered | 25 (planned) `[I]` |

The prototype PCB assignment below (2026-12-01) resolves the earlier clash between the bench layout and the plan: the bench pins for the encoder (`GPIO 32/33`) are kept, and CAN RX moves to `GPIO 35` on ESP32 #2.

## Proposed assignment (Dual-ESP32 Split across Main board and Faceplate board)

### Main board — `ESP32 #1` (Audio, Classic BT Audio, Mic & DSP/Amp Core; `WROVER-E` on the product board, the WROOM micro-USB dev board in the 38-pin socket on the prototype)

| Function | GPIO | Notes |
|---|---|---|
| `I2S0` BCLK → `1..4× TAS5830` & `PCM5122` Sub DAC, and the DAB+ board | 26 | 3-wire stereo `I2S0` master (no MCLK needed; chips use internal PLL from BCLK `[S]`) |
| `I2S0` WS / LRCK | 25 | Shared across all `TAS5830` amps, the `PCM5122` and the DAB+ board |
| `I2S0` DOUT | 13 | Shared stereo PCM data out |
| `I2S0` DIN ← DAB+ board audio | 4 | Full duplex on the same clocks; `100 kΩ` pull-down; see the DAB+ section below `[I]` |
| `I2S1` BCLK / WS (Mic) | 32 / 33 | Digital `I²S` microphone (`INMP441`) or `I²S` mic ADC |
| `I2S1` DIN (Mic data in) | 35 | Input only, fits a mic |
| `I²C` SDA / SCL (`TAS5830` `0x60..0x63`, `PCM5122` `0x4C`, DAB+ board `0x30`) | 21 / 22 | `2.2 kΩ` pull-ups to `3.3 V` |
| Inter-board `UART2` RX ← / TX → `ESP32 #2` (Faceplate board) | 18 / 19 | Volume, DSP and button traffic one way; track info, call status and amp telemetry the other |
| Amp `/PDN` (all `TAS5830`) and `PCM5122` `XSMT` | 12 | `10 kΩ` pull-down keeps amps muted/off at boot **and** satisfies the MTDI boot strap (`GPIO12 = 0`) `[S]` |
| Amp fault (the four `TAS5830` fault outputs joined through `BAT54A` diodes) | 34 | Input only, `10 kΩ` pull-up |
| `REMOTE_EN` → power board (sub amplifier remote switch) | 2 | Boot strap must be low at reset; the power board's `100 kΩ` pull-down keeps it low |
| `BOOST_EN` → power board | 23 | `100 kΩ` pull-down on the power board keeps the boost off at boot |
| `VSET_PWM` → power board (filtered PWM that sets the `24–28 V` amplifier rail) | 27 | LEDC at `10 kHz` or more |
| `PGOOD` ← power board (`LM5069` power good) | 39 | Input only, `10 kΩ` pull-up |
| `VAMP_SENSE` (amplifier rail through a `120 kΩ / 10 kΩ` divider, `ADC1`) | 36 | |
| Fan PWM / fan tachometer | 15 / 14 | PWM through an open-drain MOSFET (it toggles at boot, a harmless fan blip); tach with `10 kΩ` pull-up |
| Fan power enable (switches the fan's `12 V` fully off) | 5 | Drives a `2N7002` and an `SI2309CDS` `−60 V` P-MOSFET; a `100 kΩ` pull-down keeps the fan off without the ESP32 (decided 2026-12-01; the earlier spare link line had nothing connected on the Faceplate side) |
| Not used | 0, 1, 3, 6–11, 16, 17 | Boot strap, `UART0`, flash; `16/17` belong to the `WROVER-E` PSRAM |

### Faceplate board — `ESP32 #2` (Faceplate `J1`, Car Extremities, Wi-Fi/BLE Config Host; `WROOM-32E`, 30-pin DOIT socket on the prototype)

| Function | GPIO | Notes |
|---|---|---|
| **Display `I²C` SDA / SCL (`J1-11 Blue` / `J1-12 Blue-up`, `~125 kHz` to `0x70` `PCF8576`)** | 21 / 22 | Direct at `3.3 V`, no level shifter (worked on the bench `[M, 2026-11-30]`) |
| **Faceplate `IC1` `I²C` SDA / SCL (`J1-9 White` / `J1-10 Yellow`, `~2.4 kHz` 6-byte frames)** | 18 / 19 | Direct at `3.3 V`; the ESP32 is the slave (`80-40` keys, `81-50` dimmer PWM) |
| **Faceplate `IC1` `IRQ` (`J1-13 Orange`, active-LOW `3.3 V`)** | 23 | Through `1 kΩ` (pulled LOW ~300 µs before `0x81` dimmer/ACK frames) `[M]` |
| **Rotary volume knob A / B (`J1-6 Green` / `J1-7 Red`, `3.07 V` switch to GND)** | 32 / 33 | Bench pins kept (`PCNT`, `10 kΩ` pull-ups to `3.3 V`) `[M]` |
| **Rotary volume knob push (`J1-8 Red-up`)** | 25 | Input with pull-up to `3.3 V` `[I]` |
| **TWAI CAN RX ← `TCAN1043H-Q1` (`Quadlock A9/A10` MM-CAN)** | 35 | Input only, which suits a receive line |
| **TWAI CAN TX → transceiver, through the open listen-only jumper** | 27 | The jumper stays open and the TXD pull-up holds the transceiver recessive (see [Safety](../safety.md)) |
| Transceiver `EN` / `nSTB` / `nFAULT` | 26 / 5 / 36 | `nFAULT` is polled |
| **SWC ladder sense (`Quadlock B6`, ref `B8`, `ADC1`)** | 39 | RC filter and clamp; `ADC1` works with Wi-Fi on `[S]` |
| Ignition sense (`ADC1`, optional) | 34 | `68 kΩ / 10 kΩ` divider with clamp; fitted only if the ignition tap is wired (CAN activity is the main wake source) |
| **`B2` antenna-amp switch** | 12 | `10 kΩ` pull-down at reset (MTDI strap) |
| Faceplate backlight enable (`J1-5`) | 2 | Drives a `TPS1H100-Q1` high-side switch directly (`1.5 A` current limit, sized generously on both the prototype and the product board); strap low at boot through a `10 kΩ` pull-down |
| `PWR_HOLD` (the "stay on" line that holds the `5 V` `ENABLE` low) | 15 | A boot toggle is harmless because the system is already on |
| Inter-board `UART2` TX / RX ↔ `ESP32 #1` | 14 / 13 | |
| Spare | 4 | Broken out on the dev board; free for later use |
| Not used | 0, 1, 3, 6–11, 16, 17 | `16/17` kept free so ESP32 #2 could also take a `WROVER-E` |

### DAB+ board link (`ESP32 #1`, decided 2026-12-01) `[I]`

DAB+ replaces FM/AM and sits on its **own shielded board with its own small MCU** (a tuner such as the Skyworks `Si4684` needs SPI or I²C control, a firmware load at start-up, a 1.8 V supply and I²S audio out `[S,` [Si4684 product summary](https://www.skyworksinc.com/-/media/SkyWorks/SL/documents/public/product-summaries/Si4684-A10_PS.pdf)`]`). Main board 1 only carries a 2 × 5 box header: `5 V` through a `0.5 A` PTC fuse, `I2S0` BCLK and LRCK out, DAB+ audio in on `GPIO 4`, the shared `I²C` bus (DAB+ MCU at `0x30`), and four grounds, each signal through a `100 Ω` series resistor. The DAB+ board is mounted at least `100 mm` from the amplifier boost converter, with a shield can over its RF section and its antenna jack at the board edge.

## Probing wiring (CAN sniffer)

Full vehicle-side wiring for the listen-only sniffer is detailed in [MM-CAN passive baseline](../steps/01d-can-listen.md#wiring). On the ESP32 side:

| ESP32 | CAN module |
|---|---|
| `3V3` | `3V3` |
| `GND` | `GND` (and tied to vehicle chassis ground) |
| **`GPIO33`** | `R / RXD (CRX)` — kept on the probe wiring that already exists; `GPIO4` is in fact broken out on both dev boards (corrected 2026-12-01) (`[ESP32](../hardware/esp32.md#identified-on-the-desk-2026-11-24)`). The Faceplate board PCB uses `GPIO35` |
| *(unwired; `GPIO27` disconnected)* | `D / TXD` → **hard-wired to `3V3`** (`[CAN transceiver](../hardware/can-transceiver.md#listen-only-guarantee-two-layers)`) |
| *(unwired)* | `Rs`: left at module default (`10 kΩ` slope-control pull-down to `GND`) |

## Faceplate sampler wiring

For the ESP32 running the 16-channel DMA logic analyzer (`probe/sampler`) on the live faceplate `J1` interface ([Faceplate teardown and J1 protocol decode](../steps/02-bench-faceplate.md#2-capture-tool-esp32-16-channel-dma-logic-analyzer-probesampler)):
- **Channel 0 (`GPIO 34`, input-only):** `Purple` 10k/20k divider (`J1-11` Display SDA in Run A, `J1-9` `IC1` SDA in Run B, `J1-4` in Run C).
- **Channel 1 (`GPIO 35`, input-only):** `Yellow` 10k/20k divider (`J1-12` Display SCL in Run A, `J1-10` `IC1` SCL in Run B, `J1-9` `IC1` SDA in Run C).
- **Channel 5 (`GPIO 25`):** `Orange` 10 kΩ inline (`J1-13` `3.3 V` active-LOW `IC1` IRQ across all runs, plus `J1-6/7` rotary encoder in captures `#181..189`).
- **Common GND (`ESP32 GND`):** `Black` straight-through lead to `J1-2` / `J1-14`.
