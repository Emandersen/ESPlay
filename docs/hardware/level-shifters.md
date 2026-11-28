# Level shifters (TXS0108E)

[Index](../INDEX.md) · See also: [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md) · [Baseboard](baseboard-pcb.md)

## When needed (Measured 2026-11-27/28: 4 I²C lines are 4.9 V, rotary dial & IRQ are 3.3 V [M])

ESP32 pins are 3.3 V and **not 5 V tolerant**: max input VDD + 0.3 V ≈ 3.6 V [S] ESP32 datasheet v5.3 Table 5-3 ([ESP32](esp32.md#electrical-limits-esp32-d0wd-v3)).

**Measured on this car's Ford 6000CD faceplate `J1` connector (2026-11-27/28 [M], [Faceplate log](../logs/faceplate-log.md#connector-pin-table)):**
- **4 bidirectional I²C lines idle at `4.9 V` when driven by the stock main board:**
  - Display I²C (`~125 kHz`, addr `0x70`): **`J1-11 (SDA)`** and **`J1-12 (SCL)`** (`150 Ω` series to display pads 5/4).
  - Faceplate `IC1` I²C (`~2.4 kHz`, addr `0x40`): **`J1-9 (SDA)`** and **`J1-10 (SCL)`** (`150 Ω` series to `IC1` pins 2/12).
  - *(Plus `J1-4` = `4.3 V` steady HIGH, `0 edges` across all captures).*
- **4 signal lines are already `3.1–3.3 V` and need NO 5 V level shifter:**
  - **`J1-13 (Orange, IC1 IRQ)`** = **`3.3 V`** active-LOW input to `IC1 pin 1` via `1 kΩ` [M].
  - **`J1-6 (Green, Rotary Encoder A)`**, **`J1-7 (Red, Rotary Encoder B)`**, and **`J1-8 (Red-up, Rotary Push [I])`** = passive mechanical switch contacts to GND (`3.07 V` weak pull-ups on the stock main board) [M].

For the four `4.9 V` I²C lines (`J1-9, 10, 11, 12`), use **BSS138 MOSFET I²C level shifters** on the final Board 2 PCBA (or the owned **TXS0108E** with short wires on the Step 3 bench breadboard when the ESP32 replaces the main board, or `3.3 V` pull-ups if Step 3 bench testing confirms `IC1` when powered from `J1-3 = 3.1 V` and the display module pull-ups are on the main board rather than the faceplate!).

## Wiring

| Pin | Connect |
|---|---|
| VCCA | 3.3 V (ESP32 side). VCCA must be ≤ VCCB |
| VCCB | 5 V (faceplate side) |
| A1-A8 | ESP32 GPIOs |
| B1-B8 | Faceplate lines |
| OE | Enable = high (≥ 0.65 × VCCA). Pull to GND through a resistor during power-up, enable only once both rails are stable (TI recommendation, below); some modules pull it low: check |
| GND | Common ground |

## TXS0108E data (TI SCES642L) [S] [datasheet](https://www.ti.com/lit/ds/symlink/txs0108e.pdf)

- VCCA 1.4-3.6 V (A side, ESP32 3.3 V); VCCB 1.65-5.5 V (B side, 5 V); **VCCA ≤ VCCB at all times**. Either rail may come up first.
- OE is referenced to VCCA: high (≥ 0.65 × VCCA) = enabled; low = all I/O Hi-Z and pull-ups off. TI recommends OE pulled to GND through a resistor during power-up, enabled only after both rails are stable.
- Internal "smart" pull-ups on **every** A and B pin: 4 kΩ while passing a high, 40 kΩ while passing a low. Lines idle high when OE is high. An external pull-down forms a divider: VOH = VCC × RPD / (RPD + 4 kΩ).
- Input low threshold VIL max 0.15 V: the driving device must pull the line nearly to ground (weak or resistive lows fail).
- Max data rate 110 Mbps push-pull, 1.2 Mbps open-drain. One-shot edge accelerators: keep wires short (heavy capacitance causes re-triggering or oscillation).

## Limits

- Auto-direction, good for push-pull one-way lines, SPI and UART **when the ESP32 is the only driver** of those lines; not as a passive tap ([below](#not-for-tapping-a-live-link)).
- **Shaky for I2C** and for lines with strong pull-ups or heavy loads (it can oscillate or fail to switch), consistent with the 4 kΩ pull-ups and the 0.15 V VIL above [S]. For I2C use a BSS138 MOSFET shifter instead.
- Weak drive strength: keep wires short.
- If a faceplate line is open-collector or has a strong pull-up, test it on the bench before relying on the shifter. The source planned this test with a logic analyser; there is none ([F16](../decisions.md#made)); use the ESP32 sampler instead ([Q29](../open-questions.md#questions), answered 2026-11-25).

## Not for tapping a live link

**Do not use the TXS0108E to passively tap (sniff) a live link while the stock radio drives it**, on the bench or in the car (owner-approved plan, 2026-11-25). Reasons, from the TI data above [S] and their consequences [I]:
- **Internal pull-ups** on every A and B pin (4 kΩ / 40 kΩ): they load the radio's line and can change idle levels on lines that are pulled low, floating or tri-stated (bus turnaround, open-drain, key-scan lines).
- **Edge accelerators actively drive** both sides on every edge: it is then no longer a passive tap and may fight the radio's driver or cause ringing on a long ribbon.
- **Auto-direction:** whichever side drives wins, so a mis-configured ESP32 pin would be translated straight onto the radio's line.
- VIL max 0.15 V: weak or resistive lows may not be seen at all.

**For tapping, use instead** [I]: a direct connection through a **1-2.2 kΩ series resistor** for lines of 3.3 V or less, or a **10 kΩ / 20 kΩ divider** (series / to GND, → 3.33 V from 5 V) for 5 V lines; **power the ESP32 before connecting it**. Full rules: [step 2 tapping rules](../steps/02-bench-faceplate.md#tapping-rules-passive-only).

**Where it is fine:** in the final build, and in the post-gutting bench/driving test ([step 3](../steps/03-bench-emulation.md)), where the ESP32 is the **only driver** of the faceplate lines, if those lines are 5 V, with short wires (owner, 2026-11-25). Both owned modules are kept for that.

## Button PCB: which shifter (decide after step 2)

| Faceplate finding | Use | Label |
|---|---|---|
| Buttons are plain switches / resistor ladder / LEDs (no active logic once the main board is gone) | No shifter: power the button PCB at 3.3 V, ESP32 pull-ups or ADC ladder; LEDs ≤ 10 mA per GPIO | [I] |
| 5 V push-pull outputs → ESP32 | SN74LVC245A at VCC = 3.3 V (inputs accept up to 5.5 V) [S] [datasheet](https://www.ti.com/lit/ds/symlink/sn74lvc245a.pdf) | [S] |
| ESP32 3.3 V → 5 V CMOS inputs | SN74AHCT125 at VCC = 5 V (4.5-5.5 V), TTL input VIH = 2.0 V [S] [datasheet](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf) | [S] |
| Bidirectional push-pull only, no pull-ups | TXB0108: any external pull-up/down must be > 50 kΩ; push-pull CMOS only [S] [datasheet](https://www.ti.com/lit/ds/symlink/txb0108.pdf) | [S] |
| I2C / open-drain | BSS138 per line (onsemi: VDS 50 V, VGS(th) 0.8-1.5 V, ID 0.22 A) + pull-ups each side [S] [datasheet](https://www.onsemi.com/pdf/datasheet/bss138-d.pdf) | [S] |
| Open-drain at ≤ 1.2 Mbps with weak loads | TXS0108E acceptable | [S] |
| 5 V faceplate lines with the ESP32 as the only driver (post-gutting bench test, final build) | TXS0108E acceptable, within the limits above (short wires, strong lows) | [stated, owner 2026-11-25] / [S] limits |

## Status

Two modules, headers being soldered (2026-11-24). **Kept** for driving 5 V faceplate lines after gutting (owner, 2026-11-25); **not** used for probing. On the final PCB, use the part from the table above (TXS0108E / LVC245A / AHCT125 / TXB0108 / BSS138 / none), depending on what the faceplate needs.
