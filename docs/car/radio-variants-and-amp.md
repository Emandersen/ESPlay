# Radio variants and factory amp

[Index](../INDEX.md) · See also: [Quadlock pinout](quadlock-pinout.md) · [Power](../hardware/power.md) · [Speakers and sub](../hardware/speakers-and-sub.md) · [Faceplate and display](faceplate-display.md) · [Decisions](../decisions.md#open)

## Resistive vs CAN plug (D1)

| | Resistive plug | CAN plug |
|---|---|---|
| A16 with ignition on | 12 V | 0 V / empty |
| Illumination | Analogue on A14 | From CAN dimmer frames |
| Steering-wheel controls | Resistor ladder on B6/B8 | **Still a resistor ladder on B6/B8 on the Mondeo Mk4** [S] (not CAN) |
| What the ESP32 needs | Divider on A16, ADC on SWC | Decode CAN for ignition and dimmer; ADC on the SWC ladder; or a separate ignition tap |

**Source answer [S, community]: this car has the CAN plug.** The Mk4 wiki says A14 and A16 are "not populated on Mondeo Mk4" and there is no resistive Mondeo Mk4 harness after mid-2008; ignition comes as MM-CAN 0x285 and illumination as 0x287/0x289 [S, W [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock), [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion), [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix)]. MH: "mk4 [vFL] seems to have pin 14 occupied in quadlock, though 4.5 [FL] don't" [S, [MH t=45](https://microhacker.denkdose.de/viewtopic.php?t=45)]. The steering-wheel audio keys stay a ladder on B6/B8 [S, W [Lenkradfernbedienung](https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung)].

The older weak inference (vendor CAN-ignition leads cover 2010-2014; acv says some Fords keep analogue ignition on A16) is superseded by this Mondeo-specific source ([K8](../open-questions.md#conflicts-between-sources)). [Step 1C](../steps/01c-voltage.md) task C3 still measures A16 to confirm it ([M] overrides any lead). Expected result: "CAN for ignition and illumination, ladder for the steering-wheel buttons".

Commercial proof that CAN-derived ignition, illumination and SWC exist at the plug: InCarTec 29-754-CAN, Connects2 CTSFO011 / CT-QUAD-CAN [S].

The wake design that follows is in [Power](../hardware/power.md#wake-and-sleep).

## Head unit variants

Factory units for the facelift (FL) Mondeo Mk4 [S, W [device overview FL](https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:geraeteuebersicht_fl)]: "ice low" = Ford 6000 CD or Sony; "ice high" = Sony; "nav high" = MCA, MCA2, MCA-Plus (Bosch/Blaupunkt). FX/NX/EX nav units were pre-facelift (vFL) only [S].

| Unit | Part numbers | Maker | Label / source |
|---|---|---|---|
| 6000CD vFL | **8S7T-18C815-AA** | Visteon | [S, W [6000CD Varianten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_6000cd:varianten)] |
| **6000CD FL** (FL brought MP3 and antenna diversity) | **BS7T-18C815-AD** | Visteon | [S, same page] |
| Other 6000CD listings | 7S7T-18C815-AA/BA (early), 8S7T-18C815-AC, BS7T-18C815-AH, -AC, -AF | | [S, snippet, eBay/synetiq listing titles; low weight] |
| Sony (CD/MP3; DAB, not DAB+; 6-CD; "Premium Sound" with internal amp, FL only, extra grey connector) | **BS7T-18C939-xx** (e.g. -DC, -FB "Sony DAB, Mondeo Mk4/Galaxy Mk3"), 8S7T-18C939-ME. FL units have two FAKRA inputs (black/white), vFL ISO | badged Sony (maker not stated; info screen shows "BL: AM2T-14C476-AA") | [S, W [Sony Varianten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_sony:varianten)]; [S, snippet, [globalparts](https://globalparts.co.uk/ecus-computer-modules/BS7T18C939FB/radio-cd-player-ford-mondeo-mk4-galaxy-mk3-sony-dab-radio-stereo-bs7t18c939fb)] |
| Sony Audiophile (PSS) | label "CD345 - MCA SONY AUDIOPHILE" | | [S, W [PSS Komponenten](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/komponenten)] |
| Nav | MCA / MCA2 / MCA-Plus | Bosch/Blaupunkt | [S, W, MH] |
| `18K931` | A breaker sells BS7T-18K931-AE as a Mondeo Mk4 radio "Control Panel" [S, low quality: generated listing text, [globalparts](https://globalparts.co.uk/ecus-computer-modules/BS7T-18K931-AE/ford-mondeo-mk4-radio-stereo-head-unit-cd-player-control-panel-bs7t-18k931-ae)]; Go4IT uses 8S7T-18K931-xx / 8M5T-18K931-xx for **FX nav units** [S, [MH t=45](https://microhacker.denkdose.de/viewtopic.php?t=45)]. So 18K931 is **not reliably** "faceplate only" [I] ([K18](../open-questions.md#conflicts-between-sources)) | | |

Continental is not named by any Mk4 source [U]. **Square vs oval front:** W says FX units came "square" or "oval", the **oval ones in the Mondeo Mk4** (square fits the S-Max); FX mainboards: Mondeo platform 8S7T/9S7T, Focus platform 8M5T/9M5T [S, W [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix)]. The same split probably applies to the 6000CD (oval = Mondeo) [I]. The old docs listed "6000CD (square or oval)" as options; for a Mondeo, oval is expected [I].

**Likely unit in this car [I, medium]:** a 6000CD, expected **BS7T-18C815-AD**, oval Mondeo front. Basis: the owner's earlier research of the car's sale-listing photos records a **6000 CD faceplate** with CD/AUX, RADIO, SOUND, MENU, a phone key, CLOCK, presets 1-6, a volume knob, and a red display [stated, from listing photos]. The display type (segmented vs dot-matrix) conflicts: [K11](../open-questions.md#conflicts-between-sources).

### How to identify the unit ([Q1](../open-questions.md#questions))

1. **Read the label** on the radio case: prefix 18C815 = 6000CD family, 18C939 = Sony family; FX/MCA labels differ [S, as above].
2. **Look at the front:** Sony units say "SONY", 6000CD units say "6000 CD", nav units have a large screen.
3. **Hold presets 1 and 6 for about 10 s.** On a Sony this shows an info sequence (BL part number, CD/MP3 firmware, date, SN) [S, W radio_informationen_auslesen (full URL not recorded)]. On the Galaxy 6000CD, "1+6" shows the serial [S, [GR](https://github.com/gorevyoneticisi/ford-6000cd-tms470-unlock-research) DOCUMENTATION].
4. Without removing the radio: a FORScan/UDS **read** of DIDs F18C/F190/F191 at 0x727/0x72F (GR did this on the bench). Reads only; ADMIN_RULES forbids writes.

Sony "12 speakers incl. dual-voice-coil sub" claims refer to the **Mk5** Mondeo, not the Mk4 [I]. On the Mk4 FL, PSS is "11 speakers (8 channel Audiophile)" [S, W].

## Factory amp (D2)

**The only factory amp on the FL is the "Premium Sound System" (PSS)**, which came only with the Sony "Audiophile Edition" radio (label "CD345 - MCA SONY AUDIOPHILE") or with MCA navigation [S, W [PSS Komponenten](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/komponenten)]. **No factory amp on 6000CD or standard-Sony cars** [S/I]: "normally the speakers connect through the interior harness directly to the radio" [S, W [audio Komponenten](https://mk4-wiki.denkdose.de/artikel/audio_navigation/komponenten)].

| PSS amp item | Detail [S, W [amplifier](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/amplifier), [pinout](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/amplifier_pinout)] |
|---|---|
| Part | Ford **BS7T-18B849-AA** (FINIS 1699512), Blaupunkt/Bosch **7 607 792 231**, 265 W |
| **Location** | **Behind the small wallet / OBD compartment under the light switch** (driver-side lower dash). **Not in the boot** |
| Connector | C2ME24 = TE MCP 38-pin 1-1534050-3 |
| Inputs | Speaker level from the radio's A1-A8 on pins 27-30 and 35-38 (0.35 mm²) |
| Bus | MM-CAN on pins 31/23. No remote-wire pin listed, so wake and control are by MM-CAN [I] |
| Power / ground | Pin 2 RD 2.5 mm² from rear-junction-box **FC9 20 A** via C23-CD-7; pin 1 BK-BU 2.5 mm² to the sill ground point |
| Other PSS parts | Centre speaker in the dash under the vent near the sun sensor; dual-voice-coil sub BS7T-19A067-AB in the spare-wheel well (connector C3ME74, Molex MX150 33472-4001, under the rear fuse box) |
| Sony Audiophile | Sub and centre amp inside the radio, fed through an extra grey 10-pin socket (sub 1/2 ±, FL/FR tweeter ±, GND, +12 V YE/RD) [S, W [Sony PSS pinout](https://mk4-wiki.denkdose.de/artikel/audio_navigation/sony_pss_pinout)] |

| Clue | Where |
|---|---|
| Amp box under the light switch / behind the OBD compartment | [Step 1A](../steps/01a-look-and-remove.md), task A4 |
| Rear junction box (boot) FC9 20 A (PSS amp), FC10 10 A "Sony audio system", FC5 7.5 A CD changer / rear entertainment [S, W [rear fuses FL](https://mk4-wiki.denkdose.de/artikel/sicherungen/fl), [PSS fuses](https://mk4-wiki.denkdose.de/artikel/premium_sound_system/sicherungen)]. FC9/FC10 in the boot are only the fuses, not the amp | Read the rear fuse box: is FC9 fitted? |
| Speaker pair resistance outside 3-6 Ω | [Step 1B](../steps/01b-resistance.md), task B2 |

**For this car [I, strong if the 6000CD is confirmed]:** no factory amp, no sub, no centre speaker; four channels straight from A1-A8 ([Speakers and sub](../hardware/speakers-and-sub.md#stock-layout)).

| Finding | Consequence |
|---|---|
| Factory amp present | Bypass it and run new amps to the speakers, or feed it (it takes speaker-level input and is woken over MM-CAN [I]: measure first) |
| No factory amp | A1-A8 go straight to new amp outputs (or new runs for active drivers) |

## Fuses

| Feed | Fuse | Rating | Path | Source |
|---|---|---|---|---|
| **Radio permanent +12 V (A15)** | **BCM (passenger junction box) F21 "Radio supply"** | **15 A** | BCM C1BP02-C pin 65 BN/RD 1.5 mm² "AUDIO 30 FEED" → splice SP558 → radio A15 **and** the S&C/BT module (C2MM01 pin 18). One fuse, shared | [S, W [BCM fuses FL](https://mk4-wiki.denkdose.de/artikel/bcm/sicherungen_fl), [BCM C3 FL](https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl), [S&C pinout](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)] |
| BJB (engine bay) F21 | — | 30 A | "VQM/non VQM: Cluster/Audio/AC/FLR", probably an upstream feed into the passenger junction box [I] | [S, W [engine fuses FL](https://mk4-wiki.denkdose.de/artikel/sicherungen/motorraum_fl)] |
| BJB F43 | — | 15 A | "Audio / BVC module / DAB module": feeds the **DAB module** directly (DAB pin 6), not the radio | [S, same page; [DAB pinout](https://mk4-wiki.denkdose.de/artikel/dab/dab_pinout)] |
| BJB F41 | — | 20 A | "Instrument panel" (ignition feed via relay R7) | [S] |
| RJB FC9 / FC10 / FC5 | — | 20 A / 10 A / 7.5 A | PSS amp / Sony audio / CD changer, RSE | [S] |

**Corrections to the old leads (Q16):** **F6** is the rain sensor (BCM) or a HEGO sensor (BJB), **not audio**; **F43** is real but feeds DAB/BVC in the engine bay; **F21 (BCM, 15 A)** is the radio fuse [S, W]. An "F72" lead from the owner's earlier research appears in no FL BCM, engine-bay or rear fuse list [S, absence]; probably another model or year [I]. The old fuseandrelay.com list (not year-specific) is superseded by these FL tables. Still to do: read the fuse actually fitted at BCM F21 ([step 0](../steps/00-desk-prep.md)).

Wiki conflict on the A15 path: the DAB page author assumed the radio was fed "directly from the battery via F43", but notes Ford diagrams show the feed going through a VQM to the BCM, and "I fear a relay in the BCM is involved" [S, W [DAB funktion](https://mk4-wiki.denkdose.de/artikel/dab/funktion)]. So whether A15 is truly unswitched Kl.30 or a BCM-controlled (battery-saver) feed is **[U]** ([K16](../open-questions.md#conflicts-between-sources), [Q33](../open-questions.md#questions)). The pin name "AUDIO 30 FEED" suggests Kl.30 [I].

## Antenna

[S, W [FAKRA usage](https://mk4-wiki.denkdose.de/artikel/audio_navigation/fakra_stecker), [FAKRA codes](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/fakra), [Antennendiversität](https://mk4-wiki.denkdose.de/artikel/antennendiversitaet/start), [Sony vFL/FL](https://mk4-wiki.denkdose.de/artikel/radio_sony/unterschiede_vfl_fl_geraete)]

- From the FL on, **window antennas** replace the roof mast; **on the estate they are in the rear side windows of the load space**. FL radios have **two FAKRA inputs (black and white)**; the vFL had one ISO socket and a passive antenna [S].
- **FAKRA A, black:** main radio antenna, driver-side window, **no phantom power** [S]. Its amplifier has a flat-blade power terminal fed by **GN-VT "SW ANTENNA AMPLIFIER PWR"** [S, W [DAB antenna isolator](https://mk4-wiki.denkdose.de/artikel/dab/dab_antennen_isolator)], which passes C23-AB pin 7 (GN-VT, 0.35 mm², "+12 V supply for the antenna amplifier in the rear", not marked PSS-only) [S, W [C23-AB](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl)]. "SW" matches the radio's **B2 "SW A+"**, so **B2 most likely powers this amplifier** [I, medium-strong] ([Quadlock pinout](quadlock-pinout.md#block-b-12-pins--xy-black) design rule).
- **FAKRA B, white:** passenger-side window antenna; its amplifier ("isolator") near the antenna is **phantom-powered by the radio through the coax** [S]. Phantom voltage and current: **unknown** (measure the white FAKRA centre pin to shield with the stock radio on).
- **FAKRA C, blue:** GPS (nav cars only). D bordeaux (aux-heater remote GSM), E green / K curry (video on nav): not relevant [S].
- **Amplifier location:** the isolator page says "driver side in the headliner near the tailgate", with an inline double coupling at the A-pillar; grey isolator = AM/FM, blue = DAB [S]. That page may describe the saloon/hatch. For the estate, [fordownersclub 87644](https://www.fordownersclub.com/forums/topic/87644-help-locating-aerial-amplifier-module/) says the modules are not in the tailgate trim [S]. Exact estate position: unknown. Part numbers 7CP1-18C847-xx family (EA = FM/AM, HA = FM/AM/DAB; estate rear-quarter-glass base -NA) [S, snippet].
- **Diversity:** the radio switches between the two FM inputs itself [S]; switched vs phase diversity unknown.
- **DAB:** not on a 6000CD. DAB came inside some Sony units (DAB, not DAB+, up to 2011) or, from **MY2012**, as a separate DAB+ module that works **only with MCA nav**, sits between the radio and the glovebox, outputs analogue audio to the radio's AUX and talks on MM-CAN [S, W [DAB funktion](https://mk4-wiki.denkdose.de/artikel/dab/funktion), [DAB Komponenten](https://mk4-wiki.denkdose.de/artikel/dab/komponenten), [DAB pinout](https://mk4-wiki.denkdose.de/artikel/dab/dab_pinout)].
- Gauge conflict: the isolator page says 1.0 mm², C23-AB says 0.35 mm² ([K17](../open-questions.md#conflicts-between-sources)). Measure B2 with the radio on/off and B2-to-amp continuity: [Q35](../open-questions.md#questions).

## Other modules on the bus

- **Factory Bluetooth/voice ("Sound & Connect", SRM) module:** a separate **MM-CAN** node (SRM 0x772) [S, W]. **Location: on a bracket above the glovebox, passenger side, directly in front of the passenger airbag** [S, W [SRM module](https://mk4-wiki.denkdose.de/artikel/sound_connect/sc_modul)]. **Safety: next to the airbag; the glovebox area also has the yellow "passenger airbag deactivation" connector** [S, W [Handschuhfach](https://mk4-wiki.denkdose.de/artikel/handschuhfach/komponenten)]. Inspect visually only; never probe there ([Safety](../safety.md#car-and-wiring)).
  - Connector C2MM01 (FL, TE ELO 54-pin): 3/4 mic in (BN/BU), 5/6 line out, **14/15 MM-CAN (BU-GY/VT-GY)**, **18 +12 V GY 0.75 mm² from BCM F21 (shared with the radio)**, 19/23/27 audio GND, 33 GND to G2D114, 37/38 line in [S, W [pinout_srm](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)]. On cars without the module the connector is present but taped up near the glovebox [S].
  - **USB exists only with Sound & Connect**; the socket wires to the SRM, not to the radio [S, W [S&C Komponenten](https://mk4-wiki.denkdose.de/artikel/sound_connect/komponenten)].
  - Generations: 8M5T-19G488 (basic, FL until 2012 on cars without S&C), AU7T-19C112 (S&C 01/2010-mid-2012), CS7T-14D212 (from mid-2012) [S, W [S&C varianten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:sound_connect:varianten)].
  - The car's phone key and wheel phone/voice keys suggest a BT module **may** be fitted [I]. Check ([Q13](../open-questions.md#questions)). Leave it in place.
- **Voice and phone keys:** on S&C-era cars these sat on the indicator stalk [S, W]. The FL wheel's lower-left voice/phone keys probably go SWM → LIN → BCM → CAN, not the B6 ladder [I, low-medium]. Confirm by metering B6-B8 while pressing them.
- **Reverse:** no wire at the radio; the BCM reads the reverse switch directly and reverse is sent on MS-CAN and forwarded to MM-CAN [S, W [BCM Funktion](https://mk4-wiki.denkdose.de/artikel/bcm/funktion), [RVC Funktion](https://mk4-wiki.denkdose.de/artikel/rueckfahrkamera/funktion)].
