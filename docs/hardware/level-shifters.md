# Level shifters (TXS0108E)

[Index](../INDEX.md) · See also: [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md) · [Baseboard](baseboard-pcb.md)

## When needed (Measured 2026-11-27/28: 4 I²C lines are 4.9 V, rotary dial & IRQ are 3.3 V [M])

**Bench update 2026-11-30 `[M]`:** with the main board unplugged and `J1-3` fed `3.3 V` from the ESP32, an open-circuit check of `J1-9..12` read at most `3.3 V`, and the faceplate ran correctly with the ESP32 GPIOs wired straight to `J1` using internal pull-ups. The `4.9 V` figures below came from pull-ups on the stock main board. So no level shifters are needed while the ESP32 powers `IC1` at `3.3 V`. **Decided `2026-12-01`: no level shifters on the Faceplate board.** The Faceplate board feeds `J1-3` with `3.3 V`, so `IC1` and the display lines run at `3.3 V` and connect straight to the ESP32. The text below is kept for the passive-tapping rules and as background on the earlier plan.

ESP32 pins are 3.3 V and **not 5 V tolerant**: max input VDD + 0.3 V ≈ 3.6 V [S] ESP32 datasheet v5.3 Table 5-3 ([ESP32](esp32.md#electrical-limits-esp32-d0wd-v3)).

**Measured on this car's Ford 6000CD faceplate `J1` connector (2026-11-27/28 [M], [Faceplate log](../logs/faceplate-log.md#connector-j1-pin-table)):**
- **4 bidirectional I²C lines idle at `4.9 V` when driven by the stock main board:**
  - Display I²C (`~125 kHz`, addr `0x70`): **`J1-11 (SDA)`** and **`J1-12 (SCL)`** (`150 Ω` series to display pads 5/4).
  - Faceplate `IC1` I²C (`~2.4 kHz`, addr `0x40`): **`J1-9 (SDA)`** and **`J1-10 (SCL)`** (`150 Ω` series to `IC1` pins 2/12).
  - *(Plus `J1-4` = `4.3 V` steady HIGH, `0 edges` across all captures).*
- **4 signal lines are already `3.1–3.3 V` and need NO 5 V level shifter:**
  - **`J1-13 (Orange, IC1 IRQ)`** = **`3.3 V`** active-LOW input to `IC1 pin 1` via `1 kΩ` [M].
  - **`J1-6 (Green, Rotary Encoder A)`**, **`J1-7 (Red, Rotary Encoder B)`**, and **`J1-8 (Red-up, Rotary Push [I])`** = passive mechanical switch contacts to GND (`3.07 V` weak pull-ups on the stock main board) [M].

The four `4.9 V` I²C lines (`J1-9, 10, 11, 12`) were only at `4.9 V` because of pull-ups on the stock main board. The earlier plan put BSS138 shifters on them; the bench showed `3.3 V` pull-ups are enough once the ESP32 powers `IC1` from `J1-3`, so the Faceplate board uses no shifters.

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
- For open-drain or strongly pulled faceplate lines, verify signal integrity on the bench using the ESP32 16-channel DMA logic sampler (`probe/sampler`).

## Not for tapping a live link

**Never use an active `TXS0108E` level shifter to passively tap (sniff) a live link while the stock radio is driving it**, whether on the bench or in the vehicle. From the TI `TXS0108E` datasheet `[S]` above:
- **Internal pull-ups** on every `A` and `B` pin (`4 kΩ` when high / `40 kΩ` when low) load the stock radio's lines and alter idle voltages on open-drain, tri-stated, or weakly pulled lines.
- **One-shot edge accelerators actively drive** both sides on every transition, fighting the radio's drivers and risking ringing on ribbon cables.
- **Auto-direction sensing** translates any accidentally driven ESP32 pin straight onto the radio's bus.
- **`VIL` maximum of `0.15 V`** can miss resistive or open-drain lows (such as the `150 Ω` / `1 kΩ` series resistors on `J1`).

**For passive signal tapping, use passive resistors instead:** a **`1–10 kΩ` series resistor** for `≤ 3.3 V` signals (`J1-13 IRQ` and `J1-6/7` rotary encoder) and a **`10 kΩ / 20 kΩ` voltage divider** (`10 kΩ` series, `20 kΩ` to `GND`, scaling `5 V` down to `3.33 V` with a high-impedance `30 kΩ` load) for `5 V` signals (`J1-9/10/11/12` and `J1-4`), always powering the ESP32 before connecting the tap harness ([Faceplate teardown and J1 protocol decode](../steps/02-bench-faceplate.md#3-passive-tapping-rules)).

**Where level shifters are used:** nowhere on the faceplate. With the stock main board unplugged, `ESP32 #2` drives `J1` directly at `3.3 V` on the bench and on the Faceplate board ([Bench faceplate and Bluetooth prototype](../steps/03-bench-emulation.md)). The only logic buffer in the system is the `SN74LVC125A` on Main board 1, which drives the `TAS5830` I²S and power-down inputs because those need a higher input-high level than the ESP32 guarantees ([Amplifier board](amplifier-board.md)).

## Faceplate `J1` level-shifting summary

| Faceplate `J1` signals | Voltage & electrical type `[M, 2026-11-27/28]` | Level-shifting interface to `ESP32 #2` (`3.3 V`) |
|---|---|---|
| **Display I²C (`J1-11 SDA`, `J1-12 SCL`, `~125 kHz` to `0x70` `PCF8576`)** | `4.9 V` open-drain I²C (`150 Ω` series `R181/R182` on faceplate) | **No level shifter:** direct to the ESP32 with `3.3 V` pull-ups, proven on the bench (52/52 ACKs) `[M, 2026-11-30]` |
| **Faceplate `IC1` I²C (`J1-9 SDA`, `J1-10 SCL`, `~2.4 kHz` 6-byte frames)** | `4.9 V` open-drain I²C (`150 Ω` series to `IC1` pins `2/12`, while `IC1 VDD` on `J1-3` runs at `3.07 V`!) | **No level shifter:** direct to the ESP32 with `3.3 V` pull-ups, since `IC1` itself runs from `3.3 V` on `J1-3` `[M, 2026-11-30]` |
| **Main board → `IC1` Interrupt (`J1-13 IRQ`)** | **`3.3 V` active-LOW** (`1 kΩ` series on faceplate to `IC1` pin 1) | **No level shifter needed** — drive directly from a `3.3 V` `ESP32 #2` GPIO (`GPIO 23`) via `1 kΩ` `[M]` |
| **Rotary Volume Knob (`J1-6 Phase A`, `J1-7 Phase B`, `J1-8 Push`)** | **Passive mechanical switch contacts to `GND`** (`3.07 V` weak pull-ups on the stock main board) | **No level shifter needed** — connect directly to `ESP32 #2` (`GPIO 34/35` `PCNT` + `GPIO 32`) with `10 kΩ` pull-ups to `3.3 V` `[M]` |
