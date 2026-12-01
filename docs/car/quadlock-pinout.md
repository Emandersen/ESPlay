# Quadlock pinout (Mk4 leads, unverified for this car)

[Index](../INDEX.md) · Measured during [Harness resistance checks](../steps/01b-resistance.md) and [Harness voltage checks](../steps/01c-voltage.md), logged in the [Measurement log](../logs/measurement-log.md) · See also: [CAN bus](can-bus.md) · [Radio variants and amp](radio-variants-and-amp.md) · [Power](../hardware/power.md)

**Status of every row:** `[S]` as a community or manufacturer lead, `[U]` for this 2012 Mondeo until directly measured (`[M]`). The primary reference is the **Mondeo Mk4 wiki (key `W`)**: [mk4-wiki Quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock) (Mk4, "valid for practically all Ford radios with FAKRA", page rev. 2023-11-16). Because it quotes Ford EWD/ETIS connector designators (Block B = `C2ME03-B-*`, Block C = `C2ME03-C-*`), it reflects official Ford wiring tables (`[S, community]`, [Sources](../reference/sources.md#mondeo-mk4-community-sources-key-w-and-others)).

The older leads (`H` = 2010 Galaxy with colours, `F` = 2011 Focus; [Sources](../reference/sources.md#car-wiring-and-radio)) are retained as a historical reference column labelled `"Galaxy 2010"`. Where `H`/`F` and `W` differ, `W` is Mondeo-Mk4-specific and takes precedence `[I]`.

## Connector and terminal part numbers

The 40-pin Quadlock connector consists of Block A (16 pins), Block B (12 pins + X/Y), and Block C (12 pins + X/Y) `[S]`, plus separate black and white FAKRA aerial coax leads ([Radio variants and amp](radio-variants-and-amp.md#antenna-diversity-system)).

| Part | Number | Label / source |
|---|---|---|
| Housing (vehicle-side receptacle) | **Molex 98681-1001**, "MOST frame receptacle housing, 40 electrical + 4 optical circuits, black, with strain relief"; takes Molex 0.635 mm MOX and 2.80 mm Tyco MPQ terminals `[I]` | `[S, W` [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)`]`; `[S, snippet,` [dtsheet 98681-1001](https://dtsheet.com/model/632272)`, ` [eeworld](https://en.eeworld.com.cn/datasheet/view/4868366.html)`]` |
| Speaker insert `A1–A8` | **Molex 98685-0001** (wiki) / **98685-1001** ("MOST receptacle power connector for 2.80 mm terminals, with TPA, 8 circuits") | `[S, W]`; `[S, snippet, Molex]` |
| Block A terminals (TE MPQ, 2.8 mm female) | `0.35–0.50 mm²`: `968678-2` (reel) / `929155-2` (loose); `0.50–1.00 mm²`: `968074-2` / `929156-2`; `1.00–2.50 mm²`: `968075-2` / `929157-2` | `[S, W]` |
| Block B/C terminals | MQS (Micro Quadlock System) female contacts, `0.64 mm` | `[S, W "Kontakte nachrüsten"]` |
| 40-way MQS plug housing | TE `1473252-1` (RS `712-2520` / `164-0642`) `[U]` | `[S, snippet,` [RS](https://uk.rs-online.com/web/p/automotive-connectors/7122520)`]` |
| Radio-side male header | Soldered on the stock radio's vertical rear connector board | `[M]` |
| Quadlock T-cable / mating adapter harness | **ACV "T-Kabel Ford 40-pin Quadlock" (male/female)**, listed for Mondeo `BA7` `2007–2014`: provides both male and female Quadlock housings for a non-destructive plug-in adapter lead `[I]` | `[S, snippet,` [masori.de](https://masori.de/en/products/t-kabel-ford-40pin-quadlock)`]` |
| Loose pre-crimped leads | Pre-crimped MQS/MPQ contacts with wire ("MQS Quadlock Buchse Leitung"), distributors `autoelektrik24.de`, `DeyTrade`, `Mouser`, `RS` | `[S, W` [Bezugsquellen](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/bezugsquellen_steckverbinder)`]` |

Block A uses **2.8 mm MPQ** receptacles whereas Blocks B and C use **0.64 mm MQS** receptacles `[S, community]` ([TE MQS](https://www.te.com/usa-en/products/connectors/automotive-connectors/intersection/mqs.html)). Because a standard `0.64 mm` square Dupont pin is loose inside a `2.8 mm` Block A socket from the front, tapping `A9/A10` (`MM-CAN`) requires either back-probing along the wire side to touch the metal terminal body, releasing the Block A insert from the main frame, or plugging in a 40-pin Quadlock adapter harness.

**Releasing the Block A insert `[S, W` [PSS retrofit](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/premium_sound_system_nachruesten_fl)`]`:** The Block A insert can be slid out of the car-side Quadlock frame by pulling the **red locking slide** upward, lifting the retention tab, and pushing the insert out backward—exposing the `A9/A10` terminals cleanly without cutting the vehicle loom.

## CAN-type harness architecture

**All Mondeo Mk4 harnesses built after mid-2008 are CAN-type harnesses** `[S, community]`:
- **`A14` (illumination) and `A16` (ignition) are unpopulated** `[S, W` [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)`, ` [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion)`]`. Ignition state (`0x285`) and dashboard illumination brightness (`0x287` / `0x289`) travel exclusively over the 125 kbps MM-CAN bus `[S, W` [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix)`, ` [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)`]`.
- **Steering-wheel audio controls (`SWC`) are an analogue resistor ladder on `B6/B8`**, even on this CAN-type harness `[S, W` [Lenkradfernbedienung](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung)`]`.
- **No dedicated reverse or vehicle-speed wire exists** at the radio Quadlock on the Mondeo Mk4; both signals travel over CAN only `[S, W` [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion)`, ` [BCM Funktion](https://mk4-wiki.denkdose.de/artikel/bcm/funktion)`]`.

## Block A (16 pins, black)

Pins `A1–A8` sit in a separate 8-pin speaker insert; pins `A9–A16` sit in the main frame `[S, W]`.

| Pin | Function (Mk4) | Mk4 FL colour | Gauge | Galaxy 2010 colour (`H`) | Expected (car side, radio unplugged) | Replacement system (`Main board / Faceplate board`, through the adapter harness) | Measured on this car |
|---|---|---|---|---|---|---|---|
| `A1` | Rear right speaker + | `BN/WH` | `1.0 mm²` `[I]` | brown/white | `3–6 Ω` to `A5` | Main board `TAS5830` RR+ | |
| `A2` | Front right speaker + | `WH/VT` | `1.0 mm²` `[I]` | purple/white | `3–6 Ω` to `A6` | Main board `TAS5830` RF+ | |
| `A3` | Front left speaker + | `WH` | `1.0 mm²` `[I]` | white | `3–6 Ω` to `A7` | Main board `TAS5830` LF+ | |
| `A4` | Rear left speaker + | `BN/GN` | `1.0 mm²` `[I]` | brown/green | `3–6 Ω` to `A8` | Main board `TAS5830` LR+ | |
| `A5` | Rear right speaker − | `BN/BU` | `1.0 mm²` `[I]` | brown/blue | | Main board `TAS5830` RR− | |
| `A6` | Front right speaker − | `WH/OG` | `1.0 mm²` `[I]` | orange/white | | Main board `TAS5830` RF− | |
| `A7` | Front left speaker − | `WH/BN` | `1.0 mm²` `[I]` | white/brown | | Main board `TAS5830` LF− | |
| `A8` | Rear left speaker − | `BN/YE` | `1.0 mm²` `[I]` | brown/yellow | | Main board `TAS5830` LR− | |
| `A9` | **MM-CAN High**, 125 kbps | `BU/GY` | `0.35 mm²` `[S]` | blue/white | `~2.5 V` live; `~60 Ω` to `A10` unpowered | Faceplate board CAN transceiver `CANH` | |
| `A10` | **MM-CAN Low**, 125 kbps | `VT/GY` | `0.35 mm²` `[S]` | purple | `~2.5 V` live | Faceplate board CAN transceiver `CANL` | |
| `A11` | Ground, signal | `BK/BU` | unknown | black/blue | `0 Ω` to chassis | Common ground | **Confirmed GND, wire `BK/BU` `[M, 2026-11-25]`** |
| `A12` | Ground, load (to `G2D114 "IP bracket radio ground"` via `SP197`) | `BK/BU` | unknown | black/blue | `0 Ω` to chassis | Power star ground | **Confirmed GND, wire `BK/BU` `[M, 2026-11-25]`** |
| `A13` | **BCM radio anti-theft sense line** (BCM `C1BP02-C` pin 15 `YE/GY` `"RADIO ANTITHEFT IN"`). **Grounded inside the stock radio** (`A11`, `A12`, and `A13` are bridged internally) | `YE/GY` | — | yellow/grey | BCM sense voltage when unplugged | **Design rule: Faceplate board grounds `A13` to `A11/A12` like the stock radio** so the factory alarm sees the radio present | |
| `A14` | Illumination: **not populated on Mondeo Mk4** | — | — | none | empty | Dimming decoded from MM-CAN `0x287/0x289` | |
| `A15` | **+12 V permanent (`Kl.30`)**, from **BCM fuse `F21` 15 A** (`"AUDIO 30 FEED"`, BCM `C1BP02-C` pin 65, shared with the BT module via `SP558`) | `BN/RD` (community) | **`1.5 mm²`** | brown/red | `~12 V` always | Not used for power: the system runs from its own `XT60` battery feed (`2026-12-01`, [Power](../hardware/power.md#battery-feed-connector-wire-and-fuse)) | **Confirmed `~12 V`, wire is plain grey on this car `[M, 2026-11-25]`** |
| `A16` | Ignition (`Kl.75`): **not populated on Mondeo Mk4** | — | — | none | empty | Ignition decoded from MM-CAN `0x285` (or optional `C21 pin 17` tap) | |

Sources for `A11–A16`: `[S, W` [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)`, ` [BCM C3 FL](https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl)`, ` [S&C pinout](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)`]`.

## Block B (12 pins + X/Y, black)

| Pin | Function (Mk4) | Mk4 colour | Galaxy 2010 colour (`H`) | Expected | Replacement system (`Faceplate board`) | Measured |
|---|---|---|---|---|---|---|
| `X / Y` | Generic USB D+ / D− (unused; USB belongs to the S&C module `[S/I]`) | — | — | empty | Unused | |
| `B1 / B7` | `MONO IN + / −` (hands-free) | — | none | empty | Unused | |
| `B2` | **`SW A+`**: switched +12 V output while the radio is on (`≤ 400 mA` continuous, current-limited at `1.2 A` `[S]`). Powers the **rear window antenna amplifier** via `C23-AB` pin 7 `GN-VT` `"SW ANTENNA AMPLIFIER PWR"` `[I]` | not listed | green/purple | `0 V` with radio unplugged | **Design rule: Faceplate board outputs switched +12 V on `B2` (current-limited `< 400 mA`)** | |
| `B3 / B9` | `CDC-IN L+ / L−` (CD changer or DAB) | `GN/BK`, `VT/GY` | none | probably empty | Unused | |
| `B4 / B10` | `CDC-IN R+ / R−` | `GY/RD`, `YE/GY` | none | probably empty | Unused | |
| `B5` | `PTA` phone mute | — | none | empty | Unused (calls handled digitally on `ESP32 #1`) | |
| `B6` | **SWC signal (resistor ladder)** | `GY/YE` | grey/yellow | Idle `~5060 Ω`, Vol+ `150 Ω`, Vol− `54 Ω`, Seek< `562 Ω`, Seek> `300 Ω`, Mode `1040 Ω` to `B8` `[S]` | `ESP32 #2` `ADC1` (`GPIO 39`) ladder input | |
| `B8` | **SWC ground** | `BU/WH` | blue | `0 Ω` to chassis | SWC ladder reference ground | |
| `B11` | `AVC/VSS` speed PWM (**not present on the Mondeo**; speed is CAN only `[S]`) | — | none | empty | Unused | |
| `B12` | `AECD` sub enable | — | none | empty | Unused | |

Sources: `[S, W` [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)`, ` [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion)`, ` [Lenkradfernbedienung](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung)`, ` [C23-AB](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl)`, ` [DAB antenna isolator](https://mk4-wiki.denkdose.de/artikel/dab/dab_antennen_isolator)`]`.

## Block C (12 pins + X/Y, white)

| Pin | Function (Mk4) | Mk4 colour | Galaxy 2010 colour (`H`) | Expected on this car | Replacement system | Measured |
|---|---|---|---|---|---|---|
| `X / Y` | `/USB_DNL`, `/EXT_BOOT` | — | — | empty | Unused | |
| `C1 / C7` | **Centre speaker + / − (`MCA2 / MCA-Plus` nav only)** | — | green / grey-yellow | empty `[I]` | Unused | |
| `C2 / C8` | **Sub line out + / − (`MCA` nav only)** | — | none | empty `[I]` | Unused (Main board `PCM5122` Sub RCA replaces) | |
| `C4` | Sub-out shield (`MCA` only) | — | none | empty `[I]` | Unused | |
| `C3 / C9` | `MONO2 + / −` (to Sound & Connect module) | `BN-RD`, `BU-RD` | brown/red, blue/red | only with S&C | Unused | |
| `C5` | `EXT.AUX2 L` (glovebox 3.5 mm AUX via loop plug) | `WH-VT` | white/purple | line level | Optional line input | |
| `C11` | `EXT.AUX2 R` | `YE-BU` | yellow/blue | line level | Optional line input | |
| `C6` | Audio GND / AUX shield | `BK (OG-GN)` | black | `0 Ω` to chassis | Audio shield return | |
| `C10` | Mic GND (roof-console mic) | `BU` | none | not bridged by loop plug `CB` `[S]` | Mic return if reused | |
| `C12` | Mic + (roof-console mic) | `BN` | brown | with loop plug `8G9T-14N000-CB` (6000 CD without factory BT), the roof mic does **not** reach `C10/C12` `[S, W` [loop_pinbelegung_cb](https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:loop_pinbelegung_cb)`]` | Reuse if wired, or connect new `INMP441` / `MAX9814` mic to Main board | |

## ASCII pinout summary (Mondeo Mk4)

```
 BLOCK A (16)              BLOCK B (12 + X/Y)          BLOCK C (12 + X/Y)
 A1  RR+                   B1  MONO IN+                C1  CENTRE+ (MCA only)
 A2  RF+                   B2  SW A+ (antenna amp)     C2  SUB OUT+ (MCA only)
 A3  LF+                   B3  CDC L+                  C3  MONO2+ (S&C)
 A4  LR+                   B4  CDC R+                  C4  SUB SHIELD (MCA only)
 A5  RR-                   B5  PHONE MUTE              C5  AUX2 L
 A6  RF-                   B6  SWC LADDER              C6  AUDIO GND / SHIELD
 A7  LF-                   B7  MONO IN-                C7  CENTRE- (MCA only)
 A8  LR-                   B8  SWC GND                 C8  SUB OUT- (MCA only)
 A9  MM-CAN H (125 kbps)   B9  CDC L-                  C9  MONO2- (S&C)
 A10 MM-CAN L (125 kbps)   B10 CDC R-                  C10 MIC GND
 A11 GND (signal, BK/BU)   B11 AVC/VSS (not on Mondeo) C11 AUX2 R
 A12 GND (load, BK/BU)     B12 SUB ENABLE              C12 MIC+
 A13 ANTI-THEFT (ground in radio)
 A14 not populated (illum on CAN)
 A15 B+ PERMANENT (12V, grey wire on this car, BCM F21 15A)
 A16 not populated (ign on CAN)
```

## Settled pinout conflicts

| Topic | Discrepancy in older generic tables | Resolution for the Mondeo Mk4 |
|---|---|---|
| CAN pins | A Focus forum post mentioned pins `1/6` vs `A9/A10` in four Mk4 sources | `A1–A8` are speaker lines; MM-CAN is on **`A9` (`CAN-H`) and `A10` (`CAN-L`)** `[S, W]` |
| `A13` and `A14` roles | Older Galaxy/Focus tables labelled `A13/A14` as alarm/illumination | On the facelift Mondeo Mk4, **`A13` is the BCM anti-theft ground sense line**, and **`A14`/`A16` are unpopulated** `[S, W]` |
| `C1/C2/C7/C8` roles | Generic tables called `C1/C2/C7/C8` rear speakers or RSE | On the Mondeo Mk4, they carry the **centre speaker and subwoofer line-out on `MCA` navigation units only** `[S, W]` |
| `B11` and `B12` | Older notes called `B11` reverse and `B12` speed | Neither reverse nor vehicle speed is wired to the Mondeo Mk4 Quadlock; both travel over CAN only `[S, W]` |
