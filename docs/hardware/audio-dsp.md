# Audio, DSP and On-Board Class-D Amplifiers

[Index](../INDEX.md) · See also: [Baseboard and final PCB](baseboard-pcb.md) · [Speakers and sub](speakers-and-sub.md) · [Bluetooth](../firmware/bluetooth.md) · [Pin plan](../firmware/pin-plan.md) · [Power](power.md)

## Target Architecture (`2026-11-28`): All-Digital `I²S + I²C` Audio Backplane on Main board

To achieve the **cleanest possible signal path (zero analog audio traces between the MCU and speaker amplifiers)**, **full modularity (scaling from 2 to 8 amplified channels + Sub RCA on the same PCB)**, and **live browser/BLE tuning without external programming dongles**, **Main board** integrates the Bluetooth MCU (`ESP32 #1`), the DSP, the 8-channel Class-D speaker amplifier stage, and the Subwoofer RCA line driver on a single hand-assembled main board (split into an amplifier board and a power board on the prototype):

1. **Shared 5-Wire Digital Audio & Control Bus from `ESP32 #1`:**
   - **3-wire `I²S0` Stereo Audio Bus (`BCLK`, `LRCK`, `DOUT`, no `MCLK` wire required):** broadcasts the 2-channel stereo audio stream in parallel to up to **4× `TI TAS5830` digital-input Class-D stereo amplifier ICs** and **1× `TI PCM5122/5142` Subwoofer DAC**.
   - **2-wire `I²C` Control Bus (`SDA`, `SCL`):** configures the internal hardware DSP inside each `TAS5830` (`0x60, 0x61, 0x62, 0x63`, set by the resistor on each chip's `ADR` pin) and the `PCM5122/5142` (`0x4C`) in real time.
2. **Up to 8 Amplified Door Channels (`1..4×` stereo Class-D DSP amplifier ICs, design target up to `50 W` per channel into `4 Ω` as music peaks from the adjustable `24–28 V` boost rail, default `26 V`; see [Output power](#output-power-what-the-chips-can-deliver)):**
   - Each **`TAS5830`** integrates an `I²S` receiver (using an internal PLL locked to `BCLK`, so no `MCLK` pin is needed), a **96 kHz / 32-bit hardware audio DSP** (15 biquad parametric EQ bands per channel, 3-way active crossovers, per-channel volume/delay, 3-band dynamic range compression / AGL anti-clipping limiter, and PVDD ripple feedback), and a closed-loop stereo Class-D power stage (`> 110 dB` dynamic range, `0.015 % THD+N` at `1 W`) `[S, TI TAS5830 datasheet]`. Its Class-H output could let the boost rail follow the music, but this design does not use it (see [Output power](#output-power-what-the-chips-can-deliver)).
   - **Full 8-Speaker Active Mondeo Mk4 Allocation:**
     - `TAS5830 #1` (`0x60`): **Front Left & Front Right Tweeters** (`~2.5 kHz` 24 dB/oct High-Pass + 15-band EQ + Tweeter AGL limiter).
     - `TAS5830 #2` (`0x61`): **Front Left & Front Right Door Woofers** (`~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ).
     - `TAS5830 #3` (`0x62`): **Rear Left & Rear Right Tweeters** (`~2.5 kHz` High-Pass + 15-band EQ + Rear Fader).
     - `TAS5830 #4` (`0x63`): **Rear Left & Rear Right Door Woofers** (`~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ + Rear Fader).
   - **Modular population:** The same Main board PCB can be populated with 2, 3, or all 4 `TAS5830` ICs (4, 6, or 8 channels); `ESP32 #1` auto-detects populated amplifiers on `I²C` at boot.
3. **Subwoofer RCA Output & Digital Bass Modulation (`1× TI PCM5122 / PCM5142`):**
   - Sits on the same `I²S + I²C` bus (`0x4C`: the PCM5122 address is `10011` + `ADR2` + `ADR1`, so only `0x4C`–`0x4F` are possible; both address pins are tied to ground `[S, PCM5122 datasheet SLAS763C Table 39]`) directly adjacent to the through-hole **Subwoofer RCA output jacks** on the rear edge of Main board (`112 dB SNR`, `2.1 V RMS` ground-centred output, internal PLL from `BCLK`).
   - All subwoofer modulation — **Sub RCA level (`-100 dB` mute to `+12 dB`), low-pass crossover (`40–150 Hz`), subsonic high-pass filter (`15–35 Hz`), phase (`0°/180°`), time-alignment delay, and dynamic loudness** — is performed **digitally on the Sub RCA stage** (controlled from either the stock faceplate `SOUND` menu + rotary knob via Faceplate board, or live from `ESP32 #2`'s **Wi-Fi Web UI / BLE app**), eliminating noisy inline analog bass knobs.
4. **Bench Prototype (Phase 2 before final PCBA):**
   - Uses the **`PCM5102A`** stereo `I²S` DAC board on the breadboard (`I2S0` on `GPIO 26/25/13`) to verify `ESP32 #1`'s Bluetooth `A2DP/HFP` + `I²S` pipeline before the Main board PCBs are ordered.

## Output power: what the chips can deliver

**Decision (`2026-11-30`): Main board uses the `TI TAS5830`.** The `53 W / 65 W` headline in the `TAS5825M` datasheet is its **mono bridged (PBTL)** rating, one channel per chip, so it does not apply to a stereo pair. Four stereo chips give eight channels, and the `TAS5825M` reaches only about `31 W` per channel into `4 Ω`, which is why it was replaced. The figures below come from the TI datasheets (`TAS5825M` SLASEH7H, `TAS5828M` SLASEX7C, `TAS5830` SLASFD8, all read `2026-11-30`); the `TAS5825M` curve values were read from the evaluation-board plots with one channel driven.

| Chip and mode | Condition | Power at `1 %` THD+N | Label |
|---|---|---|---|
| `TAS5825M`, mono PBTL | `4 Ω`, `22 V` | `53 W` (`65 W` at `10 %`), one channel per chip | `[S]` §7.5 |
| `TAS5825M`, stereo BTL | `8 Ω`, `24 V` | `30 W` (`38 W` instantaneous at `10 %`) | `[S]` §7.5 |
| `TAS5825M`, stereo BTL | `4 Ω`, `19 V` (edge of the plot) | about `31 W`, inside TI's "thermally limited" region | `[S]` Figure 7-55 |
| `TAS5828M`, stereo BTL | `4 Ω`, `18 V` / `21 V` / `23 V` | `35 W` / `44 W` / `50 W` | `[S]` §5.5 and page 1 |
| **`TAS5830`, stereo BTL** | **`4 Ω`, `26 V`** | **`65 W` (`80 W` at `10 %`); `8 Ω`: `33 W` (`41 W` at `10 %`)** | `[S]` §5.5 |

Why the `TAS5830`: `50 W` at `1 %` THD+N is already the clipping point, so a chip rated `50 W` has no headroom at `50 W`. The `TAS5830` is rated `65 W` per channel at `26 V`, so the `50 W` target sits below clipping at the `26 V` default rail. It also has the lowest distortion of the three, the same `15` EQ biquads per channel as the `TAS5825M` (the `TAS5828M` has only `12`), and a `30 V` supply limit. The price is about the same as the others (see below).

**`TAS5830` facts used in the design** `[S]`, datasheet SLASFD8:
- **Audio quality:** `THD+N` `0.015 %` at `1 W`, `1 kHz`, `26 V` (`4 Ω` and `8 Ω`); `SNR` `108 dB` at `18 V` into `4 Ω` and `111 dB` at `24 V` into `6 Ω`; dynamic range `111 dB`; idle channel noise about `37–40 µV`; supply rejection `73 dB`. The `DSP` has `15` biquads per channel, 3-band dynamic range compression, an automatic gain limiter, rattle suppression and a frequency limiter.
- **Supply and load:** `PVDD` `4.5 V` to `30 V` recommended, `35 V` absolute maximum, speaker output pins `32 V` absolute maximum; a PVDD overvoltage fault at `30.5 V` typical (`32 V` max, no minimum given) puts the outputs in Hi-Z and pulls the fault pin low, and clears itself once PVDD is back in range (sections 5.1, 5.3, 5.5 and 6.4.7.5.5); minimum bridged load `3.2 Ω` (`1.6 Ω` in PBTL); `DVDD` `1.8 V` or `3.3 V`; efficiency above `90 %`.
- **Package and heat:** 32-pin `HTSSOP` (`DAD`, `11.0 × 6.2 mm`), **pad up**, junction-to-case (top) `1.2 °C/W`, junction-to-ambient `60.2 °C/W` on a JEDEC 4-layer board, so TI states that **a heatsink is required** and recommends a finned part (`ATS-TI10P-519-C1-R3`); this design uses one larger Fischer Elektronik `100 × 66 × 40 mm` extrusion over all four chips plus a fan ([Amplifier board](amplifier-board.md)). Ambient range `−40 °C` to `85 °C`. Over-temperature warnings at `106`, `130`, `143` and `156 °C`, with thermal foldback.
- **Class-H control:** the chip tracks the audio level and outputs a PWM control signal on `GPIO1 / PWM_CTRL` for the supply converter, with a delay buffer of up to `5 ms` in BTL mode, so the boost rail can follow the music and waste less heat `[S]`. **Not used (`2026-12-01`):** both the prototype and the product keep a fixed boost rail (software-adjustable `24–28 V`, default `26 V`, see [Power](power.md#amplifier-boost-rail-2026-12-01)) and leave this pin unconnected, for simplicity. The gain would mostly be a little less heat at low and medium volume `[I]`, so it can be revisited only if heat in the case turns out to be a problem.
- **I²C address:** set by a resistor from the `ADR` pin: `0 Ω` to `GND` is `0x60`, `1 kΩ` is `0x61`, `4.7 kΩ` is `0x62`, `15 kΩ` is `0x63` (all to `GND`); `33 kΩ` to `DVDD` is `0x64` and `6.8 kΩ` to `DVDD` is `0x65`. The four door-speaker chips use `0x60..0x63`, which does not clash with the `PCM5122` at `0x4C` or the DAB+ board's MCU at `0x30` ([DAB+ board](dab-board.md)).
- **Logic levels (`2026-12-01`):** the `TAS5830` needs at least `0.9 × DVDD` (`2.97 V` at `3.3 V`) for a guaranteed high input, while the ESP32 only guarantees `0.8 × VDD` (`2.64 V`) as an output high `[S, TAS5830 section 5.3; ESP32 datasheet table 5-3]`. Main board 1 therefore drives `BCLK`, `LRCK`, `DOUT` and `/PDN` through an **`SN74LVC125A`** buffer powered from the amplifier-side `3.3 V` `[S, TI SCAS290T]`.
- **Current limit:** the over-current error threshold is `7.5 / 8 / 8.5 A` (min / typ / max) of speaker current after the LC filter in BTL mode (section 5.5) `[S]`. A `4 Ω` load at `65 W` peaks at about `5.7 A` `[I]`, so the limit is not reached at rated power.

Other limits:
- Music is not a sine wave: average power is roughly `1/8` of peak power `[I]`. Quoted wattages are short peaks into `1 %` THD+N; continuous full-power output on all 8 channels is not a design goal. See [Cooling and power budget](baseboard-pcb.md#cooling-and-power-budget-2026-11-30).
- The automotive `TAS6424-Q1` (`4 × 27 W` at `10 %` THD+N from `14.4 V` `[S]`) does not reach `50 W` and has no DSP, so it was not used.

Audio quality is dominated by the speakers, the cabin and the tuning rather than by the amplifier chip: the `TAS5830` already gives about `108–111 dB` SNR and `0.015 %` THD+N at `1 W`, so the per-channel EQ, crossovers and time alignment in the DSP are where the sound is made.

## Background: Alternative DSP Architectures Evaluated Earlier

Before settling on the integrated `TI TAS5830` + `PCM5122` all-digital backplane on Main board, several standalone DSP and DAC options were evaluated (`[S]`, [DSP boards](../reference/sources.md#dsp-boards)):

| Approach | Max outputs | Technical findings |
|---|---|---|
| Classic ESP32 + stereo `I²S` DACs (`PCM5102A`: `112 dB SNR`, `2.1 V RMS` ground-centred output, internal PLL from `BCK` `[S,` [TI PCM5102A](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf)`]`) | 4 (`2× I2S ports × stereo`) | Classic ESP32 does not support `TDM` in ESP-IDF (`SOC_I2S_SUPPORTS_TDM` is absent on `esp32` `[S]`), and running 8-channel biquad crossovers in software on `ESP32 #1` would compete with Bluedroid for CPU |
| `ADAU1701` SigmaDSP daughterboard | 4 DAC (`104 dB SNR`), 2 ADC (`100 dB SNR`) `[S]` | **Serial input port is slave-only and its bit/word clocks must be synchronous with the `ADAU1701`'s own master clock (`MCLK`)** `[S, ADAU1701 Rev. C p.46` [datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ADAU1701.pdf)`]`. Because the classic ESP32 can output `MCLK` only on reserved pins `GPIO 0/1/3`, an asynchronous ESP32 `I²S` master causes clock-drift clicks unless the `ADAU1701` acts as clock master and the ESP32 resamples in software |
| `ADAU1452` + `AD1938` (`4-in / 8-out`) or `CS42448` (`6-in / 8-out`) daughterboard | 8 | `ADAU1452` includes 8 stereo ASRCs (`139 dB DNR`) that accept an asynchronous ESP32 `I²S` master without `MCLK` `[S,` [ADAU1452](https://www.analog.com/en/products/adau1452.html)`]`, but off-the-shelf AliExpress daughterboards require external `SigmaStudio` `USBi` programming, add analog interconnect wiring inside the cavity, and have mixed long-term reliability reports `[S]` |
| **Selected: On-Board `1..4×` `TI TAS5830` stereo DSP amplifier ICs + `1× TI PCM5122` on Main board** | **8 amplified (`65 W` per channel rating, design target up to `50 W` as music peaks) + 2 Sub RCA (`8 + 1`)** | **Internal PLLs lock directly to `ESP32 #1`'s 3-wire `I²S0` (`BCLK`, no `MCLK` needed), 96 kHz hardware DSP inside every amplifier IC is configured over `I²C` from the `ESP32 #2` Wi-Fi Web UI without `SigmaStudio`, and all analog routing between DSP and power amps is eliminated `[S]`** |

## Hands-free call audio routing

During hands-free calls (`HFP`), `ESP32 #1` ducks or mutes music playback and routes incoming voice audio (`8 kHz CVSD` or `16 kHz mSBC`) to the front speaker channels. Microphone input enters `ESP32 #1` via `I2S1` (`INMP441` omnidirectional MEMS microphone `[S, secondary]` on `GPIO 32/33/35`, or an analog electret capsule preamp stage). See [Bluetooth](../firmware/bluetooth.md).
