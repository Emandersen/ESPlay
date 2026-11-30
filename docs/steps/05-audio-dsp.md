# Audio, DSP, amplifiers, speakers and subwoofer

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [In-car perfboard integration](04-in-car-integration.md) · Next: [Final 2-board PCBA and enclosure polish](06-final-pcb-polish.md)

**Prerequisites:** [In-car perfboard integration](04-in-car-integration.md) (or integrated directly into the 2-Board Universal PCBA Stack in [Final 2-board PCBA and enclosure polish](06-final-pcb-polish.md)).
**References:** [Audio and DSP](../hardware/audio-dsp.md) · [Baseboard and final PCB](../hardware/baseboard-pcb.md) · [Speakers and sub](../hardware/speakers-and-sub.md) · [Power](../hardware/power.md#amp-remote-sequencing-no-pops) · [Radio variants and amp](../car/radio-variants-and-amp.md#factory-amplifier)

**Goal:** Drive all 8 Mondeo door speakers actively (`4× woofers + 4× tweeters`, design target up to `50 W` per channel as music peaks) from **Board 1's on-board stereo digital-input Class-D DSP amplifiers** (candidate `TI TAS5828M`, fallback `TAS5825M`; see [Audio and DSP](../hardware/audio-dsp.md#output-power-what-the-chips-can-deliver)), plus the sealed 12" **JBL CS1214** trunk subwoofer (`250 W RMS`) from **Board 1's `TI PCM5122/5142` Sub RCA output**, with live digital DSP tuning from both the stock faceplate and `ESP32 #2`'s Wi-Fi Web Server / BLE interface.

> **Safety:** High-current power for the external trunk subwoofer amplifier (and any high-power 8-channel boost stage above the `A15` `1.5 mm²` continuous current budget) must run from the battery through a dedicated inline fuse mounted near the battery terminal and a dedicated chassis ground—never overload the `15 A` BCM `F21` radio feed.

## Tasks

- [x] **Confirm no external factory amplifier (`2026-11-25 [M, visual]`):** Verified that the door speakers connect directly to the radio's `Quadlock A1–A8` pins.
- [ ] **Stage 1 (4-channel stock door wiring + Sub RCA):** Before pulling dedicated tweeter wires into the doors, configure Board 1's `TAS5825M` amplifiers over `I²C` to drive the 4 stock `Quadlock A1–A8` speaker pairs (with their factory in-door passive tweeter filters) plus the `PCM5122` Sub RCA output.
- [ ] **Subwoofer enclosure and trunk amplifier:** Rebuild the existing ported enclosure's wood into a **28 L (`1.0 ft³`) sealed enclosure** fitted near-flush in the estate's rear wheel-arch cavity for the **12" JBL CS1214** (`4 Ω` SVC, `250 W RMS` `[S]`), driven by an external `≥ 250 W RMS` mono amplifier with pop-free remote turn-on sequencing from Board 1 ([Speakers and sub](../hardware/speakers-and-sub.md)).
- [ ] **Stage 2 (Full 8 + 1 active system):** Run dedicated tweeter wires into the four doors (adding series protection capacitors on each tweeter to guard against configuration faults), enable all four `TAS5825M` stereo Class-D DSP amplifiers (`0x4C..0x4F`), and configure the 24 dB/octave active crossovers (`~2.5 kHz` tweeter high-pass, `~80 Hz–2.5 kHz` woofer band-pass, and `~80 Hz` subwoofer low-pass + subsonic filter) via `ESP32 #2`'s Wi-Fi Web UI (`http://192.168.4.1`).
- [ ] **Bench-check the amplifier and its cooling before the PCB order:** Settle the amplifier IC (see [Decisions](../decisions.md#open-decisions-to-be-settled-by-bench-or-vehicle-testing)), then on a bench breadboard or evaluation board measure the real `4 Ω` output at the intended rail, the chip temperature at normal and loud music with the heatsink and fan, and the supply current, and use the result to size the boost stage and decide the power feed.
- [ ] **Hands-free call routing and warning chimes:** Route incoming HFP call audio to the front channels while ducking/muting music, and synthesize any required vehicle warning chimes decoded from MM-CAN.
- [ ] **Acoustic tuning:** Set per-driver levels, time-alignment delays, 15-band parametric EQ, and digital subwoofer level/phase modulation. Verify zero turn-on/turn-off pops and zero alternator whine.

## Exit criteria

Clean, pop-free audio across all 8 active door channels and the sealed trunk subwoofer; live DSP/EQ/subwoofer tuning working from the faceplate `SOUND` menu and the Wi-Fi Web UI; clear hands-free calls; and seamless chime playback.
