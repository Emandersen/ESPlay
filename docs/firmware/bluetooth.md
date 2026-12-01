# Bluetooth audio, hands-free calls & metadata

[Index](../INDEX.md) · See also: [Firmware architecture](architecture.md) · [ESP32](../hardware/esp32.md) · [Audio and DSP](../hardware/audio-dsp.md) · [Navigation prompts](navigation.md) · [Features](../features.md)

Classic Bluetooth audio streaming, track metadata, and hands-free call handling on `ESP32 #1` (Main board), plus BLE navigation/configuration on `ESP32 #2` (Faceplate board). Sources: [ESP32, Bluetooth, audio](../reference/sources.md#esp32-bluetooth-audio).

## Bluetooth profiles across the Dual-ESP32 split

| Profile | MCU | Role | ESP-IDF Implementation |
|---|---|---|---|
| **`A2DP` sink** | `ESP32 #1` (Main board) | Stereo music streaming from phone → `I2S0` (`4× TI TAS5830` + `PCM5122` Sub DAC) | ESP-IDF Bluedroid `A2DP` sink / `walinsky/a2dpSinkHfpClient` `[S]` |
| **`AVRCP`** | `ESP32 #1` (Main board) | Play/pause/skip transport control + track title/artist/album metadata (forwarded over UART to `ESP32 #2` for the red LCD & Convers+) | ESP-IDF Bluedroid `AVRCP` `[S]` |
| **`HFP` client** | `ESP32 #1` (Main board) | Hands-free calls: answer, reject, dial, caller ID, voice assistant (`BVRA`), `I2S1` microphone input | ESP-IDF `esp_hf_client_*` `[S]` |
| **`PBAP`** | `ESP32 #1` (Main board) | Phonebook contact lookup for incoming caller names | `walinsky` component `[S]` |
| **`BLE` GATT** | `ESP32 #2` (Faceplate board) | Turn-by-turn navigation prompts from phone app + live DSP tuning (alongside `ESP32 #2`'s Wi-Fi Web Server) | ESP-IDF NimBLE / Bluedroid BLE on `ESP32 #2` (zero RF contention with `ESP32 #1`!) |

## Hands-free call quality considerations

- **Strict SCO timing & zero RF contention:** Bluetooth `HFP` SCO voice packets have no retransmission and require callback responses within `~7.5 ms` `[S]`. Dedicating `ESP32 #1` on Main board exclusively to Classic Bluetooth (with Wi-Fi and BLE permanently off on `ESP32 #1`, and all faceplate/CAN/Wi-Fi/BLE tasks offloaded to `ESP32 #2` on Faceplate board) eliminates 2.4 GHz radio coexistence dropouts and CPU starvation.
- **Audio bandwidth & echo cancellation:** Narrowband `CVSD` (`8 kHz`) is the standard baseline (`mSBC` `16 kHz` wideband requires external HCI codec routing `[S]`). Acoustic echo is mitigated by mounting the microphone near the headliner away from the door speakers, using shielded microphone cabling, and muting/ducking rear and subwoofer channels during active calls.
- **Highway road test:** Call clarity at highway speed is verified during [In-car perfboard integration](../steps/04-in-car-integration.md); if hardware echo cancellation is ever desired, a dedicated Bluetooth voice module with hardware cVc DSP (`BM83` / `QCC30xx`) can be paired with Main board.

## Bench test plan

All bench tests run in ESP-IDF on the classic ESP32 ([Bench faceplate and Bluetooth prototype](../steps/03-bench-emulation.md)):

1. Pair a smartphone to `ESP32 #1` and stream `A2DP` stereo music into the bench `PCM5102A` `I²S` DAC (`GPIO 26/25/13`).
2. Decode `AVRCP` track title and artist strings on `ESP32 #1`, transmit them over the inter-board UART link to `ESP32 #2`, and render them on the stock Ford 6000 CD red segmented display (`0x70` I²C).
3. Place a hands-free `HFP` test call using a bench microphone on `I2S1` (`GPIO 32/33/35`) and verify clean transitions between music playback and call audio.
4. Simultaneously connect to `ESP32 #2`'s Wi-Fi DSP Tuning Web UI (`http://192.168.4.1`) and verify zero audio glitches on `ESP32 #1`.
