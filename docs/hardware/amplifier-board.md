# Main board 1: amplifier board

[Index](../INDEX.md) · [Prototype PCBs](prototype-pcbs.md) · [Audio and DSP](audio-dsp.md) · Full notes: [Amplifier board notes](design-notes/amplifier-board-notes.md)

Main board 1 carries the audio: ESP32 #1, four `TI TAS5830` amplifiers for eight speaker channels, a `PCM5122` DAC for the subwoofer RCA output, the microphone header, the cooling fan switch and the header for the separate DAB+ board. It uses the stock main board outline (179.1 × 144 mm) and the three stock mounting holes, so it bolts into the radio case where the original board sat. The audio architecture is described in [Audio and DSP](audio-dsp.md) and the GPIO assignment in the [Pin plan](../firmware/pin-plan.md); this page describes the board. Values are calculated `[I]` from the cited part data `[S]` and have not been measured on a built board.

## Blocks

| Block | Parts | Notes |
|---|---|---|
| ESP32 #1 | 38-pin socket, 2 × 19, 2.54 mm pitch, **25.40 mm row spacing** `[M]` | Takes the micro-USB DevKitC-style board (`WROOM`, no PSRAM), which is the plan for the prototype; an `ESP32-DevKitC-VE` (`WROVER-E`, 8 MB PSRAM) fits the same socket if PSRAM is ever needed before the product board; `GPIO 16/17` are left unconnected for the PSRAM. Fed from `5V_DIG` through an `SS34` Schottky so USB cannot back-feed the rail |
| 3.3 V supply | `TLV76133` (SOT-223) from `5V_DIG`, ferrite bead to a separate `3V3_A` for the DAC | Powers the amplifier logic, the DAC, the buffer and the I²C pull-ups |
| Logic buffer | `SN74LVC125A` on `BCLK`, `LRCK`, `DOUT` and `/PDN` | The `TAS5830` needs at least 0.9 × DVDD (2.97 V) for a guaranteed high, while the ESP32 only guarantees 0.8 × VDD (2.64 V) `[S, TAS5830 section 5.3; ESP32 datasheet table 5-3]`. The buffer is safe to drive while unpowered, which covers debugging from USB alone. 100 Ω before and 33 Ω after each gate |
| Amplifiers | 4 × `TAS5830` (HTSSOP-32, pad on top), software mode | I²C addresses 0x60–0x63 set by 0 Ω, 1.00 kΩ, 4.70 kΩ and 15.0 kΩ from `ADR` to ground. Each chip: 2200 µF 50 V bulk, 4 × 10 µF and 2 × 100 nF on `PVDD`, 0.47 µF bootstrap capacitors, and an output filter of 10 µH (`TMPC1265HP-100MG-D`) with 0.68 µF to ground on every leg |
| Fault line | 2 × `BAT54A` | The four amplifier fault outputs join through diodes onto `GPIO 34` with a 10 kΩ pull-up, so the line works whether the pins end up open drain or push-pull |
| Subwoofer DAC | `PCM5122` in I²C mode at **0x4C** | `MODE1` low, `MODE2` high, both address pins low, `VCOM` to ground (default VREF mode), system clock pin grounded so the PLL runs from `BCLK` `[S, PCM5122 datasheet]`. Outputs through 470 Ω and 2.2 nF to two RCA jacks; soft-mute (`XSMT`) follows the amplifier power-down line through 1 kΩ |
| Rail monitor | 120 kΩ / 10 kΩ divider with a `BAT54S` clamp | `VAMP` on `GPIO 36` |
| Fan | Noctua `NF-A6x15 PWM` on a 4-pin header | PWM through an open-drain 2N7002, tach with a 10 kΩ pull-up. The fan's 12 V is **switched fully off** by an `SI2309CDS` −60 V P-MOSFET driven from `GPIO 5` (gate held at half the rail so it stays inside ±20 V up to 27 V) `[S, Vishay SI2309CDS datasheet]` |
| Microphone | 1 × 6 header for an `INMP441` module | `I2S1` on `GPIO 32/33/35` |
| DAB+ header | `J13`, 2 × 5 shrouded box header | See [DAB+ board](dab-board.md) |

## Connectors

| Ref | Part | Pins |
|---|---|---|
| `J2` | Mini-Fit Jr. 2 × 2 | `VAMP` ×2, ground ×2 from Main board 2 |
| `J3` | Micro-Fit 3.0 2 × 4 | 5 V, 12 V for the fan, rail-setting PWM, boost enable, power good and sub-amp remote enable from Main board 2 (same pin order as Main board 2 `J3`) |
| `J4` | Micro-Fit 3.0 2 × 3 | UART to the Faceplate board: pin 1 ESP32 #1 TX (`GPIO 19`), pin 2 RX (`GPIO 18`), pins 3–4 ground, 5–6 spare |
| `J5`–`J8` | 4-pin 3.81 mm pluggable terminal blocks, one per amplifier | pin 1/2 channel A + / −, pin 3/4 channel B + / − |
| `J9`, `J10` | Same Sky `RCJ-01x` RCA jacks | subwoofer left / right |
| `J11` | 4-pin PC fan header | ground, switched 12 V, tach, PWM |
| `J12` | 1 × 6 header | microphone |
| `J13` | 2 × 5 box header | DAB+ board |

