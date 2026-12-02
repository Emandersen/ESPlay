# Design review, second sources and DAB+ interface

[Index](../../INDEX.md) · [Prototype PCBs](../prototype-pcbs.md) · [DAB+ board](../dab-board.md)

The netlist review results, the second-source list for all three boards, the DAB+ header design notes, and the open items as they stood after the research pass (most of them have since been closed by decision, see [Prototype PCBs](../prototype-pcbs.md#still-to-do)).

## Netlist review


Every IC pin in the three generated netlists was checked again against the pin table of its datasheet (files in), and every board-to-board cable was checked end to end.

#### Checked and correct [S]
- **MB2:** LM74700-Q1 (DBV: VCAP 1, GND 2, EN 3, CATHODE 4, GATE 5, ANODE 6). LM5069 (SENSE 1, VIN 2, UVLO 3, OVLO 4, GND 5, TIMER 6, PWR 7, PGD 8, OUT 9, GATE 10); divider gives UVLO 8.96 / OVLO 27.3 V. TPS7A1601 (OUT 1, FB 2, PG 3, GND 4, EN 5, NC 6, DELAY 7, IN 8). LM5122 master/slave exactly as Table 1 and section 8.2: OPT to GND on both, master SYNCOUT to slave SYNCIN/RT, slave FB to VCC, COMP/UVLO/SS/RES common, RT 36.5 kΩ sets 250 kHz per phase. LM2576 TO-220-5 (VIN, OUT, GND, FB, ON/OFF), 5.31 V. BTS4140N switches on when IN is grounded (AMP_REMOTE, a few mA, fine).
- **MB1:** TAS5830 software-mode pins 1–32 match Table 4-1; PCM5122 I²C mode (MODE1 low, MODE2 high, ADR1/ADR2 low = 0x4C, VCOM to GND in the default VREF mode, SCK grounded for the BCK PLL); TLV76133 DCY (GND 1, OUT 2 + tab, IN 3); SN74LVC125A gates 1–4. ESP32 socket pins mapped to the 38-pin DevKitC header.
- **Faceplate:** TCAN1043H (pin 11 is a true NC), TPS1H000 (IN 1, DIAG_EN 2, FAULT 3, CL 4, DELAY 5, GND 6, OUT 7, VS 8), ESP32 pins on the 30-pin DOIT header.
- **Cables:** MB2 J3 ↔ MB1 J3 (5 V, GND, 12 V aux, GND, VSET_PWM, BOOST_EN, PGOOD, REMOTE_EN), MB2 J4 ↔ FP J2 (5 V, GND, 12 V aux, GND, V12_AON, 3V3_AON, ENABLE), MB1 J4 ↔ FP J3 (UART crossed correctly: MB1 TX on pin 1 → FP RX GPIO13; FP TX GPIO14 on pin 2 → MB1 RX GPIO18).
- TAS5830 45° phase staggering can be synchronised from the I²S clock at start-up (datasheet 6.4.3.3.1), so it needs no extra GPIO.

#### Errors found and fixed
1. **MB2 OVP latch fired at every power-up [I, bug].** Q10's collector (`OVC`) went to `BUV` through R41 = 220 Ω, so it sat at about 1.6 V instead of near 12 V. Q12's base (R51 to `OVC`) was then pulled about 10 V below its emitter, Q12 turned on, drove Q10's base and latched the boost off immediately. **Fix:** R41 removed; D12 = BAS70 from `BUV` (anode) to `OVC` (cathode), and R54 = 10 kΩ pull-up from `OVC` to `12V_BIN`. Not tripped: `OVC` ≈ 12 V, Q12 base = emitter, off, D12 blocks. Tripped: `OVC` ≈ 0.1 V, `BUV` pulled to ≈ 0.4 V (below the 1.2 V UVLO threshold), Q12 latches.
2. **MB1 wired-OR fault line [I, risk].** Four TAS5830 GPIO0 pins were tied directly together. The datasheet says the pin can be open drain or push-pull but the extracted register map does not show where that is set. **Fix:** 2 × BAT54A (common anode on `AMP_FAULT`, one cathode per amplifier GPIO0), so a push-pull high cannot fight another amplifier's low. Line low ≈ 0.3–0.4 V, well under the ESP32's 0.8 V input-low limit.
3. **Faceplate backlight switch too small (it was to be sized generously).** BTS4140N is rated 0.2 A nominal, 1 Ω. **Now TPS1H100-Q1 version A** [S, TI SLVSCM2D]: 3.5–40 V operating (48 V for < 400 ms), < 0.5 µA standby, 3.3 V logic input, current limit = 1.233 V × 2000 / RCL; RCL = 1.62 kΩ gives **1.52 A** (±20 %). Pins: GND 2, IN 3, OUT 5–7, VS 8–10, DIAG_EN 12 (to GND), CL 13, ST 14 (open), NC 1/4/11, pad to GND. Driven straight from GPIO2 through 100 Ω with the 10 kΩ pull-down kept (strap low). Q4 removed.
4. **MB2 12 V aux fuse F2** (feeds the Faceplate: B2 0.3 A + backlight up to 1.5 A): MF-R065 → **MF-R200** (2 A hold).
5. **Fan full power-off (requested so the fan can be silenced completely).** MB1 now switches the fan's 12 V with Q2 = SI2309CDS (−60 V P-MOSFET; 12 V aux can briefly see far more than a 30 V part allows) driven by Q3 = 2N7002 from **GPIO5**; R60 10 k gate–source and R61 10 k in series set |VGS| to half the rail (6 V at 12 V, 13.7 V at 27.3 V, inside ±20 V). R63 100 k keeps it off without the ESP32. GPIO5 was the spare link line to the Faceplate, which had nothing connected on the Faceplate side, so no function is lost.
6. **3V3_AON is unused on the Faceplate** (the TCAN1043H runs from V12_AON). U5 TPS7A1601 and its parts are now DNP on MB2; the footprint stays for later.

#### Netlists after the review (structural check clean)
- MB1: 190 parts, 143 nets (222 parts and 159 nets after the speaker-output interference footprints were added on 2026-12-02)
- MB2: 163 parts, 86 nets
- Faceplate: 78 parts, 55 nets (79 after the CAN common-mode choke footprint L1 was added on 2026-12-02)

#### Docs updated after the review (approved and applied on 2026-12-02)
- `firmware/pin-plan.md`: ESP32 #1 GPIO5 becomes fan power enable (was "spare link line").
- `hardware/baseboard-pcb.md` / `hardware/power.md`: backlight switch TPS1H100-Q1 (1.5 A limit) instead of BTS4140N; fan power switch; MF-R200 on the 12 V aux feed.

#### Third pass (ratings, values, optional parts)
7. **Faceplate U2 TPS1H000 DELAY pin over-voltage [S, bug].** R39 = 100 kΩ pulled DELAY to `12V_AUX_FP`; the pin's absolute maximum is **7 V** (datasheet 6.1). Auto-retry mode only needs an "external pullup" (Table 6-1). **Fix:** R39 now pulls to `3V3_ESP`.
8. **Faceplate R40 (68 kΩ, battery-sense alternative)** sat in the BOM without DNP while sharing `IGN_ADC` with the ignition divider R34; fitted together they would mix battery and ignition voltage. **Now marked DNP**; fit R40 only with R34 removed.
9. **SI2309CDS confirmed** [S, Vishay datasheet 68980/65179, DigiKey SI2309CDS-T1-GE3]: −60 V, ±20 V gate, 0.345 Ω at −10 V / 0.450 Ω at −4.5 V, −1.6 A, SOT-23 pin 1 G, 2 S, 3 D, matching the MB1 netlist.

Checked without change: ENABLE release path (D6 + R46 cannot turn Q3 back on, because V_RP ≥ 12V_PROT keeps Q3's VBE near 0.3 V); LM5122 exposed pad on GND; PGOOD pull-up on MB1; 5 V PTC budgets (MB1 ≈ 0.6 A incl. DAB+ board vs 1.1 A hold); CAN split termination DNP (car bus is already terminated); TCAN EN/nSTB pull-downs keep the transceiver in standby without the ESP32.
Low-priority notes: TAS5830 GPIO1/GPIO2 (pins 10/11) are left floating as inputs; add 10 kΩ pull-downs during layout if spare space. Specify ≥ 10 V for the TAS5830 AVDD/GVDD 1 µF capacitors.

## Second sources


[S] = alternative's key spec read (datasheet or distributor), [U] = name only, check before use.

| Board | Primary | Second source | Same footprint? | Label |
|---|---|---|---|---|
| MB2 | IPD048N06L3 G (boost FETs) | Diodes DMTH6005LK3Q (60 V, 4.5 mΩ, 47 nC, JLC C211367) | yes, DPAK | [S docs] |
| MB2 | CSD19536KTT (hot-swap, reverse) | TI CSD19535KTT (100 V, D2PAK, JLC C2869105) — lower SOA, check | yes | [U] |
| MB2 | PSPMAA1770-220M-CGP (22 µH, 23 A sat) | TAI-TECH TMPA1265SP-220MN-D (10 A sat) — needs own land pattern; FANGCHENG FC-SE2918-220M | no | [S]/[U] |
| MB2 | LM2576HVT-ADJ (TI) | HTC LM2576HVT-ADJ (LCSC C126041) | yes, TO-220-5 | [S listing], [U] specs |
| MB2 | SMBJ33A / SMBJ33CA (Vishay) | Littelfuse SMBJ33A/CA (same JEDEC series) | yes | [U] |
| MB2 | SM8S33AHM3 | Littelfuse SLD8S33A (DO-218) | check | [U] |
| MB2 | KOHERelec MDA1050-1R0M (1 µH, 25 A) | cjiang FXC1265-1R0M (25 A, 49 A sat, 13.5 × 14.5 mm, LCSC C208109) | no | [S summary] |
| MB2 | TAI-TECH TMPC1206HP-151MG-D (150 µH) | Bourns 2100LL-151-H-RC (through-hole toroid) | no | [U] |
| MB2 | YAGEO PE2512 7 mΩ | Milliohm HoJLR2512-2W-7mR (C2904232) | yes | [S summary] |
| MB2 | BTS4140N (AMP_REMOTE) | TPS1H000-Q1 (with RCL ≈ 0.68 kΩ → 0.7 A) | no | [S] |
| FP | TPS1H100AQPWPRQ1 (backlight) | TPS1H100BQPWPRQ1 (version B: current-sense output on pin 14 instead of the status output; leave pin 14 open) | yes | [S, TI SLVSCM2D pin table] |
| MB1 | SI2309CDS (fan switch) | any SOT-23 P-MOSFET with VDS ≤ −60 V, VGS ≥ ±20 V and RDS(on) under about 1 Ω at −4.5 V, same G-S-D pinout | yes, check pinout | [I] |
| MB1 | BAT54A (fault diodes) | any common-anode dual Schottky in SOT-23 with the same pinout (pin 3 common anode) | yes, check pinout | [I] |
| MB2 | BAS70 (OVP diode D12) | BAT54 or any small Schottky in SOT-23 with anode on pin 1 and cathode on pin 3 | yes, check pinout | [I] |
| MB1 | TMPC1265HP-100MG-D (10 µH) | Würth 7447709100 (TI EVM part, 7.1 A, 12.94 mΩ); Shun Xiang Nuo SMMS1060-100M | no | [S EVM BOM] |
| MB1 | TLV76133DCYR | AMS1117-3.3 (SOT-223, needs 22 µF tantalum; pin order differs: 1 GND/ADJ, 2 OUT, 3 IN — same as TLV761) | yes | [S docs AMS1117 limits], [U] pinout |
| MB1 | 2200 µF 50 V SamYoung NXA | Lelon RXW222M1HBK-1836, NCC EKMG500ELL222MLP1S | yes, 18 mm | [S docs] |
| MB1 | KANGNEX 3.81 mm block | HCTL HC15EDGK-3.81-4P (C22365257), Dinkle EC381V | yes | [U] |
| FP | TCAN1043HDRQ1 | TCAN1043HGDRQ1 (CAN FD variant, same pins); NXP TJA1043 (VBAT 40 V — needs V12_AON clamp) | yes | [S docs] |
| FP | ESD2CAN24-Q1 | Nexperia PESD2CAN | check pinout | [U] |
| all | onsemi 2N7002LT1G, MMBT5401LT1G, MMBT3904LT1G, BZX84B12LT1G | Nexperia / Diodes equivalents of the same part numbers | yes | [U] |

## DAB+ interface notes


DAB+ replaces the FM/AM radio, and the receiver goes on its **own small shielded board**, connected to Main board 1 by a header. Only the header and its routing are designed now; the DAB+ board itself is a later task.

#### What a DAB+ receiver needs [S]
- Typical chip: **Skyworks (Silicon Labs) Si4684-A10** — DAB/DAB+ Band III 168–240 MHz and FM 76–108 MHz; **SPI and I²C control**; **I²S digital audio out** (concurrent with an internal 97 dB DAC); VA 1.71–2.0 V (1.8 V typ) [S, Si4684 product summary / data short: https://www.skyworksinc.com/-/media/SkyWorks/SL/documents/public/product-summaries/Si4684-A10_PS.pdf]. Loads its DAB firmware from a host or SPI flash at start-up [S, DigiRadio v2 / PE5PVB projects via cnx-software 2026-04-09].
- Existing open designs pair the Si4684 with its **own ESP32** that runs the firmware, the SPI control and sends audio over I²S [S, cnx-software article on DigiRadio v2; Elektor "Radio DAB+"].
- LCSC carries the Si4684-A10-GM (C1526088) [S].

#### Why the DAB+ board gets its own small MCU [I]
Both main ESP32s are out of free GPIOs for a full SPI + reset + interrupt interface (at the time ESP32 #2 used all its pins and ESP32 #1 had only GPIO4, 16 and 17 left; 16 and 17 are now reserved for a WROVER-E). With a small MCU on the DAB+ board (e.g. ESP32-C3 or the Si4684's own host MCU) the header needs only audio, a control link and power (first planned as a UART, then moved to the shared I²C bus, see below). It also keeps the 1.8 V RF supply, the 19.2 MHz crystal and the firmware flash on the shielded board.

#### Audio path [I]
- ESP32 #1 is already the **I²S0 master** (BCLK GPIO26, LRCLK GPIO25) for the four TAS5830 and the PCM5122. The ESP32 I²S peripheral runs **TX and RX full-duplex on the same clocks**, so the DAB+ board is an **I²S slave** to the existing BCLK/LRCLK and returns its stereo data on one pin: **GPIO4 (I²S0 DIN)**. No mux, no clash with the microphone on I2S1.
- Firmware mixes or switches DAB+ PCM into the TX stream (same rate: run the bus at 48 kHz while DAB+ is the source; DAB+ audio is 48 kHz natively [U]).

#### Header J13 on Main board 1 — 2×5 2.54 mm shrouded box header (IDC ribbon, ≤ 150 mm)
| Pin | Signal | ESP32 #1 / MB1 net | Note |
|---|---|---|---|
| 1 | `5V_DIG` | 5V_DIG via F6 (PTC 0.5 A, 1206) | the DAB+ board makes its own 3.3 V / 1.8 V |
| 2 | GND | | |
| 3 | `DAB_BCLK` | I²S_BCLK bus via R54 = 100 Ω | series R isolates the ribbon stub from the amplifier bus |
| 4 | GND | | |
| 5 | `DAB_LRCLK` | I²S_LRCK bus via R55 = 100 Ω | |
| 6 | GND | | |
| 7 | `DAB_SD` (audio from DAB+) | GPIO4 via R56 = 100 Ω; R57 = 100 kΩ pull-down | GPIO4 input; not a boot strap on the ESP32 [S pin-plan list] |
| 8 | `DAB_SDA` | I²C SDA bus (GPIO21) via R58 = 100 Ω | DAB+ MCU is an I²C slave at **0x30** (no clash with TAS5830 0x60–0x63, PCM5122 0x4C) |
| 9 | `DAB_SCL` | I²C SCL bus (GPIO22) via R59 = 100 Ω | pull-ups stay the 2.2 kΩ on MB1; ribbon adds ≈ 15 pF [I] |
| 10 | GND | | |
Every signal sits next to a ground in the ribbon (pins 2/4/6/10) — the IDC ribbon then behaves like a set of shielded lines [I].
**Revised the same day:** GPIO16/17 stay reserved for a possible WROVER-E (PSRAM uses them internally), so the DAB+ control moved from a UART on GPIO16/17 to the existing I²C bus. Only GPIO4 is newly used.

#### Layout rules for the DAB+ board and its header [I]
1. **Distance:** mount the DAB+ board ≥ 100 mm from Main board 2's boost (the strongest VHF source) and away from the amplifier heatsink; ideally in the front corner of the case away from the rear speaker wiring.
2. **Shield can** over the whole RF section (tuner chip, crystal, front end), soldered to a continuous ground ring with via stitching every ≤ 3 mm.
3. **Antenna:** SMA (or Fakra if a car DAB+ antenna is used) at the board edge, straight 50 Ω microstrip/coplanar trace to the tuner input, no vias, ≤ 20 mm. Route the antenna coax out of the case along the case wall, away from speaker and power cables.
4. **Ground:** solid ground plane on L2 (4-layer) or bottom (2-layer); the board grounds only through the header GND pins + one chassis screw near the antenna jack — no second ground path through speaker or power wiring.
5. **Power:** 5 V in through a ferrite bead + 10 µF, then local LDOs (3.3 V, 1.8 V) with RF-grade decoupling at each supply pin; no switching regulator on the DAB+ board.
6. **Digital lines:** 33–100 Ω series resistors at the drivers on both boards; I²S and I²C away from the RF section; clock and crystal inside the shield.
7. **On Main board 1:** J13 at the board edge nearest the planned DAB+ location, its traces over solid ground, ≥ 20 mm away from the TAS5830 output inductors and speaker blocks.
8. **Main board 2 boost side:** fit the gate resistors (2.2–4.7 Ω) and snubbers if DAB+ reception drops when the boost runs (test with the boost on/off — `BOOST_EN`).

## Open items after the research pass, with their final status

Every item was checked against datasheets, distributor pages and TI reference designs where possible; the left column is the item as it stood after the research pass, the right column how it ended on 2026-12-01 and 2026-12-02.

### Items that needed a measurement or a decision

| Board | Item after the research pass | Final status |
|---|---|---|
| Main board 1, Faceplate | Dev-board header pin order, row spacing, length, USB position (the docs then said GPIO4 was not broken out) | **Measured:** micro-USB board 38-pin DevKitC, 25.40 mm rows; ZAVE board 30-pin DOIT, 22.86 mm rows; GPIO4 broken out on both ([Cables and harnesses](cables-and-harnesses.md#esp32-dev-board-header-pinouts)) |
| Faceplate | Faceplate J1 header pitch and the stock ribbon's main-board connector | **Still to confirm** when the footprint is placed during layout |
| All boards | Inner case depth; space behind the faceplate | **Closed:** depth taken as about 142 mm (outside 145 mm minus 2–3 mm); the Faceplate board sits on top of the DIN cage |
| Main board 1 | Stock Quadlock housing width | **Closed:** not needed, because the Quadlock is harvested into a pigtail adapter; only the cable exit hole in the rear plate matters |
| Main board 1 | Inside-case air temperature in summer (heatsink sized for 70 °C) | **Closed by design:** heatsink and fan are deliberately oversized on both the prototype and the product board |
| Main board 2, Faceplate | Hum from the ground loop through A11/A12/A13 and the XT60 negative | **Deferred:** nothing can be done before the boards exist; listen and scope once installed |
| Faceplate | `B2` with DAB+ replacing the radio | **Kept:** U2 (0.30 A) stays to power the car's antenna amplifier or an active DAB+ antenna; leave it unfitted if neither is used ([DAB+ board](../dab-board.md#antenna)) |
| Faceplate | J1-5 backlight current | **Closed by design:** the backlight switch is a TPS1H100-Q1 limited at 1.52 A, so the actual current no longer matters |
| Main board 2 | Parked current: replace the LM74700-Q1 by the LM74800-Q1 with back-to-back MOSFETs (≈ 0.02 mA instead of ≈ 0.55 mA for this board) | **Decided:** keep the LM74700-Q1 now; the LM74800-Q1 is noted for the next iteration (see the LM7480-Q1 notes on the [Power board notes](power-board-notes.md) page) |
| Main board 2 | TVS position: keep the settled TVS after the LM5069 and add one upstream (D3) | **Approved and in the docs** ([Power](../power.md#prototype-board-values-2026-12-01)) |
| Main board 1 | PCM5122 address 0x4C instead of the impossible 0x4A | **Approved and in the docs** |
| Main board 1 | One heatsink: a single Fischer 100 × 66 × 40 mm extrusion (two ATS-TI10P-519 would also work) | **Chosen:** the single Fischer extrusion (see the passives and connectors notes on the [Amplifier board notes](amplifier-board-notes.md) page) |
| Main board 1 | The NF-A6x15 PWM fan keeps a minimum speed at 0 % PWM; add a P-MOSFET switch for a silent stop | **Done:** the fan's 12 V is switched fully off by an SI2309CDS from GPIO5 |

### Items that need a bench test of the built boards

| Board | Item | Test |
|---|---|---|
| Main board 2 | LM5069 power limit: design equation (minus sign, confirmed on the rendered datasheet page) against the section 7.5 spec points | scope the inrush at plug-in |
| Main board 2 | Boost loop with 1 mF (Main board 2 alone) and ≈ 10 mF (with Main board 1); compensation resistor R24 is socketed for tuning | 1 ↔ 4 A load steps |
| Main board 2 | Overvoltage trip 28.7–30.4 V and the latch | lab supply on `VAMP`, boost off |
| Main board 2 | Switching frequency 250 kHz per phase, 180° apart (RT 36.5 kΩ as on TI's EVM) | scope SW1 and SW2 |
| Main board 2 | Parked current of the whole system (≈ 0.55–0.75 mA expected, mostly the LM5069) | µA meter in the battery lead |
| Main board 2 | 5 V at the dev-board pins (4.6–4.9 V predicted) | multimeter |
| Main board 1 | Interference in the car with spread spectrum and phase staggering on | car radio or DAB+ on |
| Faceplate | Ignition wake through the WAKE pin (if R8 is fitted) | ignition on and off |

### Purchasing notes

TCAN1043HDRQ1 from the TI store (not at LCSC); TAS5830 from DigiKey; LM5069 from DigiKey or Mouser (out of stock at LCSC, and three times the price there); TPS1H000-Q1 at LCSC `C2653764`; the HTC LM2576HVT-ADJ at LCSC is acceptable. Mechanical parts may come from AliExpress, electrical parts only from the distributors ([Where to buy](../prototype-pcbs.md#where-to-buy)).
