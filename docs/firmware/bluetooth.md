# Bluetooth

[Index](../INDEX.md) · See also: [Firmware architecture](architecture.md) · [ESP32](../hardware/esp32.md) · [Audio and DSP](../hardware/audio-dsp.md) · [Navigation prompts](navigation.md) · [Features](../features.md)

Music, metadata, calls and the nav link. Sources: [ESP32, Bluetooth, audio](../reference/sources.md#esp32-bluetooth-audio).

## Profiles

| Profile | Use | Library |
|---|---|---|
| A2DP sink | Music from the phone | walinsky `a2dpSinkHfpClient` (ESP-IDF) [S], or ESP-IDF's own Bluedroid A2DP sink API [U]. (No Arduino, also not for bench tests: [Q32](../open-questions.md#questions), [F17](../decisions.md#made)) |
| AVRCP | Play/pause/skip, title/artist/album | walinsky component [S] |
| HFP client | Calls: answer, reject, dial, caller ID, voice assistant (BVRA) | walinsky component; ESP-IDF `esp_hf_client_*` [S] |
| PBAP | Phonebook for caller names | walinsky component (to SPIFFS) [S] |
| BLE GATT | Turn prompts from a phone app | ESP-IDF BLE; check coexistence with A2DP [U] |

walinsky's component is new and lightly used (222 downloads, 0 dependents when checked, no documented in-car use) [S]. Treat it as promising, not proven.

## Calls: the real risk

- SCO audio has no retransmission; callbacks must respond within about 7.5 ms [S].
- Wi-Fi must be off during calls [S].
- CVSD (narrowband 8 kHz) is the baseline; mSBC wideband needs an external codec on the HCI path for this component [S].
- Software echo cancellation on a classic ESP32 costs about 30-50 MHz CPU and 10-30 ms (third-party figure); Espressif's AEC targets S3-class chips [S].
- Mitigations: directional mic near the headliner, duck/mute the amp during calls, keep the mic lead short and shielded.
- Test in [step 4](../steps/04-in-car-integration.md) at speed (D4, [Q27](../open-questions.md#questions)). Fallback: dedicated BT module with DSP (BM83 / QCC30xx), ESP32 keeps CAN/faceplate/UI over UART.

## Alternatives rejected

ESP32-S3/C3 (BLE only), Pico W (no HFP) — see [ESP32](../hardware/esp32.md#alternatives-looked-at). Classic BLE audio streaming isn't a substitute for A2DP with phones today [U].

## Bench test plan

All bench tests in ESP-IDF on the classic ESP32 ([F17](../decisions.md#made)).

1. Pair, play music into a PCM5102A/headphones.
2. Read AVRCP metadata, print to serial.
3. Make a call with a mic on the bench, record echo and dropouts.
4. Run A2DP + HFP + TWAI receive + a dummy faceplate task together; log free heap and task timing ([step 3](../steps/03-bench-emulation.md)).
