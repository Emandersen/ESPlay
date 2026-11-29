# Harness resistance checks on the car-side Quadlock plug

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Vehicle inspection and radio removal](01a-look-and-remove.md) · Next: [Harness voltage checks](01c-voltage.md)

**Prerequisites:** [Vehicle inspection and radio removal](01a-look-and-remove.md) (radio unplugged, pin 1 orientation identified).
**References:** [Quadlock pinout](../car/quadlock-pinout.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Speakers and sub](../hardware/speakers-and-sub.md) · [Safety](../safety.md#multimeter) · [Measurement log](../logs/measurement-log.md)

**Conditions:** Vehicle unpowered (battery disconnected or bus asleep), radio unplugged. Set the multimeter to resistance (`Ω`) and probe the **car-side Quadlock plug** one pin at a time. Never use resistance mode on a live power pin.

## Tasks

- [x] **1. Ground pins (`A11`, `A12` confirmed `2026-11-25 [M]`; `C6`, `B8` pending):** Measure `A11`, `A12`, `C6`, and `B8` to a bare metal chassis bolt. Expect `~0–1 Ω` (`A11` and `A12` are black/blue `BK/BU` wires routed to ground point `G2D114` `[S, community]`).
- [ ] **2. Door speaker pairs (`A1–A8`):** Measure across `A1–A5` (RR), `A2–A6` (RF), `A3–A7` (LF), and `A4–A8` (LR). Expect **`3–6 Ω`** per pair `[S, community]`. Verify that each speaker lead reads open (`OL`) to `A12` (ground) and `A15` (+12 V), and that `C1–C7` (centre) and `C2–C8` (sub line-out, MCA nav only) are open/unpopulated.
- [ ] **3. MM-CAN pair (`A9–A10`):** With the vehicle unpowered, measure resistance between `A9` (MM-CAN H) and `A10` (MM-CAN L). Expect **`~60 Ω`**, confirming an intact bus with two 120 Ω terminators in parallel and verifying solid mechanical contact for our CAN tap.
- [ ] **4. Steering-wheel audio control ladder (`B6–B8`):** Measure resistance between `B6` and `B8` at rest and while holding each steering-wheel audio button. Expected values `[S, community]`: idle `~5060 Ω`, Vol+ `150 Ω`, Vol− `54 Ω`, Seek< `562 Ω`, Seek> `300 Ω`, Mode `1040 Ω`. Also check whether pressing the voice or phone keys changes the `B6–B8` resistance.
- [ ] **5. Antenna amplifier supply continuity (`B2`, optional):** Check continuity from `B2` to the rear antenna amplifier's green/violet (`GN-VT`) power wire if accessible without disturbing airbag-adjacent trim.

## Logged results

Record all resistance measurements in the [Measurement log](../logs/measurement-log.md#harness-resistance-checks-battery-disconnected).
