# Main board 2 (power board): design notes

[Index](../../INDEX.md) · [Prototype PCBs](../prototype-pcbs.md) · Summary page: [Power board](../power-board.md) · [Cables and harnesses](cables-and-harnesses.md) · [Design review](design-review.md)

These are the full engineering notes behind the summary page: requirements, every calculation, the net list, the complete parts list, the detailed layout notes, the decision log, the open points as they stood when the design was finished, and the research on each part with its sources. They were written while the design was done on 2026-12-01 and corrected to the reviewed netlists in [`pcb/netlists/`](../../../pcb/netlists/). Where this page and the summary page disagree, the summary page and the netlist are current. Evidence labels as in the rest of the docs: `[S]` sourced, `[I]` inferred, `[U]` unverified, `[M]` measured.

## Requirements


Status: design finished on 2026-12-01. Settled inputs come from [Power](../power.md), [Baseboard and final PCB](../baseboard-pcb.md) and [Decisions](../../decisions.md); everything chosen while designing the board is listed in the decision log below.

#### What the board does
Main board 2 takes the car battery straight from an XT60, protects everything behind it, and makes every supply the other two prototype boards need:

1. Reverse-battery protection (LM74700-Q1 ideal diode).
2. Inrush limiting, undervoltage and overvoltage lockout, and a latching circuit breaker (LM5069-1).
3. Load-dump and transient clamping (SMBJ33CA at the input, SMBJ33A or SM8S33AHM3 behind the reverse FET).
4. An LC filter that keeps the boost ripple off the car's 12 V line.
5. The amplifier rail: a two-phase interleaved LM5122 boost, 24–28 V set by an ESP32 PWM signal, default 26 V, 108 W continuous design point, with an independent Zener cutoff at 29.75 V nominal.
6. The 5 V logic rail: LM2576HV-ADJ at 5.31 V, switched on only when the Faceplate board pulls `ENABLE` low.
7. A µA-class always-on 3.3 V supply and an always-on, current-limited 12 V feed for the wake circuit on the Faceplate board.
8. A protected switched 12 V `AMP_REMOTE` output for the external subwoofer amplifier.
9. Fused 12 V auxiliary feeds for the Faceplate board (LED backlight `J1-5`, `B2` antenna output) and for the Main board 1 fan.

#### Electrical requirements
| Item | Requirement | Source |
|---|---|---|
| Input | 12 V battery via XT60PW-M, 2.5 mm² wire, 20 A fuse near the battery | docs power.md [S/I] |
| Normal operating input | 9–16 V; tolerate 18 V for 60 min (regulator failure) and 24 V for 60 s (jump start) | ISO 16750-2 values in docs [S] |
| Operation stops | below about 8 V (LM5069 UVLO 7.96 V falling, POR 8.4–9 V) and above about 27.3 V (LM5069 OVLO) | this design [I] |
| Transients | load dump clamped by TVS: VBR ≥ 35 V, VC 53.3 V; every part upstream of the hot-swap FET rated ≥ 60 V | docs power.md [S] |
| Reverse battery | −16 V continuous without damage, zero reverse current | LM74700-Q1 [S] |
| Amplifier rail | 24–28 V software-adjustable, default 26 V, falls back to 24 V if the PWM input floats; 108 W continuous design point (4.15 A at 26 V); hardware cutoff at 29.75 V nominal (28.7–30.4 V) | docs power.md [S/I] |
| Amplifier rail must never exceed | 30.5 V typ TAS5830 PVDD overvoltage mute; 35 V abs max | TAS5830 [S] |
| 5 V rail | 5.31 V nominal (5.15–5.50 V over FB tolerance), 2 A design load; off when parked | docs + this design |
| 3V3_AON | 3.3 V, ≤ 5 mA, always on, ≤ 15 µA quiescent | this design |
| V12_AON | battery after the reverse FET body diode, 1 kΩ current limit, always on | this design |
| AMP_REMOTE | switched 12 V, short-circuit protected (BTS4140N, 0.7–1.2 A limit) | docs power.md "high-side load switch" |
| Parked current (this board) | target: whole system < 1 mA; this board alone ≈ 0.56 mA typical, ≈ 0.73 mA worst case, dominated by the LM5069 (see the open points below) | docs power.md [U] target |

#### Inputs and outputs (connectors)
| Ref | Connector | To | Signals |
|---|---|---|---|
| J1 | Amass XT60PW-M | Battery feed | +12 V (`VBAT`), GND |
| J2 | Molex Mini-Fit Jr. 5566-04A, 2×2 | Main board 1 power | `VAMP` ×2, `PGND` ×2 |
| J3 | Molex Micro-Fit 3.0 43045-0812, 2×4 | Main board 1 signals | `5V_DIG`, `12V_AUX_MB1`, `GND` ×2, `VSET_PWM`, `BOOST_EN`, `PGOOD`, `REMOTE_EN` |
| J4 | Molex Micro-Fit 3.0 43045-0812, 2×4 | Faceplate board | `5V_DIG`, `12V_AUX_FP`, `V12_AON`, `3V3_AON`, `ENABLE`, `GND` ×2, spare |
| J5 | 2-pin pluggable screw terminal, 5.08 mm | Subwoofer amplifier | `AMP_REMOTE`, `GND` |
| TP | Test points | Bench | `VBAT`, `V_RP`, `12V_PROT`, `12V_BIN`, `VAMP`, `5V_DIG`, `3V3_AON`, `PGOOD`, `FB`, `SW1`, `SW2`, `GND` |

Pin-by-pin tables are in section 10 of the schematic plan below.

#### Control interface
| Signal | Direction | Level | Meaning |
|---|---|---|---|
| `ENABLE` | from Faceplate board | open-drain, pulled up on this board to `V_RP` (up to 53 V during a clamp) through 1.1 MΩ | low = system on (LM5069 enabled, LM2576 on). Unplugged cable = off |
| `BOOST_EN` | from ESP32 #1 (Main board 1) | 3.3 V CMOS, 100 kΩ pull-down here | high = boost runs. Floating or ESP32 reset = boost off, amplifier rail ≈ battery |
| `VSET_PWM` | from ESP32 #1 | 3.3 V PWM, ≥ 10 kHz | duty sets the rail: 0 % → 28.1 V, ≈ 18 % → 26 V, 100 % → 16.9 V, floating → 24 V |
| `REMOTE_EN` | from ESP32 #1 | 3.3 V CMOS, 100 kΩ pull-down here | high = `AMP_REMOTE` on |
| `PGOOD` | to ESP32 #1 | open-drain (LM5069 PGD), pull-up on Main board 1 to 3.3 V | high = hot-swap FET fully on |

#### Mechanical
Main board 2 is a separate prototype board; its size is set by the parts, not by the stock outline. Target 150 × 60 mm (stacks above the front strip of Main board 1 on 55 mm standoffs, clear of the heatsink), four layers (inner layer 2 a solid ground plane), 2 oz outer copper if JLCPCB offers it on four layers [U], otherwise 1 oz with the high-current paths duplicated on inner layer 3, four M3 holes at the corners, so it can sit flat on the cavity floor next to Main board 1 or stand on spacers above it. See the layout notes.

## Block diagram, rails and sequencing


All currents are design values [I] from the schematic plan below. Net names in `code`.

```mermaid
flowchart LR
  BAT["Battery +\n20 A fuse, 2.5 mm²"] --> J1["J1 XT60PW-M"]
  J1 -->|VBAT| D1["D1 SMBJ33CA\nbidirectional"]
  J1 -->|VBAT| RP["Q1 CSD19536KTT\n+ U1 LM74700-Q1\nreverse protection"]
  RP -->|V_RP| D3["D3 SMBJ33A / SM8S33AHM3\nadded upstream TVS"]
  HS -->|12V_PROT| D2["D2 SMBJ33A / SM8S33AHM3\nsettled load-dump TVS"]
  RP -->|V_RP| HS["RS1 3 mΩ + Q2 CSD19536KTT\nU2 LM5069-1 hot-swap\nUV 8.96 V / OV 27.3 V\nPLIM 50 W, ILIM ≥ 16 A"]
  RP -->|V_RP| AON["U5 TPS7A1601 (not fitted)\n3V3_AON ≤ 5 mA"]
  RP -->|V_RP via 1 kΩ| V12AON["V12_AON"]
  HS -->|12V_PROT, ≤ 16 A| LF["L1 1 µH LC filter"]
  LF -->|12V_BIN| BST["U3 LM5122 master + U4 LM5122 slave\n2 × (22 µH, 7 mΩ, 2 × IPD048N06L3)\n250 kHz per phase, 180° apart"]
  BST -->|VAMP 24–28 V, 4.15 A @ 26 V| F1["F1 15 A mini blade"] --> J2["J2 Mini-Fit Jr. 2×2\nto Main board 1"]
  HS -->|12V_PROT| BUCK["U6 LM2576HV-ADJ\n5.31 V, 2 A"]
  BUCK -->|5V_DIG| J3["J3 Micro-Fit 2×4 to Main board 1"]
  BUCK -->|5V_DIG| J4["J4 Micro-Fit 2×4 to Faceplate"]
  HS -->|12V_PROT| RMT["U7 BTS4140N\nAMP_REMOTE"] --> J5["J5 screw terminal"]
  HS -->|12V_PROT via F2/F3 PTC| AUX["12V_AUX_FP 2 A\n12V_AUX_MB1 0.3 A"]
  AON --> J4
  V12AON --> J4
  AUX --> J3
  AUX --> J4
  J4 -->|ENABLE, open drain| CTL["Q3 PNP: LM5069 UVLO divider supply\nD6: LM2576 ON/OFF pull-down"]
  CTL --> HS
  CTL --> BUCK
  J3 -->|BOOST_EN, VSET_PWM, REMOTE_EN| BST
  HS -->|PGOOD| J3
  BST -.->|OVP: Zener 12 V + NPN on UVLO, trips ≈ 29.75 V| BST
```

#### Rails
| Net | Source | Voltage | Max current | Consumers |
|---|---|---|---|---|
| `VBAT` | XT60 | 9–16 V (transients clamped at 53.3 V) | 16 A | D1, U1/Q1 |
| `V_RP` | reverse FET Q1 (body diode while parked) | VBAT − 20…50 mV (−0.7 V parked) | 16 A | U2/RS1/Q2, D2, U5, V12_AON, Q3 |
| `12V_PROT` | hot-swap Q2 | V_RP − ≈ 70 mV | 16 A | L1, U6, U7, F2, F3, bleeder |
| `12V_BIN` | after L1 | ≈ 12V_PROT | 13.6 A at 8.7 V | U3, U4 power stages |
| `VAMP` | boost | 24–28 V (16.9 V at 100 % PWM, ≈ VBAT when boost is off) | 4.15 A cont. at 26 V, 108 W | Main board 1 TAS5830 ×4 |
| `5V_DIG` | U6 | 5.31 V | 2 A | ESP32 dev boards (after their own Schottky), MB1 3.3 V LDO |
| `3V3_AON` | U5 | 3.32 V | 5 mA | Faceplate wake logic |
| `V12_AON` | V_RP via 1 kΩ | ≈ VBAT | ≈ 1 mA | TCAN1043 VSUP on Faceplate |
| `12V_AUX_FP` | 12V_PROT via PTC F2 | 12V_PROT | 2 A hold (MF-R200) | J1-5 LED rail (TPS1H100-Q1, 1.5 A limit), B2 output (TPS1H000-Q1, 0.30 A limit) |
| `12V_AUX_MB1` | 12V_PROT via PTC F3 | 12V_PROT | 0.3 A hold | fan |

#### Sequencing
1. XT60 plugged in: D1/D2 clamp, Q1 body diode conducts, U5 starts (3V3_AON), `V12_AON` live. U2 disabled (Q3 off, UVLO = 0 V). Board draws ≈ 0.56 mA.
2. Faceplate pulls `ENABLE` low: Q3 powers the UVLO/OVLO divider → U2 starts the inrush ramp (≈ 29 ms at 16 V into ≈ 11 mF). D6 pulls U6 ON/OFF low → 5 V rail up.
3. `12V_PROT` > 2.6 V → U1 EN high → Q1 enhanced after its charge pump fills VCAP (≈ 9 ms).
4. U2 PGD goes high when Q2 VDS < 1.25 V → releases the LM5122 UVLO hold-down.
5. ESP32 #1 boots, sets `VSET_PWM`, raises `BOOST_EN` → both LM5122 soft-start (1 µF, ≈ 65 ms at 12 V) to the set rail.
6. Shutdown: ESP32 #1 drops `BOOST_EN` and `REMOTE_EN`, then the Faceplate releases `ENABLE` → U2 off, U6 off.

## Schematic plan and calculations


Every value below carries its calculation. Datasheet facts are in `` with section and page numbers; this file only repeats the numbers it uses. Labels: [S] sourced, [I] inferred (my calculation or judgement), [U] unverified.

Reference designators are this board's own. Net names are in `code`. Passives are 0805 unless stated (hand-assembly rule); power resistors 1206/2010/2512 as noted.

---

#### 1. Input: XT60, input TVS and reverse protection

##### 1.1 Connector J1 — Amass XT60PW-M (right-angle male PCB socket, LCSC C98732)
| J1 pin | Net |
|---|---|
| + | `VBAT` |
| − | `GND` (star point of the whole board, see the layout notes below) |

Rating 30 A design value [S, docs/hardware/baseboard-pcb.md]; worst-case load 16 A [I, §2.3].

##### 1.2 Input capacitors and D1
- C1, C2 = 100 nF 100 V X7R (1206) and C3 = 1 µF 100 V X7R (1210) from `VBAT` to `GND`, right at J1. The LM74700-Q1 needs ≥ 22 nF on ANODE [S, the LM74700-Q1 notes §6.3]. No electrolytic ahead of the hot-swap, so plugging in sparks as little as possible [I].
- **D1 = SMBJ33CA** (bidirectional, SMB) `VBAT`–`GND`. VBR 36.7–40.6 V, VC 53.3 V at 11.3 A, 600 W [S, the TVS notes]. Bidirectional because a unidirectional TVS at this point would forward-conduct on a reversed battery and blow the 20 A fuse; TI shows exactly this part here [S, LM74700-Q1 Fig 10-2].

##### 1.3 U1 LM74700-Q1 (SOT-23-6, DBV) + Q1 CSD19536KTT (D2PAK)
Q1 source = `VBAT` (battery side), Q1 drain = `V_RP` (load side), so its body diode conducts forward even when U1 is off.

| U1 pin | Name | Connects to | Why |
|---|---|---|---|
| 1 | VCAP | C4 = 0.22 µF 25 V X7R to pin 6 (ANODE) | ≥ 10 × Ciss(Q1) = 10 × 9.25 nF = 92.5 nF → 0.22 µF [S rule, I value] |
| 2 | GND | `GND` | |
| 3 | EN | R1 = 100 kΩ from `12V_PROT` | U1 runs only when the hot-swap output is up; parked current 0.9 µA instead of 80–130 µA [S values, I idea] |
| 4 | CATHODE | `V_RP` (Q1 drain) + C5 = 100 nF 100 V | ≥ 0.1 µF on CATHODE [S] |
| 5 | GATE | Q1 gate (direct, short trace) | |
| 6 | ANODE | `VBAT` (Q1 source) | |

