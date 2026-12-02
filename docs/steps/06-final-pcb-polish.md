# Final 2-Board PCBA, enclosure and installation polish

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Audio, DSP and amplifiers](05-audio-dsp.md)

**Prerequisites:** [Audio, DSP and amplifiers](05-audio-dsp.md) and [Faceplate teardown and J1 protocol decode](02-bench-faceplate.md) (14-pin `J1` protocol and radio cavity measurements complete).
**References:** [Baseboard and final PCB](../hardware/baseboard-pcb.md) · [Pin plan](../firmware/pin-plan.md) · [Features](../features.md) · [Legal notes (Denmark)](../reference/legal-denmark.md) · [Power](../hardware/power.md)

**Goal:** Complete a permanent, factory-clean installation inside the radio cavity behind the stock Ford 6000 CD faceplate using the custom 2-Board Universal Radio-Modernisation PCBA stack.

## Tasks

- [ ] Lay out the **2-Board Universal Radio-Modernisation PCB stack** per [Baseboard and final PCB](../hardware/baseboard-pcb.md):
  - **Main board (Rear, own heatsink and fan — Audio, Classic BT, Mic, DSP & 8-Ch Class-D Power Amp Core):** `ESP32 #1` (`ESP32-WROVER-E`), microphone front-end (`I2S1`), automotive `12 V` protection (`LM74700-Q1`, `LM5069-1` inrush limiter, TVS diodes) + `5 V` buck (`LM2576HV-ADJ`) and `3.3 V` regulator + two-phase `12 V → 24–28 V` boost stage (`LM5122`), `1..4×` stereo digital-input `I²S` Class-D DSP amplifier ICs (`TI TAS5830`; `8 ch`, design target up to `50 W` per channel as music peaks, under Main board's own finned heatsink, which sits on top of the pad-up chips, with the Noctua `NF-A6x15 PWM` fan, temperature-controlled and switchable fully off, see [Cooling and power budget](../hardware/baseboard-pcb.md#cooling-and-power-budget-2026-11-30)), and `1× TI PCM5122/5142` Smart Subwoofer DAC driving through-hole Sub RCA jacks.
  - **Faceplate board (Front — Universal Faceplate, Car Extremities, Wi-Fi/BLE Config Host & Extension Board):** `ESP32 #2` (hosting the Wi-Fi DSP Tuning Web Server and BLE navigation/control interface), 14-pin `J1` faceplate header wired directly at `3.3 V` (no level shifters) with a `1.5 A` `TPS1H100-Q1` switch on the `12 V` backlight rail, steering-wheel control ADC input (`B6/B8`), `A13` anti-theft ground and `B2` switched +12 V antenna output, firmware-toggleable `TCAN1043H-Q1` MM-CAN transceiver (`A9/A10`), and an extension header for auxiliary sensors (the fuller `SPI + UART + I²C + ADC/GPIO` bus for a third ESP32 is a product idea).
- [ ] Order bare PCBs for the **Main board** and **Faceplate board** from **JLCPCB** (with a paste stencil for the amplifier section) and the parts from LCSC, DigiKey and the TI store, then hand-assemble every board following [Hand assembly](../hardware/baseboard-pcb.md#hand-assembly-2026-12-01); JLCPCB SMD assembly stays optional per board. Verify all rails on a current-limited bench supply before connecting anything else.
- [ ] Mount the 2-board stack inside the gutted radio cavity behind the stock faceplate with proper strain relief, the heatsink and fan clear of the cage walls with a path for air to leave the cavity, and zero vibration rattles.
- [ ] Complete software polish ([Features](../features.md)): clock sync, scrolling `AVRCP` track titles on the 14-segment red LCD and Convers+, caller ID, steering-wheel button mapping, BLE turn-by-turn navigation prompts, reverse gear audio ducking, and standstill-only Wi-Fi OTA updates for `ESP32 #2` (`ESP32 #1` is flashed over USB).
- [ ] Keep the stock Visteon main board stored safely as a spare and verify zero warning lamps prior to Danish periodic vehicle inspection (syn) ([Legal notes](../reference/legal-denmark.md)).

## Exit criteria

Weeks of reliable daily driving with factory-stock faceplate ergonomics, active 8+1 DSP audio, full Convers+ integration, zero warning lamps, and a parked draw under `1 mA`.
