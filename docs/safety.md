# Safety rules

[Index](INDEX.md) · See also: [Working conventions](conventions.md)

These safety rules apply to every phase of the build.

## Car and wiring

1. **Never touch yellow connectors.** They are airbag (SRS) wiring. Before working near airbag-adjacent areas, disconnect the battery and wait (exact wait: check the Ford manual) `[U]`.
2. **Have the radio unlock code (`6701` for serial `V014474`, confirmed `2026-11-25 [M]`) ready before disconnecting the battery** or unplugging the radio. Mk4 radios lock after power loss `[S]`. Battery disconnect also resets the clock and one-touch window memory `[U]`.
3. **Photograph everything before unplugging it.**
4. Do not pierce wire insulation or force probes into connector sockets. If a probe tip does not slide in lightly, touch the back of the terminal from the wire side or use a mating connector. Quadlock Block A (`A9/A10`, `A15`) uses **2.8 mm sockets**: use terminals that fit properly without spreading the receptacle contacts.
5. Fuse every power tap at its source and use automotive-grade wire. (A passive CAN-only tap at `A9/A10` with the ESP32 powered over USB from a battery-powered laptop involves no 12 V lead.) High-power external amplifiers must draw power from the battery through their own dedicated fuse, never through the radio's Quadlock harness.
6. Keep the stock radio and vehicle harness unmodified so the factory head unit can be plugged back in within minutes.
7. Never probe ABS/ESP or immobiliser wiring.
8. The factory Bluetooth / Sound & Connect module bracket sits **directly in front of the passenger airbag**, and the glovebox area contains the yellow passenger-airbag-deactivation connector `[S, MK4-Wiki` [SRM module](https://mk4-wiki.denkdose.de/artikel/sound_connect/sc_modul)`, ` [Handschuhfach](https://mk4-wiki.denkdose.de/artikel/handschuhfach/komponenten)`]`. Inspect that area visually only.
9. Keep Quadlock **`A13` grounded** whenever a replacement unit is plugged in: it is the BCM radio anti-theft sense line, grounded inside the stock radio `[S, community,` [Quadlock pinout](car/quadlock-pinout.md#block-a-16-pins-black)`]`.

## Multimeter

1. Voltage measurements: set the dial to `DC V`, plug the red lead into the **`V/Ω` socket** (never the `10 A` or `mA` current sockets), and clip the black lead to a bare metal chassis bolt.
2. **Probe one pin at a time.** Never let a probe tip bridge two adjacent pins.
3. Measure resistance only with the circuit unpowered (battery disconnected or connector unplugged). Never use resistance mode on a live pin.
4. Record the multimeter model, its `V/Ω`-jack CAT rating, and its internal fuse ratings in the [Measurement log](logs/measurement-log.md#session-log). The `mA`-jack fuse is typically rated around **`200 mA`** `[U]`: never measure vehicle sleep current on the `mA` jack until a preliminary reading on the `10 A` jack confirms the current has settled well below 200 mA.

## CAN bus

1. The radio resides on **MM-CAN at 125 kbps** (`Quadlock A9/A10`) `[S, community,` [CAN bus](car/can-bus.md#buses-and-where-the-radio-sits)`]`. MS-CAN (`OBD 3/11`) is a separate 125 kbps interior bus. **Never connect to or transmit on HS-CAN (`500 kbps`)**, which carries powertrain, ABS, and steering traffic.
2. Until in-car emulation Stage C, the ESP32 **operates strictly in listen-only mode** on the vehicle bus: the TWAI controller runs in `TWAI_MODE_LISTEN_ONLY` **and** the transceiver's `TXD/D` pin is **held at `3.3 V` in hardware** as an interlock: on the `SN65HVD230` probing module `D` is hard-wired to `3.3 V` (its internal pull-up is only ~100 kΩ `[S, TI SLOS346O]`), and on the Faceplate board the `TCAN1043H-Q1` `TXD` has a `10 kΩ` pull-up to `3.3 V` with jumper `JP1` to the ESP32 left open, so nothing can drive it dominant ([Faceplate board](hardware/faceplate-board.md)). Before connecting to the car, verify all four zero-transmit checks in [MM-CAN passive baseline](steps/01d-can-listen.md#zero-transmit-checks-completed-on-bench-2026-11-25). In listen-only mode, monitor bus health via `bus_err` and `state` rather than `rx_err` (which remains `0` by design in ESP-IDF v5.5.2 `[S]`).
3. From Stage C onward: fit a **hardware kill-switch jumper** on `TXD` (or transceiver enable) so transmission can be severed instantaneously. Transmit only frames recorded directly from this vehicle's stock radio, at their recorded rates, on MM-CAN only, and log every transmitted frame.
4. **Never add a 120 Ω termination resistor to the vehicle bus.** The stock radio contains no terminator `[S]`; MM-CAN is already terminated in the vehicle harness (~60 Ω across `A9/A10`). Remove or disable any 120 Ω terminator (`R2`) on the CAN transceiver module used in the car.
5. An incorrect bitrate in normal mode would emit error frames and disrupt the bus, whereas listen-only mode never transmits ACK bits or error flags.
6. Never reprogram the instrument cluster, BCM/GEM, or any other vehicle module. No FORScan writes and no UDS write, flash, or security-access services.
7. Stop immediately on any new dashboard warning lamp, cluster message, or fault code: unplug the ESP32 first, then refit the stock radio.
8. Bench tests that transmit CAN frames (two-node soak tests and Stage B fake-cluster rehearsals) run strictly on an isolated desk bus with no vehicle connection.
9. **Never use the ESP32 TWAI errata "dummy frame" workaround on the car.** ESP32 silicon errata 3.13.5 lists transmitting a dummy frame as one option `[S,` [ESP32 errata](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/)`]`, whereas ESP-IDF's `CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID` resets the peripheral internally with zero bus transmission `[S, ESP-IDF` [Kconfig.twai](https://github.com/espressif/esp-idf/blob/release/v5.4/components/driver/twai/Kconfig.twai)`]`.
10. **Never transmit to a sleeping bus.** The BCM wakes on CAN activity `[S, community]`; as soon as MM-CAN traffic stops, the ESP32 must go completely silent ([Power](hardware/power.md#wake-and-sleep)).

## Power

1. During passive probing, the ESP32 is powered over USB from a laptop running **on battery** (unplugged from mains AC), with ESP32 `GND` tied to vehicle ground.
2. Never connect 12 V nets to the ESP32, the breadboard, or any logic-level capture pin. Keep 12 V off the breadboard completely. Measure every pin's DC voltage with a multimeter before attaching any logic wire. ESP32 GPIOs accept at most `VDD + 0.3 V ≈ 3.6 V` and are **not 5 V tolerant** `[S, ESP32 datasheet v5.3]`.
3. `LM2596`-class buck converters are rated to only `40 V` operating (`45 V` absolute maximum `[S, TI]`) and are **not load-dump safe**. An `SMBJ33A` TVS diode clamps at `53.3 V` at `11.3 A` `[S, Vishay]`, exceeding a 40 V converter's limit. For permanent vehicle installation, use a `60 V`-rated buck converter (`LM2576HV-ADJ`: `60 V` operating, `63 V` absolute maximum `[S]`) behind an `SMBJ33A` or `SM8S33A` TVS diode. **Never** place a TVS diode with a breakdown voltage below `35 V` on the main 12 V input, as it would absorb the alternator's centrally clamped load-dump energy `[S, ADI]` ([Power](hardware/power.md#component-rules)).
4. Verify a buck converter's output voltage with a multimeter before connecting downstream loads.
5. Bench power supply: current-limited (start at `1 A`) and set to at most `16 V` (ISO 16750-2 normal operating maximum `[S]`).
6. External high-power subwoofer amplifiers must not run from `Quadlock A15` (`1.5 mm²`, BCM fuse `F21` 15 A, shared with the Bluetooth module `[S, community]`); they require a dedicated fused feed from the battery.
7. **Tapping a live faceplate line** (radio powered): classify every pin with a multimeter first; tap `≤ 3.3 V` lines through a `1–10 kΩ` series resistor and `5 V` lines through a `10 kΩ / 20 kΩ` voltage divider; never connect to any rail above `6 V` (`J1-5` is `~12 V`); **power the ESP32 before connecting the tap harness**; and never use an active `TXS0108E` level shifter as a passive tap ([Level shifters](hardware/level-shifters.md#not-for-tapping-a-live-link)).

## When to stop

- `12 V` appears where `0 V` was expected (or vice versa)
- A probe tip slips and bridges two pins
- Any new dashboard warning lamp or cluster message appears
- Any component smells hot or warms up unexpectedly
- A probe tip requires force to enter a connector cavity

**Recovery sequence:** Unplug the ESP32, reconnect the stock radio Quadlock plug, reconnect the vehicle battery if it was disconnected, enter radio unlock code `6701`, and verify that the instrument cluster is clear.
