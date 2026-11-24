# Step 6: Final custom PCB, enclosure and polish

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 5](05-audio-dsp.md)

**Depends on:** [Step 5](05-audio-dsp.md), [Step 2](02-bench-faceplate.md) (faceplate connector and radio cavity measurements).
**Uses:** [Baseboard](../hardware/baseboard-pcb.md) · [Pin plan](../firmware/pin-plan.md) · [Features](../features.md) · [Legal notes (Denmark)](../reference/legal-denmark.md) · [Power](../hardware/power.md)

**Goal:** a permanent, tidy, stock-looking install inside the radio cavity, behind the stock faceplate (only the button PCB of the stock radio is kept, [F18](../decisions.md#made)).

## Tasks

- [ ] Design the PCB per [Baseboard](../hardware/baseboard-pcb.md), keeping the [Pin plan](../firmware/pin-plan.md) and fitting the radio cavity ([Q30](../open-questions.md#questions)); A13 grounded and B2 SW A+ output like stock.
- [ ] Order (JLCPCB/PCBWay), assemble, bench-test with a current-limited supply.
- [ ] Mount inside the radio cavity behind the stock faceplate; strain relief, no rattles, heat check.
- [ ] Features by value ([Features](../features.md)): clock, track info, caller ID, SWC mapping, turn prompts, reverse handling, Convers+ text.
- [ ] OTA updates at standstill only.
- [ ] Keep the stock radio for a few weeks before considering it spare.
- [ ] Tell the insurer; check syn concerns (warning lamps) ([Legal notes](../reference/legal-denmark.md)).

## Exit criteria

Weeks of reliable daily use, no warning lamps, no drain.
