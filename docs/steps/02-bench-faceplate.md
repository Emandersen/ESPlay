# Faceplate teardown and `J1` protocol decode

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [MM-CAN traffic capture](01e-y-harness-capture.md) · Next: [Bench faceplate and Bluetooth prototype](03-bench-emulation.md)

**Prerequisites:** Radio removed intact from the dash ([Vehicle inspection and radio removal](01a-look-and-remove.md)). Because the faceplate interface (`J1`) is internal to the radio and can be probed passively while the real car cluster wakes the radio in the dash cavity, this phase required no CAN transmission or bench wake replay.
**References:** [Faceplate and display](../car/faceplate-display.md) · [Faceplate log](../logs/faceplate-log.md) · [Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link) · [Pin plan](../firmware/pin-plan.md#faceplate-sampler-wiring) · [Baseboard and final PCB](../hardware/baseboard-pcb.md) · [Safety](../safety.md#power)

**Goal:** Reverse-engineer how the stock Ford 6000 CD faceplate (button PCB and red segmented LCD) communicates with the radio main board across its 14-pin `J1` connector so an ESP32 can drive the original red display, read all 25 buttons and the rotary encoder, and control the backlight PWM dimming. Also measure the internal dimensions of the radio cavity that will house the replacement 2-board PCBA stack.

## Tools and test rig

Multimeter (resistance, diode mode, and DC voltage), calipers/ruler, macro camera, Torx screwdrivers, an ESP32 development board flashed with `probe/sampler` (`ok-home/logic_analyzer` 16-channel DMA firmware), and a passive 4-wire `♀ ↔ ♀` Dupont probing harness built from seven `10 kΩ` resistors (two `10 kΩ / 20 kΩ` voltage dividers for 5 V lines, one `10 kΩ` inline resistor for 3.3 V lines, and one common ground return).

## 1. Unpowered teardown and continuity mapping (completed 2026-11-26 `[M]`)

- [x] Photographed the closed radio, then opened the chassis and photographed both sides of the main board (`Visteon VPAELF-14A608-AD / PWB17133`), the faceplate PCB (`IS3911AB02989` "Island Bezel Satin"), and the removable 6-pin display module (`VP7S7F-ASY105A-AB` / `MAJ050T001A`).
- [x] Measure the **radio cavity** and radio chassis dimensions (done roughly on `2026-12-01` `[M]`: stock main board about `179.1 × 144 mm` with three M3-size holes, case `100 mm` high inside, inner width about the board width; inner depth settled at about `142 mm` and rear-wall flatness still to check, see the [Measurement log](../logs/measurement-log.md#radio-case-and-stock-main-board-dimensions-2026-12-01-m)).
- [x] Mapped the **14-pin single-row SMD header (`J1`)** on the faceplate and the mating **14-wire grey ribbon cable** (red stripe = pin 1, straight-through from main board to `J1`).
- [x] Identified the faceplate microcontroller **`IC1` = Freescale `MC68HRC908JL3E`** (28-pin SOIC, 8-bit HC08 MCU with no hardware LCD driver) and mapped every `J1` pin and 6-pin display module pad using unpowered resistance (`200 Ω / 2 kΩ / 20 kΩ`) and diode-mode tests ([Faceplate log](../logs/faceplate-log.md#connector-j1-pin-table)).
- [x] Soldered male-ended Dupont tap leads onto the top side of faceplate header `J1` (pins 2–14) and verified all **39/39 continuity and neighbor-isolation checks** before reassembling the faceplate onto the radio.

## 2. Capture tool: ESP32 16-channel DMA logic analyzer (`probe/sampler`)

Instead of a standalone USB logic analyzer, an ESP32 running `probe/sampler` ([ok-home/logic_analyzer](https://github.com/ok-home/logic_analyzer) ESP-IDF component in 16-channel DMA mode, `chn=16`) and controlled by `probe/sampler/tools/live_dashboard.py` (`http://127.0.0.1:8765`) was used to capture raw 40,000-sample (`80,000-byte`) `.bin` waveforms over UART0 at `921600` baud.

| Property | Specification | Source |
|---|---|---|
| Target MCU | Classic ESP32 (`ESP32-D0WD-V3`) | `[S,` [ok-home/logic_analyzer](https://github.com/ok-home/logic_analyzer)`]` |
| Channels & sample rate | 16 channels (`chn=16`, 2 bytes/sample via `I2S0` DMA), sampled at `20 kHz` (2.0 s window), `200 kHz` (200 ms window), and `1 MHz` (40 ms window) | `[M, 2026-11-28]` |
| Buffer depth | 40,000 samples (`80,000 bytes` per `.bin` capture) | `[M, 2026-11-28]` |
| Host orchestration | `probe/sampler/tools/live_dashboard.py` web UI on port `8765` with interactive virtual 6000 CD faceplate, auto-trigger detection, and automatic archiving to `live_session.json` | `[M, 2026-11-28]` |

## 3. Passive tapping rules

ESP32 GPIOs accept at most `VDD + 0.3 V ≈ 3.6 V` and are not 5 V tolerant `[S, ESP32 datasheet v5.3]`.
- Measure every `J1` pin with a multimeter across all dimmer states before connecting any ESP32 pin.
- Never connect the `~12 V` backlight rail (`J1-5`) to any logic circuit.
- **3.3 V signals (`J1-13 IRQ`, `J1-6/7` rotary dial):** tap through a **`10 kΩ` series resistor** (`Orange` harness lead → `GPIO 25`).
- **5 V signals (`J1-11/12` Display I²C, `J1-9/10` `IC1` I²C, `J1-4` status):** tap through a **`10 kΩ` (series) / `20 kΩ` (to GND) voltage divider** (`Purple` Divider A → `GPIO 34`, `Yellow` Divider B → `GPIO 35`), which presents a high-impedance `~30 kΩ` load to the radio and scales `4.9 V` down to `3.27 V`.
- **Power the ESP32 from the battery-powered laptop before connecting the tap harness** so the radio never back-powers an unpowered ESP32 through its GPIO protection diodes.
- **Never use the `TXS0108E` level shifter to tap a live link:** its internal `4 kΩ / 40 kΩ` pull-ups, one-shot edge accelerators, and auto-direction sensing actively drive the tapped lines ([Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link)).

## 4. In-car powered `J1` measurements and 187 signal captures (completed 2026-11-27/28 `[M]`)

With the radio resting at the mouth of the dash cavity and plugged into the car-side Quadlock harness (woken naturally by the real instrument cluster with zero CAN transmission), the `J1` interface was characterized in two stages:

1. **In-car DC voltage classification (`2026-11-27 [M]`):**
   - `J1-1, 2, 14 (Black)` = `0 V` common ground (shared with the radio's metal chassis).
   - `J1-3 (Purple)` = `3.07 V` steady across all 3 dimmer states (`IC1` VDD supply).
   - `J1-5 (Grey)` = `12.05 V` (lights off) / `11.49 V` (lights on, dim max) / `11.55 V` (lights on, dim min) (`~12 V` LED backlight power rail).
   - `J1-6 (Green)` & `J1-7 (Red)` = `3.06–3.09 V` steady open-circuit (`3.07 V` weak main-board pull-ups for the rotary volume encoder).
   - `J1-11 (Blue)` & `J1-12 (Blue-up)` = `4.9 V` idle, fluctuating on the multimeter during button or dial activity (5 V display I²C bus).
   - `J1-9 (White)` & `J1-10 (Yellow)` = `4.9 V` idle (5 V `IC1` I²C bus); `J1-4 (Brown)` = `4.3 V` steady HIGH.
   - `J1-13 (Orange)` = `3.3 V` idle (active-LOW interrupt line from main board to `IC1` pin 1).
2. **In-car 16-channel DMA logic analyzer session (`2026-11-28 [M]`, 187 captures archived in `captures/faceplate_j1_2026-11-28/`):**
   - **Display Module Bus (`J1-11 SDA`, `J1-12 SCL`):** `~125 kHz` I²C (`4.9 V`), 52 bytes/frame (`469` clock pulses = `938` edges, `~3.75 ms`) to slave address `0x70` (NXP `PCF8576`-class universal 40×4 LCD segment driver inside the 6-pin display module): fixed 12-byte command header `70-80-C8-80-00-80-E0-80-F8-80-F0-40` + 40-byte segment RAM payload (12× 14-segment alphanumeric characters (corrected from 11 on 2026-11-30) + 4-digit 7-segment clock + status icons).
   - **Faceplate `IC1` Bus (`J1-9 SDA`, `J1-10 SCL` at `4.9 V`, `J1-13 IRQ` active-LOW at `3.3 V`):** `~2.4 kHz` software I²C, 6-byte frames (`55` clock pulses = `110` edges, `~22.5 ms`) with 8-bit sum checksum `Chk = (Byte1+Byte2+Byte3+Byte4)&0xFF`. All 24 matrix buttons mapped to unique one-hot bits in `80-40-<B0>-<B1>-<B2>-<Chk>`, `EJECT` = `80-43-00-00-00-43`, button release = `80-40-00-00-00-40`, periodic `IC1` heartbeat = `80-22-07-02-08-33`; main board pulls `J1-13 (IRQ)` LOW `~300 µs` before START and sends key ACK `81-70-00-00-00-70` and illumination/power state `81-50-<BtnPWM>-<DispPWM>-<State>-<Chk>` (byte 2 = button LEDs, byte 3 = red LCD `[M, 2026-11-30]`; `0x1F` = ON, `0x13` = OFF/standby). `J1-4 (Brown)` stayed steady HIGH (`0 edges`).
   - **Rotary Volume Knob (`J1-6 Green`, `J1-7 Red`, `J1-8 Red-up`):** Direct mechanical quadrature encoder Phase A (`J1-6`) and Phase B (`J1-7`) switching to GND (`3.07 V` weak pull-ups, bypassing `IC1`) `[M]`, with the push switch (`ON/OFF`) on `J1-8` `[I]`.

Full protocol tables and capture breakdowns are documented in the [Faceplate log](../logs/faceplate-log.md) and [faceplate-status.html](../../faceplate-status.html).

## Exit criteria

Faceplate `J1` pinout, DC voltage levels, display module driver architecture, and complete I²C/quadrature protocols verified from live captures (`2026-11-28 [M]`). Radio cavity dimensions were measured roughly on `2026-12-01`, and the stock main board remains intact until the Phase 3 MM-CAN traffic capture is finished.
