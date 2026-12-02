# Main board 2: power board

[Index](../INDEX.md) · [Prototype PCBs](prototype-pcbs.md) · [Power](power.md) · Full notes: [Power board notes](design-notes/power-board-notes.md)

Main board 2 turns the battery feed into every rail the system needs: a protected 12 V, the adjustable 24–28 V amplifier rail, the 5 V logic rail and two small switched 12 V outputs. It is a 150 × 60 mm four-layer board that stacks above the front strip of Main board 1. The design reasons and the settled values are in [Power](power.md); this page describes the board itself. All values are calculated from the datasheet equations `[I]` using the cited part data `[S]`, and none has been measured on a built board yet.

## Power path

```
 Battery + (20 A fuse, 2.5 mm²) --> J1 XT60PW-M
   --> D1 SMBJ33CA bidirectional TVS at the connector
   --> Q1 CSD19536KTT + U1 LM74700-Q1 reverse-polarity stage --> V_RP
   --> D3 second load-dump TVS (SMBJ33A, or SM8S33AHM3 in the shared footprint)
   --> RS1 3 mΩ + Q2 CSD19536KTT + U2 LM5069-1 hot-swap limiter --> 12V_PROT
   --> D2 load-dump TVS after the limiter
   --> L1 1 µH filter --> 12V_BIN --> two-phase LM5122 boost --> VAMP 24–28 V --> F1 15 A --> J2 to Main board 1
   12V_PROT --> U6 LM2576HV-ADJ --> 5V_DIG 5.31 V --> J3 (Main board 1) and J4 (Faceplate board), 1.1 A PTC each
   12V_PROT --> U7 BTS4140N --> AMP_REMOTE (J5, switched 12 V for the sub amplifier)
   12V_PROT --> F2 MF-R200 (2 A) --> 12V_AUX_FP;  F3 MF-R030 (0.3 A) --> 12V_AUX_MB1 (fan)
   V_RP --> 1 kΩ --> V12_AON (always-on supply for the CAN transceiver's wake logic)
```

| Rail | Voltage | Design current | Used by |
|---|---|---|---|
| `VBAT`, `V_RP` | 9–16 V, transients clamped at about 53 V | 16 A worst case | input stage |
| `12V_PROT` | `V_RP` minus about 70 mV | 16 A | boost, 5 V buck, switched outputs |
| `VAMP` | 24–28 V, set by ESP32 #1 (24 V if the control line floats) | 4.15 A continuous at 26 V, 108 W | the four `TAS5830` on Main board 1 |
| `5V_DIG` | 5.31 V | 2 A | both ESP32 dev boards (each behind its own Schottky), the Main board 1 3.3 V regulator, the DAB+ board |
| `12V_AUX_FP` | 12 V | 2 A fuse | faceplate backlight (1.5 A switch) and the `B2` antenna feed (0.3 A switch) |
| `12V_AUX_MB1` | 12 V | 0.3 A fuse | cooling fan |
| `V12_AON` | battery through 1 kΩ | about 1 mA | `TCAN1043H-Q1` supply on the Faceplate board |

## Stage by stage

**Reverse polarity.** The `LM74700-Q1` drives `Q1` as an ideal diode. Its enable pin is fed from `12V_PROT`, so while parked the controller is off and the MOSFET's body diode still blocks a reversed battery. The `LM74800-Q1` with back-to-back MOSFETs (about 3 µA shutdown current and a real load disconnect) is noted for the next iteration.

**Hot-swap limiter.** The `LM5069-1` (latching version) limits the inrush into roughly 11 mF of bulk capacitance across both main boards to a ramp of about 29 ms. Settings: undervoltage lockout 8.96 V rising / 7.96 V falling and overvoltage lockout 27.3 V rising / 26.0 V falling (divider 47.5 kΩ / 15.4 kΩ / 6.34 kΩ), `RS1 = 3 mΩ`, a 50 W MOSFET power limit (`RPWR = 15.4 kΩ`) and a 1.5 µF fault timer `[S, LM5069 datasheet equations 1–24]`. The divider is powered through the PNP `Q3` only while `ENABLE` is pulled low, so the limiter and everything behind it are off while parked. A latched fault clears by releasing and re-asserting `ENABLE`. A 4.7 kΩ bleeder on `12V_PROT` discharges the output after shutdown.

