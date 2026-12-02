# Prototype PCBs

[Index](../INDEX.md) · [Baseboard and final PCB](baseboard-pcb.md) · [Power](power.md) · [Audio and DSP](audio-dsp.md)

The prototype is built as three PCBs plus an optional DAB+ board, designed to schematic and netlist level on 2026-12-01. Each board has its own page:

| Board | Page | Size, layers | ESP32 |
|---|---|---|---|
| Main board 2 (power) | [Power board](power-board.md) | 150 × 60 mm, 4 layers | none |
| Main board 1 (amplifiers) | [Amplifier board](amplifier-board.md) | 179.1 × 144 mm (stock outline), 4 layers | ESP32 #1, 38-pin socket (WROOM dev board on the prototype; `WROVER-E` with PSRAM on the product board) |
| Faceplate board | [Faceplate board](faceplate-board.md) | 100 × 60 mm, 2 layers | ESP32 #2, 30-pin socket |
| DAB+ board (later) | [DAB+ board](dab-board.md) | not designed yet | own small MCU |

The dev boards plug into sockets on the prototype boards; the product board later uses soldered modules with the same pin assignment ([Pin plan](../firmware/pin-plan.md)).

The full engineering notes behind these pages, including every calculation, the complete parts lists with order numbers and second sources, the layout coordinates, the decision logs and the part research with its sources, are in `design-notes/`: [Power board notes](design-notes/power-board-notes.md), [Amplifier board notes](design-notes/amplifier-board-notes.md), [Faceplate board notes](design-notes/faceplate-board-notes.md), [Cables and harnesses](design-notes/cables-and-harnesses.md) and [Design review](design-notes/design-review.md).

## Mechanical arrangement

- Main board 1 bolts into the radio case on the three stock holes. Its heatsink covers the amplifier row in the middle, and the fan blows rearwards through the rear plate.
- Main board 2 stacks above Main board 1's front strip on 55 mm M3 standoffs, clear of the heatsink top (about 50 mm); the stack stays inside the 100 mm case height. The inner case depth is taken as about 142 mm.
- The Faceplate board sits on top of the DIN cage, in the space freed by the CD mechanism.
- The DAB+ board goes at least 100 mm from the boost converter, ideally in a front corner.

## Board-to-board cables

All cables are wired pin 1 to pin 1, pin 2 to pin 2 and so on. Molex Micro-Fit 3.0 headers number their pins **column-wise** (pins 1 and 2 share a column), while Mini-Fit Jr. headers number **row-wise** (1 2 over 3 4) `[S, Molex drawings SD-43045-005 and SD-5566-002]`.

| Cable | Connectors | Carries | Length |
|---|---|---|---|
| Amplifier rail | Main board 2 `J2` ↔ Main board 1 `J2`, Mini-Fit Jr. 2 × 2, 18 AWG | `VAMP` on two pins, ground on two; 4.15 A continuous at 26 V, about 13 mV drop | ≤ 150 mm |
| Control | Main board 2 `J3` ↔ Main board 1 `J3`, Micro-Fit 2 × 4, 22–24 AWG | 5 V, 12 V fan feed, rail-setting PWM, boost enable, power good, sub-amp remote enable | ≤ 150 mm |
| Faceplate power | Main board 2 `J4` ↔ Faceplate `J2`, Micro-Fit 2 × 4 | 5 V, 12 V aux, always-on 12 V, `ENABLE` | ≤ 300 mm |
| UART link | Main board 1 `J4` ↔ Faceplate `J3`, Micro-Fit 2 × 3 | ESP32 #1 TX → ESP32 #2 RX on pin 1, ESP32 #2 TX → ESP32 #1 RX on pin 2, 100 Ω at both ends, 115 200–921 600 baud | ≤ 300 mm |
| DAB+ | Main board 1 `J13` ↔ DAB+ board, 2 × 5 IDC ribbon | 5 V, I²S clocks out, DAB+ audio in, I²C | ≤ 150 mm |

## Grounding

The star point is the XT60 negative pin on Main board 2. Amplifier return current flows only through the two ground pins of the rail cable; the control, faceplate-power and UART cables carry small currents, so the ground loop they form carries no amplifier current. A second loop through the car (Quadlock `A13`, `A11`/`A12` to chassis, back to the battery negative) cannot be avoided while `A13` is grounded like the stock radio. Hum is checked once the boards are in the car.

## Adapter harnesses

