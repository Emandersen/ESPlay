# Faceplate Logic Sampler (`probe/sampler`)

ESP32 16-channel DMA logic analyzer used for the in-car Ford 6000 CD faceplate `J1` protocol capture session ([docs/steps/02-bench-faceplate.md](../../docs/steps/02-bench-faceplate.md) and [docs/logs/faceplate-log.md](../../docs/logs/faceplate-log.md)).
Built on the [ok-home/logic_analyzer](https://github.com/ok-home/logic_analyzer) ESP-IDF component in 16-channel CLI mode (`chn=16`, 40,000 samples = 80,000 bytes per `.bin` capture over UART0 at `921600` baud). It operates strictly as a passive receiver; either 30-pin ESP32 board can be flashed with this firmware.

## 4-Wire `♀ ↔ ♀` Probing Harness & Channel Map

During the 2026-11-28 in-car capture session (187 captures across all 27 controls and the dashboard dimmer sweep), three channels were recorded simultaneously via a passive resistor-divider harness:

| Sampler Channel | ESP32 GPIO | Harness Lead & Protection | Target `J1` Pins Across Runs A / B / C |
|---|---|---|---|
| **Channel 0 (`pin0`)** | `GPIO 34` (input-only) | **Purple Divider A** (`10 kΩ` inline + `20 kΩ` to GND) | **Run A:** `J1-11 (Blue)` Display I²C `SDA` (`4.9 V`, `~125 kHz`)<br>**Run B:** `J1-9 (White)` `IC1` I²C `SDA` (`4.9 V`, `~2.4 kHz`)<br>**Run C:** `J1-4 (Brown)` `IC1` `PTB4` (`4.3 V` steady HIGH) |
| **Channel 1 (`pin1`)** | `GPIO 35` (input-only) | **Yellow Divider B** (`10 kΩ` inline + `20 kΩ` to GND) | **Run A:** `J1-12 (Blue-up)` Display I²C `SCL` (`4.9 V`, `~125 kHz`)<br>**Run B:** `J1-10 (Yellow)` `IC1` I²C `SCL` (`4.9 V`, `~2.4 kHz`)<br>**Run C:** `J1-9 (White)` `IC1` I²C `SDA` (`4.9 V`, `~2.4 kHz`) |
| **Channel 5 (`pin5`)** | `GPIO 25` | **Orange 3.3 V Line** (`10 kΩ` inline only) | **All Runs:** `J1-13 (Orange)` Main Board → `IC1` active-LOW `IRQ` (`3.3 V`)<br>**Dial Runs (`#181..189`):** `J1-6 (Green)` / `J1-7 (Red)` Rotary Encoder Phase A / B (`3.07 V`) |
| **Common GND** | `GND` | **Black GND** (`0 Ω` straight-through) | `J1-2` / `J1-14 (Black)` (`0 V` common ground, shared with radio metal frame) |

`J1-5 (Grey)` is the `~12 V` LED backlight power rail and must **never** be connected to any ESP32 pin.

## Building, Flashing & Running the Live Capture Dashboard

Enter the `probe/` Nix development shell (`nix develop`), build and flash the sampler firmware, and launch the interactive capture web dashboard on port `8765`:

```sh
cd probe
nix develop
cd sampler
idf.py -p /dev/ttyUSB0 build flash

# Launch the interactive 6000 CD virtual faceplate capture dashboard (http://127.0.0.1:8765)
canpy tools/live_dashboard.py
```

For single command-line captures using `tools/la_cfg.json`:

```sh
cd probe/sampler/tools
canpy logic_analyzer_cli.py la_cfg.json   # writes raw capture .bin
```

To inspect raw `.bin` files in PulseView: **Import → Raw binary logic data → 16 channels, unit size 2 bytes (little-endian), samplerate = `clk` (`1000000`, `200000`, or `20000` Hz)**, or run the protocol decoders in `analysis/` (`analysis/decode_all_runs.py`, `analysis/decode_irq_runb.py`, `analysis/summarize_display_frames.py`).
