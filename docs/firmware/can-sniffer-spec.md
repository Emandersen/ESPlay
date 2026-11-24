# CAN sniffer firmware (spec; in progress in `probe/sniffer/`)

[Index](../INDEX.md) · Needed for [step 1D](../steps/01d-can-listen.md) and [1E](../steps/01e-y-harness-capture.md) · See also: [CAN bus](../car/can-bus.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Pin plan](pin-plan.md) · [CAN capture log](../logs/can-capture-log.md)

> **Safety:** this firmware must never be able to transmit. Never HS-CAN. Full rules: [Safety](../safety.md#can-bus).

Written in ESP-IDF ([F17](../decisions.md#made)).

## Hard requirements

1. TWAI in **`TWAI_MODE_LISTEN_ONLY`**. No code path that calls `twai_transmit()`; no normal mode. A compile-time check (e.g. `static_assert`) or a build without transmit code.
2. Bitrate **125 kbps** (the radio's MM-CAN, [CAN bus](../car/can-bus.md#buses-and-where-the-radio-sits)) (`TWAI_TIMING_CONFIG_125KBITS()`), accept-all filter, 11-bit and 29-bit IDs.
3. Pins per the [Pin plan](pin-plan.md#probing-wiring-sniffer): RX **GPIO33** (probe rig), TX GPIO27 configured (the driver needs one) but the wire is not connected.
4. Large RX queue (e.g. 256+ frames); report dropped frames and RX overrun counts.
5. Report TWAI state and error counters every second (bus-off should never happen in listen-only; if errors climb, the bitrate or wiring is wrong: stop).
6. Print a banner at boot that states listen-only mode (checked in [step 1D](../steps/01d-can-listen.md#tasks)).
7. Build with `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM=y` (classic ESP32 erratum: listen-only can otherwise send dominant error-frame bits) [S, ESP-IDF v5.5.2 `driver/twai/Kconfig.twai`]. The build must fail if it is off.
8. Keep `CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID=y` (errata 3.13.5; ESP-IDF resets the peripheral, no transmission) [S]. **Never** implement the errata's "dummy frame" workaround: it transmits ([Safety](../safety.md#can-bus)).

## Output format (serial over the devkit's CH340, 921600 baud, one line per frame)

```
t_us,id_hex,ext,dlc,data_hex
1234567,2D5,0,8,0010000000000000
```

Plus a status line every second, prefixed `#`:

```
# t=12.0s frames=1534 drop=0 rx_err=0 state=RUNNING ids=23
```

Also a key-press marker: any character typed on the serial console is logged as `# MARK <char> t_us=...`, so actions can be timestamped from the laptop (press `1` for "volume up", etc.).

## Optional on-device summary mode

Toggle with a serial command: prints a table per ID (count, average period ms, last payload, which bytes changed since the last print). Useful in the car without a laptop script.

## Laptop side

A small Python script (pyserial) writes each recording to `captures/YYYYMMDD_HHMM_label/frames.csv` plus `meta.md` (step, ignition state, radio plugged or not, actions with marks). Template: [CAN capture log](../logs/can-capture-log.md). Analysis (rates, diffs between recordings, ISO-TP detection) runs offline on those files.

## Bench test before the car

Test on the bench with the two CAN modules and the two ESP32 boards: one board as a **bench-only** sender, 120 Ω at each end of the bench bus ([step 0](../steps/00-desk-prep.md)). **Never put the sending test firmware near the car.** (Bench transmit before stage C is allowed on the isolated desk bus: [F19](../decisions.md#made).) The desk sender lives in `probe/` ([Working conventions](../conventions.md#project-file-layout-outside-docs)).

## Later firmware versions

The emulation firmware reuses this receive path and adds transmit of recorded frames only, behind a runtime "armed" flag **and** the hardware kill-switch jumper. See [Convers+ emulation](../emulation/convers-plus-emulation.md#rules).
