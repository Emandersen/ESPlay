# Harness voltage checks (confirming the CAN-type Quadlock plug)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Harness resistance checks](01b-resistance.md) · Next: [MM-CAN passive baseline](01d-can-listen.md)

**Prerequisites:** [Harness resistance checks](01b-resistance.md).
**References:** [Quadlock pinout](../car/quadlock-pinout.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Power](../hardware/power.md) · [Safety](../safety.md#multimeter) · [Measurement log](../logs/measurement-log.md)

**Conditions:** Battery connected, radio unplugged. Set the multimeter to DC volts (`DC V`), plug the red lead into the `V/Ω` socket (never a current jack), clip the black lead to a bare body bolt, and probe one pin at a time.

Mondeo Mk4 community documentation confirms this vehicle uses a **CAN-type Quadlock harness** (`A14` and `A16` unpopulated, with no dedicated reverse or vehicle-speed wires) `[S, community]`. Measuring these pins directly upgrades those leads to `[M]`.

## Ignition off

- [x] **1. Permanent +12 V (`A15`, confirmed `2026-11-25 [M]`):** Reads `~12 V` with ignition off (`plain grey` wire on this car, fed from BCM fuse `F21` 15 A).
- [ ] **2. Unpopulated and sense pins (`A16`, `A14`, `B2`, `B5`, `B11`, `B12`, `A13`):** Expect `~0 V` / empty on `A16, A14, B2, B5, B11, B12`. Measure the open-circuit BCM voltage on `A13` (the BCM radio anti-theft sense line, which is grounded inside the stock radio when fitted `[S]`).

## Ignition on (key position II, engine off)

- [ ] **3. Ignition cavity (`A16`):** `0 V` / empty confirms the **CAN-type harness** (expected `[S]`); `~12 V` would indicate an analogue ignition feed.
- [ ] **4. Illumination cavity (`A14`) and anti-theft line (`A13`):** Sweep the dashboard dimmer wheel and toggle the headlights; expect no voltage change on `A14` or `A13` because illumination brightness travels over MM-CAN (`0x287/0x289`).
- [ ] **5. Reverse cavity (`B11`):** With ignition on, engine off, handbrake engaged, and reverse gear selected, confirm `B11` stays at `0 V` / empty (reverse gear state travels over CAN `0x433`).
- [ ] **6. MM-CAN pair (`A9` and `A10`):** Measure DC voltage from `A9` (CAN-H) to ground and `A10` (CAN-L) to ground on an awake bus. Expect `~2.5 V` on each (`CAN-H` averaging slightly above `2.5 V` and `CAN-L` slightly below `2.5 V` while frames are active `[I]`).
- [ ] **7. Microphone bias check (`C12`, optional):** Measure DC voltage from `C12` to ground without shorting the pin. With loop plug `8G9T-14N000-CB`, the roof microphone is typically not bridged to `C10/C12` `[S]`.

## Extended power and sleep checks (optional / Phase 4)

- **Battery-saver check on `A15`:** After the car has been locked and asleep for several hours, verify whether `A15` remains at `~12 V` (`Kl.30`) or is switched by a BCM battery-saver relay.
- **Baseline vehicle sleep current:** With the multimeter in series with the battery negative terminal (waiting at least 15 minutes for the IPC cluster timeout), record the car's stock quiescent current. **Always start on the `10 A` jack** so an accidental door/bus wake spike (`> 200 mA`) cannot blow the meter's `mA` fuse.

## Logged results

Record all readings in the [Measurement log](../logs/measurement-log.md#harness-voltage-checks).
