# Step 5: Audio: DSP, amps, speakers, sub

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 4](04-in-car-integration.md) · Next: [Step 6](06-final-pcb-polish.md)

**Depends on:** [Step 4](04-in-car-integration.md) (or combined directly into the final 2-Board PCBA Stack in [Step 6](06-final-pcb-polish.md) under [F25](../decisions.md#made)).
**Uses:** [Audio and DSP](../hardware/audio-dsp.md) · [Baseboard and final PCB](../hardware/baseboard-pcb.md) · [Speakers and sub](../hardware/speakers-and-sub.md) · [Power](../hardware/power.md#amp-remote-sequencing-no-pops) · [Radio variants and amp](../car/radio-variants-and-amp.md#factory-amp-d2) · [Decisions](../decisions.md#made) (`F23` no factory amp; `F25` on-board `1..4× TAS5825M` 8-ch digital Class-D DSP amps + `PCM5122` Sub RCA DAC)

**Goal:** drive all 8 Mondeo door speakers actively (`4× woofers + 4× tweeters`, up to `8 × 50–65 W RMS`) from **Board 1's on-board `TI TAS5825M` digital-input Class-D DSP amplifiers**, plus the sealed 12" JBL CS1214 trunk subwoofer (`250 W RMS`) from **Board 1's `TI PCM5122/5142` Sub RCA output** with live digital DSP tuning from the faceplate and the `ESP32 #2` Wi-Fi Web Server / BLE app ([F12](../decisions.md#made), [F25](../decisions.md#made)).

> **Safety:** amp power from the battery on its own fuse near the battery, heavy wire, own ground; never through the radio plug. Secure the amp.

## Tasks

- [ ] Decide D2 (factory amp) consequences: bypass or feed.
- [ ] Decide D6: DSP board. Bench-test the chosen board for days; check self-boot, supply, I2S input clocking: ADAU1701 input must be synchronous to its MCLK [S]; ADAU1452 boards via ASRC [S] ([Audio and DSP](../hardware/audio-dsp.md#requirements-for-any-dsp-board-in-the-car)).
- [ ] **Stage 1 (4 ch):** ESP32 I2S → DSP → 4-ch amp → stock speaker pairs on A1-A8 (passives kept; 8 × 4 Ω speakers, 165 mm woofers [S, community]).
- [ ] Sub: sealed box from the old box's wood, near-flush in the rear wheel arch; sub amp with own fuse; DSP low-pass ([Speakers and sub](../hardware/speakers-and-sub.md)). CS1214: 4 Ω SVC, 250 W RMS; sealed 28 L optimum (0.75-1.1 ft³) [S]/[S, secondary].
- [ ] Amp power: battery, own fuse near the battery, heavy wire, own ground. Remote from the baseboard with sequencing (no pops).
- [ ] **Stage 2 (active):** extra runs for tweeters, more amp channels, DSP crossovers, delays, EQ. Tweeter protection caps.
- [ ] Calls: front-channel routing and music ducking.
- [ ] Chimes: if the stock radio made them, generate them from decoded CAN.
- [ ] Tune: level matching, time alignment, EQ. Check hiss, hum (isolator only if needed), pops.

## Exit criteria

Clean audio at all levels, no pops at power on/off, calls clear, chimes present if needed.
