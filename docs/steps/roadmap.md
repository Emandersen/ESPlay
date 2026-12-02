# Roadmap and execution phases

[Index](../INDEX.md) · See also: [Status](../status.md) · [Safety](../safety.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md)

Each phase page lists its prerequisites, reference documentation, hands-on tasks, measurements to record, and exit criteria. Do not order custom PCBs or next-stage hardware until the current phase's exit criteria pass ([Overview](../overview.md#core-operating-principles)).

## Phase status overview

| Phase / Document | Prerequisites | Current status |
|---|---|---|
| [Desk prep, parts and tools](00-desk-prep.md) | — | **Complete** (both ESP32 boards identified; listen-only CAN sniffer passed 1-hour 2,038,216-frame soak test; `R2` removed from `"CAR"` transceiver; 16-ch DMA logic sampler built) |
| [Vehicle inspection and radio removal](01a-look-and-remove.md) | Desk prep | **Mostly complete (`2026-11-25 [M]`)** (Convers+ reference video recorded; Visteon 6000 CD `BS7T-18C815-AF` serial `V014474` identified; unlock code `6701` verified working; 0 stored DTCs; no external factory amp) |
| [Harness resistance checks](01b-resistance.md) | Radio removed | **Partial (`2026-11-25 [M]`)** (`A11/A12` ground continuity confirmed on `BK/BU` wires; `A9↔A10` `~60 Ω` check and `A1–A8` speaker ohms pending Phase 3) |
| [Harness voltage checks](01c-voltage.md) | Resistance checks | **Partial (`2026-11-25 [M]`)** (`A15` permanent `+12 V` confirmed on plain grey wire; remaining pin checks pending Phase 3) |
| [MM-CAN passive baseline (radio unplugged)](01d-can-listen.md) | Sniffer verified | **Scheduled for Phase 3** (sniffer rig verified in-car on 2026-11-25, awaiting 2.8 mm terminal tap or Quadlock pigtail for solid `A9/A10` contact) |
| [MM-CAN traffic capture (radio fitted)](01e-y-harness-capture.md) | MM-CAN baseline | **Scheduled for Phase 3** (records all 17 stock radio scenarios before retiring the stock main board) |
| [Faceplate teardown and J1 protocol decode](02-bench-faceplate.md) | Radio removed intact | **Complete (`2026-11-28 [M]`; cavity dimensions settled `2026-12-01`)** — unpowered continuity/diode teardown (2026-11-26), in-car `J1` DC voltage measurements (2026-11-27), and **187 in-car logic analyzer captures & full protocol decode completed on 2026-11-28 `[M]`** ([Faceplate log](../logs/faceplate-log.md)) |
| [Bench faceplate and Bluetooth prototype](03-bench-emulation.md) | Faceplate `J1` decoded | **Active now (Phase 2)** — the faceplate is driven from an ESP32 on the bench and the LCD is fully mapped (2026-11-30 `[M]`); cavity measured and settled, and the three prototype PCBs designed to netlist level (2026-12-01, [Prototype PCBs](../hardware/prototype-pcbs.md)); next: PCB layout; still to do: knob push, the dual-ESP32 Bluetooth + Wi-Fi/BLE DSP UI split. Original scope: drive the detached faceplate from `ESP32 #2`, map the 14-segment character font, and test the dual-ESP32 Bluetooth + Wi-Fi/BLE DSP UI split |
| [In-car prototype integration](04-in-car-integration.md) | Bench prototype & CAN capture | Pending (Stages C–F Convers+ emulation, hands-free call road test, and overnight drain check) |
| [Audio, DSP and amplifiers](05-audio-dsp.md) | Prototype boards bring-up | Pending (8 active door speaker channels via `4× TI TAS5830` + sealed 12" `JBL CS1214` subwoofer via `TI PCM5122` Sub RCA DAC) |
| [Final 2-board PCBA and enclosure polish](06-final-pcb-polish.md) | Bench & CAN verification, prototype boards proven | Pending (bare PCB order from JLCPCB and hand assembly of the boards, cavity mounting, and final vehicle installation) |

## Revised execution order (2026-11-25)

During the first vehicle session on 2026-11-25, we identified the Visteon 6000 CD head unit (`BS7T-18C815-AF`), verified unlock code `6701`, and measured the primary power and ground pins, but 0.64 mm Dupont pins were too thin to make reliable contact inside the 2.8 mm `A9/A10` MM-CAN sockets on the car-side Quadlock plug. Because the faceplate interface (`J1`) is internal to the radio and requires no CAN connection once separated from the main board, the faceplate teardown and bench emulation were moved ahead of the CAN capture.

| Phase | Milestone | Requires car / CAN? | Documentation |
|---|---|---|---|
| **Phase 1 (Completed 2026-11-28)** | Unpowered faceplate & main-board teardown → soldered `J1` tap wires & 4-wire resistor-divider harness → in-car `J1` DC voltages & 187 logic analyzer captures → all 14 `J1` pins and both I²C protocols (`0x70` LCD + `0x80/0x81` `IC1` keys/dimmer) + rotary encoder decoded | Completed in car (passive listen-only) | [Faceplate teardown and J1 protocol decode](02-bench-faceplate.md), [Faceplate log](../logs/faceplate-log.md) |
| **Phase 2 (Active now)** | **Bench Faceplate Emulation & Dual-ESP32 Core Prototype:** Unplug the 14-wire `J1` ribbon from the stock main board (keeping the main board intact for Phase 3), power the faceplate on the desk (`J1-3` = `3.1–3.3 V`, `J1-5` = `12 V` LED supply), drive the stock red display (`0x70` I²C on `J1-11/12`), read all 25 buttons & control dimmer PWM (`0x80/0x81` I²C + `IRQ` on `J1-9/10/13`), read the rotary dial (`J1-6/7/8`), map the 14-segment character bitmaps (done 2026-11-30 `[M]`), and test the dual-ESP32 split (`ESP32 #2` faceplate + Wi-Fi/BLE config server ↔ `ESP32 #1` Bluetooth `A2DP/HFP`). Measure the radio cavity dimensions | No | [Bench faceplate and Bluetooth prototype](03-bench-emulation.md) |
| **Phase 3 (Next)** | **MM-CAN Capture & Convers+ Emulation:** Refit the 14-wire ribbon to the stock main board, connect a reliable `A9/A10` MM-CAN tap (pull the Block A insert via its red locking slide, use 2.8 mm terminal clips, or plug in a 40-pin Quadlock pigtail), verify `~60 Ω` across `A9/A10`, capture all 17 stock radio scenarios, and verify Convers+ emulation Stages B–F | **Yes** | [MM-CAN passive baseline](01d-can-listen.md), [MM-CAN traffic capture](01e-y-harness-capture.md), [Convers+ emulation](../emulation/convers-plus-emulation.md), [In-car prototype integration](04-in-car-integration.md) |
| **Phase 4 (Final)** | **Design & Install the 2-Board Universal PCBA Stack:** Lay out **Main board** (`ESP32 #1` + Mic + `1..4×` stereo digital Class-D DSP amplifier ICs for 8 channels (`TI TAS5830`) + `TI PCM5122` Sub RCA DAC + two-phase `24–28 V` boost + `LM2576HV-ADJ` `5 V` rail + `XT60` battery feed + own heatsink and fan) and **Faceplate board** (`ESP32 #2` faceplate/SWC/toggleable-CAN/Extension-Bus controller & Wi-Fi/BLE DSP host), order bare PCBs from JLCPCB, hand-assemble every board (power board first, see [Hand assembly](../hardware/baseboard-pcb.md#hand-assembly-2026-12-01)), and install inside the radio cavity alongside the sealed 12" JBL subwoofer | Yes | [Audio, DSP and amplifiers](05-audio-dsp.md), [Final 2-board PCBA and enclosure polish](06-final-pcb-polish.md) |

## Complete-before-gutting checklist

> **Important:** Every item below requires the stock radio main board to be functional. Do not gut or discard the stock main board until all items are checked off.

- [x] Convers+ cluster filmed across every available source ([Vehicle inspection and radio removal](01a-look-and-remove.md)) — **completed 2026-11-25** (`docs/hardware/photos/convers_reference.mp4`)
- [x] Preset `1+6` diagnostic screens and casing labels photographed ([Vehicle inspection and radio removal](01a-look-and-remove.md)) — **completed 2026-11-25** (10 photos in `docs/hardware/photos/`, `BS7T-18C815-AF`, serial `V014474`, unlock code `6701` verified)
- [ ] All four speaker channels verified with a balance and fader sweep ([Vehicle inspection and radio removal](01a-look-and-remove.md))
- [x] Baseline OBD fault codes read before unplugging the radio ([Vehicle inspection and radio removal](01a-look-and-remove.md)) — **completed 2026-11-25** (0 stored DTCs)
- [ ] Full MM-CAN traffic capture with the stock radio fitted across all 17 ordered scenarios, including the 1-hour mode, bus sleep run, and radio-unplugged comparison ([MM-CAN traffic capture](01e-y-harness-capture.md#capture-scenarios-ordered))
- [ ] Radio-on Quadlock voltage checks: `B2` (`SW A+`) on vs off, `A15` under load, and white FAKRA antenna phantom voltage ([MM-CAN traffic capture](01e-y-harness-capture.md#radio-on-quadlock-readings))
- [x] Powered faceplate `J1` voltage checks and signal captures across all 27 controls and the dimmer wheel sweep ([Faceplate teardown and J1 protocol decode](02-bench-faceplate.md)) — **completed in-car 2026-11-27/28 `[M]`** (187 logic analyzer captures; all 14 `J1` pins and protocols decoded)

## Dependency diagram

```mermaid
flowchart TD
  S0["Desk prep & tools"] --> S1A["Vehicle inspection & radio removal"]
  S1A --> S2["Phase 1: Faceplate teardown & J1 protocol decode (DONE)"]
  S2 --> S3["Phase 2: Bench faceplate & dual-ESP32 Bluetooth prototype (ACTIVE)"]
  S1A --> S1B["Phase 3: Harness resistance & voltage checks"]
  S1B --> S1D["Phase 3: MM-CAN passive baseline & 17-scenario radio capture"]
  S1D --> EMU["Phase 3: Convers+ CAN emulation (Stages B-F)"]
  S3 --> S4["In-car integration & call/drain tests (Phase 3 to 4)"]
  EMU --> S4
  S4 --> S5["Phase 4: 8+1 Digital Class-D DSP audio & final 2-Board PCBA"]
  S2 --> S5
```
