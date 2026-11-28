# Project overview

[Index](INDEX.md) · See also: [Status](status.md) · [Decisions](decisions.md) · [Safety](safety.md)

**One line:** keep the stock radio faceplate, display, buttons and knobs in a 2012 Ford Mondeo Mk4 Titanium. Gut everything in the radio except the button PCB (faceplate) and build a new ESP32 radio inside the radio cavity. The ESP32 handles Bluetooth music and calls, track info, turn prompts and DSP/amps. It also **emulates the factory radio on MM-CAN (the radio's bus) so the Convers+ cluster display keeps working**.

Evidence labels ([S], [I], [U], [M], [stated], unknown) are explained in [Working conventions](conventions.md#evidence-labels).

## The car

| Item | Value | Label |
|---|---|---|
| Model | Ford Mondeo Mk4 estate, 2012, Titanium trim | [stated by owner] |
| Built | Genk, 2011 | [stated] |
| Engine | 2.0 TDCi 140 hp diesel, manual, about 450,000 km | [stated] |
| Country | Denmark (EU) | [stated] |
| Cluster | Convers+ (colour screen between the dials) | [stated] |
| Radio | Stock Ford unit. Expected: **6000CD, BS7T-18C815-AD, oval front** (sale-listing photos show a 6000 CD faceplate) [I, medium]; Sony or nav not excluded until the label is read ([Q1](open-questions.md#questions)). Its display looks **segmented** [stated] (listing photos: "dot-matrix", [K11](open-questions.md#conflicts-between-sources)); the main chip is old with unreadable markings | [stated] / [I] |
| Radio plug | 40-pin Quadlock, blocks A (16), B (12), C (12); **CAN-type harness** (no ignition or illumination wire) | [S, community], verify ([Q3](open-questions.md#questions), [Quadlock pinout](car/quadlock-pinout.md)) |
| Radio bus | **MM-CAN, 125 kbps** on A9/A10 (the tap point); the cluster (IPC) gateways it to MS-CAN | [S, community] ([CAN bus](car/can-bus.md#buses-and-where-the-radio-sits)) |

## Goal

Keep the stock **faceplate, display, buttons and knobs** (and cover), so the dash looks factory. Remove everything else in the radio (only the button PCB stays). The new electronics are **mounted inside the radio cavity**, behind the stock faceplate ([F18](decisions.md#made)), using a **2-Board Universal Radio-Modernisation PCB stack** ([F9](decisions.md#made), [F25](decisions.md#made), all SMD parts factory-assembled via PCBA and only large through-hole parts hand-soldered):

- **Board 1 — Universal Audio, Classic BT Audio, Mic, DSP & Built-in Power Amp Core (`ESP32 #1`):**
  - **100% dedicated to Classic Bluetooth Audio** (`A2DP` music, `AVRCP` track info, `HFP` hands-free calls — Wi-Fi/BLE kept OFF on `ESP32 #1` to eliminate RF coexistence dropouts) + **microphone front-end** (`I2S1`)
  - **On-board all-digital `I²S + I²C` DSP & Class-D Amplifier Stage:** `1..4× TI TAS5825M` (`up to 8 channels × 50–65 W RMS` digital-input Class-D amps with built-in 96 kHz hardware DSP for active crossovers, 15-band EQ, time alignment, and limiters across all 8 Mondeo door speakers, powered by an on-board `12 V → 24 V` boost converter) + **`1× TI PCM5122/5142` Smart Subwoofer DAC → Sub RCA Line-Out** (digital bass level, crossover, and phase modulation right at the Sub RCA output, no analog inline bass knob)
- **Board 2 — Universal Faceplate, Car Extremities, Wi-Fi/BLE Configuration Host & Extension Board (`ESP32 #2`):**
  - **Hosts the `Wi-Fi Web Server` (browser-based DSP/EQ/crossover/subwoofer tuning GUI) + `BLE` app interface** (for live DSP configuration and **turn-by-turn navigation prompts** without touching `ESP32 #1`'s Bluetooth audio radio)
  - Drives the stock red segmented display (`125 kHz` I²C `0x70` on `J1-11/12`), reads all 25 buttons and controls backlight PWM (`2.4 kHz` I²C + `IRQ` on `J1-9/10/13`), and reads the rotary volume encoder (`J1-6/7/8`) ([F20](decisions.md#made), [F24](decisions.md#made)) — with multi-voltage digital/analog GPIO banks adaptable to any non-LED vintage faceplate
  - Reads **SWC** (`B6/B8` ladder), controls stock-like outputs (`A13` GND, `B2` switched 12 V), and includes an **on-board MM-CAN transceiver (`A9/A10`)** for **Convers+ cluster emulation** ([F2](decisions.md#made)) that **can also be programmed OFF** for standalone/non-CAN operation
  - Exposes an **Extension Module Bus (`SPI + UART + I²C + ADC/GPIO + Power`)** to plug in sensors, custom modules, or a **3rd ESP32 co-processor** (e.g. for digital TFT displays or offloading)

It should be **as seamless and stock-seeming as possible**, and the stock radio must stay re-fittable during development.

## Target architecture

```mermaid
flowchart LR
  BAT[Battery / fuse box] --> HAR[Car harness, Quadlock A/B/C]
  HAR --> ADP[Quadlock adapter lead, stock radio re-fittable]
  ADP --> PW[Baseboard power: fuse, reverse-pol, TVS, buck, filter, ignition sense]
  ADP -- A9/A10 MM-CAN --> CANX[SN65HVD230 3.3 V]
  CANX --> ESP[ESP32 classic: BT A2DP+HFP, TWAI CAN, faceplate, buttons]
  PW --> ESP
  ESP --> LS[Level shifters if faceplate is 5 V] --> FP[Stock faceplate: display + buttons]
  ESP -- I2S --> DSP[DSP board: ADAU1701/1452 or software DSP]
  DSP --> AMP[Amps, own fused battery feed] --> SPK[Speakers active + sub]
  PH[Android phone] -. Bluetooth .-> ESP
  MIC[Mic] --> ESP
```

ASCII fallback:

```
 BATTERY ---- own fuse, heavy wire -----------------------------> AMP(S) -> SPEAKERS + SUB
 CAR HARNESS -> ADAPTER LEAD -> [ BASEBOARD ]                      ^ remote-on
   A15 perm 12V              fuse > rev-pol > TVS > buck > ESP32   |
   ign + dimming on MM-CAN   SN65HVD230 <-> A9/A10 MM-CAN          |
   B6/B8 SWC ladder -> ADC   ESP32 --I2S--> DSP --line out---------+
   A13 -> GND, B2 <- SW 12V  (stock-like outputs on the baseboard)  |
                             ESP32 --(level shift)--> FACEPLATE
 PHONE ~~ Bluetooth (A2DP, HFP, AVRCP, BLE nav) ~~> ESP32 <--- MIC
```

## The three big unknowns (status as of 2026-11-28)

1. **Radio plug type (`D1`):** the Mondeo Mk4 sources say **CAN type** (ignition MM 0x285, dimming 0x287/0x289; SWC still a B6/B8 ladder) [S, community]. `A11/A12` GND (`BK/BU`) and `A15` +12 V (`plain grey`) confirmed in-car 2026-11-25 [M]; [Step 1C](steps/01c-voltage.md) confirms `A16 = 0 V` by measurement.
2. **Faceplate J1 pinout & protocol (`D3 → F24`):** **SOLVED 2026-11-28 [M]!** Unpowered teardown (2026-11-26), in-car powered voltage check (2026-11-27), and 189 in-car logic analyzer captures (2026-11-28) decoded all 14 pins on `J1`: Display Bus = `~125 kHz` I²C (`0x70` `PCF8576`-class, 52 bytes/frame on `J1-11/12`); Button & Backlight Dimmer Bus = `~2.4 kHz` 6-byte I²C (`0x80/0x81` with 8-bit sum checksum on `J1-9/10` + `3.3 V` active-LOW `IRQ` on `J1-13`, all 25 buttons + PWM dimmer mapped); Rotary Volume Knob = direct mechanical quadrature contacts to GND on `J1-6/7` (`3.07 V` pull-up) + push switch on `J1-8` [I]. See [Faceplate and display](car/faceplate-display.md) and [Faceplate log](logs/faceplate-log.md).
3. **Convers+ CAN messages (`D5`):** Mondeo Mk4 ID **leads** are public (Go4IT CAN-DB, mk4-wiki, MicroHacker), but nobody has published a radio replacement that keeps the Convers+ menus, and payloads differ per car. This car's radio frames will be captured in Phase 3 ([step 1E](steps/01e-y-harness-capture.md)) once the A9/A10 Quadlock tap is connected reliably. See [CAN bus](car/can-bus.md) and [Convers+ emulation](emulation/convers-plus-emulation.md).

Plus: **no factory amp (`F23`, confirmed 2026-11-25 [M, visual])**, and **two ESP32s across a 2-Board Universal PCBA stack (`F25`, decided 2026-11-28)** where `ESP32 #1` (Board 1) runs only Classic Bluetooth Audio (`A2DP/HFP/AVRCP`) + `1..4× TAS5825M` digital Class-D DSP amps + `PCM5122` Sub RCA DAC, while `ESP32 #2` (Board 2) drives the faceplate, car extremities, toggleable CAN, Extension Module Bus, and the **Wi-Fi DSP Tuning Web Server + BLE app**.

## Build staging

| Stage | Form | Where | Purpose |
|---|---|---|---|
| Probing | Dev board + CAN module on Dupont wires, laptop-powered | Car, passive | Learn the car. Listen only |
| Prototype 1 | **Breadboard** | Bench only, logic only, **no 12 V on the breadboard** | Faceplate, Bluetooth, CAN rehearsal |
| Prototype 2 | Soldered **perfboard**, modules in female headers (swappable) | Car | Integration, reliability, calls; buck modules; strain relief |
| Final | **Fully custom PCB** around the ESP32, CAN, DAC/DSP connector, power | Car, inside the radio cavity behind the stock faceplate | Permanent, tidy, stock-looking |

The prototype modules (SN65HVD230, TXS0108E) are throwaway; the final PCB puts the same chips directly on the board. See [Baseboard and final PCB](hardware/baseboard-pcb.md).

## Rule for every phase

Don't buy hardware for phase N+1 until phase N's exit criteria pass. The ESP32 **transmits nothing on the car's CAN bus** until emulation stage C, and then only recorded frames, only on the radio's MM-CAN, never on HS-CAN, and never to a sleeping bus. See [Safety](safety.md). Transmitting on an isolated desk bus with no car connected is allowed before stage C ([F19](decisions.md#made)).

The phase order and dependencies are in the [Roadmap](steps/roadmap.md).