Speaker wiring through the adapter harness: `J5` front tweeters, `J6` front woofers, `J7` rear tweeters, `J8` rear woofers. Until the tweeters get their own wires, `J6` and `J8` drive the four stock speaker pairs through their passive crossovers.

## Interference control

- **Spread spectrum and phase staggering:** the `TAS5830` supports spread-spectrum PWM, and the four chips can be locked 45° apart by halting the I²S clock, writing the phase registers and restarting the clock, with no extra wiring `[S, TAS5830 section 6.4.3.3.1]`.
- **Footprints for later fixes:** on each of the 16 speaker legs a ferrite-bead position (fitted with 0 Ω) and an unfitted 1 nF capacitor to ground, plus snubbers and gate resistors on Main board 2 and a common-mode choke footprint (bridged by 0 Ω links) on the Faceplate board CAN lines. They stay unfitted until a problem shows up in the car.

## Layout rules

- **Four layers:** parts and signals on top, solid ground on layer 2, the `VAMP` pour and slow signals on layer 3, ground on the bottom. Mounting holes 4.2 mm plated with a 7 mm ground pad, at the stock positions (oversized to cover the ±1 mm measurement uncertainty). Nothing taller than 3 mm on the bottom side.
- **Zones:** ESP32 socket, regulator, `J3`/`J4` and the microphone header along the front strip (the USB connector reachable from a case side when the radio is out); the DAC and its analog area at the left; the amplifier row in the middle (chip centres 27 mm apart, all four in the same orientation); fan and speaker blocks along the rear edge; RCA jacks at the left rear. The rear-right corner stays free of tall parts for the Quadlock adapter harness exit.
- **Amplifier routing:** follow TI's example layout: `PVDD` capacitors directly at pins 17/18 and 31/32 with returns straight into the `PGND` pins, bootstrap capacitors within 3 mm, each channel's two output legs side by side to the connector (2 mm traces), never under the I²S bus. The `VAMP` pour feeds each chip's 2200 µF capacitor before its pins. At least six ground vias per chip.
- **I²S bus:** one daisy-chained trace per signal along the row; the DAC and the DAB+ header taps at the far end.
- **DAC area:** at least 25 mm from the output inductors and the fan, with its own analog ground island joined at one point under the chip.
- **Heatsink:** one Fischer Elektronik extrusion, 100 × 66 × 40 mm (1.5 K/W natural convection), on an 8 × 12 × 100 mm aluminium bar with a 0.5 mm thermal pad across the four chip tops. Its footprint covers the amplifier row; nothing taller than 9 mm goes underneath (the inductors are 7 mm), so the 2200 µF capacitors sit at the row ends. Two M3 holes at the bar ends clamp it with springs or nylon washers.
- **Stacking:** Main board 2 sits above the front strip on 55 mm standoffs, which clears the heatsink top (about 50 mm). Keep Main board 2's electrolytics and buck at its front edge, away from the heatsink's warm air. The whole stack stays inside the 100 mm case height.

## Thermal budget `[I]`

At loud listening the closed case holds about 18–24 W of heat (amplifiers about 11 W, boost 5–10 W, 5 V buck about 1 W, protection MOSFETs about 0.8 W). With the fan the case air warms by only about 3–6 °C. If the fan fails, the amplifiers' thermal warning (106 °C) and foldback protect them, and the firmware should lower the volume on the warning. The heatsink and fan are deliberately oversized.

## Bench bring-up

1. Regulator and dev board, then an I²C scan with no amplifiers fitted.
2. The DAC alone.
3. One `TAS5830` with its filter into a dummy 4 Ω load from a current-limited 24 V bench supply.
4. The other three amplifiers, then the heatsink.

## Rough cost

About 60–70 USD in parts for one board (amplifiers, DAC and regulator 18, inductors 7, capacitors 10, connectors 9, heatsink, bar, pad, fan and hardware 15–25) plus 30–50 USD for five bare 179 × 144 mm four-layer boards `[U, distributor prices on 2026-12-01]`. The `TAS5830` comes from DigiKey. With a generic heatsink, bar, pad, standoffs, terminal blocks and a generic 60 mm fan from AliExpress the board drops to about 40–50 USD in parts; the chips, inductors, capacitors and Molex parts stay with the distributors ([Where to buy](prototype-pcbs.md#where-to-buy)).

## Netlist

[`pcb/netlists/main-board-1.net`](../../pcb/netlists/main-board-1.net) (222 parts, 159 nets), generated by [`pcb/tools/gen_mb1.sh`](../../pcb/tools/gen_mb1.sh). See [Prototype PCBs](prototype-pcbs.md#netlists-and-tools).
