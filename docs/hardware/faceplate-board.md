# Faceplate board

[Index](../INDEX.md) · [Prototype PCBs](prototype-pcbs.md) · [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md) · Full notes: [Faceplate board notes](design-notes/faceplate-board-notes.md)

The Faceplate board connects ESP32 #2 to the stock faceplate and to the car: the 14-pin `J1` faceplate interface, the MM-CAN transceiver, the steering-wheel control ladder, the optional ignition sense, the `B2` antenna feed and the faceplate backlight. It also decides when the whole system wakes and sleeps, by pulling the power board's `ENABLE` line. It is a 100 × 60 mm two-layer board mounted **on top of the DIN cage**, in the space the CD mechanism used to take. Values are calculated `[I]` from the cited part data `[S]` and have not been measured on a built board.

## Blocks

| Block | Parts | Notes |
|---|---|---|
| ESP32 #2 | 30-pin socket, 2 × 15, 2.54 mm pitch, **22.86 mm row spacing** `[M]` | Takes the USB-C ZAVE board (`WROOM`); fed from `5V_DIG` through an `SS34` Schottky |
| CAN transceiver | `TCAN1043H-Q1` (SOIC-14) | 60 V supply rating; `VSUP` from the always-on `V12_AON`, `VCC` from 5 V, `VIO` from the ESP32's 3.3 V. `ESD2CAN24-Q1` at the connector, 0 Ω series links with an unfitted common-mode choke footprint (L1) in parallel, split termination footprints unfitted because the car bus is already terminated |
| Listen-only guarantee | `JP1` open, 10 kΩ pull-up on `TXD` | With the jumper open the transceiver can only send recessive bits. The jumper is fitted only from emulation stage C, and only toward MM-CAN (see [Safety](../safety.md)) |
| Wake | `TCAN1043H-Q1` `INH` → 100 kΩ / 100 kΩ with a 12 V Zener → `Q1` 2N7002 | Bus activity wakes the transceiver, `INH` rises and `Q1` pulls `ENABLE` low, which switches the power board on. Ignition wake through the `WAKE` pin is optional: it needs at least `VSUP − 1.9 V`, so it uses a 22 kΩ series resistor (unfitted by default) and a 470 kΩ bias `[S, TCAN1043 section 6.7]` |
| Stay-on | `Q2` 2N7002 from `GPIO 15` | ESP32 #2 holds `ENABLE` low while it finishes its shutdown, then lets go |
| Faceplate `J1` | 1 × 14 header with an adapter ribbon | Display I²C, faceplate MCU I²C and IRQ, encoder A/B/push, all direct at 3.3 V with 10 kΩ pull-ups and 1 nF debounce capacitors on the encoder. `J1-3` (faceplate logic supply) comes from the ESP32's 3.3 V through 10 Ω |
| Backlight | `TPS1H100-Q1` from `GPIO 2` | Feeds `J1-5` (the faceplate's 12 V LED rail). The current limit is set to 1.52 A (`RCL = 1.62 kΩ`), deliberately oversized; diagnostics are off `[S, TI SLVSCM2D]` |
| `B2` antenna feed | `TPS1H000-Q1` from `GPIO 12` | Current limit 0.30 A (`RCL = 1.60 kΩ`). It retries automatically after a short circuit; its `DELAY` pin is pulled up to 3.3 V because the pin is rated for at most 7 V `[S, TPS1H000-Q1 datasheet sections 6.1 and 6.3.2]`. It powers the car's rear-window antenna amplifier or an active DAB+ antenna, and can be left unfitted if neither is used |
| Steering-wheel controls | 1.00 kΩ pull-up on `B6`, 10 kΩ / 100 nF filter, `BAT54S` clamp | `ADC1` on `GPIO 39` |
| Ignition sense (optional) | 68 kΩ / 10 kΩ divider with a `BAT54S` clamp | `ADC1` on `GPIO 34`. An alternative 68 kΩ resistor from the 12 V feed (battery sense) shares the node and is unfitted; fit it only in place of the ignition resistor |

## Connectors

| Ref | Part | Pins |
|---|---|---|
| `J2` | Micro-Fit 3.0 2 × 4, from Main board 2 | 1 `5V_DIG`, 2 GND, 3 `12V_AUX_FP`, 4 GND, 5 `V12_AON`, 6 unused, 7 `ENABLE`, 8 spare |
| `J3` | Micro-Fit 3.0 2 × 3, to Main board 1 | 1 RX (`GPIO 13`), 2 TX (`GPIO 14`), 3–4 ground |
| `J4` | 1 × 14 header | faceplate `J1-1` … `J1-14`; the pitch of the faceplate's own connector is confirmed when the footprint is placed |
| `J5` | Micro-Fit 3.0 2 × 4, car harness | 1 CANH (`A9`), 2 CANL (`A10`), 3 SWC (`B6`), 4 SWC ground (`B8`), 5 `B2` out, 6 `A13` tied to ground like the stock radio, 7 ignition (optional, fused at the tap), 8 ground (`A11` + `A12`) |
| `J6` | 1 × 5 header | extension: 5 V, 3.3 V, ground, display I²C SDA/SCL |
| `JP1` | 2-pin jumper | CAN TX; supplied open |

## Layout rules

- **Two layers, bottom a solid ground pour**, four M3 holes at the corners.
- **Zones:** `J4` and the faceplate pull-ups along the edge facing the faceplate; the ESP32 socket in the centre with its USB end at a board edge; `J5`, the ESD diode (within 5 mm of `J5`), the transceiver and `JP1` along the car edge, with `JP1` silkscreened "CAN TX — fit only from stage C, MM-CAN only"; `J2`, the two high-side switches (about 1 cm² of copper each) and `J3` along the power edge.
- **CAN lines** run as a short differential pair from `J5` through the ESD diode to the transceiver, with no stubs, away from the switch outputs. Keep the harness pair twisted.
- **Clearance:** `ENABLE` and `V12_AON` idle at battery voltage and can reach the 53 V clamp, so they keep at least 0.6 mm to every other net on both layers. They are the only nets live while parked; nothing else may leak into them.
- **12 V next to logic:** the backlight output (`J1-5`) never runs alongside a GPIO trace for any distance; keep at least 1 mm and separate `J4` pin 5 from pins 4 and 6.
- **Analog inputs:** the steering-wheel and ignition filters sit next to the ESP32 pins, with the clamps right at the pins.
- **Ground:** one plane; the car grounds (`A13`, `A11`/`A12`) and the power-board ground all land on it.

## Rough cost

About 12–15 USD in parts plus about 5 USD for five bare two-layer boards `[U]`. The `TCAN1043HDRQ1` comes from the TI store (not stocked at LCSC); the `TPS1H000-Q1` is LCSC `C2653764`. Headers, sockets and the extension connector can come from AliExpress; the transceiver, ESD diode, switches and Molex parts stay with the distributors ([Where to buy](prototype-pcbs.md#where-to-buy)).

## Netlist

[`pcb/netlists/faceplate-board.net`](../../pcb/netlists/faceplate-board.net) (79 parts, 55 nets). This netlist is maintained by hand. See [Prototype PCBs](prototype-pcbs.md#netlists-and-tools).
