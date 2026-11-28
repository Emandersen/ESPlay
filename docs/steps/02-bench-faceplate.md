# Step 2: Bench work: faceplate teardown and protocol

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1E](01e-y-harness-capture.md) · Next: [Step 3](03-bench-emulation.md)

**Depends on:** only [Step 1A](01a-look-and-remove.md) (radio out intact) for the **unpowered teardown** — under the faceplate-first order ([F21](../decisions.md#made)) this step runs **first**, no CAN needed. The dependency on [1D](01d-can-listen.md)/[1E](01e-y-harness-capture.md) applies **only to the powered bench session, and only on fork (b)** of the G1 decision ([D3](../decisions.md#open)): if the display is driven by raw segment lines from the main board, waking the whole radio to sniff the live drive needs this car's captured wake frames ([Q23](../open-questions.md#questions)). **On fork (a)** — a driver/key-scan IC on the faceplate — the ESP32 drives it directly at 3.3 V and **no CAN is needed at all**. The unpowered teardown (below) resolves which fork.
**Uses:** [Faceplate and display](../car/faceplate-display.md) · [Faceplate log](../logs/faceplate-log.md) · [Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link) · [Pin plan](../firmware/pin-plan.md#faceplate-sampler-wiring-step-2) · [Baseboard](../hardware/baseboard-pcb.md#where-it-lives) · [Decisions](../decisions.md#open) (D3, [F20](../decisions.md#made)) · [Safety](../safety.md#power)

**Goal:** find out how the faceplate (button PCB) talks to the radio main board (decision D3), and decode the **stock display's** protocol from captures of the live link, so the ESP32 can drive the original red display ([F20](../decisions.md#made): a must, no TFT). Also measure the radio cavity the new build will sit in ([F18](../decisions.md#made), [Q30](../open-questions.md#questions)). Only the button PCB is kept; everything else in the radio is removed, **but only after the powered bench session below** ([checklist](roadmap.md#complete-before-gutting-one-shot-checklist)).

**Order (owner, 2026-11-25):** (1) in the car, radio fitted: the full CAN capture ([1E](01e-y-harness-capture.md)), which yields this car's wake frames; (2) remove the radio intact; (3) on the bench: power it, wake it with a desk-bus replay of those frames, sniff the faceplate; (4) only then gut the radio. The faceplate link is internal to the radio, so the car adds nothing to it; only CAN/Convers+ behaviour needs the car.

## Needs

Bench supply with current limit (still to buy, [Inventory](../hardware/inventory.md#still-to-buy)), multimeter, calipers or ruler, phone camera with macro, small screwdrivers (Torx T6/T8 on Sony fronts [S, community]). Both ESP32 devkits: the desk node (with the "BENCH" module + 120 Ω) replays wake frames; one ESP32 runs the sampler ([Capture tool](#capture-tool-q29)). Resistor kit: 1-2.2 kΩ series resistors, 10k/20k dividers, 2× 120 Ω. Desktop with PulseView/sigrok. No FFC breakout boards and no fuses are bought for this step (owner, 2026-11-25).

## Unpowered teardown (bench)

- [ ] Photograph the radio closed, then open it. Photograph every board, both sides. Compare with the Galaxy 6000CD teardown (TMS470 main MCU, ~26-contact board-edge receptacle, connector/power board above the Quadlock) [S/I] ([Faceplate and display](../car/faceplate-display.md#radio-internals-leads-from-a-related-unit)).
- [ ] Measure the **radio cavity** and the radio case: width, height, depth, cage tabs and mounting points, usable space behind the faceplate ([Q30](../open-questions.md#questions)). Lead: 172 × 98 mm flush-fit opening, 103 mm cage [S, snippet].
- [ ] Separate the faceplate; photograph the connector, flex/ribbon and the mating connector.
- [ ] **Ribbon pin count and pitch** ([Q19](../open-questions.md#questions)): count contacts N, measure the span with calipers; pitch = span / (N − 1). Typical 0.5 / 1.0 / 1.25 mm [I]. Note removable FFC (stiffener, latching ZIF) or soldered, and whether contacts are on the same side at both ends (type A) or opposite (type B).
- [ ] Chips on the faceplate (angled light for worn markings) ([Q20](../open-questions.md#questions)): an MCU, an LCD driver with key scan (LC75xxx class, e.g. LC75806PT [S, [datasheet](https://datasheetspdf.com/datasheet/LC75806PT.html)]), a VFD driver, or only passives. LCD or VFD; segmented or dot-matrix ([K11](../open-questions.md#conflicts-between-sources)).
- [ ] Continuity map (multimeter only) [I]: **ground pins** (continuity to large copper / connector shell / LED cathode commons); **buttons** (hold one key: a pin pair going ~0 Ω = matrix, a resistance step on one pin = ladder; no connector pin changes = keys go to a chip on the faceplate, i.e. a serial link); **encoder vs pot** (encoder toggles open/closed on two pins in a repeating 4-step pattern per detent; a pot changes smoothly); **LEDs** (diode test per pin vs ground; green LEDs may glow faintly). Fill the [Faceplate log](../logs/faceplate-log.md#connector-pin-table).
- [ ] Decide how to reach the ribbon lines while powered: with no FFC breakouts, solder thin wires (30 AWG) to test pads or vias on the faceplate PCB **with the radio unpowered**, tape them down, then power up [I]. Check each wire end-to-end with the meter before powering.

## Powered bench session (before gutting)

> One-shot: the main board is still needed. Never connect 12 V nets to any ESP32. ESP32s run from USB.

1. [ ] **Power** the complete radio: **A15 = +12 V**, **A12 (+ A11) = GND**, 12-13.8 V, **current limit 1 A** first (2 A only if it trips, never removing the limit [I]), never above 16 V (ISO 16750-2 normal range max [S]). A13 open (the radio grounds it internally; a BCM-side input [S, W]); A14/A16 not used on the Mk4 [S, W]. Speakers unloaded is fine at low volume [I]; the amp diagnostics may mute open channels [S, W]. How the bench leads reach the radio's Quadlock header with no T-cable: [Q37](../open-questions.md#questions). Fuse on that lead: [K26](../open-questions.md#conflicts-between-sources). The stock radio's current draw is unknown [U]: note it.
2. [ ] **Wake by desk-bus replay.** The Galaxy 6000CD stays CAN-silent and only wakes if bus traffic is present **while it powers up**; it sleeps about 1 s after the bus goes quiet [S, GR, Galaxy 6000CD]. So a desk ESP32 replays this car's captured wake frames (IPC-origin 0x285 / 0x287 / 0x289 / 0x511 etc., at the recorded rates, from [1D](01d-can-listen.md)/[1E](01e-y-harness-capture.md)) on the **isolated desk bus** ([F19](../decisions.md#made)), then the radio is power-cycled so the traffic is there during its boot.
   - Only frames captured from **this** car; never GR's 0x100 or any forum ID ([ADMIN_RULES](../../ADMIN_RULES.md) 4).
   - Desk bus: "BENCH" module + 120 Ω, plus a second 120 Ω at the radio end (GR needed termination: "120 ohm across CANH/CANL (measured 124)") [S, GR]. Nothing on this bus connects to the car.
   - Needs a replay mode in `probe/desk-sender` (new code [I]).
   - **If this radio wakes without CAN, skip the replay** (open, [Q23](../open-questions.md#questions)).
3. [ ] **Classify every ribbon pin with the multimeter first** (DC V, black on radio ground, one pin at a time) [I]: 0 V / 3.3 V steady = supply or idle logic; a steady fraction (e.g. 1.1 / 2.2 V) on many pins = multiplexed raw LCD segment/common drive (driver on the main board; a DMM averages the AC drive); "flickering" 1-3 V = active data/clock; **5 V** = needs a divider; **8-14 V** = LED/backlight rail; **20-35 V** = VFD grid/anode: **never connect anything**. Backlight: LED-rail voltage at different dimming levels (may be PWM, read as a lower average). Write every pin into the [Faceplate log](../logs/faceplate-log.md#connector-pin-table) **before** attaching any ESP32 wire ([Q21](../open-questions.md#questions)).
4. [ ] **Attach sampler channels** per the [tapping rules](#tapping-rules-passive-only) (series resistor ≤ 3.3 V lines; 10k/20k divider for 5 V lines; ESP32 powered first). Capture: boot, every key, each knob, display text changes, dimming. If a UART is found, stream it with the ESP32 UART RX ([Q22](../open-questions.md#questions)).
5. [ ] **Optional:** replay this car's captured 0x287 (display dimming) and similar frames on the desk bus at different values to see the display react, and capture the faceplate lines while it does.
6. [ ] Note bus type, clock rate, voltage level, frame layout; save `.bin` / `.sr` files and list them in the [Faceplate log](../logs/faceplate-log.md#signal-captures).

## Capture tool (Q29)

Answered by the owner (2026-11-25, [Q29](../open-questions.md#questions)): an owned ESP32 as a sampler, with the **ok-home/logic_analyzer** ESP-IDF component (fits [F17](../decisions.md#made)), PulseView-compatible.

| Property | Value | Label |
|---|---|---|
| Chip | classic ESP32 (also S3/C3/P4) | [S, [ok-home README](https://github.com/ok-home/logic_analyzer)] |
| Channels / rate | 16 channels, up to 40 MHz (I2S0/I2S1, no free GPIO needed) | [S, same] |
| Depth | about 50 000 samples max on the ESP32, less if RAM is short | [S, same] |
| Interface | SUMP to PulseView ("Openbench Logic Sniffer & SUMP", 921600 baud), web UI .bin, or CLI → raw .bin import into PulseView; trigger on one channel, about 0.3 µs delay with a hi-level IRQ | [S, same] |
| Quirks | Press RUN twice in PulseView; 40-80 MHz can't be picked in PulseView; UART0 SUMP needs log level NONE. The CLI + .bin import is the stable route | [S, same] |

Other ESP32 samplers looked at: EUA/ESP32_LogicAnalyzer and the fbiego fork (20 MHz, 128k samples, but Arduino/PlatformIO, against F17) [S, [EUA](https://github.com/EUA/ESP32_LogicAnalyzer), [fbiego](https://github.com/fbiego/ESP32_LogicAnalyzer)]; Ebiroll/esp32_sigrok (10 kHz hard-coded: too slow) [S, [GitHub](https://github.com/Ebiroll/esp32_sigrok)].

**Option if the link is UART:** the ESP32's own **hardware UART RX** at the found baud gives unlimited-length streams; GR used exactly this on a 6000CD's live 57 600 baud link (input-only GPIO34/35) [S, GR §5.8]. Optional helper: ESP-IDF **RMT RX** to log edge timings of unknown protocols or the encoder [S, [ESP-IDF RMT](https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32/api-reference/peripherals/rmt.html)].

**Is it enough?** [I, from typical bus speeds]
- UART 57 600 baud: sample at 1 MHz (17 samples/bit), 50 ms window ≈ 290 bytes. For long streams use UART RX.
- I2C 100/400 kHz: 4 MHz sampling, 12.5 ms window; fine with a trigger.
- SPI / Sanyo-CCB-style LCD-driver link ≤ 1 MHz: 8-10 MHz sampling, 5-6 ms window; trigger on CE/CS.
- Raw multiplexed LCD segment lines are **not digital**: a sampler shows nonsense; recognise them with the multimeter (bench session, item 3).
- The window is short (RAM), so always set a trigger (CS/CE falling edge, or the first edge after a key press).

## Tapping rules (passive only)

ESP32 inputs take at most VDD + 0.3 V ≈ 3.6 V and are not 5 V tolerant [S, ESP32 datasheet v5.3].
- Measure every line first; connect only lines that read ≤ 3.3 V with no higher rail nearby.
- **1-2.2 kΩ series resistor at the tap end** of every channel (first in-car capture: **10 kΩ**, the only value on hand — still safe; may round off edges above a few hundred kHz [I], redo with 1 kΩ if captures look smeared) (limits current if a GPIO is mis-set as an output, and into the clamp diodes) [I].
- **5 V lines: divider 10 kΩ (series) / 20 kΩ (to GND)** → 3.33 V, 30 kΩ load, fine for push-pull lines up to a few hundred kHz [I]. Above 6 V: don't connect.
- **Power the ESP32 before connecting it** (and before or together with the radio); never connect to a live radio with the ESP32 off (back-powering through the clamp diodes) [I].
- Common ground: one short wire from the ESP32 GND to the radio ground near the ribbon.
- Inputs: prefer input-only GPIO34/35/36/39 plus ordinary GPIOs; avoid straps 0/2/5/12/15 and flash 6-11 ([Pin plan](../firmware/pin-plan.md#faceplate-sampler-wiring-step-2)).
- **Never the TXS0108E** for this: its pull-ups, edge accelerators and auto-direction load and drive the radio's lines ([Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link)).

## Fallback: in-car faceplate session

**Chosen as the primary route by the owner (2026-11-26)**: no bench supply and no CAN capture needed. Tap wires are soldered on **faceplate J1, top side** (pins 2-14, male-ended Dupont leads `♂`; map in the [Faceplate log](../logs/faceplate-log.md#j1-tap-wires-2026-11-26--4-wire-probing-harness-2026-11-28)). **In-car voltage check completed 2026-11-27 [M]:** J1-3 (`3.07 V`), J1-6 (`3.07–3.09 V`), J1-7 (`3.06–3.07 V`) are steady ~3.1 V rails across all 3 dimmer states; J1-5 (`12.05 V` lights off / `11.49 V` dim max / `11.55 V` dim min) is the ~12 V rail (never connect to ESP32); J1-8 tap wire detached before session [U]; radio metal frame confirmed same GND as J1-2 [M]. Five signal lines are 5 V-class (`J1-11, 12` = `4.9 V` and fluctuate on key/dial activity; `J1-4` = `4.3 V`; `J1-9, 10` = `4.9 V`) and require 10k/20k dividers; `J1-13` (`3.3 V`, IC1 IRQ) uses a 10 kΩ series resistor only. **2026-11-28 [M]:** a reusable **4-wire `♀ ↔ ♀` Dupont probing harness** (using 7 of the 9× `10 kΩ` resistors on hand: two `10k/20k` dividers `Purple` and `Yellow` with taped ESP32 `♀` ends = `19.6 kΩ` to GND and untaped J1 `♀` ends = `29.5–31 kΩ` to GND, one `10 kΩ` inline `Orange`, and one common `0 Ω` `Black` GND) was soldered and passed 9/9 desk ohm checks ([Faceplate log](../logs/faceplate-log.md#4-wire-soldered----probing-harness-2026-11-28-m)), allowing the taped ESP32 ends to stay on `GPIO 34` (`pin0`), `GPIO 35` (`pin1`), `GPIO 25` (`pin5`), and `GND` while the untaped J1 ends probed Display (`J1-11/12`), Keys/Dimmer (`J1-9/10`, `J1-4/9`), and Rotary Encoder (`J1-4/6/7`). **In-car signal capture session completed 2026-11-28 (189 captures across all 27 controls + dimmer sweep) [M]:**
- **Display bus (`J1-11 SDA`, `J1-12 SCL`):** `~125 kHz` I²C (`4.9 V`), 52 bytes/frame (`469` clock pulses = `938` edges) to slave address `0x70` (NXP `PCF8576`-class universal LCD segment driver inside the 6-pin module): fixed 12-byte command header `70-80-C8-80-00-80-E0-80-F8-80-F0-40` + 40-byte segment RAM payload (11× 14-segment alphanumeric characters + 4-digit 7-segment clock + status icons; resolves [K11](../open-questions.md#conflicts-between-sources)).
- **Faceplate `IC1` bus (`J1-9 SDA`, `J1-10 SCL` at `4.9 V`, `J1-13 IRQ` active-LOW at `3.3 V`):** `~2.4 kHz` software I²C, 6-byte frames (`55` clock pulses = `110` edges) with 8-bit sum checksum `Chk = (Byte1+Byte2+Byte3+Byte4)&0xFF`. All 24 matrix buttons mapped to unique one-hot bits in `80-40-<B0>-<B1>-<B2>-<Chk>`, `EJECT` = `80-43-00-00-00-43`, button release = `80-40-00-00-00-40`, periodic `IC1` heartbeat = `80-22-07-02-08-33`; main board pulls `J1-13 (IRQ)` LOW and sends key ACK `81-70-00-00-00-70` and illumination/power state `81-50-<DispPWM>-<BtnPWM>-<State>-<Chk>` (`0x1F` = ON, `0x13` = OFF/standby). `J1-4 (Brown)` stayed steady HIGH (`0 edges`).
- **Rotary volume knob (`J1-6 Green`, `J1-7 Red`, `J1-8 Red-up`):** direct mechanical quadrature encoder Phase A (`J1-6`) and Phase B (`J1-7`) to GND (`3.07 V` weak pull-ups, bypasses `IC1`) [M], with push switch (`ON/OFF`) on `J1-8` [I].
- **Resolves gating decision D3 → [F24](../decisions.md#made)** (one ESP32 drives J1 directly). Full tables in the [Faceplate log](../logs/faceplate-log.md#signal-captures-2026-11-28-in-car-j1-session--189-captures-m). **J1 is the complete faceplate interface** (owner, 2026-11-26): the ESP32 replaces the main board on J1, so it must reproduce (a) the **data** on 4, 9, 10, 11, 12, 13 (copy the protocols) and (b) the **power** the main board puts on 3 and 5-8 (same voltage, dimmed if the main board dims it). What happens inside the faceplate (e.g. display pad 6) does not need to be traced. Radio pulled out of the cavity but **still connected** to the car ([Q36](../open-questions.md#questions)), covers off, ignition on: the real cluster wakes it, so nothing is transmitted. Antennas are not needed.

## Exit criteria

Faceplate pinout, voltage levels, display type, driver location, protocol type, clock and frame layout documented from live captures; cavity measured. D3 decided and written into [Decisions](../decisions.md). Then, and only then, gut the radio.

## Safety

Never connect 12 V nets to the ESP32 or any capture tool. Check each line's voltage with the meter before attaching anything. Current limit on. Desk-bus transmit only on the isolated desk bus, only this car's frames ([F19](../decisions.md#made)). Keep the gutted main board bagged (EEPROM read and amp-IC ID can then wait [I]).
