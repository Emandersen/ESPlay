# Step 3: Bench: drive the faceplate, Bluetooth, CAN rehearsal (stage B)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 2](02-bench-faceplate.md) · Next: [Step 4](04-in-car-integration.md)

**Depends on:** [Step 2](02-bench-faceplate.md) (faceplate J1 protocol — **done 2026-11-28 [M], [F24](../decisions.md#made)**). Under the faceplate-first order ([F21](../decisions.md#made)), the faceplate & Bluetooth parts of Step 3 run **now (Phase 2)** before [Step 1E](01e-y-harness-capture.md); only the CAN stage-B rehearsal below waits for the Phase 3 [1E](01e-y-harness-capture.md) captures.
**Uses:** [Firmware architecture](../firmware/architecture.md) · [Bluetooth](../firmware/bluetooth.md) · [Pin plan](../firmware/pin-plan.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md#staged-gates) · [Level shifters](../hardware/level-shifters.md) · [Faceplate](../car/faceplate-display.md) · [Faceplate log](../logs/faceplate-log.md) · [CAN transceiver](../hardware/can-transceiver.md)

**Goal:** drive the stock faceplate from `ESP32 #2` on the desk, map the 40-byte segment bitmap for the 11× 14-segment characters + 4-digit clock, and test the 2-ESP32 architecture ([F25](../decisions.md#made): `ESP32 #2` faceplate + Wi-Fi/BLE config server ↔ `ESP32 #1` Classic Bluetooth `A2DP/HFP/AVRCP`). **No car connection in this step. Do NOT gut the stock main board yet — simply unplug the 14-wire grey ribbon from the main board so the main board stays intact for the Phase 3 CAN capture!**

## Tasks

### Faceplate (`ESP32 #2` on `J1` tap wires)
- [ ] Separate the faceplate from the main board by unplugging the 14-wire grey ribbon. Feed the faceplate's power rails on `J1`: **`J1-1/2/14` = `GND`**, **`J1-3 (Purple)` = `~3.1–3.3 V`** (`IC1` VDD), and **`J1-5 (Grey)` = `12 V` current-limited** (backlight LED rail; keep 12 V strictly isolated from all ESP32 pins!).
- [ ] Connect `ESP32 #2` to the decoded `J1` signal lines ([Faceplate log](../logs/faceplate-log.md#connector-pin-table)):
  - **Display I²C (`~125 kHz`, addr `0x70`):** `J1-11 (Blue, SDA)` and `J1-12 (Blue-up, SCL)` via level shifter (`TXS0108E` / `BSS138` to `5 V`, or test whether `3.3 V` pull-ups satisfy the display module's `VIH`). Send the 12-byte command header `70-80-C8-80-00-80-E0-80-F8-80-F0-40` + 40-byte segment payload and verify text appears on the red display ([F20](../decisions.md#made)).
  - **Faceplate `IC1` Bus (`~2.4 kHz` I²C + `3.3 V` active-LOW `IRQ`):** `J1-9 (White, SDA)` and `J1-10 (Yellow, SCL)` (via level shifter / open-drain pull-up) + `J1-13 (Orange, IRQ)` (direct `3.3 V` GPIO via `1 kΩ`). Pull `J1-13` LOW and send `81-50-1E-64-1F-F1` to light up the display and button backlights at 100%; verify dimming with `81-50-<DispPWM>-<BtnPWM>-1F-<Chk>`, receive all 25 buttons (`80-40-B0-B1-B2-Chk` and `80-43-00-00-00-43`), and reply with `81-70-00-00-00-70`.
  - **Rotary Volume Knob (`3.3 V` direct):** `J1-6 (Green, Phase A)`, `J1-7 (Red, Phase B)`, and `J1-8 (Red-up, Push)` with `10 kΩ` pull-ups to `3.3 V` into `ESP32 #2` hardware `PCNT` / GPIO.
- [ ] Map the complete 14-segment character font (`A–Z`, `0–9`, symbols) and status icon bits across the 40-byte display RAM payload.
- [ ] Measure the **radio cavity and case** (`width, height, depth, heatsink mounting holes, Quadlock position` — [Q30](../open-questions.md#questions)).

### Two-ESP32 Split (`ESP32 #1` Audio/BT Core ↔ `ESP32 #2` Interface & Wi-Fi/BLE Host, [F25](../decisions.md#made))
- [ ] On **`ESP32 #1`**: run Classic Bluetooth (`A2DP` music into the owned `PCM5102A` on `GPIO26/25/13`, `AVRCP` metadata/control, `HFP` call test with a bench mic) with Wi-Fi and BLE **OFF** ([Bluetooth](../firmware/bluetooth.md#bench-test-plan)).
- [ ] On **`ESP32 #2`**: host the **Wi-Fi Web Server (`http://192.168.4.1` DSP/EQ/Sub/Button tuning UI) + `BLE` nav/control GATT**, linked to `ESP32 #1` over `UART`. Verify that changing volume/DSP settings in the Web UI or pressing faceplate buttons updates `ESP32 #1` and scrolls `AVRCP` track titles on the red 6000CD display with zero audio dropouts.

### CAN rehearsal (emulation stage B — runs in Phase 3 after Step 1E CAN capture)
- [ ] Two-node bench bus: interface ESP32 + module, second ESP32 + module as **fake cluster**, 120 Ω at each end. Replays the cluster side of the [1E](01e-y-harness-capture.md) captures and verifies sleep/wake within ~1 s of bus silence ([Power](../hardware/power.md#wake-and-sleep)). Also verify the firmware toggle that disables CAN completely for standalone operation ([F25](../decisions.md#made)).

## Exit criteria

Text and icons driven on the stock red display, 14-segment font mapped, all 25 buttons + rotary dial + PWM dimming working from `ESP32 #2`, Bluetooth music + Web/BLE config link working across the 2-ESP32 split (`ESP32 #1` ↔ `ESP32 #2`), and radio cavity measured (with stage B CAN rehearsal passing once 1E captures are taken).
