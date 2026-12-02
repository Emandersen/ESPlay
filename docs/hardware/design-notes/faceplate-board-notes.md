# Faceplate board: design notes

[Index](../../INDEX.md) · [Prototype PCBs](../prototype-pcbs.md) · Summary page: [Faceplate board](../faceplate-board.md) · [Cables and harnesses](cables-and-harnesses.md) · [Design review](design-review.md)

These are the full engineering notes behind the summary page: requirements, every calculation, the net list, the complete parts list, the detailed layout notes, the decision log, the open points as they stood when the design was finished, and the research on each part with its sources. They were written while the design was done on 2026-12-01 and corrected to the reviewed netlists in [`pcb/netlists/`](../../../pcb/netlists/). Where this page and the summary page disagree, the summary page and the netlist are current. Evidence labels as in the rest of the docs: `[S]` sourced, `[I]` inferred, `[U]` unverified, `[M]` measured.

## Requirements


Status: draft, 2026-12-01. Settled inputs: `docs/car/faceplate-display.md`, `docs/firmware/pin-plan.md`, `docs/hardware/power.md` (wake split), `docs/hardware/can-transceiver.md`, `docs/hardware/baseboard-pcb.md`. My choices: the decision log.

#### What the board does
1. Carries ESP32 #2 on a plug-in 30-pin DOIT-style dev board in female headers, rows 22.86 mm apart (measured 2026-12-01; USB kept).
2. Drives the stock faceplate over the 14-pin J1 interface: feeds J1-3 with 3.3 V and connects the J1 signal lines straight to the ESP32, **no level shifters** (bench-proven 2026-11-30).
3. Switches the 12 V LED backlight rail to J1-5.
4. Reads the steering-wheel ladder (Quadlock B6/B8) on ADC1.
5. Grounds Quadlock A13 like the stock radio; reproduces the `B2` switched 12 V antenna-amplifier output.
6. MM-CAN (A9/A10) receiver with a TCAN1043H-Q1, **listen-only in hardware** (TXD held recessive unless removable jumper JP1 is fitted), no 120 Ω terminator (DNP footprint).
7. Wake and sleep: TCAN1043H wakes on MM-CAN activity (and optionally on an ignition edge on its WAKE pin), its INH output drives an inverting N-FET that pulls the open-drain `ENABLE` line to Main board 2 low; ESP32 #2 holds `ENABLE` low through a second N-FET until shutdown is finished.
8. Optional ignition-sense input (C21 tap) on ADC1.
9. UART link to ESP32 #1 on Main board 1; an extension header with power and the display I²C bus.

#### Electrical requirements
| Item | Requirement | Source |
|---|---|---|
| Inputs from MB2 (J2) | `5V_DIG` 5.15–5.50 V, `12V_AUX_FP` (2 A PTC), `V12_AON` (battery via 1 kΩ, ≤ 53 V transient), `3V3_AON` (unused here, reserved), `ENABLE` (open drain to MB2, idles at battery level) | MB2 design |
| J1-3 supply | 3.3 V from the ESP32 dev-board 3V3 pin (as on the bench) | [M] |
| J1 logic | 3.3 V, direct to GPIOs | [M] |
| J1-5 | 12 V LED rail, switched, short-circuit protected | [M] voltage; [I] switch |
| B2 | +12 V while on, ≤ 400 mA continuous, current-limited | docs [S] |
| SWC | ladder 54 Ω … 5060 Ω to B8; must stay within the ESP32 ADC range | docs [S] |
| CAN | MM-CAN 125 kbps, receive only until emulation stage C; never HS-CAN | ADMIN rules / docs |
| Parked current (this board) | TCAN1043H sleep 15–30 µA from V12_AON; everything else unpowered | TCAN1043 [S] |

