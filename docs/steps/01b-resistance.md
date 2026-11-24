# Step 1B: Resistance checks on the car-side plug

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1A](01a-look-and-remove.md) · Next: [Step 1C](01c-voltage.md)

**Depends on:** [Step 1A](01a-look-and-remove.md) (radio out, pin 1 orientation known).
**Uses:** [Quadlock pinout](../car/quadlock-pinout.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Speakers and sub](../hardware/speakers-and-sub.md) · [Safety](../safety.md#multimeter) · [Measurement log](../logs/measurement-log.md)

**Conditions:** battery disconnected (code in hand), radio unplugged. Multimeter on Ω. Probe the **car-side** plug. One probe at a time. Never use ohms mode on a live pin.

## Tasks

- [ ] **B1. Grounds:** A11, A12, C6, B8 each to a body bolt. Expect ~0 Ω (A11/A12 go to ground point G2D114 [S, community]).
- [ ] **B2. Speakers:** A1-A5, A2-A6, A3-A7, A4-A8. Expect **3-6 Ω** per pair [S, community]: lower suggests a short or failing speaker capacitors, higher suggests corrosion or a factory amp/wrong pins. Each speaker lead to A12 or A15 should read open [S] ([Q14](../open-questions.md#questions)). C1-C7 (centre), C2-C8 (sub line out) and C4 are **MCA nav only** [S]: expect open / empty.
- [ ] **B3. CAN pair:** A9-A10 (MM-CAN), after waiting a few minutes. ~60 Ω = intact bus with two terminators (in the cluster per the mk4-wiki, [K10](../open-questions.md#conflicts-between-sources)) ([Q7](../open-questions.md#questions)).
- [ ] **B4. Steering-wheel buttons:** B6-B8 idle, then with each button held. Expected ladder [S, community, single source]: idle ~5060 Ω, Vol+ 150, Vol− 54, Seek< 562, Seek> 300, Mode 1040 Ω. Also press the voice/phone keys: no change suggests they go over LIN/CAN [I] ([Q11](../open-questions.md#questions)). Buttons may need ignition on to read; if nothing changes, repeat in 1C as a voltage reading (task C7).
- [ ] **B5. B2 continuity (optional):** B2 to the rear antenna amplifier's GN-VT wire, only if that wire is reachable without trim removal near airbags ([Q35](../open-questions.md#questions)).

## Record

All values in the [Measurement log](../logs/measurement-log.md#resistance-step-1b-battery-disconnected).

## Stop if

Expected pins missing, or readings nonsense (numbering may be reversed). Don't keep probing; re-check pin 1 orientation.
