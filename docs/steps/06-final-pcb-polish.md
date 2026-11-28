# Step 6: Final custom PCB, enclosure and polish

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 5](05-audio-dsp.md)

**Depends on:** [Step 5](05-audio-dsp.md), [Step 2](02-bench-faceplate.md) (faceplate connector and radio cavity measurements).
**Uses:** [Baseboard](../hardware/baseboard-pcb.md) · [Pin plan](../firmware/pin-plan.md) · [Features](../features.md) · [Legal notes (Denmark)](../reference/legal-denmark.md) · [Power](../hardware/power.md)

**Goal:** a permanent, tidy, stock-looking install inside the radio cavity, behind the stock faceplate (only the button PCB of the stock radio is kept, [F18](../decisions.md#made)).

## Tasks

- [ ] Design the **2-Board Universal Radio-Modernisation PCB stack** per [Baseboard](../hardware/baseboard-pcb.md#universal-2-board-final-pcb-architecture-f9-f25) ([F25](../decisions.md#made)):
  - **Board 1 (Rear / Heatsink — Audio, Classic BT, Mic, DSP & 8-Ch Class-D Power Amp Core):** `ESP32 #1`, mic front-end (`I2S1`), `12 V` protection + `5 V / 3.3 V` bucks + `12 V → 24 V` synchronous boost stage, `1..4× TI TAS5825M` (`up to 8 ch × 50–65 W RMS` digital-input `I²S` Class-D DSP amplifiers bolted to the stock rear heatsink), and `1× TI PCM5122/5142` Smart Sub DAC → through-hole Sub RCA jacks.
  - **Board 2 (Front — Universal Faceplate, Car Extremities, Wi-Fi/BLE Config Host & Extension Board):** `ESP32 #2` (hosts the Wi-Fi DSP Tuning Web Server + BLE nav/app interface), 14-pin `J1` faceplate connector + level shifters & PWM dimmers (`3.3 V / 5 V / 12 V`), SWC ADC input (`B6/B8`), `A13` grounded and `B2` switched 12 V output, firmware-toggleable `SN65HVD230`/`TCAN1043` MM-CAN transceiver (`A9/A10`), and the **Extension Module Bus (`SPI + UART + I²C + ADC/GPIO + Power`)** for sensors or a 3rd ESP32 co-processor.
- [ ] Order from **JLCPCB with PCBA** for all SMD components; hand-solder only the large through-hole components (headers, screw/pluggable terminals, Sub RCA jacks, radial bulk electrolytic capacitors, through-hole inductors, or optional 30-pin dev-board sockets), then bench-test with a current-limited supply.
- [ ] Mount inside the radio cavity behind the stock faceplate; strain relief, no rattles, heat check.
- [ ] Features by value ([Features](../features.md)): clock, track info, caller ID, SWC mapping, turn prompts, reverse handling, Convers+ text.
- [ ] OTA updates at standstill only.
- [ ] Keep the stock radio for a few weeks before considering it spare.
- [ ] Tell the insurer; check syn concerns (warning lamps) ([Legal notes](../reference/legal-denmark.md)).

## Exit criteria

Weeks of reliable daily use, no warning lamps, no drain.