#### Connectors
| Ref | Connector | To | Signals |
|---|---|---|---|
| J1 | 2 × 1×15 female 2.54 mm | ESP32 #2 dev board | by GPIO name |
| J2 | Micro-Fit 3.0 43045-0812 (2×4) | MB2 J4 | `5V_DIG`, GND, `12V_AUX_FP`, GND, `V12_AON`, `3V3_AON`, `ENABLE`, spare |
| J3 | Micro-Fit 3.0 43045-0612 (2×3) | MB1 J4 | `UART2` ×2, GND ×2, two spare pins |
| J4 | 1×14 2.54 mm header (the pitch of the faceplate's own connector is confirmed when the footprint is placed) | Faceplate J1 via adapter ribbon | J1-1…14 |
| J5 | Micro-Fit 3.0 43045-0812 (2×4) | Quadlock adapter harness (car signals) | CANH, CANL, SWC (B6), SWC_GND (B8), B2 out, A13/GND, IGN in (C21), GND (A11/A12) |
| J6 | 1×5 2.54 mm header | Extension | `5V_DIG`, `3V3_ESP`, GND, display SDA, display SCL |
| JP1 | 2-pin jumper (open by default) | | ESP32 CAN TX → TCAN TXD (fit only from emulation stage C) |

#### Mechanical
Target 100 × 60 mm, two layers (no high current). The board is mounted on top of the DIN cage, in the space freed by the removed CD mechanism (decided 2026-12-01); keep the J1 ribbon short [I].

## Block diagram, rails and sequencing


```mermaid
flowchart LR
  MB2["J2 from MB2\n5V_DIG, 12V_AUX_FP, V12_AON, ENABLE"] -->|5V_DIG| SCH["D1 SS34"] --> ESP["ESP32 #2 dev board"]
  MB2 -->|5V_DIG| CANV["U1 TCAN1043H VCC"]
  ESP -->|3V3_ESP| J1P["J1-3 IC1 VDD\n+ TCAN VIO + pull-ups"]
  MB2 -->|V12_AON| VSUP["U1 VSUP (always on)"]
  CAR["J5 car harness\nA9/A10 CAN, B6/B8 SWC, A13, B2, IGN"] -->|CANH/CANL via ESD2CAN24| U1["U1 TCAN1043H-Q1"]
  U1 -->|RXD → GPIO35| ESP
  ESP -.->|GPIO27 via JP1 (open)| U1
  ESP -->|GPIO26 EN, GPIO5 nSTB| U1
  U1 -->|nFAULT → GPIO36| ESP
  U1 -->|INH| Q1["Q1 2N7002 inverter"]
  ESP -->|GPIO15 PWR_HOLD| Q2["Q2 2N7002"]
  Q1 -->|wired OR, open drain| EN["ENABLE → MB2 (low = on)"]
  Q2 --> EN
  CAR -->|IGN via 22 k (DNP)| U1
  CAR -->|IGN 68 k/10 k → GPIO34| ESP
  CAR -->|B6 SWC, 1 k pull-up, RC → GPIO39| ESP
  MB2 -->|12V_AUX_FP| U2["U2 TPS1H000-Q1 B2 switch\n0.30 A limit (GPIO12)"] --> CAR
  MB2 -->|12V_AUX_FP| U3["U3 TPS1H100-Q1 backlight\n1.5 A limit (GPIO2)"] --> FP["J4 → faceplate J1-5"]
  ESP <-->|J1-6..13 direct, 3.3 V| FP
  ESP <-->|UART2 TX14 / RX13| MB1["J3 to MB1"]
  ESP -->|display I²C 21/22| EXT["J6 extension"]
```

#### Rails
| Net | Source | Current | Consumers |
|---|---|---|---|
| `V12_AON` | MB2 (battery via 1 kΩ) | 15–30 µA sleep, ≤ 0.6 mA awake incl. INH load | U1 VSUP |
| `5V_DIG` | MB2 | ≈ 0.6 A | dev board (via D1), U1 VCC (≤ 5 mA recessive) |
| `3V3_ESP` | dev-board AMS1117 | ≈ 10 mA here | J1-3 (≈ 1–2 mA), U1 VIO (≤ 0.45 mA), pull-ups, SWC pull-up (≤ 3 mA) |
| `12V_AUX_FP` | MB2 (2 A PTC) | ≤ 1.8 A | U2 → B2 (limited at 0.30 A), U3 → J1-5 (limited at 1.52 A; actual LED current unknown, likely well below) |

#### ESP32 #2 GPIO plan (resolves the pin-plan clash)
| GPIO | Function | Dir | Change vs docs |
|---|---|---|---|
| 18 / 19 | IC1 SDA / SCL (J1-9 / J1-10), ESP32 = I²C slave | io | bench, unchanged |
| 23 | IC1 IRQ (J1-13), via 1 kΩ | out | bench, unchanged |
| 21 / 22 | Display SDA / SCL (J1-11 / J1-12), also extension I²C | io | bench, unchanged |
| 32 / 33 | Encoder A / B (J1-6 / J1-7) | in | **bench kept**; plan's 34/35 dropped |
| 25 | Encoder push (J1-8) | in | bench plan kept |
| 35 | CAN RXD | in | **new** (the plan had GPIO4, which the docs then wrongly listed as not broken out; the sniffer used 33, now taken by the encoder) |
| 27 | CAN TXD via JP1 | out | plan kept; **J1-4 sense moved off 27** |
| 26 | TCAN EN | out | new |
| 5 | TCAN nSTB | out | new (strap pull-up at boot is harmless here) |
| 36 | TCAN nFAULT | in | new (slow status, polled; GPIO36 errata irrelevant) |
| 39 | SWC ladder (ADC1) | in | plan kept |
| 34 | Ignition sense (ADC1), optional | in | new; J1-4 can be strapped here instead (DNP 0 Ω) |
| 12 | B2 switch enable | out | plan kept (10 kΩ pull-down, MTDI strap) |
| 2 | J1-5 backlight enable | out | new (strap low at boot via pull-down) |
| 15 | PWR_HOLD (`ENABLE` low) | out | new (boot toggle harmless: system is already on) |
| 14 / 13 | UART2 TX / RX to ESP32 #1 | out / in | plan listed 13/14 as candidates |
| J1-4 | test pad only (steady high, unused) | — | **dropped from the GPIO list** |
| 0, 1, 3, 4, 6–11, 16, 17 | not used | | GPIO4 is broken out (corrected 2026-12-01) and is spare; 16/17 kept free for WROVER |
All 20 pins believed usable at the time are taken (GPIO4 has since been found broken out and is spare); the extension bus therefore carries only power and the display I²C bus on the prototype.

## Schematic plan and calculations


Facts: the TCAN1043H-Q1 notes, the J1 and car-signal notes, the BTS4140N notes on the [Power board notes](power-board-notes.md) page and the TPS1H100-Q1 notes at the end of this page. Labels [S]/[I]/[U]. Passives 0805 unless stated.

---

#### 1. Power entry — J2 (Micro-Fit 2×4) from MB2 J4
| Pin | Net | Use |
|---|---|---|
| 1 | `5V_DIG` | D1 → dev board; U1 VCC |
| 2 | GND | |
| 3 | `12V_AUX_FP` | U2 (B2), U3 (backlight) |
| 4 | GND | |
| 5 | `V12_AON` | U1 VSUP |
| 6 | `3V3_AON` | test pad only (reserved) |
| 7 | `ENABLE` | Q1/Q2 drains (open drain, idles at battery level, low = system on) |
| 8 | spare | NC |
- D1 = SS34: `5V_DIG` → `5V_ESP` → dev-board 5 V pin; C1 = 10 µF 10 V at the pin (docs rule) [S docs].
- C2 = 100 nF 100 V + C3 = 1 µF 100 V (1210) on `12V_AUX_FP`.

#### 2. ESP32 #2 sockets — two 1×15 female headers
30-pin DOIT order, 2.54 mm pitch, rows 22.86 mm apart (measured 2026-12-01 [M]; see the dev-board pinout section in [Cables and harnesses](cables-and-harnesses.md)). Main board 1 uses a 38-pin socket instead. `3V3` pin → `3V3_ESP` (J1-3 feed, VIO, pull-ups). Never connected to another 3.3 V source [S docs].

#### 3. CAN receiver and wake — U1 TCAN1043HDRQ1 (SOIC-14)
| U1 pin | Name | Connects to | Value / reason |
|---|---|---|---|
| 1 | TXD | R1 = 10 kΩ pull-up to `3V3_ESP`; **JP1 (2-pin, open)** → R2 = 100 Ω → GPIO27 | With JP1 open no GPIO can drive TXD: recessive forever = hardware listen-only [S docs layer 2]. Fit JP1 only from emulation stage C, MM-CAN only |
| 2 | GND | GND | |
| 3 | VCC | `5V_DIG`; C4 = 100 nF + C5 = 4.7 µF 10 V | 4.5–5.5 V [S]; ≤ 5.50 V ✔ |
| 4 | RXD | R3 = 100 Ω → GPIO35 | VIO-level output [S] |
| 5 | VIO | `3V3_ESP`; C6 = 100 nF | 2.8–5.5 V [S] |
| 6 | EN | GPIO26; R4 = 100 kΩ to GND | |
| 7 | INH | R5 = 100 kΩ → node `INHG` | §5 |
| 8 | nFAULT | GPIO36; R6 = 10 kΩ to `3V3_ESP` | |
| 9 | WAKE | R7 = **470 kΩ** to GND (fitted: unused WAKE pulled low [S]); R8 = 22 kΩ from `IGN_IN` (DNP; fit to wake on ignition) | RSERIES ≥ 58 V / 3 mA = 19.3 kΩ → 22 kΩ [S Fig 8-6]. **WAKE VIH = VSUP − 1.9 V, VIL = VSUP − 3.5 V, input current 15–25 µA** [S §6.7]: with IGN = 14.4 V, WAKE ≈ 14.4 × 470 / 492 − 22 k × 15 µA ≈ 13.4 V ≥ VIH ≈ 12.4 V ✔. (A 47 kΩ bias, as first drafted, would give only 9.8 V — never a valid high.) When parked, VSUP sits ≈ 0.7 V below the battery (MB2 reverse-FET body diode), so IGN can exceed VSUP + 0.3 V; R8 limits that clamp current to ≈ 30 µA [I] |
| 10 | VSUP | `V12_AON`; C7 = 100 nF 100 V (1206) | 4.5–60 V (H) [S] |
| 11 | NC | — | |
| 12 | CANL | via FB/CMC footprint L1 (DNP, bridged by R9 = 0 Ω) → J5 pin 2 | |
| 13 | CANH | via L1 (R10 = 0 Ω) → J5 pin 1 | |
| 14 | nSTB | GPIO5; R11 = 100 kΩ to GND | |
- D2 = TI ESD2CAN24-Q1 (SOT-23) across CANH/CANL to GND at J5 [S docs].
- Termination: R12, R13 = 60.4 Ω 1206 in series CANH–CANL with C8 = 4.7 nF to GND at the midpoint — **all DNP** (the car bus already has its two terminators, ≈ 60 Ω measured between A9/A10 [S docs]; ADMIN rule: no 120 Ω) [S].
- Mode use (Table 8-3) [S]: Silent = EN L, nSTB H (receive only); Go-to-Sleep = EN H, nSTB L → Sleep, INH off. With JP1 open, even Normal mode (EN H, nSTB H) cannot drive the bus dominant [I].

#### 4. Wake path and `ENABLE`
##### 4.1 INH inverter Q1 (2N7002, 60 V)
- `INHG` node: R5 = 100 kΩ from INH, R14 = 100 kΩ to GND, Z1 = BZT52C12 (12 V) to GND. Q1 gate = `INHG`, source GND, drain `ENABLE`.
- INH high ≈ VSUP − 0.5 V [S: ΔVH ≤ 1 V at 0.5 mA]: at 14.4 V gate = 6.95 V; at 9 V 4.3 V (> 2.5 V max Vth [U, generic 2N7002]); at a 53 V clamp Z1 limits the gate to 12 V.
- INH load: 13.9 V / 200 kΩ = 70 µA; worst case at 53 V with Z1 conducting: (52.5 − 12) / 100 k + 12 / 100 k = 0.53 mA ≤ 1 mA recommended ✔ [S limit, I values].
- INH off (sleep, high Z, ±5 µA leak): R14 holds the gate low ✔.
##### 4.2 Hold Q2 (2N7002)
Gate ← GPIO15 via R15 = 1 kΩ, R16 = 100 kΩ to GND; drain `ENABLE`; source GND.
##### 4.3 `ENABLE` electrical check
MB2 pulls `ENABLE` up to `V_RP` through 1.1 MΩ and feeds Q3 base current and the LM2576 ON/OFF diode from it; the sink current when low is ≤ 0.85 mA at 27 V [MB2 design]. 2N7002 VDS rating 60 V ≥ 53.3 V clamp ✔ [U generic rating].
##### 4.4 Sequence [I]
1. Parked: U1 asleep (15–30 µA), Q1 and Q2 off, MB2 off.
2. MM-CAN traffic (remote wake pattern) or ignition edge on WAKE → U1 Standby, INH high → Q1 pulls `ENABLE` low → MB2 starts (≈ 50 ms to 5 V).
3. ESP32 #2 boots, drives GPIO15 high (hold), sets EN L / nSTB H (Silent) and starts TWAI in listen-only mode.
4. Shutdown when MM-CAN stops (docs: "MM-CAN messages stop" is the power-off cue): tell ESP32 #1 over UART to sequence the amplifiers down, wait for its acknowledgement, set U1 to Go-to-Sleep (EN H, nSTB L) → INH off, then release GPIO15 → `ENABLE` high → rails off.

#### 5. Faceplate J1 interface — J4 (1×14, 2.54 mm)
| J4 / J1 pin | Net | Connects to | Value |
|---|---|---|---|
| 1, 2, 14 | GND | GND | |
| 3 | `J1_VDD` | `3V3_ESP` via R17 = 10 Ω; C9 = 1 µF | as on the bench [M]; R17 limits a short |
| 4 | `J1_PTB4` | TP4; R18 = 0 Ω to GPIO34 **DNP** (alternative to ignition sense) | steady high, unused [M] |
| 5 | `J1_LED12` | U3 OUT | 12 V backlight rail |
| 6 | `ENC_A` | GPIO32; R19 = 10 kΩ to `3V3_ESP`; C10 = 1 nF to GND | docs: 10 kΩ pull-ups [S]; 1 nF + 10 k = 10 µs debounce (detent pulses 12–24 ms [M]) |
| 7 | `ENC_B` | GPIO33; R20 = 10 kΩ; C11 = 1 nF | |
| 8 | `ENC_SW` | GPIO25; R21 = 10 kΩ; C12 = 1 nF | |
| 9 | `IC1_SDA` | GPIO18; R22 = 10 kΩ to `3V3_ESP` | ESP32 is I²C slave; ~2.4 kHz [M] |
| 10 | `IC1_SCL` | GPIO19; R23 = 10 kΩ | IC1 drives SCL [M] |
| 11 | `DSP_SDA` | GPIO21; R24 = 4.7 kΩ | 125 kHz master: rise ≈ 0.85 × 4.7 k × 50 pF = 200 ns ≪ 4 µs ✔ [I] |
| 12 | `DSP_SCL` | GPIO22; R25 = 4.7 kΩ | |
| 13 | `IC1_IRQ` | GPIO23 via R26 = 1 kΩ; R27 = 10 kΩ to `3V3_ESP` | pin-plan: "direct 3.3 V output via 1 kΩ" [S]; idle high while the ESP32 boots |
The bench ran with only the ESP32's internal pull-ups [M]; the external values are slightly stronger than the internal ones and can be left unfitted to reproduce the bench exactly [I].

#### 6. B2 switch U2 (TPS1H000-Q1) and backlight switch U3 (TPS1H100-Q1)
##### 6.1 U2 TPS1H000AQDGNRQ1 (HVSSOP-8) — `B2_OUT`, current limit 0.30 A
| U2 pin | Name | Connects to | Value / reason |
|---|---|---|---|
| 8 | VS | `12V_AUX_FP`; C13 = 100 nF 100 V + C20 = 1 µF 50 V | 4–40 V [S] |
| 1 | IN | GPIO12 via R28 = 100 Ω; R29 = 10 kΩ to GND | VIH ≥ 2 V [S]; GPIO12 must be low at boot (MTDI strap) [S pin-plan] |
| 2 | DIAG_EN | GND | diagnostics off, standby ≤ 0.5 µA [S] |
| 3 | FAULT | NC (test pad) | no free GPIO |
| 4 | CL | R38 = **1.60 kΩ** to GND | I = 0.8 V × 600 / 1.60 k = 0.30 A (0.27–0.33 A) [S Eq. 1] |
| 5 | DELAY | R39 = 100 kΩ to `3V3_ESP` | auto-retry: 40 ms on / 1 s off in a fault [S]. The pin is rated for at most 7 V (datasheet 6.1), so the pull-up goes to 3.3 V; an earlier draft pulled it to VS, which the netlist review caught |
| 6 | GND | GND | |
| 7 | OUT | `B2_OUT` → J5 pin 5; C15 = 10 nF 100 V | |
| pad | — | GND pour with vias (optional per TI) | |
Drop at 0.15 A: 0.15 × 1 Ω = 0.15 V; at the 0.30 A limit 0.3 V [S RDS(on), I]. "Current-limited well under 400 mA" ✔ (docs).

##### 6.2 U3 TPS1H100AQPWPRQ1 (HTSSOP-14 PWP) — `J1_LED12` backlight rail, current limit 1.52 A
| Pin | Connects to |
|---|---|
| 8, 9, 10 VS | `12V_AUX_FP`, C14 = 100 nF 100 V |
| 2 GND, 12 DIAG_EN, pad | GND (diagnostics off) |
| 13 CL | R41 = 1.62 kΩ 1 % to GND: I = 1.233 V × 2000 / 1.62 k = 1.52 A (±20 %) [S, TI SLVSCM2D] |
| 14 ST | NC (open-drain status, unused) |
| 1, 4, 11 | NC |
| 3 IN | GPIO2 via R30 = 100 Ω, R31 = 10 kΩ to GND (GPIO2 must be low or floating for download mode [S pin-plan]) |
| 5, 6, 7 OUT | `J1_LED12` → J4 pin 5; C16 = 10 nF |
- The input takes 3.3 V logic directly, so no driver transistor is needed (the earlier Q4 2N7002 is gone).
- Netlist review change: the first draft used an Infineon BTS4140N here (about 1 Ω on-resistance, rated 0.2 A nominal, short-circuit current 0.7 A repetitive / ≤ 1.2 A peak [S]). The backlight switch is now deliberately oversized on both the prototype and the product board, so the LED rail current no longer needs to be measured. The TPS1H100-Q1 runs from 3.5 to 40 V (48 V for under 400 ms), draws under 0.5 µA in standby and has about 100 mΩ on-resistance [S, TI SLVSCM2D].
- U3 can be PWM-dimmed at up to 2 kHz (the IN pin PWM limit in the datasheet) if the faceplate's own dimming (IC1 bytes 2/3) is not enough [S].
- Q3 (previously the B2 driver) is deleted.

#### 7. Steering-wheel controls (B6/B8)
- J5 pin 3 `SWC_SIG` (B6) → node `SWC_RAW`: R32 = 1.00 kΩ pull-up to `3V3_ESP`, C17 = 1 nF to GND → R33 = 10 kΩ → GPIO39, C18 = 100 nF to GND, D3 = BAT54S clamp to `3V3_ESP`/GND.
- J5 pin 4 `SWC_GND` (B8) → GND.
- Voltages, V = 3.3 × R / (R + 1 k) [S ladder values, I maths]:
| Button | R to B8 | V at ADC |
|---|---|---|
| none (idle) | 5060 Ω | 2.76 V (above the 2.45 V accurate range, read as "idle") |
| Mode | 1040 Ω | 1.68 V |
| Seek < | 562 Ω | 1.19 V |
| Seek > | 300 Ω | 0.76 V |
| Vol + | 150 Ω | 0.43 V |
| Vol − | 54 Ω | 0.17 V (≥ 150 mV floor ✔) |
Neighbouring levels are ≥ 0.26 V apart; firmware windows at the midpoints. Filter τ = 10 k × 100 n = 1 ms.

#### 8. Ignition sense (optional, C21 pin 17)
J5 pin 7 `IGN_IN` → R34 = 68 kΩ → node `IGN_ADC`; or, as an alternative, R40 = 68 kΩ from `12V_AUX_FP` → `IGN_ADC` (R40 is marked DNP in the netlist; fit it only in place of R34, never both) so GPIO34 measures the protected battery voltage for the firmware low-battery power limiter (the inrush check). Node → R35 = 10.0 kΩ to GND, C19 = 100 nF, D4 = BAT54S clamp → GPIO34 [S docs: 68 k/10 k, clamp, 100 nF, ADC1]. Scale 0.128: 14.4 V → 1.85 V, 18 V → 2.31 V, 24 V jump start → 3.08 V (clamped). Optional wake: fit R8 (22 kΩ) to WAKE (§3). Fuse the tap at the C21 end (docs: installer practice) [S].

#### 9. Car-signal connector J5 (Micro-Fit 3.0 2×4)
| Pin | Net | Quadlock / car |
|---|---|---|
| 1 | CANH | A9 (MM-CAN H) |
| 2 | CANL | A10 (MM-CAN L) |
| 3 | SWC_SIG | B6 |
| 4 | SWC_GND | B8 |
| 5 | B2_OUT | B2 (SW A+, antenna amp) |
| 6 | GND / A13 | A13 tied to ground like stock [S docs] |
| 7 | IGN_IN | C21 pin 17 tap (optional) |
| 8 | GND | A11 / A12 |

#### 10. UART link J3 (Micro-Fit 3.0 2×3) to MB1 J4
| Pin | Net | ESP32 #2 |
|---|---|---|
| 1 | `UART2_TX` of ESP32 #1 → | RX GPIO13 via R36 = 100 Ω |
| 2 | `UART2_RX` of ESP32 #1 ← | TX GPIO14 via R37 = 100 Ω |
| 3, 4 | GND | |
| 5 | spare | NC (Main board 1 no longer drives this pin either) |
| 6 | spare | NC |
GPIO14 outputs a PWM burst at boot [S, secondary per pin-plan]; ESP32 #1 must ignore garbage until a framed hello message [I].

#### 11. Extension header J6 (1×5, 2.54 mm)
`5V_DIG`, `3V3_ESP`, GND, `DSP_SDA`, `DSP_SCL` — a shared I²C master bus (the LCD driver sits at 0x38 7-bit, so other devices must avoid that address) [S address, I use].

## Net list


Draft 2026-12-01 [I]. DEV = ESP32 #2 dev board (by GPIO name).

#### Power
- 5V_DIG: J2.1, D1.A, U1.3, C4.1, C5.1
- 5V_ESP: D1.K, C1.1, DEV.5V
- 3V3_ESP: DEV.3V3, R17.1, U1.5, C6.1, R1.1, R6.1, R19–R25.1, R27.1, R32.1, D3/D4 clamp high, J6.2
- 12V_AUX_FP: J2.3, C2.1, C3.1, U2.8, C13.1, C20.1, U3.8, U3.9, U3.10, C14.1, R40.1 (DNP)
- 3V3_ESP (additional): R39.1 (U2 DELAY pull-up)
- V12_AON: J2.5, U1.10, C7.1
- 3V3_AON: J2.6, TP
- GND: J2.2, J2.4, J3.3, J3.4, J4.1, J4.2, J4.14, J5.4, J5.6, J5.8, J6.3, U1.2, U2.6, U2.2, U2.pad, D2.3, Q1.S, Q2.S, R4.2, R7.2, R11.2, R14.2, R16.2, R29.2, R31.2, R35.2, R38.2, R41.2, U3.2, U3.12, U3.pad, Z1.A, all cap returns, DEV.GND

#### CAN / wake
- TXD: U1.1, R1.2, JP1.2 ; JP1.1 → R2 → DEV.GPIO27
- RXD: U1.4 → R3 → DEV.GPIO35
- CAN_EN: U1.6, R4.1, DEV.GPIO26 ; CAN_NSTB: U1.14, R11.1, DEV.GPIO5
- NFAULT: U1.8, R6.2, DEV.GPIO36
- WAKE: U1.9, R7.1, R8.2(DNP) ; IGN_IN: J5.7, R8.1, R34.1
- CANH: U1.13, R10, J5.1, D2.1, R12(DNP) ; CANL: U1.12, R9, J5.2, D2.2, R13(DNP) ; mid → C8(DNP)
- INH: U1.7, R5.1 ; INHG: R5.2, R14.1, Z1.K, Q1.G
- ENABLE: J2.7, Q1.D, Q2.D
- HOLD_G: Q2.G, R15.2, R16.1 ; R15.1 → DEV.GPIO15

#### Faceplate J1 (J4 header)
- J1_VDD: J4.3, R17.2, C9.1
- J1_PTB4: J4.4, TP4, R18(DNP) → DEV.GPIO34
- J1_LED12: J4.5, U3.5, U3.6, U3.7, C16.1
- ENC_A: J4.6, R19.2, C10.1, DEV.GPIO32 ; ENC_B: J4.7, R20.2, C11.1, DEV.GPIO33 ; ENC_SW: J4.8, R21.2, C12.1, DEV.GPIO25
- IC1_SDA: J4.9, R22.2, DEV.GPIO18 ; IC1_SCL: J4.10, R23.2, DEV.GPIO19
- DSP_SDA: J4.11, R24.2, DEV.GPIO21, J6.4 ; DSP_SCL: J4.12, R25.2, DEV.GPIO22, J6.5
- IC1_IRQ: J4.13, R26.2, R27.2 ; R26.1 → DEV.GPIO23

#### Switches, SWC, ignition, link
- B2_EN: DEV.GPIO12, R28.1 ; U2_IN: U2.1, R28.2, R29.1 ; U2.4 CL → R38 ; U2.5 DELAY → R39.2 ; B2_OUT: U2.7, C15.1, J5.5
- BL_EN: DEV.GPIO2, R30.1 ; U3_IN: R30.2, R31.1, U3.3 ; U3_CL: U3.13, R41.1
- SWC_RAW: J5.3, R32.2, C17.1, R33.1 ; SWC_ADC: R33.2, C18.1, D3.mid, DEV.GPIO39
- IGN_ADC: R34.2, R40.2 (DNP), R35.1, C19.1, D4.mid, DEV.GPIO34 ; R40.1 → 12V_AUX_FP (fit R34 or R40, not both)
- UART: J3.1 → R36 → DEV.GPIO13 ; DEV.GPIO14 → R37 → J3.2 ; J3.5, J3.6 NC
- J6.1: 5V_DIG

## Parts list


Rough single-quantity USD; [S] read, else [U].

#### Semiconductors
| Ref | Qty | Part | Package | LCSC | Unit $ | Note |
|---|---|---|---|---|---|---|
| U1 | 1 | TI TCAN1043HDRQ1 | SOIC-14 | not at LCSC — TI store $2.08 (5 045 in stock), TME | 2.08 [S] | H = 60 V VSUP; LCSC fallback TCAN1043DRQ1 C2962262 + 36 V Zener on VSUP |
| U2 | 1 | TI TPS1H000AQDGNRQ1 | HVSSOP-8 PowerPAD | C2653764 | 0.73 [S] | B2, 0.30 A limit (4 806 in stock when checked) |
| U3 | 1 | TI TPS1H100AQPWPRQ1 | HTSSOP-14 PWP | — | ≈ 1.50 [U] | backlight switch, 1.52 A limit |
| D1 | 1 | Vishay SS34 | SMC (DO-214AB) | — | 0.05 | dev-board feed |
| D2 | 1 | TI ESD2CAN24QDBZRQ1 (pins: 1 IO, 2 IO, 3 GND) | SOT-23 | — | 0.40 [U] | CAN ESD [S pinout] |
| D3, D4 | 2 | BAT54S | SOT-23 | — | 0.03 | ADC clamps |
| Z1 | 1 | BZT52C12 | SOD-123 | — | 0.02 | INH gate clamp |
| Q1, Q2 | 2 | 2N7002 (60 V) | SOT-23 | — | 0.02 | wake, hold |

#### Passives (0805, 1 % unless noted)
| Ref | Qty | Value | Note |
|---|---|---|---|
| R1, R6, R19–R23, R27 | 8 | 10 kΩ | TXD pull-up, nFAULT, encoder, IC1 bus, IRQ |
| R2, R3, R28, R30, R36, R37 | 6 | 100 Ω | series |
| R38 | 1 | 1.60 kΩ | U2 current limit 0.30 A |
| R39 | 1 | 100 kΩ | U2 DELAY pull-up to 3.3 V (auto-retry) |
| R41 | 1 | 1.62 kΩ 1 % | U3 current limit (1.52 A) |
| R4, R5, R11, R14, R16 | 5 | 100 kΩ | |
| R7 | 1 | 470 kΩ | WAKE bias |
| R8 | 0 (DNP) | 22 kΩ | ignition wake |
| R9, R10 | 2 | 0 Ω | CMC bypass |
| R12, R13 | 0 (DNP) | 60.4 Ω 1206 | split termination |
| R15, R26 | 2 | 1 kΩ | |
| R17 | 1 | 10 Ω | J1-3 feed |
| R18 | 0 (DNP) | 0 Ω | J1-4 → GPIO34 |
| R24, R25 | 2 | 4.7 kΩ | display I²C |
| R29, R31 | 2 | 10 kΩ | strap pull-downs (R31 also holds the U3 input low) |
| R32 | 1 | 1.00 kΩ 1206 | SWC pull-up (1206: 0.12 W if B6 is shorted to 14 V) |
| R33 | 1 | 10 kΩ | SWC filter |
| R34 | 1 | 68 kΩ | ignition divider (or fit R40 instead) |
| R40 | 0 (DNP) | 68 kΩ | 12V_AUX_FP sense for the low-battery limiter; fit only in place of R34 |
| R35 | 1 | 10.0 kΩ | ignition divider |
| C1, C5 | 2 | 10 µF 10 V / 4.7 µF 10 V | |
| C2, C7, C13, C14 | 4 | 100 nF 100 V X7R 1206 | |
| C3 | 1 | 1 µF 100 V X7R 1210 | |
| C20 | 1 | 1 µF 50 V X7R | U2 VS |
| C4, C6, C18, C19 | 4 | 100 nF | |
| C8 | 0 (DNP) | 4.7 nF | termination |
| C9 | 1 | 1 µF | J1-3 |
| C10–C12, C17 | 4 | 1 nF | debounce, SWC |
| C15, C16 | 2 | 10 nF 100 V | switch outputs |
| L1 | 0 (DNP) | CAN common-mode choke footprint | part not researched [U] |

#### Connectors
| Ref | Qty | Part | Unit $ |
|---|---|---|---|
| J1 | 2 | 1×15 female header 2.54 mm | 0.30 |
| J2, J5 | 2 | Molex Micro-Fit 3.0 43045-0812 | 1.20 [U] |
| J3 | 1 | Molex Micro-Fit 3.0 43045-0612 | 1.00 [U] |
| J4 | 1 | 1×14 2.54 mm header (+ adapter ribbon to faceplate J1) | 0.20 |
| J6 | 1 | 1×5 2.54 mm header | 0.10 |
| JP1 | 1 | 2-pin header + jumper (supplied **not fitted**) | 0.05 |

#### Rough cost
≈ $12–15 in parts, bare PCB 100 × 60 mm 2-layer ≈ $5 for 5 pcs [U].

## Layout notes


#### Board
- 100 × 60 mm, two layers, 1.6 mm, bottom layer a solid ground pour. Four M3 holes at the corners.
- Mounted on top of the DIN cage in the space freed by the CD mechanism (decided 2026-12-01), with J4 (faceplate J1 interface) towards the faceplate so the 14-wire ribbon stays at 100 mm or less. Mounting above Main board 1's rear area was ruled out, because the heatsink and fan occupy x 20–155 there.

#### Zones
| Zone | Contents |
|---|---|
| Faceplate edge (top) | J4 1×14 header, encoder/IC1/display pull-ups and the 1 nF debounce caps close to J4 |
| Centre | ESP32 #2 sockets with the USB end at a board edge (reachable when the radio is out) |
| Car edge (bottom) | J5 car connector, D2 ESD diode within 5 mm of J5, then U1 TCAN1043H, L1/R9/R10, DNP termination, JP1 jumper next to U1 with silkscreen "CAN TX — FIT ONLY FROM STAGE C, MM-CAN ONLY" |
| Power edge (side) | J2 from MB2, D1, U2 TPS1H000-Q1 (HVSSOP-8, pad vias) and U3 TPS1H100-Q1 (HTSSOP-14 PWP, pad vias) with ≈ 1 cm² copper each, J3 UART link, J6 extension |

#### Rules
- CANH/CANL as a 100 Ω-ish differential pair from J5 → D2 → U1, short, no stubs; keep them away from the U2/U3 outputs.
- `ENABLE` (and `V12_AON`) traces: **≥ 0.6 mm** clearance to every other net on the outer layers — they idle at battery voltage and can reach the 53.3 V TVS clamp; IPC-2221 B2 (external, uncoated) asks 0.6 mm for 31–100 V [S, conservative reading of secondary sources; standard itself not read].
- `V12_AON` and `ENABLE` are the only always-live nets while parked; nothing else should leak into them (no LEDs on these nets).
- J1-5 / U3 output (12 V) must never be routed adjacent to a GPIO trace over a long run (a short could put 12 V on a 3.3 V pin); keep ≥ 1 mm and separate the J4 pin 5 trace from pins 4/6 on the board side.
- SWC and ignition RC filters next to the ESP32 ADC pins, clamps (D3, D4) right at the pins.
- Ground: single ground plane; J5 pins 6 and 8 (A13 and A11/A12) and J2 GND all land on it. This creates the harness ground loop noted in the hum check — measure hum before changing anything.

## Decision log


| Decision | Reason | Sources |
|---|---|---|
| **TCAN1043H-Q1** (H version, 60 V VSUP) as transceiver and wake source | Docs list TCAN1043 for INH-based wake; H version because `V12_AON` follows the battery up to the 53.3 V clamp | TCAN1043 §6.4 [S] |
| **Listen-only by TXD:** TXD pulled up 10 kΩ to VIO, GPIO27 reaches it only through jumper JP1, shipped open | Docs layer-2 guarantee; EN must stay controllable to reach Go-to-Sleep (EN = H, nSTB = L), so EN cannot be hard-wired low | can-transceiver.md [S]; TCAN1043 Table 8-3 [S] |
| **INH → 2N7002 inverter → `ENABLE`**, plus a second 2N7002 driven by ESP32 #2 (`PWR_HOLD`, GPIO15); wired-OR on the open-drain line | Docs: INH needs an inverting transistor; hold signal from the ESP32 OR'd with the wake source | power.md [S] |
| Ignition wake via the TCAN1043 **WAKE pin** (22 kΩ series DNP, 470 kΩ bias to GND because WAKE needs ≥ VSUP − 1.9 V) instead of a separate transistor; ignition ADC sense on GPIO34 (68 k / 10 k) | The WAKE pin is made for it and is already powered from VSUP; docs want footprints for both wake sources | TCAN1043 §8.4.6.2 [S], power.md [S] |
| **GPIO clash resolved by keeping the bench-proven faceplate pins** (18/19/23/21/22/32/33, push 25) and moving: CAN RX → GPIO35, CAN TX stays 27, J1-4 sense dropped from the GPIO list (test pad) | The bench layout works today [M]; GPIO4 is not on the dev boards; 35 is an input-only pin that suits RXD | pin-plan.md [S], faceplate-display.md [M] |
| TCAN EN = GPIO26, nSTB = GPIO5, nFAULT = GPIO36; UART2 to ESP32 #1 on GPIO14 (TX) / 13 (RX); B2 = GPIO12; backlight = GPIO2; SWC = GPIO39 | Uses every remaining pin while respecting strap rules (12 and 2 low at boot through pull-downs) | pin-plan.md strap table [S] |
| **J1-3 fed from the dev board's 3V3 pin** through 10 Ω, as on the bench | Same supply as the ESP32 I/O, so IC1 logic levels match; bench-proven | faceplate-display.md [M] |
| External pull-ups: 10 kΩ encoder/IC1 bus/IRQ, 4.7 kΩ display bus; 1 nF debounce on encoder and push | Docs specify 10 kΩ encoder pull-ups; stronger than the internal pull-ups the bench used | pin-plan.md [S], [I] |
| **B2 switched by a TPS1H000-Q1 with a 0.30 A current limit (1.60 kΩ, auto-retry); J1-5 backlight by a TPS1H100-Q1 limited at 1.52 A** (first drafted as a BTS4140N; changed in the netlist review so the backlight is generously sized) | Docs ask for B2 "current-limited well under 400 mA"; the BTS4140N limits only at 0.7–1.2 A and is rated 0.2 A nominal, too small for a generous backlight feed | TPS1H000-Q1 §5.5, §6.3 [S]; BTS4140N [S] |
| SWC pull-up 1.00 kΩ to 3.3 V | Puts all six ladder states inside the ADC range with ≥ 0.26 V spacing | quadlock-pinout.md ladder values [S], maths [I] |
| Car signals on one 8-pin Micro-Fit (CANH, CANL, B6, B8, B2, A13/GND, IGN, GND) | "A separate car-signal connector on the Faceplate board" (settled); latching | docs [S] |
| No 120 Ω termination (split DNP footprint); CAN common-mode choke footprint DNP with 0 Ω bypass | ADMIN rule; bus already terminated | docs [S] |
| Extension header reduced to `5V`, `3V3`, GND and the display I²C bus | No free GPIOs on the 30-pin dev board at the time (GPIO4 later turned out to be broken out and is now spare) | [I] |
| `3V3_AON` from MB2 is reserved (test pad), not used | The TCAN1043H runs its wake logic from VSUP; no other always-on logic needed | TCAN1043 Table 8-3 [S] |

## Open points when the design was finished


| # | Issue | Why it matters | What to do | Label |
|---|---|---|---|---|
| 1 | J1 pitch on the faceplate PCB and the stock ribbon connector type are not recorded | J4 header type | Measure; J4 is a 2.54 mm header with an adapter cable for now | [U] |
| 2 | Dev-board header order and spacing (same as MB1) | Footprint | Measure both boards | [U] |
| 3 | **Resolved:** tUV = 159–340 ms, rails up in ≈ 50 ms ✔ | — | — | [S] |
| 4 | **Resolved, design changed:** WAKE VIH = VSUP − 1.9 V; the first draft (22 k / 47 k, 9.8 V) would never wake. R7 changed to 470 kΩ → ≈ 13.4 V ✔ | — | bench-test the ignition wake once fitted | [S] |
| 5 | All 20 usable GPIOs of the plug-in dev board were thought to be used (GPIO4 has since been found broken out and is spare) | No spare pins; extension bus reduced to power + display I²C | Final product (WROOM-32E soldered) frees GPIO4/16/17 | [I] |
| 6 | J1-4 (IC1 PTB4) no longer read | Its purpose is unknown; it never changed in 38 captures [M] | Test pad + DNP 0 Ω to GPIO34 | [M]/[I] |
| 7 | **Resolved:** B2 now uses a TPS1H000-Q1 limited at 0.27–0.33 A. Antenna-amp current still unknown — raise to 0.40 A (1.20 kΩ) if it starts into the limit | — | — | [S]/[U] |
| 8 | **Answered:** a B6 short to 14.4 V pushes (14.4 − 3.3) / 1 k = 11 mA into `3V3_ESP`; the ESP32 itself always draws ≥ 40–100 mA from that rail (docs: RX 95–100 mA, Table 5-4), so the rail cannot rise — the 11 mA is simply absorbed; R32 dissipates 0.12 W (0805 0.125 W — use a **1206** for R32) | — | R32 → 1206 | [S]/[I] |
| 9 | Stock radio's own SWC pull-up value unknown | Ladder voltages differ from the stock radio | Irrelevant as long as firmware uses this board's values | [I] |
| 10 | ESD2CAN24 24 V working voltage vs a 24 V jump start | Diode may conduct on a CAN-to-battery fault during a jump start | Accept (bus faults to battery are rare); the transceiver itself tolerates ±70 V | [S]/[I] |
| 11 | Board location in the cavity | Mechanical | Measure cavity depth and the space behind the faceplate | [U] |
| 12 | **Resolved:** 2N7002LT1G read (onsemi: 60 V, VGS(th) 1.0–2.5 V, ±20 V) — see the small-parts notes on the [Power board notes](power-board-notes.md) page. BZT52C12 (12 V gate clamp) is the same BZX84-family voltage grade in SOD-123 [I] | — | — | [S] |
| 13 | **Answered:** TCAN1043HDRQ1 is **not** at LCSC (only the VSON TCAN1043HGDMTTQ1, C2671721); DigiKey/Mouser $2.47 but 0 stock when checked; **TI store $2.08, 5 045 in stock**; also TME [S search summary]. LCSC fallback: TCAN1043DRQ1 (SOIC-14, C2962262, VSUP ≤ 45 V) plus a BZT52C36 36 V Zener from VSUP to GND on the Faceplate board — the 1 kΩ in V12_AON limits a 53 V clamp event to (53 − 36) / 1 k = 17 mA, 0.6 W for the TVS-clamp duration [I] | — | order the H version from TI | [S]/[I] |

## Part research and sources

One subsection per part or topic, with the datasheet sections and distributor pages the values above come from.

### Faceplate J1 interface and car signals — facts from the docs


All from `docs/car/faceplate-display.md`, `docs/logs/faceplate-log.md`, `docs/firmware/pin-plan.md`, `docs/car/quadlock-pinout.md`, `docs/hardware/power.md` (read 2026-12-01).

#### J1 (14-pin single-row, white SMD header on the faceplate PCB, straight-through grey ribbon) [M]
| J1 | Function | Level | Bench GPIO (2026-11-30) [M] |
|---|---|---|---|
| 1, 2, 14 | GND | | GND |
| 3 | IC1 VDD (MC68HRC908JL3E) | 3.07 V in the car; fed from the ESP32 3V3 on the bench; ≈ 4.2 kΩ to GND with ribbon | ESP32 3V3 pin |
| 4 | IC1 PTB4, steady HIGH (4.3 V in car, 0 edges in 38 captures) | | 27 (input) |
| 5 | LED backlight supply | 12.05 / 11.49 / 11.55 V; must never reach an ESP32 pin | 12 V bench supply |
| 6 / 7 | Rotary encoder A / B, mechanical contacts to GND | 3.07 V open (main-board pull-ups) | 32 / 33 |
| 8 | Knob push (ON/OFF), contact to GND | [I] | 25 planned (wire detached on bench) |
| 9 / 10 | IC1 I²C SDA / SCL (~2.4 kHz software I²C, IC1 is the only SCL master; ESP32 is slave) | ≤ 3.3 V with stock board unplugged | 18 / 19 |
| 11 / 12 | Display I²C SDA / SCL (~125 kHz, ESP32 master, address 0x70 8-bit / 0x38 7-bit, PCF8576-class) | ≤ 3.3 V | 21 / 22 |
| 13 | IC1 IRQ, active low, ESP32 pulls low ~300 µs before a transaction | 3.3 V | 23 |
Bench used internal ESP32 pull-ups only, no level shifters, no external resistors; worked for all 25 buttons, knob rotation and the display [M]. Power order on the bench: ground, then USB, then 12 V [M].
J1 connector pitch and the stock ribbon's main-board-side connector type are not recorded in the docs [U].

#### Car signals via the adapter harness [S, docs]
| Signal | Quadlock | Note |
|---|---|---|
| MM-CAN H / L | A9 / A10 | 125 kbps; ~60 Ω between them unpowered (two terminators elsewhere) → no 120 Ω here |
| SWC ladder | B6 (signal), B8 (SWC ground, 0 Ω to chassis) | idle ≈ 5060 Ω, Vol+ 150 Ω, Vol− 54 Ω, Seek< 562 Ω, Seek> 300 Ω, Mode 1040 Ω to B8 |
| A13 | BCM radio anti-theft sense | design rule: Faceplate board grounds A13 |
| B2 SW A+ | rear-window antenna amplifier feed | +12 V while the radio is on, ≤ 400 mA, stock limit 1.2 A |
| A11 / A12 | signal / load ground | bridged with A13 in the stock radio |
| Ignition (optional) | C21 pin 17 GY-BU in the passenger footwell, not the Quadlock | 68 k / 10 k divider, Schottky clamp to 3V3, 100 nF, ADC1 only |

#### Pin-plan clash (docs/firmware/pin-plan.md) [S]
"`GPIO 27` and `GPIO 32/33` clash between the bench layout and that plan, so one of them has to change before the final PCB." Bench: J1-4 on 27, encoder on 32/33. Plan: CAN TX on 27, encoder on 34/35, push on 32, CAN RX on GPIO4 (then believed not to be broken out on the dev boards, corrected on 2026-12-01; the sniffer uses 33). Resolution in the decision log.

### TI TCAN1043H-Q1 — CAN transceiver with INH and WAKE (wake source + listen-only receiver)


Datasheet: https://www.ti.com/lit/ds/symlink/tcan1043-q1.pdf — SLLSEV0G, revised December 2024.

#### Pinout, SOIC-14 (D) [S] (Table 5-1, p.4)
| Pin | Name | Note |
|---|---|---|
| 1 | TXD | CAN transmit input; weak internal pull-up (recessive) |
| 2 | GND | |
| 3 | VCC | 5 V bus supply |
| 4 | RXD | receive output (VIO level), tri-state |
| 5 | VIO | I/O supply 2.8–5.5 V |
| 6 | EN | mode input, internal pull-down |
| 7 | INH | high-voltage output, "can be used to control system voltage regulators" |
| 8 | nFAULT | fault output (inverted) |
| 9 | WAKE | high-voltage local wake input |
| 10 | VSUP | reverse-blocked battery input |
| 11 | NC | |
| 12 | CANL | |
| 13 | CANH | |
| 14 | nSTB | standby input, internal pull-down |

#### Ratings [S] (§6.1, §6.4)
| Item | Value |
|---|---|
| VSUP recommended | 4.5–45 V standard; **4.5–60 V H versions** |
| VCC / VIO | 4.5–5.5 V / 2.8–5.5 V (abs max 7 V both) |
| CANH/CANL abs max | ±58 V standard, ±70 V H versions |
| INH abs max | 58 V (70 V H) and ≤ VSUP + 0.3 V; INH output current 1 mA recommended, 4 mA abs max |
| WAKE abs max | 58 V (70 V H) and ≤ VSUP + 0.3 V; WAKE current 3 mA abs max |
| RXD/nFAULT current | ±2 mA recommended |
| SOIC RθJA | 78 °C/W |

#### Supply currents [S] (§6.7)
| Mode | ISUP (VSUP) |
|---|---|
| Normal / Silent / Go-to-Sleep | 40 typ / 70 max µA |
| Standby (VCC, VIO present) | 15 / 45 µA |
| **Sleep, VCC = VIO = VINH = 0 V** | **15 / 30 µA** |
ICC (VCC): recessive ≤ 5 mA, Silent ≤ 2.5 mA, dominant ≤ 70–80 mA. IIO ≤ 5 µA in sleep.
INH high-level drop ≤ 1 V at −0.5 mA; leakage ±5 µA in sleep [S, p.11].

#### Modes [S] (Table 8-3, §8.4)
| VCC, VIO | EN | nSTB | Mode | INH |
|---|---|---|---|---|
| present | H | H | Normal (driver on) | ON |
| present | L | H | **Silent (driver off, receiver on)** | ON |
| present | H | L | Go-to-Sleep → Sleep after t_go_to_sleep (needs WAKERQ cleared) | ON → OFF |
| present | L | L | Standby (low-power bus monitor) | ON |
| below UV | X | X | Sleep | OFF (high Z) |
| VSUP below UV | X | X | Protected | OFF |
- A valid remote wake-up pattern on the bus or a local wake on WAKE moves the device to Standby and turns INH on [S §8.4.6].
- WAKE: bidirectional threshold (rising or falling edge); unused WAKE "should be pulled to ground or VSUP" [S §8.4.6.2]. RSERIES ≥ VSUPMAX / IIO(WAKE) ≈ 20 kΩ for 58 V; RBIAS < 60 kΩ for a high-side switch to the battery [S, Figure 8-6].
- TXD weak pull-up; TI advises an adequate external pull-up [S §8.3.7.8].

#### Use in this design [I]
- **H version** (TCAN1043HDRQ1, SOIC-14) because `V12_AON` follows the battery and can reach the 53.3 V TVS clamp; the standard version is recommended only to 45 V.
- VSUP from `V12_AON` (MB2, 1 kΩ). Parked: Sleep, 15–30 µA, INH off.
- Wake: bus wake-up pattern (MM-CAN traffic) or ignition edge on WAKE → INH high → N-FET pulls `ENABLE` low → MB2 starts the rails.
- Listen-only in hardware: TXD pulled to VIO with 10 kΩ; the ESP32 CAN TX reaches TXD only through removable jumper JP1 (open = recessive forever). The docs' layer-2 guarantee (TXD tied to 3.3 V) [S docs/hardware/can-transceiver.md].
- **Undervoltage filter tUV = 159 min / 340 max ms** for VCC and VIO; "The device transitions into sleep mode if at any time either or both the VCC or VIO supplies have an under voltage condition that lasts longer than timer tUV"; setting WAKERQ (on a wake) clears the tUV timer [S §6.8 timing table, §8.3.3, §8.4.5]. So after a wake the rails must be up within 159 ms; the MB2 start (≈ 29 ms hot-swap ramp + LM2576 start) takes ≈ 50 ms ✔ [I].
- **WAKE thresholds** [S §6.7]: VIH = VSUP − 1.9 V, VIL = VSUP − 3.5 V (standby and sleep), IIH/IIL 15–25 µA. tGo_To_Sleep 5–50 µs; bus wake filter tWK_FILTER 0.5–1.8 µs; WUP timeout 0.5–2 ms [S timing table].
- Logic inputs VIH 0.7 × VIO, VIL 0.3 × VIO [S].

#### ESD2CAN24-Q1 (from docs)
TI ESD diode, 24 V working, IEC 61000-4-2 ±30 kV contact, 3 pF — https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf [S, docs/hardware/can-transceiver.md]. Pinout not read [U].
- **Will ordinary MM-CAN traffic wake it? [I from S values]** The wake-up pattern is dominant–recessive–dominant phases, each longer than tWK_FILTER (0.5–1.8 µs), all inside tWK_TIMEOUT (0.5–2 ms) [S]. At 125 kbps one bit is 8 µs, and every CAN frame contains dominant and recessive runs of ≥ 1 bit (≥ 8 µs) within far less than 0.5 ms, so the first frame the IPC sends after ignition is a valid WUP ✔.

### TI TPS1H000-Q1 — high-side switch with adjustable current limit (B2 output)


Datasheet: https://www.ti.com/lit/ds/symlink/tps1h000-q1.pdf — SLVSDO6E, revised May 2026.

#### Facts used [S]
| Item | Value | Where |
|---|---|---|
| Package | DGN HVSSOP-8 PowerPAD: 1 IN, 2 DIAG_EN, 3 FAULT, 4 CL, 5 DELAY, 6 GND, 7 OUT, 8 VS; pad "connect to device GND or leave floating" | §4, Table 4-1 (p.3) |
| VS abs max | 42 V (t < 400 ms); reverse −36 V (1 min, with GND network) | §5.1 |
| VS operating | 4–40 V; nominal DC load ≤ 1 A | §5.3 |
| IN, DIAG_EN | 0–40 V; IN internal pull-down; VIH ≥ 2 V, VIL ≤ 0.8 V | §5.3, §5.5 |
| Standby current | ≤ 0.5 µA at 25 °C, ≤ 3 µA at 125 °C (IN = DIAG_EN = 0) | §5.5 |
| Operating current | ≤ 5 mA | §5.5 |
| RDS(on) | 1000 mΩ typ at 25 °C, 2000 mΩ at 150 °C | §5.5 |
| Internal current limit (CL to GND) | 1–1.8 A | §5.5 |
| External limit | RCL = VCL(th) × K(CL) / IOUT with VCL(th) = 0.8 V, K(CL) = 600 (Eq. 1); accuracy ±20 % ≥ 0.05 A, ±15 % ≥ 0.15 A, ±10 % for 0.3–1 A (VS − VOUT ≥ 2.5 V, overload > 1.5 × setting) | §6.3, §5.5 |
| Current-limit behaviour | DELAY to GND = holding; DELAY to GND via C = latch-off; DELAY pulled up (> 2.7 V; the pin's absolute maximum is 7 V, so pull it to 3.3 V, not to VS) = auto-retry, on 35–45 ms / off 0.8–1.2 s | §6.3.2, §5.5 |
| Thermal shutdown | 175 °C, reset 155 °C | §5.5 |
| FAULT | open drain, ≤ 5 V recommended | §5.3 |

#### Use [I]
- `B2_OUT`: RCL = 0.8 × 600 / 0.30 A = **1.60 kΩ** → limit 0.27–0.33 A (±10 %). Below the stock 400 mA continuous rating, as the docs ask ("current-limited well under 400 mA").
- Auto-retry: DELAY → 100 kΩ pulled up to 3.3 V (not to VS: the pin is rated for at most 7 V, datasheet 6.1). IN driven straight from ESP32 #2 GPIO12 (VIH 2 V ✔, internal pull-down plus the 10 kΩ strap pull-down). DIAG_EN to GND (diagnostics off), FAULT not connected (no free GPIO).
- Supply `12V_AUX_FP` ≤ 27.3 V in operation (MB2 OVLO) < 40 V ✔.
- Antenna-amplifier current itself is unknown [U]; if it starts up into the limit, raise to 0.40 A (RCL 1.20 kΩ).

### TI TPS1H100-Q1 — backlight high-side switch (added in the netlist review)

Datasheet: https://www.ti.com/lit/ds/symlink/tps1h100-q1.pdf — SLVSCM2D, October 2014, revised December 2019 [S].

| Item | Value | Where |
|---|---|---|
| Function | Single-channel smart high-side switch; version A has an open-drain status output (ST), version B a current-sense output (CS) | Features, page 1 |
| Supply | 3.5–40 V operating; 48 V absolute maximum for under 400 ms; −18 V reverse polarity | Features; §6.1 |
| Standby current | under 0.5 µA | Features |
| Input | 3.3 V and 5 V logic compatible; IN PWM up to 2 kHz | Features; §6.1 |
| Current limit | external: I = V(CL,th) × K(CL) / RCL with V(CL,th) = 1.233 V and K(CL) = 2000; accuracy ±20 % at ≥ 0.5 A, ±14 % at ≥ 1.6 A; internal limit 7–13 A; the lower of the two applies | §6.5, current-limit section |
| Pins (PWP HTSSOP-14, version A) | 1, 4, 11 NC; 2 GND; 3 IN; 5–7 OUT; 8–10 VS; 12 DIAG_EN; 13 CL; 14 ST; thermal pad to GND or floating | Pin Functions table |

Design use [I]: RCL = 1.62 kΩ gives 1.233 × 2000 / 1620 = 1.52 A. DIAG_EN and the pad go to ground, ST stays open, IN is driven straight from ESP32 #2 GPIO2 through 100 Ω with the existing 10 kΩ pull-down. The part replaces the BTS4140N, whose 0.2 A nominal rating was too small for a generously sized backlight feed.
