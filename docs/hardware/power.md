# Power

[Index](../INDEX.md) · See also: [Radio variants and amp](../car/radio-variants-and-amp.md) (D1, fuses) · [Quadlock pinout](../car/quadlock-pinout.md) · [CAN bus](../car/can-bus.md#sleep-and-wake) · [Baseboard](baseboard-pcb.md) · [Safety](../safety.md#power) · [Pin plan](../firmware/pin-plan.md)

> **Safety:** fuse every tap at its source; never put 12 V on the ESP32 or the breadboard; set a buck's output before connecting loads; LM2596-class bucks are not load-dump safe; never use a main-input TVS with breakdown below 35 V. Full rules: [Safety](../safety.md#power).

## During probing

No 12 V DC-DC conversion is used during passive probing: the ESP32 is powered over USB from a laptop running on battery, with ESP32 `GND` tied to vehicle chassis ground.

## What the car provides at the radio plug

| Item | Value | Label / source |
|---|---|---|
| Permanent feed | **`A15`, `1.5 mm²`** (`plain grey` wire on this car `[M, 2026-11-25]`, listed as `BN/RD` in community tables), from **BCM fuse `F21` 15 A** (`"AUDIO 30 FEED"`, BCM `C1BP02-C` pin 65) via splice `SP558`. **Shared with the BT/S&C module** (`C2MM01` pin 18) | `[S, W` [BCM fuses FL](https://mk4-wiki.denkdose.de/artikel/bcm/sicherungen_fl)`, ` [BCM C3 FL](https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl)`, ` [S&C pinout](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)`]` |
| Current budget on `A15` | Community guideline `≤ 5 A/mm²` continuous → `1.5 mm² ≈ 7.5 A` continuous; the 15 A fuse is shared with the BT module. External high-power trunk subwoofer amplifiers must run from a dedicated fused battery feed rather than `A15`. The Main board amplifier stage exceeds this budget when loud (about `10 A` at `12 V` for `100 W` of audio output `[I]`), so the whole system runs from its own fused battery feed on an `XT60` and `A15` is not used for power (decided `2026-12-01`, see [Battery feed](#battery-feed-connector-wire-and-fuse)) | `[S, W` [Leitungsquerschnitte](https://mk4-wiki.denkdose.de/artikel/leitungsquerschnitte/start)`]`; `[I]` |
| Grounds | `A12` load ground and `A11` signal ground (both `BK/BU`, confirmed `2026-11-25 [M]`), bridged with `A13` inside the radio; harness ground returns to **`G2D114 "IP bracket radio ground"`** via `SP197`. `C6` = audio/AUX shield ground | `[S, W` [S&C pinout](https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm)`, ` [quadlock](https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock)`]` |
| Ignition wire at the plug | **None** (`A16` unpopulated on the Mondeo Mk4) | `[S, W]` |
| Illumination wire at the plug | **None** (`A14` unpopulated) | `[S, W]` |
| Switched output from the radio | **`B2 SW A+`**: `+12 V` while the radio is on, max `400 mA` (limited at `1.2 A`); powers the rear window antenna amplifier. **Faceplate board reproduces this output** ([Quadlock pinout](../car/quadlock-pinout.md#block-b-12-pins--xy-black)) | `[S]`; `[I]` |
| Is `A15` battery-saver switched? | **Open.** `"AUDIO 30 FEED"` indicates permanent `Kl.30` `[I]`, though the wiki's DAB page wonders whether a BCM relay sits upstream `[S, W` [DAB funktion](https://mk4-wiki.denkdose.de/artikel/dab/funktion)`]`. Verify whether `A15` still reads 12 V several hours after the car sleeps ([Open questions and source conflicts](../open-questions.md)) | `[U]` |

## Prototype and final power tree

**Power comes straight from the battery (decided `2026-12-01`).** The whole system is fed through an `XT60` from the battery, not through Quadlock `A15`. The boards use common, standard connectors (an `XT60` for power, ordinary amplifier-style speaker connectors, a separate connector for the car signals), and a plug-in adapter harness turns the car's Quadlock into those: CAN, `SWC`, `A13`, `B2` and any ignition tap go to the Faceplate board, the speaker pairs `A1–A8` go to the amplifier outputs, and power arrives separately on the `XT60`. `A15` is not used for power.

```
 Battery + --> 20 A fuse near the battery --> 2.5 mm² wire --> XT60 on Main board 2 (SMBJ33CA TVS at the connector)
   --> reverse-polarity protection (LM74700-Q1 + N-MOSFET) --> second load-dump TVS
   --> LM5069-1 hot-swap inrush limiter (UVLO/OVP)
   --> TVS across the rail after the LM5069 (SMBJ33A; SM8S33A if the alternator may be unclamped)
   --> 12V_PROT (feeds every branch below; only the boost goes through the 1 µH LC filter to 12V_BIN)
         |-- 1 µH LC --> 12V_BIN --> two-phase LM5122 boost --> 24–28 V amplifier rail --> 15 A fuse --> TAS5830s on Main board 1
         |-- LM2576HV-ADJ set to 5.3 V (ON/OFF: pull-up = off, ENABLE pulled low = on) --> 5V_DIG --Schottky--> ESP32 dev-board 5V pins
         |       '-- small 3.3 V regulator on Main board 1 --> PCM5122 and TAS5830 DVDD
         |-- (before the limiter) 1 kΩ --> V12_AON --> TCAN1043H-Q1 wake logic on the Faceplate board
         |-- 2 A PTC --> 12 V aux to the Faceplate board: TPS1H100-Q1 backlight switch (1.5 A) and TPS1H000-Q1 B2 SW A+ antenna feed (0.3 A)
         |-- 0.3 A PTC --> 12 V aux to Main board 1 --> P-MOSFET switch --> cooling fan
         '-- high-side load switch --> AMP REMOTE (switched 12 V for the sub amp)
 Battery − --> XT60 ground; A11/A12/A13 --> ground through the adapter harness (A13 tied to ground like stock)
 Sub amp: own battery feed and fuse, own ground (not via the boards)
```

## Amplifier boost rail (`2026-12-01`)

The `LM5122` boost on Main board 2 feeds the `TAS5830` amplifiers (plain Class D, no Class-H tracking). The rail voltage is **adjustable from software between `24 V` and `28 V`**, starting at **`26 V`**, which is TI's rated point for `65 W` into `4 Ω`. That way the best rail can be found on the bench without a new board.

- **How it is adjusted `[I]`:** an ESP32 PWM output, RC-filtered to a DC level, feeds a resistor into the `LM5122` feedback (`FB`) node and shifts the voltage it regulates to. The resistor values set the range, so no PWM setting can push the rail above `28 V`, whatever the firmware does; the top of the range is fixed in hardware, and high duty cycles only lower the rail (down to about `17 V`). If the ESP32 resets, the pin floats or the cable is unplugged, the circuit falls back to the `24 V` set by the divider alone. Use fixed resistors, not a trimmer, because a lifted wiper acts like an open feedback resistor and makes the boost run away.
- **Independent hardware cutoff:** the `LM5122` has no dedicated overvoltage pin. TI shows a Zener from the output pulling the `UVLO` pin to shut the controller down above the Zener voltage (datasheet section 8.1.5, Figure 36; `UVLO` threshold `1.2 V`, standby threshold `0.4 V`) `[S]`. It trips at `29.75 V` nominal (`28.7–30.4 V` over tolerances), with a latch, see [Prototype board values](#prototype-board-values-2026-12-01). It does not depend on the feedback divider, so it still works if a feedback resistor cracks. When a boost stops switching, its output falls back to about the battery voltage, so this cutoff fails safe `[I]`.
- **Amplifier self-protection:** the `TAS5830` mutes (Hi-Z outputs, fault pin low) above `30.5 V` typical and recovers by itself; its absolute maximum is `35 V` `[S]` ([Audio and DSP](audio-dsp.md)). The rail limits therefore stack up as `28 V` maximum setting, `29.75 V` nominal Zener cutoff (`28.7–30.4 V`), `30.5 V` amplifier mute and `35 V` damage limit.
- **Known trade-off at `28 V` `[I]`:** about `75 W` into `4 Ω` instead of `65 W`, only about `+0.6 dB`, but ripple and the load-release spike after a hard bass note could reach the `TAS5830` mute threshold and cause short dropouts. A bench test with the fault pin monitored decides whether `28 V` is usable.
- **Bulk capacitors (decided `2026-12-01`): `2200 µF 50 V` low-ESR parts from the start**, for headroom at any rail setting (`56 %` of rating at `28 V`, `52 %` at `26 V`) and longer life in the warm case. Candidates on LCSC, all `18 × 35.5 mm` `[S]`: SamYoung `NXA50V2200M18*35.5` (`17 mΩ` ESR at `100 kHz`, [datasheet](https://lcsc.com/datasheet/lcsc_datasheet_2304140030_SamYoung-Electronics-NXA50V2200M18-35-5-LO_C165650.pdf)), Lelon `RXW222M1HBK-1836` (`23 mΩ`, [datasheet](https://datasheet.lcsc.com/lcsc/2304140030_Lelon-RXW222M1HBK-1836_C134652.pdf)) and NCC `EKMG500ELL222MLP1S` (about `$0.88` each, `$0.73` at 10+, [datasheet](https://lcsc.com/datasheet/lcsc_datasheet_2105231232_NCC-Nippon-Chemi-Con-EKMG500ELL222MLP1S_C1582101.pdf)). They cost about the same as the `35 V` parts (about `$0.71–0.74`), so the difference for four capacitors is under `$1`. Footprint: `18 mm` outline and about `36 mm` of height kept clear; confirm the lead pitch in the chosen part's datasheet. The capacitors sit on Main board 1 at the ends of the amplifier row, one per chip (they are too tall for the space under the heatsink), and get a dab of silicone at the base against vibration.

### Feedback circuit for the adjustable rail

The `LM5122` regulates its `FB` pin to `1.2 V` (`1.188–1.212 V`), with only `5 nA` of input current `[S]`. **Trap:** if `FB` is above `2.7 V` at power-on, the chip latches into slave mode, which is meant for paralleled converters `[S]`, so the adjustment circuit must never push `FB` that high.

Starting values `[I]`, calculated from TI's divider:

- The divider alone sets **`24 V`**: `RFB2` (top) `50.7 kΩ` (TI uses `49.9 kΩ + 825 Ω`), `RFB1` (bottom) `2.67 kΩ`.
- The ESP32 PWM output is RC-filtered and joins the `FB` node through **`15 kΩ` total**, including the filter resistor. The rail then follows `V_rail ≈ 24 V + 3.38 × (1.2 V − V_pwm)`:
  - `0 V` filtered gives **`28 V`**, the highest possible setting, fixed by the `15 kΩ`.
  - About `0.61 V` (about `18 %` PWM) gives **`26 V`**.
  - `3.3 V` gives about `17 V`.
  - A pin driven low, `0 %` duty or a control wire shorted to ground gives the `28 V` maximum, which still stays below the Zener cutoff and the `TAS5830` mute. Only a floating pin, an ESP32 reset or an unplugged cable injects no current and leaves **`24 V`**.
- `FB` stays far from `2.7 V` in all cases. With the reference `1 %` high, the maximum is about `28.3 V`, still below the Zener cutoff at `28.7 V` minimum. Use `1 %` or better resistors in the divider and injection path.

### Boost stage starting design

TI's worked example in the `LM5122` datasheet (section 8.2) is a **`24 V`, `4.5 A`, `108 W`** boost from `9–20 V`, which matches this rail closely, so it is the starting design `[S]`:

| Item | TI example value |
|---|---|
| Switching frequency | `250 kHz` (`RT` = `36.5 kΩ`) |
| Input inductor | `10 µH`, saturation rating above the `13.5 A` peak |
| Current-sense resistor | `4 mΩ` (about `1.4 W` loss) |
| Slope resistor | `100 kΩ` |
| UVLO divider | `49.9 kΩ / 8.06 kΩ`, start at `8.7 V`, `0.5 V` hysteresis |
| Output capacitors | `3 × 330 µF` aluminium plus `4 × 10 µF` ceramic close to the switches |
| Small parts | `0.1 µF` bootstrap, `4.7 µF` VCC, `0.1 µF` soft-start |

At `26 V` the output current is slightly lower for the same power, so the values carry over with small changes `[I]`. Two points from the datasheet:

- **Inrush:** a boost has a direct path from input to output, so "unlimited inrush current can flow" when the input rises quickly, which can damage the inductor, sense resistor or high-side MOSFET `[S]`. Plugging in the `XT60` is exactly that case, so the input needs inrush limiting (a hot-swap or soft-start stage).
- **Two-phase option:** two `LM5122` in master and slave mode (slave `FB` tied to `VCC`) run `180°` apart, halving the current in each phase (about `7 A` peak per inductor instead of `13.5 A`) and cutting capacitor ripple `[S]`. It costs a second controller and power stage.

**Decision (`2026-12-01`): two-phase boost.** Two `LM5122` run interleaved (master and slave). Reasons: each phase carries about half the current (about `7 A` peak in normal running; the first build still uses `23 A` saturation parts because the current limit can reach `12.5 A`, see the inductor entry below), copper losses in the power path roughly halve, and the phases cancel part of each other's ripple, which means less noise on the car's `12 V` line and an effective ripple frequency of about `500 kHz` that is easier to filter `[S]`/`[I]`. For a single phase, the `10 µH` inductors found on LCSC topped out at `15–17.5 A` saturation, below the roughly `19 A` wanted with current-limit margin, which was the deciding weakness. Cost of the second phase: about `$5–10` and a larger layout `[U]`.

**Power stage parts (`2026-12-01`):**

- **Inductors (× 2): first build uses the PROD Tech `PSPMAA1770-220M-CGP`** (LCSC `C49308184`, `22 µH`, `23 A` saturation, `12 A` rated, `25 mΩ`, `17.5 × 17 mm`) `[S, distributor data]`, because the boost current limit can reach `12.5 A` at its maximum, above the TAI-TECH part's `10 A` saturation (changed `2026-12-01` during the netlist design). The originally chosen **TAI-TECH `TMPA1265SP-220MN-D`** stays the alternative ([JLCPCB C357119](https://jlcpcb.com/partdetail/C357119)): `22 µH`, `10 A` saturation, `31 mΩ`, `13.5 × 12.6 mm` shielded `[S]`. Sizing check `[I]`: TI's `25 %` ripple rule at `26 V` and about `108 W` asks for about `23 µH` per phase; the worst case at the `8.7 V` start-up voltage is about `6.7 A` peak per phase, or about `9.4 A` with TI's `40 %` current-limit margin, just under the `10 A` rating. Copper loss is about `0.6 W` per inductor at full load. Few `22 µH` parts on LCSC reach this current, so a second source is still worth finding.
- **MOSFETs (× 4):** **Infineon `IPD048N06L3 G`** ([LCSC C536716](https://www.lcsc.com/product-detail/C536716.html), [datasheet](https://www.pololu.com:444/file/0J388/IPD048N06L3_Rev2.0.pdf)): `60 V`, `TO-252`, `3.7 mΩ`, `37 nC` gate charge, reverse-recovery charge `60 nC` (at `30 V`, `80 A`) `[S]`, so about `0.4 W` of recovery loss per high-side switch at `26 V` and `250 kHz` `[I]`. Second source: Diodes `DMTH6005LK3Q` (`4.5 mΩ`, `47 nC`, [JLCPCB C211367](https://jlcpcb.com/partdetail/C211367)).

### Battery feed: connector, wire and fuse

- **Connector:** Amass's own 2025 specification for the `XT60W-M` cable version gives `35 A` with `12 AWG` wire at no more than `85 K` temperature rise, `80 V DC` ([Amass](https://www.china-amass.net/uploads/33.XT60W-M-SPEC-2025V0.pdf)) `[S]`; distributors list the `XT60PW-M` PCB socket at `30 A`. Design value: **`30 A`**, about `2.5×` the load. Amass warns not to plug or unplug the connector under load `[S]`, so the system is switched off before the plug is pulled; the inrush limiter covers plugging in, not pulling out.
- **Wire and fuse `[I]`:** the feed carries up to about `12 A` (`108 W` from a weak `9 V` battery, plus logic), so it uses **`2.5 mm²` (about `13 AWG`) wire** and a **`20 A` fuse close to the battery**. The fuse protects the wire, so it is rated below the wire's capacity.

### Inrush limiter (`2026-12-01`)

Decided: an on-board **TI `LM5069` hot-swap controller** after the `LM74700-Q1` reverse-polarity stage, instead of anti-spark connectors, so it also covers battery reconnects at the terminal and fast plug-ins. Datasheet facts `[S]`: `9–80 V` operating range, one external N-channel MOSFET, programmable power limiting that keeps the MOSFET safe while the capacitors charge, a circuit breaker for severe overcurrent, `UVLO` and `OVP` pins, and a `10-pin VSSOP` package (leads only, `0.5 mm` pitch). It comes as the `LM5069-1`, which latches off after a fault, and the `LM5069-2`, which restarts automatically; **the `LM5069-1` is used**, so a fault stays visible and nothing keeps restarting into a short. Its `OVP` pin can also disconnect the boards if a load dump gets past the TVS `[I]`. Rough cost about `$4–7` including the MOSFET and sense resistor `[U]`. Source: [LM5069 datasheet](https://www.ti.com/lit/ds/symlink/lm5069.pdf).

### 5 V logic supply

The `5 V` rail comes from an **`LM2576HV-ADJ`** (the adjustable version, decided `2026-12-01`), set to about `5.3 V` with its feedback divider so the dev boards still see about `4.9 V` after the Schottky that blocks USB back-feed. The fixed `LM2576HV-5.0` would leave only about `4.6 V`, the bare minimum for the dev boards' `AMS1117` regulator ([ESP32](esp32.md#flashing)) `[I]`. It takes input up to `60 V` (HV version), `3 A` output, `52 kHz`, in a **`TO-220` through-hole** package (also `TO-263`) `[S]`. It has the same voltage rating as the `TPS54360` and is trivial to hand-solder. Trade-offs `[I]`: the low switching frequency needs a larger inductor, and efficiency is about `75–80 %`, so about `1 W` of heat at the roughly `1 A` logic load against about `0.5 W` for the `TPS54360`. TI's newer suggested replacements (such as the `LMR51430`) stop at `36 V`, too low for load dump. This part is used on both the prototype and the product board; the `TPS54360` is no longer planned.

**Parked shutdown (`2026-12-01`):** while the car is parked the `5 V` rail is switched off through the `LM2576HV` `ON/OFF` pin, which drops the converter to its `50 µA` shutdown current `[S]`. Because the ESP32s run from this rail, they cannot switch it back on themselves, so the pin is driven by a **hardware wake signal** (ignition sense from the `C21` tap, or a CAN-activity detector) **OR'd with a hold signal from the ESP32**. The hold signal lets the system stay on after the ignition goes off, to finish a call or fade out cleanly, and then release the rail. The amplifier stage (`LM5122` boost and `TAS5830`s) is switched fully off by the ESP32 before that.

Wake hardware split (`2026-12-01`): Main board 2 only exposes an `ENABLE` input on its link connector. Pulling it low switches on both the `LM5069` inrush limiter (through a PNP that powers its undervoltage divider) and the `LM2576HV` (through its `ON/OFF` pin). The always-on wake circuit sits on the Faceplate board: CAN activity wakes the `TCAN1043H-Q1`, whose `INH` output pulls `ENABLE` low through a `2N7002`, and ESP32 #2 holds it low on `GPIO 15` while it shuts down. Ignition wake through the transceiver's `WAKE` pin (`C21` tap) is an optional fitted resistor, so the power board never has to change for it ([Faceplate board](faceplate-board.md)).

Two details the wake circuit has to respect `[S, TI LM2576 datasheet SNVS107]` / `[I]`:

- **The `ON/OFF` pin is active-high shutdown:** high turns the converter off, low turns it on, and holding it high at `5 V` draws `12–30 µA`. The pin may go up to the input voltage. So the parked state is held by a pull-up to the protected `12 V` on Main board 2, and the `ENABLE` line from the Faceplate board pulls the pin low (open-drain, so the wake sources and the ESP32 hold can share it as a wired OR). If the link cable is unplugged, the rail stays off.
- **The wake circuit needs its own always-on supply.** With the `5 V` rail off, nothing on the Faceplate board is powered, so the wake circuit is the `TCAN1043H-Q1` itself: its `VSUP` runs from the battery through `1 kΩ` (`V12_AON`, taken before the inrush limiter) and its `INH` output switches the system on (decided `2026-12-01`, see [Faceplate board](faceplate-board.md)). No separate always-on regulator is fitted. Its current counts towards the parked target of under `1 mA`. The system is always switched on from the Faceplate board; ESP32 #1 only enables the boost and the sub-amp remote once it is running.

For scale `[U]`, a whole parked car typically draws about `20–50 mA` and a stock radio in standby about `1–5 mA`. The target for the whole parked system, including the always-on wake circuit, is **under `1 mA`**, to be confirmed by the parasitic-drain test once the car's own baseline is measured.

Sources: [LM5122 datasheet](https://www.ti.com/lit/ds/symlink/lm5122.pdf) (sections 6.5, 7.3, 8.1.3, 8.1.5, 8.2), [LM2576 datasheet](https://www.ti.com/lit/ds/symlink/lm2576.pdf), [TAS5830 datasheet](https://www.ti.com/lit/ds/symlink/tas5830.pdf).

### Prototype board values (`2026-12-01`)

The prototype schematic for Main board 2 settles the values below. They are calculated from the datasheet equations `[I]` using the cited part data `[S]`, and still need the bench tests listed at the end.

**Input protection.** A bidirectional **`SMBJ33CA`** TVS sits directly at the `XT60`, a second load-dump TVS sits between the `LM74700-Q1` and the `LM5069`, and the existing one stays after the `LM5069`. The reason is that the `LM5069` opens its MOSFET when it sees overvoltage, so a TVS placed only behind it cannot clamp the upstream side `[S, LM74700-Q1 datasheet section 10.1.1.3; LM5069 pin descriptions]`. The reverse-polarity stage stays the `LM74700-Q1` for this build; the `LM74800-Q1` with back-to-back MOSFETs (about `3 µA` shutdown current and a real load disconnect) is noted for the next iteration.

**Hot-swap limiter (`LM5069-1`).** Undervoltage lockout at `8.96 V` rising / `7.96 V` falling, overvoltage lockout at `27.3 V` rising / `26.0 V` falling, a `3 mΩ` sense resistor, a `50 W` MOSFET power limit (`RPWR = 15.4 kΩ`) and a `1.5 µF` fault timer. The hot-swap and reverse-blocking MOSFETs are **`CSD19536KTT`** `[S, LM5069 datasheet equations 1–24]`. The `LM5069` draws `480–650 µA` even when disabled, plus about `60 µA` leaking from SENSE to OUT, so the whole parked system lands around `0.6–0.8 mA`, close to the `1 mA` target `[S, LM5069 section 7.5]`.

**Two-phase boost.** TI's own two-phase board, the **LM5122EVM-2PH** (`9–20 V` in, `28 V` out, `7 A`, `250 kHz` per phase, `RT 36.5 kΩ`), is a closer reference than the single-phase datasheet example `[S, TI user guide SNVU205]`. Prototype values: `RT 36.5 kΩ`, `7 mΩ` sense resistors, `100 kΩ` slope resistor, UVLO divider `24.9 kΩ / 3.92 kΩ`, `1 µF` soft-start, compensation `24.9 kΩ` with `68 nF` and `560 pF`. **The compensation resistor is a through-hole part in a turned-pin socket**, so loop stability can be tuned on the bench by swapping one resistor (decided `2026-12-01`).

**Overvoltage cutoff.** The Zener cutoff from TI's Figure 36 uses a **`BZX84B12`** run at `0.6 mA` through a `5.36 kΩ / 4.70 kΩ` divider into an NPN that pulls the shared `UVLO` pin low through a `BAS70` Schottky, with a `10 kΩ` pull-up on the NPN collector so the latch stays off in normal running, plus a PNP latch so the boost stays off until power is cycled. The trip point is `29.75 V` nominal (`28.7–30.4 V` over tolerances), above the `28 V` maximum setting and below the `TAS5830` mute `[S, onsemi BZX84 datasheet]`, `[I]`.

**5 V supply.** `LM2576HV-ADJ` feedback `1.00 kΩ / 3.32 kΩ` for `5.31 V`, a `150 µH` inductor, a `1000 µF 25 V` output capacitor and an `SB560` catch diode; the back-feed Schottky for each dev board sits on the receiving board `[S, LM2576 datasheet]`.

**Wake and switched outputs.** The wake source is the **`TCAN1043H-Q1`** (`60 V` supply rating): its `INH` output drives a `2N7002` that pulls `ENABLE` low. Ignition wake through its `WAKE` pin needs at least `VSUP − 1.9 V`, so it uses a `22 kΩ` series resistor with a `470 kΩ` bias `[S, TCAN1043 section 6.7]`. The `B2` antenna-amplifier output is a **`TPS1H000-Q1`** current-limited to `0.30 A` (`RCL = 1.60 kΩ`), set to retry automatically after a short circuit, with its DELAY pin pulled up to `3.3 V` because the pin is rated for at most `7 V` `[S, TPS1H000-Q1 datasheet sections 6.1 and 6.3.2]`. The faceplate backlight (`J1-5`) gets a **`TPS1H100-Q1`** limited to `1.5 A` (`RCL = 1.62 kΩ`), deliberately oversized on both the prototype and the product board `[S, TI SLVSCM2D]`. The `12 V` feed to the Faceplate board is protected by a `2 A` resettable fuse (`MF-R200`). The cooling fan's `12 V` is switched fully off by an `SI2309CDS` `−60 V` P-MOSFET from ESP32 #1 `GPIO 5` `[S, Vishay SI2309CDS datasheet]`. The four amplifier fault outputs join through `BAT54A` diodes.

Still to confirm on the bench: inrush at plug-in, boost loop stability, the overvoltage trip point, the parked current and the `5 V` rail under load.

## Automotive 12 V stress levels (design targets)

| Event | Value | Label / source |
|---|---|---|
| Normal operating range (ISO 16750-2 code A…D) | min 6 / 8 / 9 / 10.5 V, max 16 V | [S] ISO 16750-2:2012 Table 1 ([iTeh preview](https://cdn.standards.iteh.ai/samples/61280/676c660306554d6eb0c0777499830e62/ISO-16750-2-2012.pdf)) |
| Regulator failure | 18 V for 60 min | [S] ISO 16750-2 §4.3.1.1 |
| Jump start | 24 V for 60 s | [S] ISO 16750-2 §4.3.1.2 |
| Load dump, unclamped alternator (Test A) | up to ~100 V; Ri 0.5-4 Ω | [S] [ADI article](https://www.analog.com/en/resources/technical-articles/low-quiescent-current-surge-stopper-robust-automotive-supply-protection.html) |
| Load dump, centrally clamped (Test B) | 35 V per ISO 16750-2 (OEMs may deviate) | [S] same ADI article |
| Whether this Mondeo's alternator is internally clamped | unknown | [U] |
| Reverse battery, cold-crank / starting profile values | not in the free preview | [U] |

**Key rule [S, ADI]:** a TVS whose breakdown is **below** the 35 V alternator clamp absorbs the whole load-dump energy (Ri sits before the alternator's own clamp). Choose a TVS with VBR(min) ≥ 35 V, and a converter that survives the TVS clamp voltage.

## Component rules

| Topic | Rule | Label |
|---|---|---|
| TVS | **SMBJ33A** (Vishay): VRWM 33 V, VBR 36.7-40.6 V, **VC 53.3 V at IPP 11.3 A**, 600 W (10/1000 µs). Does not conduct at 24 V jump start; VBR ≥ 35 V clamp level | [S] [Vishay SMBJ](https://www.vishay.com/docs/88392/smbj.pdf) |
| TVS if the alternator may be unclamped | **SM8S33A** (Vishay): same VBR/VC class (VC 53.3 V at 124 A), 6600 W 10/1000 µs, rated for ISO 7637-2 / load dump. Vishay marks SM8S…A "not for new designs" → SM8S33AHM3 | [S] [Vishay SM8S](https://www.vishay.com/docs/88387/sm8s.pdf) |
| Do **not** use | SMBJ24A/26A/28A as the main input TVS: VBR min 26.7/28.9/31.1 V < 35 V → would take the clamped load-dump energy. **Never pick a TVS "so its clamp sits below a 40 V buck's max"** | [S] values + [I] conclusion |
| Buck (permanent) | **LM2576HV-ADJ** (chosen `2026-12-01`, replacing the TPS54360): `60 V` recommended input, **`63 V` absolute maximum**, `3 A`, quiescent current `5–10 mA` while running and `50 µA` in standby, active-high `ON/OFF` pin. The `SMBJ33A` clamp of `53.3 V` stays below both limits ✔. The TPS54360 (`65 V` absolute maximum, `146 µA` quiescent) had about `2 V` more margin but a bottom thermal pad | [S] [TI LM2576](https://www.ti.com/lit/ds/symlink/lm2576.pdf), [TI TPS54360](https://www.ti.com/lit/ds/symlink/tps54360.pdf) |
| Bucks that are **not** OK on the car input | LM2596 (TI): 40 V operating, 45 V abs max, no HV variant in the TI datasheet [S] [TI LM2596](https://www.ti.com/lit/ds/symlink/lm2596.pdf) (third-party "LM2596HV" modules exist, rating not verified [U]); **LM2678: 8-40 V operating, 45 V abs max: not a 60 V part** [S] [TI LM2678](https://www.ti.com/lit/ds/symlink/lm2678.pdf); XL4015: 8-36 V [S]; DPS3005: 6-40 V [S, secondary: listing] | [S] |
| Reverse polarity | LM74700-Q1 ideal-diode controller + N-MOSFET: 3.2-65 V input, ~20 mV forward drop, AEC-Q100. Alternative: series Schottky (simpler, ~0.4-0.5 V loss) [I] | [S] [TI LM74700-Q1](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf) |
| Fuse | `20 A` fuse close to the battery on the `2.5 mm²` `XT60` feed ([Battery feed](#battery-feed-connector-wire-and-fuse)); the fuse protects the wire, so the wire must be rated above it [I]. Each output of Main board 2 gets its own fuse or eFuse ([Baseboard](baseboard-pcb.md#prototype-three-boards-2026-12-01)) | [I] |
| ESP32 feed | Buck → Schottky → dev-board 5V pin, so USB can't back-feed the buck; never two 3.3 V sources. The `LM2576HV-ADJ` is set to about `5.3 V` so the board LDO (AMS1117 class, ≤ 1.3 V dropout at 0.8 A [S]) still regulates after the Schottky drop [I]. ESP32 needs ≥ 0.5 A capability [S] | [S]/[I] |
| Ignition divider (only if a wire tap is used) | **68k/10k** (or 100k/15k), not 47k/10k. 47k/10k gives 2.53 V at 14.4 V, already above the ESP32 ADC accurate range (150-2450 mV at 12 dB) [S]. 68k/10k (×0.128): 1.85 V at 14.4 V, 2.05 V at 16 V, 2.31 V at 18 V, 3.08 V at 24 V (jump start: needs the clamp). Add a **Schottky clamp to 3V3** at the ADC side plus **100 nF to GND**; use ADC1 only (ADC2 fails while Wi-Fi is running) [S]. Clamp part (e.g. BAT54S) not datasheet-checked [U] | [I] arithmetic, [S] ADC limits |
| Pin injection | The ESP32 datasheet gives no allowed injection current into a GPIO protection diode [U]. Rely on the external clamp, not the pin | [U] |
| B2 output | High-side switch from the `12 V` aux feed, current-limited well under 400 mA (the stock rating): `TPS1H000-Q1` limited to `0.30 A`, chosen `2026-12-01` ([Faceplate board](faceplate-board.md)) | [S]/[I] |
| Audio rail | The `PCM5122` and the `TAS5830` logic (`DVDD`) run from a small `3.3 V` regulator on Main board 1 with LC filtering; star ground, no ESP32 or amplifier return current through audio ground | [I] |
| Buck setup | Set output with a multimeter before connecting loads | |
| Cranking dip | The LM2576HV needs VIN > ~VOUT + dropout; the ESP32 will brown out when VIN falls well below ~6 V [I]. Accept a clean reboot, or add hold-up capacitance. ISO 16750-2 starting profile numbers [U] | [I]/[U] |

## Wake and sleep

What the car does [S, community]:
- **Ignition is a CAN frame:** MM-CAN **0x285** from the IPC, every 125 ms, DLC 3, `60 00 00` = ignition on (mask bit 5 of D0 = "radio on") [S, W [zuendplus_erzeugen](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/zuendplus_erzeugen); lead, ACC value unpublished].
- **Illumination is CAN:** MM-CAN **`0x287`** (display) and **`0x289`** (keys), every 200 ms, 16-bit (`0x0000` / `0x0002–0x03FF`) `[S, W` [brightness](https://mk4-wiki.denkdose.de/artikel/can-bus/kommunikationen/radio_satnav_brightness)`]`. A hard-wired alternative also exists at the BCM: `C1BP02-C` pin 54 `BN` `"SW ILLUMINATION"` `[S, W` [BCM C3 FL](https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl)`, ` [stromversorgung](https://mk4-wiki.denkdose.de/artikel/stromversorgung/start)`]`.
- **15-minute cluster timeout:** if the radio is on without ignition (door opened) or left on after ignition-off, it turns off after **15 min**, because the IPC (source of the MM-CAN control messages) times out and the messages stop. Switched on again, it stays on for 1 h [S, W [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)]. **Use "MM-CAN messages stop" as the power-off cue** [I].
- **BCM sleep:** **6 mA in deep sleep** (no CAN/LIN traffic), 240 mA awake with ignition on; it **wakes on any message on HS- or MS-CAN** [S, W [BCM Stromverbrauch](https://mk4-wiki.denkdose.de/artikel/bcm/stromverbrauch)]. The ESP32 is on MM-CAN, behind the IPC gateway; a frame from it could still wake the IPC and, through it, the car [I]. **Rule: the ESP32 must never transmit to a sleeping bus.** Because the system sits on a permanent battery feed, the `5 V` rail is switched off while parked and the whole system targets under 1 mA ([Parked shutdown](#5-v-logic-supply)) [I].
- "Abschaltplus": the wiki describes a feed that turns on with ignition and off 15 min after, without naming the pin. BCM C3 pin 63 BN/BU "BATT SAVER" feeds the ACC radar via F5, not the radio [S, W [stromversorgung](https://mk4-wiki.denkdose.de/artikel/stromversorgung/start)].

Options (the harness is the CAN type per the community sources, [Radio variants and amp](../car/radio-variants-and-amp.md#resistive-vs-can-type-quadlock-harness)):

| Option | When | How |
|---|---|---|
| (a) | A16 is live | **Not available on the Mk4** (A16 not populated [S]); kept only in case the harness voltage checks measure otherwise |
| (b) | Ignition on CAN (expected) | The `TCAN1043H-Q1` (chosen `2026-12-01`), powered from the always-on `V12_AON` feed, detects MM-CAN activity while the `5 V` rail is off; once awake the ESP32 follows 0x285, goes silent within ~1 s of bus silence and powers down when MM-CAN stops. The transceiver's **INH output goes high on wake-up** [S] (TCAN1043 INH max 1 mA recommended, VSUP-referenced), while the `LM2576HV` `ON/OFF` pin turns the converter **off** when high, so INH drives a small transistor that pulls the `ENABLE` line low [I] |
| (c) | Backup / either | **Hard-wired ignition tap: connector C21 in the passenger footwell, pin 17, GY-BU, 0.5 mm², "IGN" from the BCM (C2-98) via F41 and relay R7**; "0.35 mm² is enough since it is only a signal" [S, W [zuendplus_erzeugen](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/zuendplus_erzeugen), [C21 FL](https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c21_fl)]. Ignition (Kl.15) only; no Kl.75/ACC tap found. Fuse it at the tap (installer practice [S]); into ADC1 via the 68k/10k divider + clamp |

Prefer (b) with (c) as a backup [I]. Additional rules:

- Dev boards draw current even in deep sleep (LDO, LED, CH340). **Switch off the whole 5 V rail** when the car sleeps rather than rely on deep sleep.
- **Stop transmitting on CAN before cutting power**, and never start transmitting after the bus has gone quiet; a node that keeps sending can keep the network awake [I].
- Whole-car parasitic-drain limit for the facelift Mondeo: measure the vehicle's baseline sleep current before installation (multimeter in series with the battery negative terminal after the 15-minute IPC timeout, starting on the 10 A jack) and compare after installation ([In-car prototype integration](../steps/04-in-car-integration.md)).

## Amp remote sequencing (no pops)

Power-up: rail up → ESP32 boots → DSP configured → I2S running, muted → delay → amp remote on → unmute.
Power-down: mute → amp remote off → wait → rail off.
