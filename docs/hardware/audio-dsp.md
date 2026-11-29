# Audio, DSP and On-Board Class-D Amplifiers

[Index](../INDEX.md) · See also: [Baseboard and final PCB](baseboard-pcb.md) · [Speakers and sub](speakers-and-sub.md) · [Bluetooth](../firmware/bluetooth.md) · [Pin plan](../firmware/pin-plan.md) · [Power](power.md)

## Target Architecture (`2026-11-28`): All-Digital `I²S + I²C` Audio Backplane on Board 1

To achieve the **cleanest possible signal path (zero analog audio traces between the MCU and speaker amplifiers)**, **full modularity (scaling from 2 to 8 amplified channels + Sub RCA on the same PCB)**, and **live browser/BLE tuning without external programming dongles**, **Board 1** integrates the Bluetooth MCU (`ESP32 #1`), the DSP, the 8-channel Class-D speaker amplifier stage, and the Subwoofer RCA line driver on a single PCBA-assembled mainboard:

1. **Shared 5-Wire Digital Audio & Control Bus from `ESP32 #1`:**
   - **3-wire `I²S0` Stereo Audio Bus (`BCLK`, `LRCK`, `DOUT`, no `MCLK` wire required):** broadcasts the 2-channel stereo audio stream in parallel to up to **4× `TI TAS5825M` digital-input Class-D stereo amplifier ICs** and **1× `TI PCM5122/5142` Subwoofer DAC**.
   - **2-wire `I²C` Control Bus (`SDA`, `SCL`):** configures the internal hardware DSP inside each `TAS5825M` (`0x4C, 0x4D, 0x4E, 0x4F`) and the `PCM5122/5142` (`0x4A`) in real time.
