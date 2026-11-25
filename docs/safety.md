# Safety rules

[Index](INDEX.md) · See also: [Working conventions](conventions.md) (agent rules)

These apply to every step. AI agents must also follow the [agent rules](conventions.md#rules-for-ai-agents).

## Car and wiring

1. **Never touch yellow connectors.** They are airbag (SRS) wiring. Before working near airbag-adjacent areas, disconnect the battery and wait (exact wait: check the Ford manual) [U].
2. **Have the radio code card before disconnecting the battery** or unplugging the radio. Mk4 radios lock after power loss [S]. Battery disconnect also resets the clock and some one-touch window memory [U].
3. **Photograph everything before unplugging it.**
4. Don't pierce wires. Don't force probes into connector sockets. If a probe tip doesn't slide in lightly, touch the back of the pin or stop. Quadlock block A (A9/A10, A15) uses **2.8 mm sockets**: use pins that fit snugly without forcing, and don't spread the socket.
5. Fuse every tap at its source. Use automotive wire. (This applies when a 12 V line is actually tapped. The CAN-only tap at A9/A10, with the ESP32 powered over USB from the laptop, involves no 12 V lead.) Secure the amp. Amp power comes from the battery on its own fuse, not through the radio plug.
6. Keep the stock radio and harness unmodified and re-fittable within minutes.
7. Never probe ABS/ESP or immobiliser wiring.
8. The factory BT/S&C module sits **directly in front of the passenger airbag**, and the glovebox area has the yellow passenger-airbag-deactivation connector [S, mk4-wiki [SRM module](https://mk4-wiki.denkdose.de/artikel/sound_connect/sc_modul), [Handschuhfach](https://mk4-wiki.denkdose.de/artikel/handschuhfach/komponenten)]. Inspect there visually only.
9. Keep Quadlock **A13 grounded** whenever a replacement unit is plugged in: it is the BCM radio anti-theft line, grounded inside the stock radio [S, community, [Quadlock pinout](car/quadlock-pinout.md#block-a-16-pins-black)].

## Multimeter

1. Volts: dial on DC V, red lead in the **V/Ω socket** (never the 10 A socket), black lead on a bare body bolt.
2. **One probe at a time.** Never let a tip bridge two pins.
3. Resistance only with the circuit unpowered (battery disconnected or plug unplugged). Never use ohms mode on a live pin.
4. Record the meter model, its V/Ω-jack CAT rating and its internal fuse values in the [Measurement log](logs/measurement-log.md#session-info) [I]. The test leads carry no fuse; the 10 A and mA jack fuses are inside the meter [U: meter model unknown]. The mA-jack fuse is about **200 mA** [U, owner from memory]: never take a current reading on the mA jack unless the current is known to be well below that; the red lead never sits in a current jack for volts.

## CAN bus

1. Radio is on **MM-CAN, 125 kbps** (Quadlock A9/A10, the only tap point used) [S, community, [CAN bus](car/can-bus.md#buses-and-where-the-radio-sits)]. MS-CAN (OBD 3/11) is a different 125 kbps bus. **Never transmit on HS-CAN (500 kbps)**; it carries engine, ABS, steering.
2. Until emulation stage C, the ESP32 **only listens** on the car: TWAI in listen-only mode **and** the transceiver's TXD/D pin **tied to 3.3 V** as a hardware guarantee (the internal pull-up is only ~100 kΩ, so tie it rather than leave it open [S, TI SLOS346O]). Rs is not used as a listen-only layer (owner, 2026-11-25). Before the car, pass the zero-transmit checks in [step 1D](steps/01d-can-listen.md#zero-transmit-checks-before-connecting-to-the-car) (code guards, errata fix, D/CTX at 3.3 V, desk-bus ACK-error test; done 2026-11-25). In listen-only, judge bus health by `bus_err` and `state`, not `rx_err` (always 0) [S, ESP-IDF v5.5.2].
3. From stage C on: a **hardware kill-switch jumper** on TXD (or the transceiver enable) so transmit can be cut instantly. Transmit only frames recorded from this car's stock radio, at recorded rates, on MM-CAN only. Log every frame sent.
4. **No extra 120 Ω termination.** The radio has no terminator [S]. On MM-CAN the cluster (IPC) is the gateway and holds both terminators [S, community, W bus diagram; I for the exact meaning]; the 2007.5 workshop manual says GEM and cluster for the combined MS/MM network [S] ([K10](open-questions.md#conflicts-between-sources)). Remove/disable any terminator on the CAN module.
5. Wrong bitrate on a live bus can disturb it even in normal mode; listen-only mode sends no ACKs and no error frames, so it can't.
6. Never reprogram the cluster, GEM/BCM or any module. No FORScan writes, no UDS write/flash/security services.
7. Stop on any new warning lamp, cluster message, or fault code. Unplug the ESP32 first, then refit the stock radio.
8. Bench tests that transmit (two-node bench bus, fake cluster) run only on an isolated bench bus, never near the car. This is allowed before stage C ([F19](decisions.md#made)).
9. **Never use the TWAI errata "dummy frame" workaround on the car.** ESP32 errata 3.13.5 lists "transmit a dummy frame" as one workaround [S, [ESP32 errata](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/)]. ESP-IDF's `CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID` resets the peripheral instead, with no transmission [S, ESP-IDF v5.3/v5.4 [Kconfig.twai](https://github.com/espressif/esp-idf/blob/release/v5.4/components/driver/twai/Kconfig.twai)]. Use only that.
10. **Never transmit to a sleeping bus.** The BCM wakes on any HS/MS frame [S, community]; once MM-CAN traffic has stopped, the ESP32 stays silent ([Power](hardware/power.md#wake-and-sleep)).

## Power

1. During probing the ESP32 runs from the laptop **on battery** (not on its charger), ESP32 ground tied to car body ground.
2. Never connect 12 V nets to the ESP32, the breadboard, or any logic-level capture tool. Keep 12 V off the breadboard entirely. Check each line's voltage with the meter before attaching anything to it. ESP32 GPIOs take at most VDD + 0.3 V ≈ 3.6 V and are **not 5 V tolerant** [S, ESP32 datasheet v5.3].
3. LM2596-class bucks are rated 40 V operating, 45 V abs max [S, TI], and are **not load-dump safe**. An SMBJ33A TVS clamps at 53.3 V at 11.3 A [S, Vishay], above that rating. For the permanent install use a 60 V-class buck (TPS54360: 60 V operating, 65 V abs max [S]) behind an SMBJ33A or SM8S33A. **Never** use a main-input TVS with breakdown below 35 V (it would absorb the alternator's load-dump energy [S, ADI]). See [Power](hardware/power.md#component-rules).
4. Set a buck's output with a multimeter before connecting anything to it.
5. Bench supply: current-limited, start at 1 A, and at most 16 V (ISO 16750-2 normal-range maximum [S]).
6. Aftermarket amps never run from A15 (1.5 mm², BCM F21 15 A, shared with the BT module [S, community]); they get their own fused battery feed.
7. **Tapping a live faceplate line** (radio powered): measure it first; ≤ 3.3 V lines through a 1-2.2 kΩ series resistor, 5 V lines through a 10k/20k divider, nothing above 6 V; **power the ESP32 before connecting it**; never tap through the TXS0108E ([Level shifters](hardware/level-shifters.md#not-for-tapping-a-live-link), [step 2](steps/02-bench-faceplate.md#tapping-rules-passive-only)) [I].

## When to stop and ask

- 12 V where 0 V was expected (or the reverse) on more than one pin
- a probe slips and touches two pins
- a new dash lamp or message appears
- anything smells hot, or a module gets warm
- you'd have to force a probe

**Undo order:** unplug the ESP32, refit the stock radio plug, reconnect the battery if it was disconnected, enter the radio code, check the dash.
