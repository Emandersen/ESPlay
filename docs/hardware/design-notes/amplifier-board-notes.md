# Main board 1 (amplifier board): design notes

[Index](../../INDEX.md) · [Prototype PCBs](../prototype-pcbs.md) · Summary page: [Amplifier board](../amplifier-board.md) · [Cables and harnesses](cables-and-harnesses.md) · [Design review](design-review.md)

These are the full engineering notes behind the summary page: requirements, every calculation, the net list, the complete parts list, the detailed layout notes, the decision log, the open points as they stood when the design was finished, and the research on each part with its sources. They were written while the design was done on 2026-12-01 and corrected to the reviewed netlists in [`pcb/netlists/`](../../../pcb/netlists/). Where this page and the summary page disagree, the summary page and the netlist are current. Evidence labels as in the rest of the docs: `[S]` sourced, `[I]` inferred, `[U]` unverified, `[M]` measured.

## Requirements


Status: draft, 2026-12-01. Settled inputs: `docs/hardware/audio-dsp.md`, `docs/hardware/baseboard-pcb.md`, `docs/hardware/power.md`, `docs/firmware/pin-plan.md`. My own choices are in the decision log.

#### What the board does
1. Carries ESP32 #1 on a plug-in 38-pin DevKitC-style dev board in female headers, rows 25.40 mm apart (USB port kept; the WROOM micro-USB board on the prototype, a WROVER-E with PSRAM on the product board) — Classic Bluetooth audio, I²S master, I²C master for the amplifiers.
2. Four TI TAS5830 stereo Class-D amplifiers (8 channels, BTL, 4 Ω), I²C 0x60–0x63, software mode, plain Class D (GPIO1 / Class-H output unused), on the 24–28 V rail from Main board 2.
3. One TI PCM5122 line-out DAC for the subwoofer, I²C **0x4C** (the docs said 0x4A until 2026-12-01, which this chip cannot be set to — see the PCM5122 notes), two RCA jacks.
4. A 5 V → 3.3 V regulator (TLV76133) for the TAS5830 DVDD and the PCM5122; the dev board's own regulator only feeds the ESP32.
5. 4 × 2200 µF 50 V bulk capacitors at the amplifier supply pins (18 mm diameter, 36 mm height footprints).
6. One grounded heatsink over the four pad-up TAS5830s, with a 12 V PWM fan exhausting through the rear plate.
7. Microphone header (INMP441 I²S module) on ESP32 #1 I2S1.
8. The control lines for Main board 2 (`VSET_PWM`, `BOOST_EN`, `REMOTE_EN`, `PGOOD`) and the UART link to ESP32 #2 on the Faceplate board.

#### Electrical requirements
| Item | Requirement | Source |
|---|---|---|
| VAMP input | 24–28 V (16.9 V min setting, ≈ battery when boost off), 4.15 A continuous at 26 V, 10 A peaks from bulk | MB2 design |
| PVDD limits | 4.5–30 V recommended; 35 V abs max; 30.5 V typ overvoltage mute | TAS5830 [S] |
| 5V_DIG input | 5.15–5.50 V, ≤ 0.8 A | MB2 design |
| 3V3_AMP | 3.3 V ± 1 %, ≈ 150 mA | TAS5830 24 mA × 4 + PCM5122 + pull-ups [S/I] |
| Speakers | 8 × 4 Ω BTL, 65 W at 26 V / 1 % THD+N, design target ≤ 50 W music peaks | docs audio-dsp.md [S] |
| Output current | 5.7 A peak per channel at 65 W / 4 Ω; OCP trip 7.5–8.5 A | TAS5830 [S]/[I] |
| Sub line out | 2.1 VRMS ground-centred, two RCA | PCM5122 [S] |
| Logic levels | 3.3 V everywhere; TAS5830 VIH ≥ 0.9 × DVDD | TAS5830 [S] |
| Heat at loud listening | ≈ 11 W in the amplifiers (≈ 2.75 W per chip) | docs baseboard-pcb.md [I] |

