# Desk prep, parts and tools

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Next: [Vehicle inspection and radio removal](01a-look-and-remove.md)

**Prerequisites:** None.
**References:** [Inventory](../hardware/inventory.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Level shifters](../hardware/level-shifters.md) · [CAN sniffer spec](../firmware/can-sniffer-spec.md) · [Safety](../safety.md)

**Goal:** Prepare and bench-test all passive probing hardware, firmware, and safety interlocks before connecting anything to the vehicle.

## Tasks

- [x] **Radio unlock code (`6701`):** Read serial **`V014474`** from the preset `1+6` diagnostic screen and casing labels on 2026-11-25, obtained unlock code **`6701`**, and verified it working on the radio `[M]`.
- [ ] *(Optional)* Locate the fuse diagrams in the vehicle manual. Community facelift tables `[S, community]` identify **BCM (passenger junction box) fuse `F21` (15 A)** as the radio and Bluetooth module supply, whereas `F6` is the rain sensor, engine-bay `F43` feeds DAB/BVC, and rear-box `FC9` (20 A) / `FC10` (10 A) apply only to Premium Sound System or Sony configurations ([Radio variants and amp](../car/radio-variants-and-amp.md#fuses)).
- [x] **Verify ESP32 dev-board pin counts and MAC addresses:** Both boards are `ESP32-D0WD-V3` rev v3.0 modules with 4 MB flash and CH340 USB-serial bridges (`2026-11-24/25 [M]`): (Header correction 2026-12-01: the micro-USB board is 38-pin and the ZAVE board 30-pin, see [ESP32](../hardware/esp32.md#boards-in-hand).)
  - Older micro-USB CH340 board: MAC `c8:f0:9e:30:5b:00`
  - USB-C ZAVE CH340C board: MAC `40:22:d8:ff:43:50`
  - Both boards run any of the probing firmware; on the prototype PCBs the micro-USB board is ESP32 #1 and the ZAVE board ESP32 #2.
- [x] **Order probing components** (ordered 2026-11-16 and received; see [Inventory](../hardware/inventory.md)).
- [x] **Solder headers** on the `SN65HVD230` CAN transceiver modules (pins-up for Dupont wiring) and `TXS0108E` level-shifter modules.
- [x] **Remove the 120 Ω terminator (`R2`) from the vehicle CAN module (`"CAR"`):** Both `SN65HVD230` boards shipped with `R2` (120 Ω across `CANH` and `CANL`) and `R1` (10 kΩ `Rs` → GND). Desoldered `R2` from the `"CAR"` module on 2026-11-25 so it never loads the vehicle's already-terminated MM-CAN bus, and kept `R2` on the `"BENCH"` module for desk-bus testing ([CAN transceiver](../hardware/can-transceiver.md#termination-resistor-check-before-use)).
- [x] **Verify both ESP32 boards flash and log over UART0** (tested 2026-11-24).
- [x] **Build and soak-test the listen-only CAN sniffer (`probe/sniffer/`) and desk sender (`probe/desk-sender/`):** Tested on the isolated desk bus with the two ESP32 boards and two `SN65HVD230` modules (`2026-11-24 [M]`), passing a **1-hour saturated-bus soak test with 2,038,216 frames and 0 lost or corrupted frames** ([CAN sniffer spec](../firmware/can-sniffer-spec.md#bench-validation--1-hour-soak-test-2026-11-2425-m)). **Never bring the `probe/desk-sender` transmit firmware near the car.**
- [x] **Re-verify the `"CAR"` CAN module after removing `R2`:** Ran `probe/tools/desk-check.sh 60 noR2` on 2026-11-25, capturing **33,361 frames with 0 lost frames and 0 bus errors**.
- [x] **Establish passive faceplate tapping rules (`2026-11-25`):** Active `TXS0108E` level shifters are never used to tap a live link; live faceplate lines are tapped through a passive `10 kΩ` series resistor (for `≤ 3.3 V` signals) or a `10 kΩ / 20 kΩ` voltage divider (for `5 V` signals) with the ESP32 powered first ([Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link)).
- [x] **Complete four-layer zero-transmit verification (`2026-11-25`)** prior to [MM-CAN passive baseline](01d-can-listen.md#zero-transmit-checks-completed-on-bench-2026-11-25): verified compile-time transmit guards and `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM=y` in `probe/sniffer`, tied the `"CAR"` transceiver's `D/CTX` pin to `3.3 V`, and confirmed via the desk-bus ACK-error test that a normal-mode sender sees no ACK from the listen-only sniffer.
- [x] **Build the 16-channel DMA faceplate logic sampler (`probe/sampler`, `2026-11-26`)** and interactive capture dashboard (`probe/sampler/tools/live_dashboard.py`, `2026-11-28`), used in-car on 2026-11-28 to capture all 187 `J1` waveforms.
- [ ] Record the multimeter model, CAT rating, and internal fuse ratings (`~200 mA` on the mA jack `[U]`) in the [Measurement log](../logs/measurement-log.md#session-log).

## Exit criteria

Radio unlock code verified; listen-only CAN sniffer flashed and soak-tested; zero-transmit hardware and firmware checks passed; `"CAR"` CAN transceiver terminator removed; and 16-channel DMA logic sampler ready.