- **Battery:** a female XT60 on 2.5 mm² wire from a 20 A fuse at the battery; the negative goes to the battery or a nearby chassis point.
- **Car signals:** the harvested Quadlock plug is made into a pigtail to Faceplate `J5` (CAN on `A9`/`A10`, steering-wheel controls on `B6`/`B8`, `B2`, `A13`, ground on `A11`/`A12`, optional ignition from the footwell tap). See [Quadlock pinout](../car/quadlock-pinout.md).
- **Speakers:** Quadlock `A1`–`A8` to the 3.81 mm plugs of Main board 1 `J5`–`J8`, as listed on the [Amplifier board](amplifier-board.md#connectors) page.

## PCB manufacturing rules

- **Stackup:** JLCPCB's 4-layer JLC2313 stackup with 2 oz copper on the outer and inner layers for both main boards; 1.6 mm two-layer for the Faceplate board.
- **Clearance:** 0.6 mm on outer layers for every net that can reach the 53 V TVS clamp (a conservative reading of IPC-2221 B2 for 31–100 V), 0.25 mm elsewhere (JLCPCB's 2 oz minimum is 0.2 mm).
- **Hand assembly:** passives 0805 or larger; the fine-pitch parts are the `LM5069` (0.5 mm), the `LM5122`, `TAS5830` and `PCM5122` (0.65 mm). Exposed pads get a large plated hole for soldering from the back.

## Where to buy

Parts that only have to fit can come from AliExpress; parts that have to meet a datasheet come from LCSC, DigiKey, Mouser or the TI store. Fakes and re-marked parts are common on AliExpress, and on these boards a fake protection part can fail without any visible sign `[I]`.

| Source | Parts |
|---|---|
| **AliExpress is fine** | Generic heatsink extrusion (check the 100 × 60–70 × 40 mm envelope against the footprint), aluminium spacer bar, thermal pad, M3 standoffs and screws, a generic 60 mm 12 V PWM fan in place of the Noctua (louder, shorter life), XT60 connectors from the official Amass store, 3.81 mm terminal blocks, pin headers and female sockets, the IDC box header and ribbon, Dupont leads, wire and heat-shrink |
| **Proper distributors only** | Every TI chip (`TAS5830`, `PCM5122`, `LM5069`, `LM5122`, `LM74700-Q1`, `LM2576HV`, `TCAN1043H-Q1`, `TPS1H000-Q1`, `TPS1H100-Q1`, `SN74LVC125A`, `TLV76133`), the power MOSFETs (among the most faked parts), TVS diodes, fuses and PTCs (the car-safety parts), electrolytic capacitors, power inductors and sense resistors (ratings cannot be checked at home), and Molex Micro-Fit and Mini-Fit (clones often fail to latch on genuine headers) |

Buying the mechanical parts from AliExpress saves roughly 25–35 USD per set, mostly on the heatsink and fan `[U]`. The heatsink, fan, XT60 and Molex mating cables are bought once and reused in later board rounds.

## Netlists and tools

The netlists are KiCad export files (version E) that can be imported into a KiCad PCB before the schematic is drawn. Footprints marked `TBD:` still need a footprint chosen in KiCad.

| File | Content |
|---|---|
| [`pcb/netlists/main-board-1.net`](../../pcb/netlists/main-board-1.net) | Main board 1, 222 parts, 159 nets |
| [`pcb/netlists/main-board-2.net`](../../pcb/netlists/main-board-2.net) | Main board 2, 163 parts, 86 nets |
| [`pcb/netlists/faceplate-board.net`](../../pcb/netlists/faceplate-board.net) | Faceplate board, 79 parts, 55 nets (maintained by hand) |
| [`pcb/tools/gen_mb1.sh`](../../pcb/tools/gen_mb1.sh), [`gen_mb2.sh`](../../pcb/tools/gen_mb2.sh) | Generators for the two main-board netlists |
| [`pcb/tools/applymap.sh`](../../pcb/tools/applymap.sh) with [`devmap38.sed`](../../pcb/tools/devmap38.sed) / [`devmap.sed`](../../pcb/tools/devmap.sed) | Rename the ESP32 pins (`GPIO26` …) to socket pin numbers for the 38-pin and 30-pin sockets |
| [`pcb/tools/checknet.sh`](../../pcb/tools/checknet.sh) | Structural check: balanced brackets, every part used, two-pin parts on exactly two nets, no pin on two nets |

To rebuild Main board 1 from the repository root:

```
bash pcb/tools/gen_mb1.sh > pcb/netlists/main-board-1.net
bash pcb/tools/applymap.sh pcb/tools/devmap38.sed pcb/netlists/main-board-1.net
bash pcb/tools/checknet.sh pcb/netlists/main-board-1.net
```

## Design review

Every IC pin in the three netlists was checked against its datasheet pin table, and every cable end to end. The review found and fixed:

- **The boost overvoltage latch would have fired at every power-up.** The NPN's collector was tied to the boost `UVLO` pin through 220 Ω, so it sat at about 1.6 V and turned the latch transistor on immediately. A `BAS70` diode and a 10 kΩ pull-up fixed it.
- **The `B2` switch's `DELAY` pin was pulled to 12 V** against a 7 V maximum; it now goes to 3.3 V.
- **The four amplifier fault outputs were tied together directly**; they now join through diodes.
- **The backlight switch was rated for only 0.2 A**; it is now a 1.5 A `TPS1H100-Q1`, with a 2 A fuse on its feed.
- **An optional battery-sense resistor** would have mixed with the ignition divider; it is now marked unfitted.
- **The PCM5122 address** in the earlier docs (0x4A) was impossible for the chip; it is 0x4C.

## Still to do

- Confirm the pitch of the faceplate's `J1` connector when its footprint is placed.
- PCB layout in KiCad, then the DAB+ board.
- Bring-up checks on the built boards: boost switching and loop stability, the overvoltage trip, the parked current and the 5 V level ([Power board](power-board.md#bench-bring-up), [Amplifier board](amplifier-board.md#bench-bring-up)).
