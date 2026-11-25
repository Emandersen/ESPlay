# Step 4: In-car integration on perfboard (emulation stages C-F)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 3](03-bench-emulation.md) · Next: [Step 5](05-audio-dsp.md)

**Depends on:** [Step 3](03-bench-emulation.md) (stage B passed).
**Uses:** [Power](../hardware/power.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [Bluetooth](../firmware/bluetooth.md) · [Baseboard](../hardware/baseboard-pcb.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Safety](../safety.md)

**Goal:** the system runs in the car from car power, stock radio removed but kept ready to refit.

> **Safety:** kill-switch jumper accessible. Transmit only recorded frames, on the radio's MM-CAN only, never HS-CAN, never to a sleeping bus. Fuse every tap at its source. Disconnect battery and wait before working near airbag-adjacent areas. Stop on any new lamp, message or fault.

## Build

- [ ] Perfboard prototype: fuse (2 A mini blade, re-size after measuring [I]), reverse-polarity (LM74700-Q1 + N-FET or Schottky [S]), TVS (SMBJ33A; SM8S33A if the alternator clamp is unknown [S]), buck (TPS54360 for anything left permanently; LM2596 modules only with the bench supply [S]; output set and checked first), optional ignition sense from the C21 pin 17 tap (68k/10k + clamp [I]), **A13 tied to ground** and a **B2 SW A+ output** (switched 12 V, well under 400 mA) like the stock radio, SWC ladder input on B6/B8, CAN module with **kill-switch jumper**, female headers for the ESP32 and modules ([Power](../hardware/power.md)). Feed from A15 (BCM F21 15 A, shared with the BT module); amps never from A15.
- [ ] Connection via a plug-in Quadlock adapter lead ([Baseboard](../hardware/baseboard-pcb.md); mating parts in [Quadlock pinout](../car/quadlock-pinout.md#connector-and-parts)) so the stock radio refits in minutes.

## Tests (in order)

- [ ] Measure supply current at 13.8 V and 14.4 V on the bench supply (current-limited) before car power [I]. Then car power. Ignition on/off/crank behaviour; wake and sleep follow MM-CAN (0x285 and the 15-min IPC timeout as the power-off cue; no transmit to a sleeping bus) ([Power](../hardware/power.md#wake-and-sleep)).
- [ ] Stage C: presence frames only. No new lamp, message or fault (ELM327 read).
- [ ] Stage D: source and on/off state. Convers+ shows the right source.
- [ ] Stage E: text with flow control. Appears, scrolls, clears.
- [ ] Stage F: Bluetooth metadata on Convers+. Convers+ reportedly shows no BT track text, only MP3 (CD/USB) text [S, MH]: see the [stage F limitation](../emulation/convers-plus-emulation.md#staged-gates).
- [ ] Ignition and illumination from MM-CAN, SWC from the B6/B8 ladder (per 1B/1C/1E); faceplate dimming from 0x287/0x289.
- [ ] **Call test at speed** with the chosen mic (INMP441 is omnidirectional [S, secondary]) (D4, [Q27](../open-questions.md#questions)).
- [ ] Overnight drain test vs the baseline ([Q28](../open-questions.md#questions)); DTC check.

## Exit criteria

Stable power and sleep; no new lamps or faults; no extra overnight drain; calls usable; Convers+ at least at stage D.
