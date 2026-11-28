# Speakers and sub

[Index](../INDEX.md) · See also: [Audio and DSP](audio-dsp.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Quadlock pinout](../car/quadlock-pinout.md) · [Step 5](../steps/05-audio-dsp.md)

## Stock layout

The owner describes a tweeter and a woofer front and rear, split by a passive crossover, fed by only **4 radio channels** (A1-A8) [stated]. The Mk4 sources now fill in the details.

**Factory speaker fits (Mk4)** [S, W [Lautsprechersysteme](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lautsprechersysteme)]:

| Item | Detail |
|---|---|
| Fits offered | 4 (front doors only), **8 (standard: woofer + tweeter in every door)**, 9, 10, 11 ("High Speaker Set"), 11 ("8 Channel Audiophile" = PSS) |
| Woofer, FL | **4 Ω, 25 W**, Ford **BS7T-18808-FA** or **6M2T-18808-FC** (vFL: 20 W, 6M2T-18808-FB/-BC) |
| Woofer size | **165 mm (6.5")** front and rear [S, aftermarket adapters: [incartec 165 mm rear](https://incartec.co.uk/Pages/Product.aspx?P=2631) (Mondeo Mk4 FL 2010-2014), SFKU-JAG01-165 front+rear (snippet)]. (Celsus lists 5.25" and 6.75" kits for the Mk4 [S]; aftermarket kit sizes, not the stock size [I]) |
| Door tweeter (upper) | Ford **6M2T-18808-EA** (FINIS 1378460), the same part as the PSS centre speaker |
| Diagnostic check | A1-A5 and A4-A8 (and the other pairs) should read **3-6 Ω**. Lower suggests a short or failing capacitors on the speakers; higher suggests corrosion. Each speaker lead to A12 or A15 should read open [S, W [diagnose](https://mk4-wiki.denkdose.de/artikel/audio_navigation/diagnose_radio_kein_ton)] |
| Radio amp | The stock radio's amp chip has load diagnostics and switches off a channel or pair when it sees a fault [S, same page] |

**For this car [I, strong if the 6000CD is confirmed]: 8 speakers, 4 Ω, 165 mm woofers plus door tweeters, 4 channels straight from A1-A8, no factory amp, no sub, no centre speaker.** Step [1B](../steps/01b-resistance.md) settles it: pairs read 3-6 Ω, and FC9 is empty ([Radio variants and amp](../car/radio-variants-and-amp.md#factory-amp-d2)).

**Tweeter wiring on a non-PSS car: the sources conflict** ([K15](../open-questions.md#conflicts-between-sources)):
- The speaker page says the front tweeter and woofer are "each wired separately to the radio", while the rear ones are "joined and split by a simple filter at the speaker" [S, W].
- The PSS retrofit guide (hands-on) says that on non-PSS cars you "remove the cable from the woofer to the tweeter inside the door": the front tweeter is fed from the woofer's terminals inside the door. Separate tweeter wires (C23-AB 13/14, C23-CD 5/6) exist **only on PSS cars** ("OPT-PSS") [S, W [PSS retrofit](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/premium_sound_system_nachruesten_fl), [C23-AB](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl), [C23-CD](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-cd_fl)].
- The retrofit guide is more specific and tied to the connectors [I]. Leaning: **only 4 channels leave the radio**, and the tweeters hang off the woofers in the doors. This fits the owner's description.

**Floor connectors (FL), radio to doors** [S, W, links above]:
- **C23-AB (driver side, 16-pin green):** LR+ BN-GN / LR− BN-YE / LF+ WH / LF− WH-BN, all 1.0 mm². Also pin 7 GN-VT 0.35 mm² "SW ANTENNA AMPLIFIER PWR". PSS only: 13/14 FL tweeter.
- **C23-CD (passenger side, 14-pin grey, Ford 3U2Z-14S411-BJAC):** RF+ WH-VT / RF− WH-OG / RR+ BN-WH / RR− BN-BU, all 1.0 mm². PSS only: 5/6 FR tweeter, 7 amp power (2.5 mm², FC9), 8/9/12/13 sub.

Unknown: the tweeter's own crossover/capacitor value; rear-door tweeter part number and size; front-door tweeter size. Measure on the car: resistance per pair, whether FC9 is fitted, whether C23-CD pins 7/8/9 are present ([Q14](../open-questions.md#questions)).

## Goal ([F12](../decisions.md#made), updated 2026-11-28 with [F25](../decisions.md#made))

All **8 door speakers active** (no passive crossovers) driven directly by **Board 1's on-board `4× TI TAS5825M` digital-input Class-D DSP amplifiers (`8 channels × 50–65 W RMS`)**, plus **1 mono subwoofer (`JBL CS1214` 250 W RMS in the boot) fed by Board 1's `TI PCM5122/5142` Smart Subwoofer DAC → Sub RCA Line-Out** (`8 + 1 = 9 active channels total`):

| Channel | Amplifier / Output on Board 1 | Driver |
|---|---|---|
| 1 & 2 | `TAS5825M #1` (`I²C 0x4C`, `~2.5 kHz` 24 dB/oct HPF + 15-band EQ + Tweeter limiter) | **Front Left Tweeter** & **Front Right Tweeter** |
| 3 & 4 | `TAS5825M #2` (`I²C 0x4D`, `~80 Hz – 2.5 kHz` BPF + 15-band EQ) | **Front Left Woofer** & **Front Right Woofer** (165 mm) |
| 5 & 6 | `TAS5825M #3` (`I²C 0x4E`, `~2.5 kHz` 24 dB/oct HPF + 15-band EQ + Rear Fader) | **Rear Left Tweeter** & **Rear Right Tweeter** |
| 7 & 8 | `TAS5825M #4` (`I²C 0x4F`, `~80 Hz – 2.5 kHz` BPF + 15-band EQ + Rear Fader) | **Rear Left Woofer** & **Rear Right Woofer** (165 mm) |
| 9 (Sub RCA) | `PCM5122 / PCM5142` (`I²C 0x4A`, `2.1 V RMS` Sub RCA out, digital LPF + subsonic HPF + phase + gain modulation) | **Boot Subwoofer (`JBL CS1214` 12" sealed, external ≥ 250 W RMS mono amp)** |

*(Note: until extra tweeter wire runs are added to the doors, Board 1 can drive the 4 stock Quadlock speaker pairs `A1–A8` in 4-channel full-range mode + Sub RCA simply by loading a 4-channel crossover preset in the `ESP32 #2` Wi-Fi Web UI!)*

The exact split of rear channels is open. Active tweeters need **new wire runs** in the doors (the stock loom carries only four pairs) [S]: the cavities for the PSS tweeter pins on C23-AB/CD and the door connector C25-AB are documented [S, W], or tweeter/woofer leads can be separated at each passive crossover [I]. Protect tweeters: a series capacitor on each active tweeter guards against a DSP misconfiguration sending bass to them [U, common practice].

## Sub ([F13](../decisions.md#made))

- JBL CS1214, 12": single 4 Ω voice coil, 250 W RMS / 1000 W peak, 35-200 Hz, mounting depth 153 mm [S] [JBL spec sheet](https://support.harmanaudio.com/on/demandware.static/-/Sites-masterCatalog_Harman/default/dw2c89c107/pdfs/Specification%20Sheet%20-%20CS1214%20(English%20EU).pdf).
- Recommended sealed volume 1.0 ft³ (28.3 L), range 0.75-1.1 ft³; T/S: Fs 28 Hz, Vas 76.7 L, Qts 0.54, Xmax 21 mm [S, secondary: third-party [speakerboxlite](https://speakerboxlite.com/subwoofers/jbl-cs1214/specifications) page; not in the text of the JBL sheet. Confirm with the JBL owner's manual].
- Current box: large ported box with a wooden port (recommended size).
- Plan: rebuild as a **sealed** box from the same wood, near-flush in the rear wheel-arch area of the estate.
- Needs: a mono sub amp channel, **≥ 250 W RMS at 4 Ω mono** (bridged channel or mono amp) [I from the spec], own fused battery feed, low-pass in the DSP.

## Factory amp

None expected on a 6000CD car; the only FL factory amp is the PSS amp under the light switch / OBD compartment ([Radio variants and amp](../car/radio-variants-and-amp.md#factory-amp-d2)). Measure before removing anything.

## Phasing

Stage 1 (4 ch) keeps the stock passives; stage 2 (active) adds runs and amps. See [step 5](../steps/05-audio-dsp.md).
