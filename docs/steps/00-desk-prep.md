# Step 0: Desk prep, parts and tools

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Next: [Step 1A](01a-look-and-remove.md)

**Depends on:** nothing.
**Uses:** [Inventory](../hardware/inventory.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Level shifters](../hardware/level-shifters.md) · [Sniffer spec](../firmware/can-sniffer-spec.md) · [Safety](../safety.md)

**Goal:** have everything needed for passive probing before touching the car.

## Tasks

- [ ] Find the **radio code card**: a wallet-sized "Keycode" card from the owner's-manual pack (manual wallet, service book, glovebox; sometimes a sticker in the manual). It shows the serial (M/V + 6 digits) and a 4-digit code [S, community]. Write the code in phone notes. Not found: read the serial first in [1A](01a-look-and-remove.md) A2b (presets 1+6) and get the code from a Ford dealer before anything is unplugged. ([Q2](../open-questions.md#questions))
- [ ] *(Optional, owner 2026-11-25: disconnecting the battery does the same job)* Owner's manual: find the fuse diagrams; note radio and amp fuses. Lead [S, community, FL tables]: **BCM (passenger junction box) F21 15 A** is the radio fuse, shared with the BT module; F6 is not audio; F43 (engine bay) is DAB/BVC; FC9 20 A (PSS amp) and FC10 10 A (Sony audio) in the rear box ([Radio variants and amp](../car/radio-variants-and-amp.md#fuses)). Read the fuse fitted at F21. ([Q16](../open-questions.md#questions))
- [x] Count the pins on the older ESP32 board (30 or 38). *(owner, 2026-11-25: 30 pins)* ([Q24](../open-questions.md#questions))
- [x] Plug in **one ESP32 board at a time**, read its MAC with esptool, and label the board (older vs ZAVE). ([Q34](../open-questions.md#questions)) *(2026-11-25: older = `c8:f0:9e:30:5b:00`, ZAVE = `40:22:d8:ff:43:50`)*
- [x] Order probing parts (2026-11-16, see [Inventory](../hardware/inventory.md))
- [ ] Solder headers on the SN65HVD230 modules (pins up) and TXS0108E modules. *(in progress 2026-11-24)*
- [ ] On each CAN module, measure CANH-CANL unpowered: about 120 Ω = terminator fitted. Remove it on the module for the car; label it "CAR, no term". ([Q25](../open-questions.md#questions)) See [CAN transceiver](../hardware/can-transceiver.md#termination-resistor-check-before-use)
- [ ] On each SN65HVD230 module also check **Rs (pin 8)**: broken out? Resistance Rs→GND unpowered (strong pull-down = high-speed default). Rs is not tied to 3V3 (Rs layer dropped, owner 2026-11-25). ([Q25](../open-questions.md#questions))
- [ ] Check the ESP32 boards' 3V3 rail feeds the module: SN65HVD230 draws 10-17 mA [S]; ESP32 3V3 pin within 3.0-3.6 V [S].
- [x] Check both ESP32 boards flash and show serial output (over the CH340). *(2026-11-24: both flashed with the sniffer / desk sender)*
- [x] Write and flash the listen-only sniffer ([spec](../firmware/can-sniffer-spec.md)); test on the bench with the two CAN modules and the two ESP32 boards (one sender on the bench only, 120 Ω at each end; desk transmit allowed, [F19](../decisions.md#made)). **Never put the sending test firmware near the car.** Firmware lives in `probe/sniffer/` and `probe/desk-sender/`. *(2026-11-24: passed, incl. a 1 h soak with 0 of 2,038,216 frames lost; [results](../firmware/can-sniffer-spec.md#bench-test-before-the-car))*
- [x] Before the car: remove R2 on the "CAR" module and re-run a short desk test (`probe/tools/desk-check.sh 60 noR2`). ([Q25](../open-questions.md#questions)) *(2026-11-25: removed; first run failed on a loose CANH/CANL lead, after reseating 33,361 frames, 0 lost, 0 bus errors. The desk bus now has one 120 Ω, on the sender module; a second at the probe end is optional for short leads)*
- [x] Level-shifter probe researched (owner's plan, 2026-11-24; answered 2026-11-25): the TXS0108E is **not** used to tap a live link; tap through a 1-2.2 kΩ series resistor (≤ 3.3 V lines) or a 10k/20k divider (5 V lines), ESP32 powered first ([Level shifters](../hardware/level-shifters.md#not-for-tapping-a-live-link)).
- [x] ~~Desk-bus test with Rs tied to 3V3~~: dropped (owner, 2026-11-25). Rs is left as the module has it (not broken out [I]); listen-only rests on the firmware and CTX tied to 3V3.
- [x] **Zero-transmit checks** *(owner, 2026-11-25: done; readings not recorded in the docs)* for [step 1D](01d-can-listen.md#zero-transmit-checks-before-connecting-to-the-car): confirm the sniffer build has its compile-time guards and the listen-only errata fix; measure the "CAR" module's D/CTX pin at **3.3 V**; desk-bus **ACK-error test**: a normal-mode sender with the sniffer as the only other node must see ACK errors and endless retries (needs a normal-mode build of `probe/desk-sender` [I]; isolated desk bus only, [F19](../decisions.md#made)).
- [x] Build the faceplate sampler (`probe/sampler`, built 2026-11-26): ok-home/logic_analyzer (ESP-IDF) + PulseView; flash onto either ESP32 before the in-car session (desk test skipped, owner 2026-11-27) ([Q29](../open-questions.md#questions), [step 2](02-bench-faceplate.md#capture-tool-q29)).
- [ ] Set up folders for captures and photos (`captures/`, `hardware/photos/`, see [Working conventions](../conventions.md#project-file-layout-outside-docs)).
- [x] Pins for the CAN tap (owner, 2026-11-25): **Dupont pins slid in from the wire side** of the car-side Quadlock at A9/A10 ([F6](../decisions.md#made); [K23](../open-questions.md#conflicts-between-sources) settled). No OBD breakout, no Y-harness/T-cable. Block A uses **2.8 mm sockets**, so the pins go in from the wire side; no force.
- [ ] Note the multimeter model; record its V/Ω-jack rating and internal fuse values in the [Measurement log](../logs/measurement-log.md#session-info). mA-jack fuse about **200 mA** [U, owner from memory, 2026-11-25]; model still to note.

## Exit criteria

Code found; sniffer flashed and tested; zero-transmit checks passed; CAN module terminator handled.

## Safety

Nothing electrical on the car in this step.
