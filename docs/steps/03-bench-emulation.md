# Step 3: Bench: drive the faceplate, Bluetooth, CAN rehearsal (stage B)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 2](02-bench-faceplate.md) · Next: [Step 4](04-in-car-integration.md)

**Depends on:** [Step 2](02-bench-faceplate.md) (faceplate protocol), [Step 1E](01e-y-harness-capture.md) (captures for replay).
**Uses:** [Firmware architecture](../firmware/architecture.md) · [Bluetooth](../firmware/bluetooth.md) · [Pin plan](../firmware/pin-plan.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md#staged-gates) · [Level shifters](../hardware/level-shifters.md) · [Faceplate](../car/faceplate-display.md) · [CAN transceiver](../hardware/can-transceiver.md)

**Goal:** everything works on a breadboard before it goes near the car. **No car connection in this step. No 12 V on the breadboard.**

## Tasks

### Faceplate
- [ ] Faceplate (gutted radio, button PCB only) powered from a bench supply (its own rails), ESP32 wired per the [Pin plan](../firmware/pin-plan.md), level shifters only if 5 V. Here the ESP32 is the only driver of the faceplate lines, so the owned TXS0108E is acceptable for 5 V lines with short wires ([Level shifters](../hardware/level-shifters.md#button-pcb-which-shifter-decide-after-step-2)).
- [ ] ESP32 shows text and icons on the **stock** display ([F20](../decisions.md#made), using the protocol decoded in [step 2](02-bench-faceplate.md)); read every button and knob.
- [ ] Map the segment/character set (which letters can be shown).

### Bluetooth
- [ ] A2DP music to a PCM5102A (3.3 V, 3-wire I2S: BCK/LRCK/DIN on GPIO26/25/13, SCK tied low so the PLL runs from BCK [S]) or headphones, in ESP-IDF ([F17](../decisions.md#made)); AVRCP metadata to the display ([Bluetooth](../firmware/bluetooth.md#bench-test-plan)).
- [ ] HFP call with a bench mic; note echo and dropouts.

### CAN rehearsal (emulation stage B, isolated bench bus only)
- [ ] Two-node bench bus: main ESP32 + module, older ESP32 + module as **fake cluster**, 120 Ω at each end (the module that kept its terminator, see [CAN transceiver](../hardware/can-transceiver.md#termination-resistor-check-before-use)). The bench bus must not be connected to the car; both modules powered from 3.3 V [S]. The fake-cluster tool lives in `probe/` ([Working conventions](../conventions.md#project-file-layout-outside-docs)).
- [ ] Fake cluster replays the cluster side of the captures (including flow-control replies).
- [ ] Main ESP32 sends the radio's recorded frames at recorded rates; check against the captures.
- [ ] Rehearse the sleep behaviour: fake cluster stops sending → main ESP32 goes silent within ~1 s and never transmits again until traffic resumes ([Power](../hardware/power.md#wake-and-sleep)).

### DSP clocking (if the DSP candidate is an ADAU1701 board)
- [ ] Test clocking per [Audio and DSP](../hardware/audio-dsp.md#clocking-who-is-i2s-master) (ESP32 I2S in slave mode, clocks from the ADAU1701 output port) [S]/[I].

### Combined
- [ ] Run Bluetooth + faceplate + CAN tasks together. Log free heap, task timing, dropouts ([Q26](../open-questions.md#questions)). Decide D7 (one or two MCUs).

## Exit criteria

Text on the display, all buttons read, BT music plays, a call works on the bench, stage B passes, heap figures recorded.
