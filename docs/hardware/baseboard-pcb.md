# Baseboard and final PCB

[Index](../INDEX.md) · Designed **last**, in [step 6](../steps/06-final-pcb-polish.md), after the faceplate and CAN unknowns close · See also: [Power](power.md) · [CAN transceiver](can-transceiver.md) · [Level shifters](level-shifters.md) · [ESP32](esp32.md) · [Pin plan](../firmware/pin-plan.md) · [Audio and DSP](audio-dsp.md) · [Quadlock pinout](../car/quadlock-pinout.md)

Staging (breadboard → perfboard → final PCB) is in the [Overview](../overview.md#build-staging) ([F8](../decisions.md#made)).

## Where it lives

**Owner decision (2026-11-24, [Q30](../open-questions.md#questions), [F18](../decisions.md#made)):** everything is removed from the stock radio **except the button PCB** (the faceplate), and the DIY PCB is mounted **inside the radio cavity**, behind the stock faceplate.

What is known about the cavity: the 6000CD "flush fit" opening is **172 × 98 mm**, and 6000CD fascia kits come with a **103 mm** cage (double-DIN needs 113 mm) [S, snippet only, [incartec 50-876](https://www.incartec.co.uk/product/Ford-6000CD-Double-DIN-car-radio-fascia-adapter-cage-kit-OVAL-SHAPE-BLACK-50-876); page not fetched]. Cages vary by unit (the NX uses order no. 1677922) [S, W [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix)]. Ford radios use **4 release keys**, the same for all Ford units [S, W [Entriegelungsschlüssel](https://mk4-wiki.denkdose.de/artikel/audio_navigation/entriegelungsschluessel)]. **Unknown, measure:** cavity width, height and depth; cage tabs and mounting points; harness slack; rear-panel connector positions (one 40-pin Quadlock plus a black and a white FAKRA expected, no PSS socket on a 6000CD [S/I]).

## Universal 2-Board Final PCB Architecture ([F9](../decisions.md#made), [F25](../decisions.md#made))

**Owner decision (2026-11-28, [F25](../decisions.md#made)):** rather than a one-off board tied only to a single car, the final hardware inside the radio cavity is designed as a **2-Board Universal Old-Car Radio Modernisation Platform** (`~$61 USD / ~430 DKK` total BOM in 8-channel spec):
- **Manufacturing & soldering rule:** **All SMD components are factory-assembled via PCBA (JLCPCB)**; the owner **only hand-solders large, non-surface-mount (through-hole) components** (2.54 mm headers/sockets, screw/pluggable terminals, through-hole RCA jacks, radial bulk electrolytic capacitors, through-hole inductors, or optional 30-pin ESP32 dev-board female header sockets).

### Board 1: Permanent Audio, Bluetooth, Mic, DSP & Built-in Power Amp Core (`ESP32 #1`)

Mounted at the rear of the radio cavity against the stock cast-aluminium heatsink. Contains every subsystem that is always present in any modernised radio build:

| Block | Content |
|---|---|
| **Power & Boost Stage** | Automotive 12 V input protection (`LM74700-Q1` + N-FET reverse-polarity protection, **`SMBJ33A` / `SM8S33A` TVS**, LC filter, [Power](power.md#component-rules)); **`TPS54360` (60 V) buck** to `5 V` and `3.3 V` logic/audio rails; **`12 V → 24 V` (up to `26 V`) synchronous DC-DC boost converter (`LM5122`)** + through-hole radial bulk capacitor bank (`4× 2200 µF 35 V`) feeding the Class-D power stage |
| **Core Audio MCU (`ESP32 #1`)** | Classic **ESP32** (`ESP32-WROOM-32E` PCBA-mounted, or through-hole female sockets for a 30-pin ESP32 dev board). **100% dedicated to Classic Bluetooth Audio (`A2DP` audio sink, `AVRCP` track metadata/control, `HFP` hands-free calls)** with Wi-Fi and BLE kept OFF on `ESP32 #1` so its 2.4 GHz radio and RAM never contend with audio streaming |
| **Microphone Front-End** | Always on Board 1 (`I2S1` RX): digital `I²S` microphone header (`INMP441`) and/or analog electret mic bias + ADC preamp stage for hands-free calls ([D8](../decisions.md#open)) |
| **Scalable 8-Ch Digital-Input DSP Power Amplifier (`1..4× TI TAS5825M`)** | **Up to `4× TI TAS5825M`** digital-input Class-D stereo amplifier ICs (`8 channels × 50–65 W RMS` into `4 Ω` at `24–26 V` [S, TI TAS5825M datasheet]). All 4 chips share the **same 3-wire `I²S0` audio bus (`BCLK, LRCK, DOUT`)** and **2-wire `I²C` control bus (`SDA, SCL`)** at addresses `0x4C, 0x4D, 0x4E, 0x4F` — **zero analog audio traces between MCU and amplifiers**. Each `TAS5825M` contains its own **96 kHz hardware DSP** (3-way active digital crossovers, 15-band parametric EQ, per-channel delay/level, and AGL anti-clipping limiter). Board 1 can be populated with 2, 3, or 4 `TAS5825M` chips for 4-, 6-, or **8-speaker** cars (`4× woofers + 4× tweeters` active in the Mondeo Mk4, [F12](../decisions.md#made)) |
| **Subwoofer RCA Output & Digital Bass Modulation (`TI PCM5122 / PCM5142`)** | **`1× TI PCM5122` or `PCM5142`** smart `I²C`-controlled stereo DAC (`112 dB SNR`, `2.1 V RMS` ground-centred line driver) on the shared `I²S + I²C` bus (`0x4A`), feeding **through-hole Subwoofer RCA output jacks** + switched 12 V sub-amp remote turn-on. Subwoofer gain (`-100 to +12 dB`), low-pass crossover (`40–150 Hz`), subsonic filter, phase (`0–180°`), and dynamic loudness are modulated **digitally on the Sub RCA stage** via the stock faceplate or BLE app (no noisy inline analog bass knob) |
| **Board 1 ↔ Board 2 Inter-Board Header** | Through-hole board-to-board connector carrying **`UART (TX/RX)` + `I²C (SDA/SCL)` + `+12 V Switched / +5 V / +3.3 V / GND` + `Amp Mute / Fault`** |

### Board 2: Universal Faceplate, Car Extremities & Extension-Host Board (`ESP32 #2`)

Mounted behind the faceplate inside the radio cavity. Adapts **Board 1** to any vintage/stock non-LED faceplate and any car harness, and provides an expansion bus for extra modules:

| Block | Content |
|---|---|
| **Interface & Tuning Host MCU (`ESP32 #2`)** | Classic **ESP32** (`ESP32-WROOM-32E` or through-hole 30-pin dev-board socket) dedicated to all hardware interfaces **AND hosting the `Wi-Fi Web Server` (`http://192.168.4.1` browser GUI) + `BLE` app interface** for configuring the DSP (crossovers, 15-band EQ, time alignment, Sub RCA bass modulation, button mapping) and receiving BLE navigation prompts without ever interrupting `ESP32 #1`'s Bluetooth audio stream |
| **Universal Faceplate GPIO, Level-Shifter & Backlight Bank** | Multi-voltage (`3.3 V` / `5 V`) bidirectional level-shifted digital & analog GPIO bank + PWM high/low-side dimmer MOSFETs (`3.3 V`, `5 V`, and `12 V` illumination rails) to drive **any non-LED / segmented stock display** (`I²C`, `SPI`, Sanyo `CCB`, `UART`, or bit-banged synchronous serial) and read **any stock buttons & knobs** (serial key-scan MCUs, row/column matrices, ADC resistor ladders, or quadrature rotary encoders). Directly mates with the decoded **Ford 6000CD 14-pin `J1` header** (`J1-11/12` `125 kHz` `PCF8576` Display I²C `0x70`; `J1-9/10/13` `2.4 kHz` `IC1` Button/Dimmer I²C + `3.3 V IRQ`; `J1-6/7/8` `3.3 V` Rotary Volume Encoder; `J1-3` `3.1 V` supply; `J1-5` `12 V` LED rail; [F24](../decisions.md#made)) |
| **Car Extremities (SWC, Stock Outputs & Ignition/Dimmer Sense)** | **SWC resistor-ladder ADC input (`Quadlock B6/B8`)** with RC filter + ESD clamping; **`A13` tied to GND** (BCM anti-theft line); **`B2` switched 12 V antenna amp output (< 400 mA)**; optional analog ignition (`68k/10k` divider) and analog illumination sense inputs for non-CAN cars |
| **Firmware-Toggleable CAN Transceiver (`A9/A10 MM-CAN`)** | On-board **`SN65HVD230` / `TCAN1043-Q1`** + `ESD2CAN24-Q1` + **hardware TXD kill-switch jumper** (120 Ω DNP). **Can be enabled in firmware** (for Mondeo Mk4 MM-CAN Convers+ emulation, `0x285` ignition, `0x287/0x289` dimming) **or programmed completely OFF** for standalone / non-CAN vehicles |
| **Extension Module Bus Header (Offloading / 3rd ESP32 / Sensors)** | Through-hole expansion header exposing **high-speed `SPI (MOSI, MISO, SCK, CS)` + `UART (TX, RX)` + multi-drop `I²C (SDA, SCL)` + spare `ADC1` & `PWM/GPIO` pins + `+12 V / +5 V / +3.3 V / GND`**. Allows plugging in custom extension modules — including a **3rd ESP32 co-processor** (e.g. an `ESP32-S3` module to offload a digital TFT display or gauges), cabin sensors, or auxiliary controls |
| **Flashing & Layout** | 6-pin through-hole flashing header (`3V3, GND, TX, RX, EN, IO0`) + EN/BOOT buttons on both boards; star ground keeping Board 1's Class-D power return isolated from Board 2's logic and sensor grounds |

## Why design the PCBs in Step 6

The Ford 6000CD faceplate J1 pinout, voltages, and protocols are now **100% decoded ([F24](../decisions.md#made))**, and the 2-board universal architecture is set ([F25](../decisions.md#made)). Measuring the **radio cavity dimensions** ([Q30](../open-questions.md#questions)) and verifying the bench prototype in [Step 3](../steps/03-bench-emulation.md)–[Step 5](../steps/05-audio-dsp.md) ensures the mechanical mounting holes, heatsink alignment, and connector placement on Board 1 and Board 2 are 100% right on the first PCBA order.