2. **Up to 8 Amplified Door Channels (`1..4× TI TAS5825M`, `8 × 50–65 W RMS` into `4 Ω` @ `24–26 V` Boost Rail):**
   - Each **`TAS5825M`** integrates an `I²S` receiver (using an internal PLL locked to `BCLK`, so no `MCLK` pin is needed), a **96 kHz / 32-bit hardware audio DSP** (15 biquad parametric EQ bands per channel, 3-way active crossovers, per-channel volume/delay, 3-band dynamic range compression / AGL anti-clipping limiter, and PVDD ripple feedback), and a closed-loop stereo Class-D power stage (`> 110 dB` dynamic range, `< 0.03% THD+N`) `[S, TI TAS5825M datasheet]`.
   - **Full 8-Speaker Active Mondeo Mk4 Allocation:**
     - `TAS5825M #1` (`0x4C`): **Front Left & Front Right Tweeters** (`~2.5 kHz` 24 dB/oct High-Pass + 15-band EQ + Tweeter AGL limiter).
     - `TAS5825M #2` (`0x4D`): **Front Left & Front Right Door Woofers** (`~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ).
     - `TAS5825M #3` (`0x4E`): **Rear Left & Rear Right Tweeters** (`~2.5 kHz` High-Pass + 15-band EQ + Rear Fader).
     - `TAS5825M #4` (`0x4F`): **Rear Left & Rear Right Door Woofers** (`~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ + Rear Fader).
   - **Modular population:** The same Board 1 PCB can be populated with 2, 3, or all 4 `TAS5825M` ICs (4, 6, or 8 channels); `ESP32 #1` auto-detects populated amplifiers on `I²C` at boot.
3. **Subwoofer RCA Output & Digital Bass Modulation (`1× TI PCM5122 / PCM5142`):**
   - Sits on the same `I²S + I²C` bus (`0x4A`) directly adjacent to the through-hole **Subwoofer RCA output jacks** on the rear edge of Board 1 (`112 dB SNR`, `2.1 V RMS` ground-centred output, internal PLL from `BCLK`).
   - All subwoofer modulation — **Sub RCA level (`-100 dB` mute to `+12 dB`), low-pass crossover (`40–150 Hz`), subsonic high-pass filter (`15–35 Hz`), phase (`0°/180°`), time-alignment delay, and dynamic loudness** — is performed **digitally on the Sub RCA stage** (controlled from either the stock faceplate `SOUND` menu + rotary knob via Board 2, or live from `ESP32 #2`'s **Wi-Fi Web UI / BLE app**), eliminating noisy inline analog bass knobs.
4. **Bench Prototype (Phase 2 before final PCBA):**
   - Uses the **`PCM5102A`** stereo `I²S` DAC board on the breadboard (`I2S0` on `GPIO 26/25/13`) to verify `ESP32 #1`'s Bluetooth `A2DP/HFP` + `I²S` pipeline before ordering the PCBA-assembled Board 1.

## Background: Alternative DSP Architectures Evaluated Earlier

Before settling on the integrated `TI TAS5825M` + `PCM5122` all-digital backplane on Board 1, several standalone DSP and DAC options were evaluated (`[S]`, [DSP boards](../reference/sources.md#dsp-boards)):

| Approach | Max outputs | Technical findings |
|---|---|---|
| Classic ESP32 + stereo `I²S` DACs (`PCM5102A`: `112 dB SNR`, `2.1 V RMS` ground-centred output, internal PLL from `BCK` `[S,` [TI PCM5102A](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf)`]`) | 4 (`2× I2S ports × stereo`) | Classic ESP32 does not support `TDM` in ESP-IDF (`SOC_I2S_SUPPORTS_TDM` is absent on `esp32` `[S]`), and running 8-channel biquad crossovers in software on `ESP32 #1` would compete with Bluedroid for CPU |
| `ADAU1701` SigmaDSP daughterboard | 4 DAC (`104 dB SNR`), 2 ADC (`100 dB SNR`) `[S]` | **Serial input port is slave-only and its bit/word clocks must be synchronous with the `ADAU1701`'s own master clock (`MCLK`)** `[S, ADAU1701 Rev. C p.46` [datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ADAU1701.pdf)`]`. Because the classic ESP32 can output `MCLK` only on reserved pins `GPIO 0/1/3`, an asynchronous ESP32 `I²S` master causes clock-drift clicks unless the `ADAU1701` acts as clock master and the ESP32 resamples in software |
| `ADAU1452` + `AD1938` (`4-in / 8-out`) or `CS42448` (`6-in / 8-out`) daughterboard | 8 | `ADAU1452` includes 8 stereo ASRCs (`139 dB DNR`) that accept an asynchronous ESP32 `I²S` master without `MCLK` `[S,` [ADAU1452](https://www.analog.com/en/products/adau1452.html)`]`, but off-the-shelf AliExpress daughterboards require external `SigmaStudio` `USBi` programming, add analog interconnect wiring inside the cavity, and have mixed long-term reliability reports `[S]` |
| **Selected: On-Board `1..4× TI TAS5825M` + `1× TI PCM5122` on Board 1** | **8 amplified (`50–65 W RMS`) + 2 Sub RCA (`8 + 1`)** | **Internal PLLs lock directly to `ESP32 #1`'s 3-wire `I²S0` (`BCLK`, no `MCLK` needed), 96 kHz hardware DSP inside every amplifier IC is configured over `I²C` from the `ESP32 #2` Wi-Fi Web UI without `SigmaStudio`, and all analog routing between DSP and power amps is eliminated `[S]`** |

## Hands-free call audio routing

During hands-free calls (`HFP`), `ESP32 #1` ducks or mutes music playback and routes incoming voice audio (`8 kHz CVSD` or `16 kHz mSBC`) to the front speaker channels. Microphone input enters `ESP32 #1` via `I2S1` (`INMP441` omnidirectional MEMS microphone `[S, secondary]` on `GPIO 32/33/35`, or an analog electret capsule preamp stage). See [Bluetooth](../firmware/bluetooth.md).
