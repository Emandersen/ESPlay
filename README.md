# ESPlay — Radio Sleeper Replacement & 8-Channel DSP Amp

[![ESP-IDF](https://img.shields.io/badge/ESP--IDF-v5.5.2-E7352C?logo=espressif&logoColor=white)](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32/)
[![MCU](https://img.shields.io/badge/Architecture-Dual_ESP32_Classic-007ACC?logo=espressif&logoColor=white)](docs/firmware/architecture.md)
[![Target Vehicle](https://img.shields.io/badge/Vehicle-2012_Ford_Mondeo_Mk4_(BA7)-003478?logo=ford&logoColor=white)](docs/overview.md)
[![Head Unit](https://img.shields.io/badge/Radio-Visteon_6000_CD_(BS7T--18C815--AF)-2B2D42)](docs/car/faceplate-display.md)
[![Audio DSP](https://img.shields.io/badge/Audio_DSP-4x_TI_TAS5830_+_PCM5122_Sub-CC0000)](docs/hardware/audio-dsp.md)
[![Stage](https://img.shields.io/badge/Phase-2:_Bench_Faceplate_Phase-2:_Bench_Faceplate_&_CAN_Emulation_PCB_Design-2A9D8F)](Status.html)

**ESPlay** replaces the internal main board of a **2012 Ford Mondeo Mk4 (BA7)** Visteon **`6000 CD`** head unit (`BS7T-18C815-AF`) with a custom **dual-ESP32 + 8-channel Class-D DSP amplifier stack**, while keeping the stock detachable button-and-LCD faceplate (`J1`), factory Quadlock harness, steering-wheel controls, and **Convers+** instrument cluster display working seamlessly.

From the driver's seat, the dashboard looks 100 % stock. Under the faceplate sits a modern Bluetooth `A2DP` / `HFP` / `AVRCP` audio receiver, a browser-tunable 96 kHz digital crossover and 15-band parametric EQ (`http://192.168.4.1`), an 8-channel active Class-D amplifier stage (design target up to `50 W` per channel as music peaks, `TI TAS5830` amplifier chips) plus dedicated subwoofer pre-out, and an `MM-CAN` protocol bridge for the Convers+ colour cluster.

---

## Subsystem Status Grid

| Subsystem | Status | Key Hardware / Protocol Details | Primary Reference |
| :--- | :--- | :--- | :--- |
| **Faceplate `J1` Protocol Decode** | **100 % Complete `[M]`** | All 14 `J1` pins mapped across 187 live in-car captures (`captures/faceplate_j1_2026-11-28/`). Cracked **Bus A** (`125 kHz` write-only I²C to `PCF8576`-class LCD driver at `0x70` (inside the display module)), **Bus B** (`2.4 kHz` bidirectional I²C to `IC1` `MC68HRC908JL3E` at `0x80`/`0x81` for all 25 pushbuttons + PWM illumination), and direct `3.3 V` rotary quadrature encoder on pins `6/7`. | [`docs/car/faceplate-display.md`](docs/car/faceplate-display.md) · [`faceplate-status.html`](faceplate-status.html) |
| **Continuity & Diode-Mode Board Mapping** | **100 % Complete `[M]`** | Complete unpowered continuity (`200 Ω` / `2 kΩ` / `20 kΩ`) and diode-mode map of the detached faceplate and main PCB (`NEC V850ES/SJ3` `UPD70F3357GJ(A)`, `39 / 39` tap checks passed, `9 / 9` divider checks passed). | [`docs/logs/faceplate-log.md`](docs/logs/faceplate-log.md) · [`docs/logs/measurement-log.md`](docs/logs/measurement-log.md) |
| **ESP32 16-Ch DMA Logic Sampler** | **Operational `[M]`** | Custom firmware (`probe/sampler`) using `ESP32` I²S/camera parallel DMA (`40,000` samples / `80 KB` per `.bin` capture at `20 kHz`, `200 kHz` or `1 MHz`) paired with a browser dashboard (`live_dashboard.py` on port `8765`). | [`probe/sampler/README.md`](probe/sampler/README.md) |
| **Listen-Only CAN Sniffer & Desk Rig** | **Verified `[M]`** | Hardware-locked listen-only TWAI sniffer (`probe/sniffer`, `SLCAN` @ `460800` baud) + isolated two-ESP32 desk bus (`probe/desk-sender`). Passed a **1-hour continuous soak test** with **`2,038,216` frames and `0` drops**. | [`docs/firmware/can-sniffer-spec.md`](docs/firmware/can-sniffer-spec.md) · [`docs/steps/00-desk-prep.md`](docs/steps/00-desk-prep.md) |
| **Faceplate board — Faceplate, CAN & Wi-Fi/BLE Host (`ESP32 #2`)** | **Phase 2 Bench Bring-Up: faceplate working on the bench `[M, 2026-11-30]`** | Drives `J1` Bus A (`PCF8576` LCD), Bus B (`IC1` keys/dimmer), and volume encoder; hosts the `http://192.168.4.1` DSP tuning Web UI + BLE navigation text receiver; manages the toggleable `TCAN1043H-Q1` `MM-CAN` transceiver (listen-only by jumper, wake on CAN activity) and a small `I²C` extension header. | [`docs/hardware/baseboard-pcb.md`](docs/hardware/baseboard-pcb.md) · [`docs/steps/02-bench-faceplate.md`](docs/steps/02-bench-faceplate.md) |
| **Main board — BT Audio & 8-Ch Class-D DSP Core (`ESP32 #1`)** | **Amp IC chosen (`TAS5830`); battery feed on an XT60; cooling to verify** | Dedicated `ESP32` (`WROVER-E` with PSRAM) running Classic Bluetooth (`A2DP` sink + `HFP` hands-free + `AVRCP`) feeding **`1..4×` stereo I²S DSP Class-D amplifier ICs** (**`TI TAS5830`**, rated `2 × 65 W @ 4 Ω, 26 V, 1 % THD+N` per chip `[S]`, run from the default `26 V` for the `50 W` per channel target) from a two-phase `12 V → 24–28 V` boost rail, cooled by its own heatsink and a temperature-controlled fan + **`TI PCM5122`** `2.1 Vrms` subwoofer RCA DAC. | [`docs/hardware/audio-dsp.md`](docs/hardware/audio-dsp.md) · [`docs/firmware/bluetooth.md`](docs/firmware/bluetooth.md) |

---

## Project Overview & Hardware Story

The stock Visteon **`6000 CD`** head unit in the facelift Mondeo Mk4 (`BA7`) looks right at home in the centre console and talks directly to the **Convers+** colour instrument cluster over the `125 kbps` **`MM-CAN`** bus, displaying radio station / track names and accepting steering-wheel button commands (`SWC`). However, its audio path is dated (`4 × ~16 W` single-ended bridge-tied load with no Bluetooth streaming, no active crossovers, and no subwoofer pre-out).

Ripping out the head unit for an aftermarket double-DIN touchscreen ruins the OEM cockpit aesthetic and often breaks Convers+ cluster integration. **ESPlay** takes the sleeper route:

1. **Keep the OEM Faceplate & Enclosure:** The detachable faceplate hangs two things off a single 14-pin connector (`J1`): the removable red segmented LCD module (`VP7S7F-ASY105A-AB`), which contains its own `PCF8576`-class `4 × 40` segment driver and is driven straight from `J1-11/12`, and a **`Freescale MC68HRC908JL3E`** (`IC1`, the only IC on the faceplate PCB) scanning all 25 front-panel buttons and dimming the backlight LEDs.
2. **Crack the In-Car `J1` Bus with an ESP32:** Because no standalone logic analyzer was on hand, we soldered 13 tap leads onto pins 2–14 of the faceplate's `J1` header, stepped the `4.9 V` `J1-9` / `J1-10` and `J1-11` / `J1-12` I²C lines down to `3.3 V` with a `10 kΩ / 20 kΩ` resistor divider network, and turned a spare ESP32 into a **16-channel DMA logic analyzer** (`probe/sampler`). Over 187 guided in-car captures (`captures/faceplate_j1_2026-11-28/`), we reverse-engineered every byte of both I²C buses, the `3.3 V` rotary quadrature encoder, and the active-low `J1-13` interrupt line.
3. **Dual-ESP32 Split-Radio Architecture:** Running `A2DP` Bluetooth audio streaming alongside Wi-Fi and BLE on a single ESP32 causes `2.4 GHz` radio time-slicing jitter. We split the workload across a **2-Board Universal Modular PCBA Stack** inside the stock 6000 CD metal cage:
   - **Main board (`ESP32 #1` — Audio & Power Core):** Dedicates 100 % of its `2.4 GHz` radio and CPU to glitch-free Classic Bluetooth audio (`A2DP` + `HFP` + `AVRCP`) and drives a shared 3-wire `I²S0` bus (`BCLK`, `LRCLK`, `DOUT`, no `TDM` on the classic ESP32) plus a 2-wire `I²C` control bus, feeding up to four stereo digital-input Class-D DSP amplifier ICs (**`TI TAS5830`**; `96 kHz` processing, biquad EQ, digital 3-way crossovers, AGL, and a design target of up to `50 W` per channel @ 4 Ω as music peaks, powered by a two-phase `12 V → 24–28 V` boost stage) plus a **`TI PCM5122`** `2.1 Vrms` stereo subwoofer RCA pre-out.
   - **Faceplate board (`ESP32 #2` — Faceplate, CAN & Wireless Host):** Drives the `J1` LCD bus as an I²C master (write-only, `125 kHz` in the car) and answers `IC1`'s `2.4 kHz` key/dimmer transactions as an I²C slave after pulling `IRQ` low (`IC1` is the only clock master on that bus), decodes the volume encoder, hosts the **Wi-Fi SoftAP + Web Server (`http://192.168.4.1`)** for real-time speaker/crossover/EQ tuning from any browser, accepts BLE navigation notifications, and runs the hardware-switched **`MM-CAN` transceiver** (`SN65HVD230`) plus an external **10-pin Extension Bus** for future cabin gauges or ambient lighting nodes.

---

## Repository Tour & Interactive Dashboards

```text
ESPlay/
├── Status.html                  # Interactive project progress & roadmap dashboard (open in browser)
├── faceplate-status.html        # Pin-by-pin J1 reverse-engineering & protocol decoder dashboard
├── docs/                        # Permanent engineering documentation (start at docs/INDEX.md)
│   ├── INDEX.md                 # Master table of contents linking every specification & log
│   ├── car/                     # Faceplate J1 protocol, Quadlock pinout, MM-CAN & OEM variants
│   ├── hardware/                # Prototype PCB pages and full design notes (design-notes/), power, TAS5830 DSP, ESP32
│   ├── firmware/                # Dual-ESP32 architecture, GPIO pin plan, Bluetooth & sniffer specs
│   ├── emulation/               # Stage A/B/C Convers+ MM-CAN emulation & safety gating
│   ├── steps/                   # Step-by-step bench & in-car procedures (Steps 00 through 06)
│   └── logs/                    # Dated hardware measurement & faceplate J1 capture logs
├── captures/                    # Immutable raw signal recordings
│   └── faceplate_j1_2026-11-28/ # 187 raw 16-ch DMA .bin captures + live_session.json metadata
├── analysis/                    # Protocol decoders, frame diffing outputs & capture notes
├── pcb/                         # KiCad netlists for the three prototype boards plus generator and check scripts
├── probe/                       # ESP-IDF firmware & Python host tools for hardware reverse-engineering
│   ├── sampler/                 # 16-channel ESP32 I2S DMA logic analyzer + live_dashboard.py (:8765)
│   ├── sniffer/                 # Hardware-locked listen-only TWAI (CAN) to SLCAN bridge (460800 baud)
│   ├── desk-sender/             # Isolated bench CAN frame generator for stress-testing the sniffer
│   ├── faceplate-emu/           # Bench firmware that drives the stock faceplate from an ESP32, plus LCD calibration tools
│   └── tools/                   # capture.py, soakcheck.py, serlog.py and desk-check.sh
├── firmware/                    # Main replacement head-unit firmware (Main board & Faceplate board)
└── tools/
    └── probe-report/            # Generates interactive browser checklists for bench probing
```

### Local HTML Dashboards
Two self-contained HTML dashboards live at the repository root and can be opened directly in any browser (supports light and dark mode):
- **[`Status.html`](Status.html)** — High-level phase tracker, completed hardware milestones, active bench tasks, and open engineering questions.
- **[`faceplate-status.html`](faceplate-status.html)** — Visual pinout map of the 14-pin `J1` faceplate connector, voltage domains, `PCF8576` LCD segment mapping status, and `IC1` key matrix register dump.

---

## Bench Tooling & Hardware-Hacking Highlights

### 1. DIY ESP32 16-Channel DMA Logic Analyzer (`probe/sampler`)
Rather than waiting for an external logic analyzer, [`probe/sampler`](probe/sampler/README.md) turns a standard ESP32 dev board into a **16-channel triggered DMA logic sampler** built on the `ok-home/logic_analyzer` ESP-IDF component:
- Samples **14 `J1` faceplate signals simultaneously** into a `40,000`-sample (`80 KB`) DMA ring buffer at `100 kHz` to `2 MHz`.
- Streams raw binary dumps over UART (`921600` baud) to [`probe/sampler/tools/live_dashboard.py`](probe/sampler/tools/live_dashboard.py), which hosts an interactive local web UI at `http://127.0.0.1:8765`.
- The dashboard walks through a structured capture queue (baseline idle, backlight toggle, individual button holds, rotary CW/CCW spins, LCD text transitions), decodes bit transitions live, and archives every `.bin` capture alongside `live_session.json`.

```bash
# Enter the pinned ESP-IDF v5.5.2 + Python Nix shell
nix develop

# Build and flash the 16-channel DMA logic sampler to an ESP32
cd probe/sampler
idf.py set-target esp32
idf.py build flash

# Launch the interactive capture dashboard on http://127.0.0.1:8765
python3 tools/live_dashboard.py --port /dev/ttyUSB0 --session ../../captures/bench_session
```

### 2. Diode-Mode & Continuity Probing Checklist Generator (`tools/probe-report`)
Before applying power to unknown automotive PCBs, we map every pin's continuity, pull-up hierarchy, and ESD protection diodes unpowered. [`tools/probe-report/build.py`](tools/probe-report/build.py) compiles [`tools/probe-report/steps.json`](tools/probe-report/steps.json) into a self-contained interactive browser checklist (`report-YYYY-MM-DD-probing.html`) with one-click pass/fail buttons, multimeter reading inputs persisted to `localStorage`, and a one-click summary export.

```bash
python3 tools/probe-report/build.py
```

### 3. Hardware-Locked Listen-Only CAN Sniffer (`probe/sniffer`)
To guarantee zero accidental transmissions onto the vehicle's `MM-CAN` bus during reverse-engineering, [`probe/sniffer`](docs/firmware/can-sniffer-spec.md) initializes the ESP32 TWAI controller strictly in `TWAI_MODE_LISTEN_ONLY` (`NO_ACK`), requires physical `3.3 V` tie-high on the `SN65HVD230` `Rs` silent-mode pin (Pin 8), and compiles out `twai_transmit()` entirely (enforced at build time via `nm` symbol inspection in [`probe/tools/desk-check.sh`](probe/tools/desk-check.sh)).

```bash
# Run the automated build + zero-transmit symbol check + two-ESP32 desk loop verification
./probe/tools/desk-check.sh
```

---

## Safety & Vehicle Bus Rules

- **Never connect to or transmit on `HS-CAN` (500 kbps powertrain/ABS/SRS bus).** All vehicle integration is strictly confined to the `125 kbps` **`MM-CAN`** infotainment branch at the Quadlock connector.
- **Listen-only by default:** In-car CAN sniffing uses hardware-enforced listen-only mode until bench emulation and frame replay verification (Stage C in [`docs/emulation/convers-plus-emulation.md`](docs/emulation/convers-plus-emulation.md)) are signed off.
- **Evidence tagging:** Every technical claim in [`docs/`](docs/INDEX.md) carries an explicit provenance tag: **`[M]`** measured on this car/radio, **`[S]`** sourced from an official datasheet/manual, **`[I]`** inferred from circuit topology, or **`[U]`** unverified pending bench measurement.
