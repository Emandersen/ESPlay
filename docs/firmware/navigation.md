# Navigation prompts (turn-by-turn)

[Index](../INDEX.md) · See also: [Features](../features.md) (rank 5) · [Bluetooth](bluetooth.md) · [Legal notes (Denmark)](../reference/legal-denmark.md) · [Faceplate](../car/faceplate-display.md)

Sources: [Navigation, legal](../reference/sources.md#navigation-legal).

- Android: an app reads the Google Maps notification (NotificationListenerService) and sends the next turn and distance to the ESP32 over BLE. Open-source starting points: gmapsparser (Kotlin, last push 2022) and gmaps_nav_hud_frame (Flutter, updates about once a minute) [S]. Fragile: Google can change the notification format.
- More robust: OsmAnd, which has an official external API [U to re-verify].
- Google's terms bar its Directions API in vehicle-embedded devices [S], so the prompt logic must stay on the phone.
- iOS has no equivalent route [U].
- Display: arrow icon plus distance on the segmented display (what the segments allow is unknown until [step 2](../steps/02-bench-faceplate.md)), possibly a short text on Convers+.
- On the ESP32: BLE GATT receive in the Nav task; shown as the NAV overlay mode ([Firmware architecture](architecture.md#operating-modes)). BLE coexistence with A2DP is unverified [U].
