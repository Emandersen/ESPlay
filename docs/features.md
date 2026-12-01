# Features

[Index](INDEX.md) · See also: [Navigation prompts](firmware/navigation.md) · [Legal notes (Denmark)](reference/legal-denmark.md) · [Firmware architecture](firmware/architecture.md)

## Features ranked by value for effort

| Rank | Feature | Hardware / Protocol Path | Notes |
|---|---|---|---|
| 1 | **Clock and date on the stock red display** | Phone time via Bluetooth / BLE, rendered on the 4-digit 7-segment clock section of the `PCF8576` display (`0x70` I²C, payload bytes `15..19` with blinking colon bit `0x40` at byte `17`) | Display protocol decoded `2026-11-28 [M]`; digit bits measured on the glass `2026-11-30 [M]`. The hours-tens digit can only show `1` or `2`, so times such as `08:30` need a different layout |
| 2 | **Track title and artist on the faceplate** | `AVRCP` metadata from `ESP32 #1` sent over UART to `ESP32 #2` and scrolled across the 12× 14-segment alphanumeric starburst character cells (`0x70` I²C) | All 14 segments of every cell, punctuation marks and the font measured on the glass `2026-11-30 [M]`, uppercase only |
| 3 | **Hands-free caller ID and answer/reject buttons** | `HFP` call control on `ESP32 #1` (`PBAP` for contact names); faceplate `PHONE_ANS (📞)` (`80-40-00-00-01-41`) and `PHONE_END (📵)` (`80-40-00-00-02-42`) decoded on `J1-9/10` | Buttons decoded `[M]`; the call handling is still to test on the bench and road |
| 4 | **Steering-wheel audio controls (`SWC`)** | `Quadlock B6/B8` resistor ladder read by `ESP32 #2` on `ADC1` (`GPIO 39`) | Mondeo Mk4 audio SWC buttons use an analogue ladder rather than CAN `[S, community]` |
| 5 | **Browser-based Wi-Fi DSP tuning GUI & BLE control** | Hosted on `ESP32 #2` (`http://192.168.4.1` + BLE GATT), configuring Main board's `4× TI TAS5830` 8-channel DSP amplifiers and `TI PCM5122` Sub RCA DAC over `UART / I²C` | Completely isolated from `ESP32 #1`'s Bluetooth audio radio |
| 6 | **Turn-by-turn navigation prompts** | Android app sends next-turn arrow and distance over BLE to `ESP32 #2` for temporary display overlay | [Navigation prompts](firmware/navigation.md) |
| 7 | **Long-press voice assistant trigger** | `HFP` voice recognition (`BVRA`) in ESP-IDF `[S]` | Triggered via faceplate or steering-wheel button |
| 8 | **Reverse gear audio ducking** | Decoded from MM-CAN `0x433` bit `D4.1` `[S, community]` (no dedicated reverse wire on the Mondeo Mk4 Quadlock) | |
| 9 | **Convers+ instrument cluster integration (required)** | `ESP32 #2` emulates the factory radio on 125 kbps MM-CAN (`A9/A10`) | [Convers+ emulation](emulation/convers-plus-emulation.md) |
| 10 | **Vehicle warning chimes / parking sensor tones** | Synthesized by Main board if Phase 3 CAN captures show the stock radio generated any vehicle chimes | Verify during [MM-CAN traffic capture](steps/01e-y-harness-capture.md) |
| 11 | **Firmware updates** | `ESP32 #2`: Wi-Fi OTA while parked. `ESP32 #1` keeps Wi-Fi off, so it is flashed over the USB port of its plug-in dev board | |
| 12 | **Speed-dependent volume (`GALA`)** | Vehicle speed from MM-CAN (if present on `0x201` `[U]`) | Optional |

### Out of scope

- **On-board FM/AM tuner:** Not built. **DAB+ moved into scope on 2026-12-01** as a separate, optional shielded board with its own MCU, plugged into a header on Main board 1 ([Pin plan](firmware/pin-plan.md#dab-board-link-esp32-1-decided-2026-12-01-i)); until it exists, radio and podcasts stream from the phone over Bluetooth `A2DP`. Either way, Faceplate board still reproduces the stock **`B2` (`SW A+`) switched +12 V output** (`< 400 mA`) so the vehicle's rear window antenna amplifier remains properly powered as in the factory harness ([Quadlock pinout](car/quadlock-pinout.md#block-b-12-pins--xy-black)).
- **HS-CAN powertrain telemetry:** The replacement radio connects exclusively to the 125 kbps MM-CAN infotainment bus (`A9/A10`) and never touches the 500 kbps HS-CAN bus.
- **BCM clock-setting writes (`0x100`):** Out of scope in accordance with the project's strict no-diagnostic-writes rule.