**Two-phase boost.** Two `LM5122` run interleaved as master and slave, wired as the datasheet's multiphase table and TI's LM5122EVM-2PH show: `OPT` grounded on both, master `SYNCOUT` to slave `SYNCIN/RT`, slave `FB` tied to its `VCC`, and `COMP`, `UVLO`, `SS` and `RES` shared `[S, LM5122 datasheet Table 1 and section 8.2; TI SNVU205]`. Each phase has a 22 µH inductor: the PROD Tech `PSPMAA1770-220M-CGP` (23 A saturation) on the first build, because the current limit can reach 12.5 A, with the TAI-TECH `TMPA1265SP-220MN-D` (10 A saturation) as the alternative; the footprint is meant to take both, which is checked when it is drawn, a 7 mΩ sense resistor and two `IPD048N06L3 G` MOSFETs. `RT = 36.5 kΩ` gives 250 kHz per phase, 180° apart. Compensation is 24.9 kΩ with 68 nF and 560 pF; **the 24.9 kΩ resistor is an axial through-hole part in a turned-pin socket** so loop stability can be tuned by hand on the bench. Soft-start 1 µF, hiccup timer 2.2 µF, UVLO divider 24.9 kΩ / 3.92 kΩ.

**Rail setting.** The feedback divider (49.9 kΩ + 825 Ω over 2.67 kΩ, 0.1 %) alone sets 24 V. A filtered PWM from ESP32 #1 joins the feedback node through 7.5 kΩ + 4.7 µF + 7.5 kΩ; 0 V gives 28.06 V and about 18 % duty gives 26 V. A floating control line, an ESP32 reset or an unplugged cable falls back to 24 V.

**Overvoltage cutoff.** A `BZX84B12` Zener run at about 0.6 mA through a 5.36 kΩ / 4.70 kΩ divider turns on the NPN `Q10`, which pulls the shared boost `UVLO` pin low through the Schottky `D12` (`BAS70`). The trip point is 29.75 V nominal (28.7–30.4 V over tolerances), above the 28 V maximum setting and below the `TAS5830` mute threshold. The PNP `Q12` with `Q10` forms a latch, so the boost stays off until power is cycled; jumper `JP2` disables the latch. A 10 kΩ pull-up keeps `Q10`'s collector near 12 V when nothing is wrong, which holds `Q12` off. An earlier version wired the collector straight to `UVLO` through 220 Ω, which would have latched the boost off at every power-up; the netlist review caught it.

**Boost hold-offs.** `Q4` holds `UVLO` low until ESP32 #1 raises `BOOST_EN`, and `D5` holds it low until the `LM5069` reports power good, so the boost never starts into a rail that is still ramping.

**5 V supply.** `LM2576HV-ADJ` (63 V absolute maximum, above the TVS clamp) with a 1.00 kΩ / 3.32 kΩ divider for 5.31 V, a 150 µH inductor, a 1000 µF 25 V output capacitor and an `SB560` catch diode. Its `ON/OFF` pin is pulled up to `12V_PROT` (off) and pulled low through `D6` when `ENABLE` is low (on) `[S, TI SNVS107]`.

**Always-on 3.3 V (not fitted).** A `TPS7A1601` footprint stays on the board, but nothing on the Faceplate board uses its output, so it is left unpopulated.

## Connectors

| Ref | Part | Pins |
|---|---|---|
| `J1` | Amass `XT60PW-M` | battery + / − |
| `J2` | Molex Mini-Fit Jr. 5566-04A (2 × 2) | 1, 2 `VAMP`; 3, 4 ground |
| `J3` | Molex Micro-Fit 3.0 43045-0812 (2 × 4), to Main board 1 | 1 `5V_DIG`, 2 GND, 3 `12V_AUX_MB1`, 4 GND, 5 `VSET_PWM`, 6 `BOOST_EN`, 7 `PGOOD`, 8 `REMOTE_EN` |
| `J4` | Molex Micro-Fit 3.0 43045-0812 (2 × 4), to the Faceplate board | 1 `5V_DIG`, 2 GND, 3 `12V_AUX_FP`, 4 GND, 5 `V12_AON`, 6 `3V3_AON` (unused), 7 `ENABLE`, 8 spare |
| `J5` | 2-pin 5.08 mm pluggable terminal | `AMP_REMOTE`, ground |

`ENABLE` is open drain and idles near battery voltage (up to the 53 V clamp); it is pulled low by the Faceplate board to switch the system on.

## Start-up sequence