Checks [I]:
- Q1 RDS(on) guide range at 10 A nominal: 20 mV/10 A = 2 mΩ ≤ RDS ≤ 50 mV/10 A = 5 mΩ. CSD19536KTT 2.0 typ / 2.4 max mΩ ✔.
- Loss at 16 A worst case: 16² × 2.4 mΩ × 1.3 = 0.80 W; at 11 A typical: 0.38 W. D2PAK on a 2 oz pour ✔.
- EN thresholds: high ≥ 2.6 V max — `12V_PROT` ≥ 8 V whenever U2 is on ✔; low ≤ 0.5 V min — parked `12V_PROT` sits at ≈ 0.28 V because of the bleeder R40 (§3.6) ✔. EN abs max 65 V ≥ 53.3 V ✔.
- Reverse transient: Q1 sees VC(D1) + V(C_out) ≤ 53.3 + 16 = 69 V against 100 V BVDSS ✔ (TI's 60 V − 16 V rule is for a 60 V FET).

##### 1.4 D2 / D3 — main load-dump TVS (settled position kept, plus an upstream option)
- **D2 — settled position, after the LM5069 on `12V_PROT`** (docs/hardware/power.md chain: LM74700 → LM5069 → TVS → LC). Dual footprint **SMBJ33A** (SMB, fitted) and **SM8S33AHM3** (DO-218AB, fitted in the car if the alternator might be unclamped), cathode on `12V_PROT` [S, the TVS notes]. Fitted by default, because the docs settle it.
- **D3 — added option, on `V_RP` (after the LM74700, before the LM5069)**, same dual footprint, **fitted on the first build as well** (recommended).
- C6 = 1 µF 100 V (1210) on `V_RP`.
- Why D3 is added [I]: when U2 sees OVLO (27.3 V) it opens Q2 within 11 µs [S]. From then on D2 is cut off from the surge, and the surge sits across Q2 (100 V), U2 VIN (100 V abs), U1 (65 V abs) and Q1 with only the 600 W input TVS D1 clamping it. D1 alone cannot absorb an unclamped alternator load dump. D3 puts the big clamp on the side where the surge is. This contradicts the settled order only by adding a part, so the settled D2 stays; the report proposes a docs update to name the upstream position.

---

#### 2. Hot-swap: U2 LM5069-1 (VSSOP-10) + Q2 CSD19536KTT + RS1

##### 2.1 Power path
`V_RP` → RS1 (3 mΩ) → Q2 drain; Q2 source = `12V_PROT`.

##### 2.2 Sense resistor RS1
Worst-case load at the 8.7 V corner [I]: boost input 118.7 W / 8.7 V = 13.6 A, plus 5 V buck input 2 A × 5.3 V / (0.85 × 8.7 V) = 1.4 A, plus aux 0.5 A → 15.5 A. At 12 V: 9.9 + 1.0 + 0.5 = 11.4 A.

RS1 = V_CL,min / I_LIM [S Eq. 1]. Pick RS1 = **3 mΩ** (2512, 3 W, 1 %, Kelvin pads):
- I_LIM = 48.5 / 3 = 16.2 A min, 55 / 3 = 18.3 A typ, 61.5 / 3 = 20.5 A max.
- Circuit breaker V_CB / RS = 80 / 3 = 26.7 A min, 35 A typ, 43.3 A max.
- Loss at 15.5 A: 15.5² × 3 mΩ = 0.72 W; at 11.4 A: 0.39 W.
The 16.2 A minimum is right at the 8.7 V full-power corner. Full power at 8.7 V only happens with a dying battery and the engine off; the firmware limiter should cap audio power below about 10.5 V (open points below) [I].

##### 2.3 UVLO / OVLO divider (R2 top, R3 middle, R4 bottom), supplied through Q3
Targets [I]: VUVH = 9.0 V, VUVL = 8.0 V, VOVH = 27.5 V. VOVH below the TAS5830 PVDD overvoltage mute (30.5 V typ) so that a boost in pass-through can never carry an input surge onto the amplifiers.

Equations 21–23 [S, the LM5069 notes]:
- R2 = (VUVH − VUVL) / 21 µA = 1.0 V / 21 µA = 47.6 kΩ → **47.5 kΩ**
- R4 = 2.5 V · R2 · VUVL / (VOVH · (VUVL − 2.5 V)) = 2.5 × 47.5 k × 8 / (27.5 × 5.5) = 6.28 kΩ → **6.34 kΩ**
- R3 = 2.5 V · R2 / (VUVL − 2.5 V) − R4 = 118.75 k / 5.5 − 6.34 k = 21.59 k − 6.34 k = 15.25 kΩ → **15.4 kΩ**

Check with the chosen values (1 % resistors):
- VUVH = 2.5 + R2 · (21 µA + 2.5 / (R3 + R4)) = 2.5 + 47.5 k × (21 µ + 2.5/21.74 k) = 2.5 + 47.5 k × 136.0 µ = **8.96 V**
- VUVL = 2.5 + R2 · 2.5 / (R3 + R4) = 2.5 + 47.5 k × 115.0 µ = **7.96 V**
- VOVH = 2.5 · (R2 + R3 + R4) / R4 = 2.5 × 69.24 k / 6.34 k = **27.30 V**
- VOVL = (R2 + R3) · (2.5 / R4 − 21 µA) + 2.5 = 62.9 k × (394.3 µ − 21 µ) + 2.5 = **25.98 V**
- OVLO pin at the 53.3 V TVS clamp: 53.3 × 6.34 / 69.24 = 4.88 V < 7 V abs max ✔
- Divider current when on: 14.4 V / 69.24 k = 0.21 mA. Q3 adds V_CE(sat) ≈ 0.1 V, so every threshold moves up by ≈ 0.1 V.

##### 2.4 Parked shutdown — Q3 (MMBT5401 PNP, SOT-23, −150 V)
| Q3 pin | Connects to |
|---|---|
| E | `V_RP` |
| B | R5 = 1 MΩ to E (keeps Q3 off), R6 = 100 kΩ to `ENABLE` |
| C | top of R2 (net `UV_TOP`) |

- `ENABLE` low (Faceplate pulls it down): base current (14.4 − 0.7) / 100 k = 137 µA. Needed: (0.21 mA + 21 µA) / hFE ≈ 0.23 mA / 40 = 6 µA → over-driven ×20, Q3 saturates ✔ [I; hFE from the generic MMBT5401 class, [U]].
- `ENABLE` released: R5 + R6 = 1.1 MΩ pull `ENABLE` up to `V_RP`. Q3 off, divider unpowered, UVLO = 0 V → U2 disabled (480–650 µA) and the divider draws nothing [S, I].
- Why not just pull UVLO to ground: with a 69 kΩ divider that would waste 14.4 / 47.5 k = 0.30 mA while parked [I].
- LM5069-1 latch reset: releasing `ENABLE` drops UVLO below 2.5 V, which is how a latched fault is cleared [S: "This pin can also be used for remote shutdown control"; I: latch reset by UVLO toggle, confirm on bench].
- C7 = 10 nF from `ENABLE` to `GND` at J4: noise filter for a 1.1 MΩ node, τ ≈ 11 ms [I].

##### 2.5 U2 pinout
| U2 pin | Name | Connects to | Value / reason |
|---|---|---|---|
| 1 | SENSE | RS1 low side (Kelvin), = Q2 drain | |
| 2 | VIN | RS1 high side (Kelvin) = `V_RP`; C8 = 100 nF 100 V to GND at the pin | "small ceramic bypass capacitor close to this pin" [S] |
| 3 | UVLO | R2/R3 junction | §2.3 |
| 4 | OVLO | R3/R4 junction | §2.3 |
| 5 | GND | `GND` | |
| 6 | TIMER | C9 = **1.5 µF** 16 V X7R to GND | §2.7 |
| 7 | PWR | R7 = **15.4 kΩ** to GND | §2.6 |
| 8 | PGD | net `PGOOD` → J3 pin 7, and D5 (BAS70) cathode; D5 anode on LM5122 UVLO net `BUV` | §4.6 |
| 9 | OUT | `12V_PROT` (Q2 source) | |
| 10 | GATE | R8 = 10 Ω to Q2 gate; Z1 footprint 15 V Zener G–S (DNP) | |

##### 2.6 Power limit (R7)
- Output capacitance the hot-swap must charge [I]: 12V_PROT 470 µF + 2 × 10 µF; after L1 2 × 470 µF + 8 × 10 µF; LM2576 input 100 µF; boost output 3 × 330 µF + 4 × 10 µF; Main board 1 bulk 4 × 2200 µF (charged through the boost high-side body diodes) → about **11.0 mF**.
- Pick PLIM = 50 W. Minimum-accuracy check (Eq. 7–8): V_SNS = PLIM · RS / VDS = 50 × 0.003 / 27.3 = 5.5 mV ≥ 5 mV ✔ at the highest VDS that can occur while running (OVLO).
- R7 = 1.30×10⁵ × RS × (PLIM − 1.18 mV × VDS / RS) [S Eq. 9–10]. **The sign is a minus** — the text extraction dropped it, but TI's own example only works that way: 1.3e5 × 4 mΩ × (37.5 W − 1.18 mV × 30 V / 4 mΩ) = 520 × 28.65 = 14.9 kΩ, the value TI prints (Eq. 10). With VDS = 27.3 V: 1.3e5 × 0.003 × (50 − 1.18e-3 × 27.3 / 0.003) = 390 × (50 − 10.74) = 15.31 kΩ → **15.4 kΩ** → PLIM = 15.4 k / 390 + 10.74 = **50.2 W**. (First draft used a plus sign and 23.7 kΩ, which would have set ≈ 71 W — corrected.)

##### 2.7 Fault timer (C9)
- Start time (Eq. 12): t = (C / 2) · (VIN² / PLIM + PLIM / I_LIM²). At 16 V: 5.5 mF × (256 / 50 + 50 / 18.3²) = 5.5e-3 × (5.12 + 0.15) = **29 ms**; at 14.4 V: 23 ms; at a 24 V jump start: 64 ms.
- TI rule: fault time ≥ 1.5 × start time → 44 ms → C = 44 ms × 85 µA / 4 V = 0.93 µF.
- Chosen **1.5 µF**: t_flt typ = 1.5 µ × 4 / 85 µ = 70.6 ms; minimum = 1.5 µ × 3.76 / 120 µ = 47 ms ≥ 1.6 × 29 ms ✔. Maximum = 1.5 µ × 4.16 / 51 µ = 122 ms.
- A start during a 24 V jump start (64 ms) may time out and latch; releasing and re-asserting `ENABLE` restarts it. Accepted [I].

##### 2.8 Q2 SOA check (Eq. 15–20)
- SOA at 30 V: 9 A for 10 ms, 20 A for 1 ms [S] → m = ln(20/9) / ln(10) = 0.347; I(t) = 20 A × (t / 1 ms)^−0.347.
- Worst stress: power limit for the maximum fault time, 50 W for 122 ms. I(122 ms) = 20 × 122^−0.347 = 20 / 5.29 = 3.78 A at 30 V (113 W).
- Derate for TC = 60 °C: × (175 − 60) / (175 − 25) = 0.767 → 2.9 A at 30 V = 87 W ≥ 50 W ✔. At 16 V the stress current is 50 / 16 = 3.1 A; the SOA line at 16 V is at least as high as at 30 V for the same power, so ✔ [I].
- Steady loss: 16² × 2.4 mΩ × 1.3 = 0.80 W ✔.

---

#### 3. 12 V distribution

##### 3.1 `12V_PROT` capacitors (before the LC filter)
C10 = 470 µF 50 V low-ESR aluminium (12.5 × 20 mm), C11, C12 = 10 µF 50 V X7R (1210).

##### 3.2 LC filter L1 → `12V_BIN`
- **L1 = 1.0 µH, Isat ≥ 25 A, Irms ≥ 16 A** shielded (candidate in the parts list below).
- C13, C14 = 470 µF 50 V low-ESR aluminium on `12V_BIN` (plus the per-phase ceramics in §4).
- Corner: 1 / (2π √(1 µH × 1 mF)) = 5.0 kHz. Attenuation at the 500 kHz combined ripple frequency ≈ (500 / 5)² = 10⁴ = 80 dB [I].
- Stability (Middlebrook) [I]: boost negative input impedance |Z_in| = VIN² / PIN = 9² / 118.7 = 0.68 Ω at 9 V. Filter Z0 = √(L/C) = √(1 µ / 1 m) = 0.032 Ω; with about 20 mΩ ESR, Q ≈ 1.6, peak output impedance ≈ 0.05 Ω ≪ 0.68 Ω ✔.

##### 3.3 `12V_AUX_FP` and `12V_AUX_MB1`
- F2 = Bourns **MF-R200** (2.0 A hold, 60 V radial PTC) `12V_PROT` → `12V_AUX_FP` → J4. Load: the J1-5 LED rail through the Faceplate board's TPS1H100-Q1, current-limited at 1.52 A and deliberately oversized, plus `B2` (limited at 0.30 A) [S Bourns MF-R table]. An earlier draft used the MF-R065 (0.65 A hold) when the backlight switch was a 0.2 A BTS4140N; the netlist review raised it.
- F3 = Bourns MF-R030 (0.30 A hold, 0.60 A trip, 60 V, 0.76–1.36 Ω) `12V_PROT` → `12V_AUX_MB1` → J3. Load: one 40–60 mm 12 V fan (≈ 0.1 A [U]) [S].
- PTC values from the Bourns MF-R datasheet (see the small-parts research below) [S].

##### 3.4 `V12_AON`
R9 = 1 kΩ 1206 from `V_RP` → J4. TCAN1043 VSUP draws well under 1 mA [U, to check in faceplate research]. A short on the cable draws 14 mA (0.2 W) ✔ [I].

##### 3.5 U5 TPS7A1601 (HVSSOP-8) — `3V3_AON` (not fitted on the first build)

Nothing on the Faceplate board uses `3V3_AON` (the TCAN1043H-Q1 runs from `V12_AON`), so U5, R10, R11, R12, C15 and C16 are marked DNP in the netlist; the footprint stays for later use. The design below is kept for reference.
| U5 pin | Name | Connects to |
|---|---|---|
| 8 | IN | `V_RP` via R10 = 100 Ω; C15 = 1 µF 100 V (1210) at the pin |
| 5 | EN | IN |
| 1 | OUT | `3V3_AON`; C16 = 10 µF 10 V X7R |
| 2 | FB | R11 = 1.00 MΩ to OUT, R12 = 562 kΩ to GND |
| 3 | PG | open |
| 7 | DELAY | open |
| 6 | NC | open |
| 4 / pad | GND | `GND`; pad via to GND |
VOUT = 1.193 × (1 + 1.00 / 0.562) = **3.32 V**; divider current 2.1 µA; IQ 5 / 15 µA [S].

##### 3.6 Bleeder R40
R40 = 4.7 kΩ 1206 from `12V_PROT` to GND. Disabled U2 leaks ≈ 60 µA SENSE → OUT through an internal 1 MΩ [S, LM5069 note 1]; R40 holds `12V_PROT` at 60 µA × 4.7 k = 0.28 V, so U1 EN, the LM2576 and the LM5122 UVLO all see a clean "off". Cost when running: 14.4² / 4.7 k = 44 mW (155 mW at 27 V, 1206 rated 250 mW) [I].

---

#### 4. Amplifier boost: U3 (master) + U4 (slave) LM5122, HTSSOP-20

##### 4.1 Design point
VOUT 26 V (range 16.9–28.3 V), POUT 108 W, η 91 % → PIN 118.7 W. VIN 8.7 V (start) / 9 V (min) / 12–14.4 V (typ). Two phases, 250 kHz each, 180° apart [S example, I values].

| VIN | Total input | Per phase I_in | D = 1 − VIN/26 |
|---|---|---|---|
| 8.7 V | 13.64 A | 6.82 A | 0.665 |
| 9 V | 13.19 A | 6.59 A | 0.654 |
| 12 V | 9.89 A | 4.95 A | 0.538 |
| 14.4 V | 8.24 A | 4.12 A | 0.446 |

##### 4.2 Timing — RT (master only)
**Correction:** RT = 9×10⁹ / 250 kHz = 36.0 k → **36.5 kΩ** (R43), giving 250 kHz per phase. My first reading of Table 1 ("Master1: fSYNC/2") assumed the master switches at half the RT oscillator and chose 18.0 kΩ. TI's own two-phase board, **LM5122EVM-2PH (SNVU205, 9–20 V in, 28 V out, 250 kHz per phase)**, uses **R29 = 36.5 kΩ** from the master SYNCIN/RT pin to ground [S, BOM Table 3 and control-block schematic Fig. 11]. So "fSYNC/2" refers to an external sync clock, and with a free-running RT the master switches at 9×10⁹ / RT. The slave has no RT resistor; its SYNCIN/RT pin is driven by the master SYNCOUT (Slave1 mode) [S].

##### 4.3 Inductors L2 (phase 1), L3 (phase 2) — 22 µH
Ripple ΔI = VIN / (L · f) × (1 − VIN / VOUT) [S Eq. 26 rearranged]:
- 8.7 V, 26 V: 8.7 / (22 µ × 250 k) × 0.665 = 1.582 × 0.665 = 1.05 A pp
- 12 V: 2.182 × 0.538 = 1.17 A pp → 24 % of 4.95 A (TI uses 25 %) ✔
- 13 V (VIN = VOUT/2, worst): 2.364 × 0.5 = 1.18 A pp
- With L at −20 % tolerance (17.6 µH): × 1.25 → 1.47 A pp worst.
Peak per phase at 8.7 V: 6.82 + 1.47 / 2 = **7.56 A**; at 12 V: 4.95 + 0.73 = 5.68 A.

First build: **PROD Tech PSPMAA1770-220M-CGP** (23 A sat, 12 A rated, 25 mΩ) [S, distributor], chosen because the current limit (§4.4) can reach 12.5 A, above the 10 A saturation of the originally chosen **TAI-TECH TMPA1265SP-220MN-D** (10 A sat, 8 A rated, 31 mΩ) [S, distributor], which stays the alternative; its margin to saturation at the 8.7 V corner is only 10 / 7.56 = 1.32 [I]. The board reserves 18 × 18 mm per inductor.

Copper loss at 12 V, 4.95 A: 4.95² × 31 mΩ = 0.76 W (TMPA) / 0.61 W (PSPMAA) per inductor.

##### 4.4 Current sense RS2 (phase 1), RS3 (phase 2)
TI: I_PEAK(CL) ≥ 1.2–1.5 × I_PEAK [S Eq. 28]. With 1.4 × 7.56 A = 10.6 A → RS = 75 mV / 10.6 A = 7.1 mΩ → **7 mΩ** (2512, 2 W, 1 %).
- Cycle-by-cycle limit: 65.5 / 7 = 9.4 A min, 75 / 7 = 10.7 A typ, 87.5 / 7 = 12.5 A max per phase ✔ above 7.56 A.
- Loss: 4.95² × 7 m = 0.17 W at 12 V; (10.7)² × 7 m = 0.80 W in current limit.
- If 7 mΩ is not stocked: 2 × 15 mΩ in parallel (7.5 mΩ, limit 8.7–11.7 A) [I].
- Filter: RCSFP = RCSFN = 100 Ω, CCS = 100 pF C0G across CSP–CSN at the IC [S §8.2.2.6].

##### 4.5 Slope compensation RSLOPE (each IC)
RSLOPE = L · 6×10⁹ / ((K · VOUT − VIN(MIN)) · RS · 10) [S Eq. 6], K = 1, VIN(MIN) = 9 V, using the per-phase L and RS (each controller sees its own phase) [I]:
- VOUT 26 V: 22e-6 × 6e9 / ((26 − 9) × 0.007 × 10) = 132 000 / 1.19 = 110.9 kΩ
- VOUT 28 V: 132 000 / ((28 − 9) × 0.07) = 99.2 kΩ
→ **100 kΩ** for both U3 and U4. Lower bound 8e9 / 250 kHz = 32 kΩ ✔ [S Eq. 30]. K check (Eq. 7) at 9 V / 24 V: (1 + 132 000 / (9 × 0.07 × 100 k)) × 0.375 = 1.16; at 14.4 V / 26 V: (1 + 1.31) × 0.554 = 1.28. Both ≥ 0.5 ✔.

##### 4.6 UVLO (shared node `BUV`), enable and hold-downs
Both chips' 10 µA hysteresis sources run in parallel → 20 µA [S §7.4.4, I].
- RUV2 = VHYS / 20 µA = 0.5 V / 20 µA = 25 kΩ → **24.9 kΩ** (R13, from `12V_BIN`)
- RUV1 = 1.2 V × RUV2 / (VSTART − 1.2 V) = 1.2 × 24.9 k / (8.7 − 1.2) = 3.98 kΩ → **3.92 kΩ** (R14, to AGND)
- Start = 1.2 × (24.9 + 3.92) / 3.92 = **8.82 V**; stop = 8.82 − 0.50 = **8.32 V**.
- C17 = 1 nF on `BUV` (noise).

Things that pull `BUV` low (any one stops both phases):
1. **`BOOST_EN` gate (default off):** Q4 (2N7002) drain on `BUV`, source GND. Q4 gate from divider R15 = 100 kΩ (`12V_PROT` → gate) / R16 = 100 kΩ (gate → GND) with Z2 = BZT52C15 (15 V) gate–GND: gate = 7.2 V at 14.4 V, 13.7 V at 27.3 V, clamped at 15 V during a surge ✔ (2N7002 VGS ±20 V [U]). Q5 (2N7002) drain on Q4 gate, Q5 gate from `BOOST_EN` via R17 = 1 kΩ, R18 = 100 kΩ gate pull-down. `BOOST_EN` high → Q5 on → Q4 off → `BUV` released. Floating `BOOST_EN` → boost off ✔.
2. **Hot-swap not ready:** D5 (BAS70, 70 V) anode `BUV`, cathode `PGOOD`. PGD sinks 2 mA at ≤ 150 mV [S]; `BUV` is pulled to ≈ 0.15 + 0.35 = 0.5 V < 1.17 V → no switching until the hot-swap is fully on ✔.
3. **Output overvoltage** (§4.10).

##### 4.7 Feedback, injection and soft start (U3 only)
- RFB2 = 49.9 kΩ + 825 Ω = 50.725 kΩ (R19 + R20, 0.1 % or 1 %), RFB1 = **2.67 kΩ** (R21). VOUT = 1.2 × (1 + 50.725 / 2.67) = **24.0 V** [S values].
- Injection from `VSET_PWM`: R22 = 7.50 kΩ (from J3) → node `VSF` → C18 = 4.7 µF 16 V X7R to AGND → R23 = 7.50 kΩ → FB. DC injection resistance 15.0 kΩ.
- Rail: VOUT = 24 V + (1.2 V − V_VSF) × RFB2 / 15 k = 24 + 3.38 × (1.2 − V_VSF):
  - V_VSF = 0 V (0 % duty, pin low or shorted to GND): **28.06 V** (28.32 V with VREF +1 %)
  - 0.61 V (18.5 % duty): **26.0 V**
  - 3.3 V (100 %): **16.9 V**
  - floating (ESP32 reset, cable off): no injection → **24.0 V**
- **No pull-down on `VSET_PWM`** — a pull-down would mean 0 % duty, i.e. 28 V. Floating must mean 24 V [I].
- Filter ripple at 20 kHz PWM, 50 % duty: τ ≈ (7.5 k ∥ 10.2 k) × 4.7 µ ≈ 20 ms → ΔV ≈ 3.3 × 0.25 / (20 k × 0.02) = 2 mV at `VSF` → 7 mV on the rail ✔ [I].
- **FB never near 2.7 V** (slave-mode trap, 2.7 V typ) [S]: at power-on with VIN = 12 V passed through and `VSET_PWM` = 3.3 V: FB = (12 / 50.7 k + 3.3 / 15 k) / (1/50.7 k + 1/2.67 k + 1/15 k) = (236.7 µ + 220 µ) / 460.9 µ = 0.99 V. At 27.3 V (OVLO edge) and 3.3 V: 1.63 V. Even with 12 V shorted onto `VSET_PWM` at 12 V in: 2.25 V ✔ [I].
- Soft start (shared SS): C19 = **1 µF**. tSS = CSS × 1.2 V / 10 µA × (1 − VIN / VOUT) = 0.12 s × 0.538 = 65 ms at 12 V, 78 ms at 9 V. Charging current into 11 mF: 11 m × 14 V / 65 ms = 2.4 A ✔ (well inside the current limit) [S Eq. 11, I].
- Restart (shared RES): CRES ≥ IRES × tSS(MAX) / VRES = 30 µA × 78 ms / 1.2 V = 1.95 µF → C20 = **2.2 µF** [S Eq. 39].

##### 4.8 Loop compensation (shared COMP, network between COMP and U3 FB)
Two phases on one COMP act like one converter with RS_eff = 7 / 2 = 3.5 mΩ and L_eq = 22 / 2 = 11 µH [I].
- RHP zero at 9 V / 26 V, full load (RLOAD = 26² / 108 = 6.26 Ω): f_RHP = RLOAD · D'² / (2π · L_eq) = 6.26 × 0.346² / (2π × 11 µ) = 10.9 kHz → f_RHP / 4 = 2.7 kHz.
- **Design for the smallest output capacitance the boost ever sees**: Main board 2 alone on the bench, 3 × 330 µF + 4 × 10 µF ≈ 1.03 mF. With Main board 1 connected (+ 8.8 mF) the crossover falls by ≈ 10×, which stays stable; the load-step dip ΔV ≈ ΔI / (2π · f_c · C_out) is the same in both cases because f_c · C_out is constant [I].
- **R24 is a through-hole part:** an axial 1/4 W 1 % metal-film resistor plugged into a 2-pin turned-pin (machined) socket, 7.62 mm or 10.16 mm spacing, so it can be swapped by hand without soldering. Start value 24.9 kΩ; useful range 15–60 kΩ (TI EVM uses 59 kΩ). Keep the socket next to U3 pin 11 (COMP) with short traces. A trimmer is acceptable here because an open or dirty wiper only changes the loop speed; it is **never** used in the FB divider (R19–R21), where an open wiper would make the boost run away (docs/hardware/power.md).
- f_c = 2.0 kHz at 12 V. RCOMP = f_c · π · RS_eff · RFB2 · 10 · C_out · VOUT / VIN [S Eq. 48] = 2000 × π × 0.0035 × 50.7 k × 10 × 1.03 m × 2.167 = **24.8 kΩ → 24.9 kΩ** (R24).
- CCOMP = RLOAD · C_out / (4 · RCOMP) [S Eq. 49] = 6.26 × 1.03 m / (4 × 24.9 k) = 64.7 nF → **68 nF** (C21, X7R).
- CHF = R_ESR · C_out · CCOMP / (RCOMP · CCOMP − R_ESR · C_out) [S Eq. 50] with R_ESR ≈ 13 mΩ (three 330 µF in parallel at ≈ 40 mΩ each [U]): 0.013 × 0.99 m × 68 n / (24.9 k × 68 n − 0.013 × 0.99 m) = 8.75e-13 / 1.680e-3 = 521 pF → **560 pF** (C22, C0G).
- With Main board 1 attached: f_c ≈ 210 Hz, compensation zero 1 / (2π × 24.9 k × 68 n) = 94 Hz, load pole 2 / (6.26 × 9.83 m) = 32 Hz → zero below crossover, phase boost ✔. Load step 4 A → ΔV ≈ 4 / (2π × 2 k × 1.03 m) = 0.31 V in both cases.
- **Bench check required:** load-step test (1 A ↔ 4 A) on Main board 2 alone and with Main board 1, scope `VAMP` for ringing [U].

##### 4.9 Power stage per phase
| Part | Phase 1 | Phase 2 | Value |
|---|---|---|---|
| Low-side FET | Q6 | Q8 | IPD048N06L3 G (DPAK) |
| High-side FET | Q7 | Q9 | IPD048N06L3 G (DPAK) |
| Gate resistors HO / LO | R25 / R26 | R27 / R28 | 0 Ω 0805 (tune 2.2–4.7 Ω) |
| Low-side gate pull-down | R29 | R30 | 10 kΩ |
| Bootstrap cap | C23 | C24 | **0.47 µF** 25 V X7R: Qg ≈ 60 nC [I] / 0.15 V = 0.4 µF [S Eq. 35] |
| Bootstrap diode | D7 | D8 | 1N4148W (100 V ≥ 28 + 16 = 44 V, low leakage) [S rule] |
| VCC cap | C25 | C26 | **10 µF** 25 V X7R (≥ 10 × CBST) [S] |
| VIN filter | R31 + C27 | R32 + C28 | 3.3 Ω + 1 µF 50 V [S §8.2.2.10] |
| Input ceramics (12V_BIN) | C29–C32 | C33–C36 | 4 × 10 µF 50 V X7R 1210 at RS and QL source |
| Output ceramics (VAMP) | C37, C38 | C39, C40 | 2 × 10 µF 50 V X7R 1210 at QH drain |
| HS parallel Schottky | D9 (DNP) | D10 (DNP) | SMC 60 V 5 A footprint |
| Snubber SW–VAMP | R33 + C41 (DNP) | R34 + C42 (DNP) | 4.7 Ω 1206 + 1 nF 100 V footprints [S §8.2.2.18] |
| MODE | open; R35 10 kΩ to VCC DNP | open; R36 DNP | default diode emulation; fit for forced PWM |

Shared output bulk: C43–C45 = 330 µF 50 V low-ESR aluminium (10 × 20 mm). Fuse F1 (15 A mini blade) between the bulk and J2.

Loss estimate per phase at 12 V, 54 W (Eq. 40–44, RDS 4.8 mΩ, tR + tF ≈ 20 ns [U], Qrr 60 nC [S]) [I]:
| Loss | Calculation | W |
|---|---|---|
| LS conduction | 0.538 × 4.95² × 4.8 m × 1.3 | 0.08 |
| HS conduction | 0.462 × 4.95² × 4.8 m × 1.3 | 0.07 |
| LS switching | 0.5 × 26 × 4.95 × 20 n × 250 k | 0.32 |
| HS reverse recovery | 26 × 60 n × 250 k | 0.39 |
| Dead time | 0.8 × 4.95 × 160 n × 250 k | 0.16 |
| Inductor DCR (TMPA) | 4.95² × 31 m | 0.76 |
| RS | 4.95² × 7 m | 0.17 |
| Per phase | | ≈ 1.95 + core loss |
Two phases ≈ 4–5 W plus gate drive 2 × 12 V × (2 × 60 nC × 250 kHz + 4 mA) ≈ 0.8 W. The 91 % figure in the docs (≈ 11 W) is kept for thermal sizing as the conservative case.

##### 4.10 Output overvoltage cutoff (TI Figure 36 topology)
`VAMP` → R37 = **5.36 kΩ** → node `OVS` → R38 = **4.70 kΩ** → GND. Z3 = **BZX84B12LT1G** (onsemi tight-tolerance series) cathode on `OVS`, anode on node `OVB`; R39 = **1.0 kΩ** `OVB` → GND; Q10 (MMBT3904, VCEO 40 V [S]) base `OVB`, emitter GND, collector `OVC` pulled up to `12V_BIN` by R54 = 10 kΩ and connected to `BUV` through D12 = BAS70 (anode on `BUV`, cathode on `OVC`).

Zener facts [S, onsemi BZX84 series datasheet, Tight Tolerance table]: BZX84B12LT1G VZ = 11.8 / 12.0 / 12.2 V at IZT = 5 mA, ZZT ≤ 25 Ω, temperature coefficient +6 … +10 mV/K; pinout 1 anode, 3 cathode. The standard C12 part drops from 11.4–12.7 V at 5 mA to 11.2–12.7 V at 1 mA, so at low current the voltage sags [S, C-series table]. **Revision:** the first draft ran Z3 at only 0.13 mA (R39 = 4.7 kΩ), where the sag could pull the trip down to ≈ 28.3 V — the maximum rail setting. R39 = 1.0 kΩ makes the Zener current at the trip point 0.6 mA.

Trip point [I]: Q10 conducts at V(OVB) ≈ 0.6 V → I_Z ≈ 0.6 V / 1.0 k = 0.6 mA; assume VZ ≈ 11.8 V at 0.6 mA (nominal 12.0 V at 5 mA minus ≈ 0.2 V sag [I]). Divider: k = 4.70 / 10.06 = 0.4672, R_th = 5.36 k ∥ 4.70 k = 2.504 kΩ. Required V(OVS) = 11.8 + 0.6 = 12.4 V. VOUT · k − 0.6 mA · R_th = 12.4 → VOUT = (12.4 + 1.50) / 0.4672 = **29.75 V** nominal.
Tolerance: VZ 11.3–12.1 V at 0.6 mA (±1.7 % part plus ±0.3 V low-current uncertainty), V_BE ±0.1 V → **28.7–30.4 V** at 25 °C. Lower bound above the 28.3 V maximum setting ✔; upper bound at the TAS5830 30.5 V typical self-recovering mute and well below its 35 V abs max ✔. Temperature: +6…+10 mV/K (Zener) − 2 mV/K (V_BE) ≈ +6 mV/K at `OVS` → +13 mV/K at `VAMP` → +0.8 V at 85 °C [I]; the TAS5830 mute then acts first, which is harmless.
Divider load: 26 V / 10.06 k = 2.6 mA (68 mW total, R37 36 mW).
When Q10 conducts it sinks the `BUV` divider current through D12: 12 V / 24.9 k = 0.48 mA → `BUV` ≈ 0.1 V (Q10 saturation) + ≈ 0.3 V (BAS70 at 0.5 mA) ≈ 0.4 V; at 27 V in (1.1 mA) `BUV` ≈ 0.45 V < 1.17 V → both phases stop ✔ [I]. While Q10 is off, R54 holds `OVC` near `12V_BIN` and D12 is reverse-biased, so the protection adds no current to `BUV`. **Netlist review correction:** the first draft connected `OVC` to `BUV` through a plain resistor (R41, 1 kΩ, later 220 Ω). That held `OVC` at the `BUV` level (about 1.6 V), which pulled Q12's base far below its emitter, turned Q12 on and latched the boost off at every power-up; the diode and pull-up replace it. The rail then falls towards VIN and the boost restarts through soft start: a slow hiccup at about 29.4 V if the fault persists. The ESP32 sees it as `VAMP` oscillation and should drop `BOOST_EN` (open points below).
**OVP latch [I]:** Q10 alone gives a slow hiccup. A PNP Q12 (MMBT3906, 40 V) turns Q10 + Q12 into a thyristor-style latch:
- Q12 emitter → R50 = 4.7 kΩ → `12V_BIN`; Q12 base → R51 = 10 kΩ → `OVC` (Q10 collector); R52 = 47 kΩ base–emitter; Q12 collector → R53 = 10 kΩ → `OVB` (Q10 base); C51 = 1 nF `OVB`–GND against noise; JP2 (0 Ω, DNP-able) in series with R53 so the latch can be disabled.
- Once Q10 conducts, its collector pulls Q12's base down, Q12 feeds ≈ (12 − 0.7 − 0.7) / (4.7 k + 10 k) ≈ 0.7 mA into Q10's base and both stay on with `BUV` held at ≈ 0.2 V — the boost stays off even after `VAMP` has fallen.
- Reset: only by removing `12V_BIN`, i.e. the Faceplate board releasing `ENABLE` (LM5069 off) — a full power cycle. ESP32 #1 sees `VAMP` stuck at battery voltage with `BOOST_EN` high and reports a fault.
- Standing current while not latched: Q12 off, R52 holds it off; zero extra current. Latched: ≈ 0.7 mA + `BUV` divider current.

**Bench trim:** before Main board 1 is ever connected, raise `VAMP` with an external supply through a resistor (boost off) and confirm the trip; R38 has a parallel DNP footprint (R42) for trimming.


##### 4.11 U3 / U4 pin tables
| Pin | Name | U3 master | U4 slave |
|---|---|---|---|
| 1 | SYNCOUT | → U4 pin 8 (short trace) | open |
| 2 | OPT | AGND | AGND |
| 3 | CSN | RS2 inductor side via 100 Ω | RS3 inductor side via 100 Ω |
| 4 | CSP | RS2 `12V_BIN` side via 100 Ω; 100 pF to CSN | RS3 side via 100 Ω; 100 pF to CSN |
| 5 | VIN | `12V_BIN` via 3.3 Ω, 1 µF to PGND | same |
| 6 | UVLO | `BUV` | `BUV` |
| 7 | SS | `SS` (C19 1 µF) | `SS` |
| 8 | SYNCIN/RT | R43 = 36.5 kΩ to AGND | ← U3 pin 1 |
| 9 | AGND | AGND (quiet island, single tie to PGND under the IC) | same |
| 10 | FB | R19/R20 to `VAMP`, R21 to AGND, R23 injection, COMP network | **tied to U4 VCC (pin 17)** |
| 11 | COMP | `COMP` (R24 + C21 to U3 FB; C22 to U3 FB) | `COMP` |
| 12 | SLOPE | 100 kΩ to AGND | 100 kΩ to AGND |
| 13 | MODE | open (R35 DNP) | open (R36 DNP) |
| 14 | RES | `RES` (C20 2.2 µF) | `RES` |
| 15 | PGND | Q6 source | Q8 source |
| 16 | LO | R26 → Q6 gate | R28 → Q8 gate |
| 17 | VCC | C25 10 µF; D7 anode | C26 10 µF; D8 anode; **U4 FB** |
| 18 | SW | `SW1` (Q6 drain, Q7 source, L2 end) | `SW2` |
| 19 | HO | R25 → Q7 gate | R27 → Q9 gate |
| 20 | BST | C23 to SW1; D7 cathode | C24 to SW2; D8 cathode |
| EP | — | GND pour with vias | same |

---

#### 5. 5 V logic rail: U6 LM2576HV-ADJ (TO-220-5)

##### 5.1 Pins
| U6 pin | Name | Connects to |
|---|---|---|
| 1 | VIN | `12V_PROT`; C46 = 100 µF 50 V aluminium + C47 = 1 µF 50 V at the pins |
| 2 | OUTPUT | `SW5` → L4 and D11 cathode |
| 3 | GND | GND |
| 4 | FEEDBACK | R44 = 3.32 kΩ to `5V_DIG`, R45 = 1.00 kΩ to GND |
| 5 | ON/OFF | R46 = 47 kΩ to U6 VIN; D6 (BAS70) anode, cathode → `ENABLE` |
| Tab | GND | clip-on heatsink |

##### 5.2 Calculations
- VOUT = 1.23 × (1 + 3.32 / 1.00) = **5.31 V** (5.15–5.50 V with FB 1.193–1.273 V) [S Eq. 7].
- Load 2 A design (two ESP32 dev boards ≈ 0.5 A each with Wi-Fi peaks, Main board 1 3.3 V LDO ≈ 0.3 A, margin) [I].
- E·T at the highest running input (27.3 V): (27.3 − 5.31) × (5.31 / 27.3) × 1000 / 52 = **82 V·µs**; at 14.4 V: 64 V·µs [S Eq. 9].
- L4 = **150 µH**: ΔI = E·T / L = 82 / 150 = 0.55 A pp (27 %) at 27.3 V, 0.43 A (21 %) at 14.4 V → in TI's 20–30 % band [I]. Peak 2.27 A; current rating ≥ 1.15 × 2 = 2.3 A, choose Isat ≥ 3 A.
- C48 = **1000 µF 25 V** aluminium, ESR 30–100 mΩ (not lower: ESR < 0.03 Ω can destabilise the loop [S]). Stability minimum 13 300 × 27.3 / (5.31 × 150) = 456 µF ✔. Ripple ≈ 0.55 A × 0.06 Ω = 33 mV.
- D11 = **SB560** (5 A, 60 V Schottky, DO-201AD through-hole): ≥ 1.2 × 2 A and ≥ 1.25 × 27.3 V = 34 V; 60 V matches the regulator's own rating and covers a short at the 3.5–7.5 A current limit for a while [S rule].
- ON/OFF: `ENABLE` low → ON/OFF = V_F(BAS70) ≈ 0.4 V + V_OL ≈ 0.05 V = 0.45 V < 0.8 V max VIL ✔. `ENABLE` high or open → R46 holds ON/OFF at U6 VIN ≥ 2.4 V ✔, never above VIN (abs max) ✔ [S]. D6 reverse voltage up to 53 V (parked, `ENABLE` at clamp, ON/OFF at 0 V) < 70 V ✔.
- Dissipation at 2 A, 12 V in: PD = 12 × 0.005 + (5.31 / 12) × 2 × 1.4 = 0.06 + 1.24 = 1.30 W [S Eq. 11]. With a 20 °C/W clip heatsink [U]: ΔT = 1.3 × (0.4 + 1 + 20) = 28 °C → TJ ≈ 88 °C at 60 °C ambient ✔. At the realistic 1 A: 0.68 W.
- D11 loss: (1 − 0.44) × 2 A × 0.5 V = 0.56 W.

##### 5.3 Outputs
- F4, F5 = 1206 PTC, 6 V, 1.1 A hold (Bourns MF-MSMF110 class [U]) → `5V_DIG_MB1` (J3) and `5V_DIG_FP` (J4). Each receiving board puts its own SS34 Schottky in front of its dev-board 5 V pin (docs rule "buck → Schottky → dev board").
- Voltage budget: 5.31 − PTC 0.1 V − SS34 0.38 V at 0.5 A ≈ 4.83 V at the dev-board pin (AMS1117 needs ≈ 3.3 + 1.1–1.3 V dropout ≈ 4.6 V [S docs]) — tight but inside; FB at the low tolerance end (5.15 V) gives 4.67 V [I]. See the open points below.

---

#### 6. AMP_REMOTE: U7 BTS4140N (SOT-223)
| U7 pin | Name | Connects to |
|---|---|---|
| 2, 4 (tab) | Vbb | `12V_PROT`; C49 = 100 nF 100 V |
| 1 | IN | Q11 (2N7002) drain |
| 3 | OUT | `AMP_REMOTE` → J5 pin 1; C50 = 10 nF 100 V to GND |
Q11 gate from `REMOTE_EN` via R47 = 1 kΩ, R48 = 100 kΩ pull-down; source GND. IN open = off [S]. IIN(on) ≤ 1 mA [S] — trivial for a 2N7002.

---

#### 7. Signal summary to Main board 1 (J3) — pull-ups and protection
- `PGOOD`: open drain from U2; pull-up to 3.3 V lives on Main board 1 (10 kΩ). PGD off-leakage ≤ 5 µA [S].
- `BOOST_EN`, `REMOTE_EN`: 1 kΩ series + 100 kΩ pull-down on this board (§4.6, §6).
- `VSET_PWM`: R22 7.5 kΩ is the series element; no pull-down (§4.7).

#### 8. Test points
`VBAT`, `V_RP`, `12V_PROT`, `12V_BIN`, `VAMP`, `5V_DIG`, `3V3_AON`, `V12_AON`, `ENABLE`, `PGOOD`, `BUV`, `FB`, `COMP`, `SS`, `SW1`, `SW2`, `SYNC`, `AGND`, `GND` ×3 (loops for scope ground clips).

#### 9. Parked current budget (this board) [S values, I sum]
| Item | Typ | Max |
|---|---|---|
| U2 LM5069 disabled (VIN) | 480 µA | 650 µA |
| U2 SENSE → OUT leak into R40 | 60 µA | 60 µA [S typ only] |
| U1 LM74700 shutdown (EN low) | 0.9 µA | 1.5 µA |
| U5 TPS7A16 IQ + divider (not fitted on the first build, so 0 µA) | 7 µA | 17 µA |
| D1, D3 leakage at 14.4 V (VWM 33 V); D2 sits on the dead 12V_PROT | < 2 µA | 1 µA + 1 µA (SMBJ) / 10 µA (SM8S) |
| Q3 off, ENABLE pull-up (no current while high) | 0 | — |
| Everything behind Q2 | 0 (12V_PROT ≈ 0.28 V) | — |
| **Board total** | **≈ 0.55 mA** | **≈ 0.74 mA** |
The Faceplate wake circuit adds its own share (TCAN1043 sleep current, 3V3_AON load). See the open points below.

#### 10. Connector pinouts

##### J2 — Molex Mini-Fit Jr. 5566-04A (2 × 2, 4.2 mm), to Main board 1
| Pin | Net | Note |
|---|---|---|
| 1 | `VAMP` | 9 A per pin [S docs] → 18 A on two pins; 4.15 A continuous at 26 V |
| 2 | `VAMP` | |
| 3 | `PGND` | amplifier return |
| 4 | `PGND` | |
Cable: 4 × 18 AWG (Mini-Fit 5556 terminals 18–24 AWG [S docs]), ≤ 150 mm.

##### J3 — Molex Micro-Fit 3.0 43045-0812 (2 × 4, 3.0 mm), to Main board 1
| Pin | Net | Dir | Note |
|---|---|---|---|
| 1 | `5V_DIG_MB1` | out | 1.1 A PTC |
| 2 | `GND` | | |
| 3 | `12V_AUX_MB1` | out | 0.3 A PTC, fan |
| 4 | `GND` | | |
| 5 | `VSET_PWM` | in | 3.3 V PWM |
| 6 | `BOOST_EN` | in | 3.3 V, high = on |
| 7 | `PGOOD` | out | open drain |
| 8 | `REMOTE_EN` | in | 3.3 V, high = on |

##### J4 — Molex Micro-Fit 3.0 43045-0812 (2 × 4), to the Faceplate board
| Pin | Net | Dir | Note |
|---|---|---|---|
| 1 | `5V_DIG_FP` | out | 1.1 A PTC |
| 2 | `GND` | | |
| 3 | `12V_AUX_FP` | out | 2 A PTC (MF-R200); J1-5 LEDs and B2 |
| 4 | `GND` | | |
| 5 | `V12_AON` | out | battery via 1 kΩ, always on |
| 6 | `3V3_AON` | out | always on, ≤ 5 mA |
| 7 | `ENABLE` | in | open drain from the Faceplate board; idles at `V_RP` (≤ 53 V); sink ≥ 1 mA at ≤ 0.3 V; low = on |
| 8 | spare (`NC`) | | reserved, e.g. for `PGOOD` to ESP32 #2 |

##### J5 — 2-pin 5.08 mm pluggable terminal block (Phoenix MSTBA 2,5/2-G-5,08 class), subwoofer remote
| Pin | Net |
|---|---|
| 1 | `AMP_REMOTE` |
| 2 | `GND` |

## Net list


Format: `NET: ref.pin, ref.pin, …`. Pin numbers as in the schematic plan above. Two-pin passives: pin 1 is the first-named net. Corrected to the reviewed netlist in `pcb/netlists/main-board-2.net` [I].

#### Power nets
- VBAT: J1.+, C1.1, C2.1, C3.1, D1.1, Q1.S(3), U1.6(ANODE), C4.2
- GND: J1.−, C1.2, C2.2, C3.2, D1.2, U1.2, U2.5, D3.A, D2.A, C5.2, C6.2, C8.2, C9.2, R4.2, R7.2, C10.−, C11.2, C12.2, C13.−, C14.−, R40.2, U5.4, U5.pad, C15.2, C16.2, R12.2, U6.3, U6.tab, D11.A, C46.−, C47.2, C48.−, R45.2, Q4.S, Q5.S, Q10.E, Q11.S, R16.2, Z2.A, R18.2, R48.2, R38.2, R39.2, C49.2, C50.2, C7.2, J2.3, J2.4, J3.2, J3.4, J4.2, J4.4, J5.2, Q6.S, Q8.S (via PGND), all PGND/AGND star ties
- V_RP: Q1.D(2), U1.4, C5.1, D3.K, C6.1, RS1.1 (Kelvin → U2.2), C8.1, Q3.E, R5.1, R10.1, R9.1
- SENSE: RS1.2 (Kelvin → U2.1), Q2.D
- 12V_PROT: Q2.S, U2.9, D2.K, R1.1, C10.+, C11.1, C12.1, L1.1, U6.1, C46.+, C47.1, R46.1, U7.2, U7.4, C49.1, F2.1, F3.1, R40.1, R15.1
- 12V_BIN: L1.2, C13.+, C14.+, C29–C36.1, RS2.1, RS3.1, R13.1, R31.1, R32.1
- VAMP: Q7.D, Q9.D, C37–C40.1, C43–C45.+, R19.1, R37.1, F1.1
- VAMP_OUT: F1.2, J2.1, J2.2
- 5V_DIG: L4.2, C48.+, R44.1, F4.1, F5.1
- 5V_DIG_MB1: F4.2, J3.1
- 5V_DIG_FP: F5.2, J4.1
- 12V_AUX_MB1: F3.2, J3.3
- 12V_AUX_FP: F2.2, J4.3
- V12_AON: R9.2, J4.5
- 3V3_AON: U5.1, C16.1, R11.1, J4.6

#### Hot-swap / reverse
- Q1_G: U1.5, Q1.G(1)
- VCAP: U1.1, C4.1
- U1_EN: U1.3, R1.2
- UV_TOP: Q3.C, R2.1
- UVLO: R2.2, R3.1, U2.3
- OVLO: R3.2, R4.1, U2.4
- TIMER: U2.6, C9.1
- PWR: U2.7, R7.1
- PGOOD: U2.8, D5.K, J3.7
- GATE: U2.10, R8.1 ; Q2_G: R8.2, Q2.G
- Q3_B: Q3.B, R5.2, R6.1
- ENABLE: R6.2, D6.K, C7.1, J4.7

#### 5 V buck
- SW5: U6.2, L4.1, D11.K
- FB5: U6.4, R44.2, R45.1
- ONOFF: U6.5, R46.2, D6.A
- U5 FB: U5.2, R11.2, R12.1 ; U5 IN: U5.8, U5.5, R10.2, C15.1

#### Boost (phase 1 = U3/Q6/Q7/L2/RS2, phase 2 = U4/Q8/Q9/L3/RS3)
- CSP1: U3.4, RCS1.2, CCS1.1 ; RCS1.1 → RS2.1 (Kelvin)
- CSN1: U3.3, RCS2.2, CCS1.2 ; RCS2.1 → RS2.2 (Kelvin)
- L2_IN: RS2.2, L2.1 ; SW1: L2.2, Q6.D, Q7.S, U3.18, C23.2, R33.1(DNP)
- (phase 2 identical: CSP2/CSN2/L3_IN/SW2 with U4, RS3, L3, Q8, Q9, C24)
- VIN1: U3.5, R31.2, C27.1 ; VIN2: U4.5, R32.2, C28.1
- BUV: R13.2, R14.1, C17.1, U3.6, U4.6, Q4.D, D5.A, D12.A
- SS: U3.7, U4.7, C19.1 ; RES: U3.14, U4.14, C20.1 ; COMP: U3.11, U4.11, R24.1, C22.1
- COMPZ: R24.2, C21.1 ; FB: U3.10, R20.2, R21.1, R23.2, C21.2, C22.2
- FBTOP: R19.2, R20.1
- VSF: R22.2, C18.1, R23.1 ; VSET_PWM: J3.5, R22.1
- SYNC: U3.1, U4.8 ; RT: U3.8, R43.1
- VCC1: U3.17, C25.1, D7.A ; VCC2: U4.17, C26.1, D8.A, U4.10
- BST1: U3.20, C23.1, D7.K ; BST2: U4.20, C24.1, D8.K
- HO1: U3.19, R25.1 ; Q7_G: R25.2, Q7.G ; LO1: U3.16, R26.1 ; Q6_G: R26.2, Q6.G, R29.1
- (phase 2: HO2/LO2 with R27/R28/R30, Q9/Q8)
- SLOPE1/2: U3.12/U4.12 → 100 k to AGND ; OPT: U3.2, U4.2 → AGND
- AGND1/2: U3.9 / U4.9, R14.2, R21.2, R43.2, C17.2, C19.2, C20.2, slope R's (single tie to PGND at U3.15 / U4.15)
- PGND1: U3.15, Q6.S, C29–C32.2, C37–C38.2 ; PGND2: U4.15, Q8.S, C33–C36.2, C39–C40.2

#### Boost control
- Q4_G: Q4.G, R15.2, R16.1, Z2.K, Q5.D
- BOOST_EN: J3.6, R17.1 ; Q5_G: R17.2, R18.1, Q5.G
- OVS: R37.2, R38.1, Z3.K(3) ; OVB: Z3.A(1), R39.1, Q10.B ; OVC: Q10.C, D12.K, R54.2 ; 12V_BIN: R54.1

#### Remote
- REMOTE_EN: J3.8, R47.1 ; Q11_G: R47.2, R48.1, Q11.G ; U7_IN: U7.1, Q11.D
- AMP_REMOTE: U7.3, C50.1, J5.1

#### OVP latch
- Q12_E: Q12.E, R50.2 ; R50.1 → 12V_BIN
- Q12_B: Q12.B, R51.1, R52.2 ; R52.1 → Q12_E
- OVC: R51.2 (also Q10.C, D12.K, R54.2)
- Q12_C: Q12.C, R53.1 ; R53.2 → JP2.1 ; JP2.2 → OVB
- OVB: + C51.1 ; C51.2 → GND

## Parts list


Prices are rough single-quantity USD. Prices read from LCSC search results on 2026-12-01 are marked [S]; everything else is an estimate [U]. "LCSC —" means no LCSC number was confirmed; order by the manufacturer part number. Quantities are for one board.

#### Semiconductors
| Ref | Qty | Part | Package | LCSC | Unit $ | Note |
|---|---|---|---|---|---|---|
| U1 | 1 | TI LM74700QDBVRQ1 | SOT-23-6 | C2941042 | 1.50 [U] | reverse-battery controller |
| U2 | 1 | TI LM5069MM-1/NOPB | VSSOP-10 | C486026 (out of stock) | 2.82 DigiKey / 3.91 Mouser [S] | hot-swap, latching |
| U3, U4 | 2 | TI LM5122MH/NOPB | HTSSOP-20 EP | C2859988 | 4.50 [U] | boost master / slave |
| U5 | 0 (DNP) | TI TPS7A1601DGNR | HVSSOP-8 | C55770 | 2.97 [S] | always-on 3.3 V, footprint only (R10, R11, R12, C15, C16 also DNP) |
| U6 | 1 | LM2576HVT-ADJ | TO-220-5 | C126041 (HTC brand) | 2.62 [S] | TI original LM2576HVT-ADJ/NOPB from DigiKey if a second source is not wanted |
| U7 | 1 | Infineon BTS4140N | SOT-223 | C59442 | 1.50 [U] | AMP_REMOTE |
| Q1, Q2 | 2 | TI CSD19536KTT | D2PAK | C2687963 | 3.50 [U] | reverse FET, hot-swap FET |
| Q6–Q9 | 4 | Infineon IPD048N06L3 G | DPAK | C536716 | 0.90 [U] | boost switches; alt Diodes DMTH6005LK3Q (JLC C211367) |
| Q3 | 1 | onsemi MMBT5401LT1G | SOT-23 | — | 0.03 | −150 V PNP, hFE ≥ 50 |
| Q4, Q5, Q11 | 3 | onsemi 2N7002LT1G | SOT-23 | — | 0.02 | 60 V, VGS(th) 1.0–2.5 V |
| Q10 | 1 | onsemi MMBT3904LT1G | SOT-23 | — | 0.02 | OVP |
| Q12 | 1 | onsemi MMBT3906LT1G (40 V PNP) | SOT-23 | — | 0.02 | OVP latch |
| D1 | 1 | Vishay SMBJ33CA | SMB | — | 0.25 [U] | bidirectional input TVS |
| D2 | 1 | Vishay SMBJ33A (bench) / SM8S33AHM3 (car) | SMB / DO-218AB | — | 0.20 / 2.50 [U] | settled position on 12V_PROT; dual footprint, fit one |
| D3 | 1 | Vishay SMBJ33A / SM8S33AHM3 | SMB / DO-218AB | — | 0.20 / 2.50 [U] | added upstream position on V_RP (recommended); dual footprint |
| D5, D6 | 2 | Diodes BAS70 | SOT-23 | — | 0.03 | 70 V, VF ≤ 0.41 V at 1 mA |
| D7, D8 | 2 | 1N4148W | SOD-123 | — | 0.02 | bootstrap |
| D9, D10 | 0 (DNP) | 60 V 5 A Schottky (e.g. SS56) | SMC | — | — | HS parallel, optional |
| D11 | 1 | SB560 | DO-201AD (through-hole) | — | 0.20 [U] | LM2576 catch diode |
| Z1 | 0 (DNP) | BZT52C15 | SOD-123 | — | — | Q2 gate clamp option |
| Z2 | 1 | BZT52C15 | SOD-123 | — | 0.02 | Q4 gate clamp |
| Z3 | 1 | onsemi BZX84B12LT1G (11.8–12.2 V at 5 mA) | SOT-23 | — | 0.05 | OVP reference |

#### Magnetics
| Ref | Qty | Part | Size | LCSC | Unit $ | Note |
|---|---|---|---|---|---|---|
| L1 | 1 | KOHERelec MDA1050-1R0M, 1 µH, 25 A rated, 33 A sat, 2.6/3.0 mΩ, AEC-Q200 | 11 × 10 × 4.8 mm | C2847558 | 0.60 [U] | input LC filter (datasheet read [S]) |
| L2, L3 | 2 | PROD Tech PSPMAA1770-220M-CGP, 22 µH, 23 A sat, 12 A rated, 25 mΩ (first build) **or** TAI-TECH TMPA1265SP-220MN-D, 22 µH, 10 A sat, 31 mΩ | 17.5 × 17 / 13.5 × 12.6 mm | C49308184 / C357119 | 1.50 [U] | boost; footprint area 18 × 18 mm |
| L4 | 1 | TAI-TECH TMPC1206HP-151MG-D, 150 µH, 3 A, 6 A sat, 300 mΩ | 12 × 12 mm | C357258 | 0.50 [U] | LM2576 inductor; 0.3 W copper loss at 1 A, 1.2 W at 2 A — through-hole toroid Bourns 2100LL-151-H-RC as a lower-loss alternative [U] |

#### Resistors (0805 1 % unless noted)
| Ref | Qty | Value | Package | LCSC | Note |
|---|---|---|---|---|---|
| RS1 | 1 | 3 mΩ 1 % 3 W | 2512 | — | hot-swap sense, Kelvin |
| RS2, RS3 | 2 | 7 mΩ 1 % 2 W | 2512 | C6356627 (YAGEO PE2512FKM7W0R007Z) or C2904232 (Milliohm) | boost phase sense |
| R1 | 1 | 100 kΩ | 0805 | | U1 EN |
| R2 | 1 | 47.5 kΩ | 0805 | | UV/OV top |
| R3 | 1 | 15.4 kΩ | 0805 | | UV/OV middle |
| R4 | 1 | 6.34 kΩ | 0805 | | UV/OV bottom |
| R5 | 1 | 1 MΩ | 0805 | | Q3 B–E |
| R6 | 1 | 100 kΩ | 0805 | | Q3 base |
| R7 | 1 | 15.4 kΩ | 0805 | | PWR (PLIM 50 W) |
| R8 | 1 | 10 Ω | 0805 | | Q2 gate |
| R9 | 1 | 1 kΩ | 1206 | | V12_AON limit |
| R10 | 1 | 100 Ω | 0805 | | U5 input |
| R11 | 1 | 1.00 MΩ | 0805 | | U5 FB top |
| R12 | 1 | 562 kΩ | 0805 | | U5 FB bottom |
| R13 | 1 | 24.9 kΩ | 0805 | | LM5122 UVLO top |
| R14 | 1 | 3.92 kΩ | 0805 | | LM5122 UVLO bottom |
| R15, R16 | 2 | 100 kΩ | 0805 | | Q4 gate divider |
| R17, R47 | 2 | 1 kΩ | 0805 | | gate series |
| R18, R48 | 2 | 100 kΩ | 0805 | | gate pull-down |
| R19 | 1 | 49.9 kΩ 0.1 % | 0805 | | RFB2a |
| R20 | 1 | 825 Ω 0.1 % | 0805 | | RFB2b |
| R21 | 1 | 2.67 kΩ 0.1 % | 0805 | | RFB1 |
| R22, R23 | 2 | 7.50 kΩ | 0805 | | injection |
| R24 | 1 | 24.9 kΩ axial 1/4 W 1 % metal film, in a 2-pin turned-pin socket (swappable) | THT | | RCOMP |
| R25–R28 | 4 | 0 Ω | 0805 | | gate (tune) |
| R29, R30 | 2 | 10 kΩ | 0805 | | LS gate pull-down |
| R31, R32 | 2 | 3.3 Ω | 0805 | | LM5122 VIN filter |
| R33, R34 | 0 (DNP) | 4.7 Ω | 1206 | | snubber |
| R35, R36 | 0 (DNP) | 10 kΩ | 0805 | | MODE → FPWM |
| R37 | 1 | 5.36 kΩ | 0805 | | OVP top |
| R38 | 1 | 4.70 kΩ | 0805 | | OVP bottom |
| R42 | 0 (DNP) | trim | 0805 | | OVP trim |
| R39 | 1 | 1.0 kΩ | 0805 | | OVP base (Zener at 0.6 mA) |
| D12 | 1 | BAS70 | SOT-23 | | OVP: `BUV` to Q10 collector (replaces the earlier R41) |
| R54 | 1 | 10 kΩ | 0805 | | OVP: Q10 collector pull-up to `12V_BIN` |
| R50 | 1 | 4.7 kΩ | 0805 | | OVP latch emitter |
| R51, R53 | 2 | 10 kΩ | 0805 | | OVP latch |
| R52 | 1 | 47 kΩ | 0805 | | OVP latch B–E |
| JP2 | 1 | 0 Ω (DNP to disable latch) | 0805 | | |
| C51 | 1 | 1 nF 50 V | 0805 | | OVB filter |
| R40 | 1 | 4.7 kΩ | 1206 | | 12V_PROT bleeder |
| R43 | 1 | 36.5 kΩ | 0805 | | RT (250 kHz per phase, as LM5122EVM-2PH) |
| R44 | 1 | 3.32 kΩ | 0805 | | LM2576 FB top |
| R45 | 1 | 1.00 kΩ | 0805 | | LM2576 FB bottom |
| R46 | 1 | 47 kΩ | 0805 | | ON/OFF pull-up |
| RCS ×4 | 4 | 100 Ω | 0805 | | CS filters |
| RSLOPE ×2 | 2 | 100 kΩ | 0805 | | |

#### Capacitors
| Ref | Qty | Value | Package | Note |
|---|---|---|---|---|
| C1, C2, C5, C8, C49 | 5 | 100 nF 100 V X7R | 1206 | |
| C3, C6, C15 | 3 | 1 µF 100 V X7R | 1210 | |
| C4 | 1 | 0.22 µF 25 V X7R | 0805 | VCAP |
| C7 | 1 | 10 nF 100 V X7R | 0805 | ENABLE filter |
| C9 | 1 | 1.5 µF 16 V X7R | 0805 | TIMER |
| C10, C13, C14 | 3 | 470 µF 50 V low-ESR aluminium | radial 12.5 × 20 | 12V_PROT / 12V_BIN |
| C11, C12 | 2 | 10 µF 50 V X7R | 1210 | |
| C16 | 1 | 10 µF 10 V X7R | 0805 | 3V3_AON |
| C17 | 1 | 1 nF 50 V | 0805 | BUV |
| C18 | 1 | 4.7 µF 16 V X7R | 0805 | VSET filter |
| C19 | 1 | 1 µF 16 V X7R | 0805 | SS |
| C20 | 1 | 2.2 µF 16 V X7R | 0805 | RES |
| C21 | 1 | 68 nF 50 V X7R | 0805 | CCOMP |
| C22 | 1 | 560 pF 50 V C0G | 0805 | CHF |
| C23, C24 | 2 | 0.47 µF 25 V X7R | 0805 | CBST |
| C25, C26 | 2 | 10 µF 25 V X7R | 1206 | CVCC |
| C27, C28, C47 | 3 | 1 µF 50 V X7R | 0805 | VIN filters |
| C29–C40 | 12 | 10 µF 50 V X7R | 1210 | boost in/out ceramics |
| C41, C42 | 0 (DNP) | 1 nF 100 V | 0805 | snubber |
| C43–C45 | 3 | 330 µF 50 V low-ESR aluminium | radial 10 × 20 | VAMP bulk |
| C46 | 1 | 100 µF 50 V aluminium | radial 8 × 12 | LM2576 input |
| C48 | 1 | 1000 µF 25 V aluminium, ESR 30–100 mΩ | radial 10 × 20 | LM2576 output |
| C50 | 1 | 10 nF 100 V | 0805 | remote output |
| CCS ×2 | 2 | 100 pF C0G | 0805 | CS filters |

#### Protection and connectors
| Ref | Qty | Part | LCSC | Unit $ | Note |
|---|---|---|---|---|---|
| J1 | 1 | Amass XT60PW-M | C98732 | 0.60 [U] | battery |
| J2 | 1 | Molex 5566-04A vertical header (39-28-1043) | — | 1.00 [U] | VAMP to MB1; mating 5557-04R + 4 × 5556 terminals |
| J3, J4 | 2 | Molex Micro-Fit 3.0 43045-0812 vertical | — | 1.20 [U] | mating 43025-0800 + 43030 terminals |
| J5 | 1 | 2-pin 5.08 mm pluggable header + plug | — | 0.60 [U] | |
| F1 | 1 | Keystone 3568 ATM mini blade holder (30 A) + 15 A mini blade fuse | — | 1.20 [U] | VAMP |
| F2 | 1 | Bourns MF-R200 PTC (60 V, 2.0 A hold) | — | 0.40 [U] | 12V_AUX_FP (B2 limited at 0.30 A + backlight limited at 1.52 A) |
| F3 | 1 | Bourns MF-R030 PTC (60 V, 0.30 A hold) | — | 0.25 [U] | 12V_AUX_MB1 |
| F4, F5 | 2 | Bourns MF-MSMF110 class PTC 1206 6 V 1.1 A | — | 0.15 [U] | 5 V outputs |
| HS1 | 1 | TO-220 clip-on heatsink ≈ 20 °C/W | — | 0.50 [U] | U6 |
| TP | ~20 | test loops / pads | — | — | |

#### Rough cost
| Group | ≈ USD |
|---|---|
| ICs (U1–U7) | 32 |
| MOSFETs, small semis | 12 |
| Magnetics | 5 |
| Passives (≈ 110 parts) | 10 |
| Electrolytics (8) | 5 |
| Connectors, fuses, heatsink | 7 |
| **Board parts total** | **≈ 70** |
| Bare PCB (4-layer, 5 pcs, JLCPCB) | 15–30 [U] |

## Layout notes


All dimensions are design targets [I]. Mechanical facts about the radio case are measured [M, docs/hardware/baseboard-pcb.md].

#### Board and placement in the case
- Board 150 × 60 mm, 1.6 mm, four layers: L1 power + parts, L2 solid GND, L3 power pours (duplicate of the 15 A paths) and slow signals, L4 GND pour + bottom-side Kelvin returns. 2 oz outer copper if JLCPCB offers it on four layers [U].
- Four M3 holes, 3.4 mm plated, 4 mm from each corner, 6 mm keep-out pads.
- Where it sits: Main board 1 uses the stock outline (179.1 × 144 mm) and the case depth is about the same as the board depth (outside estimate ≈ 145 mm [M]), so Main board 2 stacks above the front strip of Main board 1 (x 15–165, y 0–60) on 55 mm M3 standoffs, clear of the heatsink row and the 2200 µF capacitors. The inner case depth is still unmeasured [U]. J1 (XT60) and J2 (Mini-Fit) sit on the rear-facing long edge (y = 60 mm on MB1 coordinates), so the battery wire runs over MB1 to the rear opening at the stock Quadlock position and J2 has a short drop cable to MB1 J2 just behind it. Height: MB1 1.6 + 55 standoff + 1.6 + ≤ 30 mm parts ≈ 88 mm < 100 mm inside [M].
- Keep total height ≤ 30 mm above the board (stack: MB1 1.6 + 55 mm standoffs + 1.6 + 30 ≈ 88 mm of the 100 mm inside; the MB1 heatsink top at ≈ 50 mm sits 5 mm under MB2) (tallest parts: 470 µF caps 20 mm, TO-220 + clip heatsink ≈ 30 mm, Mini-Fit header 13 mm). Case is 100 mm high inside [M].

#### Zones (left to right = power flow)
1. **Input zone (left edge):** J1 XT60 at the edge with two cable-tie slots (4 × 2 mm) behind it for strain relief (docs/hardware/baseboard-pcb.md). D1 and C1–C3 within 10 mm of J1. Q1 + U1 next, then D3 on `V_RP` (SMB and DO-218AB footprints side by side, fit one). D2 (same dual footprint) sits right after Q2 on `12V_PROT`.
2. **Hot-swap zone:** RS1 → Q2 in a straight line. U2 within 15 mm of RS1 with Kelvin traces from RS1's inner pad edges to U2 pins 1 and 2 (route them as a pair, no current in them). C8 at U2 pin 2. Q3 and the R2–R4 divider next to U2.
3. **Distribution:** `12V_PROT` pour feeds C10, L1, U6, U7 and the PTCs. L1 sits between the `12V_PROT` pour and the `12V_BIN` pour.
4. **Boost zone (centre):** the two phases mirrored about a centre line, U3 and U4 back to back in the middle so SYNCOUT → SYNCIN is < 15 mm and the shared COMP/SS/RES/UVLO nets are short. For each phase the hot loop is: input ceramics → RS → inductor → QL drain → QL source → PGND → input ceramics, and the output loop QL drain → QH → output ceramics → PGND → QL source. **Keep the output loop (QH drain ceramics back to QL source) as small as possible — it carries the pulsed current.** Put C37–C40 directly between QH drain and QL source on the top layer, < 5 mm.
5. **Output zone (right edge):** C43–C45, F1, J2 Mini-Fit at the edge facing Main board 1. OVP divider R37/R38 and Z3/Q10 near the bulk caps, with their sense taken from the bulk-cap pads, not from the switch area.
6. **Logic supply zone:** U6 TO-220 standing with the clip heatsink at the board edge where the fan air passes; D11, L4, C48 in a tight loop around U6 pins 1–3 (TI: short leads for CIN, the catch diode and the inductor). J3 and J4 next to each other on the long edge.

#### High-current paths
| Path | Current | Copper |
|---|---|---|
| J1 → D1/Q1 → RS1 → Q2 → L1 → `12V_BIN` | 16 A worst | Top pour ≥ 10 mm wide + L3 duplicate pour, stitched with ≥ 20 vias (0.4 mm drill) every 25 mm². 2 oz: ≈ 10 mm for ≤ 20 °C rise at 16 A on external layer [I, IPC-2152 rule of thumb] |
| `12V_BIN` → RS2/RS3 → L2/L3 → SW nodes | 7 A per phase | ≥ 5 mm per phase |
| QH → `VAMP` → bulk → F1 → J2 | 4.2 A cont., 10 A peaks | ≥ 5 mm |
| GND return from J2 to J1 | same | the L2 plane plus a top pour; amplifier return must not flow under U3/U4 AGND |

#### Grounding
- `GND` star point = J1 negative pin. From there: (a) the power ground pour under the boost and the hot-swap; (b) the amplifier return pins of J2; (c) a thin connection to the signal grounds of J3/J4.
- **AGND islands** under U3 and U4 (RT, SLOPE, FB divider bottom, SS, RES, COMP network, UVLO bottom resistor, OVP divider bottom), each joined to PGND at one point right at the IC's PGND pin, as TI asks for the PGND/AGND split.
- U3/U4 exposed pads: 9 vias of 0.3 mm in a 3 × 3 grid plus one 1.2 mm plated hole for back-side soldering (hand-assembly rule), all to the L2/L4 ground.
- `ENABLE`, `VSET_PWM`, `BOOST_EN` arrive on J3/J4 and stay away from the SW nodes (≥ 10 mm) and run over solid L2 ground. The VSET filter (R22, C18, R23) sits next to U3 FB, not next to J3.

#### Thermal
| Part | Loss (12 V, 108 W) | Measure |
|---|---|---|
| Q1, Q2 (D2PAK) | 0.4 W each (0.8 W at 16 A) | ≥ 6 cm² 2 oz pour on the drain tab, vias to L3 |
| RS1 | 0.39 W (0.72 W at 15.5 A) | wide pads |
| L2, L3 | 0.6–0.8 W each + core | keep 3 mm air gap to the electrolytics |
| Q6–Q9 (DPAK) | 0.3–0.5 W each | ≥ 3 cm² tab pour each, vias to L3/L4 |
| RS2, RS3 | 0.17 W each | |
| U6 LM2576 (TO-220) | 0.7 W at 1 A, 1.3 W at 2 A | clip heatsink, in the fan air path |
| D11 SB560 | 0.3–0.6 W | leads 3 mm above board |
Electrolytics are the life-limiting parts; keep them ≥ 10 mm from U6 and the inductors and on the intake side of the airflow.

#### Keep-outs and assembly
- No parts within 5 mm of the M3 holes on both sides.
- Fuse holder F1 needs finger access from above.
- Leave the D2 SM8S footprint clear on the bottom side (DO-218AB is thick and may need bottom clearance on spacers [U]).
- Hand assembly: all passives 0805 or larger; only U2 (VSSOP-10, 0.5 mm pitch) and U3/U4 (HTSSOP-20, 0.65 mm) are fine-pitch. Order: U2 → U3/U4 (hot air) → small parts → power parts → through-hole.
- Silkscreen every test point name; mark the `ENABLE` open-drain voltage warning ("up to 53 V") next to J4.

#### Bring-up order (bench, current-limited supply)
1. Fit input zone + U5 only: check 3V3_AON, parked current.
2. Fit U2 + Q2: pull `ENABLE` low with a jumper, check inrush on a scope (≈ 29 ms ramp), PGOOD.
3. Fit U6: check 5.31 V, ON/OFF behaviour.
4. Fit one boost phase with the slave unfitted? Not possible (shared COMP) — fit both, start at 9 V / 1 A limit, `BOOST_EN` high, `VSET_PWM` floating → expect 24.0 V. Then load steps with an electronic load.
5. OVP trim (section 4.10 of the schematic plan above) before Main board 1 is ever connected.

#### Clearance rules
- Nets that can reach the 53.3 V clamp — `VBAT`, `V_RP`, `ENABLE`, `V12_AON`, the D1/D3 TVS pads, U1, U2 pins 1–4, Q3 — keep **≥ 0.6 mm** to any other net on outer layers (IPC-2221 B2, 31–100 V, conservative reading [S secondary]); inner layers may use 0.1 mm (B1 internal) but keep 0.3 mm for margin.
- All other nets (≤ 30 V): JLCPCB 2 oz outer minimum 8 mil (0.2 mm) track/space [S jlcpcb.com] — use 0.25 mm.
- `SW1`/`SW2` (≤ 30 V, fast edges): 0.3 mm to quiet nets, ground-guarded.

## Decision log


Each row is my own decision (not settled in docs) with the reason. Labels: [S] sourced fact behind it, [I] my reasoning.

| Decision | Reason | Sources |
|---|---|---|
| **Two TVS additions, settled TVS kept:** D1 SMBJ33CA bidirectional at the XT60; the settled SMBJ33A / SM8S33AHM3 stays after the LM5069 (D2); a second identical dual footprint D3 is added after the LM74700, before the LM5069, and fitted on the first build | TI shows a bidirectional SMBJ33CA at the LM74700 input [S]. The LM5069 opens its FET on OVLO; a TVS behind an open FET cannot protect the hot-swap FET, the LM5069 or the LM74700 from the surge [I]. Settled order not changed, only added to; the docs now name the upstream position too | LM74700-Q1 §10.1.1.3; LM5069 pin functions |
| Reverse FET is **CSD19536KTT** (same as the hot-swap FET), not the IPD048N06L3 | 0.8 W instead of ≈ 1.4 W at 16 A; 100 V instead of 60 V; one part number for both | CSD19536KTT §4.1 [S]; loss maths [I] |
| Hot-swap FET **CSD19536KTT** | TI's own LM5069 example FET, listed for hot swap, 100 V, D2PAK | LM5069 §9.2.1 [S] |
| LM74700 **EN tied to `12V_PROT`** through 100 kΩ | 0.9 µA instead of 80–130 µA when parked; body diode carries the µA loads and the start of inrush | LM74700 §6.5 [S] |
| LM5069 **UVLO 8.96 V / 7.96 V, OVLO 27.3 V / 26.0 V** | UVLO just below the LM5122 9 V minimum; OVLO below the TAS5830 30.5 V mute, because a boost passes its input straight through when VIN > VOUT | LM5069 Eq. 21–24; TAS5830 §6.4.7.5.5 via docs [S] |
| **Parked shutdown by a PNP (MMBT5401) switching the UVLO/OVLO divider supply** from `ENABLE` | Zero divider current when parked; also the latch-reset path; `ENABLE` unplugged = off | [I] |
| RS1 = 3 mΩ, PLIM = 50 W (R7 15.4 kΩ; Eq. 9 has a minus sign, checked against TI's worked example), CTIMER = 1.5 µF | Current limit 16.2–20.5 A just above the 15.5 A worst case and below the 20 A battery fuse; fault time ≥ 1.6 × the 29 ms start into 11 mF | LM5069 Eq. 1, 9, 12–14 [S], maths [I] |
| **LC filter 1 µH / ≈ 1 mF** between the hot-swap output and the boost input; LM2576, remote switch and aux feeds tap before it | 80 dB at the 500 kHz combined ripple; boost noise stays off the logic feeds; Middlebrook margin > 10× | [I] |
| LM5122 **RT = 36.5 kΩ** (250 kHz per phase) — corrected from 18.0 kΩ | TI's two-phase LM5122EVM-2PH (SNVU205) uses 36.5 kΩ on the master RT for 250 kHz; my first reading of Table 1 was wrong | SNVU205 BOM + schematic [S] |
| Boost phase sense **7 mΩ**, slope **100 kΩ**, UVLO 24.9 k / 3.92 k (8.82 V start), SS 1 µF, RES 2.2 µF | Per TI §8.2 procedure scaled to 6.8 A peak per phase and two UVLO hysteresis currents | LM5122 Eq. 6, 11, 28, 39 [S] |
| **Compensation sized for the smallest output capacitance** (MB2 alone, ≈ 1 mF): RCOMP 24.9 kΩ, CCOMP 68 nF, CHF 560 pF | Stable on the bench without MB1 and with MB1's 8.8 mF; load-step dip the same in both cases | LM5122 Eq. 46–50 [S], [I] |
| **`BOOST_EN` defaults to off** (Q4 holds UVLO low unless ESP32 #1 drives `BOOST_EN` high); LM5069 PGD also holds UVLO low through D5 | A reset or unplugged ESP32 leaves the amplifier rail at battery voltage, never at a boosted voltage; the boost cannot start into a hot-swap still in inrush | [I] |
| **OVP per TI Figure 36 with a BZX84B12 Zener run at 0.6 mA (R39 1 k) and divider 5.36 k / 4.70 k**, trip 29.75 V nominal (28.7–30.4 V), bench-trim footprint | The docs ask for a Zener cutoff at ≈ 29.5 V; a scaled low-voltage 2 % Zener is tighter than a 27 V 5 % part | LM5122 §8.1.5 [S], maths [I] |
| ESP32 #1 (Main board 1) owns `VSET_PWM`, `BOOST_EN`, `REMOTE_EN` and reads `PGOOD`; ESP32 #2 (Faceplate) owns `ENABLE` | ESP32 #1 controls the amplifiers and their sequencing; ESP32 #2 owns wake and sleep (docs/hardware/power.md wake split) | pin-plan.md listed these as unassigned [U] |
| **5 V Schottky on the receiving boards**, one SS34 per dev board, and one PTC per 5 V output on MB2 | Two dev boards with USB each: each needs its own back-feed block; "each output of Main board 2 gets its own fuse" (docs) | docs power.md, baseboard-pcb.md [S] |
| LM2576: 150 µH, 1000 µF 25 V (ESR 30–100 mΩ), SB560 through-hole catch diode, clip-on heatsink | E·T 82 V·µs → 21–27 % ripple; ESR floor for stability; leaded diode preferred for hand assembly | LM2576 Eq. 7–11 [S] |
| **Always-on 3.3 V from TPS7A1601** (5 µA IQ, 60 V) and **V12_AON through 1 kΩ** (the TPS7A1601 was later marked DNP, because the Faceplate board only uses `V12_AON`) | µA-class always-on supply asked for by the docs; 60 V input survives the 53.3 V clamp | TPS7A16 §6.5 [S] |
| **AMP_REMOTE switch BTS4140N** (60 V, protected, 0.7–1.2 A short-circuit current) | Protected high-side switch in a hand-solderable SOT-223 | BTS4140N datasheet [S] |
| **Connectors:** J2 Mini-Fit Jr. 2×2 for the amplifier rail (2 pins each way, 18 A), J3/J4 Micro-Fit 3.0 2×4 for MB1 and Faceplate signals, J5 5.08 mm pluggable terminal for the remote | Latching, rated well above load; same families already chosen in the docs | docs baseboard-pcb.md [S] |
| Amplifier-rail fuse **F1 15 A ATM mini blade in a Keystone 3568 holder**; PTCs on all aux outputs | "each output gets its own fuse or eFuse"; boost cannot limit an output short (body-diode path), the LM5069 breaker is the main protection, the fuse the backup | docs [S], Keystone 3568 30 A rating [S, distributor] |
| **Bleeder 4.7 kΩ on `12V_PROT`** | The disabled LM5069 leaks ≈ 60 µA through an internal 1 MΩ; without a bleeder `12V_PROT` floats to a few volts and half-enables U1, U6 and the LM5122s | LM5069 §7.5 note 1 [S] |
| Four-layer board, star ground at J1, AGND islands under U3/U4 | 16 A paths, two-phase boost hot loops | [I] |
| First build uses the **PROD Tech PSPMAA1770-220M-CGP** inductors; the decided TAI-TECH part stays the alternative | Current-limit maximum 12.5 A exceeds the TAI-TECH 10 A saturation | [S] ratings, [I] |
| **Decisions of 2026-12-01:** keep the LM74700-Q1 (LM74800 load-disconnect variant deferred to the next iteration); OVP trip window 28.7–30.4 V accepted; R24 (RCOMP) as a through-hole resistor in a turned-pin socket | user | [user] |
| **Inner case depth taken as ≈ 142 mm** (outside estimate 145 mm minus ≈ 2.5 mm walls/headroom), i.e. about the 144 mm stock board depth → no room beside MB1; MB2 stays stacked on 55 mm standoffs | decided 2026-12-01; measurement log outside estimate [M] | [I] |
| **EMC:** keep the existing tuning hooks — gate resistors R25–R28 (0 Ω, raise to 2.2–4.7 Ω to slow the switching edges), RC snubbers R33/C41, R34/C42 (DNP, fit if SW rings), input LC filter L1 (80 dB at 500 kHz), solid L2 ground plane, small hot loops; add a chassis-bond pad at each mounting hole | boost edges are the main VHF source near DAB+ | LM5122 §8.2.2.18 snubber guidance [S]/[I] |

## Open points when the design was finished


| # | Issue | Why it matters | What to do | Label |
|---|---|---|---|---|
| 1 | **LM5069 parked current 480–650 µA (disabled)** plus ≈ 60 µA SENSE→OUT leak | Uses 55–75 % of the < 1 mA whole-system parked target before the Faceplate wake circuit is counted | Measure on the bench. If the total exceeds 1 mA, options: (a) accept and relax the target (a stock radio draws 1–5 mA [U, docs]); (b) **researched:** replace the LM74700-Q1 by an LM74800-Q1 (2.87 µA shutdown, drives a back-to-back load-disconnect FET) — MB2 parked current would fall to ≈ 0.01–0.03 mA; see the LM7480-Q1 notes; (c) replace the LM5069 (would change a settled decision) | [S] current values, [I] consequence |
| 2 | **Resolved:** LM5122 frequency — TI's LM5122EVM-2PH uses RT 36.5 kΩ for 250 kHz per phase; R43 corrected from 18.0 kΩ. Still scope SW1/SW2 at bring-up (expect 250 kHz, 180° apart) | — | — | [S] |
| 3 | **Resolved:** first build uses PSPMAA1770-220M-CGP (23 A sat, 12 A rms, 7.0 mm tall); both drawings read (the inductor notes) and a shared 4.6 × 13 mm pad pattern defined that fits either part | — | confirm the PSPMAA "c" dimension at layout | [S]/[I] |
| 4 | Loop compensation with 1–10 mF output and a cable between the boards. **Cross-checked** against TI's two-phase LM5122EVM-2PH (RCOMP 59 k / 22 nF / 330 pF at 4 mΩ, 1.3 mF): ours is ≈ 3× lower bandwidth, i.e. more conservative | Two-phase modelling (RS/2, L/2) and the cable are still assumptions | Load-step test on MB2 alone and with MB1; raise RCOMP towards 50–60 k if droop is too large | [S]/[I] |
| 5 | OVP accuracy 28.7–30.4 V at 25 °C, +0.8 V at 85 °C (revised: Zener current raised to 0.6 mA after reading the onsemi low-current data) | Upper end at the TAS5830 30.5 V typ mute (no minimum given) | Trim on the bench with R42; consider a TLV431-based comparator in a later revision | [I] |
| 6 | **Resolved:** OVP now latches (Q12 MMBT3906 + Q10 thyristor pair, reset only by a power cycle via `ENABLE`); JP2 lets the latch be disabled on the bench | — | verify trip and latch with a lab supply before connecting MB1 | [I] |
| 7 | LM5069 OVLO at 27.3 V stops the whole system during a 24 V jump start? No — 24 V < 26 V (OVLO falling) so it runs; but a hot-swap start during a 24 V jump start (64 ms) may time out | A latched-off board after a jump start | Toggle `ENABLE` to restart (firmware on the Faceplate board) | [I] |
| 8 | Full power at the 8.7 V corner reaches the hot-swap current limit (16.2 A min). **Answered:** battery sense provided by Faceplate R40 (68 k/10 k from 12V_AUX_FP → GPIO34, alternative to the ignition tap); ESP32 #2 sends it to ESP32 #1 over the UART; firmware limits audio power below ≈ 10.5 V | — | firmware | [I] |
| 9 | 5 V headroom at the dev-board pin. **Re-computed** with the Vishay SS34 curve (0.38–0.40 V at 0.5 A, 25 °C; 0.45 V at −40 °C) and the PTC (≤ 0.2 Ω × 0.5 A = 0.1 V): nominal 5.31 − 0.1 − 0.40 = 4.81 V; worst (FB low 5.15 V, −40 °C) 4.60 V. AMS1117 dropout ≤ 1.3 V at 0.8 A [S docs] → at the dev board's ≈ 0.25–0.5 A it needs ≈ 4.3–4.5 V ✔ but thin at the cold corner | Low battery is not the issue here (LM2576 regulates); only tolerance stack | If the bench shows < 4.7 V, raise R44 to 3.40 kΩ (5.41 V, still ≤ 5.5 V for TCAN VCC) | [S]/[I] |
| 10 | **Resolved:** HTC LM2576HV datasheet (R1.4.0, read in Chrome): VIN 63 V abs max, 60 V recommended, ON̄/OFF −0.3 V … VIN (same polarity as TI), TJ 150 °C, TO-220-5 θJA 65 / θJC 5 °C/W (TI quotes 0.4 °C/W bottom). With θJC 5: ΔT = 1.3 W × (5 + 1 + 20) = 34 °C → TJ ≈ 94 °C at 60 °C ambient ✔ — the HTC part is an acceptable LCSC source | — | — | [S] |
| 11 | L4 TMPC1206HP-151 DCR 300 mΩ. **Checked:** an LCSC search found no shielded 150 µH ≥ 3 A part below ≈ 280 mΩ in 12 × 12 mm (others: CYH127-150UH 280 mΩ / 1.42 A; TDK SLF12575T-151M1R5 1.5 A) → keep TMPC1206HP-151MG-D: 0.3 W at the expected 1 A, 1.2 W only at the 2 A design maximum | — | if the 5 V load grows, use the Bourns 2100LL-151 through-hole toroid (not verified) | [S]/[I] |
| 12 | **Mostly resolved:** 2N7002, MMBT5401, MMBT3904, MMBT3906 (same onsemi family), BZX84B12, BAS70, SS34, Bourns MF-R read (see the small-parts research below). Still unread: Bourns MF-MSMF 1206 PTC, Mini-Fit drawing (Micro-Fit SD-43045-005 read in Chrome: circuits 1 and 2 share a column), Keystone 3568 (distributor rating 30 A only) | Pin numbering of Micro-Fit headers | Read the Molex SD drawings in a browser before layout | [S]/[U] |
| 13 | ~~IPD048N06L3 values~~ **resolved**: read from the rendered Infineon PDF — 4.8 mΩ max at 10 V, Qg 37 nC (0–4.5 V), plateau 3.7 V, Qrr 60 nC, tr/tf 5/12 ns | — | — | [S] |
| 14 | **Answered:** LM5069MM-1/NOPB is $2.82 (1 pc, DigiKey, 255 in stock) or $3.91 (Mouser, 9 988 in stock); LCSC $9.51 1 pc / $5.82 at 100+ and out of stock when checked → buy at DigiKey/Mouser; board cost ≈ $6 lower | — | — | [S search summary] |
| 15 | Ground loop through Quadlock A11/A12/A13 (Faceplate board) and the XT60 negative | Amplifier current could share the Faceplate link ground | Keep MB2 star at J1; Faceplate board ties A11/A12/A13 to its ground per docs; measure hum | [I] |
| 16 | **Resolved:** `ENABLE` idles at battery voltage (≤ 53 V); Faceplate Q1/Q2 are onsemi 2N7002LT1G, VDSS 60 V [S] | — | — | [S] |
| 17 | **Checked** against CSD19536KTT Figure 4-10 (SOA, single pulse, TC 25 °C, RθJC 0.4 °C/W): read by eye, the 10 ms line passes ≈ 8–10 A at 30 V and even the DC line sits at a few amps there (≈ 60–90 W), above the 50 W power limit for up to 122 ms; derate for case temperature as before | SOA ✔ with margin (graph-reading accuracy ±30 %) | — | [S graph]/[I] |
| 18 | **Resolved:** JLCPCB offers 1 or 2 oz finished outer copper on 4-layer boards (min trace/space 8 mil at 2 oz) and 2 oz inner copper with the 1.6 mm JLC2313 stackup + 2 oz outer → specify 4-layer, 1.6 mm, JLC2313, 2 oz outer / 2 oz inner for MB2 and MB1 | — | — | [S jlcpcb.com help "Copper Weight"] |
| 20 | LM5069 power-limit equation: the design formula (Eq. 9, minus sign, confirmed on the page image) and the §7.5 spec points (which fit a plus sign) disagree by ≈ 2.4 mV of sense voltage, i.e. ≈ ±10 W at 27 V | Inrush power in Q2 could be 40–60 W instead of 50 W | Scope VDS(Q2) and current at plug-in; SOA margin (87 W) covers either | [S]/[I] |
| 19 | Cavity depth and where MB2 physically sits | Board outline and connector positions | Measure the inner case depth (docs list it as still to measure) | [U] |

## Part research and sources

One subsection per part or topic, with the datasheet sections and distributor pages the values above come from.

### Infineon BTS4140N — protected high-side switch (AMP REMOTE output)


Datasheet (Infineon, 2004-01-27, via Farnell): https://www.farnell.com/datasheets/46091.pdf. LCSC C59442: https://www.lcsc.com/product-detail/C59442.html. Infineon product page: https://www.infineon.com/cms/jp/product/power/smart-low-side-high-side-switches/high-side-switches/classic-profet-24v-automotive-smart-high-side-switch/bts4140n/

#### Facts used [S]
| Item | Value | Where |
|---|---|---|
| Package | SOT-223. Pin 1 IN, 2 Vbb, 3 OUT, 4 (tab) Vbb | Pin table (p.1–2) |
| IN | "activates the power switch in case of connection to GND" (current-controlled input); IIN(on) 0.3 typ / 1 mA max; driver must sink > 1 mA; input pin DC ±15 mA max | p.2, p.6 |
| Supply abs max | 60 V; overvoltage clamp Vbbin(AZ) 62 min / 68 typ V | p.3, p.5 |
| Operating voltage | 4.9–60 V | p.5 |
| RON | 1 typ / 1.5 max Ω at 25 °C, 150 mA, Vbb 9–52 V | p.4 |
| Standby current | 2 typ / 10 max µA (IN open) | p.5 |
| Short-circuit current | initial peak ≤ 1.2 A (−40 °C), 0.9 A typ at 25 °C, ≥ 0.2 A at 150 °C; repetitive 0.7 A typ | p.5 |
| Thermal trip | ≥ 150 °C, 10 K hysteresis | p.5 |
| Load dump | tested with RI = 2 Ω, td = 400 ms | p.3 |
| Turn-on / off | 45 / 40 µs typ (RL 270 Ω, 13.5 V) | p.4 |

#### Use [I]
`AMP_REMOTE` output to the external subwoofer amplifier remote input (a few mA to tens of mA). IN is pulled to GND by a 2N7002-class N-FET driven from the ESP32 #1 `REMOTE_EN` line; a 10 kΩ resistor keeps IN open (off) by default because the FET gate has a pull-down. At 50 mA the drop is ≤ 75 mV.

### Boost inductors


#### TAI-TECH TMPA1265SP-220MN-D (first choice in the docs, now the alternative to the PSPMAA1770) — JLCPCB/LCSC C357119
Source: https://jlcpcb.com/partdetail/C357119 (read 2026-12-01) [S, distributor]
| Item | Value |
|---|---|
| L | 22 µH ±20 % |
| Isat | 10 A |
| Rated (heating) current | 8 A |
| DCR | 31 mΩ |
| Size | 13.5 × 12.6 mm SMD |
The manufacturer drawing was read afterwards; height and land pattern are in the TMPA1265SP-220MN-D drawing section below.

#### Second source with more margin: PROD Tech PSPMAA1770-220M-CGP — LCSC C49308184
Source: https://www.lcsc.com/product-detail/C49308184.html (read 2026-12-01) [S, distributor]
| Item | Value |
|---|---|
| L | 22 µH ±20 % |
| Isat | 23 A |
| Rated current | 12 A |
| DCR | 25 mΩ |
| Size | 17.5 × 17 mm SMD, molded |
| Grade | consumer |
Datasheet PDF (https://www.lcsc.com/datasheet/C49308184.pdf) refused curl and WebFetch; land pattern and height not verified [U].

Other candidates seen in search (not verified): Würth 74435582200 (WE-HCI, 22 µH, 15 A rated, 7 mΩ), Codaca CSBX2212-220M (15 A / 27 A sat), FANGCHENG FC-SE2918-220M (15 A / 30 A sat, LCSC C2962789) [U].

#### Use [I]
Per phase at 9 V in, 108 W out, 91 % efficiency: input 13.2 A total, 6.6 A average per phase. Ripple and peak are computed in the schematic plan. The TMPA1265 has 10 A saturation and 8 A heating rating, so it is close to its limits at the 8.7 V start-up corner; the PSPMAA1770 has more than double the saturation margin. The board reserves an 18 × 18 mm area per inductor so either part fits; the exact land pattern is chosen once both drawings are read.

#### PSPMAA1770-220M-CGP datasheet (A4.0, 2025-06-18), read in Chrome 2026-12-01 [S]
Source: https://www.lcsc.com/datasheet/C49308184.pdf, page 3.
- Body A 17.0 ± 0.5 × B 17.5 ± 1 mm, height C 7.0 mm max, terminal D 12.0 ± 0.3, E 3.0 ± 1 mm.
- Land pattern: pad a 13 mm (typ) × b 3.1 mm, pad gap c 4.8 mm (typ) — as drawn, c is the spacing between pad inner edges ... check drawing at layout [U on c definition].
- 22 µH ±20 %, DCR 25 typ / 26.5 max mΩ, Irms 12 A (ΔT ≈ 40 °C), Isat 23 A (L drop ≈ 30 %), −40…125 °C, test 100 kHz / 1 V.

#### TMPA1265SP-220MN-D drawing (TAI-TECH datasheet, read in Chrome) [S]
https://www.lcsc.com/datasheet/C357119.pdf, p.1: A 13.5 ± 0.5, A′ 12.6 ± 0.3, B 12.6 ± 0.2, **height C 6.2 ± 0.3 mm**, D 2.3 ± 0.3 mm. Recommended pattern: overall L 14.5 mm, gap G 8.0 mm, pad height H 5.0 mm → two pads 3.25 × 5.0 mm, inner edges ±4.0 mm, outer edges ±7.25 mm from centre.

#### Shared footprint for both inductors [I]
PSPMAA1770: body 17.0 × 17.5 mm, terminals E ≈ 3 mm, pads 3.1 × 13 mm per the table (its "c = 4.8" dimension is ambiguous in the drawing [U]); with terminals at the body ends the pads sit at about ±5.4 … ±8.5 mm.
A combined pad from ±4.0 to ±8.6 mm (4.6 mm wide) × 13 mm tall covers both parts' terminals; keep-out 18 × 18 mm, max height 7.0 mm. Check against both drawings at layout time.

#### L1 input-filter inductor — KOHERelec MDA1050-1R0M (LCSC C2847558), datasheet read in Chrome [S]
https://www.lcsc.com/datasheet/C2847558.pdf: 1.00 µH ±20 %, temperature-rise current 25.0 A, saturation 33.0 A (L −30 %), DCR 2.60 typ / 3.00 max mΩ; body 11.0 × 10.0 × 4.8 mm; terminal E 2.5 mm; land pattern 12.5 mm overall, 5.4 mm gap, 3.5 mm pad height; −55…+155 °C; **AEC-Q200**.
Loss at 16 A worst case: 16² × 3.0 mΩ = 0.77 W; at 11 A 0.36 W [I]. Saturation 33 A > LM5069 circuit-breaker maximum 43 A? No — 33 A < 43 A: during a hard short the inductor saturates before the breaker trips; L1 then acts as a wire for ≤ 1.2 µs (tCB) — harmless [I].

### LM2576HV-ADJ — 5 V logic rail buck


Datasheet: https://www.ti.com/lit/ds/symlink/lm2576.pdf — SNVS107G, revised March 2023.

#### Facts used [S]
| Item | Value | Where |
|---|---|---|
| Pins (TO-220-5 KC / TO-263-5 KTT) | 1 VIN, 2 OUTPUT (switch node), 3 GROUND, 4 FEEDBACK, 5 ON/OFF; tab = GND | Table 5-1 (p.3) |
| ON/OFF | "High = OFF and low = ON … Do not leave this pin float" | Table 5-1 |
| Max supply (HV) | 63 V abs max; 60 V recommended | §6.1, §6.3 (p.4) |
| ON/OFF pin voltage | −0.3 V ≤ V ≤ +VIN | §6.1 |
| Thermal | TO-220: RθJA 32.4 °C/W (JEDEC 4-layer simulation), RθJC(bot) 0.4 °C/W; TO-263: 42.6 °C/W | §6.4 |
| Feedback voltage (ADJ) | 1.193 / 1.23 / 1.273 V over 8–60 V, 0.5–3 A, full temperature | §6.9 (p.6) |
| VSAT | 1.4 typ / 1.8 V at 3 A, 25 °C; 2 V over temperature | §6.10 (p.7) |
| Max duty | 93 % min / 98 % typ | §6.10 |
| Current limit | 4.2 / 5.8 / 6.9 A at 25 °C; 3.5–7.5 A over temperature | §6.10 |
| IQ | 5 / 10 mA running | §6.10 |
| Standby current | 50 typ / 200 max µA (ON/OFF = 5 V) | §6.10 |
| ON/OFF levels | VIH (off) ≥ 2.2 V at 25 °C, ≥ 2.4 V over temperature; VIL (on) ≤ 1.0 V at 25 °C, ≤ 0.8 V over temperature; IIH 12/30 µA at 5 V | §6.10 |
| ON/OFF use | "can be safely pulled up to +VIN without a resistor"; must not be left open | §8.1.8 (p.17) |
| Switching frequency | 52 kHz fixed; ~11 kHz when FB < 0.58 V (short circuit) | §7.4.3, Eq. 6 |
| CIN | ≥ 100 µF electrolytic close to the pins; ripple rating ≥ 1.2·(tON/T)·ILOAD | §8.1.1 (p.15) |
| VOUT | VOUT = VREF·(1 + R2/R1), VREF 1.23 V, R1 between 1 k and 5 k, 1 % metal film | §8.2.2.2.1, Eq. 7–8 (p.22) |
| E·T | (VIN − VOUT)·(VOUT/VIN)·1000/f[kHz] (V·µs) → read inductor region from Fig. 8-8 | Eq. 9 (p.22) |
| Inductor current rating | ≥ 1.15 × ILOAD, rated for 52 kHz | §8.2.2.2.2 |
| COUT stability | COUT ≥ 13 300 · VIN(max) / (VOUT · L[µH]) µF; ESR below 0.03 Ω can cause instability; ripple rating ≥ 1.5 × ΔIL | Eq. 11, §8.1.4 |
| COUT voltage | ≥ 1.5 × VOUT | §8.2.2.2.3 |
| Catch diode | Schottky, current ≥ 1.2 × ILOAD (≥ current limit if a sustained short must be survived), VR ≥ 1.25 × VIN(max) | §8.2.2.2.4 (p.23) |
| Post-filter option | 20 µH + 100 µF gives ~10× lower ripple | §8.1.6 |
| Power dissipation | PD = VIN·IQ + (VO/VIN)·ILOAD·VSAT | Eq. 11 (p.26) |

#### Notes [I]
- Figure 8-8 (LM2576HV-ADJ inductor chart, p.21) read from the rendered page: E·T ≈ 82 V·µs at 2 A falls on the L100 / H150 region boundary, so TI's chart asks for 100–150 µH; the chosen 150 µH (from the ripple equation, 21–27 %) agrees [S chart, I reading].

### LM5069-1 — hot-swap / inrush limiter


Datasheet: https://www.ti.com/lit/ds/symlink/lm5069.pdf — SNVS452G, revised January 2020. Local copy `design-work/datasheets/lm5069.pdf/.txt`.

#### Facts used [S]
| Item | Value | Where |
|---|---|---|
| Package | DGS VSSOP-10, 0.5 mm pitch. Pins: 1 SENSE, 2 VIN, 3 UVLO, 4 OVLO, 5 GND, 6 TIMER, 7 PWR, 8 PGD, 9 OUT, 10 GATE | §6, Pin Functions (p.3) |
| VIN, SENSE, OUT, PGD, GATE, UVLO abs max | 100 V (VIN 100 V only while disabled or momentary, because GATE ≈ VIN + 12 V) | §7.1 note 3 (p.4) |
| OVLO abs max | 7 V | §7.1 |
| **VIN to SENSE abs max** | **±0.3 V** (so VIN pin cannot be switched separately from the sense resistor) | §7.1 |
| Recommended VIN | 9 V to 80 V | §7.3 |
| **Input current enabled** | **1.3 mA typ, 1.6 mA max** | §7.5 (p.5) |
| **Input current disabled** (UVLO < 2.5 V or OVLO > 2.5 V) | **480 µA typ, 650 µA max** | §7.5 |
| POR: insertion timer starts / all functions enabled | 7.6 typ, 8 max V / 8.4 typ, 9 max V; 90 mV hysteresis | §7.5 |
| UVLO threshold / hysteresis current | 2.45/2.5/2.55 V; 12/21/30 µA | §7.5 |
| OVLO threshold / hysteresis current | 2.4/2.5/2.6 V; 12/21/30 µA | §7.5 |
| UVLO/OVLO delay | 55 µs to GATE high, 11 µs to GATE low | §7.5 |
| Current limit V_CL (VIN − SENSE) | 48.5 / 55 / 61.5 mV; response 45 µs | §7.5 (p.6) |
| Circuit breaker V_CB | 80 / 105 / 130 mV; response 0.44 typ / 1.2 max µs | §7.5 |
| Power-limit sense voltage | 19/25/31 mV at SENSE−OUT 48 V, RPWR 150 kΩ | §7.5 |
| Gate drive | source 10/16/22 µA; gate 11.4/12/12.6 V above OUT | §7.5 |
| TIMER thresholds | upper 3.76/4/4.16 V; LM5069-1 re-enable at 0.3 V | §7.5 |
| TIMER currents | insertion 3/5.5/8 µA; fault detection 51/85/120 µA | §7.5 |
| PGD | open drain; active (high) when VDS < 1.25 V; low when VDS > 2.5 V; off leakage 5 µA max at 80 V | Pin Functions, §7.5 |
| SENSE input current | 23 µA enabled | §7.5 |
| RSNS equation | RSNS = V_CL,MIN / I_LIM (Eq. 1) | §9.2.1.2.1 (p.18) |
| Power limit minimum | V_SNS = PLIM·RSNS/VDS must be ≥ 5 mV (Eq. 7, 8) | §9.2.1.2.3 (p.20) |
| RPWR | RPWR = 1.30×10^5 × RSNS × (PLIM − 1.18 mV × VDS/RSNS) (Eq. 9). The minus sign is lost in the text extraction but **confirmed on the rendered page image (p.20)**; TI's Eq. 10 example gives 14.9 kΩ and its chosen 15.8 kΩ "sets a 39.23-W power limit" (15.8 k / 520 + 8.85 = 39.23 ✔). Oddity: the §7.5 spec points (25 mV at 48 V / 150 kΩ and 24 V / 75 kΩ) fit RPWR / (1.3e5 × VDS) **+** 1.18 mV better than minus — so bench-check the actual power limit from the inrush waveform [S/I] | §9.2.1.2.3 (p.20) |
| Start time in power limit | t_start = (C_OUT/2) × (V_IN,MAX²/PLIM + PLIM/I_LIM²) (Eq. 12) | p.21 |
| Timer | C_TIMER = t_flt × i_timer(typ) / v_timer(typ) × 1.5, with 85 µA and 4 V (Eq. 13); t_flt = C_TIMER × 4 V / 85 µA (Eq. 14) | p.21 |
| SOA extrapolation | I_SOA(t) = a·t^−m, derate by (TJ,ABSMAX − TC,MAX)/(TJ,ABSMAX − 25 °C) (Eq. 15–20) | p.21 |
| UVLO/OVLO single divider (R1 top, R2, R3 bottom) | R1 = (VUVH − VUVL)/21 µA; R3 = 2.5·R1·VUVL / (VOVH·(VUVL − 2.5)); R2 = 2.5·R1/(VUVL − 2.5) − R3; VOVL = (R1+R2)·(2.5/R3 − 21 µA) + 2.5 (Eq. 21–24) | §9.2.2 (p.23) |
| TI's example FET | CSD19536KTT (100 V, D2PAK) — SOA 30 V/9 A for 10 ms, 30 V/20 A for 1 ms | p.19–21 |

#### Consequences [I]
- **Parked current:** even disabled, the LM5069 takes 480–650 µA from VIN. That alone is half or more of the < 1 mA whole-system parked target in docs/hardware/power.md. Its VIN cannot be switched separately because VIN–SENSE is limited to ±0.3 V. Recorded as a risk in the open points.
- **POR at 8.4–9 V:** the hot-swap drops out during a deep crank. Same outcome the docs already accept for the ESP32 (clean reboot).

### LM5122 — synchronous boost controller (two-phase master/slave)


Datasheet: https://www.ti.com/lit/ds/symlink/lm5122.pdf — SNVS954H, February 2013, revised June 2017. Local copy `design-work/datasheets/lm5122.pdf/.txt`.

#### Pinout, 20-pin HTSSOP (PWP) with exposed pad [S] (p.4–6)
| Pin | Name | Pin | Name |
|---|---|---|---|
| 1 | SYNCOUT | 20 | BST |
| 2 | OPT | 19 | HO |
| 3 | CSN | 18 | SW |
| 4 | CSP | 17 | VCC |
| 5 | VIN | 16 | LO |
| 6 | UVLO | 15 | PGND |
| 7 | SS | 14 | RES |
| 8 | SYNCIN/RT | 13 | MODE |
| 9 | AGND | 12 | SLOPE |
| 10 | FB | 11 | COMP |
| EP | no electrical connection, "must be soldered to the large ground plane" | | |

#### Ratings [S]
| Item | Value | Where |
|---|---|---|
| VIN, CSP, CSN abs max | 75 V | §6.1 (p.6) |
| BST–SW, FB, MODE, UVLO, OPT, VCC abs max | 15 V | §6.1 |
| SW abs max | −5 V to 105 V; BST 115 V | §6.1 |
| SS, SLOPE, SYNCIN/RT abs max | 7 V; COMP, RES, SYNCOUT 7 V | §6.1 |
| CSP to CSN abs max | ±0.3 V | §6.1 |
| Recommended VIN | 4.5–65 V; CSP/CSN common mode 3–65 V | §6.3 |
| Thermal (20-pin) | RθJA 36 °C/W, RθJC(bot) 1.7 °C/W | §6.4 |
| Shutdown current (UVLO = 0 V) | 9 typ / 17 max µA | §6.5 (p.7) |
| Operating current non-switching | 4 / 5 mA | §6.5 |
| VCC regulation | 6.9 / 7.6 / 8.3 V | §6.5 |
| UVLO threshold | 1.17 / 1.2 / 1.23 V; hysteresis current 7/10/13 µA; standby (shutdown) threshold 0.3/0.4/0.5 V | §6.5, §7.3.1 |
| UVLO pin | max 15 V, "can be clamped with an external zener"; must not float | §7.3.1 (p.16) |
| FB reference | 1.188 / 1.2 / 1.212 V; bias 5 nA | §6.5 (p.8) |
| **Slave mode threshold (FB rising)** | **2.7 typ, 3.4 max V**; FB sampled at initial power-on and latched | §6.5, §7.4.4 (p.24) |
| COMP VOH | ≥ 3.4 V at VCC 12 V (2.75 V at VCC 4.5 V) | §6.5 |
| Oscillator | RT = 9×10⁹ / f (Eq. 4); RT 20 kΩ → 400/450/500 kHz | §7.3.3, §6.5 |
| Max recommended internal oscillator (master) | 2 MHz → 1 MHz switching | Pin functions SYNCIN/RT |
| SYNCOUT | high ≥ 3.3 V at −1 mA | §6.5 |
| OPT threshold | 2/3/4 V | §6.5 |
| Soft-start current | 7.5 / 10 / 12 µA | §6.5 |
| Forced LO off-time | 330/400 ns at VCC 5.5 V | §6.5 |
| Min LO on-time | 150 ns (RSLOPE 20 k) – 300 ns (200 k) | §6.5 |
| Cycle-by-cycle current limit | CSP−CSN 65.5 / 75 / 87.5 mV (−40…125 °C) | §6.5 (p.9) |
| Current sense gain | 10 V/V | §6.5 |
| HO/LO drivers | ~1.9–2 A source, 3.2 A sink | §6.5 |
| BST charge pump | 100/200 µA; BST–SW 5.3/6.2/6.75 V at VIN = SW = 9 V | §6.5 |
| Thermal shutdown | 165 °C, 25 °C hysteresis | §6.5 |

#### Two-phase configuration [S] (§8.1.3 p.30–31, §7.4.4 p.24, Table 1)
- Slave: **FB tied to VCC**. Connect master COMP, UVLO, RES, SS to slave COMP, UVLO, RES, SS; master SYNCOUT → slave SYNCIN/RT. Compensation between master FB and common COMP. Outputs tied together.
- Table 1: **Master1 = FB feedback, OPT = GND: switching frequency = fSYNC/2, free running with RT resistor; SYNCOUT = fSYNC/2 at −180°.** Slave1 = FB at VCC, OPT = GND: switching = fSYNC (from master SYNCOUT), no free running, internal oscillator disabled, external clock required.
- §7.4.4: "if OPT pin is tied to GND, an internal oscillator clock divided by two with 50 % duty cycle is provided … Switching frequency of master controller is half of the external clock frequency."
- **Corrected [S]:** TI's two-phase LM5122EVM-2PH (SNVU205) uses RT = 36.5 kΩ on the master for 250 kHz per phase, so with a free-running RT the master switches at 9×10⁹ / RT; "fSYNC/2" in Table 1 refers to an external sync clock. (First interpretation, 18 kΩ, was wrong.)
- Slave mode in UVLO: 10 µA UVLO hysteresis source works in both chips, so the shared UVLO node sees 20 µA hysteresis current [I from §7.4.4 text].

#### Output OVP [S] (§8.1.5, Fig 36, p.33)
"Output overvoltage protection can be achieved by adding a simple external circuit … shuts down the LM5122 when the output voltage exceeds the overvoltage threshold set by the zener diode." Figure 36 shows VOUT → Zener → UVLO.

#### Bypass [S] (§7.3.9)
100 % high-side duty when VIN ≥ target VOUT; BST charge pump keeps HO on; needs ≥ 9 V output; low-leakage boot diode mandatory; FPWM recommended when bypass is required.

#### Inrush [S] (§8.2.2.8 p.38)
"Due to the inherent path from input to output, unlimited inrush current can flow when the input voltage rises quickly … should be controlled by a hot-swap".

#### TI 108 W single-phase example, §8.2 (p.36–42) [S]
| Item | Value / equation |
|---|---|
| Requirements | 24 V, 4.5 A, 108 W, VIN 9 / 12 / 20 V, 250 kHz |
| RT | 9e9/250k = 36.0 k → 36.5 kΩ (Eq. 23) |
| UVLO | RUV2 = VHYS/10 µA = 50 k → 49.9 kΩ; RUV1 = 1.2·RUV2/(VSTART − 1.2) = 8 k → 8.06 kΩ; start 8.7 V, hysteresis 0.5 V (Eq. 24–25) |
| LIN | LIN = (VIN/(IIN·RR))·(1/fSW)·(1 − VIN/VOUT), RR = 0.25 → 10.7 µH → 10 µH (Eq. 26) |
| IPEAK | IIN + ½·(VIN/(LIN·fSW))·(1 − VIN/VOUT) at 8.7 V = 13.5 A (Eq. 27) |
| RS | 75 mV/(IPEAK × 1.4) = 3.97 m → 4 mΩ; loss (13.5×1.4)²×4 m = 1.43 W (Eq. 28–29) |
| CS filter | 100 Ω RCSFP, RCSFN + 100 pF CCS (optional) (§8.2.2.6) |
| RSLOPE | > 8e9/fSW = 32 k; = LIN·6e9 / ((K·VOUT − VIN(MIN))·RS·10) with K = 1 → 100 kΩ (Eq. 30–31); general Eq. 6–7, K ≥ 0.5 |
| COUT | 3 × 330 µF Al + 4 × 10 µF ceramic; ripple current IOUT/(2·VIN(MIN)/VOUT) = 6 A (Eq. 32–33) |
| CIN ripple | VOUT/(32·LIN·CIN·fSW²) (Eq. 34) |
| VIN filter | 3 Ω + 0.47 µF (optional) |
| CBST | 0.1 µF; ≥ QG/ΔVBST (Eq. 35); DBST voltage ≥ peak SW + 16 V, low leakage |
| CVCC | ≥ 10 × CBST; 4.7 µF |
| FB divider | RFB2/RFB1 = VOUT/1.2 − 1; 49.9 k + 825 Ω top, 2.67 k bottom for 24 V (Eq. 36) |
| CSS | 0.1 µF; tSS = CSS·1.2 V/10 µA·(1 − VIN/VOUT) (Eq. 11, 37–38) |
| CRES | ≥ IRES·tSS(MAX)/VRES = 0.19 µF → 0.47 µF (Eq. 39) |
| Losses | Eq. 40–44 (conduction ×1.3, switching 0.5·VOUT·IIN·(tR+tF)·fSW, dead time, PRR = VOUT·QRR·fSW) |
| Snubber | 5–50 Ω start, empirical |
| Compensation | fCROSS = min(fSW/10, fRHP/4); fRHP/4 = (RLOAD·D'²)/(4·2π·LIN_EQ) = 5.3 kHz; RCOMP = fCROSS·π·RS·RFB2·10·COUT·VOUT/VIN = 68.1 k; CCOMP = RLOAD·COUT/(4·RCOMP) = 22 nF; CHF = RESR·COUT·CCOMP/(RCOMP·CCOMP − RESR·COUT) = 330 pF (Eq. 46–50) |
| Max duty | VIN(MIN) ≈ fSW·VOUT·400 ns + margin (Eq. 14) |

#### TI LM5122EVM-2PH (SNVU205, April 2013) — two-phase reference board [S], read
https://www.ti.com/lit/ug/snvu205/snvu205.pdf
- 9–20 V in, 28 V out, up to 7 A (196 W), 250 kHz per phase, 96 % at 12 V full load.
- RT R29 = 36.5 kΩ (master); slope R25/R27 = 78.7 kΩ (one per IC); sense R2/R8 = 4 mΩ 3 W; L1/L2 = Würth WE-HCI 74435561100 10 µH; FETs NXP PSMN4R0-40YS (40 V LFPAK) ×4; output 4 × 330 µF 35 V + ceramics; UVLO 49.9 k / 8.06 k; FB 49.9 k + 576 Ω / 2.26 k (28 V); compensation RCOMP 59.0 kΩ, CCOMP 22 nF, CHF 330 pF; VIN filter 3.3 Ω; BST diodes PMEG6010CEH; CS filter 100 Ω / 100 pF; SS/RES 0.47 µF.

#### Cross-check of this design against the EVM [I]
- Slope: Eq. 6 scales with L/RS: EVM 10 µH/4 mΩ → 78.7 k; ours 22 µH/7 mΩ at 26 V → 111 k → 100 k ✔ consistent.
- Compensation: RCOMP ∝ RS_eff × COUT × fc. EVM RS_eff·COUT = 2 mΩ × 1.32 mF = 2.6e-6; ours 3.5 mΩ × 1.03 mF = 3.6e-6. With RCOMP 24.9 k our crossover is ≈ 0.3 × the EVM's — slower but more conservative ✔. If load-step tests show too much droop, raise RCOMP towards 50–60 k.
- Note the EVM uses 40 V FETs at 28 V out; our 60 V IPD048N06L3 gives more margin for the OVP band (≤ 30.4 V) ✔.

### LM74700-Q1 — reverse-battery ideal-diode controller


Datasheet: https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf — SNOSD17G, revised December 2020. Local copy `design-work/datasheets/lm74700-q1.pdf/.txt`.

#### Facts used [S]
| Item | Value | Where |
|---|---|---|
| Package (chosen) | DBV, SOT-23-6. Pins: 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE | §5, Fig 5-1, Table 5-1 (p.4) |
| Alternative package | DDF SOT-23-8 (1 EN, 2 GND, 3 NC, 4 VCAP, 5 ANODE, 6 GATE, 7 NC, 8 CATHODE) | Table 5-2 |
| ANODE to GND abs max | −65 V to +65 V | §6.1 (p.5) |
| CATHODE to ANODE abs max | −5 V to +75 V | §6.1 |
| EN to GND abs max | −0.3 to 65 V (V_ANODE > 0) | §6.1 |
| GATE–ANODE, VCAP–ANODE abs max | 15 V | §6.1 |
| Recommended ANODE / CATHODE | −60 V to 60 V / up to 60 V | §6.3 |
| Min external caps | ANODE 22 nF; CATHODE and VCAP-to-ANODE 0.1 µF | §6.3 |
| External MOSFET VGS rating | ≥ 15 V | §6.3 |
| Operating input voltage | 4 V to 60 V | §6.5 |
| Shutdown current (EN = 0 V) | 0.9 µA typ, 1.5 µA max | §6.5 |
| Operating quiescent current | 80 µA typ, 130 µA max | §6.5 |
| EN thresholds | low 0.5/0.9/1.22 V; high 1.06/2/2.6 V; EN sink 3–5 µA at 12 V | §6.5 |
| Regulated forward V_AK | 13 / 20 / 29 mV | §6.5 |
| Reverse-current blocking threshold V_AK(REV) | −17 / −11 / −2 mV | §6.5 |
| Gate peak sink current | 2370 mA (fast turn-off) | §6.5 |
| Charge pump source current | 162/300/600 µA; turn-on 10.8–12.9 V, turn-off 11.6–13.9 V above ANODE | §6.5 (p.7) |
| RθJA DBV | 189.8 °C/W | §6.4 |
| MOSFET sizing rule | (20 mV / I_nom) ≤ RDS(ON) ≤ (50 mV / I_nom); Vth ≤ 2 V preferred; 60 V VDS, ±20 V VGS | §10.1.1.2.2 (p.16–17) |
| VCAP sizing | min 0.1 µF; recommended VCAP(µF) ≥ 10 × CISS(MOSFET)(µF) | §10.1.1.2.3 (p.17) |
| Input TVS advice | TI shows a single **bi-directional SMBJ33CA** at the input; TVS+ breakdown must be above the 24 V jump start and 35 V suppressed load dump and below 65 V; TVS− breakdown beyond −16 V reverse battery; TVS− clamp must not exceed (60 V − 16 V) = −44 V for a 60 V MOSFET | §10.1.1.3, Fig 10-2 (p.17–18) |

#### How it is used [I]
- EN is tied to the hot-swap output (`12V_PROT`) through 100 kΩ, so the controller is in 1 µA shutdown while the LM5069 is off (parked); load current then flows through the MOSFET body diode until `12V_PROT` rises. This saves up to 130 µA of parked current.
- MOSFET: TI CSD19536KTT (D2PAK, 100 V, 2.4 mΩ max), the same part as the hot-swap FET — see the MOSFET notes. At 10 A the TI guide range is 2–5 mΩ; 2.4 mΩ is inside it. The IPD048N06L3 G (4.8 mΩ name value) was considered first but would dissipate about 1.4 W at 15 A (15² × 4.8 mΩ × 1.3), against about 0.7 W for the CSD19536KTT. VCAP ≥ 10 × Ciss = 10 × 9.25 nF = 92.5 nF → use 0.22 µF.

### LM7480-Q1 (LM74800-Q1 / LM74801-Q1) — ideal diode + load disconnect, researched as a fix for the parked current


Datasheet: https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf — SNOSD95C, April 2020, revised December 2020. Read 2026-12-01.

#### Facts [S]
| Item | Value | Where |
|---|---|---|
| Function | drives **two back-to-back N-FETs**: DGATE = ideal-diode FET (reverse blocking), HGATE = high-side load switch with overvoltage cut-off | p.1, Table 6-1 |
| Package | **WSON-12 (DRR)** with exposed pad, "Leave exposed pad floating. Do Not connect to GND plane" | Fig 6-1, Table 6-1 (p.3) |
| Pins | 1 DGATE, 2 A (anode = FET1 source), 3 VSNS, 4 SW, 5 OV, 6 EN/UVLO, 7 GND, 8 HGATE, 9 OUT, 10 VS (common-drain midpoint, 100 nF to GND), 11 CAP (100 nF to VS), 12 C (cathode = FET1 drain) | Table 6-1 |
| VS operating | 3–65 V | §7.5 |
| **Shutdown current** (EN/UVLO = 0 V) | **2.87 typ / 5 max µA** | §7.5 |
| Operating quiescent | 397 µA (12 V), 413 / 495 µA (24 V) | §7.5 |
| EN/UVLO | rising 1.195/1.231/1.267 V, falling 1.091/1.132/1.159 V; low-Iq shutdown below V(ENF) 0.3/0.67/0.93 V; input current 52/200 nA | §7.5 |
| OV input | 1.195/1.231/1.267 V rising; disconnect switch SW–VSNS 10/19.5/46 Ω cuts the OV/sense divider when EN is low | §7.5, Table 6-1 |
| Reverse leakage | I(A) 19/112 µA, I(OUT) ≤ 1 µA during reverse polarity | §7.5 |
| Low-Iq shutdown | "If V(ENF) < … both the gate drivers (DGATE and HGATE) are disabled placing the LM7480x-Q1 in shutdown mode" | §9.3.4 |

#### What it would change on Main board 2 [I]
- Replace U1 LM74700-Q1 + Q1 by U1' LM74800-Q1 + Q1a (ideal diode) + Q1b (load switch), back to back, common drain = `VS`.
- Tap `V_AON` (TPS7A16 input, `V12_AON`) at the common-drain node: it is reverse-protected by Q1a's body diode and stays live when Q1b is off.
- Drive LM74800 EN/UVLO from the `ENABLE` logic (PNP Q3 output instead of the LM5069 divider supply). When parked Q1b is off, so **the LM5069, its divider and everything downstream see 0 V**.
- Parked current of MB2 would fall from ≈ 0.55 mA typ / 0.74 mA max to ≈ 3 µA (LM74800) + 5–15 µA (TPS7A16) + TVS leakage ≈ **0.01–0.03 mA** — well inside the 1 mA whole-system target.
- The settled LM5069-1 stays (inrush, power limit, latching breaker). The LM74800's own OV input could add a second, faster overvoltage disconnect.
- Cost: one extra D2PAK FET and a WSON-12 (fine pitch, pad that must **not** be grounded) — harder to hand-solder than SOT-23-6; hot air needed.

#### Status
**Proposed variant, not adopted** — the docs settle the LM74700-Q1. Listed in the open points (item 1) and noted in [Power](../power.md) for the next iteration. Recommendation: adopt it if the bench measurement of the base design exceeds the parked target.

### Power MOSFETs


#### Infineon IPD048N06L3 G — boost switches (×4) and LM74700 reverse FET (×1)
- Datasheet (Infineon): https://www.infineon.com/dgdl/Infineon-IPD048N06L3-DS-v02_00-en.pdf?fileId=db3a304320896aa20120aa2a4ce2052f — downloaded to, but the PDF uses an embedded font that pdftotext cannot decode, so the table values below come from LCSC.
- LCSC C536716: https://www.lcsc.com/product-detail/C536716.html (read 2026-12-01).

| Item | Value | Label |
|---|---|---|
| VDS | 60 V | [S, LCSC] |
| ID | 90 A | [S, LCSC] |
| RDS(on) | 3.7 mΩ at VGS 10 V (LCSC field; docs give 4.8 mΩ as the part-name maximum) | [S, LCSC]; max value [U] until read from the Infineon PDF |
| VGS(th) | 1.7 V (logic level) | [S, LCSC] |
| Qg | 37 nC at 4.5 V | [S, LCSC] |
| Ciss / Coss / Crss | 6.3 nF / 1.1 nF / 47 pF | [S, LCSC] |
| Qrr | 60 nC at 30 V, 80 A (from docs/hardware/power.md, Infineon datasheet via Pololu mirror) | [S, docs] |
| Package | PG-TO252-3 (DPAK) | [S] |
| Tj | −55 to +175 °C | [S, LCSC] |

**Confirmed from the Infineon datasheet (Rev. 2.0, 2008-12-09), read by rendering pages 1–3 to images on 2026-12-01 [S]:**
| Item | Value | Page |
|---|---|---|
| VDS / ID | 60 V / 90 A (TC 25 °C, bond-wire limited), 82 A at TC 100 °C | p.1 |
| VGS | ±20 V | p.1 |
| Pinout PG-TO-252-3 | gate pin 1, drain pin 2 (tab), source pin 3 | p.1 |
| RthJC / RthJA | 1.3 K/W / 62 K/W minimal footprint, 40 K/W with 6 cm² copper | p.2 |
| VGS(th) | 1.2 / 1.7 / 2.2 V | p.2 |
| RDS(on) | 3.7 typ / **4.8 max mΩ** at VGS 10 V, 90 A; 5.3 / 8.2 mΩ at 4.5 V, 45 A | p.2 |
| IDSS | 0.1 / 1 µA (60 V, 25 °C); 10 / 100 µA at 125 °C | p.2 |
| Ciss / Coss / Crss | 6300 (8400 max) / 1100 / 47 pF | p.3 |
| td(on) / tr / td(off) / tf | 11 / 5 / 56 / 12 ns (30 V, 10 V gate, 80 A, RG 3.3 Ω) | p.3 |
| Qgs / Qgd / Qsw / Qg | 23 / 8 / 20 / 37 (50 max) nC, VGS 0–4.5 V | p.3 |
| Gate plateau | 3.7 V | p.3 |
| Body diode VSD | 0.9 / 1.2 V at 90 A | p.3 |
| trr / Qrr | 48 ns / 60 nC (30 V, 80 A, 100 A/µs) | p.3 |

Used for [I]: LM74700 VCAP rule (if this FET were used) 10 × Ciss = 63 nF. Bootstrap: Qg from 0 to the ≈ 7 V high-side drive ≈ 37 nC + (7 − 4.5 V) × ≈ 8 nC/V ≈ 57 nC → assume 60 nC → CBST ≥ 60 nC / 0.15 V = 0.4 µF → 0.47 µF; CVCC ≥ 10 × CBST → 10 µF. Switching-time assumption tR + tF ≈ 20 ns is consistent with the 5 + 12 ns measured at 10 V / 3.3 Ω (the LM5122 drives at ≈ 7.6 V, a little slower). The 7.6 V drive is well above the 3.7 V plateau, and the BST charge pump minimum 5.3 V (bypass) still exceeds it.

#### Diodes DMTH6005LK3Q — second source for the boost switches
- Datasheet: https://www.diodes.com/assets/Datasheets/DMTH6005LK3Q.pdf; JLCPCB C211367.
- 60 V, 4.5 mΩ, 47 nC, TO-252 (DPAK) — same footprint [S, docs/hardware/power.md]. Values not re-read [U].

#### TI CSD19536KTT — LM5069 hot-swap pass FET (×1)
- Datasheet: https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf — SLPS540C, revised May 2025.

| Item | Value | Where |
|---|---|---|
| BVDSS | 100 V | §4.1 (p.3) [S] |
| VGS(th) | 2.1 / 2.5 / 3.2 V | §4.1 [S] |
| RDS(on) | 2.0 typ / 2.4 max mΩ at VGS 10 V, 100 A; 2.2/2.8 at 6 V | §4.1 [S] |
| Ciss | 9250 / 12000 pF | §4.1 [S] |
| Qg (10 V) | 118 / 153 nC | §4.1 [S] |
| IGSS | 100 nA at VGS 20 V; IDSS 1 µA at 80 V | §4.1 [S] |
| Package | D2PAK (TO-263), gate pin 1, drain tab/pin 2, source pin 3 | p.1 [S] |
| Applications | lists "Hot swap" | p.1 [S] |
| SOA | 30 V / 9 A for 10 ms and 30 V / 20 A for 1 ms (quoted by TI in the LM5069 datasheet design example) | LM5069 SNVS452G p.21 [S] |

Why this FET: TI's own LM5069 worked example uses it, it is 100 V (survives the unclamped input up to the TVS clamp with margin, unlike a 60 V part), it is listed for hot swap, and D2PAK is easy to hand-solder [I].

### Small parts used on all three boards — datasheet values


All read 2026-12-01 from the vendor PDFs. Nexperia's site refused both curl and WebFetch (HTTP 403), so the onsemi / Diodes / Vishay / Bourns equivalents were read and those exact part numbers are what the BOMs now name.

| Part | Source | Values used [S] |
|---|---|---|
| **2N7002LT1G** (onsemi) | https://www.onsemi.com/download/data-sheet/pdf/2n7002l-d.pdf | VDSS 60 V; VGS ±20 V (±40 V non-repetitive ≤ 50 ms); ID 115 mA (75 mA at 100 °C); VGS(th) 1.0–2.5 V; rDS(on) ≤ 7.5 Ω at VGS 5 V / 50 mA and 10 V / 500 mA; SOT-23 (1 G, 2 S, 3 D) |
| **MMBT5401LT1G** (onsemi) | https://www.onsemi.com/download/data-sheet/pdf/mmbt5401lt1-d.pdf | VCEO −150 V; VEBO −5 V; IC −500 mA; hFE ≥ 50 at 1 mA, 60–240 at 10 mA; VCE(sat) ≤ −0.2 V at 10 mA / 1 mA |
| **MMBT3904LT1G** (onsemi) | https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf | VCEO 40 V; VEBO 6 V; hfe 100–400 (small signal, 1 mA) |
| **BZX84B12LT1G** (onsemi, tight tolerance) | https://www.onsemi.com/download/data-sheet/pdf/bzx84c2v4lt1-d.pdf | VZ 11.8 / 12.0 / 12.2 V at IZT 5 mA; ZZT ≤ 25 Ω; IR ≤ 0.1 µA at 8 V; tempco +6 … +10 mV/K; pinout 1 anode, 2 NC, 3 cathode. Standard BZX84C12: 11.4–12.7 V at 5 mA, 11.2–12.7 V at 1 mA (voltage sags at low current) |
| **BAS70** (Diodes Inc.) | https://www.diodes.com/assets/Datasheets/ds11007.pdf | VRWM 70 V; IFM 70 mA; VF ≤ 410 mV at 1 mA, ≤ 1000 mV at 15 mA; IR ≤ 0.1 µA |
| **SS34** (Vishay SS32–SS36) | https://www.vishay.com/docs/88751/ss32.pdf | VRRM 40 V; IF(AV) 3.0 A; VF ≤ 0.5 V at 3 A (SS32–SS34) |
| **Bourns MF-R series PTC** | https://www.bourns.com/docs/Product-Datasheets/mfr.pdf | MF-R030: 60 V, 40 A max, Ihold 0.30 A, Itrip 0.60 A, R 0.76–1.36 Ω. MF-R050: 0.50 / 1.00 A, 0.41–1.17 Ω. MF-R065: 0.65 / 1.30 A, 0.27–0.72 Ω. MF-R090: 0.90 / 1.80 A, 0.14–0.47 Ω; all 60 V rated |

#### Checks against the design [I]
- MB2 Q4 gate is clamped at 15 V (BZT52C15) < 20 V VGS ✔; Q3 (MMBT5401) sees ≤ 53.3 V across C–E < 150 V ✔; hFE ≥ 50 at ≈ 0.23 mA collector with 137 µA base → deep saturation ✔.
- 2N7002 on `ENABLE` (Faceplate Q1/Q2): VDS ≤ 53.3 V < 60 V ✔; gate ≥ 4.3 V at 9 V battery > 2.5 V max threshold ✔; sinks ≤ 0.85 mA at ≤ 7.5 Ω → ≤ 6 mV ✔.
- D6 BAS70 on the LM2576 ON/OFF: sinks ≤ 0.6 mA → VF ≤ 0.41 V; ON/OFF ≤ 0.41 + 0.01 V < 0.8 V VIL ✔; reverse ≤ 53.3 V < 70 V ✔.
- D5 BAS70 (PGD → BUV): reverse ≤ 3.3 V ✔.
- SS34 for the dev-board feeds: 40 V ≫ 5.5 V; drop at 0.5 A ≈ 0.38–0.45 V from the typical curve [U] → 4.8–4.9 V at the dev board.
- F2 on MB2 was first dropped from MF-R090 to MF-R065 once B2 was limited at 0.30 A (0.30 + ≈ 0.15 A backlight = 0.45 A < 0.65 A hold). The netlist review then raised it to the **MF-R200** (2.0 A hold), because the backlight switch became a TPS1H100-Q1 limited at 1.52 A.
- F3 MF-R030 drop at a 0.1 A fan: ≤ 0.14 V ✔.

### TPS7A1601 — always-on 3.3 V LDO for the wake circuit


Datasheet: https://www.ti.com/lit/ds/symlink/tps7a16.pdf — SBVS171F, revised October 2015.

#### Facts used [S]
| Item | Value | Where |
|---|---|---|
| Package DGN HVSSOP-8 (PowerPAD) | 1 OUT, 2 FB/DNC, 3 PG, 4 GND, 5 EN, 6 NC, 7 DELAY, 8 IN; PowerPAD "can be left floating" but TI recommends GND | §5 Pin Functions (p.4) |
| Orderable adjustable part | TPS7A1601DGNR | Package option addendum |
| IN abs max | 62 V; EN ≤ IN; FB 3 V max | §6.1 (p.5) |
| VIN range | 3–60 V | §6.5 |
| VREF | 1.169 / 1.193 / 1.217 V | §6.5 |
| Ground current | 5 typ / 15 max µA (3–60 V, 10 µA load) | §6.5 |
| Shutdown current | 0.59 / 5 µA | §6.5 |
| Current limit | 101 / 225 / 400 mA | §6.5 |
| Dropout | 60 mV at 20 mA (5 V out) | §6.5 |
| Caps | IN ≥ 0.1 µF (10 µF recommended); OUT ≥ 2.2 µF (10 µF recommended) | Pin Functions |
| Divider | R1 = R2·(VOUT/VREF − 1); MΩ values recommended; Table 3: 3.3 V with 2 MΩ / 1.13 MΩ | Eq. 1, Table 3 (p.14) |
| Contamination warning | High-value resistors are sensitive to board contamination | §8.2.1.2.1.1 |
| Full-load VIN limit | Note (1): limited to 24 V at full load because of package dissipation | §6.5 note |

#### Use [I]
Feeds `3V3_AON` (a few hundred µA at most) for the wake logic on the Faceplate board. R1 = 1.00 MΩ, R2 = 562 kΩ → 1.193 × (1 + 1.00/0.562) = 3.32 V; divider current 2.1 µA. Lower values than TI's table so a little flux residue matters less.

### TVS diodes


#### Vishay SMBJ33A / SMBJ33CA (SMB, DO-214AA)
Datasheet: https://www.vishay.com/docs/88392/smbj.pdf [S]
| Item | Value | Where |
|---|---|---|
| Peak pulse power | 600 W, 10/1000 µs | Maximum ratings table, line "PPPM" (p.1) |
| SMBJ33A row | VBR 36.7 min / 40.6 max V at 1 mA; VWM 33 V; ID 1 µA at VWM; IPPM 11.3 A; **VC 53.3 V**; marking MM (uni) / CM (bi) | Electrical table (p.2) |
| Bidirectional | "For bidirectional devices use CA suffix (e.g. SMBJ10CA)" | p.1 |

#### Vishay SM8S33A (DO-218AB)
Datasheet: https://www.vishay.com/docs/88387/sm8s.pdf [S]
| Item | Value |
|---|---|
| PPPM | 6600 W (10/1000 µs), 5200 W (10/10 000 µs); IFSM 700 A |
| Row SM8S33A | VBR 36.7 / 38.7 / 40.6 V; IT 5 mA; VWM 33 V; ID 10 µA (150 µA at high temp); IPPM 124 A; VC 53.3 V |
| Status | "Not For New Designs — Alternative Device: SM8S10AHM3 thru SM8S85AHM3" → order **SM8S33AHM3** |
| Use | "especially for automotive load dump protection application"; meets ISO 7637-2 |

#### TI guidance on TVS placement [S]
LM74700-Q1 datasheet §10.1.1.3 (p.17–18): a bi-directional SMBJ33CA directly at the battery input; TVS+ breakdown above 24 V jump start and 35 V suppressed load dump; TVS− clamp no more negative than −44 V with a 60 V MOSFET.

#### Placement decision [I] (see the decision log)
- **D1 SMBJ33CA (bidirectional)** right at the XT60, ahead of the LM74700, as TI shows. It protects the LM74700 and its MOSFET against positive and negative pulses and survives a reversed battery (VBR 36.7 V ≫ 16 V).
- **D2 main load-dump TVS, unidirectional, after the LM74700 and before the LM5069**: footprints for both SMBJ33A (fitted for the bench) and SM8S33AHM3 (fitted in the car if the alternator may be unclamped). Moved upstream of the LM5069 compared with docs/hardware/power.md, because the LM5069 opens its FET on OVLO; a TVS downstream of an open FET protects nothing upstream and the full surge would sit across the hot-swap FET, the LM5069 and the LM74700.
- Clamp 53.3 V is below LM74700 (65 V), LM5069 (100 V), CSD19536KTT (100 V), LM2576HV (63 V abs) and LM5122 VIN (75 V abs) ✔. The IPD048N06L3 (60 V) used as the LM74700 FET sees at most VC + Vout on reverse-transients (TI's −44 V rule) [I].
