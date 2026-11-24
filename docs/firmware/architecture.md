# Firmware architecture

[Index](../INDEX.md) · **Status: plan [I/U].** Built up in [step 3](../steps/03-bench-emulation.md) and [step 4](../steps/04-in-car-integration.md) · See also: [Pin plan](pin-plan.md) · [Bluetooth](bluetooth.md) · [Sniffer spec](can-sniffer-spec.md) · [Navigation prompts](navigation.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [Faceplate](../car/faceplate-display.md) · [Power](../hardware/power.md)

## Framework

**ESP-IDF (FreeRTOS), no Rust** ([F17](../decisions.md#made)). Bluetooth Classic A2DP + HFP needs Bluedroid; the walinsky `a2dpSinkHfpClient` component targets ESP-IDF [S].

**ESP-IDF only, also for bench tests; no Arduino** (owner, 2026-11-24, [Q32](../open-questions.md#questions)). **Classic ESP32 only for now**; the S3 split below is a later option.

## Tasks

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
