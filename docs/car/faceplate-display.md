# Faceplate and display

[Index](../INDEX.md) · Teardown and measurement in [step 2](../steps/02-bench-faceplate.md); results go in the [Faceplate log](../logs/faceplate-log.md) · See also: [Level shifters](../hardware/level-shifters.md) · [Pin plan](../firmware/pin-plan.md) · [Radio variants and amp](radio-variants-and-amp.md)

The plan keeps only the **button PCB / faceplate** of the stock radio; everything else in the radio is removed ([F18](../decisions.md#made)). **The original red display is hijacked** ([F20](../decisions.md#made), owner 2026-11-25): the ESP32 drives the stock display, there is no TFT or other replacement display (that idea is superseded), and its protocol is decoded in [step 2](../steps/02-bench-faceplate.md) from captures of the live link.

## What is known

| Item | Status |
|---|---|
| Public teardown, schematic, flex pinout, display driver, button wiring or protocol for **any** Mk4-era Ford faceplate (6000CD, Sony, FX) | **None found** [S, absence: W, MH, GitHub, talkford, fordownersclub, elektrotanya, general web]. W's 6000CD "Komponenten" page is empty. MH: the FX/NX mainboard ↔ screen-board link is still undecoded [S, [MH t=127](https://microhacker.denkdose.de/viewtopic.php?t=127&start=20)] |
| Visteon doesn't release schematics; faulty units go through dealers | [S] forum claim |
| 6000CD / 5000C boards look alike but aren't interchangeable | [S] forum claim |
| Faceplate construction | A **separate PCB on a flat ribbon**: [S] for the Sony (W), [S, weak] for the 6000CD (owners: button faults are "broken tracks on the front plate, the ribbon connector to the motherboard", talkford 10658, snippet only) |
| Keys | "Micro contacts" behind the buttons and **green LEDs behind each key** (one per key, two behind AM/FM) [S, [fordownersclub 37190](https://www.fordownersclub.com/forums/topic/37190-amfm-button-does-not-work-on-my-mondeo-6000cd-stereo/) (Mondeo 6000CD, 2012)]. Swapping the front panel cured dead keys, which suggests the key contacts are on the front PCB, not that scanning is local [I] |
| Owner: the display **looks segmented**; the main chip is old and its markings are unreadable | [stated]. The sale-listing photos (owner's earlier research) describe a "dot-matrix red display": conflict [K11](../open-questions.md#conflicts-between-sources) |
| Display colour / type | Red (listing photos). LCD vs VFD unknown; a red, backlit, transmissive LCD is typical of Visteon units of that era [U]. An older Ford 6000 (Focus Mk1, 2004) has an LCD whose "ink spread" after impact [S, [fordownersclub 71262](https://www.fordownersclub.com/forums/topic/71262-radio-display-broke/)], a different generation, so only weak support for LCD [I] |
| Schematic | elektrotanya "ford_6000cd_sch.rar": 319.5 KB RAR, no preview, generation not stated; not downloaded. The name "FORD 6000CD" is shared with the Mk3 Mondeo / Focus Mk1 generation, so relevance is unknown [S, [elektrotanya](https://elektrotanya.com/ford_6000cd_sch.rar/download.html)] |

Sources: [Car wiring and radio](../reference/sources.md#car-wiring-and-radio), [Mondeo Mk4 community sources](../reference/sources.md#mondeo-mk4-community-sources-key-w-and-others).

## Radio internals (leads from a related unit)

The only public internal photos of an EUCD 6000CD are **GR's bench teardown of a Galaxy Mk3 2012 6000CD** (label 6M2T-18C815-AG, HW 6M2T-14C230-AF, "VISTEON PWB 14041 / VP656F-14A608-CF", serial dated 11.01.2007) [S, [GR](https://github.com/gorevyoneticisi/ford-6000cd-tms470-unlock-research) DOCUMENTATION.md]. Same platform but an **older generation** than the Mondeo FL BS7T unit: treat every detail as a lead [I].

| Item | Finding | Label |
|---|---|---|
| Main MCU | **TI TMS470R1VF689** (marking TMS470AVF689APZA): ARM7TDMI, 100-pin LQFP, 384 KB flash, 24 MHz; **24C16 EEPROM** (IC702) next to it; CAN on pins 37/38 and 58 | [S, GR, citing TI SPNS001I] |
| MCU logic level | **3.3 V**: the live SCI2TX idles at 3.17-3.19 V | [S, GR measurement] |
| Inter-module UART | 57 600 baud binary frames, ~169 bytes, containing "APK", incrementing counter; two more active serial pins also binary. GR guessed it links CD mech / display / amp | [S] exists; [I] purpose |
| Front-link connector (candidate) | A white straight board-edge FFC/FPC-style receptacle with **about 26 contacts** at the upper left of the main board; pitch unknown (probably 1.0 or 1.25 mm by scale) | [I, counted from GR's photo `images/radio-boards-overview.jpg`; pitch weak] |
| Power amp | Multi-leg IC on a heatsink at the left edge, marking partly legible ("HSE06511" or similar), not a readable TDA number. W: Ford radios use a power-amp chip with built-in diagnostics that shuts down a pair on open/short [S, W [diagnose](https://mk4-wiki.denkdose.de/artikel/audio_navigation/diagnose_radio_kein_ton)]. Fits an ST TDA75xx / NXP TDF85xx-class I2C-diagnostic amp [I] | [U] part number |
| Other ribbon | A grey/red flat ribbon leaves at the right edge; destination (CD mech or front) not visible | [U] |
| Second board | "VISTEON PWB14099 / VP5SF-14A608-FC" [I, partly legible], on a single row of ~25 through-hole pins **directly above the black Quadlock receptacle**, with a D2PAK part ("420 28A"). Looks like the **rear connector / power-input board**, not a display/amp board | [I, from the photo] |
| Main MCU on related radios | TMS470 family or NEC 70F3357 with a 24C16 EEPROM [S]. The NEC V850 is in **Bosch nav units** (Go4IT mentions a "V850 radio-processor" in FX/NX, [MH t=45](https://microhacker.denkdose.de/viewtopic.php?t=45)); the 6000CD seen is a TMS470 [S] | |
| Sony front removal (Mondeo Mk4) | Remove the radio; front panel: 2 × Torx T8 top + 2 × T8 bottom, unclip, unplug the flat-ribbon connector; the front PCB is held by 12 × Torx T6; knob ring and 5-key insert clip on [S, W [Sony front](https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_sony:mittleren_drehregler_austauschen)]. The 6000CD uses the same 4-key removal [S, snippet] | |

Unknown, needs the teardown ([step 2](../steps/02-bench-faceplate.md)): the BS7T board revision and MCU; amp IC; the connector/ribbon to the front (length); whether the ~26-pin receptacle is the front link (**probably not**: this car's faceplate has a 14-pin connector, see below).

## This car's faceplate (unpowered teardown, 2026-11-25/26)

Full pin table and photos: [Faceplate log](../logs/faceplate-log.md).

| Item | Finding |
|---|---|
| Faceplate microcontroller | **IC1 = Freescale MC68HRC908JL3E** (28-pin SOIC, RC oscillator) [M, photo]. HC08 core, 4 KB flash, 23 I/O, 12-ch ADC, 7 keyboard-interrupt pins, LED sink drivers; **no UART/SPI/I2C hardware and no LCD driver**; 5 V or 3 V supply [S, [datasheet Rev. 4](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf), [NXP fact sheet](https://NXP.com/docs/en/fact-sheet/908JK1JK3JL3F.pdf)]. Only chip on the visible side [M, owner] |
| Connector | 14-pin SMD header, one row [M]. Pins 1, 2, 14 GND; pin 3 IC1 VDD; pins 4, 9, 10, 13 to IC1 (PTB4, PTA0/KBI0, PTB5, IRQ) through 1 kΩ / 150 Ω; pins 5-8, 11, 12 do **not** reach IC1 [M] |
| Key/LED side | IC1 most likely scans keys/encoder, drives LEDs and talks to the main board over a **software serial link** on pins 4/9/10/13 (IRQ + KBI suggest an interrupt/clock line) [I] |
| Back side (photos 2026-11-26) | Board label `IS3911AB02989` "Island Bezel Satin" (BC1) [M, photo]. **No chip other than IC1** on the back [M, photo]; transistors Q3/Q103/Q104/Q171 near J1; test points TP300-TP308 by IC1; large gold pads CL1 at the left edge. The centre spring contacts are the **dial** (rotary control); the other springs **hold the display** [stated by owner 2026-11-26] |
| Link to the main board | 14-wire grey ribbon, red wire = pin 1 = connector pin 1, **straight-through**: ribbon pins 1, 2, 14 read ~1 Ω to main-board ground; pin 3 reads ~4.2 kΩ to ground in both directions (a supply rail, not ground [I]) [M, owner 2026-11-26]. Pins 5-8, 11, 12 did **not** read low to the V850 legs or to parts near the main-board socket on the top side [M, owner] |
| Display | **Separate 6-pin module**, removable from the faceplate PCB [M, owner 2026-11-26]. Frame print `MAJ050T001A M11G28704 VP7S7F-ASY105A-AB`; white housing moulded `P9384 YH-BL06083 4` / `MAKROLON 2858` (clear polycarbonate, probably the backlight housing [I]) [M, photo]. No public data found for these numbers [U]. Connects at **6 pads by R181/R182** on the faceplate PCB; pad 1 = end nearest R181; **pad 2 = GND** (~1.1 Ω to J1 pin 1); **pad 4 = J1 pin 12** and **pad 5 = J1 pin 11**, each via ~150 Ω (R181/R182, marked 151); **pads 1 and 3 joined → IC1 pin 16 (PTD0/ADC11) via ~1 kΩ**; pad 6 not connected to anything probed (probably supply/backlight [I]; **no longer traced** — its feed comes from J1, so measuring J1 3/5-8 powered is enough, owner 2026-11-26); measured with the display removed; J1 pins 3 and 5-8 read no low resistance to any pad [M, 2026-11-26]. No chip or blob visible on the module [M, owner]. So the main board drives the display directly over **J1 pins 11/12, a likely 2-wire serial link** (clock + data) [I], and the faceplate MCU has one line to it (pads 1/3, probably enable/reset or a sense line [I]); J1 pins 5-8 go elsewhere (still unknown). Six wires suggest the **driver is inside the module** with a serial link (supply, GND, backlight, ~3 signals) [I]; no driver chip on the faceplate or main-board PCBs [M, photos]. Looks black when off; LCD/VFD type unknown. Photos: [back, 6 pins](../hardware/photos/display-module-back-6pin.jpg), [frame label](../hardware/photos/display-module-label-vp7s7f-asy105a-ab.jpg), [housing](../hardware/photos/display-module-housing-yh-bl06083.jpg) |

So the D3 fork is **settled (2026-11-28 [M] → [F24](../decisions.md#made))**: the display module contains its own I²C segment driver (`0x70`, NXP `PCF8576`-class, `~125 kHz` on `J1-11 SDA` / `J1-12 SCL`), `IC1` scans all 25 pushbuttons and drives the display/button backlight PWM over a `~2.4 kHz` 6-byte I²C bus (`J1-9 SDA`, `J1-10 SCL`, `J1-13 IRQ`), and the rotary volume knob is a direct mechanical quadrature encoder on `J1-6` / `J1-7` (`3.07 V` pull-up) with push switch on `J1-8` [I]. One ESP32 drives J1 directly.

## This car's main board (photos, 2026-11-26)

Board marked **Visteon VPAELF-14A608-AD / PWB17133**, edge marking "GTC18 V-0 1138-72-04" [M, photo]. Labels below are read from photos, not measured.

![Main board, top side, annotated](../hardware/photos/mainboard-top-annotated.jpg)

| Ref | Marking / what | Notes |
|---|---|---|
| IC701 | `D70F3357GJ(A)` `V850ES/SJ3` `1119KE404` — Renesas (NEC) µPD70F3357GJ(A), **main MCU** | 144-pin LQFP, supply 2.85–3.6 V (3.3 V part), 1× CAN [S, [Renesas](https://www.renesas.com/en/products/v850es-sg3/part-details/upd70f3357gj%28a%29-uen-a), [DigiKey](https://www.digikey.de/en/products/detail/renesas-electronics-corporation/UPD70F3357GJ-A-GAE-AX/21409712)]. No on-chip LCD driver found [I]. This unit is V850, not the TMS470 seen in the Galaxy teardown above |
| IC501 | `NXP 70184SC` `SV0347.1` `ZSD11441`, ~128–144-pin QFP beside the tuner cans | Not in any NXP listing (custom number?); probably the radio/audio DSP [I] |
| IC900 | `TC94A34FG` `1139 HAL` `009 JAPAN` `675972`, Toshiba logo, 64-pin QFP; **Y900 = 16.934 MHz** (`KDS`) beside it | Toshiba TC94A-series CD processor [I; part listed by Toshiba, no datasheet found; family = single-chip CD processors on 16.9344 MHz, [TC94A29FB](https://dtsheet.com/model/3549688)]. **Not a display driver** |
| J602 | White FPC/FFC socket at the board edge, beside IC900 | **CD mechanism** connector [stated by owner] |
| Faceplate ribbon | Grey ribbon, red stripe, white socket (J130x, bottom left) | **Faceplate link** [stated by owner]; **14 wires**, red = pin 1, straight-through to faceplate J1 [M, owner 2026-11-26] |
| Rear board | Vertical board on pins in front of the heatsink | Rear connector (Quadlock) / power-amp board [I]; amp IC not yet read |
| HSOP IC | Heatsink-tab HSOP near the rear board | Marking not read |
| J701, IC850 | Empty footprints | Not fitted |

Display driver: still **not found** on the main board top side [I]; next step is meter continuity from the faceplate-ribbon socket pins to the chips, and the board underside.

Photos: [overview](../hardware/photos/mainboard-top-overview.jpg), [IC501 + IC701](../hardware/photos/mainboard-ic501-nxp-ic701-v850.jpg), [IC701 close-up](../hardware/photos/mainboard-ic701-v850es-sj3-closeup.jpg), [IC900 / J602 / faceplate ribbon](../hardware/photos/mainboard-ic900-j602-faceplate-ribbon.jpg), [IC900 TC94A34FG + Y900 close-up](../hardware/photos/mainboard-ic900-tc94a34fg-y900-j602-closeup.jpg), [tuner cans + IC501](../hardware/photos/mainboard-tuner-cans-ic501.jpg).

## Annotated photos (2026-11-26)

Labels are drawn on the photos; meanings follow the tables above (measured [M] unless marked).

![Faceplate interface diagram](../hardware/photos/faceplate-j1-connection-diagram.svg)

| Image | Shows |
|---|---|
| ![](../hardware/photos/mainboard-top-annotated.jpg) | Main board top: IC701 V850, IC501 NXP, IC900 CD DSP, J602 (CD), grey faceplate ribbon, tuner cans, rear board/heatsink |
| ![](../hardware/photos/mainboard-ic900-closeup-annotated.jpg) | IC900 TC94A34FG, Y900 16.934 MHz, J602 → CD mechanism, IC701, J701 (empty) |
| ![](../hardware/photos/mainboard-underside-ribbon-annotated.jpg) | Main board underside: faceplate ribbon socket legs [I], 2×8 holes (unknown), IC1180; no large chips |
| ![](../hardware/photos/faceplate-back-j1-annotated.jpg) | Faceplate back: J1 (pin 1 = GND end, pin 14), Q103/Q171/Q104/Q3, dial contacts, display holder springs, CL1, IC1 |
| ![](../hardware/photos/faceplate-back-display-annotated.jpg) | Faceplate back: IC1, display connector (6 pads, pad 1 nearest R181), R181/R182 150 Ω, TP3xx test points |
| ![](../hardware/photos/display-module-annotated.jpg) | Display module VP7S7F-ASY105A-AB, 6 pins |

## Logic level: mixed 3.3 V and 5 V (measured 2026-11-27)

In-car powered multimeter check on the J1 tap wires (2026-11-27) [M] ([Faceplate log](../logs/faceplate-log.md#connector-pin-table)):
- **Power / illumination candidates (3 dimmer states — lights off / lights on + dim max / lights on + dim min):**
  - **J1-3 (Purple, IC1 pin 7):** **3.07 V / 3.07 V / 3.07 V** (steady ~3.1 V supply) [M].
  - **J1-5 (Grey):** **12.05 V / 11.49 V / 11.55 V** (~12 V rail; shifts slightly when headlights turn on) [M].
  - **J1-6 (Green):** **3.07 V / 3.07 V / 3.09 V** (steady ~3.1 V rail) [M].
  - **J1-7 (Red):** **3.06 V / 3.07 V / 3.07 V** (steady ~3.1 V rail) [M].
  - **J1-8 (Red-up):** tap wire detached at solder joint before the in-car measurement; not yet measured [U].
- **Signal lines (6 channels):**
  - **J1-11 (Blue, display pad 5)** and **J1-12 (Blue-up, display pad 4):** both idle at **4.9 V** and **fluctuate on the DMM whenever buttons or the rotary dial are operated** [M] — confirms J1-11/12 are the active 2-wire display serial bus and run at **5 V logic** (require 10 kΩ / 20 kΩ dividers for the ESP32 sampler).
  - **J1-4 (Brown, IC1 PTB4):** **4.3 V** [M]; **J1-9 (White, IC1 PTA0/KBI0):** **4.9 V** [M]; **J1-10 (Yellow, IC1 PTB5):** **4.9 V** [M] — **5 V-class logic** (require 10 kΩ / 20 kΩ dividers for the ESP32 sampler).
  - **J1-13 (Orange, IC1 IRQ):** **3.3 V** [M] — driven by the 3.3 V main-board V850 MCU (safe with a 10 kΩ series resistor only).

Because 5 of the 6 signal lines (`J1-4, 9, 10, 11, 12`) are 4.3–4.9 V, **button-PCB level shifting is needed** for 5 V lines when driving/reading J1 from the 3.3 V ESP32 ([Q21](../open-questions.md#questions), [Level shifters](../hardware/level-shifters.md#when-needed)), while tapping them with the ESP32 sampler uses passive **10 kΩ (series) / 20 kΩ (to GND)** dividers (never the TXS0108E, [Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link)).

Key reading and display protocols were **captured and 100% decoded in the car on 2026-11-28 [M]** (189 captures across all 27 controls and a dash dimmer sweep; full tables in the [Faceplate log](../logs/faceplate-log.md#signal-captures-2026-11-28-in-car-j1-session--189-captures-m)):
1. **Display Module Bus (`J1-11 SDA`, `J1-12 SCL`, `4.9 V`, `~125 kHz` I²C) [M]:**
   - Every display refresh is a **52-byte I²C write transaction (`469` clock pulses = `938` clock edges, `~3.75 ms`)** to **slave address `0x70` (`7-bit 0x38` Write — standard NXP `PCF8576C` / `PCA8576C` / `PCF85176` 40×4 universal LCD segment driver address [S])**.
   - **12-byte fixed command header:** `70 80 C8 80 00 80 E0 80 F8 80 F0 40` (`0xC8` = Mode Set 1:4 mux, 1/3 bias, display enabled; `0x00` = data pointer 0; `0xE0` = device select 0; `0xF8 / 0xF0` = bank/blink control; `0x40` = final command byte with continuation bit `0`, followed by 40 bytes of display RAM).
   - **40-byte segment bitmap payload:** drives the **11× 14-segment alphanumeric starburst character cells** on the left, the **4-digit 7-segment clock** on the right (payload bytes 15..19, with byte 17 bit `0x40` toggling once per second for the blinking colon `:`), and the status icons (resolves [K11](../open-questions.md#conflicts-between-sources): segmented red LCD, not dot-matrix).
2. **Faceplate `IC1` Button & Illumination Bus (`J1-9 SDA`, `J1-10 SCL` at `4.9 V`, `J1-13 IRQ` active-LOW at `3.3 V`, `~2.4 kHz` software I²C) [M]:**
   - Every transaction is **6 bytes (`[Addr, Cmd, D0, D1, D2, Chk]`, `55` clock pulses = `110` clock edges, `~22.5 ms`)** with an exact 8-bit sum checksum `Chk = (Cmd + D0 + D1 + D2) & 0xFF`.
   - **24 matrix pushbuttons (`80-40-<B0>-<B1>-<B2>-<Chk>`):** each button sets a single bit in the 24-bit bitmap `B0..B2` (`B0`: `0x80`=`KEY_2`, `0x40`=`KEY_1`, `0x20`=`CLOCK`, `0x10`=`CD/AUX`, `0x08`=`KEY_3`, `0x04`=`KEY_6`, `0x02`=`KEY_5`, `0x01`=`TA`; `B1`: `0x80`=`RADIO`, `0x40`=`KEY_4`, `0x20`=`KEY_9`, `0x10`=`KEY_STAR`, `0x08`=`RIGHT 3`, `0x04`=`SOUND`, `0x02`=`KEY_7`, `0x01`=`SEEK_NEXT`; `B2`: `0x80`=`SEEK_PREV`, `0x40`=`RIGHT 4`, `0x20`=`MENU`, `0x10`=`KEY_8`, `0x08`=`KEY_HASH`, `0x04`=`KEY_0`, `0x02`=`PHONE_END`, `0x01`=`PHONE_ANS`).
   - **Top `EJECT` button:** `80-43-00-00-00-43`; **Button release (all keys up):** `80-40-00-00-00-40`; **Periodic `IC1` heartbeat (~1 s):** `80-22-07-02-08-33`.
   - **Main board → `IC1` transactions (main board pulls `J1-13 IRQ` LOW ~300 µs before START, releases HIGH after STOP):**
     - **Key ACK:** `81-70-00-00-00-70` (sent ~36 ms after a button-down frame).
     - **Illumination & Power State (~1 s & on dimmer changes):** `81-50-<DispPWM>-<BtnPWM>-<State>-<Chk>` (`<DispPWM>` = `0x1E` daytime / `0x1D` lights on max / `0x05..0x0C` dimmer sweep; `<BtnPWM>` = `0x64` daytime / `0x62` lights on max / `0x12..0x2A` dimmer sweep; `<State>` = `0x1F` Radio ON, `0x13` Radio OFF/standby).
   - **`J1-4 (Brown, IC1 PTB4, 4.3 V)`:** stayed 100% steady HIGH (`0 edges` across all 38 Run C captures).
3. **Center Rotary Volume Knob (`J1-6 Green`, `J1-7 Red`, `J1-8 Red-up`) [M/I]:**
   - Bypasses `IC1` completely: **`J1-6 (Green)` = Quadrature Phase A** and **`J1-7 (Red)` = Quadrature Phase B** (`3.07 V` weak pull-ups on the main board; switch to GND for `12–24 ms` per detent when rotated) [M].
   - **`J1-8 (Red-up)` = Push Switch (`ON/OFF`)** [I] (pressing it caused the main board to send standby command `81-50-1E-64-13-E5`). Because `J1-6/7/8` are passive mechanical contacts to GND, the ESP32 reads them directly at `3.3 V` with `10 kΩ` pull-ups (no 5 V shifter needed).

## Backlight and illumination

On the Mondeo (from mid-2008) the radio gets its illumination **only from CAN**, not from Quadlock pin 14: **MM 0x287** = display brightness, **MM 0x289** = key brightness, 16-bit 0x0000..0x03FF, every 200 ms [S, W [brightness](https://mk4-wiki.denkdose.de/artikel/can-bus/kommunikationen/radio_satnav_brightness), [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix), [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)]. So **the ESP32 must dim the faceplate LEDs and display itself from those frames** (PWM on the LED rail) [I] ([CAN bus](can-bus.md#mondeo-mk4-id-leads); byte-position conflict [K12](../open-questions.md#conflicts-between-sources)).

Precedents: none found that reused a Ford faceplate with Arduino/ESP32 [S, absence]. Nearest: ronald0001 on MH replaced an FX with a Raspberry Pi and injected text into Convers+ (his "front/buttonpanel of my experimental fx is not working anymore") [S, MH t=127]. Go4IT built a CAN-to-PWM illumination converter on an Arduino (bus side only) [S, MH t=45].

## What a segmented display means

The display shows fixed characters and icons, not free graphics. Text is limited to what the segments can form (typically a row of 7-, 14- or 16-segment characters plus icons) [I]. (If the display turns out to be dot-matrix, [K11](../open-questions.md#conflicts-between-sources), free text is easier [I].)

Most such displays are driven by a **segment driver chip** that takes a serial command (SPI-like or I2C-like) and refreshes the glass by itself [U]. The key fork:

| If the driver chip is... | Then the faceplate connector has... | ESP32 job |
|---|---|---|
| **On the faceplate** | Few pins: supply, ground, backlight, a serial bus (about 8-15 pins total), button lines | Send short serial commands. Easy |
| **On the main board** (which we remove) | Many pins: one per segment and common (30+) | Drive every segment itself, or add a driver chip (e.g. HT1621/PCF8576/HT16K33 class for LCD [U]) on the baseboard |

| LCD vs VFD | |
|---|---|
| LCD (segments, needs backlight) | Low voltage, AC-drive waveform handled by the driver chip |
| VFD (glowing segments) | Needs a filament supply and a higher-voltage grid/anode supply; the faceplate may or may not generate these |

## To find out

The fields to fill (part number, variant, display type, driver chip, connector type/pitch, logic level, backlight, buttons, knobs, own MCU, encoder type, key scanning method, whether the link is the 57.6 kbaud UART or SPI-like) are in the [Faceplate log](../logs/faceplate-log.md#summary). Capture the link **with the radio powered, before gutting it**, on the bench, woken by a desk-bus replay of this car's captured frames ([step 2](../steps/02-bench-faceplate.md#powered-bench-session-before-gutting); the Galaxy 6000CD needs bus traffic at power-up to wake [S, GR]). Capture tool: an ESP32 as a sampler (ok-home/logic_analyzer), plus the ESP32's UART RX if the link is UART ([Q29](../open-questions.md#questions), answered 2026-11-25).

## Photos to take

Front and back of the faceplate board, every chip (close-up, angled light to read worn markings), the connector from both sides, the matching connector on the main board, and the flex/ribbon if any.

## Decision D3 → Settled as F24 (2026-11-28) [M]

| Observation | Action |
|---|---|
| **Confirmed [M, 2026-11-28]:** Display has its own internal `PCF8576`-class I²C segment driver (`0x70`, `~125 kHz` on `J1-11/12`); `IC1` scans all 25 buttons and drives backlight PWM over `~2.4 kHz` I²C (`J1-9/10/13`); rotary encoder is direct quadrature on `J1-6/7/8` (`3.3 V`-compatible) | **One classic ESP32 drives J1 directly** ([F24](../decisions.md#made)): I²C master for `J1-11/12`, 2.4 kHz I²C + GPIO IRQ for `J1-9/10/13`, and hardware `PCNT` + GPIO for `J1-6/7/8` |
| Raw segments (driver on main board) | Not applicable (ruled out [M]) |
| Tight timing that competes with Bluetooth for CPU | Not applicable (display refreshes itself; J1 traffic is event-driven + 1 Hz heartbeat) |

The four `4.9 V` open-drain I²C lines (`J1-9, 10, 11, 12`) go through the shifter table in [Level shifters](../hardware/level-shifters.md#button-pcb-which-shifter-decide-after-step-2) (or 3.3 V pull-ups if bench tests in Step 3 show `IC1` and the display module accept `3.3 V` `VIH`); `J1-13 (IRQ)` and `J1-6/7/8 (rotary dial)` are already `3.3 V` logic.

See [Decisions](../decisions.md#made) (`F24`).
