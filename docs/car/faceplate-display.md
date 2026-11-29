# Faceplate and display

[Index](../INDEX.md) · Teardown and protocol captures documented in [Faceplate teardown and J1 protocol decode](../steps/02-bench-faceplate.md) and the [Faceplate log](../logs/faceplate-log.md) · See also: [Level shifters](../hardware/level-shifters.md) · [Pin plan](../firmware/pin-plan.md) · [Radio variants and amp](radio-variants-and-amp.md)

The replacement architecture retains only the **stock faceplate PCB, red segmented display, buttons, and knobs** of the Ford 6000 CD head unit while removing the legacy main board and CD mechanism. To keep a 100% factory appearance, **the original red segmented LCD module (`VP7S7F-ASY105A-AB`) is driven directly by our ESP32** using the I²C protocol decoded from live in-car captures on 2026-11-28.

## Prior public knowledge

| Topic | Public status prior to this teardown |
|---|---|
| Public teardown, schematic, flex pinout, display driver, or protocol for any Mk4-era Ford faceplate (6000 CD, Sony, FX) | **None published** `[S, absence across MK4-Wiki, MicroHacker, GitHub, TalkFord, FordOwnersClub, Elektrotanya]`. MK4-Wiki's 6000 CD "Komponenten" page was empty, and MicroHacker noted the FX/NX mainboard-to-front-panel link remained undecoded `[S,` [MH t=127](https://microhacker.denkdose.de/viewtopic.php?t=127&start=20)`]` |
| Manufacturer schematics | Visteon did not release service schematics for the Mk4 6000 CD generation (`BS7T-18C815-xx`) `[S]` |
| Faceplate construction | Separate front PCB connected to the main board via a flat ribbon cable, with micro-switches and green backlight LEDs behind the buttons `[S,` [fordownersclub 37190](https://www.fordownersclub.com/forums/topic/37190-amfm-button-does-not-work-on-my-mondeo-6000cd-stereo/)`]` |

## Comparison with an older Galaxy Mk3 6000 CD teardown

Before opening our 2011 facelift Mondeo unit (`BS7T-18C815-AF`), the only public internal photos of an EUCD-platform 6000 CD came from a bench teardown of an older 2007 Galaxy Mk3 unit (`6M2T-18C815-AG`, board `VISTEON PWB 14041 / VP656F-14A608-CF`) `[S,` [GR](https://github.com/gorevyoneticisi/ford-6000cd-tms470-unlock-research)`]`:
- That 2007 board used a **TI `TMS470R1VF689`** ARM7 main MCU (`3.3 V`) and a `~26-contact` board-edge receptacle.
- As our teardown below proved, the 2011 facelift Mondeo unit (`BS7T-18C815-AF`) is a newer hardware revision (`VPAELF-14A608-AD / PWB17133`) built around a **Renesas `V850ES/SJ3` (`µPD70F3357`)** main MCU and a **14-pin single-row faceplate connector (`J1`)**.

## Teardown of this car's faceplate (`2026-11-25/26 [M]`)

Full pin-by-pin continuity measurements, signal captures, and photos are archived in the [Faceplate log](../logs/faceplate-log.md).

| Component | Teardown finding |
|---|---|
| Faceplate microcontroller (`IC1`) | **Freescale `MC68HRC908JL3E`** (28-pin SOIC, RC oscillator) `[M, photo]`. 8-bit HC08 core, 4 KB flash, 128 B RAM, 23 I/O, 12-ch ADC, 7 keyboard-interrupt pins, LED sink drivers; **no hardware UART/SPI/I2C and no on-chip LCD driver**; operates at 3 V or 5 V `[S,` [datasheet Rev. 4](https://datasheet.chipsmall.com/MC908JL3ECPE/325222.pdf)`, ` [NXP fact sheet](https://NXP.com/docs/en/fact-sheet/908JK1JK3JL3F.pdf)`]`. Only IC on the faceplate PCB `[M]` |
| Faceplate connector (`J1`) | 14-pin single-row white SMD header `[M]`. Pins `1, 2, 14` = `GND`; pin `3` = `IC1 VDD`; pins `4, 9, 10, 13` connect to `IC1` (`PTB4`, `PTA0/KBI0`, `PTB5`, `IRQ`) through `1 kΩ` / `150 Ω` series resistors; pins `5–8` and `11–12` bypass `IC1` completely `[M]` |
| Faceplate PCB rear (`IS3911AB02989`) | Marked `IS3911AB02989` "Island Bezel Satin" (`BC1`) `[M, photo]`. Contains switching transistors `Q3/Q103/Q104/Q171` near `J1` for backlight PWM dimming, test points `TP300–TP308` around `IC1`, center rotary encoder contacts (`J1-6/7/8`), and spring clips that hold the removable display module |
| Ribbon cable to main board | **14-wire grey ribbon**, red edge stripe = pin 1, **straight-through** (`1→1 ... 14→14`). Ribbon pins `1, 2, 14` read `~1 Ω` to main-board ground and the metal chassis; pin `3` reads `~4.2 kΩ` to ground in both directions `[M, 2026-11-26]` |
| Removable 6-pin LCD module (`VP7S7F-ASY105A-AB`) | **Separate 6-pin red transmissive segmented LCD module**, removable from the faceplate PCB `[M, 2026-11-26]`. Frame stamped `MAJ050T001A M11G28704 VP7S7F-ASY105A-AB` with a `P9384 YH-BL06083 4 / MAKROLON 2858` diffuser housing. Connects to **6 pads next to `R181/R182`** on the faceplate PCB (pad 1 nearest `R181`): **pad 2 = `GND`** (`~1.1 Ω` to `J1-1`); **pad 4 = `J1-12` (`SCL`)** and **pad 5 = `J1-11` (`SDA`)**, each through `~150 Ω` (`R182`/`R181`, marked `151`); **pads 1 and 3 are joined and connect to `IC1` pin 16 (`PTD0/ADC11`) via `~1 kΩ`**; **pad 6** is the LED backlight anode fed from `J1-5` (`~12 V`) via the faceplate's PWM transistors `[M, 2026-11-26/28]`. Contains an internal **NXP `PCF8576`-compatible 40×4 universal LCD segment driver** at 7-bit I²C address `0x38` (`0x70` Write) `[M, 2026-11-28]` |

## Teardown of this car's main board (`2026-11-26 [M]`)

The stock main board is marked **Visteon `VPAELF-14A608-AD / PWB17133`** (edge stamp `GTC18 V-0 1138-72-04`) `[M, photo]`.

![Main board, top side, annotated](../hardware/photos/mainboard-top-annotated.jpg)

| Designator | Part marking and identity | Notes |
|---|---|---|
| `IC701` | `D70F3357GJ(A)` `V850ES/SJ3` `1119KE404` — **Renesas (NEC) `µPD70F3357GJ(A)` main MCU** | 144-pin LQFP, `2.85–3.6 V` (`3.3 V`) supply, 1× integrated CAN controller `[S,` [Renesas](https://www.renesas.com/en/products/v850es-sg3/part-details/upd70f3357gj%28a%29-uen-a)`, ` [DigiKey](https://www.digikey.de/en/products/detail/renesas-electronics-corporation/UPD70F3357GJ-A-GAE-AX/21409712)`]` |
| `IC501` | `NXP 70184SC` `SV0347.1` `ZSD11441`, ~128–144-pin QFP beside the tuner shield cans | Custom NXP automotive radio/audio DSP IC `[I]` |
| `IC900` | `TC94A34FG` `1139 HAL` `009 JAPAN` `675972` (64-pin QFP) with **`Y900` = `16.934 MHz`** crystal | Toshiba `TC94A`-series single-chip CD processor `[I,` [TC94A29FB family](https://dtsheet.com/model/3549688)`]` |
| `J602` | White FPC/FFC socket at the board edge beside `IC900` | **CD mechanism** flex connector `[M]` |
| Faceplate ribbon | 14-wire grey ribbon with red stripe on pin 1 (bottom left socket) | **Faceplate `J1` link** (`14 wires`, straight-through to faceplate header `J1`) `[M, 2026-11-26]` |
| Rear vertical board | Daughterboard mounted vertically in front of the cast-aluminium heatsink | Quadlock rear connector and speaker power-amplifier board `[M]` |

Photos: [overview](../hardware/photos/mainboard-top-overview.jpg), [IC501 + IC701](../hardware/photos/mainboard-ic501-nxp-ic701-v850.jpg), [IC701 close-up](../hardware/photos/mainboard-ic701-v850es-sj3-closeup.jpg), [IC900 / J602 / faceplate ribbon](../hardware/photos/mainboard-ic900-j602-faceplate-ribbon.jpg), [IC900 TC94A34FG + Y900 close-up](../hardware/photos/mainboard-ic900-tc94a34fg-y900-j602-closeup.jpg), [tuner cans + IC501](../hardware/photos/mainboard-tuner-cans-ic501.jpg).

## Annotated hardware diagrams and photos (`2026-11-26`)

![Faceplate interface diagram](../hardware/photos/faceplate-j1-connection-diagram.svg)

| Image | Description |
|---|---|
| ![](../hardware/photos/mainboard-top-annotated.jpg) | Main board top side: `IC701` V850 MCU, `IC501` NXP DSP, `IC900` CD processor, `J602` (CD mechanism), 14-wire grey faceplate ribbon, tuner cans, and rear Quadlock/heatsink board |
| ![](../hardware/photos/mainboard-ic900-closeup-annotated.jpg) | Close-up of `IC900` (`TC94A34FG`), `Y900` (`16.934 MHz`), `J602` → CD mechanism, `IC701`, and unpopulated `J701` |
| ![](../hardware/photos/mainboard-underside-ribbon-annotated.jpg) | Main board underside showing the 14-wire faceplate ribbon socket pins and `IC1180` |
| ![](../hardware/photos/faceplate-back-j1-annotated.jpg) | Faceplate PCB rear: `J1` (pin 1 = GND end nearest `IC1`, pin 14 = outer GND), switching transistors `Q103/Q171/Q104/Q3`, rotary dial contacts, display holder springs, `CL1`, and `IC1` |
| ![](../hardware/photos/faceplate-back-display-annotated.jpg) | Faceplate PCB rear: `IC1`, 6-pad display module landing (pad 1 nearest `R181`), series resistors `R181/R182` (`150 Ω`), and `TP3xx` test points |
| ![](../hardware/photos/display-module-annotated.jpg) | Removable 6-pin segmented LCD module (`VP7S7F-ASY105A-AB`) |

## Measured logic levels (`2026-11-27 [M]`) and decoded `J1` protocols (`2026-11-28 [M]`)

In-car multimeter measurements across three illumination states (headlights off, headlights on + dimmer max, headlights on + dimmer min) established the exact voltage domains on `J1` ([Faceplate log](../logs/faceplate-log.md#connector-j1-pin-table)):
- **Supply and rotary encoder rails:**
  - **`J1-3 (Purple, IC1 pin 7 VDD)`:** **`3.07 V / 3.07 V / 3.07 V`** (steady `~3.1 V` supply) `[M]`.
  - **`J1-5 (Grey, LED backlight supply)`:** **`12.05 V / 11.49 V / 11.55 V`** (`~12 V` rail; must never connect to an ESP32 pin) `[M]`.
  - **`J1-6 (Green, Rotary Phase A)`** and **`J1-7 (Red, Rotary Phase B)`:** **`3.06–3.09 V`** open-circuit (`3.07 V` weak pull-ups on the main board) `[M]`.
- **Signal lines (6 channels):**
  - **`J1-11 (Blue, Display SDA)`** and **`J1-12 (Blue-up, Display SCL)`:** idle at **`4.9 V`** and dip visibly on a multimeter during screen updates `[M]`.
  - **`J1-9 (White, IC1 SDA)`** and **`J1-10 (Yellow, IC1 SCL)`:** idle at **`4.9 V`** `[M]`; **`J1-4 (Brown, IC1 PTB4)`** sits at **`4.3 V`** steady HIGH `[M]`.
  - **`J1-13 (Orange, IC1 IRQ)`:** idles at **`3.3 V`** `[M]` (driven directly by the 3.3 V main-board V850 MCU).

All three faceplate communication paths were **100% decoded from 189 in-car logic analyzer captures on 2026-11-28 `[M]`** (full capture breakdown in the [Faceplate log](../logs/faceplate-log.md#signal-captures-2026-11-28-in-car-j1-session--189-captures-m)):

1. **Display Module Bus (`J1-11 SDA`, `J1-12 SCL`, `4.9 V`, `~125 kHz` I²C) `[M]`:**
   - Every display update is a **52-byte I²C write transaction (`469` clock pulses = `938` clock edges, `~3.75 ms`)** to **slave address `0x70` (`7-bit 0x38` Write — standard NXP `PCF8576C` / `PCA8576C` / `PCF85176` 40×4 universal LCD segment driver address `[S]`)**.
   - **12-byte fixed command header:** `70 80 C8 80 00 80 E0 80 F8 80 F0 40` (`0xC8` = Mode Set 1:4 mux, 1/3 bias, display enabled; `0x00` = data pointer 0; `0xE0` = device select 0; `0xF8 / 0xF0` = bank/blink control; `0x40` = final command byte with continuation bit `0`, followed by 40 bytes of display RAM).
   - **40-byte segment bitmap payload:** drives the **11× 14-segment alphanumeric starburst character cells** on the left, the **4-digit 7-segment clock** on the right (payload bytes `15..19`, with byte `17` bit `0x40` toggling once per second for the blinking colon `:`), and the status icons.
2. **Faceplate `IC1` Button & Illumination Bus (`J1-9 SDA`, `J1-10 SCL` at `4.9 V`, `J1-13 IRQ` active-LOW at `3.3 V`, `~2.4 kHz` software I²C) `[M]`:**
   - Every transaction is **6 bytes (`[Addr, Cmd, D0, D1, D2, Chk]`, `55` clock pulses = `110` clock edges, `~22.5 ms`)** with an exact 8-bit sum checksum `Chk = (Cmd + D0 + D1 + D2) & 0xFF`.
   - **24 matrix pushbuttons (`80-40-<B0>-<B1>-<B2>-<Chk>`):** each button sets a single bit in the 24-bit bitmap `B0..B2` (`B0`: `0x80`=`KEY_2`, `0x40`=`KEY_1`, `0x20`=`CLOCK`, `0x10`=`CD/AUX`, `0x08`=`KEY_3`, `0x04`=`KEY_6`, `0x02`=`KEY_5`, `0x01`=`TA`; `B1`: `0x80`=`RADIO`, `0x40`=`KEY_4`, `0x20`=`KEY_9`, `0x10`=`KEY_STAR`, `0x08`=`RIGHT 3`, `0x04`=`SOUND`, `0x02`=`KEY_7`, `0x01`=`SEEK_NEXT`; `B2`: `0x80`=`SEEK_PREV`, `0x40`=`RIGHT 4`, `0x20`=`MENU`, `0x10`=`KEY_8`, `0x08`=`KEY_HASH`, `0x04`=`KEY_0`, `0x02`=`PHONE_END`, `0x01`=`PHONE_ANS`).
   - **Top `EJECT` button:** `80-43-00-00-00-43`; **Button release (all keys up):** `80-40-00-00-00-40`; **Periodic `IC1` heartbeat (~1 s):** `80-22-07-02-08-33`.
   - **Main board → `IC1` transactions (main board pulls `J1-13 IRQ` LOW `~300 µs` before START, releases HIGH after STOP):**
     - **Key ACK:** `81-70-00-00-00-70` (sent `~36 ms` after a button-down frame).
     - **Illumination & Power State (~1 s & on dimmer changes):** `81-50-<DispPWM>-<BtnPWM>-<State>-<Chk>` (`<DispPWM>` = `0x1E` daytime / `0x1D` lights on max / `0x05..0x0C` dimmer sweep; `<BtnPWM>` = `0x64` daytime / `0x62` lights on max / `0x12..0x2A` dimmer sweep; `<State>` = `0x1F` Radio ON, `0x13` Radio OFF/standby).
   - **`J1-4 (Brown, IC1 PTB4, 4.3 V)`:** stayed 100% steady HIGH (`0 edges` across all 38 Run C captures).
3. **Center Rotary Volume Knob (`J1-6 Green`, `J1-7 Red`, `J1-8 Red-up`) `[M/I]`:**
   - Bypasses `IC1` completely: **`J1-6 (Green)` = Quadrature Phase A** and **`J1-7 (Red)` = Quadrature Phase B** (`3.07 V` weak pull-ups on the main board; switch to GND for `12–24 ms` per detent when rotated) `[M]`.
   - **`J1-8 (Red-up)` = Push Switch (`ON/OFF`)** `[I]` (pressing it caused the main board to send standby command `81-50-1E-64-13-E5`). Because `J1-6/7/8` are passive mechanical contacts to GND, the ESP32 reads them directly at `3.3 V` with `10 kΩ` pull-ups and zero 5 V level shifters.

## CAN illumination integration

On facelift Mondeo Mk4 models (from mid-2008 onward), dashboard illumination brightness arrives **over MM-CAN** rather than Quadlock pin `A14`: **`0x287`** carries display brightness and **`0x289`** carries button/key LED brightness as 16-bit values (`0x0000..0x03FF`) every 200 ms `[S, MK4-Wiki` [brightness](https://mk4-wiki.denkdose.de/artikel/can-bus/kommunikationen/radio_satnav_brightness)`]`. `ESP32 #2` translates those incoming CAN brightness frames directly into `81-50-<DispPWM>-<BtnPWM>-1F-<Chk>` commands to `IC1` on `J1-9/10`, preserving smooth factory dimming across both the red LCD and the green button LEDs.

## Direct ESP32 drive summary

| Subsystem | Confirmed hardware behavior `[M, 2026-11-28]` | `ESP32 #2` interface on Board 2 |
|---|---|---|
| **Red segmented LCD (`J1-11/12`)** | Internal `PCF8576`-class I²C segment driver at `0x70` (`~125 kHz`, 52 bytes/frame); refreshes the LCD glass autonomously | Hardware I²C master (`GPIO 21/22`) via `3.3 V ↔ 5 V` open-drain level shifter (`BSS138` / `TXS0108E`) |
| **25 pushbuttons & backlight PWM (`J1-9/10/13`)** | `IC1` (`MC68HRC908JL3E`) scans keys and drives LED/display PWM over `~2.4 kHz` 6-byte I²C (`J1-9/10`) with active-LOW `3.3 V` `J1-13 IRQ` | `2.4 kHz` I²C (`GPIO 18/19` via open-drain shifter) + direct `3.3 V` GPIO output (`GPIO 23` via `1 kΩ`) for `J1-13 IRQ` |
| **Rotary volume knob (`J1-6/7/8`)** | Passive mechanical quadrature contacts to `GND` (`J1-6/7`) + push switch (`J1-8`) | Direct `3.3 V` inputs (`GPIO 34/35` hardware `PCNT` + `GPIO 32` button input) with `10 kΩ` pull-ups to `3.3 V` |