#### Connectors
| Ref | Connector | To | Signals |
|---|---|---|---|
| J1 (DEV) | 2 × 1×19 female headers, 2.54 mm pitch, rows 25.40 mm apart | ESP32 #1 dev board | 38-pin DevKitC order, measured 2026-12-01 [M]; see the dev-board pinout section in [Cables and harnesses](cables-and-harnesses.md) |
| J2 | Molex Mini-Fit Jr. 5566-04A 2×2 | Main board 2 J2 | `VAMP` ×2, `PGND` ×2 |
| J3 | Molex Micro-Fit 3.0 43045-0812 2×4 | Main board 2 J3 | `5V_DIG`, `12V_AUX`, `GND` ×2, `VSET_PWM`, `BOOST_EN`, `PGOOD`, `REMOTE_EN` (pin-for-pin with MB2 J3) |
| J4 | Molex Micro-Fit 3.0 43045-0612 2×3 | Faceplate board | `UART2_TX` (ESP32 #1 → #2), `UART2_RX`, `GND` ×2, two spare pins |
| J5–J8 | KANGNEX WJ15EDGRC-3.81-04P (4-pin, 3.81 mm, 8 A) | Speaker adapter harness | per TAS5830: A+, A−, B+, B− |
| J9, J10 | Same Sky RCJ-01x right-angle RCA | Subwoofer amplifier | `SUB_L`, `SUB_R` |
| J11 | 4-pin 2.54 mm PC-fan header | 60 mm 12 V PWM fan | GND, +12 V, TACH, PWM |
| J12 | 1×6 2.54 mm header | INMP441 module | 3V3_ESP, GND, SD, SCK, WS, L/R |

#### Mechanical
- Board outline = stock main board, **179.1 × 144 mm**, 1.6 mm, three mounting holes at the stock positions [M]: A (4.4, 7.3) from left/front, B (4.1, 118.4), C (173.6, 6.3). Holes 4.2 mm (oversized from the stock 3.84 mm because the readings are ±1 mm).
- Rear-right corner kept free of tall parts for the adapter harness at the stock Quadlock position (15.1 mm from the right rear edge, 44.2 mm tall, 9 mm protrusion) [M].
- Case 100 mm high inside [M]; case depth ≈ board depth, so Main board 2 stacks above this board on standoffs rather than beside it [I].
- Rear fan exhausts through a hole cut in the left/middle of the rear plate [S docs].

## Block diagram, rails and sequencing


```mermaid
flowchart LR
  MB2P["J2 from MB2\nVAMP 24–28 V, 4.15 A"] --> BULK["C 4 × 2200 µF 50 V\n(one per TAS5830)"]
  BULK --> A1["U1 TAS5830 0x60\nFL/FR tweeters"]
  BULK --> A2["U2 TAS5830 0x61\nFL/FR woofers"]
  BULK --> A3["U3 TAS5830 0x62\nRL/RR tweeters"]
  BULK --> A4["U4 TAS5830 0x63\nRL/RR woofers"]
  A1 -->|LC 10 µH + 0.68 µF ×4| S1["J5 3.81 mm 4-pin"]
  A2 --> S2["J6"]
  A3 --> S3["J7"]
  A4 --> S4["J8"]
  MB2S["J3 from MB2\n5V_DIG, 12V_AUX, control"] -->|5V_DIG| SCH["D1 SS34"] --> ESP["ESP32 #1 dev board\n(J1 sockets)"]
  MB2S -->|5V_DIG| LDO["U6 TLV76133\n3V3_AMP 150 mA"]
  LDO -->|3V3_D| A1 & A2 & A3 & A4
  LDO -->|FB1 ferrite → 3V3_A| DAC["U5 PCM5122 0x4C"]
  DAC -->|470 Ω + 2.2 nF| RCA["J9/J10 RCA SUB_L/R"]
  ESP -->|I²S0 BCLK 26, LRCK 25, DOUT 13 via U8 SN74LVC125A buffer| A1 & A2 & A3 & A4 & DAC
  ESP -->|I²C SDA 21 / SCL 22, 2.2 kΩ to 3V3_D| A1 & A2 & A3 & A4 & DAC
  ESP -->|GPIO12 AMP_PDN (10 k pull-down) via U8| A1 & A2 & A3 & A4 & DAC
  A1 & A2 & A3 & A4 -->|GPIO0 FAULTZ through BAT54A diodes| ESP
  ESP -->|GPIO27 VSET_PWM, GPIO23 BOOST_EN, GPIO2 REMOTE_EN| MB2S
  MB2S -->|PGOOD → GPIO39| ESP
  MB2P -->|VAMP divider → GPIO36| ESP
  MB2S -->|12V_AUX| FSW["Q2 SI2309CDS power switch, GPIO5"] --> FAN["J11 fan, PWM GPIO15, tach GPIO14"]
  ESP -->|UART2 GPIO19 TX / GPIO18 RX| FP["J4 to Faceplate board"]
  MIC["J12 INMP441"] -->|I2S1 32/33/35| ESP
```

#### Rails
| Net | Source | Voltage | Current | Consumers |
|---|---|---|---|---|
| `VAMP` | MB2 J2 | 24–28 V | 4.15 A cont., peaks from bulk | 4 × TAS5830 PVDD |
| `5V_DIG` | MB2 J3 | 5.15–5.50 V | ≤ 0.8 A | ESP32 dev board (via D1), U6 |
| `5V_ESP` | D1 SS34 | ≈ 4.9 V | ≤ 0.5 A | dev-board 5 V pin |
| `3V3_D` | U6 TLV76133 | 3.3 V | ≈ 130 mA | TAS5830 DVDD ×4, PCM5122 DVDD, I²C pull-ups, FAULT/PGOOD pull-ups |
| `3V3_A` | 3V3_D via FB1 | 3.3 V | ≈ 25 mA [U] | PCM5122 AVDD, CPVDD |
| `3V3_ESP` | dev board AMS1117 | 3.3 V | — | ESP32 only; also feeds the mic header. Never tied to 3V3_D |
| `12V_AUX` | MB2 J3 (0.3 A PTC) | 12V_PROT | ≈ 0.1–0.2 A | fan |

#### ESP32 #1 GPIO plan (this board)
| GPIO | Function | Direction | Notes |
|---|---|---|---|
| 2 | `REMOTE_EN` → MB2 | out | strap (must be low at boot — MB2 100 kΩ pull-down keeps it low ✔); onboard LED on many boards |
| 5 | `FAN_EN` → fan power switch (Q3 2N7002 → Q2 SI2309CDS) | out | 100 kΩ pull-down keeps the fan off without the ESP32; this pin was first a spare link line to the Faceplate board, which had nothing connected on that side |
| 12 | `AMP_PDN` (TAS PDN ×4, PCM5122 XSMT) | out | 10 kΩ pull-down: amps off at boot and MTDI strap low ✔ |
| 13 | I²S0 DOUT | out | |
| 14 | `FAN_TACH` | in | 10 kΩ pull-up to 3V3_D, 1 kΩ series |
| 15 | `FAN_PWM` | out | via 2N7002 open drain; toggles at boot (fan blip, harmless) |
| 18 | UART2 RX ← ESP32 #2 | in | as in the pin plan |
| 19 | UART2 TX → ESP32 #2 | out | as in the pin plan |
| 21 / 22 | I²C SDA / SCL | io | 2.2 kΩ pull-ups to 3V3_D |
| 23 | `BOOST_EN` → MB2 | out | MB2 100 kΩ pull-down |
| 25 | I²S0 LRCK | out | |
| 26 | I²S0 BCLK | out | |
| 27 | `VSET_PWM` → MB2 | out | LEDC ≥ 10 kHz |
| 32 / 33 | I2S1 BCLK / WS (mic) | out | |
| 34 | `AMP_FAULT` (GPIO0 of all TAS5830, joined through 2 × BAT54A) | in | 10 kΩ pull-up to 3V3_D |
| 35 | I2S1 DIN (mic) | in | |
| 36 | `VAMP_SENSE` (ADC1) | in | 120 k / 10 k divider |
| 39 | `PGOOD` from MB2 | in | 10 kΩ pull-up to 3V3_D |
| 0, 1, 3, 6–11, 16, 17 | not used (boot, UART0, flash, WROVER) | | per the pin plan |
| 4 | `DAB_SD` ← DAB+ board (I²S0 RX, full duplex with the amplifier TX) | in | broken out on both dev boards; 100 kΩ pull-down |
| 16 / 17 | **reserved** (WROVER-E PSRAM) — not connected | | decided 2026-12-01; DAB+ control runs over I²C instead |
| 21 / 22 | also carries the DAB+ board (I²C slave 0x30) via J13 | | |

## Schematic plan and calculations


Datasheet facts are in ``. Labels [S] sourced, [I] inferred, [U] unverified. Passives 0805 unless stated.

---

#### 1. Power entry

##### 1.1 J2 (Mini-Fit Jr. 2×2) — amplifier rail
Pins 1, 2 = `VAMP`; pins 3, 4 = `PGND` (pin-for-pin with MB2 J2). From J2 a ≥ 6 mm `VAMP` pour (top) runs along the north side of the amplifier row; `PGND` is the L2 plane.

##### 1.2 Bulk and local PVDD capacitors (per TAS5830, n = 1…4)
| Ref | Value | Place |
|---|---|---|
| CBn | 2200 µF 50 V low-ESR, 18 × 35.5 mm, lead pitch 7.5 mm [U, check part] | north of chip n, ≤ 20 mm from its PVDD pins |
| Cn1, Cn2 | 10 µF 50 V X7R 1210 | at pins 17/18 |
| Cn3, Cn4 | 10 µF 50 V X7R 1210 | at pins 31/32 |
| Cn5, Cn6 | 100 nF 50 V X7R 0805 | one at each PVDD pin pair, closest to the pins |
TI's reference uses 0.1 µF + 22 µF + 390 µF at each pin pair [S]. Here each pin pair gets 0.1 µF + 2 × 10 µF (≈ 22 µF nominal, less with DC bias) and each chip 2200 µF (vs 2 × 390 µF), as the docs require [S docs].
Candidate bulk parts from docs [S]: SamYoung NXA50V2200M18X35.5 (C165650, 17 mΩ), Lelon RXW222M1HBK-1836 (C134652, 23 mΩ), NCC EKMG500ELL222MLP1S (C1582101).
Voltage stress: 28.3 V max setting / 50 V = 57 %; OVP worst 30.2 V = 60 % [I].

##### 1.3 J3 (Micro-Fit 2×4) — from MB2
| Pin | Net | Use here |
|---|---|---|
| 1 | `5V_DIG` | D1 → dev board, U6 LDO |
| 2 | `GND` | |
| 3 | `12V_AUX` | fan header J11 pin 2 |
| 4 | `GND` | |
| 5 | `VSET_PWM` | ESP32 GPIO27 via R1 = 100 Ω |
| 6 | `BOOST_EN` | ESP32 GPIO23 via R2 = 100 Ω |
| 7 | `PGOOD` | ESP32 GPIO39; R3 = 10 kΩ pull-up to `3V3_D` |
| 8 | `REMOTE_EN` | ESP32 GPIO2 via R4 = 100 Ω |
The 100 Ω series resistors limit current if the cable is plugged in live or shorted [I]. MB2 holds the 100 kΩ pull-downs on `BOOST_EN` and `REMOTE_EN`, and deliberately no pull-down on `VSET_PWM` (floating = 24 V) [MB2 design].

##### 1.4 Dev-board feed: D1 SS34
`5V_DIG` → D1 (Vishay SS34, 3 A 40 V Schottky, SMC / DO-214AB) anode→cathode → `5V_ESP` → dev-board 5 V (VIN) pin. Blocks USB back-feed into the rail, per docs ("buck → Schottky → dev-board 5 V pin") [S docs]. Drop ≈ 0.38–0.40 V at 0.5 A, 25 °C, ≈ 0.45 V at −40 °C [S, Vishay Fig. 3 read from the page] → ≈ 4.83–4.93 V at the dev board (≥ 4.6 V needed by its AMS1117) [I]. C1 = 10 µF 10 V X7R at the header pin.

##### 1.5 U6 TLV76133DCYR (SOT-223) → `3V3_D`, `3V3_A`
| U6 pin | Name | Connects to |
|---|---|---|
| 3 | IN | `5V_DIG` (before D1); C2 = 1 µF 25 V + C3 = 10 µF 10 V |
| 2, tab | OUT | `3V3_D`; C4 = 10 µF 10 V X7R + C5 = 100 nF (ESR window 2–500 mΩ: ceramic ✔ [S]) |
| 1 | GND | GND |
- Load: TAS5830 DVDD 4 × 24 mA = 96 mA [S], PCM5122 DVDD 13 mA + AVDD/CPVDD ≤ 24 mA [S §7.5], pull-ups ≈ 5 mA → ≈ 138 mA.
- Dissipation: (5.50 − 3.3) × 0.13 = 0.29 W → ΔT = 0.29 × 95.4 = 27 °C ✔ [S RθJA].
- `3V3_A` = `3V3_D` through FB1 (ferrite bead 600 Ω at 100 MHz, 0805, ≥ 200 mA) + C6 = 10 µF + C7 = 100 nF, feeding only the PCM5122 AVDD and CPVDD [I].
- **Never tie `3V3_D` to the dev board's 3V3 pin** (two 3.3 V sources) [S docs].

#### 2. ESP32 #1 dev-board sockets (J1)
- Two 1×19 female headers, 2.54 mm pitch, rows 25.40 mm apart, in the 38-pin DevKitC order (both measured on 2026-12-01 [M]; see the dev-board pinout section in [Cables and harnesses](cables-and-harnesses.md)). GPIO16 and GPIO17 (socket pins 30 and 31) stay unconnected for a WROVER-E. The footprint carries the second row at three spacings (22.86 / 25.40 / 27.94 mm, adjacent hole columns) so one PCB fits whichever is right [I].
- Netlist by GPIO name, see the block diagram "ESP32 #1 GPIO plan". Connections from the socket:
  - `5V`/`VIN` pin ← `5V_ESP`; `GND` pins ← GND; `3V3` pin → only J12 pin 1 (mic) and a test point; `EN`, `GPIO0` → test pads (USB flashing on the dev board).

#### 3. Digital audio bus (I²S0) and control (I²C)

##### 3.0 Logic-level buffer U8 SN74LVC125A (SOIC-14)
**Why [S]:** the TAS5830 needs VIH ≥ 0.9 × DVDD = 2.97 V (§5.3), but the ESP32 only guarantees VOH ≥ 0.8 × VDD = 2.64 V (docs/hardware/esp32.md, Table 5-3). The direct connection is out of spec on paper. The SN74LVC125A (TI SCAS290T) accepts VIH ≥ 2.0 V at VCC 2.7–3.6 V, tolerates inputs up to 5.5 V **independent of VCC** (also when unpowered), and drives VOH ≥ VCC − 0.2 V = 3.1 V at 100 µA (−40…85 °C), tpd ≤ 4.8 ns, input transition ≤ 8 ns/V.
| U8 pin | Connects to |
|---|---|
| 14 VCC | `3V3_D`, C23 = 100 nF |
| 7 GND | GND |
| 1, 4, 10, 13 (1OE–4OE) | GND (always enabled) |
| 2 (1A) ← GPIO26 BCLK via R5 | 3 (1Y) → R5b = 33 Ω → `I2S_BCLK` bus |
| 5 (2A) ← GPIO25 LRCLK via R6 | 6 (2Y) → R6b = 33 Ω → `I2S_LRCK` bus |
| 12 (4A) ← GPIO13 DOUT via R7 | 11 (4Y) → R7b = 33 Ω → `I2S_DOUT` bus |
| 9 (3A) ← GPIO12 `AMP_PDN` (R10 10 kΩ pull-down at the input) | 8 (3Y) → `AMP_PDN_BUF` → U1–U4 PDN; → R20 1 kΩ → U5 XSMT |
- R5–R7 (ESP32 side) reduced from 330 Ω to **100 Ω**: the buffer inputs are 5.5 V tolerant with VCC off, so the back-power concern moves to the buffer, which has no input clamp to VCC [S].
- 33 Ω source termination at each buffer output for the five-load bus [I].
- The I²C lines stay direct: they are open-drain with pull-ups to `3V3_D` (= DVDD), so their high level is DVDD by construction ✔.
- Spare: none (4 channels used).

##### 3.1 I²S0
| Signal | ESP32 GPIO | Series R at ESP32 | Loads |
|---|---|---|---|
| BCLK | 26 | R5 = 100 Ω → U8 1A; U8 1Y → 33 Ω | U1–U4 pin 8, U5 pin 21 |
| LRCLK | 25 | R6 = 100 Ω → U8 2A; U8 2Y → 33 Ω | U1–U4 pin 9, U5 pin 23 |
| SDIN / DIN | 13 | R7 = 100 Ω → U8 4A; U8 4Y → 33 Ω | U1–U4 pin 7, U5 pin 22 |
Series 100 Ω at the ESP32 + 33 Ω at the U8 outputs (see §3.0). RC at the bus: 33 Ω × ≈ 35 pF ≈ 1 ns ≪ 163 ns half-period of a 3.07 MHz BCLK ✔ [I]. Firmware rule kept: start I²S only after `PGOOD`.
Format: 16- or 32-bit I²S, BCLK 32 or 64 fS, fS 44.1 or 48 kHz — inside both chips' supported range (TAS5830 32–64 fS, 32–192 kHz; PCM5122 PLL table 32/64 fS) [S].

##### 3.2 I²C
SDA GPIO21, SCL GPIO22. R8, R9 = 2.2 kΩ to `3V3_D`. Rise time with ≈ 100 pF: 0.8473 × 2.2 k × 100 p = 186 ns ≤ 300 ns (400 kHz) ✔ [I]. Addresses: U1 0x60, U2 0x61, U3 0x62, U4 0x63, U5 0x4C — no clash [S].

##### 3.3 Control
- `AMP_PDN` = GPIO12, R10 = 10 kΩ to GND (MTDI strap low + amps off at boot) [S pin-plan]. Drives U1–U4 PDN (pin 4) and U5 XSMT (pin 25).
- `AMP_FAULT` = GPIO34, R11 = 10 kΩ to `3V3_D`, U1–U4 GPIO0 (pin 12) joined through two BAT54A dual diodes (D3, D4: common anode on `AMP_FAULT`, one cathode per amplifier), each set as fault output by register 0x60/0x63; with the diodes the line works whether the outputs end up open drain or push-pull, because the datasheet does not show where the open-drain option is set (netlist review) [S register names, I configuration].
- U1–U4 GPIO2 (pin 10): to test pads TP_WARNn (no free GPIO); GPIO1 (pin 11, Class-H `PWM_CTRL`): not connected, test pad only [S docs: unused].

#### 4. Amplifiers U1–U4 TAS5830 (HTSSOP-32 pad-up)

##### 4.1 Pin table (same for every chip; n = 1…4)
| Pin | Name | Connects to |
|---|---|---|
| 1 | AGND | GND (AGND star under the chip) |
| 2 | AVDD | Cn7 = 1 µF 10 V to AGND (decouple only) |
| 3 | GVDD | Cn8 = 1 µF 10 V to GND (decouple only) |
| 4 | PDN | `AMP_PDN_BUF` (U8 3Y) |
| 5 | SCL | I²C SCL |
| 6 | SDA | I²C SDA |
| 7 | SDIN | I²S DOUT (after R7) |
| 8 | BCLK | I²S BCLK |
| 9 | LRCLK | I²S LRCLK |
| 10 | GPIO2 | TP_WARNn |
| 11 | GPIO1 | NC (test pad) |
| 12 | GPIO0 | `AMP_FAULT` |
| 13 | ADR | Rn_ADR to GND: U1 0 Ω, U2 1.00 kΩ, U3 4.70 kΩ, U4 15.0 kΩ (1 %) |
| 14 | VR_DIG | Cn9 = 1 µF 10 V |
| 15 | DVDD | `3V3_D`; Cn10 = 4.7 µF + Cn11 = 100 nF + Cn12 = 1 µF |
| 16 | DGND | GND |
| 17, 18 | PVDD | `VAMP`; Cn1, Cn2, Cn5 |
| 19 | OUT_A+ | Ln1 (10 µH) → `SPKn_A+`; Cn13 = 0.68 µF 50 V to PGND after Ln1 |
| 20 | BST_A+ | Cn14 = 0.47 µF 50 V to OUT_A+ |
| 21, 22 | PGND | PGND |
| 23 | OUT_A− | Ln2 → `SPKn_A−`; Cn15 = 0.68 µF |
| 24 | BST_A− | Cn16 = 0.47 µF to OUT_A− |
| 25 | BST_B− | Cn17 = 0.47 µF to OUT_B− |
| 26 | OUT_B− | Ln3 → `SPKn_B−`; Cn18 = 0.68 µF |
| 27, 28 | PGND | PGND |
| 29 | BST_B+ | Cn19 = 0.47 µF to OUT_B+ |
| 30 | OUT_B+ | Ln4 → `SPKn_B+`; Cn20 = 0.68 µF |
| 31, 32 | PVDD | `VAMP`; Cn3, Cn4, Cn6 |
| PowerPAD (top) | GND | to the grounded heatsink through the thermal pad |

##### 4.2 Output filter [S values, I checks]
- L = 10 µH (TMPC1265HP-100MG-D: 15.5 A sat, 10 A rated, 13.2 mΩ), C = 0.68 µF per leg to ground — TI's characterisation filter [S].
- Corner: f0 = 1 / (2π √(10 µ × 0.68 µ)) = **61 kHz**. Differential view: 20 µH and 0.34 µF, same 61 kHz; Q into 4 Ω = 4 × √(0.34 µ / 20 µ) = 0.52 (well damped) [I].
- Inductor stress: peak 5.7 A at 65 W / 4 Ω, trip 8.5 A max < 15.5 A sat ✔; RMS at 50 W music peaks ≈ 3.5 A, music average far lower ✔. Copper loss at 3.5 A: 3.5² × 13.2 m = 0.16 W per inductor.
- Capacitor: 0.68 µF 50 V X7R 1206; sees about PVDD/2 DC in BD modulation [I], so a 50 V part keeps the DC-bias loss moderate.
- Minimum filter inductance under short circuit 1 µH ✔ (TAS5830 §5.3) [S].

##### 4.3 Channel map (docs/hardware/audio-dsp.md) [S]
| Chip | Address | A | B | Connector |
|---|---|---|---|---|
| U1 | 0x60 | Front-left tweeter | Front-right tweeter | J5 (1 A+, 2 A−, 3 B+, 4 B−) |
| U2 | 0x61 | Front-left woofer | Front-right woofer | J6 |
| U3 | 0x62 | Rear-left tweeter | Rear-right tweeter | J7 |
| U4 | 0x63 | Rear-left woofer | Rear-right woofer | J8 |

##### 4.4 Power-up sequence (docs/hardware/power.md "Amp remote sequencing") [S/I]
1. `5V_DIG` up → ESP32 boots, `AMP_PDN` low (R10), `BOOST_EN` low (MB2 default) → `VAMP` ≈ battery.
2. Firmware waits for `PGOOD`, starts I²S (muted), sets `VSET_PWM` (18.5 % for 26 V), raises `BOOST_EN`, waits ≈ 150 ms (soft start 65–78 ms ×2).
3. `AMP_PDN` high → configure the TAS5830s and PCM5122 over I²C (PLL from BCK on the PCM5122), unmute with volume ramp.
4. `REMOTE_EN` high (sub amp on) last.
Power-down: mute → `REMOTE_EN` low → `AMP_PDN` low → `BOOST_EN` low → tell ESP32 #2 over UART that it may release `ENABLE`.

#### 5. Subwoofer DAC U5 PCM5122 (TSSOP-28)
| Pin | Name | Connects to |
|---|---|---|
| 1 | CPVDD | `3V3_A`; C10 = 10 µF + C11 = 100 nF |
| 2 / 4 | CAPP / CAPM | C12 = 2.2 µF 25 V X7R between them |
| 3 | CPGND | GND |
| 5 | VNEG | C13 = 2.2 µF 25 V to GND |
| 6 | OUTL | R12 = 470 Ω → `SUB_L` → J9; C14 = 2.2 nF 50 V C0G to AGND after R12 |
| 7 | OUTR | R13 = 470 Ω → `SUB_R` → J10; C15 = 2.2 nF |
| 8 | AVDD | `3V3_A`; C16 = 10 µF + C17 = 100 nF |
| 9 | AGND | AGND |
| 10 | VCOM | AGND (default VREF mode) [S] |
| 11 / 12 | SDA / SCL | I²C |
| 13, 14, 15, 19 | GPIO5, 4, 3, 6 | NC (internal pull-downs on 3–5 [S]); GPIO6 to a test pad |
| 16 | ADR2 | GND |
| 24 | ADR1 | GND → address 0x4C [S] |
| 17 | MODE1 | GND |
| 18 | MODE2 | `3V3_D` via 10 kΩ → I²C mode [S] |
| 20 | SCK | GND (3-wire, PLL from BCK) [S] |
| 21 | BCK | I²S BCLK |
| 22 | DIN | I²S DOUT |
| 23 | LRCK | I²S LRCLK |
| 25 | XSMT | `AMP_PDN_BUF` via R20 = 1 kΩ (XSMT must stay ≤ DVDD + 0.3 V [S §9]; limits current if the ESP32 runs on USB with 3V3_D off) |
| 26 | LDOO | C18 = 100 nF + C19 = 10 µF |
| 27 | DGND | GND |
| 28 | DVDD | `3V3_D`; C20 = 10 µF + C21 = 100 nF |
Output RC 470 Ω / 2.2 nF → 154 kHz corner [I], from TI Figure 75 [S]. RCA shells to AGND at the jack; AGND joins the main ground at one point near U5.

#### 6. Monitoring and fan
- `VAMP_SENSE`: R14 = 120 kΩ (`VAMP` → node), R15 = 10.0 kΩ (node → GND), C22 = 100 nF, D2 = BAT54S clamp to `3V3_D`/GND → GPIO36 (ADC1). Scale 10 / 130 = 0.0769: 24 V → 1.85 V, 28.3 V → 2.18 V, 30 V → 2.31 V (≤ 2.45 V accurate ADC range [S pin-plan]) [I]. τ = 9.2 kΩ × 100 nF = 0.9 ms.
- Fan power switch (added in the netlist review, so the fan can be switched fully off): Q2 = SI2309CDS (−60 V, ±20 V gate, 0.45 Ω at −4.5 V, SOT-23: 1 G, 2 S, 3 D [S, Vishay datasheet]) with source on `12V_AUX` and drain on `FAN_12V`; R60 = 10 kΩ gate to source, R61 = 10 kΩ gate to Q3 drain, so |VGS| is half the rail (6 V at 12 V, 13.7 V at 27.3 V, inside ±20 V); Q3 = 2N7002 driven from GPIO5 through R62 = 1 kΩ with R63 = 100 kΩ to GND, so the fan stays off without the ESP32. A −60 V part is used because `12V_AUX` can briefly see more than a 30 V part allows.
- Fan J11 (4-pin PC fan header, 2.54 mm): 1 GND, 2 `FAN_12V` (switched), 3 TACH → R16 = 10 kΩ pull-up to `3V3_D`, R17 = 1 kΩ series → GPIO14; 4 PWM ← Q1 (2N7002) drain, source GND, gate ← GPIO15 via R18 = 100 Ω, R19 = 100 kΩ pull-down. PWM at 25 kHz into the fan's own pull-up (Intel 4-wire fan convention [U]); firmware inverts the duty.
- Fan choice: 60 × 60 × 15 mm 12 V 4-wire PWM [U part], ≤ 0.2 A (MB2 F3 0.3 A hold).

#### 7. Microphone header J12 (1×6, 2.54 mm)
| Pin | Net |
|---|---|
| 1 | `3V3_ESP` (dev-board 3V3 pin, so the mic's logic level matches the ESP32) |
| 2 | GND |
| 3 | SD → GPIO35 |
| 4 | SCK ← GPIO32 |
| 5 | WS ← GPIO33 |
| 6 | L/R → GND (left channel) |
INMP441 breakout pin orders vary by vendor [U]; the cable is made to suit.

#### 8. Link to the Faceplate board J4 (Micro-Fit 3.0 2×3, 43045-0612)
| Pin | Net | ESP32 #1 |
|---|---|---|
| 1 | `UART2_TX` (to ESP32 #2 RX) | GPIO19 via 100 Ω |
| 2 | `UART2_RX` (from ESP32 #2 TX) | GPIO18 via 100 Ω |
| 3 | GND | |
| 4 | GND | |
| 5 | spare | NC (GPIO5 now switches the fan) |
| 6 | spare | NC |

#### 9. Speaker connectors J5–J8 and RCA J9/J10
- J5–J8: KANGNEX WJ15EDGRC-3.81-04P, 8 A per contact [S distributor]; pin 1 A+, 2 A−, 3 B+, 4 B− (after the LC filter).
- J9/J10: Same Sky RCJ-01x right-angle RCA; centre = `SUB_L` / `SUB_R`, shell = AGND [S docs].

#### 10. Heatsink and thermal calculation [I]
- Loud listening: 11 W total, 2.75 W per chip (docs estimate [I]).
- Chip to heatsink per chip: RθJC(top) 1.2 °C/W [S] + thermal pad 0.5 mm, 3 W/m·K over the 6.2 × 11 mm top (68 mm²): 0.0005 / (3 × 68e-6) = 2.45 °C/W → 3.65 °C/W × 2.75 W = 10 °C.
- Target TJ ≤ 125 °C with 70 °C air inside the case [U ambient]: heatsink rise ≤ 125 − 10 − 70 = 45 °C at 11 W → **RSA ≤ 4.1 °C/W**. A 100 × 40 × 25 mm finned aluminium extrusion with a 60 mm fan is typically 1.5–2.5 °C/W [U, generic].
- Continuous full-power sine (40 W in the amplifiers) would need RSA ≈ 0.46 °C/W — not achievable; handled by the DSP power limiter and the chips' thermal foldback, as the docs plan [S docs].
- Mechanics: one heatsink over the row of four chips. Because the PVDD bypass caps must sit within a few mm of the pins (TI §8.3.1.2) and are taller (0805 ≈ 1.25 mm) than the package (≈ 1.2 mm [U]), the heatsink (Fischer 100 × 66 × 40 mm, 1.5 K/W natural, revised) sits on an **8 × 12 × 100 mm aluminium spacer bar** that contacts only the chip tops through a 0.5 mm silicone thermal pad; the finned heatsink bolts onto the bar, so its base is ≈ 9.7 mm above the PCB and clears the small parts and the ≤ 7.0 mm output inductors under its 66 mm width. Inductors and electrolytics stay outside the heatsink footprint. Bar and heatsink are grounded through two M3 screws into PGND pads (TAS5830 pad = ground [S]).

#### DAB+ header J13 (added 2026-12-01)
- J13 = 2 × 5 shrouded box header, 2.54 mm, for an IDC ribbon of 150 mm or less to the separate DAB+ board ([DAB+ board](../dab-board.md)).
- Pin 1 `DAB_5V` = `5V_DIG` through F6 (0.5 A hold PTC, 1206); pins 2, 4, 6, 10 GND, so every signal has a ground beside it in the ribbon.
- Pin 3 `DAB_BCLK` = `I2S_BCLK` through R54 = 100 Ω; pin 5 `DAB_LRCLK` = `I2S_LRCK` through R55 = 100 Ω (taken after the SN74LVC125A buffer, so the ribbon stub does not load the ESP32 directly).
- Pin 7 `DAB_SD` (audio from the DAB+ board) → R56 = 100 Ω → GPIO4 (`I2S0` data in, full duplex with the amplifier output), R57 = 100 kΩ pull-down so the input is defined with no DAB+ board fitted.
- Pin 8 `DAB_SDA` = `SDA` through R58 = 100 Ω; pin 9 `DAB_SCL` = `SCL` through R59 = 100 Ω. The DAB+ MCU answers at I²C address 0x30; the bus keeps its 2.2 kΩ pull-ups on Main board 1 and the ribbon adds about 15 pF [I].

#### Interference footprints on the speaker outputs (added in the netlist review)
- Each of the 16 speaker legs gets, after its LC filter capacitor and before the terminal block, a ferrite-bead position FB11–FB44 (0805, fitted with 0 Ω by default) and a capacitor position CE11–CE44 (1 nF 100 V C0G to ground, not fitted). If DAB+ reception or the car's radio suffers from VHF ringing on the speaker wires, beads and capacitors are fitted without a new board.
- The decision log also mentions a 100 nF capacitor from each speaker block's ground side to the chassis screw. The speaker outputs are bridged (no ground side), so this is realised at layout as an unfitted capacitor from board ground to each mounting-hole pad, not in the netlist.

## Net list


Draft 2026-12-01 [I]. n = 1…4 for the four TAS5830 (U1–U4). Dev-board pins by GPIO name (physical pin numbers after measuring the boards).

#### Power
- VAMP: J2.1, J2.2, CBn.+, Cn1–Cn4.1, Cn5.1, Cn6.1, Un.17, Un.18, Un.31, Un.32, R14.1
- PGND/GND: J2.3, J2.4, J3.2, J3.4, J4.3, J4.4, Un.1, Un.16, Un.21, Un.22, Un.27, Un.28, Un.pad(heatsink), all cap returns, U6.1, U5.3, U5.9, U5.27, U5.10, U5.16, U5.24, U5.17, R10.2, R15.2, C22.2, Q1.S, R19.2, J11.1, J12.2, J12.6, ADR resistors pin 2, dev-board GND pins
- 5V_DIG: J3.1, D1.A, U6.3, C2.1, C3.1
- 5V_ESP: D1.K, C1.1, DEV.5V
- 3V3_D: U6.2, C4.1, C5.1, FB1.1, Un.15, Cn10–12.1, U5.28, C20.1, C21.1, R3.1, R8.1, R9.1, R11.1, R16.1, MODE2 pull-up.1, D2 clamp high
- 3V3_A: FB1.2, C6.1, C7.1, U5.1, U5.8, C10.1, C11.1, C16.1, C17.1
- 3V3_ESP: DEV.3V3, J12.1
- 12V_AUX: J3.3, Q2.S, R60.1 ; FAN_12V: Q2.D, J11.2

#### Amplifier n (repeat)
- Un.2 → Cn7 ; Un.3 → Cn8 ; Un.14 → Cn9
- AMP_PDN: DEV.GPIO12, R10.1, U8.9   (buffered: AMP_PDN_BUF = U8.8 → U1–U4.4, R20 → U5.25)
- SCL: DEV.GPIO22, R9.2, U1–U4.5, U5.12 ; SDA: DEV.GPIO21, R8.2, U1–U4.6, U5.11
- I2S_DOUT: R7b.2, U1–U4.7, U5.22   (source: DEV.GPIO13 → R7 → U8.12, U8.11 → R7b)
- I2S_BCLK: R5b.2, U1–U4.8, U5.21   (source: DEV.GPIO26 → R5 → U8.2, U8.3 → R5b)
- I2S_LRCK: R6b.2, U1–U4.9, U5.23   (source: DEV.GPIO25 → R6 → U8.5, U8.6 → R6b)
- AMP_FAULT: DEV.GPIO34, R11.2, U1–U4.12
- Un.10 → TP_WARNn ; Un.11 → TP only
- Un.13 → Rn_ADR.1 (U1 0 Ω, U2 1.00 k, U3 4.70 k, U4 15.0 k)
- OUTn_A+: Un.19, Cn14.2, Ln1.1 ; SPKn_A+: Ln1.2, Cn13.1, FBn1.1 ; JSPKn_A+: FBn1.2, CEn1.1, Jn.1 ; BSTn_A+: Un.20, Cn14.1
- OUTn_A−: Un.23, Cn16.2, Ln2.1 ; SPKn_A−: Ln2.2, Cn15.1, FBn2.1 ; JSPKn_A−: FBn2.2, CEn2.1, Jn.2 ; BSTn_A−: Un.24, Cn16.1
- OUTn_B−: Un.26, Cn17.2, Ln3.1 ; SPKn_B−: Ln3.2, Cn18.1, FBn3.1 ; JSPKn_B−: FBn3.2, CEn3.1, Jn.4 ; BSTn_B−: Un.25, Cn17.1
- OUTn_B+: Un.30, Cn19.2, Ln4.1 ; SPKn_B+: Ln4.2, Cn20.1, FBn4.1 ; JSPKn_B+: FBn4.2, CEn4.1, Jn.3 ; BSTn_B+: Un.29, Cn19.1
- CEn1–CEn4 pin 2 → GND. Here n = 1–4 is the amplifier and Jn is its speaker block J5–J8.
  (Jn = J5…J8; pin 1 A+, 2 A−, 3 B+, 4 B−)

#### DAC
- U5.2 CAPP – C12 – U5.4 CAPM ; U5.5 VNEG → C13 ; U5.26 LDOO → C18, C19
- U5.6 → R12 → SUB_L (C14, J9 centre) ; U5.7 → R13 → SUB_R (C15, J10 centre); J9/J10 shells → AGND
- U5.18 MODE2 → 10 k → 3V3_D ; U5.20 SCK → GND

#### Monitoring, fan, links
- VAMP_SNS: R14.2, R15.1, C22.1, D2.mid, DEV.GPIO36
- PGOOD: J3.7, R3.2, DEV.GPIO39
- VSET_PWM: J3.5, R1.2 ; R1.1 → DEV.GPIO27
- BOOST_EN: J3.6, R2.2 ; R2.1 → DEV.GPIO23
- REMOTE_EN: J3.8, R4.2 ; R4.1 → DEV.GPIO2
- FAN_TACH: J11.3, R16.2, R17.1 ; R17.2 → DEV.GPIO14
- FAN_PWM: J11.4, Q1.D ; Q1.G: R18.2, R19.1 ; R18.1 → DEV.GPIO15
- MIC: J12.3 → DEV.GPIO35 ; J12.4 → DEV.GPIO32 ; J12.5 → DEV.GPIO33
- UART2_TX: DEV.GPIO19 → 100 Ω → J4.1 ; UART2_RX: J4.2 → 100 Ω → DEV.GPIO18 ; FAN_EN: DEV.GPIO5 → R62 1 kΩ → Q3.G (R63 100 kΩ to GND), Q3.D → R61 10 kΩ → Q2.G (R60 10 kΩ to 12V_AUX), Q2.D → J11.2

#### Level buffer U8 SN74LVC125A — replaces the direct ESP32 → bus connections above
- U8.14 → 3V3_D (C23 100 nF) ; U8.7, U8.1, U8.4, U8.10, U8.13 → GND
- DEV.GPIO26 → R5 (100 Ω) → U8.2 ; U8.3 → R5b (33 Ω) → I2S_BCLK
- DEV.GPIO25 → R6 (100 Ω) → U8.5 ; U8.6 → R6b (33 Ω) → I2S_LRCK
- DEV.GPIO13 → R7 (100 Ω) → U8.12 ; U8.11 → R7b (33 Ω) → I2S_DOUT
- AMP_PDN (DEV.GPIO12, R10) → U8.9 ; U8.8 → AMP_PDN_BUF → U1–U4.4, R20 → U5.25

#### DAB+ header J13
- DAB_5V: F6.2, J13.1 ; 5V_DIG: F6.1 ; GND: J13.2, J13.4, J13.6, J13.10, R57.2
- DAB_BCLK: R54.2, J13.3 ; I2S_BCLK: R54.1 ; DAB_LRCLK: R55.2, J13.5 ; I2S_LRCK: R55.1
- DAB_SD: J13.7, R56.1 ; G4: R56.2, R57.1, DEV.GPIO4
- DAB_SDA: J13.8, R58.2 ; SDA: R58.1 ; DAB_SCL: J13.9, R59.1 ; SCL: R59.2

#### Amplifier fault diodes
- AMP_FAULT: D3.3, D4.3, R11.2, DEV.GPIO34 ; FLT1: U1.12, D3.1 ; FLT2: U2.12, D3.2 ; FLT3: U3.12, D4.1 ; FLT4: U4.12, D4.2

## Parts list


Rough single-quantity USD. [S] = price/number read or quoted in docs; otherwise [U]. Per board.

#### ICs and semiconductors
| Ref | Qty | Part | Package | LCSC | Unit $ | Note |
|---|---|---|---|---|---|---|
| U1–U4 | 4 | TI TAS5830DADR | HTSSOP-32 pad-up | — (DigiKey ≈ 1,200 in stock when checked) | 3.34 [S docs, Mouser 1 pc] | software mode |
| U5 | 1 | TI PCM5122PWR | TSSOP-28 | — | 4.00 [U] | address 0x4C |
| U6 | 1 | TI TLV76133DCYR | SOT-223 | — | 0.60 [U] | 3V3_AMP |
| D1 | 1 | Vishay SS34 (3 A 40 V Schottky) | SMC (DO-214AB) | — | 0.05 | dev-board feed |
| D2 | 1 | BAT54S | SOT-23 | — | 0.03 | ADC clamp |
| Q1 | 1 | 2N7002 | SOT-23 | — | 0.02 | fan PWM |
| Q2 | 1 | Vishay SI2309CDS (−60 V P-MOSFET) | SOT-23 | — | 0.20 [U] | fan power switch |
| Q3 | 1 | 2N7002 | SOT-23 | — | 0.02 | fan power switch driver |
| D3, D4 | 2 | BAT54A (common anode) | SOT-23 | — | 0.03 | amplifier fault diodes |
| FB1 | 1 | ferrite bead 600 Ω @ 100 MHz, ≥ 200 mA | 0805 | — | 0.02 | 3V3_A |
| U8 | 1 | TI SN74LVC125ADR | SOIC-14 | — | 0.30 [U] | I²S + PDN level buffer (VOH ≥ 3.1 V) |

#### Magnetics
| Ref | Qty | Part | Size | LCSC | Unit $ |
|---|---|---|---|---|---|
| Ln1–Ln4 ×4 | 16 | TAI-TECH TMPC1265HP-100MG-D, 10 µH, 15.5 A sat, 10 A, 13.2 mΩ | 12.5 × 12.5 mm class | C305223 [S] | 0.45 [U] |
Second source: Shun Xiang Nuo SMMS1060-100M (C53413726) [S distributor summary].

#### Capacitors
| Ref | Qty | Value | Package | Note |
|---|---|---|---|---|
| CB1–CB4 | 4 | 2200 µF 50 V low-ESR, 18 × 35.5 mm | radial | SamYoung NXA50V2200M18X35.5 (C165650) / Lelon RXW222M1HBK-1836 (C134652) / NCC EKMG500ELL222MLP1S (C1582101), ≈ 0.73–0.88 each [S docs] |
| Cn1–Cn4 | 16 | 10 µF 50 V X7R | 1210 | PVDD |
| Cn5, Cn6 | 8 | 100 nF 50 V X7R | 0805 | PVDD HF |
| Cn7, Cn8, Cn9, Cn12 | 16 | 1 µF 16 V X7R | 0805 | AVDD, GVDD, VR_DIG, DVDD |
| Cn10 | 4 | 4.7 µF 16 V X7R | 0805 | DVDD |
| Cn11 | 4 | 100 nF 16 V | 0805 | DVDD |
| Cn13, 15, 18, 20 | 16 | 0.68 µF 50 V X7R | 1206 | output filter |
| Cn14, 16, 17, 19 | 16 | 0.47 µF 50 V X7R | 0805 | bootstrap |
| C1, C3, C4, C6, C10, C16, C19, C20 | 8 | 10 µF 10 V X7R | 0805 | |
| C2 | 1 | 1 µF 25 V | 0805 | LDO in |
| C5, C7, C11, C17, C18, C21 | 6 | 100 nF | 0805 | |
| C12, C13 | 2 | 2.2 µF 25 V X7R | 0805 | PCM5122 charge pump |
| C14, C15 | 2 | 2.2 nF 50 V C0G | 0805 | output RC |
| C22 | 1 | 100 nF | 0805 | ADC |

#### Resistors (0805, 1 %)
| Ref | Qty | Value | Note |
|---|---|---|---|
| R1, R2, R4, UART ×3 | 6 | 100 Ω | link series |
| R3, R11, R16 | 3 | 10 kΩ | pull-ups |
| R5–R7 | 3 | 100 Ω | I²S series (ESP32 side) |
| R5b–R7b | 3 | 33 Ω | buffer output termination |
| R8, R9 | 2 | 2.2 kΩ | I²C pull-ups |
| R10 | 1 | 10 kΩ | AMP_PDN pull-down |
| U2/U3/U4 ADR | 3 | 1.00 k, 4.70 k, 15.0 k | U1 ADR = 0 Ω link |
| U1 ADR | 1 | 0 Ω | |
| R12, R13 | 2 | 470 Ω | DAC output |
| R14 | 1 | 120 kΩ | VAMP sense |
| R15 | 1 | 10.0 kΩ | VAMP sense |
| R17 | 1 | 1 kΩ | tach series |
| R20 | 1 | 1 kΩ | XSMT series |
| R18 | 1 | 100 Ω | fan gate |
| R19 | 1 | 100 kΩ | fan gate pull-down |
| R60, R61 | 2 | 10 kΩ | fan power switch gate divider |
| R62 | 1 | 1 kΩ | fan power switch driver gate |
| R63 | 1 | 100 kΩ | fan power switch driver pull-down |
| MODE2 pull-up | 1 | 10 kΩ | PCM5122 |

#### Connectors and mechanics
| Ref | Qty | Part | LCSC | Unit $ |
|---|---|---|---|---|
| J1 (DEV) | 2 | 1×19 female header 2.54 mm (rows 25.40 mm apart) | — | 0.40 |
| J2 | 1 | Molex 5566-04A vertical (39-28-1043) | — | 1.00 [U] |
| J3 | 1 | Molex 43045-0812 | — | 1.20 [U] |
| J4 | 1 | Molex 43045-0612 | — | 1.00 [U] |
| J5–J8 | 4 | KANGNEX WJ15EDGRC-3.81-04P + WJ15EDGK-3.81-04P plug | C7245 / C7244 [S] | 0.40 [U] |
| J9, J10 | 2 | Same Sky RCJ-01x | — | 0.80 [U] |
| J11 | 1 | 4-pin 2.54 mm PC-fan header | — | 0.20 |
| J12 | 1 | 1×6 2.54 mm header | — | 0.10 |
| HS1 | 1 | Fischer Elektronik extrusion 100 × 66 × 40 mm, 1.5 K/W natural (RS 189-8050) | — | ≈ 15 [U] |
| BAR1 | 1 | aluminium flat bar 8 × 12 × 100 mm (spacer, clears the 7 mm inductors) | — | 2 [U] |
| TIM1 | 1 | silicone thermal pad 0.5 mm, ≥ 3 W/m·K, 12 × 100 mm | — | 2 [U] |
| FAN1 | 1 | Noctua NF-A6x15 PWM (12 V, 0.085 A) | — | ≈ 16 [U] |
| — | 4 | M3 screws, nylon/steel standoffs | — | 1 |

#### Rough cost
| Group | ≈ USD |
|---|---|
| TAS5830 × 4 + PCM5122 + LDO | 18 |
| 16 output inductors | 7 |
| 4 × 2200 µF + ≈ 120 ceramics | 10 |
| Connectors | 9 |
| Heatsink, bar, pad, fan, hardware | 15–25 |
| **Board parts total** | **≈ 60–70** |
| Bare PCB 179 × 144 mm, 4-layer, 5 pcs | 30–50 [U] |

#### DAB+ header
| Ref | Qty | Part | Note |
|---|---|---|---|
| J13 | 1 | 2×5 2.54 mm shrouded box header (IDC) | DAB+ board link |
| F6 | 1 | PTC 1206 6 V 0.5 A hold | DAB+ 5 V feed |
| R54–R56, R58, R59 | 5 | 100 Ω 0805 | series |
| R57 | 1 | 100 kΩ 0805 | DAB_SD pull-down |

#### Interference footprints on the speaker outputs
| Ref | Qty | Part | Note |
|---|---|---|---|
| FB11–FB44 | 16 | 0 Ω 0805 (ferrite-bead position) | fit a ferrite bead only if VHF ringing shows up in the car |
| CE11–CE44 | 0 (16 positions, DNP) | 1 nF 100 V C0G 0805 | speaker leg to ground, fitted only if needed |

## Layout notes


Coordinates: origin at the front-left corner, x to the right (0–179.1 mm), y to the rear (0–144 mm), viewed from the top. Mechanical values from docs/hardware/baseboard-pcb.md and docs/logs/measurement-log.md [M, ±1 mm].

#### Outline and holes
- Outline 179.1 × 144 mm (stock), 1.6 mm, four layers: L1 parts/signals, L2 solid GND, L3 `VAMP` pour + slow signals, L4 GND.
- Holes, 4.2 mm plated, 7 mm GND keep-out pad: A (4.4, 7.3), B (4.1, 118.4), C (173.6, 6.3). Hole A–B spacing measured 113 mm direct vs 111 mm from edges [M] → the oversize covers the uncertainty.
- Bottom side: no parts taller than 3 mm (stock bottom parts reached 4 mm [M]).

#### Zones
| Zone | Area (x, y in mm) | Contents |
|---|---|---|
| Front strip | y 0–35 | ESP32 #1 dev-board sockets (centred, USB connector pointing left or right to a case side for access when the radio is out), U6 LDO, J3/J4 Micro-Fit, mic header J12 |
| Middle | y 35–95 | U5 PCM5122 and its analog area at the left (x 10–45), amplifier row in the centre/right |
| Amplifier row | x 54–135 chip centres (pitch 27 mm), y ≈ 80 | U1–U4 with bypass caps under the heatsink (x 45–145, y 47–113); output inductors and 0.68 µF caps south of the row (y 48–63, under the heatsink overhang); 2200 µF caps at the row ends (x 25–43 and 147–165) |
| Rear strip | y 118–144 | Heatsink fins + fan blowing rearwards at x 20–80 (fan hole in the rear plate left/middle, docs); speaker blocks J5–J8 at the rear edge x 85–150 (3.81 mm blocks, 4 × 15.2 mm); RCA J9/J10 at the left edge near the rear (x 0, y 100–125) |
| Rear-right corner | x 150–179, y 110–144 | **Keep free of parts taller than 5 mm**: the adapter harness at the stock Quadlock position (15.1 mm from the right rear edge, 44.2 mm tall, 9 mm protrusion) [M]; exact Quadlock width not measured [U] |
| MB2 stacking | MB2 (150 × 60 mm) on **55 mm** M3 standoffs above x 15–165, y 0–60 (front strip) — raised from 45 mm because the heatsink top (≈ 9.7 + 40 = 49.7 mm) reaches under MB2 at y 47–60 | stack height 1.6 + 55 + 1.6 + ≤ 30 mm parts ≈ 88 mm < 100 mm inside [M] ✔; ≥ 5 mm clearance above the heatsink |

#### Amplifier routing (TAS5830)
- Follow TI's example layout (TAS5830 §8.3.2, figures 8-5/8-6) for each chip: PVDD 100 nF and 10 µF caps directly at pins 17/18 and 31/32 on the top layer, returns straight into PGND pins 21/22 and 27/28 [S: "no further away … than … the example layouts"].
- Bootstrap caps between BST and OUT pins on the top layer, < 3 mm.
- Output: OUT pin → inductor → filter cap → speaker block. Keep each channel's two legs side by side to the connector (differential pair, 2 mm wide traces, ≥ 1 mm gap); don't run them under the I²S bus.
- `VAMP` pour from J2 along the north side, feeding each chip's 2200 µF cap first, then its pins (cap ESR between the rail and the chip, not after it).
- PGND: L2 plane, stitched to the top PGND pads with ≥ 6 vias per chip.
- I²S bus: one daisy-chained trace per signal along the row on L1/L3 south of the chips' digital pins (pins 5–9 face the same side on all chips — place all four with the same orientation), 100 Ω series at the ESP32 and 33 Ω after the buffer, the PCM5122 at the far end of the chain or on a short stub.
- AGND/DGND pins 1 and 16 go straight to the L2 plane next to the chip.

#### Subwoofer DAC area
- U5 in a quiet area at the left, away from the inductors (≥ 25 mm) and from the fan motor.
- Separate AGND island under U5, OUTL/OUTR and the RCA shells, joined to GND at one point under U5 (TI recommends a single ground plane with careful placement; the island is a conservative choice [I]).
- Charge-pump caps C12/C13 tight to pins 2–5.

#### Thermal
- **Heatsink footprint:** Fischer 100 × 66 × 40 mm extrusion on an 8 mm spacer bar → footprint x 45–145, y 47–113. Nothing taller than 9 mm inside it (output inductors ≤ 7.0 mm and all small parts fit underneath). The four 2200 µF capacitors move to the two ends of the amplifier row (two at x 25–43, two at x 147–165, y 70–95), ≤ 30 mm from the outer chips PVDD pins; the 10 µF + 100 nF ceramics stay at the pins. Fan (60 mm) behind the heatsink at y 114–144, blowing rearwards along the fins.
- Airflow: intake slots in the case sides near the front (docs), air over the heatsink fins front → rear, exhaust by the fan through the rear plate. Put the 2200 µF caps upstream (cooler) of the heatsink where possible — they are north of the row, i.e. downstream; so keep 10 mm between caps and fins and let the fan pull air past them [I].
- Mounting: two M3 holes in the PCB at the bar ends (x 30 and x 160, y 80), PGND pads, used to clamp bar + heatsink with springs or nylon washers so the pad compresses evenly (≈ 20–30 % compression of the 0.5 mm pad [U]).

#### Assembly
- TAS5830 HTSSOP-32 0.65 mm: drag-solder with flux, no bottom pad (pad is on top) [S docs].
- PCM5122 TSSOP-28 0.65 mm.
- Fit and test order: LDO + dev board → I²C scan (no amps) → PCM5122 alone → one TAS5830 + its filter on a dummy 4 Ω load from a current-limited 24 V bench supply → the other three → heatsink.

#### Whole-case thermal check [I]
- Heat inside the closed case at loud listening: amplifiers 11 W + boost ≈ 5–10 W + LM2576 ≈ 0.7–1.3 W + hot-swap/reverse FETs ≈ 0.8 W + LDOs ≈ 0.5 W ≈ **18–24 W**.
- Air temperature rise through the fan: ΔT = P / (ρ · cp · Q) with Noctua NF-A6x15 20.1 m³/h free air [S] = 0.0056 m³/s: 21 W / (1.2 kg/m³ × 1005 J/kg·K × 0.0056) ≈ **3 °C**; with half the flow lost to the intake slots and the heatsink ≈ 6 °C. The case air stays close to the dashboard air → the 70 °C assumption is a worst-case dashboard figure, not a self-heating problem.
- Without the fan (fan failed): natural convection only; heatsink alone 1.5 K/W → amplifiers +17 °C above case air, but the closed case would then heat up — TAS5830 thermal warnings (106/130 °C) and foldback protect it [S]; firmware should cut volume on the 106 °C warning.
- **MB2 sits in the heatsink's hot plume** (MB2 underside ≈ 7 mm above the heatsink top at y 47–60). Keep MB2's electrolytics and the LM2576 at the far end (MB2 y < 45 on MB1 coordinates, i.e. the front edge), and let the rear-blowing fan sweep the plume away.

## Decision log


| Decision | Reason | Sources |
|---|---|---|
| **PCM5122 at 0x4C** (ADR1 = ADR2 = GND), not 0x4A | The chip's address is 10011 + ADR2 + ADR1 → 0x4C–0x4F only | PCM5122 Table 39 [S] |
| TAS5830 in **software mode** (ADR resistors 0 / 1 k / 4.7 k / 15 k to GND) | Needed for the DSP over I²C; addresses 0x60–0x63 as docs | TAS5830 Table 6-5, Table 4-2 [S] |
| Output filter **10 µH + 0.68 µF per leg** (TMPC1265HP-100MG-D, 15.5 A sat) | TI's characterisation filter; saturation above the 8.5 A OCP maximum | TAS5830 §5.5 [S] |
| **3.3 V LDO TLV76133DCYR** (SOT-223, 18 V in) with a ferrite split to 3V3_A for the PCM5122 | Docs require a separate 3.3 V regulator; 5V_DIG tops out at 5.50 V, which rules out 5.5 V-max LDOs; SOT-223 hand-solderable, ceramic stable | TLV761 §5.3 [S] |
| PCM5122 in **I²C mode, 3-wire I²S with SCK grounded**, PLL from BCK | No MCLK from the classic ESP32 (docs); TI supports BCK PLL | PCM5122 §8.3.6.3 [S]; pin-plan [S] |
| One `AMP_PDN` line (GPIO12, 10 kΩ pull-down) for all TAS5830 PDN pins and the PCM5122 XSMT | Strap-safe, amps off at boot; one GPIO | pin-plan.md [S] |
| TAS5830 GPIO0 used as the fault output, joined to GPIO34 through BAT54A diodes (added in the netlist review); GPIO1 (Class-H) and GPIO2 unconnected (test pads) | Docs: Class-H unused; one input pin for all faults | docs [S] |
| **ESP32 #1 owns the MB2 control lines:** GPIO27 `VSET_PWM`, GPIO23 `BOOST_EN`, GPIO2 `REMOTE_EN`, GPIO39 `PGOOD`; GPIO36 `VAMP_SENSE`; GPIO15 fan PWM, GPIO14 fan tach; GPIO5 fan power enable (first planned as a link line) | Pin plan listed them as unassigned; chosen to avoid boot-glitch pins for `BOOST_EN` (GPIO14/15 glitch at boot) and keep strap rules (GPIO2 low at boot via MB2 pull-down) | pin-plan.md strap and glitch tables [S] |
| **SN74LVC125A buffer (U8) on I²S BCLK/LRCLK/DOUT and AMP_PDN, powered from 3V3_D; 100 Ω before, 33 Ω after; 2.2 kΩ I²C pull-ups to 3V3_D** | ESP32 VOH (0.8 × VDD guaranteed) does not meet TAS5830 VIH (0.9 × DVDD); the buffer also blocks back-powering | TAS5830 §5.3, ESP32 Table 5-3, SN74LVC125A SCAS290T [S] |
| **Speaker connectors: four 4-pin 3.81 mm pluggable terminal blocks (KANGNEX WJ15EDGRC-3.81-04P, 8 A)**, one per TAS5830 | "Car-amplifier-style pluggable screw terminals" (settled); 8 A > 5.7 A peak; 3.81 mm pitch fits the rear edge next to the fan (5.08 mm would need 81 mm) | distributor data [S] |
| UART link to the Faceplate board on a separate Micro-Fit 2×3 (J4) | The prototype splits power (from MB2) and data (from MB1) | [I] |
| **Single heatsink over all four chips on a 3 mm aluminium spacer bar** with a 0.5 mm silicone pad | Settled "one grounded heatsink"; the bar lifts the fins above the PVDD bypass caps that TI requires at the pins | TAS5830 §8.3.1.2–3 [S], [I] |
| Board outline = stock 179.1 × 144 mm, stock hole positions, holes 4.2 mm | Docs starting point; ±1 mm measurement uncertainty | measurement log [M] |
| MB2 stacks above MB1's front strip on 55 mm standoffs | Case depth ≈ board depth, so there is no room beside MB1 | measurement log [M], [I] |
| Mic: INMP441 module on a 1×6 header powered from the dev board's 3V3 | Docs plan; mic logic must match the ESP32 rail | audio-dsp.md [S] |
| `VAMP_SENSE` 120 k / 10 k → GPIO36 | Lets firmware detect the OVP hiccup and low battery for the power limiter | [I] |
| **Firmware must enable TAS5830 spread spectrum and 45° phase staggering** (0x6A per chip 0x03/0x07/0x0B/0x0F, sync via the I²S start-up method; 0x6B/0x6C spread spectrum) | Cuts conducted/radiated peaks from four amplifiers switching in phase; uses only I²C and the existing I²S, no extra pins | TAS5830 §6.4.3.1, §6.4.3.3 [S] |
| **SN74LVC125A buffer** (see D1-9) | ESP32 VOH guarantee below TAS5830 VIH | [S] |
| **Heatsink Fischer 100 × 66 × 40 mm (1.5 K/W natural) on an 8 mm bar; bulk caps at the row ends; MB2 standoffs 55 mm** | Meets 4.1 °C/W without the fan; clears the inductors; keeps MB2 above the heatsink | RS listing [S], [I] |
| **EMC footprints added:** per speaker leg after the LC filter a 0805 ferrite-bead position (fitted with 0 Ω by default) plus a 1 nF 100 V C0G to PGND (DNP); one 100 nF 50 V cap from each speaker block's ground side to the chassis screw (DNP). Lets VHF ringing be damped in the car without a respin | DAB+ is Band III (174–240 MHz); Class-D edges ring there; TI's own guidance is "footprints first, tune later" (TAS5830 §8.3.1.1 mentions via fences and extra filtering for EMI) | [S]/[I] |
| **DAB+ on a separate shielded board with its own MCU**, linked by J13 (2×5 box header: 5 V, I²S BCLK/LRCLK out, DAB audio in on GPIO4 as I²S0 full-duplex RX, DAB+ control on the shared I²C bus (DAB+ MCU at 0x30), 4 grounds; GPIO16/17 stay reserved for WROVER) | DAB+ replaces FM/AM and is kept off the product board for EMC; ESP32 pins only allow a control link (now the shared I²C bus) + one audio line; I²S0 full duplex avoids a mux and the mic on I2S1 | Si4684 product summary [S], the DAB+ interface notes [I] |

## Open points when the design was finished


| # | Issue | Why it matters | What to do | Label |
|---|---|---|---|---|
| 1 | **PCM5122 address: the docs said 0x4A, the chip can only be 0x4C–0x4F** | Firmware and docs would have used a wrong address | This design uses 0x4C (ADR1 = ADR2 = GND); the docs were corrected on 2026-12-01 | [S] |
| 2 | **Resolved on 2026-12-01:** 38-pin DevKitC order and 25.40 mm row spacing measured. Originally: dev-board header order and row spacing unknown for the two dev boards (docs: GPIO4 not broken out, so not the common DOIT order) | Wrong footprint = unusable board | Measure both boards (pin order, row spacing, overall length, USB position) with calipers before layout; footprint has three row spacings as a hedge | [U] |
| 3 | **Resolved:** TAS5830 VIH 0.9 × DVDD (2.97 V) > ESP32 guaranteed VOH 0.8 × VDD (2.64 V). Fixed with U8 SN74LVC125A on `3V3_D` (VIH 2.0 V, VOH ≥ 3.1 V, inputs 5.5 V tolerant when unpowered) for BCLK, LRCLK, DOUT and AMP_PDN | — | — | [S] |
| 4 | **Resolved:** back-powering via I²S/PDN removed by U8 (inputs independent of VCC up to 5.5 V); I²C pull-ups go to 3V3_D so an unpowered amp side only loads SDA/SCL through the TAS/PCM ESD diodes — firmware still waits for `PGOOD` before I²C | — | — | [S]/[I] |
| 5 | **Answered:** heatsink = Fischer Elektronik universal rectangular extrusion 100 × 66 × 40 mm, **1.5 K/W natural convection** (RS 189-8050) [S distributor] — meets the 4.1 °C/W target even without the fan (11 W → +17 °C). It is 66 mm wide, so it overhangs the output inductors (≤ 7.0 mm tall): spacer bar becomes **8 mm** (base at ≈ 9.7 mm). 2200 µF caps and the fan stay outside its footprint. TI ATS-TI10P-519 data (2.2 °C/W at 1 m/s) used as a cross-check | Thermal performance | Pick an extrusion with RSA ≤ 2.5 °C/W at the fan's airflow; test with pink noise at "loud" and read the TAS5830 temperature warnings | [U] |
| 6 | Inside-case ambient 70 °C assumed | Sets the heatsink target | Log temperatures in the car in summer | [U] |
| 7 | **Resolved:** SamYoung NXA50V2200M18×35.5 (C165650): 7.5 mm pitch, 18 × 35.5 mm, 17 mΩ, 3.68 A ripple at 100 kHz, 10 000 h at 105 °C (LCSC listing) | — | — | [S distributor] |
| 8 | **Resolved:** TAS5830 DAD0032A is "PowerPAD TSSOP – 1.15 mm max height" (datasheet package drawing) [S]; 0805 X7R caps are ≈ 1.25 mm typical (up to ≈ 1.45 mm for 10 µF) [U, generic] → caps can stand taller than the chip, so the 3 mm spacer bar is required ✔ | — | — | [S] |
| 9 | **Answered:** TAS5830DADR at DigiKey $3.33 (1), $2.50 (10) — listed as a new product; not at LCSC → order 5 (4 + spare) from DigiKey | — | — | [S search summary] |
| 10 | **Resolved:** PCM5122 DVDD 13 mA + AVDD/CPVDD 11–24 mA (§7.5) → ≤ 37 mA; LDO total ≈ 96 + 37 + 5 = 138 mA, 0.30 W at 5.5 V in ✔ | — | — | [S] |
| 11 | **Resolved:** KANGNEX WJ15EDGK-3.81-04P plug (C7244): 16–28 AWG, 1.5 mm², 8 A, 300 V, M2 screws → 1.0 mm² door wire fits ✔ | — | — | [S distributor] |
| 12 | **Answered:** fan = Noctua NF-A6x15 PWM (60 × 60 × 15 mm, 12 V, 4-pin PWM, 0.085 A / 1.02 W max, 20.1 m³/h, 1.79 mm H₂O) [S, Noctua datasheet via search summary; PDF blocked]. 0 rpm at 0 % PWM is stated only for the 5 V variant [S], so the 12 V fan keeps a minimum speed — acceptable (quiet), or switch its 12 V with a P-FET later. 0.085 A ≪ MB2 F3 0.30 A hold ✔. 20 m³/h through ≈ 40 × 25 mm of fins is ≈ 5 m/s free-air, so ≥ 1 m/s at the heatsink is realistic [I] | — | — | [S]/[I] |
| 13 | **Closed:** not needed, because the Quadlock is replaced by an adapter harness made from the harvested plug. Originally: Quadlock housing width not measured | Size of the rear-right keep-out | Measure the stock Quadlock footprint | [U] |
| 14 | **Answered:** besides TI's filter (10 µH + 0.68 µF), the TAS5830 provides spread spectrum (§6.4.3.1, RAMP_SS_CTRL0/1 at 0x6B/0x6C, e.g. 0x6B = 0x03, 0x6C = 0x03 → 48 kHz triangle) and multi-device PWM phase staggering (§6.4.3.3, RAMP_PHASE_CTRL 0x6A = 0x03/0x07/0x0B/0x0F for U1–U4, synchronised by halting I²S, setting Hi-Z, then restarting I²S — no extra GPIO). Firmware requirement: enable both. Car EMC still untested | — | test with the car radio/DAB on | [S]/[I] |
| 15 | INMP441 breakout pin order varies | Cable | Make the cable to suit the bought module | [U] |
| 16 | The docs assign `GPIO 4` to CAN RX on the final PCB but the dev boards don't break it out; this board avoids GPIO4 entirely | consistency | none here; Faceplate design handles CAN RX | [S docs] |

## Part research and sources

One subsection per part or topic, with the datasheet sections and distributor pages the values above come from.

### Main board 1 — regulator, inductors and connectors


#### TI TLV76133DCYR — 3.3 V LDO for the TAS5830 DVDD and the PCM5122
Datasheet: https://www.ti.com/lit/ds/symlink/tlv761.pdf — SBVS349D, May 2025. [S]
| Item | Value | Where |
|---|---|---|
| Package DCY SOT-223-4 | 1 GND, 2 OUT (and tab), 3 IN | Table 4-1 (p.3) |
| VIN | 2.5–18 V recommended (16 V headline) | §5.3 |
| IOUT | 1 A (VIN ≥ 3 V) | §5.3 |
| COUT | 1–220 µF, ESR 2–500 mΩ; ≥ 0.47 µF effective | §5.3 |
| CIN | 1 µF recommended (≥ 0.47 µF effective) | §5.3 |
| Dropout | 0.9 typ / 1.6 max V at 1 A | §5.5 |
| RθJA | 95.4 °C/W (SOT-223) | §5.4 |
| TSD | 180 °C shutdown, 160 °C reset | §5.5 |
| Accuracy / PSRR | 1 %; 60 dB at 1 kHz (search summary of TI page) | ti.com/product/TLV761 [S, secondary] |
Why not the TLV75533 (LCSC C404027): its 5.5 V maximum input equals the top of the 5V_DIG tolerance (5.15–5.50 V) [S, search summary; I].

#### TAI-TECH TMPC1265HP-100MG-D — 10 µH output-filter inductor (×16)
LCSC C305223: https://www.lcsc.com/product-detail/C305223.html (via search summary, 2026-12-01) [S, distributor]
10 µH ±20 %, rated 10 A, saturation 15.5 A, DCR 13.2 mΩ, 12.5 × 12.5 mm class (1265). TAS5830 over-current trip 8.5 A max → inductor stays below saturation [I]. TI's test filter is 10 µH + 0.68 µF [S].
Second source seen: Shun Xiang Nuo SMMS1060-100M (10 µH, 12 A sat, 7.5 A, 20 mΩ, 11.6 × 10.5 mm, LCSC C53413726) [S, distributor summary].

#### Speaker connectors — KANGNEX WJ15EDGRC-3.81-04P (board header) + matching plug
LCSC C7245: https://www.lcsc.com/product-detail/C7245.html [S, distributor summary]
3.81 mm pitch pluggable terminal block, 4 pins, 8 A, 300 V, −40…105 °C, right-angle closed socket. Mating screw plug: WJ15EDGK-3.81-04P (C7244). [S/U]
Per channel peak 5.7 A at 65 W / 4 Ω [S docs] < 8 A ✔. Wire 1.0 mm² door wiring [S docs]; 3.81 mm plugs take up to ≈ 1.5 mm² [U].

#### RCA jacks — Same Sky RCJ-01x (from docs)
`docs/hardware/baseboard-pcb.md`: right-angle through-hole, 1 A at 12 V, datasheet https://www.sameskydevices.com/product/resource/rcj-01.pdf [S, docs]. Exact variant (RCJ-011/012…) colour code not chosen [U].

#### Microphone — INMP441 module header
docs/hardware/audio-dsp.md: INMP441 I²S MEMS microphone on ESP32 #1 I2S1 (GPIO 32/33/35) [S, secondary]. The prototype carries a 6-pin 2.54 mm header for a common INMP441 breakout (VDD, GND, SD, SCK, WS, L/R) [I]; breakout pin order varies by vendor [U].

#### Heatsink reference — ATS-TI10P-519-C1-R3 (TI's recommended TAS5830 heatsink) [S], read
Source: ATS datasheet hosted on TI E2E: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/6/ATS_2D00_TI10P_2D00_519_2D00_C1_2D00_R3.pdf (rendered as an image).
- 78 × 36 × 35.6 mm, AL-6063 black anodised, two M3 threaded holes 36.8 mm apart, 6 mm deep. The base drawing shows a raised contact land (steps of 1.00 / 1.60 mm), i.e. the base is relieved around the chip contact — the same idea as the spacer bar in this design.
- Thermal resistance, unducted: 2.2 °C/W at 1.0 m/s, 1.9 at 1.5, 1.6 at 2.0, 1.5 at 2.5, 1.4 at 3.0, 1.3 at 3.5, 1.2 °C/W at 4.0 m/s; ducted 1.6 °C/W at 1.0 m/s.
#### Consequence [I]
The 4.1 °C/W target at 11 W (schematic-plan §10) is met by a single extrusion of this size or larger at ≥ 1 m/s. A 100 × 40 × 25 mm part spanning all four chips at the fan's airflow should land around 1.5–2.5 °C/W (scaled from this curve), so the plan holds. Fallback if the single-heatsink rule is relaxed: two ATS-TI10P-519-C1-R3 (78 mm long, each spanning two chips at 27 mm pitch) — 5.5 W each → ≈ 12 °C rise at 1 m/s.

### TI PCM5122 — subwoofer line-out DAC


Datasheet: https://www.ti.com/lit/ds/symlink/pcm5122.pdf — SLAS763C, revised October 2018.

#### Pinout, TSSOP-28 (PW), I²C mode [S] (§6.1 p.5–6)
| Pin | Name | Pin | Name |
|---|---|---|---|
| 1 | CPVDD (3.3 V) | 15 | GPIO3 |
| 2 | CAPP | 16 | ADR2 |
| 3 | CPGND | 17 | MODE1 |
| 4 | CAPM | 18 | MODE2 |
| 5 | VNEG (−3.3 V decouple) | 19 | GPIO6 |
| 6 | OUTL | 20 | SCK |
| 7 | OUTR | 21 | BCK |
| 8 | AVDD (3.3 V) | 22 | DIN |
| 9 | AGND | 23 | LRCK |
| 10 | VCOM (default VREF mode: tie to GND) | 24 | ADR1 |
| 11 | SDA | 25 | XSMT (soft mute low / un-mute high) |
| 12 | SCL | 26 | LDOO (1.8 V decouple) |
| 13 | GPIO5 | 27 | DGND |
| 14 | GPIO4 | 28 | DVDD (3.3 V or 1.8 V) |
Mode: MODE1 = Low, MODE2 = High → I²C mode [S].

#### I²C address [S] (Table 39, §8.4.1.1.2.1)
7-bit = 1 0 0 1 1 ADR2 ADR1 → **0x4C (ADR2 = ADR1 = 0), 0x4D, 0x4E, 0x4F**. "A maximum of four devices … range of 0x98, 0x9A, 0x9C and 0x9E" (8-bit form).
**Earlier drift, now fixed:** the docs gave the PCM5122 address as **0x4A, which the chip cannot have**. This design uses 0x4C, and the docs were corrected on 2026-12-01.

#### Ratings [S] (§7.1)
AVDD, CPVDD, DVDD abs max 3.9 V; digital inputs 3.9 V at DVDD 3.3 V.

#### Clocking [S] (§8.3.6.3, Table 33)
3-wire I²S with SCK held at ground: the PLL generates the system clock from BCK. In software (I²C) mode "the user must set all the PLL registers and clock divider registers for referencing BCK". BCK per LRCK: 32 fS or 64 fS; at 44.1 kHz 1.4112 / 2.8224 MHz, at 48 kHz 1.536 / 3.072 MHz. A clock halt or error puts the DAC in standby.

#### Reference circuit, Figure 75 (p.58), read from the rendered page [S]
- AVDD and CPVDD: 0.1 µF + 10 µF each; DVDD 0.1 µF + 10 µF; LDOO 0.1 µF (+10 µF shown); VNEG 2.2 µF 25 V; CAPP–CAPM 2.2 µF 25 V.
- Line outputs: 470 Ω series + 2.2 nF 50 V to AGND on each output.
- 2.1 VRMS ground-centred output (no DC blocking cap needed) [S, docs/hardware/audio-dsp.md].

#### Use [I]
- Only one output needed for the sub, but both OUTL/OUTR go to the two RCA jacks (stereo sub amp inputs, or L/R for a future bridged sub amp).
- SCK (pin 20) tied to DGND; BCK/LRCK/DIN on the shared I²S bus.
- XSMT driven by the same `AMP_PDN` line as the TAS5830 PDN pins → muted whenever the amplifiers are down.

### TI TAS5830 — stereo Class-D amplifier with DSP (×4)


Datasheet: https://www.ti.com/lit/ds/symlink/tas5830.pdf — SLASFD8, May 2025. EVM: https://www.ti.com/tool/TAS5830EVM (user guide SLAU965, not read).

#### Pinout, DAD HTSSOP-32 pad-up, **software (I²C) mode** [S] (Table 4-1, p.4)
| Pin | Name | Pin | Name |
|---|---|---|---|
| 1 | AGND | 32 | PVDD |
| 2 | AVDD (internal 5 V LDO, decouple only) | 31 | PVDD |
| 3 | GVDD (gate-drive LDO, decouple only) | 30 | OUT_B+ |
| 4 | PDN (active-low power down) | 29 | BST_B+ |
| 5 | SCL | 28 | PGND |
| 6 | SDA | 27 | PGND |
| 7 | SDIN | 26 | OUT_B− |
| 8 | BCLK | 25 | BST_B− |
| 9 | LRCLK | 24 | BST_A− |
| 10 | GPIO2 (open drain or push-pull, register 0x60/0x62) | 23 | OUT_A− |
| 11 | GPIO1 (register 0x60/0x61) — Class-H `PWM_CTRL` per docs, unused | 22 | PGND |
| 12 | GPIO0 (register 0x60/0x63) | 21 | PGND |
| 13 | ADR (resistor to GND sets address; in hardware mode this pin is HW_MODE tied to DVDD) | 20 | BST_A+ |
| 14 | VR_DIG (internal 1.5 V, decouple only) | 19 | OUT_A+ |
| 15 | DVDD (3.3 V or 1.8 V) | 18 | PVDD |
| 16 | DGND | 17 | PVDD |
| PowerPAD (top) | ground — "connect to grounded heat sink" | | |
Mode select [S] (Table 4-2): HW_MODE (pin 13) "Connect to DVDD directly to ensure device enter into Hardware Control Mode" → with an ADR resistor to GND the chip is in software mode [I].

#### I²C address (Table 6-5, §6.4.7.3 p.40) [S]
| ADR | 7-bit address |
|---|---|
| 0 Ω to GND | 1100 000 = 0x60 |
| 1 kΩ to GND | 0x61 |
| 4.7 kΩ to GND | 0x62 |
| 15 kΩ to GND | 0x63 |
| 33 kΩ to DVDD | 0x64 |
| 6.8 kΩ to DVDD | 0x65 |

#### Ratings [S] (§5.1, §5.3, p.7)
| Item | Value |
|---|---|
| DVDD abs max | −0.3 to 3.9 V |
| PVDD abs max | −0.3 to 35 V |
| Digital inputs abs max | −0.5 to DVDD + 0.5 V |
| Speaker output pins abs max | −0.3 to 32 V |
| TA / TJ | −40…85 °C / −40…150 °C |
| PVDD recommended | 4.5–30 V |
| DVDD recommended | 1.62–3.63 V |
| Min load | 3.2 Ω BTL, 1.6 Ω PBTL |
| **VIH digital inputs** | **≥ 0.9 × DVDD**; VIL ≤ 0.1 × DVDD |
| Min LC-filter inductance under short circuit | 1 µH |
| Thermal | RθJA(top) 60.2 °C/W (JEDEC 4-layer, no heatsink); RθJC(top) 1.2 °C/W; ψJT 0.7 °C/W |

#### Electrical [S] (§5.5 p.8)
| Item | Value |
|---|---|
| Test conditions | 1SPW, LC filter 10 µH + 0.68 µF, FSW 384 kHz |
| I²C | up to 400 kHz fast / 1 MHz; 400 pF per line |
| Serial audio | fS 32–192 kHz; SCLK 32–64 × fS; SCLK ≤ 24.576 MHz; duty 40–60 %. No MCLK pin (PLL from BCLK) |
| DVDD current | 24 mA play (full DSP); 1 mA sleep; 18 µA shutdown |
| PVDD current | 35 mA play no load at 24 V; 11 mA Hi-Z; 7.5 mA sleep; 10 µA deep sleep / shutdown |
| Turn-off / wake | 4.35 ms; 2.3–2.4 ms from (deep) sleep |
| FSW options (software mode) | 384 / 480 / 576 / 768 kHz |
| Over-current threshold | 7.5 / 8 / 8.5 A speaker current after the LC filter (docs/hardware/audio-dsp.md, §5.5) |

#### Reference circuit, Figure 8-1 (stereo BTL, p.96) [S]
- PVDD at each of the two pin pairs: 0.1 µF + 22 µF + 390 µF.
- BST caps 0.47 µF (×4).
- Output filter per leg: 10 µH series + 0.68 µF to GND.
- DVDD: 1 µF + 0.1 µF + 4.7 µF; AVDD, GVDD, VR_DIG: 1 µF each (decouple only).
- Supplies: no power-up sequence required (§8.2).
- Layout: PVDD small bypass caps "must be placed as close to the PVDD pins as possible … no further away … than what is shown in the example layouts" or ringing can exceed abs max (§8.3.1.2). Heatsink required; TI recommends ATS-TI10P-519-C1-R3 (§8.3.1.3).

#### Design consequences [I]
- **VIH = 0.9 × DVDD = 2.97 V at 3.3 V.** The ESP32 GPIO high level must exceed that. ESP32 outputs sit close to its own 3.3 V at the tiny I²S input loads, but its datasheet only guarantees 0.8 × VDD at 40 mA. DVDD and the ESP32 3.3 V come from different regulators (MB1 LDO vs dev-board AMS1117). Keep both nominal 3.3 V; measure the margin on the bench (the open points).
- DVDD must be 3.3 V (not 1.8 V) because inputs are limited to DVDD + 0.5 V and the ESP32 drives 3.3 V.

#### TAS5830EVM user guide (SLAU965, May 2025), BOM §3.3 — read 2026-12-01 [S]
Source: https://www.ti.com/lit/ug/slau965/slau965.pdf.
| EVM part | Value / part | Compared with this design |
|---|---|---|
| L1–L4 (output filter) | 10 µH Würth **7447709100**, shielded drum core, 7.1 A, 12.94 mΩ | ours: TMPC1265HP-100MG-D 10 µH, 10 A rated, 15.5 A sat, 13.2 mΩ — equal DCR, more current margin ✔; Würth 7447709100 is a good second source |
| C1, C10, C13, C21 (filter caps) | 0.68 µF 50 V X7R **0805** (TDK CGA4J3X7R1H684M125) | ours 0.68 µF 50 V X7R 1206 ✔ (0805 also fine) |
| C8, C9 (PVDD bulk) | 2 × 390 µF 35 V aluminium, 0.08 Ω | ours: 1 × 2200 µF 50 V, 17 mΩ per chip ✔ |
| C2, C3, C6, C7 (PVDD ceramics) | 4 × 10 µF 35 V X5R 0805 | ours 4 × 10 µF 50 V X7R 1210 ✔ |
| C4, C5 (PVDD HF) | 2 × 0.1 µF 50 V | ours ✔ |
| C14, C16, C18, C20 (bootstrap) | 0.47 µF 50 V X7R | ours ✔ |
| H1 | heatsink ATS-TI1OP-519-C1-R3 (vertical) | ours: shared extrusion on a spacer bar (my design) |

### Vishay SI2309CDS — fan power switch (added in the netlist review)

Sources: Vishay product page https://www.vishay.com/en/product/68980/ and DigiKey SI2309CDS-T1-GE3 https://www.digikey.com/en/products/detail/vishay-siliconix/SI2309CDS-T1-GE3/2622030 [S].

| Item | Value |
|---|---|
| Type | P-channel MOSFET, SOT-23 |
| VDS | −60 V |
| VGS | ±20 V |
| RDS(on) | 0.345 Ω at VGS = −10 V; 0.450 Ω at −4.5 V |
| ID | −1.6 A (−1.4 A at −4.5 V) |
| Pins | 1 gate, 2 source, 3 drain |

Design use [I]: source on the `12V_AUX` fan feed, drain to the fan header. A 10 kΩ / 10 kΩ divider from source to the 2N7002 driver sets |VGS| to half the rail, 6 V at 12 V and 13.7 V at the 27.3 V overvoltage lockout, inside the ±20 V rating. The fan draws 0.085 A, so the loss is negligible. A −60 V part is used because the 12 V aux feed can briefly exceed what a 30 V part allows.

### Diodes on the amplifier fault line (added in the netlist review)

The TAS5830 datasheet says GPIO0 "can be configured to be open drain output or push-pull output", but the register map extracted for this design does not show where that option is set [S, TAS5830 SLASFD8 pin table; register map]. To make the shared fault line safe either way, the four GPIO0 outputs join `AMP_FAULT` through two BAT54A dual Schottky diodes (common anode on the line, one cathode per amplifier). A low output pulls the line to about 0.3–0.4 V, well under the ESP32's 0.8 V input-low limit [S, ESP32 datasheet table 5-3]; a high output is blocked by its diode [I].
