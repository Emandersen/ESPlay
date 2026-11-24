# Step 1D: Listen to MM-CAN with the radio unplugged

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1C](01c-voltage.md) · Next: [Step 1E](01e-y-harness-capture.md)

**Depends on:** [Step 1C](01c-voltage.md) (A9/A10 confirmed ~2.5 V), sniffer firmware written per the [Sniffer spec](../firmware/can-sniffer-spec.md).
**Uses:** [CAN bus](../car/can-bus.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Pin plan](../firmware/pin-plan.md) · [CAN capture log](../logs/can-capture-log.md) · [Safety](../safety.md#can-bus)

**Goal:** see what the car sends on the radio's CAN pair (**MM-CAN**, 125 kbps [S, community]) with no radio present. This is the baseline to subtract later.

> **Safety:** listen-only firmware **and** TXD tied to 3V3. Never HS-CAN. Module with its terminator removed. ESP32 powered from the laptop on battery. All IDs in the docs are leads: nothing is transmitted.

## Needs

ESP32 devkit with the listen-only sniffer, SN65HVD230 module marked "CAR, no term", Dupont leads, laptop on battery.

## Wiring

| From | To |
|---|---|
| Module 3V3, GND | ESP32 3V3, GND. Module VCC 3.0-3.6 V from the ESP32 3V3, **never 5 V** [S] |
| Module R/RXD | ESP32 TWAI RX GPIO (per [Pin plan](../firmware/pin-plan.md#probing-wiring-sniffer)) |
| Module D/TXD | **3V3** (tied; never to an ESP32 pin). The internal pull-up is only ~100 kΩ [S]; "nothing" is acceptable but weaker |
| Module Rs (if present) | **3V3** → driver off (standby / listen-only) [S], once the desk test in step 0 showed reception still works |
| Module CANH | plug A9 (MM-CAN H, BU/GY) |
| Module CANL | plug A10 (MM-CAN L, VT/GY) |
| ESP32 GND | car body ground |

Use Dupont male pins in A9/A10 only if they slide in lightly; otherwise stop and wait for the Y-harness. Keep the leads short and twisted. A Dupont male pin is nominally 0.64 mm square [I], close to MQS size but not an MQS tab: never into the power pins. Per the mk4-wiki, block A (A9/A10 included) uses 2.8 mm MPQ receptacles [S, community], in which a 0.64 mm pin would be **loose and intermittent** [I]; then prefer the Y-harness, or the OBD port **pins 1 (H) / 8 (L)**, the MM-CAN lead [S, community; U on this car] ([CAN bus](../car/can-bus.md#buses-and-where-the-radio-sits)). OBD 3/11 is MS-CAN, a different bus.

## Tasks

- [ ] Confirm the firmware is listen-only (serial banner) and TXD is tied to 3V3.
- [ ] Ignition on. Record ~60 s idle. Note IDs and rates ([Q8](../open-questions.md#questions)). Compare with the [Mondeo Mk4 ID leads](../car/can-bus.md#mondeo-mk4-id-leads) (e.g. 0x285 every 125 ms, 0x287/0x289 every 200 ms).
- [ ] Same with: dimmer sweep, reverse, door open/close, indicator (mark each with the serial marker key). Steering-wheel audio buttons are a B6/B8 ladder, so they are not expected on CAN; voice/phone keys might be.
- [ ] Note what the cluster shows with the radio unplugged ([Q18](../open-questions.md#questions)).
- [ ] Ignition off: record until the bus goes quiet; note how long that takes (up to ~15 min expected, the IPC timeout [S, community]).
- [ ] Unplug ESP32, then check the dash is normal.

## Record

`captures/YYYYMMDD_1D_<label>/` with the [CAN capture log](../logs/can-capture-log.md) meta block.

## Exit criteria

Traffic seen at 125 kbps with zero errors; list of IDs and rates; IDs that change with dimmer, reverse, doors, buttons.

## Stop if

No frames and rising error counters (wrong bitrate, swapped H/L, or wrong pins); any new dash message.
