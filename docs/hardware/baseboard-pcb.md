# Baseboard and final PCB

[Index](../INDEX.md) · Ordered in [Final 2-board PCBA and enclosure polish](../steps/06-final-pcb-polish.md) after bench faceplate verification, cavity measurements, and MM-CAN capture · See also: [Power](power.md) · [CAN transceiver](can-transceiver.md) · [Level shifters](level-shifters.md) · [ESP32](esp32.md) · [Pin plan](../firmware/pin-plan.md) · [Audio and DSP](audio-dsp.md) · [Quadlock pinout](../car/quadlock-pinout.md)

The hardware progression (breadboard → three prototype PCBs → final 2-board PCBA stack) is outlined in the [Overview](../overview.md#build-staging).

## Mechanical mounting inside the radio cavity

Everything is removed from the stock Ford 6000 CD head unit **except the front faceplate PCB, red segmented display, buttons, and rotary knob**, and the custom electronics mount **inside the gutted radio cavity** right behind the stock faceplate.

- **Known exterior dimensions:** The Mondeo Mk4 6000 CD oval flush-fit fascia opening is **`172 × 98 mm`** with a **`103 mm`** cage height `[S, snippet,` [InCarTec 50-876](https://www.incartec.co.uk/product/Ford-6000CD-Double-DIN-car-radio-fascia-adapter-cage-kit-OVAL-SHAPE-BLACK-50-876)`]`, and the head unit releases using the standard 4-key Ford removal tool `[S, MK4-Wiki` [Entriegelungsschlüssel](https://mk4-wiki.denkdose.de/artikel/audio_navigation/entriegelungsschluessel)`]`.
- **Measured on the bench (`2026-12-01`, rough, within a few mm `[M]`):** The stock main board is about `179.1 × 144 mm` and `2 mm` thick, and the case is `100 mm` high inside. The board is held by three M3-size screws in `3.84 mm` holes: front left (`4.4 mm` from the left edge, `7.3 mm` from the front), rear left (`4.1 mm` from the left, `25.6 mm` from the rear) and front right (`5.5 mm` from the right, `6.3 mm` from the front). The Quadlock sits `15.1 mm` from the right rear edge, stands `44.2 mm` tall and sticks out `9 mm` behind the board. Bottom-side parts reach `4 mm`. Full table in the [Measurement log](../logs/measurement-log.md#radio-case-and-stock-main-board-dimensions-2026-12-01-m).
- **Design starting point `[I]`:** Use the stock board outline and the three stock hole positions for the bottom board, so it bolts into the case where the original did. Keep about `2–3 mm` clearance to each case wall and make the mounting holes slightly oversized, because the readings are only good to about `±1 mm`. Keep the Quadlock corner clear if the new stack reuses the stock Quadlock position. With `100 mm` inside there is room for the chosen `60 mm` fan (Noctua `NF-A6x15 PWM`).
- **Inner case width:** about the same as the board, roughly `179–180 mm`, because the bare board sits in the case with little side play `[M, 2026-12-01, rough]`.
- **Stacking (`2026-12-01`) `[I]`:** Main board 2 (`150 × 60 mm`) stacks over Main board 1's front strip on `55 mm` standoffs, which clears the amplifier heatsink; the inner case depth is taken as about `142 mm` (the outer estimate minus a few millimetres; decided `2026-12-01`, no further measurement needed). The Faceplate board sits on top of the DIN cage in the space freed by the CD mechanism.
- **Still to check:** the flatness of the rear chassis wall, before the fan hole is cut.

## Universal 2-Board Final PCBA Architecture (`2026-11-28`)

Rather than a single one-off board tied exclusively to one vehicle, the final hardware inside the radio cavity is architected as a **2-Board Universal Old-Car Radio Modernisation Platform** (an early `2026-11-28` estimate put the full 8-channel + Sub RCA BOM at about `$61`; the prototype parts lists now total about `$145–155` for all three boards, see [Prototype PCBs](prototype-pcbs.md#where-to-buy)):
- **Assembly rule (`2026-12-01`): every board is designed to be assembled by hand.** JLCPCB makes the bare PCBs (plus a frameless steel stencil for the amplifier board, about `$7–10` `[U]`), the chips and electrical parts come from LCSC, DigiKey and the TI store and the mechanical parts from AliExpress ([Where to buy](prototype-pcbs.md#where-to-buy)), and all parts, SMD and through-hole, are soldered at home. JLCPCB's SMD assembly stays an option per board, for example for the power board if hand soldering goes badly. See [Hand assembly](#hand-assembly-2026-12-01) below.

### Hand assembly (`2026-12-01`)

Tools: a Pinecil soldering iron (owned), good flux, and planned purchases of a hot-air rework station (an 858D-class unit with a small nozzle, not a paint-stripping heat gun), solder paste, solder wick, fine tweezers, `0.5 mm` solder and isopropyl alcohol ([Inventory](inventory.md)). The Pinecil needs a USB-C PD supply of at least `65 W` to deliver full power.

Design rules that follow `[I]`:

- **Passives `0805` or larger.** No `0402` or `0603`.
- **Leaded packages where there is a choice:** SOIC, TSSOP and SOT-23 over QFN and BGA.
- **Chips with a thermal pad underneath** get a via footprint: a `1–1.5 mm` plated hole or a via cluster in the pad, open to copper on the back, so the pad can be soldered with the Pinecil from the back if hot air is not at hand. Packages checked against the TI datasheets `[S]`:

| Chip | Package | Pad underneath | Notes |
|---|---|---|---|
| `TAS5830` | HTSSOP-32, `0.65 mm` pitch | No, the pad is on top and faces the heatsink | Legs only; drag-solder with flux |
| `LM5122` | HTSSOP-20 with exposed pad | Yes | Pad has no electrical connection but "must be soldered to the large ground plane" for cooling |
| `TPS54360` (not used) | HSOIC-8 PowerPAD | Yes (pin 9) | GND "must be electrically connected to the exposed pad"; replaced by the `LM2576HV-ADJ` on `2026-12-01`, kept here for reference |
| `LM2576HV-ADJ` | `TO-220` through-hole (or `TO-263`) | No | Replaces the `TPS54360` for the `5 V` rail on the prototype and the product ([Power](power.md#5-v-logic-supply)) |
| `PCM5122`, CAN transceiver, `LM74700-Q1` | TSSOP, SOIC, SOT-23 | No | Typical packages `[I]` |

- **Build and test order:** practise first on a cheap SMD practice kit or a spare bare PCB (JLCPCB ships five). Then build **Main board 2 (power)** and test it alone on a current-limited supply with a dummy load before the amplifier board is connected. The Faceplate board is not first in line; the breadboard setup covers the faceplate for now.
- **Repairs:** a burnt chip is replaced with hot air for the price of the chip, instead of a new assembled board.

**Rough cost `[U]`:** about `$195–250` for the first round of three boards and about `$175–230` for later rounds, which reuse the heatsink, fan and mating cables (bare PCBs about `$50–85` for five of each; one set of parts about `$115–125` with the chips and electrical parts from LCSC, DigiKey and the TI store and the mechanical parts from AliExpress, see [Where to buy](prototype-pcbs.md#where-to-buy); stencil about `$8`, shipping, VAT and customs `$20–30`; updated `2026-12-01` from the per-board parts lists on the [Prototype PCBs](prototype-pcbs.md) pages), plus about `$70–120` of tools once. JLCPCB SMD assembly was estimated at `$160–280` per round, because it needs two assembled boards per design and charges setup and extended-part fees. Hand assembly still avoids the setup and extended-part fees, which matter most on later rounds.

The two product boards are the **Main board** (audio, amplifiers and power) and the **Faceplate board** (faceplate interface, car extremities, CAN and the wireless host). These names replaced "Board 1" and "Board 2" on `2026-12-01`. "Main board" with a capital M means the new board; the Visteon board being replaced is always called the **stock main board**.

### Prototype: three boards (`2026-12-01`)

The detailed prototype design (schematic values, connectors, layout rules and KiCad netlists) is in [Prototype PCBs](prototype-pcbs.md), with one page per board: [Power board](power-board.md), [Amplifier board](amplifier-board.md), [Faceplate board](faceplate-board.md) and [DAB+ board](dab-board.md).

For the prototype the Main board is split in two, so the result is three boards. This makes development easier, because each board can be brought up and tested on its own, and it makes a failure cheaper, because a burnt amplifier or boost stage only costs one small board. The final product merges the two halves back into one Main board.

| Prototype board | Holds | In the final product |
|---|---|---|
| **Faceplate board** | `ESP32 #2` on a plug-in 30-pin dev board, the 14-pin `J1` faceplate interface, SWC input, `A13` and `B2` outputs, the CAN transceiver (listen-only in hardware until emulation stage C), the extension bus | Unchanged |
| **Main board 1 (amplifier)** | Female header sockets for the `ESP32 #1` dev board, the `TAS5830` amplifier chip(s), the `PCM5122` subwoofer DAC, a small `5 V → 3.3 V` regulator for the `PCM5122` and the `TAS5830` `DVDD` (the dev board's own regulator is left to the ESP32), the microphone front-end, speaker and RCA connectors, the amplifier heatsink and fan, and the bulk capacitors for the amplifier rail | Merged into the Main board |
| **Main board 2 (power)** | `XT60` battery feed, reverse-polarity protection, `LM5069-1` inrush limiter, load-dump TVS, the two-phase `LM5122` boost for the `24–28 V` amplifier rail, the `LM2576HV-ADJ` `5 V` rail with its `ENABLE` input, the always-on `V12_AON` feed for the wake circuit (battery through `1 kΩ`), amplifier remote and power sequencing | Merged into the Main board |

Design points for the split `[I]`, now worked out in the [Prototype PCBs](prototype-pcbs.md) design:

- **Power link:** Main board 2 feeds the amplifier rail at `24–28 V` and several amps when loud, so the link between the two main boards needs a high-current latching connector, wide copper and a short cable. The bulk capacitors sit on Main board 1 at the ends of the amplifier row (too tall for the space under the heatsink), not on the power board.
- **No Class-H tracking:** the amplifiers run as plain Class D on a boost rail with no Class-H tracking on all boards; the rail is software-adjustable between `24 V` and `28 V` (default `26 V`, see [Power](power.md#amplifier-boost-rail-2026-12-01)), prototype and product alike. The `TAS5830` Class-H output stays unconnected, which also keeps the power link between the two prototype main boards simple.
- **Output protection:** each output of Main board 2 gets its own fuse or eFuse, so a short on another board does not destroy the power board.
- **Grounding:** one ground return point between the boards, so amplifier current does not flow through the ESP32 and audio grounds and cause hum.
- **Plug-in ESP32s:** both ESP32s sit on dev boards in female headers on the prototype, because a burnt ESP32 is the most likely failure. The final product solders the modules down: an `ESP32-WROVER-E` for ESP32 #1 and an `ESP32-WROOM-32E` for ESP32 #2.

### Main board: Permanent Audio, Bluetooth, Mic, DSP & Built-in Power Amp Core (`ESP32 #1`)

Mounted at the rear of the radio cavity and cooled by its own finned heatsink and a temperature-controlled fan (see [Cooling and power budget](#cooling-and-power-budget-2026-11-30)), Main board holds every core audio and power subsystem:

| Functional Block | Implementation Details |
|---|---|
| **Power Protection & `12 V → 24–28 V` Boost Stage** | Battery feed on an `XT60`, automotive 12 V input protection (`LM74700-Q1` ideal-diode controller + N-MOSFET reverse-polarity protection, `LM5069-1` hot-swap inrush limiter, **TVS diodes** at the input (`SMBJ33CA`), before the limiter and after it (`SMBJ33A` or `SM8S33AHM3`), LC filter; see [Power](power.md#component-rules)); **`LM2576HV-ADJ` (60 V) buck converter** set to about `5.3 V`, plus a small `3.3 V` regulator on the amplifier side for the `PCM5122` and the `TAS5830` `DVDD`; **two-phase `LM5122` boost** for the software-adjustable `24–28 V` amplifier rail (default `26 V`), started from TI's `108 W` worked example, with `4× 2200 µF 50 V` bulk capacitors at the amplifiers ([Power](power.md#amplifier-boost-rail-2026-12-01)). The final sizing is checked on the bench `[U]` |
| **Core Audio MCU (`ESP32 #1`)** | Classic **ESP32** (`ESP32-WROVER-E` with PSRAM on the product board; on the prototype a 38-pin DevKitC-style dev board in female sockets, later an `ESP32-DevKitC-VE`). **100% dedicated to Classic Bluetooth Audio (`A2DP` stereo sink, `AVRCP` track metadata and transport control, `HFP` hands-free calls)** with Wi-Fi and BLE permanently disabled on `ESP32 #1` so its 2.4 GHz radio and SRAM never contend with audio streaming |
| **Microphone Front-End** | Connected to `ESP32 #1` (`I2S1` RX): digital `I²S` microphone header (`INMP441`) and/or analog electret microphone bias + ADC preamp stage for hands-free calls |
| **Scalable 8-Ch Digital-Input DSP Power Amplifier (`1..4× TI TAS5830`)** | **Up to `4× TI TAS5830`** digital-input Class-D stereo amplifier ICs (`8 channels`; rated `65 W` per channel into `4 Ω` at `26 V`, design target up to `50 W` as music peaks from the `26 V` default rail `[S, TI datasheet]`; details in [Audio and DSP](audio-dsp.md#output-power-what-the-chips-can-deliver)). The `TAS5830` is a 32-pin pad-up HTSSOP (`DAD`, `11.0 × 6.2 mm`), so one heatsink sits on top of the chips and the board needs only a normal ground pour under them `[S]`. All 4 chips share the **same 3-wire `I²S0` audio bus (`BCLK, LRCK, DOUT`)** and **2-wire `I²C` control bus (`SDA, SCL`)** at addresses `0x60, 0x61, 0x62, 0x63` (set by the `ADR` resistor on each chip: `0 Ω`, `1 kΩ`, `4.7 kΩ`, `15 kΩ` to `GND` `[S]`) — **zero analog audio traces between the MCU and amplifiers**. Each `TAS5830` contains its own **96 kHz hardware DSP** (3-way active digital crossovers, 15-band parametric EQ, per-channel delay/level, and AGL anti-clipping limiter). Main board can be populated with 2, 3, or 4 `TAS5830` chips for 4-, 6-, or **8-speaker** vehicles; **the first build fits all 4** (`2026-12-01`) (`4× door woofers + 4× door tweeters` active in the Mondeo Mk4) |
| **Subwoofer RCA Output & Digital Bass Modulation (`TI PCM5122 / PCM5142`)** | **`1× TI PCM5122` or `PCM5142`** smart `I²C`-controlled stereo DAC (`112 dB SNR`, `2.1 V RMS` ground-centred line driver) on the shared `I²S + I²C` bus (`0x4C`), feeding **through-hole Subwoofer RCA output jacks** + switched 12 V sub-amp remote turn-on. Subwoofer gain (`-100 to +12 dB`), low-pass crossover (`40–150 Hz`), subsonic filter, phase (`0–180°`), and dynamic loudness are modulated **digitally on the Sub RCA stage** via the stock faceplate or Wi-Fi/BLE interface (no noisy inline analog bass knob) |
| **Main board ↔ Faceplate board Inter-Board Header** | Latching Molex Micro-Fit 3.0 cable connector (see [Main board connectors](#main-board-connectors-2026-11-30)) carrying **`UART (TX/RX)` + `I²C (SDA/SCL)` + `+12 V Switched / +5 V / +3.3 V / GND` + `Amp Mute / Fault` + the `5 V` `ENABLE` line** (product plan; on the prototype this link is a `2 × 3` Micro-Fit carrying only the UART and ground, while power and `ENABLE` reach the Faceplate board from Main board 2) |

### Main board connectors (`2026-11-30`)

Every off-board connection on Main board is a through-hole part soldered by hand. No loose wires leave the board, so the board can be lifted out of the cavity by unplugging connectors.

| Connection | Connector | Rating and evidence | Notes |
|---|---|---|---|
| Battery feed (`+12 V` and ground) | **Amass `XT60PW-M`** right-angle male PCB socket (LCSC `C98732`); a female XT60 sits on the car-side wire | `30 A` design value: distributors list `30 A` for the PCB socket and Amass's own spec gives `35 A` with `12 AWG` for the `XT60W-M` cable version `[S]` ([LCSC](https://lcsc.com/product-detail/Power-Connectors_Changzhou-Amass-Elec-XT60PW-M_C98732.html), [Amass](https://www.china-amass.net/uploads/33.XT60W-M-SPEC-2025V0.pdf)) | Two cable-tie holes next to the socket hold the incoming car wire, so a pull on the cable does not load the solder joints `[I]`. Loud listening is estimated at about `10 A` average `[I]`; up to about `12 A` from a weak battery, so `2.5 mm²` wire and a `20 A` fuse near the battery ([Power](power.md#battery-feed-connector-wire-and-fuse)); do not unplug under load |
| Speakers (8 channels) | **Chosen for the prototype (`2026-12-01`): four 4-pin `3.81 mm` pluggable screw-terminal blocks**, one per `TAS5830` (two speakers each), rated `8 A` per contact `[S, distributor data]`, with an adapter lead made from the harvested Quadlock plug to the car's `A1–A8`. The rail from Main board 2 arrives on a Mini-Fit Jr. `2 × 2`, the control signals on Micro-Fit `2 × 4` and `2 × 3` headers, and the car signals on one Micro-Fit `2 × 4` on the Faceplate board. Previous choice: **Molex Mini-Fit Jr.**: `5566` dual-row header on the board, `5557` plug housing, `5556` crimp terminals for `18–24 AWG`; four 4-pin plugs, one per `TAS5830` (two speakers each) | Terminal blocks `8 A` per contact `[S, distributor data]`. The Mini-Fit Jr. rail connector is `9 A` per pin `[S]` ([Farnell](https://www.farnell.com/datasheets/2695893.pdf)); one listing says `13 A` `[U]` | `50 W` into `4 Ω` is about `3.5 A` RMS and `5 A` peak per channel `[I]`. Door speaker wire is listed as `1.0 mm²` (about `18 AWG`) in the [Quadlock pinout](../car/quadlock-pinout.md). Micro-Fit 3.0 was ruled out here because its terminals stop at `20 AWG` `[S]` |
| Subwoofer outputs | **Same Sky `RCJ-01x`** right-angle through-hole RCA jacks, soldered at the board edge | `1 A` at `12 V` `[S]` ([datasheet](https://www.sameskydevices.com/product/resource/rcj-01.pdf)), far above line level | Standard RCA leads plug straight into the board |
| Link to Faceplate board | **Molex Micro-Fit 3.0** (`43045` dual-row header, `3.0 mm` pitch) on a short cable | `8.5 A` per contact `[S, distributor datasheets]` ([Mouser](https://www.mouser.com/datasheet/2/276/0430451402_PCB_HEADERS-168209.pdf)) | Latching, so it cannot shake loose. On the prototype: `2 × 3` to the Faceplate board for the UART and `2 × 4` from Main board 2 ([Prototype PCBs](prototype-pcbs.md#board-to-board-cables)) |

### Faceplate board: Universal Faceplate, Car Extremities & Extension-Host Board (`ESP32 #2`)

Mounted on top of the DIN cage behind the stock faceplate, in the vertical space freed by the removed CD mechanism (2026-12-01), Faceplate board adapts **Main board** to the vehicle harness and faceplate while hosting the wireless tuning and navigation interfaces:

| Functional Block | Implementation Details |
|---|---|
| **Interface & Tuning Host MCU (`ESP32 #2`)** | Classic **ESP32** (`ESP32-WROOM-32E` or through-hole 30-pin dev-board socket) dedicated to all hardware interfaces **and hosting the `Wi-Fi Web Server` (`http://192.168.4.1` browser GUI) + `BLE` GATT service** for configuring the DSP (crossovers, 15-band EQ, time alignment, Sub RCA bass modulation, button mapping) and receiving BLE navigation prompts without ever interrupting `ESP32 #1`'s Bluetooth audio stream |
| **Universal Faceplate GPIO & Backlight Bank** | Direct `3.3 V` GPIO bank with **no level shifters** (decided `2026-12-01`): the Faceplate board feeds `J1-3` with `3.3 V`, so `IC1` and the display lines run at `3.3 V` and connect straight to the ESP32, as proven on the bench `[M, 2026-11-30]`. As a product idea, PWM high/low-side dimmer stages (`3.3 V`, `5 V` and `12 V` illumination rails; the prototype has only the `12 V` `TPS1H100-Q1` backlight switch, see [Faceplate board](faceplate-board.md)) to drive **any non-LED / segmented stock display** (`I²C`, `SPI`, Sanyo `CCB`, `UART`, or synchronous serial) and read **any stock buttons & knobs** (serial key-scan MCUs, row/column matrices, ADC resistor ladders, or quadrature rotary encoders). Directly mates with the decoded **Ford 6000 CD 14-pin `J1` header** (`J1-11/12` `125 kHz` `PCF8576` Display I²C `0x70`; `J1-9/10/13` `2.4 kHz` `IC1` Button/Dimmer I²C + `3.3 V IRQ`; `J1-6/7/8` `3.3 V` Rotary Volume Encoder; `J1-3` `3.1 V` supply; `J1-5` `12 V` LED rail) |
| **Car Extremities (SWC, Stock Outputs & Ignition/Dimmer Sense)** | **SWC resistor-ladder ADC input (`Quadlock B6/B8`)** with RC filter + ESD clamping; **`A13` tied to GND** (BCM anti-theft line); **`B2` switched +12 V antenna amplifier output (`< 400 mA`)**; optional analog ignition (`68k/10k` divider) and analog illumination sense inputs for non-CAN cars |
| **Firmware-Toggleable CAN Transceiver (`A9/A10 MM-CAN`)** | On-board **`TCAN1043H-Q1`** + `ESD2CAN24-Q1` + **hardware `TXD` kill-switch jumper** (120 Ω DNP). **Can be enabled in firmware** (for Mondeo Mk4 MM-CAN Convers+ emulation, `0x285` ignition, `0x287/0x289` dimming) **or programmed completely OFF** for standalone / non-CAN vehicles |
| **Extension Module Bus Header (Offloading / 3rd ESP32 / Sensors)** | Product idea: through-hole expansion header exposing **high-speed `SPI (MOSI, MISO, SCK, CS)` + `UART (TX, RX)` + multi-drop `I²C (SDA, SCL)` + spare `ADC1` & `PWM/GPIO` pins + `+12 V / +5 V / +3.3 V / GND`**. Allows plugging in custom extension modules — including a **3rd ESP32 co-processor** (such as an `ESP32-S3` module to offload a digital TFT display or gauges), cabin sensors, or auxiliary controls. The prototype has a simpler `1 × 5` header with `5 V`, `3.3 V`, ground and the display I²C bus |
| **Flashing & Grounding Layout** | 6-pin through-hole UART flashing header (`3V3, GND, TX, RX, EN, IO0`) + `EN/BOOT` buttons on both boards; star ground keeping Main board's Class-D power return isolated from Faceplate board's logic and sensor grounds |

## Cooling and power budget (`2026-11-30`)

The stock radio's rear wall is a large flat metal plate that doubles as its heatsink `[M, 2026-12-01]`. Main board does not rely on it as a heatsink. It carries its own finned heatsink and a small temperature-controlled fan, because the stock part was designed for a few watts of dissipation and the chosen amplifiers can turn tens of watts into heat. Everything in this section is an estimate `[I]` until the amplifier and cooling are tested on the bench.

**Rear fan exhaust (`2026-12-01`):** The plan is to cut a fan hole in the rear plate and blow air out of the back of the case into the space behind the dash, with Main board's own heatsink and fan mounted there. Points to respect when doing it `[I]`:

- **Intake path:** the front is the sealed faceplate, so the fan needs inlet slots or gaps in the case sides or top, or it will only stall the air inside.
- **Quadlock keep-out:** the Quadlock sits `15.1 mm` from the right rear edge and sticks out `9 mm`, so the fan hole goes in the left or middle part of the plate.
- **Chassis ground:** keep a solid ground bond between the boards and the cut plate, which is also part of the case's EMC shielding.
- **Swarf:** cut and deburr with all electronics out of the case, because metal chips on a powered board cause shorts.
- **Reuse the plate:** the remaining plate can carry the amplifier heatsink, so the case helps spread heat.

**Heat estimate** (four stereo amplifier chips at about `90 %` efficiency, boost converter at about `91 %`):

| Listening level | Audio output (8 channels) | Heat in amplifiers | Heat in boost stage | Total heat |
|---|---|---|---|---|
| Normal (about `1/8` of peak power) | about `50 W` | about `6 W` | about `5 W` | about `11 W` |
| Loud (about `1/4` of peak power) | about `100 W` | about `11 W` | about `10 W` | about `21 W` |
| Continuous full-power sine on all 8 channels | `400 W` | about `40 W` | about `40 W` | about `85 W` (not a design goal) |

**Plan:**
- Fit one finned heatsink on top of the pad-up `TAS5830` chips with a thermal pad (TI states a heatsink is required and recommends a finned part `[S]`), and cool it with a PWM fan that runs only when hot. Chosen `2026-12-01`: a Fischer Elektronik `100 × 66 × 40 mm` extrusion on an aluminium bar and a Noctua `NF-A6x15 PWM` whose `12 V` can be switched fully off ([Amplifier board](amplifier-board.md)). The case is about `100 mm` high inside `[M, 2026-12-01, rough]`, so there is room for a taller heatsink than a single-DIN slot would allow.
- Read the amplifiers' over-temperature warning flags over `I²C` (the `TAS5830` has four thresholds at `106`, `130`, `143` and `156 °C` `[S]`) and use them to set the fan speed. The chips' own thermal foldback is the last line of defence and lowers the volume instead of failing.
- Add a power limiter in the DSP so that a sustained loud signal cannot exceed what the cooling can remove.
- Bare-chip junction-to-ambient resistance is about `24 °C/W` on TI's evaluation board and the ambient limit is `85 °C` `[S]`, so a heatsink alone in a summer dashboard leaves little margin; the fan is the cheap way to get it back `[I]`.

**Power feed (decided `2026-12-01`):** the loud case draws about `10 A` at `12 V`, above the `7.5 A` guideline for the shared `A15` wire, so the whole system is fed straight from the battery on an `XT60` (`2.5 mm²` wire, `20 A` fuse near the battery) and `A15` is not used for power ([Power](power.md#battery-feed-connector-wire-and-fuse)).

**Connectors and adapter harness (decided `2026-12-01`):** the boards use common, standard connectors instead of mating with the car directly: an `XT60` for power, ordinary amplifier-style speaker connectors for the outputs, and a separate connector for the car signals on the Faceplate board. A plug-in adapter harness turns the car's Quadlock into these: CAN (`A9/A10`), steering-wheel controls (`B6/B8`), `A13` to ground, `B2` and any ignition tap go to the Faceplate board, and the speaker pairs (`A1–A8`) go to the amplifier outputs. Other cars or peripherals such as microphones only need a different adapter.

**Rough extra cost:** about `€15–55` for the fan, heatsink and a larger boost inductor and capacitors `[I]`; the `TAS5830` chips cost about `$2.66` each at DigiKey in reels of 2000 and about `$3.34` each at Mouser for one piece `[S]` (stock was `0` at Mouser and about `1,200` at DigiKey when checked).

## Why the PCBs are ordered in the final phase

With the Ford 6000 CD faceplate `J1` pinout, voltages, and I²C protocols completely decoded (`2026-11-28 [M]`) and the 2-board universal architecture finalized, measuring the **radio cavity dimensions** and verifying the dual-ESP32 bench prototype first ensures that the mechanical mounting holes, heatsink and fan clearance, and connector placement on Main board and Faceplate board are exact on the first PCBA order.
