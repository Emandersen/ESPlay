# Features

[Index](INDEX.md) · See also: [Navigation prompts](firmware/navigation.md) · [Legal notes (Denmark)](reference/legal-denmark.md) · [Firmware architecture](firmware/architecture.md)

## Features ranked by value for effort [U, judgement]

| Rank | Feature | Depends on | Notes |
|---|---|---|---|
| 1 | Clock and date on the faceplate | Phone time over BLE/Bluetooth, or RTC | Trivial once the display works |
| 2 | Track title/artist on the faceplate | AVRCP metadata [S] | Segmented display limits characters |
| 3 | Caller ID, answer/reject on buttons | HFP [S]; names need PBAP [U] | |
| 4 | Steering-wheel controls mapped | B6/B8 resistor ladder into ADC1 (Mondeo Mk4: SWC are not on CAN [S, community]; the Fiesta 0x2D5 lead does not match) | [Step 1B](steps/01b-resistance.md), [1E](steps/01e-y-harness-capture.md); voice/phone keys may come over LIN/CAN [I] |
| 5 | Turn prompts from the phone | Android app | [Navigation prompts](firmware/navigation.md) |
| 6 | Long-press voice assistant | HFP voice recognition (BVRA) in ESP-IDF [S] | |
| 7 | Reverse trigger (mute, camera) | CAN only (no reverse wire on the Mondeo [S, community]; lead 0x433 D4.1 on MM-CAN) | |
| 8 | Speed, coolant, fuel, trip data | OBD PIDs on HS-CAN, needs a second bus [I] | Out of scope for now ([F7](decisions.md#made)) |
| 9 | OBD fault read/clear | | ELM327 covers this |
| 10 | Chimes / parking-sensor tones | Stock radio may have generated them; needs own chime from decoded CAN [I] | Check in [1E](steps/01e-y-harness-capture.md) |
| 11 | **Convers+ text (required)** | Radio emulation | [Convers+ emulation](emulation/convers-plus-emulation.md) |
| 12 | OTA updates | Wi-Fi, standstill only (Wi-Fi disrupts BT) [S] | |
| 13 | Speed-dependent volume | CAN speed only (no speed wire on the Mondeo [S, community]; on MM-CAN unconfirmed [U]) | Optional |
| 14 | Speed-limit warning, TPMS, SD player, phonebook browsing | | Low value or high effort; BLE scanning conflicts with A2DP [S] |

Not planned: FM/RDS, DAB+ on the ESP32. Use the phone for radio over A2DP. The aerial stays unused by the ESP32. The baseboard still reproduces the stock B2 SW A+ output that most likely powers the antenna amplifier ([Quadlock pinout](car/quadlock-pinout.md#block-b-12-pins--xy-black)), so the harness behaves as with the stock radio [I].

Also from the Mondeo Mk4 sources: the stock radio could set the car clock via 0x100, a BCM write that is out of scope unless the owner decides; Convers+ reportedly shows no Bluetooth track text, which limits rank 11 ([Convers+ emulation](emulation/convers-plus-emulation.md#staged-gates)) [S, community].
