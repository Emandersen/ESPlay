# Step 2: Bench work: faceplate teardown and protocol

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1E](01e-y-harness-capture.md) · Next: [Step 3](03-bench-emulation.md)

**Depends on:** [Step 1A](01a-look-and-remove.md) only (radio out). Can run in parallel with 1B-1E.
**Uses:** [Faceplate and display](../car/faceplate-display.md) · [Faceplate log](../logs/faceplate-log.md) · [Level shifters](../hardware/level-shifters.md) · [Baseboard](../hardware/baseboard-pcb.md#where-it-lives) · [Decisions](../decisions.md#open) (D3) · [Safety](../safety.md#power)

**Goal:** find out how the faceplate (button PCB) talks to the radio main board (decision D3), and measure the radio cavity the new build will sit in ([F18](../decisions.md#made), [Q30](../open-questions.md#questions)). Only the button PCB is kept; everything else in the radio is removed.

> **Open question:** the source plan captured the faceplate signals with a logic analyser (sigrok/PulseView). There is no logic analyser ([F16](../decisions.md#made)). The signal-capture tasks below stay in the plan, but **how** to capture is open: [Q29](../open-questions.md#questions). Settle Q29 before doing them. Capture **with the radio powered, before gutting it**.

## Needs

Current-limited bench supply, multimeter, calipers or ruler, phone camera with macro, small screwdrivers (Torx T6/T8 on Sony fronts [S, community]). Signal capture tool: open ([Q29](../open-questions.md#questions)).

## Tasks

- [ ] Photograph the radio closed, then open it. Photograph every board, both sides. Compare with the Galaxy 6000CD teardown (TMS470 main MCU, ~26-contact board-edge receptacle, connector/power board above the Quadlock) [S/I] ([Faceplate and display](../car/faceplate-display.md#radio-internals-leads-from-a-related-unit)).
- [ ] Measure the **radio cavity** and the radio case: width, height, depth, cage tabs and mounting points, usable space behind the faceplate ([Q30](../open-questions.md#questions)). Lead: 172 × 98 mm flush-fit opening, 103 mm cage [S, snippet].
- [ ] Separate the faceplate; photograph the connector, flex/ribbon and the mating connector.
- [ ] Identify: connector type, **pin count, pitch** ([Q19](../open-questions.md#questions)); chips on the faceplate (angled light for worn markings) ([Q20](../open-questions.md#questions)); LCD or VFD; segmented or dot-matrix ([K11](../open-questions.md#conflicts-between-sources)).
- [ ] Continuity map (unpowered): each connector pin to buttons, encoders, LEDs, display driver pins, ground. Fill the [Faceplate log](../logs/faceplate-log.md#connector-pin-table).
- [ ] Power the complete radio on the bench: 13.8 V on A15, ground on A12 (A16 is not populated on the Mk4 [S]), current limit 1 A. Bench supply must stay ≤ 16 V (ISO normal range max) [S]; the stock radio's inrush/idle current is unknown [U]. If 1 A trips the limit, step to 2 A rather than removing the limit [I]. Does it wake without CAN? ([Q23](../open-questions.md#questions); lead: the Galaxy 6000CD stays silent until it sees bus traffic [S]).
- [ ] If it wakes: voltages on each faceplate pin with the multimeter ([Q21](../open-questions.md#questions)). Classify each line: **≤ 3.6 V = ESP32-safe** [S]; 5 V = needs a shifter from the [Level shifters](../hardware/level-shifters.md#button-pcb-which-shifter-decide-after-step-2) table; anything higher = do not connect. Expected: 3.3 V logic [I, medium], LED rail higher [U]. Then, once Q29 is settled: capture every non-power line while booting, pressing each button, turning each knob, changing display text. Note bus type, clock rate, voltage level ([Q22](../open-questions.md#questions)).
- [ ] If it doesn't wake: a capture with the cluster absent may show nothing; try the faceplate alone with its supply pins powered, or postpone protocol capture until a fake-cluster ESP32 can wake it (step 3; desk bus only, replaying only this car's captured frames).

## Exit criteria

Faceplate pinout, voltage levels, display type, driver location, protocol type and clock documented; cavity measured. D3 decided and written into [Decisions](../decisions.md).

## Safety

Never connect 12 V nets to the ESP32 or any capture tool. Check each line's voltage with the meter before attaching anything. Current limit on.
