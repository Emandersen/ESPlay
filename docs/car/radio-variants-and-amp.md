# Radio variants and factory amp

[Index](../INDEX.md) · See also: [Quadlock pinout](quadlock-pinout.md) · [Power](../hardware/power.md) · [Speakers and sub](../hardware/speakers-and-sub.md) · [Faceplate and display](faceplate-display.md) · [Decisions](../decisions.md)

## Resistive vs CAN-type Quadlock harness

| Feature | Resistive harness | CAN-type harness (Mondeo Mk4 post-mid-2008) |
|---|---|---|
| `A16` with ignition on | `12 V` | `0 V` / unpopulated |
| Illumination | Analogue on `A14` | From MM-CAN dimmer frames (`0x287` / `0x289`) |
| Steering-wheel controls | Resistor ladder on `B6/B8` | **Resistor ladder on `B6/B8`** `[S]` (not CAN) |
| Replacement system interface | Voltage divider on `A16`, ADC on SWC | Decode MM-CAN for ignition (`0x285`) and dimmer (`0x287/0x289`), sample SWC ladder on `ADC1` (`B6/B8`), plus optional `C21 pin 17` ignition tap |

**Mondeo Mk4 harness architecture `[S, community]`:** The MK4-Wiki confirms that `A14` and `A16` are unpopulated on all Mondeo Mk4 harnesses built after mid-2008; ignition arrives on MM-CAN `0x285` and illumination brightness on `0x287/0x289` `[S, W` [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)`, ` [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion)`, ` [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix)`]`. Meanwhile, the steering-wheel audio buttons remain an analogue resistor ladder on `B6/B8` `[S, W` [Lenkradfernbedienung](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung)`]`.

