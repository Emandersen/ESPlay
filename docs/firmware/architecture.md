# Firmware architecture

[Index](../INDEX.md) · Implemented across [Bench faceplate and Bluetooth prototype](../steps/03-bench-emulation.md) and [In-car prototype integration](../steps/04-in-car-integration.md) · See also: [Pin plan](pin-plan.md) · [Bluetooth](bluetooth.md) · [CAN sniffer spec](can-sniffer-spec.md) · [Navigation prompts](navigation.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [Faceplate and display](../car/faceplate-display.md) · [Power](../hardware/power.md)

## Framework

All firmware is written in **ESP-IDF (C/C++, FreeRTOS)** targeting the classic ESP32 (`ESP32-D0WD-V3` / `ESP32-WROOM-32E`). Classic Bluetooth `A2DP` + `HFP` uses ESP-IDF's Bluedroid stack (`a2dpSinkHfpClient` / `esp_hf_client_*` `[S]`).

## Dual-ESP32 Modular Split (`2026-11-28`)

Under the **2-Board Universal Radio-Modernisation Architecture** ([Baseboard and final PCB](../hardware/baseboard-pcb.md)), firmware responsibilities divide cleanly across two classic ESP32 microcontrollers connected over an inter-board `UART` link (a 2 × 3 Micro-Fit cable on the prototype, see [Prototype PCBs](../hardware/prototype-pcbs.md#board-to-board-cables)):

1. **`ESP32 #1` — On Main board (Permanent Audio, Classic BT Audio, Mic & DSP/Amp Core):**
   - **Core 0:** **Dedicated exclusively to Classic Bluetooth Audio** (`Bluedroid`: `A2DP` stereo sink, `AVRCP` track metadata and transport controls, `HFP` hands-free call client). Wi-Fi and BLE remain **permanently disabled** on `ESP32 #1` so its 2.4 GHz radio and internal SRAM experience zero RF coexistence time-slicing or audio dropouts.
   - **Core 1:** Real-time audio and DSP control pipeline (`A2DP` PCM stream → `I2S0` stereo output broadcasting to the `1..4× TI TAS5830` digital Class-D DSP amplifiers and `TI PCM5122/5142` Subwoofer DAC; `HFP` voice SCO ↔ `I2S1` microphone input; real-time `I²C` biquad filter coefficient calculation and register updates to `0x4C` and `0x60..0x63` commanded from `ESP32 #2`; `NVS` preset storage; and inter-board `UART` link to `ESP32 #2`).
2. **`ESP32 #2` — On Faceplate board (Universal Faceplate, Car Extremities, Wi-Fi/BLE Configuration Host & Extension Controller):**
   - Carries **zero Classic Bluetooth audio traffic**, leaving its 2.4 GHz radio and dual cores free to host wireless tuning and navigation interfaces alongside all physical car and faceplate I/O:
   - **Wi-Fi Web Server & BLE Configuration / Navigation task (Core 0):** Hosts a **Wi-Fi Access Point + HTTP Web Server** (`http://192.168.4.1` browser-based DSP tuning GUI for 8-channel crossovers, 15-band parametric EQ, time alignment, Sub RCA bass modulation, and button mapping—usable live while a phone streams Bluetooth music to `ESP32 #1`) **plus `BLE` GATT** (for Android turn-by-turn navigation prompts and quick BLE app adjustments), forwarding DSP parameter updates to Main board over the inter-board `UART` link.
   - **Faceplate `J1` driver task (Core 1):** Drives the stock red segmented display and reads all faceplate controls (`125 kHz` I²C master to `0x70` `PCF8576` display on `J1-11/12`, 52 bytes/frame; `2.4 kHz` 6-byte I²C + `3.3 V` active-LOW `IRQ` to faceplate MCU `IC1` on `J1-9/10/13` for all 25 buttons and PWM backlight dimming; and hardware `PCNT` quadrature decoding + GPIO button input for the center rotary volume knob on `J1-6/7/8`).
   - **Car extremities task:** Samples the **steering-wheel control (`SWC`) resistor ladder (`Quadlock B6/B8`)** on `ADC1` (`GPIO 39`), controls the **`B2` (`SW A+`) switched +12 V antenna amplifier output** (the amplifier `/PDN` and sub remote sit on `ESP32 #1`), switches the faceplate backlight rail (`J1-5`, `GPIO 2`), and reads the optional analog ignition sense (`GPIO 34`; illumination arrives over CAN).
   - **MM-CAN task (feature-flagged ON/OFF in firmware):** When CAN mode is enabled, decodes `0x285` ignition and `0x287/0x289` illumination on `A9/A10` and runs Convers+ radio emulation (from Stage C onward); **when programmed OFF**, the system operates standalone in non-CAN vehicles.
   - **Extension Module Bus task (`I²C`):** Communicates with optional expansion modules plugged into the Faceplate board's 1 × 5 extension header (5 V, 3.3 V, ground and the display I²C bus), such as auxiliary cabin sensors or a small display.

## Task breakdown across Main board and Faceplate board

| Task | MCU & Core | Responsibility |
|---|---|---|
| Bluetooth Classic (`Bluedroid`) | `ESP32 #1` · Core 0 | `A2DP` audio sink, `AVRCP` metadata and transport control, `HFP` call client, optional `PBAP` |
| Audio & DSP controller | `ESP32 #1` · Core 1 | `A2DP` PCM → `I2S0` out; `HFP` SCO ↔ `I2S1` mic/speaker; live `I²C` biquad EQ/crossover/subwoofer register updates to `TAS5830` (`0x60..0x63`) and `PCM5122` (`0x4C`) |
| Power board and cooling | `ESP32 #1` | Sets the amplifier rail with the filtered PWM on `GPIO 27`, raises `BOOST_EN` (`GPIO 23`) and the sub-amp remote (`GPIO 2`) only after the `LM5069` power-good (`GPIO 39`), watches the rail (`GPIO 36`) and the amplifier fault line (`GPIO 34`), and runs the fan (PWM `GPIO 15`, tach `GPIO 14`, full power-off `GPIO 5`); lowers the volume on the `TAS5830` 106 °C warning ([Amplifier board](../hardware/amplifier-board.md)) |
| DAB+ receiver link | `ESP32 #1` | Receives DAB+ audio on `I2S0` data-in (`GPIO 4`) on the same clocks as the amplifier output and controls the DAB+ board's MCU over the shared I²C bus at `0x30` ([DAB+ board](../hardware/dab-board.md)) |
| Wi-Fi Web UI & BLE Nav | `ESP32 #2` · Core 0 | HTTP DSP tuning web server (`192.168.4.1`) and BLE GATT receiver for turn-by-turn navigation prompts ([Navigation prompts](navigation.md)) |
| Faceplate `J1` & SWC UI | `ESP32 #2` · Core 1 | `125 kHz` LCD I²C (`0x70`), `2.4 kHz` `IC1` key/dimmer I²C (`0x80/0x81` + `J1-13 IRQ`), `PCNT` rotary volume encoder (`J1-6/7/8`), and `ADC1` SWC ladder (`B6/B8`) |
| MM-CAN & Convers+ emulation | `ESP32 #2` · Core 1 | TWAI 125 kbps receive (`0x285` ignition, `0x287/0x289` dimming, `0x433` reverse) and staged Convers+ emulation transmit (from Stage C onward; [Safety](../safety.md#can-bus)) |
| Power & sleep manager | `ESP32 #2` & `#1` | A hardware wake circuit (CAN activity or the `C21 pin 17` ignition tap) switches the `5 V` rail on, since the ESP32s are unpowered while parked; once awake, follow `0x285`, pop-free amplifier remote sequencing, `B2` antenna supply control, and complete CAN silence + rail shutdown after the 15-minute IPC timeout ([Power](../hardware/power.md#wake-and-sleep)) |

## Shared system state

Both microcontrollers synchronize a central state model over the inter-board UART link:
`ignition`, `illumination_level`, `reverse`, `speed`, `source` (`BT` / `none` / `phone_call`), `volume`, `mute`, `bt_connected`, `track {title, artist, album, position}`, `call {state, number, name}`, `nav {arrow, distance, street}`, `dsp_preset`, and `clock`.

Every visual and audio output (the 14-segment red faceplate LCD, the Convers+ cluster screen, and the Main board DSP amplifiers) renders from this shared state so the faceplate and instrument cluster stay synchronized.

## Operating modes

| Mode | System behavior |
|---|---|
| `SLEEP` | Switched power rails off, CAN transceiver silent. Entered within ~1 s after MM-CAN traffic ceases (15-minute IPC timeout) `[S/I]` |
| `BOOT` | Initialize peripherals with amplifiers muted (`GPIO 12` pulled low), listen on MM-CAN, configure `TAS5830` / `PCM5122` registers over `I²C`, then unmute |
| `PLAY` | Stream Bluetooth `A2DP` audio, scroll `AVRCP` track title/artist on the red segmented LCD and Convers+, allow live Wi-Fi/BLE DSP tuning on `ESP32 #2` |
| `CALL` | Duck/mute music, route `HFP` voice audio to front speakers, display caller ID on the red LCD and Convers+, map `PHONE_ANS` / `PHONE_END` buttons |
| `NAV` overlay | Temporarily display turn direction and distance on the segmented LCD when a BLE navigation prompt arrives |
| `SHUTDOWN` | Mute amplifiers, drop `BOOST_EN` and the sub remote on `ESP32 #1`, disable the `B2` antenna feed, cease CAN transmission, then `ESP32 #2` releases `ENABLE` (`GPIO 15`) so the power board switches off |

## Timing and resource constraints

- **Zero RF contention:** Keeping Wi-Fi and BLE off on `ESP32 #1` while `ESP32 #2` hosts the Wi-Fi Web Server and BLE GATT service completely avoids the classic ESP32 shared-antenna time-slicing glitches that would otherwise disrupt `A2DP` and `HFP` SCO audio (`~7.5 ms` callback deadline `[S]`).
- **Firmware updates:** `ESP32 #2` takes Wi-Fi OTA updates only while the vehicle is parked; `ESP32 #1` keeps Wi-Fi off and is flashed over the USB port of its plug-in dev board.
