# Step 1D: Listen to MM-CAN with the radio unplugged

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1C](01c-voltage.md) · Next: [Step 1E](01e-y-harness-capture.md)

**Depends on:** [Step 1C](01c-voltage.md) (A9/A10 confirmed ~2.5 V), sniffer firmware per the [Sniffer spec](../firmware/can-sniffer-spec.md), and the desk zero-transmit checks in [step 0](00-desk-prep.md).
**Uses:** [CAN bus](../car/can-bus.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Pin plan](../firmware/pin-plan.md) · [CAN capture log](../logs/can-capture-log.md) · [Safety](../safety.md#can-bus)

**Goal:** see what the car sends on the radio's CAN pair (**MM-CAN**, 125 kbps [S, community]) with no radio present. This is the baseline to subtract later, and these car-origin frames are the **only** allowed source of wake / fake-cluster frames for the desk bus later ([step 2](02-bench-faceplate.md) bench session, stage B; [ADMIN_RULES](../../ADMIN_RULES.md) 4: only frames captured from this car).

> **Safety:** listen-only firmware **and** TXD tied to 3V3. Never HS-CAN. Module with its terminator removed. ESP32 powered from the laptop over USB, laptop on battery: no 12 V lead is involved in this tap. All IDs in the docs are leads: nothing is transmitted.

## Needs

ESP32 devkit flashed with the listen-only sniffer (either ESP32 board; boards are interchangeable, [Q34](../open-questions.md#questions)), SN65HVD230 module marked "CAR, no term", Dupont pins for back-probing the car-side Quadlock, short twisted leads, laptop on battery.

## Wiring

The tap is **at the radio connector: Quadlock A9 (CAN-H) / A10 (CAN-L) on MM-CAN, by Dupont pins slid in from the wire side of the car-side Quadlock** (back-probing; owner, 2026-11-25, [F6](../decisions.md#made)). No OBD port, no Y-harness or T-cable.

| From | To |
|---|---|
| Module 3V3, GND | ESP32 3V3, GND. Module VCC 3.0-3.6 V from the ESP32 3V3, **never 5 V** [S] |
| Module R/RXD | ESP32 TWAI RX **GPIO33** (probe wiring; production pins stay per the [Pin plan](../firmware/pin-plan.md#proposed-assignment)) |
| Module D/TXD | **3V3** (tied; never to an ESP32 pin). The internal pull-up is only ~100 kΩ [S]; "nothing" is acceptable but weaker |
| Module CANH | car-side plug A9 (MM-CAN H, BU/GY) |
| Module CANL | car-side plug A10 (MM-CAN L, VT/GY) |
| ESP32 GND | car body ground |

**Caution:** block A (A9/A10 included) uses **2.8 mm sockets** [S, community, [Quadlock pinout](../car/quadlock-pinout.md#connector-and-parts)]. A 0.64 mm Dupont pin is loose there from the front [I], so back-probe from the wire side: no force, and don't push the terminal out of the housing. Keep the leads short and twisted. Never into the power pins.

## Zero-transmit checks (before connecting to the car)

All four layers must pass; the desk ones are done in [step 0](00-desk-prep.md).

| Layer | Check | Label |
|---|---|---|
| Code | Compile-time guards in the sniffer: `#pragma GCC poison twai_transmit`, a `_Static_assert` on listen-only mode, `#error` if `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM` is off; SLCAN `t`/`T`/`r`/`R` refused | [S, `probe/sniffer/main/main.c`] |
| Errata fix | Classic ESP32: in listen-only the controller can still send dominant error-frame bits unless the workaround is on. The ESP-IDF workaround writes REC = 128 before leaving reset, so the node is error-passive and sends only recessive bits; the errata-reset path saves and restores REC, so the protection survives those resets | [S, ESP-IDF v5.5 `components/driver/twai/Kconfig.twai`; `components/hal/twai_hal_v1.c` (`twai_hal_start`, `twai_ll_save_reg`), https://github.com/espressif/esp-idf/tree/v5.5.2] |
| Hardware | Multimeter on the module's D/CTX pin: it must read **3.3 V** (tied to 3V3, never to a GPIO). | [S, TI SLOS346O via [CAN transceiver](../hardware/can-transceiver.md#listen-only-guarantee-two-layers)] |
| Desk proof | On the isolated desk bus only ([F19](../decisions.md#made)): a sender in **normal** mode with the sniffer as the only other node must see **ACK errors**, rising TEC and endless retries (a listen-only node never ACKs). If its frames succeed, something ACKed: stop. Needs a normal-mode build of `probe/desk-sender` | [I] |

## Confirm the bus and bitrate (listen-only, safe)

1. **Multimeter first** (ignition on): A9 and A10 each about 2.5 V to ground, H slightly above L ([1C](01c-voltage.md) C6).
2. **Bitrate: 125 kbit/s only.** The sniffer accepts only `S4`. Correct = steady frames with `bus_err` not climbing and `state=RUNNING`. Wrong bitrate or swapped H/L = no frames and a climbing `bus_err`; listen-only sends no error flags, so the bus is unaffected [S, ESP-IDF TWAI docs + Kconfig]. **Don't read `rx_err`:** it is always 0 in listen-only, so it is not a health signal [S, ESP-IDF v5.5.2 `twai.c`] ([Sniffer spec](../firmware/can-sniffer-spec.md#hard-requirements)).
3. **Bus identity, MM-CAN and not MS-CAN** [S leads, [CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)]:
   - MM-CAN shows **0x285 every 125 ms** and **0x287/0x289 every 200 ms** (plus the NM ring, e.g. 0x511 from the IPC).
   - **0x048 seen = you are on MS-CAN, not MM-CAN**: stop and re-check the pins.
   - HS-CAN can't be sniffed by this firmware (500k refused).

## Capture scenarios (radio unplugged)

One file each, 10 s idle before and after, marker key at every action. Numbers match the ordered list in [step 1E](01e-y-harness-capture.md#capture-scenarios-ordered), which repeats them with the radio fitted.

- [ ] Confirm the firmware is listen-only (serial banner), TXD tied to 3V3, bus and bitrate as above.
- [ ] Ignition on. Record ~60 s idle. Note IDs and rates ([Q8](../open-questions.md#questions)).
- [ ] **1.** Car asleep → unlock → driver door open (bus wake-up, first frames, NM ring start-up).
- [ ] **2.** Ignition off → ACC → on → off, twice (the unpublished 0x285 ACC value).
- [ ] **10.** Convers+ menus from the steering-wheel pad (what the cluster offers with no radio).
- [ ] **12.** Dimmer sweep min → max with lights on; lights off/on/auto (0x287/0x289, [K12](../open-questions.md#conflicts-between-sources)).
- [ ] **13.** Doors and chimes: each door, seatbelt chime, key-in, lights-on warning.
- [ ] **16.** Sleep run: ignition off, key out, locked, all doors shut, **record ≥ 30 min** until the bus is silent (IPC 15-min timeout + NM shutdown [S, community]).
- [ ] Note what the cluster shows with the radio unplugged ([Q18](../open-questions.md#questions)).
- [ ] Unplug the ESP32, then check the dash is normal.

These can be repeated at any time, also after gutting (the car side stays).

## Record

`captures/YYYYMMDD_HHMM_1D_<label>/` (written by `capture.py`) with the [CAN capture log](../logs/can-capture-log.md) meta block.

## Exit criteria

Traffic seen at 125 kbps with `bus_err` steady and `state=RUNNING`; MM-CAN identity confirmed (0x285 / 0x287 / 0x289 rates, no 0x048); list of IDs and rates; IDs that change with dimmer, doors, ignition; sleep run recorded.

## Stop if

No frames and a climbing `bus_err` (wrong bitrate, swapped H/L, or wrong pins); 0x048 appears (MS-CAN); a pin doesn't fit without force; any new dash message.
