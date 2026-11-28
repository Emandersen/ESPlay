# Firmware architecture

[Index](../INDEX.md) · **Status: plan [I/U].** Built up in [step 3](../steps/03-bench-emulation.md) and [step 4](../steps/04-in-car-integration.md) · See also: [Pin plan](pin-plan.md) · [Bluetooth](bluetooth.md) · [Sniffer spec](can-sniffer-spec.md) · [Navigation prompts](navigation.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [Faceplate](../car/faceplate-display.md) · [Power](../hardware/power.md)

## Framework

**ESP-IDF (FreeRTOS), no Rust** ([F17](../decisions.md#made)). Bluetooth Classic A2DP + HFP needs Bluedroid; the walinsky `a2dpSinkHfpClient` component targets ESP-IDF [S].

**ESP-IDF only, also for bench tests; no Arduino** (owner, 2026-11-24, [Q32](../open-questions.md#questions)). **Classic ESP32 only for now**; the S3 split below is a later option.

## Two-MCU Modular Split ([F25](../decisions.md#made), 2026-11-28)

Under the **2-Board Universal Radio Modernisation Architecture** ([Baseboard and final PCB](../hardware/baseboard-pcb.md#universal-2-board-final-pcb-architecture-f9-f25)):

1. **`ESP32 #1` — On Board 1 (Permanent Audio, Classic BT Audio, Mic & DSP/Amp Core):**
   - **Core 0:** **Classic Bluetooth Audio ONLY** (`Bluedroid`: `A2DP` audio sink, `AVRCP` track metadata/controls, `HFP` hands-free call client). Wi-Fi and BLE are kept **OFF** on `ESP32 #1` so its 2.4 GHz radio antenna and SRAM have zero RF coexistence contention or audio dropouts.
   - **Core 1:** Audio pipeline (`A2DP` PCM → `I2S0` stereo output to the `1..4× TAS5825M` digital Class-D amps and `PCM5122/5142` Sub DAC; `HFP` voice SCO ↔ `I2S1` microphone input; real-time `I²C` biquad filter coefficient calculation & register updates to `0x4A` and `0x4C..0x4F` commanded from `ESP32 #2`; `NVS` preset storage for presets `1–6`; `UART` link to `ESP32 #2` on Board 2).
2. **`ESP32 #2` — On Board 2 (Universal Faceplate, Car Extremities, Wi-Fi/BLE Configuration Host & Extension Controller):**
   - Has **zero Classic Bluetooth audio load**, so its 2.4 GHz radio and CPU cleanly host the wireless configuration/navigation interfaces alongside all wired hardware interfaces:
   - **Wi-Fi Web Server & BLE Configuration / Nav task (Core 0):** hosts a **Wi-Fi Access Point + HTTP Web Server** (browser-based DSP tuning GUI for 8-channel crossovers, 15-band EQ, time alignment, Sub RCA bass modulation, and faceplate/SWC mapping — works while the phone streams Bluetooth music to `ESP32 #1`!) **plus `BLE` GATT** (for Android turn-by-turn navigation prompts and quick BLE app control), forwarding DSP parameter updates to Board 1 over the inter-board `UART / I²C` link.
   - **Faceplate driver task (Core 1):** drives the stock display and reads buttons/knobs/dimming (for the Ford 6000CD `J1` profile: `125 kHz` I²C master to `0x70` `PCF8576` display on `J1-11/12`; `2.4 kHz` 6-byte I²C + `3.3 V` active-LOW `IRQ` to `IC1` on `J1-9/10/13`; hardware `PCNT` quadrature decoder + button input for the rotary volume knob on `J1-6/7/8`; [F24](../decisions.md#made)).
   - **Car extremities task:** reads the **SWC resistor ladder (`Quadlock B6/B8`)** on `ADC1`, controls **`B2` antenna remote** and amp-remote sequencing, and reads optional analog ignition/illumination inputs.
   - **MM-CAN task (feature-flagged ON/OFF in firmware):** when CAN mode is enabled, receives `0x285` ignition and `0x287/0x289` illumination on `A9/A10` and runs Convers+ radio emulation (from Stage C onward); **when programmed OFF**, the radio runs standalone without requiring any CAN bus.
   - **Extension Module Bus task (`SPI + UART + I²C + ADC/GPIO`):** communicates with any optional add-on modules plugged into Board 2's extension header — including a **3rd ESP32 co-processor** (e.g. for driving a digital TFT screen or gauges) or external sensors.

## Tasks (Logical Breakdown Across Board 1 & Board 2)

| Task | Core | Job |
|---|---|---|
| Bluetooth (Bluedroid) | 0 | A2DP sink, AVRCP metadata and controls, HFP client, PBAP (optional) |
| Audio pipeline | 1 | A2DP PCM → volume/mute → I2S out; HFP SCO ↔ I2S mic/speaker; ducking |
| CAN | 1 | TWAI receive on MM-CAN (decode ignition 0x285, dimming 0x287/0x289, reverse, speed; leads per [CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)); power-off cue when MM-CAN stops; emulation transmit (presence, state, text via ISO-TP with flow control) — only from stage C, see [Safety](../safety.md#can-bus) |
| Faceplate/UI | 1 | Drive the display, scroll text, read buttons and knobs, debounce, map to actions; dim LEDs/backlight from the CAN illumination level; read the SWC ladder (B6/B8, ADC1) |
| Power manager | 1 | Ignition from 0x285 (or the optional C21 tap), boot/shutdown sequencing, amp remote, B2 SW A+ output, mute, CAN silence before power-off and never transmit to a sleeping bus ([Power](../hardware/power.md#wake-and-sleep)) |
| Nav (BLE) | 0 | Receive turn prompts from the phone app (BLE GATT), see [Navigation prompts](navigation.md) |
| Logger | any | Serial log; optional ring buffer of CAN frames for debugging |

## Central state (one struct, updated by events)

`ignition`, `illumination_level`, `reverse`, `speed`, `source` (BT / none / phone call), `volume`, `mute`, `bt_connected`, `track {title, artist, album, position}`, `call {state, number, name}`, `nav {arrow, distance, street}`, `clock`.

Every output (display, Convers+, audio) renders from this state, so the display and the cluster always agree.

## Modes

| Mode | Behaviour |
|---|---|
| SLEEP | Rail off (preferred) or deep sleep, CAN silent. Entered when MM-CAN traffic stops (IPC 15-min timeout) [S/I] |
| BOOT | Init, audio muted, CAN listen; then presence frames (if emulation armed) |
| PLAY | BT music, track text on faceplate and Convers+ |
| CALL | Duck music, HFP audio, caller ID on displays, buttons answer/reject |
| NAV overlay | Turn prompt shown over track text for a few seconds |
| SHUTDOWN | Mute, amp off, stop CAN transmit, rail off |

## Constraints

- PSRAM-less heap is tight with Bluedroid + A2DP + HFP; measure free heap in [step 3](../steps/03-bench-emulation.md) [U] ([Q26](../open-questions.md#questions)).
- Wi-Fi off while driving (OTA at standstill only), because Wi-Fi bursts cause BT dropouts and break SCO timing [S].
- SCO callbacks must respond within about 7.5 ms [S]: keep the faceplate and CAN tasks from blocking.
- If the CPU or timing budget fails: split into two MCUs over UART (D7): ESP32 classic for Bluetooth/audio, second chip (ESP32-S3) for CAN, faceplate and UI.

The repo layout (`firmware/`, `probe/`, captures, analysis) is in [Working conventions](../conventions.md#project-file-layout-outside-docs).
