# Faceplate log

[Index](../INDEX.md) · Filled in [step 2](../steps/02-bench-faceplate.md) · See also: [Faceplate and display](../car/faceplate-display.md) · [Pin plan](../firmware/pin-plan.md)

## Summary

| Field | Value |
|---|---|
| Radio Ford part number / date code | |
| Variant (6000CD square/oval, Sony, nav); expected 6000CD BS7T-18C815-AD, oval | |
| Display type (LCD / VFD), segmented or dot-matrix (K11), colour | |
| Characters / icons available | |
| Driver chip(s) and markings (photo) | |
| Driver on faceplate or main board | |
| Faceplate has its own microcontroller? | |
| Connector type (FFC / FPC / board-to-board / wires), pin count, pitch (mm, calipers) | |
| Logic level (3.3 V / 5 V); expected 3.3 V [I] | |
| Supplies needed (V, mA) | |
| Backlight type (LED/bulb) and supply | |
| Buttons: matrix / ladder / serial from a faceplate MCU | |
| Knobs: rotary encoders (A/B) or pots | |
| Wakes on bench without CAN? (if yes, the desk-bus replay is skipped, [Q23](../open-questions.md#questions)) | |
| Bench wake: which of this car's captured frames were replayed (capture folder, IDs, rates) | |
| Radio info shown by presets 1+6 (part number, firmware, serial) | |
| Protocol (SPI / I2C / custom), clock rate | |
| Radio cavity: width, height, depth, cage tabs, mounting points, usable space behind the faceplate ([Q30](../open-questions.md#questions)) | |

## Connector pin table

Fill V powered and the DMM class **before** attaching any ESP32 wire ([step 2](../steps/02-bench-faceplate.md#powered-bench-session-before-gutting)). Classes [I]: supply/idle logic, raw LCD drive (steady fraction), active data/clock, 5 V (divider), LED rail 8-14 V, VFD 20-35 V (never connect).

| Pin | Function (guess → confirmed) | V unpowered | V powered | DMM class | Ω to GND | Connects to | Tap (series R / divider / none) | Signal (file, level, rate) | Label |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |
| 2 | | | | | | | | | |
| 3 | | | | | | | | | |

## Signal captures

Method ([Q29](../open-questions.md#questions), answered 2026-11-25; no logic analyser, [F16](../decisions.md#made)): an ESP32 as a sampler with the **ok-home/logic_analyzer** ESP-IDF component (16 ch, up to 40 MHz, about 50 000 samples, so set a trigger [S, [README](https://github.com/ok-home/logic_analyzer)]), files opened in PulseView; plus the ESP32's own **UART RX** for long streams if the link is UART. Never through the TXS0108E.

| File (.bin / .sr / UART log) | Action (boot, key, knob, text change, dimming replay) | Lines captured | Tool / sample rate / trigger | Notes |
|---|---|---|---|---|
| | | | | |

## Photos

| File | What |
|---|---|
| | |
