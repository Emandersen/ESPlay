# Step 1C: Voltage checks (confirms the CAN plug)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1B](01b-resistance.md) · Next: [Step 1D](01d-can-listen.md)

**Depends on:** [Step 1B](01b-resistance.md).
**Uses:** [Quadlock pinout](../car/quadlock-pinout.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Power](../hardware/power.md) · [Safety](../safety.md#multimeter) · [Measurement log](../logs/measurement-log.md) · [Decisions](../decisions.md#open) (D1, D8)

**Conditions:** battery reconnected, radio still unplugged. DC V, red lead in the V/Ω socket, black on a body bolt. One pin at a time.

The Mondeo Mk4 sources already say this is a **CAN-type harness** (A14/A16 not populated, no reverse or speed wire) [S, community]. This step measures it, which turns the lead into [M] and closes D1.

## Ignition off

- [ ] **C1.** A15: expect ~12 V always (BCM F21 15 A) ([Q4](../open-questions.md#questions)).
- [ ] **C2.** A16, A14, B2, B5, B11, B12: expect ~0 V / empty. A13: note the voltage (it is the BCM anti-theft line, normally grounded by the radio [S]; with the radio out it may sit at a BCM signal level [I]). Note anything else.

## Ignition on (key position II, engine off)

- [ ] **C3. A16:** 0 V / empty = **CAN** plug (expected [S]); ~12 V = resistive ([Q5](../open-questions.md#questions), **decision D1**).
- [ ] **C4.** A14 and A13 while turning the dimmer and switching headlights: expect no change (dimming is on MM-CAN) ([Q6](../open-questions.md#questions)).
- [ ] **C5.** B11 in reverse (clutch down, handbrake on, engine off): expect nothing (no reverse wire on the Mondeo [S]) ([Q12](../open-questions.md#questions)).
- [ ] **C6.** A9 and A10 to ground: ~2.5 V each on a live bus (a DMM shows the average: CAN-H slightly above, CAN-L slightly below 2.5 V with traffic [I]) ([Q7](../open-questions.md#questions)).
- [ ] **C7 (optional).** If B4 showed nothing: B6 to B8 voltage, idle and per button.
- [ ] **C8 (optional, care).** C12 to ground for mic bias ([Q15](../open-questions.md#questions), D8). With loop plug CB the mic may not reach C12 at all [S]. Don't short it.

## Later / optional

- B12 while rolling slowly (two people): expect nothing (speed is CAN only [S]).
- A16 while cranking (ISO 16750-2 normal range is 6-16 V depending on device class [S]; record the minimum seen).
- **A15 battery saver:** after the car has slept for some hours, does A15 still read ~12 V? ([Q33](../open-questions.md#questions)).
- Car sleep current (meter in series with battery negative, after the car sleeps; allow for the 15-min IPC timeout) for the drain baseline ([Q28](../open-questions.md#questions)). **Start on the 10 A jack**: if the car wakes during the test the current jumps far above the mA-jack fuse (about 200 mA [U]); move to the mA jack only once the car is asleep and the 10 A reading is well below that [I].

## Record

[Measurement log](../logs/measurement-log.md#voltage-step-1c). Then update D1 in [Decisions](../decisions.md) and [Radio variants and amp](../car/radio-variants-and-amp.md) (after asking, per [Working conventions](../conventions.md#updating-the-docs)).

## Stop if

12 V where 0 V expected (or the reverse) on more than one pin; a probe slips. See [Safety](../safety.md#when-to-stop-and-ask).
