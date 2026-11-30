# Bench faceplate and Bluetooth prototype (Phase 2 & Emulation Stage B)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Faceplate teardown and J1 protocol decode](02-bench-faceplate.md) · Next: [In-car perfboard integration](04-in-car-integration.md)

**Prerequisites:** [Faceplate teardown and J1 protocol decode](02-bench-faceplate.md) (all 14 `J1` pins and protocols decoded on `2026-11-28 [M]`). Because the faceplate and Bluetooth subsystems operate independently of the vehicle's CAN bus, Phase 2 runs now on the bench while the Stage B CAN rehearsal runs in Phase 3 after the [MM-CAN traffic capture](01e-y-harness-capture.md).
**References:** [Firmware architecture](../firmware/architecture.md) · [Bluetooth](../firmware/bluetooth.md) · [Pin plan](../firmware/pin-plan.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md#staged-verification-gates) · [Level shifters](../hardware/level-shifters.md) · [Faceplate and display](../car/faceplate-display.md) · [Faceplate log](../logs/faceplate-log.md) · [CAN transceiver](../hardware/can-transceiver.md)

**Goal:** Drive the stock Ford 6000 CD faceplate from `ESP32 #2` on the bench, map the 40-byte segment RAM bitmap for the 12× 14-segment alphanumeric characters and 4-digit clock, and verify the dual-ESP32 architecture (`ESP32 #2` faceplate + Wi-Fi/BLE DSP configuration host ↔ `ESP32 #1` Classic Bluetooth `A2DP/HFP/AVRCP`). **Important: Do not gut or modify the stock radio main board yet—simply unplug the 14-wire grey `J1` ribbon cable so the main board stays intact for the Phase 3 MM-CAN traffic capture.**

## Tasks

### 1. Faceplate bring-up (`ESP32 #2` on the `J1` tap wires)

**Progress 2026-11-30 `[M]`:** the first bench bring-up worked with firmware in `probe/faceplate-emu/`. Text on the LCD, all 25 buttons, knob rotation and both dimmers work, with no level shifters and no external resistors (wiring in [Faceplate and display](../car/faceplate-display.md#bench-bring-up-with-the-esp32-2026-11-30)). The LCD RAM map (characters, punctuation, status icons, clock) was completed by a manual bit-by-bit check the same day. Every character segment, the clock digits and all icons were then located on the glass with the calibrator tools (see [LCD RAM layout](../car/faceplate-display.md#lcd-ram-layout-bench-decode-2026-11-30)). Still open in this task: knob push (re-solder `J1-8`) and the cavity measurements. The bullets below keep the original plan. Where they mention level shifters, an ESP32 acting as master on `J1-9/10`, or hardware `PCNT` for the knob, the bench result above supersedes them: no shifters, ESP32 as I²C slave on `J1-9/10`, and the encoder polled on `GPIO 32/33`.

- [ ] Unplug the 14-wire grey ribbon from the stock main board. Supply the faceplate's power rails on `J1`: **`J1-1/2/14` = `GND`**, **`J1-3 (Purple)` = `~3.1–3.3 V`** (`IC1` VDD), and **`J1-5 (Grey)` = current-limited `12 V`** (LED backlight supply rail; keep 12 V strictly isolated from the breadboard and all ESP32 pins).
- [ ] Connect `ESP32 #2` to the decoded `J1` signal lines ([Faceplate log](../logs/faceplate-log.md#connector-j1-pin-table)):
  - **Display I²C (`~125 kHz`, addr `0x70`):** `J1-11 (Blue, SDA)` and `J1-12 (Blue-up, SCL)` via a 3.3 V ↔ 5 V open-drain level shifter (`BSS138` or short-lead `TXS0108E`, or verify whether `3.3 V` pull-ups satisfy the display module's `VIH` once the main board's 5 V pull-ups are unplugged). Transmit the 12-byte command header `70-80-C8-80-00-80-E0-80-F8-80-F0-40` + 40-byte segment payload and confirm custom text renders on the red segmented LCD.
  - **Faceplate `IC1` Bus (`~2.4 kHz` I²C + `3.3 V` active-LOW `IRQ`):** `J1-9 (White, SDA)` and `J1-10 (Yellow, SCL)` (via level shifter / open-drain pull-up) + `J1-13 (Orange, IRQ)` (direct `3.3 V` GPIO output via `1 kΩ`). Pull `J1-13` LOW `~300 µs` before START and send `81-50-1E-64-1F-F1` to illuminate the red display and the button LEDs at 100% (byte 2 = buttons, byte 3 = LCD; button LED colour unconfirmed `[U]`); sweep `<BtnPWM>` and `<DispPWM>` with `81-50-<BtnPWM>-<DispPWM>-1F-<Chk>`, decode all 25 buttons (`80-40-B0-B1-B2-Chk` and `80-43-00-00-00-43`), and reply with key acknowledgement `81-70-00-00-00-70`.
  - **Rotary Volume Knob (`3.3 V` direct):** Connect `J1-6 (Green, Phase A)`, `J1-7 (Red, Phase B)`, and `J1-8 (Red-up, Push)` with `10 kΩ` pull-ups to `3.3 V` into `ESP32 #2`'s hardware `PCNT` quadrature decoder and GPIO input.
- [ ] Map the complete 14-segment character font (`A–Z`, `0–9`, punctuation) and status icon bit positions across the 40-byte display RAM payload.
- [ ] Measure the **radio cavity and chassis dimensions** (`width, height, depth, rear heatsink mounting holes, and Quadlock connector position`).

### 2. Dual-ESP32 split (`ESP32 #1` Audio/BT Core ↔ `ESP32 #2` Faceplate & Wi-Fi/BLE Host)
- [ ] On **`ESP32 #1`**: run Classic Bluetooth (`A2DP` stereo audio into the bench `PCM5102A` DAC on `GPIO 26/25/13`, `AVRCP` track metadata and transport control, and `HFP` hands-free call audio) with Wi-Fi and BLE permanently disabled ([Bluetooth](../firmware/bluetooth.md#bench-test-plan)).
- [ ] On **`ESP32 #2`**: run the **Wi-Fi Web Server (`http://192.168.4.1` DSP, EQ, crossover, and subwoofer tuning GUI) + `BLE` navigation/control GATT service**, linked to `ESP32 #1` over `UART`. Verify that adjusting volume or DSP parameters in the browser UI or pressing faceplate buttons updates `ESP32 #1` in real time and scrolls `AVRCP` track titles across the stock red 6000 CD display with zero audio dropouts.

### 3. Desk-bus CAN rehearsal (Emulation Stage B — runs in Phase 3 after `1E` CAN capture)
- [ ] Connect a two-node isolated bench CAN bus (`ESP32 #2` + `"CAR"` transceiver on one end, second ESP32 + `"BENCH"` transceiver acting as a **fake instrument cluster** on the other end, with 120 Ω termination at both ends). Replay the cluster frames from the [MM-CAN traffic capture](01e-y-harness-capture.md) and verify that `ESP32 #2` wakes, responds to ISO-TP flow control (`ID + 8`), and enters sleep within ~1 second of bus silence ([Power](../hardware/power.md#wake-and-sleep)). Also test the firmware configuration toggle that disables CAN completely for standalone operation.

## Exit criteria

Custom text and clock driven on the stock red segmented display; 40-byte 14-segment character bitmap documented; all 25 pushbuttons, rotary volume encoder, and PWM backlight dimming working from `ESP32 #2`; Bluetooth audio and Wi-Fi/BLE configuration link running cleanly across the dual-ESP32 UART link; and radio cavity dimensions measured.