1. XT60 plugged in: the TVS diodes clamp, `Q1`'s body diode conducts and `V12_AON` goes live. The limiter is off and the board draws about 0.6 mA, almost all of it the `LM5069`'s own disabled current `[S, LM5069 section 7.5]`.
2. The Faceplate board pulls `ENABLE` low: `Q3` powers the limiter's divider, `12V_PROT` ramps in about 29 ms, and `D6` turns the 5 V buck on.
3. The `LM74700-Q1` wakes from `12V_PROT` and enhances `Q1` within about 9 ms.
4. The `LM5069` reports power good, which releases the boost hold-off.
5. ESP32 #1 boots, sets `VSET_PWM` and raises `BOOST_EN`; both phases soft-start to the set rail in about 65 ms.
6. Shutdown runs in reverse: ESP32 #1 drops `BOOST_EN` and `REMOTE_EN`, then the Faceplate board releases `ENABLE`.

## Layout rules

- **Zones in power-flow order:** input and protection at the left edge (XT60 with two cable-tie slots behind it), hot-swap, distribution, the boost in the centre with the two phases mirrored about a centre line and `U3`/`U4` back to back, the output capacitors, `F1` and `J2` at the right edge facing Main board 1. The 5 V buck sits at the board edge in the fan's air path.
- **High-current copper:** the 16 A input path uses a top pour at least 10 mm wide duplicated on an inner layer and stitched with 0.4 mm vias; at least 5 mm per boost phase and for `VAMP` to `J2`.
- **Grounding:** the star point is the XT60 negative pin. Each `LM5122` gets an analog ground island (RT, slope, feedback, soft-start, compensation, UVLO and OVP divider bottoms) joined to power ground at one point at its `PGND` pin. Exposed pads get a 3 × 3 grid of 0.3 mm vias plus one 1.2 mm hole for soldering from the back by hand.
- **Kelvin sensing:** route the `RS1` sense traces from the inner pad edges as a pair to the `LM5069`, and the boost sense lines through their 100 Ω / 100 pF filters as pairs.
- **Clearance:** nets that can reach the 53 V clamp (`VBAT`, `V_RP`, `ENABLE`, `V12_AON`, the input TVS pads, the `LM74700` and the `LM5069` input pins) keep at least 0.6 mm to other nets on outer layers, a conservative reading of IPC-2221 B2 for 31–100 V; other nets use 0.25 mm on 2 oz copper. Switch nodes keep 0.3 mm with a ground guard.
- **Control lines:** `ENABLE`, `VSET_PWM` and `BOOST_EN` stay at least 10 mm from the switch nodes, over solid ground; the PWM filter sits at the `LM5122` feedback pin, not at the connector.
- **Thermal:** at least 6 cm² of 2 oz copper on each D2PAK drain tab and 3 cm² on each DPAK, keep the electrolytics at least 10 mm from the buck and the inductors, and keep the `SM8S` footprint under the board clear of the standoffs.
- **Hand assembly:** all passives 0805 or larger; the only fine-pitch parts are the `LM5069` (0.5 mm) and the two `LM5122` (0.65 mm). Solder those first, then the small parts, the power parts and the through-hole parts last.

## Bench bring-up

Use a current-limited bench supply and work up one stage at a time:

1. Input stage only: check the parked current.
2. Add the limiter: pull `ENABLE` low with a jumper, watch the inrush ramp on a scope and check power good.
3. Add the 5 V buck: check 5.31 V and the `ON/OFF` behaviour.
4. Fit both boost phases (they share `COMP`, so they go in together). Start at 9 V with a 1 A limit and the PWM line floating; expect 24.0 V, then run load steps and check both phases switch at 250 kHz, 180° apart.
5. Check the overvoltage trip and the latch with a lab supply on `VAMP` before Main board 1 is ever connected.

## Rough cost

About 70 USD in parts for one board (ICs about 32, MOSFETs and small semiconductors 12, magnetics 5, passives 10, electrolytics 5, connectors, fuses and heatsink 7) plus 15–30 USD for five bare four-layer boards `[U, distributor prices on 2026-12-01]`. The `LM5069` is out of stock at LCSC and comes from DigiKey or Mouser; the `HTC LM2576HVT-ADJ` at LCSC is acceptable. From AliExpress only the XT60, the 5.08 mm terminal and the standoffs; everything else stays with the distributors ([Where to buy](prototype-pcbs.md#where-to-buy)).

## Netlist

[`pcb/netlists/main-board-2.net`](../../pcb/netlists/main-board-2.net) (163 parts, 86 nets), generated by [`pcb/tools/gen_mb2.sh`](../../pcb/tools/gen_mb2.sh). See [Prototype PCBs](prototype-pcbs.md#netlists-and-tools) for how the files are built and checked.