The wake and power-down design built around this harness is detailed in [Power](../hardware/power.md#wake-and-sleep).

## Head unit variants and this car's radio (`BS7T-18C815-AF`)

Factory head units for the facelift (FL) Mondeo Mk4 `[S, W` [device overview FL](https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:geraeteuebersicht_fl)`]`:

| Unit | Part numbers | Manufacturer | Source |
|---|---|---|---|
| 6000 CD pre-facelift (vFL) | **`8S7T-18C815-AA`** | Visteon | `[S, W` [6000CD Varianten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_6000cd:varianten)`]` |
| **6000 CD facelift (FL)** (MP3 + dual-FAKRA antenna diversity) | **`BS7T-18C815-AD` / `-AF` / `-AC` / `-AH`** (`BS7T-18C815-AF` fitted in this car `[M]`) | Visteon | `[S, W]` / `[M, 2026-11-25]` |
| Sony CD/MP3 / DAB | **`BS7T-18C939-xx`** (e.g. `-DC`, `-FB`), `8S7T-18C939-ME` | Sony-badged | `[S, W` [Sony Varianten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_sony:varianten)`]` |
| Sony Audiophile (PSS) | Label `"CD345 - MCA SONY AUDIOPHILE"` | Sony-badged | `[S, W` [PSS Komponenten](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/komponenten)`]` |
| Navigation | `MCA` / `MCA2` / `MCA-Plus` | Bosch / Blaupunkt | `[S, W, MH]` |

**Confirmed head unit in this car (`2026-11-25/26 [M]`):**
- **Part number & serial:** Visteon **`BS7T-18C815-AF`**, serial **`V014474`**, dealer-fit `30.11.2011`, unlock code **`6701`** (verified working on the radio `[M]`).
- **Internal hardware:** Oval 6000 CD faceplate (`IS3911AB02989` with Freescale `MC68HRC908JL3E` MCU and removable 6-pin red segmented LCD `VP7S7F-ASY105A-AB`), main board `VPAELF-14A608-AD / PWB17133` with Renesas `V850ES/SJ3` (`µPD70F3357`) main MCU, `NXP 70184SC` audio DSP, and Toshiba `TC94A34FG` CD processor (`[M]`, [Faceplate and display](faceplate-display.md)).
- **Casing label quirk:** The top casing sticker prints `MODEL CD345 - MCA PREMIUM` alongside `BS7T-18C815-AF`, which appears to be a generic Visteon EUCD platform label template rather than an indicator of an external PSS amplifier.

### Identifying the radio on any Mondeo Mk4

1. **Casing label:** Prefix `18C815` indicates the 6000 CD family; `18C939` indicates the Sony family `[S]`.
2. **Preset `1+6` diagnostic mode:** Holding preset buttons `1` and `6` for ~10 seconds scrolls the firmware and serial sequence (`CD C6 08 01`, `FD 07-02-08`, `09/03/2011`, `SN`, `FDMCA1 B V014474`, `CS 7D14ASSB` on this car `[M]`).
3. **Read-only UDS DIDs:** DIDs `F18C` / `F190` / `F191` at CAN address `0x727/0x72F` (read-only; diagnostic writes are strictly forbidden).

## Factory amplifier

**Confirmed on 2026-11-25 (`[M, visual]`): this car has no external factory amplifier.**

On facelift Mondeo Mk4 models, the only external factory amplifier is the **Premium Sound System (PSS)** module (`BS7T-18B849-AA` / Bosch `7 607 792 231`, 265 W), which was fitted only with the Sony Audiophile Edition or MCA navigation and mounts **behind the small storage / OBD compartment under the driver-side light switch** `[S, W` [PSS Komponenten](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/komponenten)`, ` [amplifier](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/amplifier)`]`. Visual inspection behind that compartment on 2026-11-25 confirmed it is empty `[M]`, meaning all four door speaker channels (`A1–A8`) run directly from the radio cavity to the doors ([Speakers and sub](../hardware/speakers-and-sub.md)).

## Fuses

| Feed | Fuse | Rating | Wiring path | Source |
|---|---|---|---|---|
| **Radio permanent +12 V (`A15`)** | **BCM (passenger junction box) `F21` `"Radio supply"`** | **`15 A`** | BCM `C1BP02-C` pin 65 (`1.5 mm²` `"AUDIO 30 FEED"`) → splice `SP558` → radio `A15` (`plain grey` wire on this car `[M]`) **and** the Sound & Connect Bluetooth module (`C2MM01` pin 18) | `[S, W` [BCM fuses FL](https://mk4-wiki.denkdose.de/artikel/bcm/sicherungen_fl)`, ` [BCM C3 FL](https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl)`, ` [S&C pinout](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)`]` |
| Engine-bay junction box (`BJB`) `F21` | `F21` | `30 A` | `"VQM/non VQM: Cluster/Audio/AC/FLR"` upstream supply | `[S, W` [engine fuses FL](https://mk4-wiki.denkdose.de/artikel/sicherungen/motorraum_fl)`]` |
| Engine-bay junction box (`BJB`) `F43` | `F43` | `15 A` | `"Audio / BVC module / DAB module"` (feeds the standalone DAB module pin 6, not the 6000 CD radio) | `[S, W` [DAB pinout](https://mk4-wiki.denkdose.de/artikel/dab/dab_pinout)`]` |
| Engine-bay junction box (`BJB`) `F41` | `F41` | `20 A` | `"Instrument panel"` ignition feed via relay `R7` (feeds `C21 pin 17` ignition tap) | `[S, W]` |
| Rear junction box (`RJB`, boot) `FC9 / FC10 / FC5` | `FC9 / FC10 / FC5` | `20 A / 10 A / 7.5 A` | PSS external amplifier / Sony audio / CD changer | `[S, W` [rear fuses FL](https://mk4-wiki.denkdose.de/artikel/sicherungen/fl)`]` |

## Antenna diversity system

`[S, W` [FAKRA usage](https://mk4-wiki.denkdose.de/artikel/audio_navigation/fakra_stecker)`, ` [FAKRA codes](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/fakra)`, ` [Antennendiversität](https://mk4-wiki.denkdose.de/artikel/antennendiversitaet/start)`]`

- Facelift Mondeo Mk4 estates use **rear side-window glass antennas** in the load space connected to the radio via **two FAKRA coax leads (black and white)** `[S]`.
- **Black FAKRA (`A`):** Primary driver-side window antenna (no coax phantom power). Its rear amplifier is powered via a dedicated green/violet wire (`GN-VT "SW ANTENNA AMPLIFIER PWR"` on floor connector `C23-AB` pin 7) fed from the radio's **`Quadlock B2` (`SW A+`) switched +12 V output** (`≤ 400 mA`) `[S/I]`. Faceplate board reproduces this switched +12 V output on `B2`.
- **White FAKRA (`B`):** Secondary passenger-side window antenna whose isolator module is **phantom-powered over the coax center conductor** by the stock radio `[S]`.

## Other modules on MM-CAN

- **Factory Bluetooth / Voice (`"Sound & Connect"`, `SRM`) module:** An MM-CAN node (`UDS 0x772`) mounted **on a bracket above the glovebox directly in front of the passenger airbag** `[S, W` [SRM module](https://mk4-wiki.denkdose.de/artikel/sound_connect/sc_modul)`]`. Because the glovebox area also contains the yellow passenger-airbag-deactivation connector `[S, W` [Handschuhfach](https://mk4-wiki.denkdose.de/artikel/handschuhfach/komponenten)`]`, that area is inspected visually only and never probed ([Safety](../safety.md#car-and-wiring)). On this car (`2026-11-25 [M]`), Convers+ has no phone-pairing menu, confirming no active factory Bluetooth pairing.
- **Reverse gear signal:** The BCM reads the gearbox reverse switch and broadcasts reverse gear state on MS-CAN, which the IPC gateways onto MM-CAN (`0x433` bit `D4.1`) `[S, W` [BCM Funktion](https://mk4-wiki.denkdose.de/artikel/bcm/funktion)`, ` [RVC Funktion](https://mk4-wiki.denkdose.de/artikel/rueckfahrkamera/funktion)`]`.
