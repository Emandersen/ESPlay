# In-car prototype integration (Emulation Stages C–F)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Bench faceplate and Bluetooth prototype](03-bench-emulation.md) · Next: [Audio, DSP and amplifiers](05-audio-dsp.md)

**Prerequisites:** [Bench faceplate and Bluetooth prototype](03-bench-emulation.md) (bench prototype and Stage B CAN rehearsal passed).
**References:** [Power](../hardware/power.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [Bluetooth](../firmware/bluetooth.md) · [Baseboard and final PCB](../hardware/baseboard-pcb.md) · [Radio variants and amp](../car/radio-variants-and-amp.md) · [Safety](../safety.md)

**Goal:** Run the three prototype boards in the vehicle, powered from the battery on an `XT60` and connected to the car through a plug-in Quadlock adapter harness, verify staged Convers+ CAN emulation (Stages C through F), test hands-free call clarity at speed, and confirm the parked draw stays under the `1 mA` target (about `0.6–0.8 mA` expected, [Power](../hardware/power.md#prototype-board-values-2026-12-01)).

> **Safety:** Hardware kill-switch jumper accessible on the CAN transceiver's `TXD` line. Transmit only frames recorded from this car's stock radio, on the 125 kbps MM-CAN bus only—never HS-CAN, and never to a sleeping bus. Fuse every power feed at its source. Stop immediately and revert to the stock radio if any warning lamp, cluster message, or DTC appears.

## Hardware assembly

- [ ] Bring up the three prototype boards ([Prototype PCBs](../hardware/prototype-pcbs.md); each board page lists its bring-up order): Main board 2 first on a current-limited supply with a dummy load (`XT60` feed with a `20 A` fuse near the battery, `LM74700-Q1` reverse-polarity protection, `LM5069-1` inrush limiter, load-dump TVS `SMBJ33A` or `SM8S33A` `[S]`, `LM2576HV-ADJ` `5 V` rail verified with a multimeter before connecting the ESP32 boards, two-phase boost checked at `24–28 V`), then the Faceplate board with **`A13` tied to ground** (BCM anti-theft sense line), **`B2` switched +12 V antenna amplifier output** (current-limited well under `400 mA`), steering-wheel control resistor-ladder input (`B6/B8` into `ADC1`), and the `TCAN1043H-Q1` CAN transceiver with its **hardware `TXD` kill-switch jumper** `JP1` left open ([Faceplate board](../hardware/faceplate-board.md)).
- [ ] Connect to the vehicle via a plug-in 40-pin Quadlock adapter harness that splits the car signals to the Faceplate board connector and the speaker pairs to the amplifier outputs ([Quadlock pinout](../car/quadlock-pinout.md#connector-and-terminal-part-numbers)), so the stock radio can be refitted in minutes.

## Staged verification tests

- [ ] Verify supply current at `13.8 V` and `14.4 V` on a current-limited bench power supply before connecting to vehicle power. In the car, confirm clean power-up, cranking behavior, and automatic shutdown when MM-CAN traffic stops after the 15-minute IPC timeout ([Power](../hardware/power.md#wake-and-sleep)).
- [ ] **Stage C (Presence only):** Transmit only the stock radio's periodic presence and network-management frames. Confirm the Convers+ audio menu stays visible and an `ELM327` scan shows zero new fault codes.
- [ ] **Stage D (Audio state):** Add active-source and on/off state frames; confirm Convers+ displays the selected audio source.
- [ ] **Stage E (ISO-TP text with flow control):** Transmit station/track text strings using `ID + 8` cluster flow control; verify text renders, scrolls, and clears on the Convers+ screen.
- [ ] **Stage F (Live Bluetooth metadata):** Route live `AVRCP` track titles to both the red faceplate LCD (`0x70` I²C) and Convers+ (using MP3/CD source emulation if Convers+ ignores raw Bluetooth source text `[S, MH]`).
- [ ] Verify ignition wake (`0x285`), faceplate and button PWM dimming from MM-CAN (`0x287/0x289` → `81-50` `IC1` commands), and steering-wheel audio buttons (`B6/B8`).
- [ ] **Hands-free call road test** at highway speed to evaluate microphone placement and echo cancellation on `ESP32 #1`.
- [ ] **Overnight parasitic drain check** compared against the stock vehicle sleep-current baseline, followed by a final `ELM327` DTC scan.

## Exit criteria

Stable automotive power and sleep sequencing; zero warning lamps or stored fault codes; overnight battery drain no more than about `1 mA` above the stock baseline; clear hands-free calls; and Convers+ cluster integration operating reliably through at least Stage D/E.
