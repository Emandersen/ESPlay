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

Keep the stock **faceplate, display, buttons and knobs** (and cover), so the dash looks factory. Remove everything else in the radio (only the button PCB stays). The new electronics are **mounted inside the radio cavity**, behind the stock faceplate ([F18](decisions.md#made)). Put in:

- an **ESP32** (classic ESP32, firmware in ESP-IDF, no Rust, no Arduino, [F17](decisions.md#made)) that drives the stock (red) display and reads the stock buttons ([F20](decisions.md#made): no replacement display)
- **Bluetooth** music (A2DP) with track info (AVRCP) and hands-free calls (HFP)
- simple **turn-by-turn prompts** from the phone (Android)
- an **aftermarket DSP and amps**, with active speakers and a sub
- **radio emulation on CAN** so the Convers+ cluster keeps showing source and track text (fixed requirement, added 2026-11-16)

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

## The three big unknowns

1. **Radio plug type:** the Mondeo Mk4 sources say **CAN type** (ignition MM 0x285, dimming 0x287/0x289; SWC still a B6/B8 ladder) [S, community]. See [Radio variants and amp](car/radio-variants-and-amp.md). [Step 1C](steps/01c-voltage.md) confirms it by measurement.
2. **Faceplate protocol:** nothing public describes it. See [Faceplate and display](car/faceplate-display.md). Decided in [step 2](steps/02-bench-faceplate.md). Captured on the bench with an ESP32 as a sampler ([Q29](open-questions.md#questions)), then the ESP32 drives the stock display ([F20](decisions.md#made)).
3. **Convers+ CAN messages:** Mondeo Mk4 ID **leads** are public (Go4IT CAN-DB, mk4-wiki, MicroHacker), but nobody has published a radio replacement that keeps the Convers+ menus, and payloads differ per car. This car's radio frames must be captured. See [CAN bus](car/can-bus.md) and [Convers+ emulation](emulation/convers-plus-emulation.md). Captured in [step 1E](steps/01e-y-harness-capture.md).

Plus: whether a factory amp exists (expected: none on a 6000CD car, [Radio variants and amp](car/radio-variants-and-amp.md#factory-amp-d2)), and whether one ESP32 gives usable call quality ([Bluetooth](firmware/bluetooth.md)).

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
