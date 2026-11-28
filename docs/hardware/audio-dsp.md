# Audio, DSP and On-Board Class-D Amplifiers

[Index](../INDEX.md) · Decision **F25** (was D6/D7) in [Decisions](../decisions.md#made) · See also: [Baseboard and final PCB](baseboard-pcb.md) · [Speakers and sub](speakers-and-sub.md) · [Bluetooth](../firmware/bluetooth.md) · [Pin plan](../firmware/pin-plan.md) · [Power](power.md)

## Target Architecture (2026-11-28, [F25](../decisions.md#made)): All-Digital `I²S + I²C` Audio Backplane on Board 1

To achieve the **cleanest possible sound (zero analog traces between MCU and speaker amplifiers)**, **full modularity (scales from 2 to 8 amplified channels + Sub RCA on the same PCB)**, and **simple software/BLE control without SigmaStudio**, **Board 1** integrates the Bluetooth MCU (`ESP32 #1`), the DSP, the 8-channel Class-D speaker amplifier, and the Subwoofer RCA line driver on one PCBA-assembled mainboard:

1. **Shared 5-Wire Digital Audio & Control Bus from `ESP32 #1`:**
   - **3-wire `I²S0` Stereo Audio Bus (`BCLK`, `LRCK`, `DOUT`, no `MCLK` needed):** broadcasts the 2-channel stereo audio stream in parallel to up to **4× `TI TAS5825M` digital-input Class-D stereo amplifier ICs** and **1× `TI PCM5122/5142` Subwoofer DAC**.
   - **2-wire `I²C` Control Bus (`SDA`, `SCL`):** configures the internal hardware DSP inside each `TAS5825M` (`0x4C, 0x4D, 0x4E, 0x4F`) and the `PCM5122/5142` (`0x4A`) in real time.
2. **Up to 8 Amplified Door Channels (`1..4× TI TAS5825M`, `8 × 50–65 W RMS` into `4 Ω` @ `24–26 V` Boost Rail):**
   - Each **`TAS5825M`** integrates an `I²S` receiver (with internal PLL from `BCLK`, so no `MCLK` wire is required), a **96 kHz / 32-bit hardware audio DSP** (15 biquad parametric EQ bands per channel, 3-way active crossovers, per-channel volume/delay, 3-band dynamic range compression / AGL anti-clipping limiter, and PVDD ripple feedback), and a closed-loop stereo Class-D power stage (`> 110 dB` dynamic range, `< 0.03% THD+N`) [S, TI TAS5825M datasheet].
   - **Full 8-Speaker Active Mondeo Mk4 Allocation ([F12](../decisions.md#made)):**
     - `TAS5825M #1` (`0x4C`): **Front Left & Front Right Tweeters** (`~2.5 kHz` 24 dB/oct High-Pass + 15-band EQ + Tweeter AGL limiter).
     - `TAS5825M #2` (`0x4D`): **Front Left & Front Right Door Woofers** (`~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ).
     - `TAS5825M #3` (`0x4E`): **Rear Left & Rear Right Tweeters** (`~2.5 kHz` High-Pass + 15-band EQ + Rear Fader).
     - `TAS5825M #4` (`0x4F`): **Rear Left & Rear Right Door Woofers** (`~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ + Rear Fader).
   - **Modular population:** The same Board 1 PCB can be populated with 2, 3, or all 4 `TAS5825M` ICs (4, 6, or 8 channels); `ESP32 #1` auto-detects populated amplifiers on `I²C` at boot.
3. **Subwoofer RCA Output & Digital Bass Modulation (`1× TI PCM5122 / PCM5142`):**
   - Sits on the same `I²S + I²C` bus (`0x4A`) right next to the through-hole **Subwoofer RCA output jacks** on the rear edge of Board 1 (`112 dB SNR`, `2.1 V RMS` ground-centred output, internal PLL from `BCLK`).
   - All subwoofer modulation — **Sub RCA level (`-100 dB` mute to `+12 dB`), low-pass crossover (`40–150 Hz`), subsonic high-pass filter (`15–35 Hz`), phase (`0°/180°`), time-alignment delay, and dynamic loudness** — is performed **digitally on the Sub RCA stage** (controlled from either the stock faceplate `SOUND` menu + rotary knob via Board 2, or live from the **BLE phone app**), eliminating noisy inline analog bass knobs.
4. **Bench Prototype (Step 3 / Step 5 before final PCBA):**
   - Uses the owned **`PCM5102A`** stereo `I²S` DAC board on the breadboard (`I2S0` on `GPIO 26/25/13`) to verify the `ESP32 #1` Bluetooth A2DP/HFP + `I²S` pipeline before ordering the PCBA-assembled Board 1.

## Background & Alternative DSP Options Considered Earlier

- Audio leaves the ESP32 over **I2S** (bit clock, word select, data). **I2C** is a separate control bus, used to configure a DSP or codec, not to carry audio.
- Bluetooth music arrives as **SBC**, 16-bit and lossy [U: classic ESP32 receives SBC only]. So a 24-bit DAC gives no audible gain over Bluetooth. 24-bit (or more) matters **inside** the DSP, where filters and gain changes accumulate rounding; SigmaDSP chips use 28/56-bit internal precision [S].
- Stereo in, many channels out: crossovers, EQ and delays turn the 2-channel stream into per-driver channels. That processing is the DSP's job.

## Channel limits

| Approach | Max outputs | Notes |
|---|---|---|
| ESP32 classic + stereo I2S DACs (PCM5102A: 112 dB SNR/DR, 2.1 Vrms ground-centred output, AVDD/CPVDD 3.3 V, DVDD 1.8 or 3.3 V, internal PLL from BCK so 3-wire I2S without MCLK [S] [TI PCM5102A](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf)) | 4 (2 I2S ports × stereo) | No TDM on classic ESP32 [S] (ESP-IDF soc_caps, [ESP32](esp32.md#why-the-classic-esp32-f3)); DSP in software on the same chip competes with Bluetooth for CPU |
| ESP32-S3 second chip, software DSP + TDM DAC | 8 (TDM) | Load is small (~20 M MAC/s rough [U]); main risk is **clock sync** between two ESPs (drift → clicks); needs ASRC or one clock master |
| ADAU1701 board | 4 DAC (SNR 104 dB), 2 ADC (SNR 100 dB) [S] | Cheapest SigmaDSP. Supplies AVDD/PVDD/IOVDD 3.3 V, DVDD 1.8 V (on-chip regulator + external transistor) [S]. **Serial input port is slave-only and its clocks must be synchronous with the ADAU1701 master clock** [S] ADAU1701 Rev. C p.46 [datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ADAU1701.pdf). No ASRC. See [Clocking](#clocking-who-is-i2s-master). More outputs need an external DAC on the serial out [S] |
| ADAU1452 + AD1938 (4in8out) or CS42448 (6in8out) daughterboard | 8 | Budget 8-out route. ADAU1452: up to 8 stereo ASRCs (139 dB DNR), 4 serial in / 4 serial out, TDM, 1.2 V core, automotive-qualified [S] [ADAU1452](https://www.analog.com/en/products/adau1452.html); the ASRCs handle separate clocks. AD1938: 4 ADC/8 DAC, 108 dB DAC / 107 dB ADC DR, 3.3 V single supply, 5 V-tolerant logic inputs [S] [AD1938](https://www.analog.com/en/products/ad1938.html). CS42448: 6 ADC/8 DAC, DAC DR 108 dB differential / 105 dB single-ended; VA 3.14-5.25 V (5 V typical), VD/VLS/VLC 3.14-5.25 V (3.3 V typical) [S, secondary: Cirrus product page title + distributor summary; datasheet not opened] [CS42448](https://cirrus.com/products/cs42448). Quality of cheap boards mixed; failures reported after 8+ months [S] |
| ADAU1466 / 1467 boards | 8 (with codec) | Only slightly dearer than 1452 boards, more capable [S] |

Sources: [DSP boards](../reference/sources.md#dsp-boards).

## Board candidates (AliExpress, seen 2026-11-19)

| Listing | Price | Notes |
|---|---|---|
| STM32F103 + ADAU1452, option "CS42448 6 in 8 out" (item 1005012872817134, Shop1105672874, 4.8★, 500+ sold, 86.4 % positive) | DKK 188.71 + 106.15 shipping ≈ 295 | Cheapest 8-out seen. Listing text is AI-generated junk (1 kg, "hand tool parts"). Ask the seller: is the STM32 a USBi-style programmer for SigmaStudio? Is a self-boot EEPROM fitted? Supply voltage? Is the codec board included? |
| "Open SigmaDSP ADAU1452 6in 8out AD1938/CS42448" | DKK 178.73 | Similar; check shipping |
| ADAU1466 SigmaDSP 6in 8out CS42448/AD1938 | DKK 384.03 | Optional USBi emulator |
| Branded ADAU1452 + AD1938/CS42448 | DKK 525-617 | |
| Podofo 4-ch car DSP amp | DKK 324.48 | Ready-made alternative, no SigmaStudio |

Buying advice: ensure the codec board is in the order; buy a spare; bench-test for days before installing.

## Requirements for any DSP board in the car

- **Self-boot** from EEPROM at power-up (no PC connected) [I].
- Known supply voltage and current, clean rail ([Power](power.md)).
- I2S input that accepts the ESP32 as clock master (ASRC, or a DAC with a PLL from BCK), or a clocking scheme per [Clocking](#clocking-who-is-i2s-master). The ESP32 supplies no MCLK.
- Supply rails stated (ADAU1701: 3.3 V + 1.8 V; ADAU1452: 3.3 V IO + 1.2 V core; codec VA 5 V for CS42448) [S]; the AliExpress board's own input voltage is unknown until the seller answers [U].
- Mounts on the final PCB via connectors ([F11](../decisions.md#made)).
- Programming: SigmaStudio with a USBi programmer (or the board's built-in one).

## Current leaning (not decided)

1. **Stage 1: 4 channels**, matching the four stock speaker pairs with their passive crossovers: ADAU1701 board (only with a valid clocking scheme, see [Clocking](#clocking-who-is-i2s-master)), or two PCM5102A on the two I2S ports. Stock-like and cheap.
2. **Stage 2: 8 channels**, all speakers active plus sub (owner's end goal, [F12](../decisions.md#made)): ADAU1452/1466 + CS42448 board, plus extra speaker runs.

## I2S signal plan (proposal)

ESP32 is I2S master: BCLK, LRCK/WS, DOUT → DSP serial input, **no MCLK** (only possible on GPIO0/1/3, all reserved [S]). Valid for PCM5102A and ASRC-equipped DSP boards; **not valid for an ADAU1701 on its own crystal** (see Clocking). 44.1 kHz or 48 kHz to match the Bluetooth stream (A2DP is usually 44.1 kHz [U]). DSP control (if needed) over I2C. Pins in the [Pin plan](../firmware/pin-plan.md).

## Clocking (who is I2S master)

- The classic ESP32 can output MCLK only on GPIO0/1/3 [S], all reserved in the [pin plan](../firmware/pin-plan.md). Assume the ESP32 supplies only BCLK/WS/DOUT.
- PCM5102A: fine with the ESP32 as master (PLL locks to BCK) [S].
- **ADAU1701:** its input port is slave-only and must be synchronous to its own MCLK (crystal) [S]. **ESP32-as-master with the board's own crystal is therefore not valid** (expect drift, clicks or dropouts [I]); the old docs' "ESP32 as clock master fits" was wrong ([K20](../open-questions.md#conflicts-between-sources)). Workable options [I]:
  - (a) ADAU1701 output port as master: OUTPUT_LRCLK/BCLK (MP10/MP11) wired to INPUT_LRCLK/BCLK (MP4/MP5) **and** to the ESP32 I2S in slave mode (the datasheet describes this wiring for an external ADC [S]). The ESP32 must then resample 44.1 kHz A2DP to the DSP's fs (48 kHz with a 12.288 MHz crystal [S]) in software [I].
  - (b) Feed the ADAU1701 MCLKI from the ESP32's MCLK pin (GPIO0, strap pin): not recommended [I].
- ADAU1452 boards: ASRCs accept an asynchronous ESP32 master [S].
- CS42448/AD1938 codec boards need MCLK; on DSP boards it normally comes from the DSP board's crystal, so feed them through the DSP, not directly from the ESP32 [I].

## Calls

During calls, duck or mute music, route HFP audio (8 kHz CVSD or 16 kHz mSBC) to the front channels. Mic input to the ESP32: INMP441 I2S (needs only BCLK/WS from the ESP32, data on GPIO35) or MAX9814 analog into an ADC1 pin [S]. The INMP441 is **omnidirectional** [S, secondary]; a directional capsule is still to be chosen [U] ([Inventory](inventory.md#still-to-buy)). See [Bluetooth](../firmware/bluetooth.md).
