# Quadlock pinout (Mk4 leads, unverified for this car)

[Index](../INDEX.md) · Measured in [step 1B](../steps/01b-resistance.md) and [1C](../steps/01c-voltage.md), logged in the [Measurement log](../logs/measurement-log.md) · See also: [CAN bus](can-bus.md) · [Radio variants and amp](radio-variants-and-amp.md) · [Power](../hardware/power.md)

**Status of every row:** [S] as a lead, [U] for this 2012 Mondeo until measured ([M]). The main source is now the **Mondeo Mk4 wiki (key W)**: [mk4-wiki Quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock) (Mk4, "valid for practically all Ford radios with FAKRA", page rev. 2023-11-16). It quotes Ford wiring-diagram names (block B = `C2ME03-B-*`, block C = `C2ME03-C-*`), so the author probably worked from Ford EWD/ETIS diagrams [I]. It is still a community wiki from one author family: treat it as **[S, community]** ([Sources](../reference/sources.md#mondeo-mk4-community-sources-key-w-and-others)). Which physical end is pin 1 is **unknown**: read the moulded numbers on the connector.

The older leads (H = 2010 Galaxy with colours, F = 2011 Focus; [Sources](../reference/sources.md#car-wiring-and-radio)) are kept only as a **historical/secondary** column, clearly labelled "Galaxy 2010". Where H/F and W disagree, W is Mondeo-Mk4-specific and is the lead to use [I].

## Connector and parts

40-pin Quadlock = block A (16 pins), block B (12 + X/Y), block C (12 + X/Y) [S]. One FAKRA black + one FAKRA white aerial lead are separate ([Radio variants and amp](radio-variants-and-amp.md#antenna)). Some Mk4 cars may have a 17-pin variant that interface vendors exclude; no Mk4 source explains it (possibly the Sony "Audiophile" extra grey 10-pin socket, or a Focus variant [U]).

| Part | Number | Label / source |
|---|---|---|
| Housing (wiki: "radio-side socket / vehicle-side plug") | **Molex 98681-1001**, "MOST frame receptacle housing, 40 electrical + 4 optical circuits, black, with strain relief"; takes Molex 0.635 mm MOX and 2.80 mm Tyco MPQ terminals. A receptacle with female terminals is the **car-harness side** [I] | [S, W [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)]; [S, snippet, [dtsheet 98681-1001](https://dtsheet.com/model/632272), [eeworld](https://en.eeworld.com.cn/datasheet/view/4868366.html)] |
| Speaker insert A1-A8 | **Molex 98685-0001** (wiki). Molex lists **98685-1001** as "MOST receptacle power connector for 2.80 mm terminals, with TPA, 8 circuits". Suffix conflict: check the moulding ([K14](../open-questions.md#conflicts-between-sources)) | [S, W]; [S, snippet, Molex] |
| Block A terminals (TE MPQ, female) | 0.35-0.50 mm²: 968678-2 (reel) / 929155-2 (loose); 0.50-1.00 mm²: 968074-2 / 929156-2; 1.00-2.50 mm²: 968075-2 / 929157-2 | [S, W] |
| Block B/C terminals | MQS (Micro Quadlock System) female contacts, 0.64 mm | [S, W "Kontakte nachrüsten"] |
| 40-way MQS plug housing (female terminals) | TE 1473252-1 (RS 712-2520 / 164-0642). Whether it is the exact Ford B/C insert: [U] | [S, snippet, [RS](https://uk.rs-online.com/web/p/automotive-connectors/7122520)] |
| Radio-side male header | unknown (soldered on the radio PCB) | unknown |
| T-cable / mating halves (reference) | **ACV "T-Kabel Ford 40-pin Quadlock" (m/f)**, listed for Mondeo B4Y/B5Y/BWY/BA7 06/2003-08/2014, about €28: gives a male and a female Quadlock without crimping. **Not used for probing** (owner, 2026-11-25: the CAN tap is pins in the car-side Quadlock, [step 1D](../steps/01d-can-listen.md#wiring)). Still a possible source of mating halves for the final plug-in adapter lead [I] | [S, snippet, [masori.de](https://masori.de/en/products/t-kabel-ford-40pin-quadlock)] |
| Loose pins | Pre-crimped MQS/MPQ pins with wire ("MQS Quadlock Buchse Leitung"), about €0.05-0.20 per pin; distributors autoelektrik24.de, DeyTrade, Mouser, RS | [S, W [Bezugsquellen](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/bezugsquellen_steckverbinder)] |

TE's Quadlock family includes MQS 0.63 mm tab terminals (receptacles contact a 0.63 × 0.63 mm pin on four sides) and larger Micro Power / Power Quadlok sizes [S] [TE MQS](https://www.te.com/usa-en/products/connectors/automotive-connectors/intersection/mqs.html). Per W, block A uses 2.8 mm MPQ and blocks B/C use 0.64 mm MQS [S, community]; not confirmed on this car [U]. A Dupont male pin is nominally 0.64 mm square [I], close to MQS size but not an MQS tab: insert only if it slides in with no force, and never into the power pins; a spread receptacle can cause an intermittent radio supply later [I]. If A9/A10 sit in 2.8 mm MPQ receptacles, a 0.64 mm Dupont pin will be loose there and contact will be intermittent [I]. The CAN tap at A9/A10 uses Dupont pins slid in **from the wire side** of the car-side Quadlock (back-probing; owner, 2026-11-25, [F6](../decisions.md#made); [K23](../open-questions.md#conflicts-between-sources) settled), so the pin touches the terminal instead of entering the 2.8 mm socket [I]. No force, and don't push the terminal back out of the housing ([CAN bus](can-bus.md#where-the-radio-connects)).

**Harness slack [S, W [PSS retrofit](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/premium_sound_system_nachruesten_fl)]:** the A-block insert can be pulled out of the car-side frame (pull the **red locking slide** up, lift the tab, push the block out backwards). So the car-side A block could be swapped for a custom-wired insert without cutting the loom [I].

## This car is a CAN-type harness

**There is no resistive variant of the Mondeo Mk4 harness after mid-2008** [S, community]:
- A14 (illumination) and A16 (ignition) are "not populated on Mondeo Mk4" [S, W [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)]. "Pin 16 is not populated on the Mondeo, because ignition state is sent over CAN"; lighting is "signalled over CAN, not as a 12 V signal" [S, W [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion)].
- Mondeos up to about mid-2008 had PWM lighting on pin 14 and CAN lighting; from mid-2008 CAN only [S, W [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix), [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)]. Focus/Kuga radios use PWM on pin 14, which is why Focus sources show A14 in use [S].
- **Steering-wheel audio controls are not on CAN:** a resistor ladder on B6/B8, even on this CAN-type harness [S, W [Lenkradfernbedienung](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung)].
- **No reverse or speed wire exists** at the radio on the Mondeo: both are CAN only [S, W [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion), [BCM Funktion](https://mk4-wiki.denkdose.de/artikel/bcm/funktion)].

This answers D1 from the source side ([Decisions](../decisions.md#open)); [step 1C](../steps/01c-voltage.md) confirms it by measurement.

**Expected populated pins** for a 6000CD car without factory BT, PSS or nav [I, from the tables below plus loop-plug variant CB]: block A: A1-A13 and A15; block B: B2, B6, B8 (B3/B4/B9/B10 only if a CD changer or DAB was prepared; probably empty); block C: C5, C6, C11 (C3/C9/C10/C12 only if the loop wiring goes there; with loop plug CB they are not bridged). All [U] until the pin numbers are read and the plug is photographed.

## Block A (16 pins, black)

A1-A8 sit in a separate removable speaker insert; A9-A16 in the fixed frame [S, W].

| Pin | Function (Mk4) | Mk4 FL colour | Gauge | Galaxy 2010 colour (historical, H) | Expected (car side, radio unplugged) | New system | Measured |
|---|---|---|---|---|---|---|---|
| A1 | Rear right speaker + | BN/WH | 1.0 mm² [I] | brown/white | 3-6 Ω to A5 ([speakers](../hardware/speakers-and-sub.md#stock-layout)) | Amp output RR+ | |
| A2 | Front right speaker + | WH/VT | 1.0 mm² [I] | purple/white | 3-6 Ω to A6 | Amp output RF+ | |
| A3 | Front left speaker + | WH | 1.0 mm² [I] | white | 3-6 Ω to A7 | Amp output LF+ | |
| A4 | Rear left speaker + | BN/GN | 1.0 mm² [I] | brown/green | 3-6 Ω to A8 | Amp output LR+ | |
| A5 | Rear right speaker − | BN/BU | 1.0 mm² [I] | brown/blue | | | |
| A6 | Front right speaker − | WH/OG | 1.0 mm² [I] | orange/white | | | |
| A7 | Front left speaker − | WH/BN | 1.0 mm² [I] | white/brown | | | |
| A8 | Rear left speaker − | BN/YE | 1.0 mm² [I] | brown/yellow | | | |
| A9 | **MM-CAN High**, 125 kbps | BU/GY | 0.35 mm² [S] | blue/white | ~2.5 V live; ~60 Ω to A10 unpowered | SN65HVD230 CANH | |
| A10 | **MM-CAN Low** | VT/GY | 0.35 mm² [S] | purple | ~2.5 V live | SN65HVD230 CANL | |
| A11 | Ground, signal | BK/BU | unknown | black/blue ("keycode ground") | 0 Ω to body | Ground | |
| A12 | Ground, load. Goes to ground point **G2D114 "IP bracket radio ground"** via splice SP197 | BK/BU | unknown | black/blue | 0 Ω to body | Star ground | |
| A13 | **BCM radio anti-theft line** ("alarm line", +12 V signal from the BCM, BCM end C1BP02-C pin 15 YE/GY "RADIO ANTITHEFT IN"). **Grounded inside the radio**; A11, A12 and A13 are bridged inside the radio. **Not illumination** | YE/GY | — | yellow/grey | BCM-side signal; don't drive until measured | **Design rule: the new PCB must ground A13 like stock** (tie to A11/A12), or the BCM may treat the radio as stolen [I]. The car has a factory alarm [stated, earlier owner research] | |
| A14 | Illumination: **not populated on Mondeo Mk4** (lighting over CAN) | — | — | none ("not used") | empty | Dimming from MM-CAN 0x287/0x289 ([CAN bus](can-bus.md#mondeo-mk4-id-leads)) | |
| A15 | +12 V permanent (Kl.30), BCM end C1BP02-C pin 65 BN/RD "ICM+IAM, AUDIO 30 FEED SUPPLY", **BCM fuse F21 15 A**, shared with the BT/S&C module | BN/RD | **1.5 mm²** | brown/red | 12 V always (battery-saver switching unknown, [Q33](../open-questions.md#questions)) | Baseboard input via own fuse, TVS, buck ([Power](../hardware/power.md)) | |
| A16 | Ignition (Kl.75): **not populated on Mondeo Mk4** (ignition over CAN) | — | — | none ("not used") | empty | Ignition from MM-CAN 0x285, or a C21 pin 17 tap ([Power](../hardware/power.md#wake-and-sleep)); if a wire is ever used: divider 68k + 10k + clamp ([Power](../hardware/power.md#component-rules)) | |

Sources for A11-A16: [S, W [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock), [BCM C3 FL](https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl), [S&C pinout](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)]. A9/A10 colour and gauge match the MM-CAN pair on the S&C module (C2MM01-14/15), the DAB module and the PSS amp [S, W]. Speaker gauges are inferred from the same colours at 1.0 mm² on the C23-AB/CD floor connectors [S, W [c23-ab](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl), [c23-cd](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-cd_fl)].

## Block B (12 pins + X/Y, black)

| Pin | Function (Mk4) | Mk4 colour | Galaxy 2010 colour (historical, H) | Expected | New system | Measured |
|---|---|---|---|---|---|---|
| X / Y | USB D+ / D− (generic). Almost certainly unused: USB belongs to the S&C module [S/I] | — | — | empty | Unused | |
| B1 / B7 | MONO IN + / − (hands-free) | — | none | | Unused | |
| B2 | **SW A+**: 12 V out while the radio is on, for external devices. Loadable to **400 mA (limited at 1.2 A)** [S]. Most likely powers the **rear antenna amplifier** via C23-AB pin 7 GN-VT "SW ANTENNA AMPLIFIER PWR" [I, medium-strong] | not listed | green/purple | radio output: nothing with the radio unplugged | **Design rule: the new PCB must output switched 12 V on B2, current-limited well under 400 mA**, or the black aerial loses its amplifier [I]. Separate from the aftermarket amp remote. Behaviour and continuity: [Q35](../open-questions.md#questions) | |
| B3 / B9 | CDC-IN L+ / L− (CD changer or DAB) | GN/BK, VT/GY | none | probably empty | Unused | |
| B4 / B10 | CDC-IN R+ / R− | GY/RD, YE/GY | none | probably empty | Unused | |
| B5 | PTA phone mute | — | none | | Unused (calls handled in the ESP32) | |
| B6 | SWC signal (resistor ladder) | GY/YE | grey/yellow | ladder: idle ~5060 Ω, Vol+ 150, Vol− 54, Seek< 562, Seek> 300, Mode 1040 Ω to B8 [S, single source] | ESP32 ADC1 ladder input | |
| B8 | SWC ground | BU/WH | blue | 0 Ω to body | Ladder reference | |
| B11 | AVC/VSS (GALA speed PWM). **Not present on the Mondeo** (speed is CAN only) | — | none (old docs: "reverse sense") | empty | Unused. Speed from CAN | |
| B12 | AECD sub enable | — | none (old docs: "speed signal") | empty | Unused | |

Sources: [S, W [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock), [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion), [Lenkradfernbedienung](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung), [C23-AB](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl), [DAB antenna isolator](https://mk4-wiki.denkdose.de/artikel/dab/dab_antennen_isolator)]. **No reverse pin on the Mk4 Quadlock** [S]. B9 (VT/GY) and B10 (YE/GY) share colours with A10 and A13 in the source table; possibly real, possibly transcription [U]. The wiki also puts the speed pin on "pin 12 of chamber B" on another page; neither is wired on the Mondeo ([K17](../open-questions.md#conflicts-between-sources)).

## Block C (12 pins + X/Y, white)

| Pin | Function (Mk4) | Mk4 colour | Galaxy 2010 colour (historical, H) | Expected on this car | New system | Measured |
|---|---|---|---|---|---|---|
| X / Y | /USB_DNL, /EXT_BOOT | — | — | empty | Unused | |
| C1 / C7 | **Centre speaker + / −, MCA2 / MCA-Plus nav only** | — | green / grey-yellow (old docs: "RSE / rear left") | empty [I] | Unused | |
| C2 / C8 | **Sub line out + / −, MCA nav only** | — | none (old docs: "RSE / rear right") | empty [I] | Unused (DSP sub channel replaces) | |
| C4 | Sub-out shield (MCA only) | — | none (old docs: "Subwoofer +") | empty [I] | Unused | |
| C3 / C9 | MONO2 + / −, to the Sound & Connect module | BN-RD, BU-RD | brown/red, blue/red | only with S&C | Unused | |
| C5 | EXT.AUX2 L (glovebox AUX via the loop plug) | WH-VT | white/purple | line level | Possible line input | |
| C11 | EXT.AUX2 R | YE-BU | yellow/blue | line level | Possible line input | |
| C6 | Audio GND / AUX shield | BK (OG-GN) | black | 0 Ω to body | May reuse | |
| C10 | Mic GND (roof mic). On harnesses built **up to 08/2008** it is on C6 (C6/C10 swapped) | BU | none (old docs: "Subwoofer −") | only if the loop plug bridges the mic | Mic return if reused | |
| C12 | Mic + (roof-console mic) | BN | brown | only if the loop plug bridges the mic; with loop plug 8G9T-14N000-CB (6000CD, no BT) the mic does **not** reach C10/C12 [S, W [loop_pinbelegung_cb](https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:loop_pinbelegung_cb)] | Reuse if bias/type known, else new mic (D8) | |

Sources: [S, W [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock), [loop_pinbelegung_ba](https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:loop_pinbelegung_ba)]. **Conflict inside the wiki on AUX2 L/R** (C5/C11 swapped on the loop page): meter it ([K13](../open-questions.md#conflicts-between-sources)). The loop plug C22 sits in the harness above the glovebox on the cross-member, housing TE 1-1419158-7 [S, W [loop_position](https://mk4-wiki.denkdose.de/artikel/audio_navigation/loop_position)]. The 3.5 mm AUX jack (glovebox or armrest) runs to loop pins 18/19/20, then with plug CB to C5/C11/C6; it is not wired to the BT module [S, W [S&C Komponenten](https://mk4-wiki.denkdose.de/artikel/sound_connect/komponenten)].

## ASCII map (Mk4 functions)

```
 BLOCK A (16)              BLOCK B (12 + X/Y)        BLOCK C (12 + X/Y)
 A1  RR+                   B1  MONO IN+              C1  CENTRE+ (MCA only)
 A2  RF+                   B2  SW A+ (ant. amp)      C2  SUB OUT+ (MCA only)
 A3  LF+                   B3  CDC L+                C3  MONO2+ (S&C)
 A4  LR+                   B4  CDC R+                C4  SUB SHIELD (MCA only)
 A5  RR-                   B5  PHONE MUTE            C5  AUX2 L
 A6  RF-                   B6  SWC LADDER            C6  AUDIO GND / SHIELD
 A7  LF-                   B7  MONO IN-              C7  CENTRE- (MCA only)
 A8  LR-                   B8  SWC GND               C8  SUB OUT- (MCA only)
 A9  MM-CAN H              B9  CDC L-                C9  MONO2- (S&C)
 A10 MM-CAN L              B10 CDC R-                C10 MIC GND
 A11 GND (signal)          B11 AVC/VSS (not on Mondeo) C11 AUX2 R
 A12 GND (load, G2D114)    B12 SUB ENABLE            C12 MIC+
 A13 ANTI-THEFT (grounded in radio)
 A14 not populated (illum on CAN)
 A15 B+ PERMANENT (BCM F21 15 A)
 A16 not populated (ign on CAN)
```

Minimum to run any aftermarket unit: four speaker pairs, ground, A15, and an ignition source [S, F]. On this car the ignition source is CAN or a separate tap ([Power](../hardware/power.md#wake-and-sleep)).

## Still to measure or check on the car

Moulded pin-1 position; which cavities are populated in B and C; A11/A12 gauge; AUX L/R on C5/C11; whether B2 has a wire and its colour; housing part numbers moulded on the car-side plug ([step 1A](../steps/01a-look-and-remove.md), [1B](../steps/01b-resistance.md), [1C](../steps/01c-voltage.md)).

## Known conflicts

| # | Conflict | Status |
|---|---|---|
| 1 | CAN on A9/A10 (4 sources + W) vs "pins 1/6" (one Focus post) | A1/A6 are speakers in every table, so 1/6 is probably another connector [I]. Measure |
| 2 | CAN wire colours: Galaxy blue/white + purple; Focus grey + blue; Mk4 W BU/GY + VT/GY | Settled for this car's model by W (Mk4-specific) [S, community]; Galaxy/Focus are historical. Confirm on the plug |
| 3 | A13/A14: alarm sense + illumination (H/F) vs illumination on A13, ignition on A16 (acv) | **Settled by W** [S]: A13 = BCM anti-theft line, grounded in the radio; A14/A16 not populated on the Mk4 |
| 4 | A14/A16 "not used" (Galaxy) vs present on resistive cars | **Settled by W** [S]: not populated on the Mondeo Mk4 after mid-2008 |
| 5 | Aux pins "5, 6, 11 (+12 mic)" in one thread | Settled: block C (C5/C6/C11/C12) [S, W]. L/R order still conflicts inside W ([K13](../open-questions.md#conflicts-between-sources)) |
| 6 | C1/C2/C7/C8 called RSE (H) vs rear speakers (F) | **Settled by W** [S]: centre speaker and sub line out, MCA nav only; empty on this car [I] |
| 7 | Duplicate colours (A11 = A12; A15 = C3) in H | A11 = A12 = BK/BU is confirmed by W (both grounds). A15 BN/RD vs C3 BN-RD also in W. B9/A10 and B10/A13 duplicates in W [U] |
| 8 | B11 reverse / B12 speed (old docs) vs W | **Settled by W** [S]: B11 = AVC/VSS (not wired on the Mondeo), B12 = sub enable; no reverse or speed wires |
