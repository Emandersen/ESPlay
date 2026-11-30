# Speakers and subwoofer

[Index](../INDEX.md) · See also: [Audio and DSP](audio-dsp.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Quadlock pinout](../car/quadlock-pinout.md) · [Audio, DSP and amplifiers](../steps/05-audio-dsp.md)

## Stock Mondeo Mk4 speaker layout

The vehicle has a 2-way component speaker set (165 mm woofer + upper door tweeter) in each of the four doors (8 speakers total), fed by **4 speaker channels (`Quadlock A1–A8`)** from the stock radio `[M]`.

**Factory Mondeo Mk4 speaker specifications** `[S, W` [Lautsprechersysteme](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lautsprechersysteme)`]`:

| Component | Factory specification |
|---|---|
| Standard speaker configuration | **8 speakers (165 mm woofer + tweeter in all four doors)**, driven as 4 channels (`A1–A8`) with no external amplifier `[M, 2026-11-25]` |
| Door woofer (facelift) | **`4 Ω, 25 W`**, Ford **`BS7T-18808-FA`** or **`6M2T-18808-FC`**, **`165 mm (6.5")`** front and rear `[S,` [InCarTec 165 mm adapter](https://incartec.co.uk/Pages/Product.aspx?P=2631)`]` |
| Upper door tweeter | Ford **`6M2T-18808-EA`** (`FINIS 1378460`), wired in parallel with the door woofer via an in-door passive high-pass filter capacitor `[S, W` [PSS retrofit](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/premium_sound_system_nachruesten_fl)`]` |
| Harness resistance check | Each Quadlock speaker pair (`A1–A5`, `A2–A6`, `A3–A7`, `A4–A8`) should measure **`3–6 Ω`**, with open circuit (`OL`) to `A12` (`GND`) and `A15` (`+12 V`) `[S, W` [diagnose](https://mk4-wiki.denkdose.de/artikel/audio_navigation/diagnose_radio_kein_ton)`]` |

**Door floor connectors (facelift Mondeo Mk4)** `[S, W` [C23-AB](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl)`, ` [C23-CD](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-cd_fl)`]`:
- **`C23-AB` (driver side, 16-pin green):** `LR+` (`BN-GN`), `LR−` (`BN-YE`), `LF+` (`WH`), `LF−` (`WH-BN`), all `1.0 mm²`, plus pin 7 `GN-VT` (`0.35 mm²`, `"SW ANTENNA AMPLIFIER PWR"` fed from `Quadlock B2`).
- **`C23-CD` (passenger side, 14-pin grey, `3U2Z-14S411-BJAC`):** `RF+` (`WH-VT`), `RF−` (`WH-OG`), `RR+` (`BN-WH`), `RR−` (`BN-BU`), all `1.0 mm²`.

## Target 8 + 1 active audio system (`2026-11-28`)

All **8 door speakers are driven actively** (eliminating passive crossover losses) by **Board 1's on-board `4×` stereo digital-input Class-D DSP amplifier ICs (`8 channels`, design target up to `50 W` per channel as music peaks with the candidate `TAS5828M`; the `TAS5825M` fallback gives about `30 W`; see [Audio and DSP](audio-dsp.md#output-power-what-the-chips-can-deliver))**, while the **12" JBL CS1214 trunk subwoofer (`250 W RMS`)** is fed by **Board 1's `TI PCM5122/5142` Smart Subwoofer DAC → Sub RCA Line-Out** (`8 + 1 = 9 active channels total`):

| Channel | Amplifier / Output on Board 1 | Driver & DSP Processing |
|---|---|---|
| **1 & 2** | `TAS5825M #1` (`I²C 0x4C`) | **Front Left Tweeter** & **Front Right Tweeter** (`~2.5 kHz` 24 dB/oct High-Pass + 15-band EQ + time alignment + AGL tweeter limiter) |
| **3 & 4** | `TAS5825M #2` (`I²C 0x4D`) | **Front Left Woofer** & **Front Right Woofer** (`165 mm`, `~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ + time alignment) |
| **5 & 6** | `TAS5825M #3` (`I²C 0x4E`) | **Rear Left Tweeter** & **Rear Right Tweeter** (`~2.5 kHz` 24 dB/oct High-Pass + 15-band EQ + rear fader) |
| **7 & 8** | `TAS5825M #4` (`I²C 0x4F`) | **Rear Left Woofer** & **Rear Right Woofer** (`165 mm`, `~80 Hz – 2.5 kHz` Band-Pass + 15-band EQ + rear fader) |
| **9 (`Sub RCA`)** | `PCM5122 / PCM5142` (`I²C 0x4A`, `2.1 V RMS` Sub RCA out) | **Trunk Subwoofer (`JBL CS1214` 12" sealed, external `≥ 250 W RMS` mono amp)** — digital low-pass (`40–150 Hz`), subsonic high-pass (`15–35 Hz`), phase (`0°/180°`), and bass level modulated digitally on the Sub RCA stage |

*(Staged wiring advantage: before dedicated tweeter wires are pulled into the doors, Board 1 can drive the 4 stock `Quadlock A1–A8` speaker pairs in 4-channel mode + Sub RCA simply by selecting a 4-channel crossover preset in `ESP32 #2`'s Wi-Fi Web UI at `http://192.168.4.1`.)*

## Trunk subwoofer (`JBL CS1214`)

- **Driver specifications:** JBL `CS1214` 12" subwoofer, single `4 Ω` voice coil, **`250 W RMS` / `1000 W` peak**, `35–200 Hz` frequency response, `153 mm` mounting depth `[S,` [JBL spec sheet](https://support.harmanaudio.com/on/demandware.static/-/Sites-masterCatalog_Harman/default/dw2c89c107/pdfs/Specification%20Sheet%20-%20CS1214%20(English%20EU).pdf)`]`.
- **Sealed enclosure target:** **`1.0 ft³` (`28.3 L`)** optimum sealed internal volume (`0.75–1.1 ft³` range; `Fs = 28 Hz`, `Vas = 76.7 L`, `Qts = 0.54`, `Xmax = 21 mm` `[S, secondary,` [speakerboxlite](https://speakerboxlite.com/subwoofers/jbl-cs1214/specifications)`]`), rebuilt from the wood of the existing ported enclosure to fit nearly flush in the estate's rear wheel-arch recess.
- **Amplification:** External mono Class-D subwoofer amplifier (`≥ 250 W RMS` into `4 Ω`) powered from a dedicated fused battery feed and controlled via Board 1's `PCM5122` Sub RCA output and pop-free remote turn-on line.
