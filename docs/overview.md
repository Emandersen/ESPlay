# Project overview

[Index](INDEX.md) · See also: [Status](status.md) · [Decisions](decisions.md) · [Safety](safety.md)

**Summary:** Keep the stock radio faceplate, red segmented LCD, buttons, and rotary volume knob in a 2012 Ford Mondeo Mk4 Titanium, gut the rest of the factory head unit, and install a custom dual-ESP32 system inside the radio cavity. The new electronics handle Bluetooth music and hands-free calls, track metadata, turn-by-turn navigation prompts, and an 8-channel digital Class-D DSP amplifier stage while **emulating the factory radio on the 125 kbps MM-CAN bus so the Convers+ instrument cluster display keeps working**.

Evidence labels (`[S]`, `[I]`, `[U]`, `[M]`, `unknown`) are explained in [Working conventions](conventions.md#evidence-labels).

## The vehicle

| Item | Value | Label |
|---|---|---|
| Model | Ford Mondeo Mk4 estate, 2012, Titanium trim (built in Genk, late 2011) | `[M]` |
| Engine | 2.0 TDCi 140 hp diesel, manual transmission (~450,000 km) | `[M]` |
| Country | Denmark (EU) | `[M]` |
| Instrument cluster | Convers+ (colour LCD screen between the analogue gauges) | `[M]` |
| Factory head unit | **Ford 6000 CD (Visteon `BS7T-18C815-AF`, serial `V014474`, unlock code `6701`)**, oval faceplate (`IS3911AB02989`) with a red transmissive segmented LCD (`VP7S7F-ASY105A-AB`: 12× 14-segment alphanumeric character cells (corrected from 11 on 2026-11-30) + 4-digit 7-segment clock + status icons) | `[M, 2026-11-25/28]` |
| Radio connector | 40-pin Quadlock, blocks A (16), B (12), C (12); **CAN-type harness** (no dedicated ignition or illumination wire) | `[S, community]` ([Quadlock pinout](car/quadlock-pinout.md)) |
| Infotainment bus | **MM-CAN, 125 kbps** on Quadlock `A9` (CAN-H) and `A10` (CAN-L); the instrument cluster (IPC) acts as the gateway to MS-CAN | `[S, community]` ([CAN bus](car/can-bus.md#buses-and-where-the-radio-sits)) |

## Goal and two-board hardware architecture

To preserve a completely stock dashboard appearance, the original **faceplate PCB, red LCD, buttons, and knobs** stay in place while the legacy Visteon main board and CD mechanism are removed. Inside the radio cavity behind the faceplate sits a **2-Board Universal Radio-Modernisation PCBA stack** ([Baseboard and final PCB](hardware/baseboard-pcb.md)), designed for hand assembly at home with a Pinecil and a hot-air station (bare PCBs from JLCPCB, factory SMD assembly optional). For the prototype the Main board is split into an amplifier board and a power board, so the prototype has three boards ([Prototype PCBs](hardware/prototype-pcbs.md)). Power comes straight from the battery on an `XT60`, and the boards use standard connectors with plug-in adapter harnesses to the car's Quadlock:

- **Main board — Permanent Audio, Classic Bluetooth, Microphone, DSP & 8-Channel Power Amplifier Core (`ESP32 #1`):**
  - **Dedicated Classic Bluetooth Audio MCU:** `ESP32 #1` runs Classic Bluetooth (`A2DP` stereo sink, `AVRCP` track metadata and transport control, and `HFP` hands-free calls) with Wi-Fi and BLE permanently disabled on this chip to prevent 2.4 GHz radio coexistence dropouts, alongside the microphone front-end (`I2S1`).
  - **All-Digital `I²S + I²C` DSP & Class-D Amplifier Stage:** Up to `4×` digital-input Class-D stereo amplifier ICs (`8 channels`; `TI TAS5830` rated `2 × 65 W` into `4 Ω`, `26 V`, `1 %` THD+N `[S]`; the target is up to `50 W` per channel as short music peaks, with sustained power limited by cooling `[I]`; powered by an on-board two-phase boost converter giving a software-adjustable `24–28 V` rail) share a 3-wire `I²S0` audio bus and 2-wire `I²C` control bus. See [Audio and DSP](hardware/audio-dsp.md#output-power-what-the-chips-can-deliver) and [Baseboard and final PCB](hardware/baseboard-pcb.md#cooling-and-power-budget-2026-11-30). Each `TAS5830` provides built-in 96 kHz hardware DSP for active 3-way crossovers, 15-band parametric EQ, per-channel time alignment, and anti-clipping limiters across all eight Mondeo door speakers. A **`TI PCM5122/5142` Smart Subwoofer DAC** sits on the same bus to drive the **Sub RCA Line-Out** with digital bass level, low-pass crossover, subsonic filter, and phase control—eliminating noisy inline analog bass knobs.
  - **DAB+ (optional, decided `2026-12-01`):** a separate shielded DAB+ receiver board with its own MCU plugs into a 10-pin header on the amplifier board; its audio joins the `I2S0` bus and it is controlled over `I²C` ([DAB+ board](hardware/dab-board.md)).
- **Faceplate board — Universal Faceplate, Car Extremities, Wi-Fi/BLE Configuration Host & Extension Board (`ESP32 #2`):**
  - **Wireless Configuration & Navigation Host:** Because `ESP32 #2` carries no Classic Bluetooth audio traffic, it hosts the **Wi-Fi Web Server (`http://192.168.4.1` browser-based DSP, EQ, crossover, and subwoofer tuning GUI)** and the **BLE GATT interface** for live tuning and Android turn-by-turn navigation prompts.
  - **Faceplate & Vehicle Interface:** Drives the stock red segmented LCD (`~125 kHz` I²C to slave address `0x70` on `J1-11/12`), scans all 25 buttons and controls backlight PWM (`~2.4 kHz` software I²C + `3.3 V` active-LOW `IRQ` to faceplate microcontroller `IC1` on `J1-9/10/13`), and decodes the center rotary volume encoder (`J1-6/7/8`). The faceplate runs at `3.3 V` straight from the ESP32 with no level shifters. The prototype Faceplate board switches the faceplate's `12 V` backlight rail with a current-limited `TPS1H100-Q1` (`1.5 A`, PWM-capable up to `2 kHz` `[S, TI SLVSCM2D]`); extra dimmer stages for other faceplates are a later product idea.
  - **Car Harness & Toggleable CAN:** Reads the steering-wheel control resistor ladder (`Quadlock B6/B8`) via `ADC1`, grounds the `A13` BCM anti-theft line, drives the `B2` switched +12 V antenna amplifier output, and includes an **on-board MM-CAN transceiver (`A9/A10`)** for Convers+ cluster emulation that can also be toggled off in firmware for standalone or non-CAN vehicles.
  - **Extension header:** The prototype exposes power and the display `I²C` bus on a 1 × 5 header for auxiliary sensors or a small display; a fuller `SPI + UART + I²C + ADC/GPIO` expansion bus (for example for a third ESP32 such as an `ESP32-S3` driving a digital display) is a later product idea.

Throughout development, the stock radio and car wiring harness remain unmodified so the original head unit can be plugged back in within minutes.

## System block diagram

```mermaid
flowchart LR
  BAT["Battery + 20A fuse"] -- "XT60" --> B1["Main board: Power + 24-28V Boost + ESP32 #1 (Classic BT/Mic) + 4x TAS5830 8-Ch DSP Amps + PCM5122 Sub DAC"]
  HAR["Car Harness (Quadlock A/B/C)"] --> ADP["Adapter harness (stock radio re-fittable)"]
  ADP -- "A1-A8 speakers" --> B1
  ADP -- "A9/A10 MM-CAN + B6/B8 SWC + A13 + B2" --> B2["Faceplate board: ESP32 #2 (Wi-Fi DSP Web UI / BLE Nav / CAN / Extension Bus)"]
  B1 <-- "UART + Power" --> B2
  B2 -- "14-pin J1 Header" --> FP["Stock 6000CD Faceplate: Red LCD (0x70 I2C) + 25 Buttons (IC1) + Rotary Dial"]
  B1 -- "8 Active Speaker Channels" --> SPK["4x Door Woofers + 4x Door Tweeters"]
  B1 -- "Sub RCA Line-Out" --> SUB["External Mono Amp -> Sealed 12in JBL CS1214 Sub"]
  PH["Phone"] -. "Classic BT (A2DP/HFP/AVRCP)" .-> B1
  PH -. "Wi-Fi Web UI / BLE Nav" .-> B2
  MIC["Hands-Free Mic"] --> B1
```

ASCII overview:

```
  BATTERY (20 A fuse, 2.5 mm²) -> XT60 -> [ MAIN BOARD: AUDIO, BT & 8-CH DSP AMP CORE ]
  CAR HARNESS (40-pin Quadlock) -> PLUG-IN ADAPTER HARNESS (A1-A8 speakers to the amp outputs)
    A11/A12 GND, A13 -> GND          LM74700-Q1 -> LM5069 -> SM8S33A -> LM2576HV 5 V buck + LM5122 24–28 V boost
                                     ESP32 #1 (Classic BT A2DP/HFP/AVRCP only, Mic I2S1)
                                     I2S0 + I2C -> 4x TI TAS5830 (8ch, up to ~50W/ch peaks) -> 8 Door Speakers
                                                -> 1x TI PCM5122 Sub DAC -> Sub RCA Out -> Trunk Sub Amp
                                                      ^
                                                      | Inter-board UART + Power
                                                      v
    A9/A10 MM-CAN (125 kbps) ----> [ FACEPLATE BOARD: FACEPLATE, CAN & WI-FI/BLE HOST ]
    B6/B8 SWC Ladder -> ADC1         ESP32 #2 (Wi-Fi DSP Tuning Web UI @ 192.168.4.1 + BLE Nav)
    B2 <- Switched +12V Ant.         Toggleable CAN transceiver + I2C extension header
                                     14-pin J1 -> Stock 6000CD Faceplate (125 kHz LCD I2C + 2.4 kHz Key/PWM I2C + Dial)
```

## Status of the three core reverse-engineering areas (as of 2026-11-30)

1. **Quadlock harness type:** Mondeo Mk4 community documentation confirms a **CAN-type harness** where ignition (`0x285`) and illumination (`0x287` / `0x289`) arrive over MM-CAN while steering-wheel audio buttons use an analogue resistor ladder on `B6/B8` `[S, community]`. In-car probing on 2026-11-25 confirmed the `A11/A12` grounds (`BK/BU`), permanent +12 V on `A15` (`plain grey`), and the absence of any external factory amplifier `[M]`. Remaining pin checks on `A16` will formally close out the harness voltage table ([Harness voltage checks](steps/01c-voltage.md)).
2. **Faceplate `J1` pinout and communication protocols:** **Solved on 2026-11-28 `[M]`.** An unpowered continuity and diode-mode teardown (2026-11-26), in-car DC voltage measurements across three headlight dimmer states (2026-11-27), and 187 in-car logic analyzer captures (2026-11-28) completely decoded all 14 pins on the faceplate's `J1` header:
   - **Display Bus (`J1-11 SDA`, `J1-12 SCL`):** `~125 kHz` I²C (`4.9 V`) sending 52-byte frames (`469` clock pulses) to slave address `0x70` (an NXP `PCF8576`-compatible 40×4 universal LCD segment driver inside the removable 6-pin display module `VP7S7F-ASY105A-AB`), consisting of a fixed 12-byte command header followed by 40 bytes of segment RAM.
   - **Button & Illumination Bus (`J1-9 SDA`, `J1-10 SCL`, `J1-13 IRQ`):** `~2.4 kHz` software I²C (`4.9 V`) plus an active-LOW `3.3 V` interrupt line (`J1-13`) between the main board and the faceplate's Freescale `MC68HRC908JL3E` microcontroller (`IC1`). Every transaction is 6 bytes (`55` clock pulses) protected by an 8-bit sum checksum, carrying all 25 pushbutton bitmaps (`0x80 0x40 ...` and `0x80 0x43 ...`), key acknowledgements (`0x81 0x70 ...`), periodic heartbeats (`0x80 0x22 0x07 0x02 0x08 0x33`), and display/button backlight PWM + power state commands (`0x81 0x50 <BtnPWM> <DispPWM> <State> <Chk>`).
   - **Center Rotary Volume Knob (`J1-6`, `J1-7`, `J1-8`):** Direct mechanical quadrature encoder Phase A (`J1-6`) and Phase B (`J1-7`) switching to ground against `3.07 V` pull-ups, bypassing `IC1`, with the push switch (`ON/OFF`) on `J1-8`.
   - On 2026-11-30 an ESP32 drove the faceplate on the bench and the whole LCD RAM map (characters, punctuation, clock, icons) was measured on the glass `[M]`. Full protocol tables live in [Faceplate and display](car/faceplate-display.md) and the [Faceplate log](logs/faceplate-log.md).
3. **Convers+ MM-CAN emulation:** Public Mondeo Mk4 CAN ID tables (Go4IT CAN-DB, MK4-Wiki, MicroHacker) provide strong leads, but because payloads vary by vehicle configuration, our emulation uses a strict **capture → diff → replay** workflow from this car's own stock radio traffic. Once a solid 2.8 mm terminal tap or Quadlock pigtail is connected to `A9/A10`, Phase 3 ([MM-CAN traffic capture](steps/01e-y-harness-capture.md)) will record the stock radio across all 17 operating scenarios before the stock main board is retired. See [CAN bus](car/can-bus.md) and [Convers+ emulation](emulation/convers-plus-emulation.md).

## Build staging

| Stage | Form | Location | Purpose |
|---|---|---|---|
| Probing | ESP32 dev board + CAN transceiver / resistor divider harness, laptop-powered | Car, passive | Measure voltages, capture faceplate J1 signals and MM-CAN traffic (listen-only) |
| Prototype 1 | **Breadboard** | Bench only, logic only (**no 12 V on the breadboard**) | Drive the detached faceplate from `ESP32 #2`, map character segments, test `ESP32 #1` Bluetooth audio and CAN rehearsal |
| Prototype 2 | **Three prototype PCBs** (Faceplate board, Main board 1 amplifier, Main board 2 power), plug-in ESP32 dev boards; replaces the earlier perfboard stage (`2026-12-01`) | Bench, then car | Verify automotive power protection, wake/sleep, Convers+ emulation stages C–F, and hands-free call quality |
| Final | **2-Board Universal PCBA Stack** (Main board Audio/DSP/Amps + Faceplate board Faceplate/CAN/Wi-Fi Host) | Car, inside the radio cavity behind the stock faceplate | Permanent, factory-clean installation |

## Core operating principles

- Do not order custom PCBs or next-stage hardware until the current phase's verification checks pass.
- The ESP32 **transmits nothing on the car's CAN bus** until emulation Stage C, and even then only replays frames captured from this specific car on the 125 kbps MM-CAN bus—never on HS-CAN, and never onto a sleeping bus ([Safety](safety.md)). Transmitting on an isolated desk bus with no car connected is used for bench testing beforehand.
- The full execution sequence and dependencies are tracked in the [Roadmap](steps/roadmap.md).
