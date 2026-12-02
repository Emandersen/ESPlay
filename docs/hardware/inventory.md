# Hardware inventory

[Index](../INDEX.md) · See also: [ESP32](esp32.md) · [Decisions](../decisions.md)

Components currently on the bench, ordered, or planned for upcoming build stages. Prices are listed in DKK (`1 EUR ≈ 7.46 DKK`).

## On hand before the project

| Item | Role | Specifications & notes |
|---|---|---|
| Classic ESP32 dev board, CH340 (micro-USB, 38-pin DevKitC layout, 25.40 mm row spacing) | Probing firmware (CAN sniffer, logic sampler, desk sender); prototype ESP32 #1 on Main board 1 (no PSRAM; the `WROVER-E` comes with the product board) | `ESP32-D0WD-V3` rev v3.0, 4 MB flash, 40 MHz crystal, CH340 USB-serial (`esptool.py`, `2026-11-24 [M]`, [ESP32](esp32.md#identified-on-the-desk-2026-11-24)); MAC `c8:f0:9e:30:5b:00` |
| 2× `LM2596`-class buck converter modules | Bench-only `12 V → 5 V` step-down | `40 V` operating / `45 V` absolute max (`TI LM2596` `[S]`); suitable for current-limited bench work only, not load-dump safe ([Power](power.md#component-rules)) |
| 600-piece through-hole resistor assortment | Passive `10 kΩ / 20 kΩ` `J1` voltage dividers, `10 kΩ` pull-ups, and `68 kΩ + 10 kΩ` ignition sense divider | Used to build the 4-wire `♀ ↔ ♀` `J1` probing harness (`7× 10 kΩ` resistors, `2026-11-28 [M]`) |
| Digital multimeter | Continuity, diode mode, resistance, and DC voltage checks | |
| Soldering station & hand tools | Harness assembly, header soldering, and `R2` terminator removal | |
| Laptop (battery-powered during car probing) | Flashing, `capture.py` CAN logging, and `live_dashboard.py` logic analyzer UI | Always run unplugged from AC mains when connected to the vehicle |
| **JBL CS1214** 12" subwoofer (`250 W RMS`, `4 Ω`) + ported enclosure | Trunk subwoofer driver | Enclosure wood will be rebuilt into a **28 L (`1.0 ft³`) sealed box** fitted in the rear wheel-arch cavity ([Speakers and sub](speakers-and-sub.md)) |

## Probing and prototype kit (ordered 2026-11-16, on hand)

| Item | Qty | Paid (DKK) | Role & verification status |
|---|---|---|---|
| Classic ESP32 Type-C CH340C 30-pin dev board (ZAVE) | 1 | 47.06 | Probing firmware; prototype ESP32 #2 on the Faceplate board (30-pin DOIT layout, 22.86 mm row spacing). Verified `2026-11-24 [M]`: `ESP32-D0WD-V3` rev v3.0, dual-core 240 MHz, Wi-Fi + Classic BT, 4 MB flash, CH340C; MAC `40:22:d8:ff:43:50` ([ESP32](esp32.md#identified-on-the-desk-2026-11-24)) |
| `SN65HVD230` CAN transceiver module (`3.3 V`) | 2 | 53.54 | Soldered pins-up for Dupont leads. Labelled **`"CAR"`** (`R2` 120 Ω terminator desoldered `2026-11-25`, `CTX` tied to `3V3` for listen-only car probing) and **`"BENCH"`** (retains `R2` 120 Ω for desk-bus tests) |
| `TXS0108E` 8-channel bidirectional level shifter | 2 | 32.46 | Not needed for the faceplate after all (the bench ran without shifters, `2026-11-30`); **never** used to tap a live link ([Level shifters](level-shifters.md#not-for-tapping-a-live-link)) |
| Dupont jumper wire assortment (40-pin) | 1 | 26.88 | Used for the `J1` tap leads (`39/39` checks passed) and the 4-wire `♀ ↔ ♀` resistor-divider probing harness (`9/9` checks passed) |
| Multimeter test leads (`10 A`) | 1 | 15.98 | Vehicle and bench probing (`V/Ω` jack for voltage/resistance) |
| `ELM327` mini V2.1 OBD-II adapter | 1 | 27.05 | Baseline fault code read/clear before and after vehicle sessions (`0 stored DTCs` on `2026-11-25 [M]`) |
| **Total** | | **≈ 203 DKK** | |

## Planned purchases for upcoming phases

| Item | Target phase | Priority | Notes |
|---|---|---|---|
| **Pinecil** soldering iron (**owned**, `2026-12-01`) + good flux (to buy) | Board assembly ([Hand assembly](baseboard-pcb.md#hand-assembly-2026-12-01)) | Owned | Needs a USB-C PD supply of at least `65 W`; use a chisel or knife tip for ground pads |
| Hot-air rework station (858D class, small nozzle; not a paint-stripping heat gun), solder paste, solder wick, fine tweezers, `0.5 mm` solder, isopropyl alcohol | Board assembly | High, before the first PCB order arrives | About `$70–120` in total `[U]`; makes bottom-pad chips (`LM5122`) easy and lets burnt chips be replaced |
| SMD practice kit (`0805` parts and a TSSOP chip) | Before the first board | Medium | About `$5–10` `[U]`; a spare bare PCB from the first order works too |
| Full-size breadboard + bench jumper leads | [Bench faceplate and Bluetooth prototype](../steps/03-bench-emulation.md) | Medium | Logic circuits only (`3.3 V / 5 V`); keep `12 V` off the breadboard |
| Current-limited bench power supply (or `12 V` adapter + current-limited buck module) | [Bench faceplate and Bluetooth prototype](../steps/03-bench-emulation.md) | Medium | Supplies `12 V` (current-limited to `1 A`, `≤ 16 V`) to `J1-5` for the faceplate LED backlights on the desk |
| **Ford 40-pin Quadlock male/female adapter harness (pigtail / T-cable)** or **2.8 mm MPQ terminal clips** | Phase 3 ([MM-CAN passive baseline](../steps/01d-can-listen.md) & [MM-CAN traffic capture](../steps/01e-y-harness-capture.md)) | **High** | Provides a solid, non-destructive `~60 Ω` tap on `Quadlock A9/A10` (`2.8 mm` terminals) and serves as the plug-in vehicle harness for the replacement unit |
| **Custom 2-Board Universal PCBA Stack** (bare PCBs from **JLCPCB**, every board **hand-assembled at home**; JLCPCB SMD assembly optional per board; see [Hand assembly](baseboard-pcb.md#hand-assembly-2026-12-01)):<br>• **Main board (Audio / Classic BT / Mic / DSP / 8-Ch Amp Core):** `ESP32-WROVER-E`, `1..4×` stereo digital-input `I²S` Class-D DSP amplifier ICs (`TI TAS5830`; `8 ch`, design target up to `50 W` per channel as music peaks), a Fischer `100 × 66 × 40 mm` heatsink and a Noctua `NF-A6x15 PWM` fan, `1× TI PCM5122/5142` Smart Sub DAC + through-hole Sub RCA jacks, two-phase `LM5122` `12 V → 24–28 V` boost, `LM2576HV-ADJ` `5 V` buck, `LM74700-Q1` ideal diode, `LM5069-1` inrush limiter, `SMBJ33CA`, `SMBJ33A` or `SM8S33AHM3` TVS diodes<br>• **Faceplate board (Faceplate `J1` / Car Extremities / Wi-Fi+BLE Config Host / Extension Bus):** `ESP32-WROOM-32E`, no level shifters, `TPS1H100-Q1` backlight switch, `TPS1H000-Q1` `B2` switch, `TCAN1043H-Q1` firmware-toggleable CAN transceiver, `ESD2CAN24-Q1`, through-hole headers and terminals | Phase 4 ([Final 2-board PCBA and enclosure polish](../steps/06-final-pcb-polish.md)) | Final stage (after Phase 2 bench verification, cavity measurements, and Phase 3 CAN capture) | Replaces separate external DSP daughterboards and external 4/8-channel door amplifiers (the prototype parts lists total about `$145–155` for all three boards, an early estimate said `$61`; see [Prototype PCBs](prototype-pcbs.md#where-to-buy)) |
| **Prototype PCB parts** for Main board 2, Main board 1 and the Faceplate board (`LM5069-1`, 2 × `LM5122`, `TAS5830` × 4, `PCM5122`, `TCAN1043H-Q1`, `TPS1H000-Q1`, `TPS1H100-Q1`, Fischer 100 × 66 × 40 mm heatsink, Noctua `NF-A6x15 PWM`, Molex Micro-Fit and Mini-Fit connectors and mating cables) | [In-car prototype integration](../steps/04-in-car-integration.md) | High | Full part lists and rough costs on the [Power board](power-board.md), [Amplifier board](amplifier-board.md) and [Faceplate board](faceplate-board.md) pages: about `70`, `60–70` and `12–15 USD` in parts `[U]`, or about `40–50 USD` for Main board 1 with the heatsink, fan and other mechanical parts from AliExpress ([Where to buy](prototype-pcbs.md#where-to-buy)). `LM5069` and `TAS5830` from DigiKey or Mouser, `TCAN1043HDRQ1` from the TI store |
| `ESP32-DevKitC-VE` (`WROVER-E`, 8 MB PSRAM) | Optional, only if the prototype firmware runs short of RAM | Low | The prototype is expected to run on the WROOM micro-USB board; this board drops into the same 38-pin socket; check its row spacing is `25.40 mm` before soldering anything |
| External mono subwoofer amplifier (`≥ 250 W RMS` into `4 Ω`, fed from Main board's Sub RCA output) + dedicated battery fuse kit | [Audio, DSP and amplifiers](../steps/05-audio-dsp.md) | Later | Drives the sealed 12" `JBL CS1214` subwoofer in the boot |
| Speaker wire for dedicated active front/rear door tweeter runs + series tweeter protection capacitors | [Audio, DSP and amplifiers](../steps/05-audio-dsp.md) | Later | Enables full 8-channel active bi-amping (`4× woofers + 4× tweeters`) from Main board |
| Hands-free microphone (`INMP441` digital `I²S` omnidirectional MEMS mic `[S, secondary]` or `MAX9814` analog preamp with directional electret capsule) + shielded cable | [In-car prototype integration](../steps/04-in-car-integration.md) | Later | Connects to Main board's microphone front-end (`I2S1`) unless the factory roof microphone is reused |
| `CH340G` / `CP2102` `3.3 V` USB-UART adapter | Phase 4 PCBA flashing | Later | Connects to the 6-pin flashing header on Main board and Faceplate board |

## Components evaluated and excluded

- **Standalone 24 MHz 8-ch USB logic analyzer:** Unnecessary; our ESP32 16-channel DMA logic sampler (`probe/sampler` + `live_dashboard.py`) captured all 187 in-car `J1` waveforms at up to `1 MHz` and decoded every faceplate protocol (`2026-11-28 [M]`).
- **Aftermarket colour TFT display replacement:** Rejected in favor of driving the original Ford 6000 CD red segmented LCD (`VP7S7F-ASY105A-AB`, `0x70` I²C) to preserve a 100% factory dashboard appearance.
- **External `ADAU1452` / `ADAU1701` DSP daughterboards:** Superseded by Main board's integrated `TI TAS5830` digital-input Class-D DSP amplifiers + `TI PCM5122` Subwoofer DAC.
- **`MCP2515` SPI CAN controller / HS-CAN tap:** Only a single 125 kbps MM-CAN transceiver (`A9/A10`) is needed.
- **`ESP32-S3` / `ESP32-C3` / `Pico W` as primary audio MCU:** Lack Classic Bluetooth (`A2DP` + `HFP` SCO) support.
- **`LM2678` as a 60 V input buck:** Rated to only `40 V` operating (`45 V` abs max) in the TI datasheet `[S]`; replaced by a `60 V`-rated buck (now the `LM2576HV-ADJ`).
