# Glossary

[Index](../INDEX.md)

| Term | Meaning here |
|---|---|
| A2DP | Bluetooth profile for streaming stereo music (phone → ESP32) |
| AVRCP | Bluetooth profile for play/pause/skip and track metadata (title, artist) |
| ADAU1701 / 1452 / 1466 / 1467 | Analog Devices SigmaDSP chips. 1701: 4 DAC outputs, 2 ADC inputs, 28/56-bit. 1452/1466/1467: more powerful, need an external codec for analogue I/O. Programmed with SigmaStudio |
| AD1938 / CS42448 | Codec chips on DSP daughterboards: AD1938 = 4 in 8 out, CS42448 = 6 in 8 out |
| ASRC | Asynchronous sample-rate converter; lets two devices with separate clocks share audio (ADAU1452 has them) |
| ACM | Audio control module: Ford's name for the radio as a CAN node (UDS 0x727) |
| Faceplate board | The new board behind the stock faceplate: `ESP32 #2`, the `J1` faceplate interface, SWC, CAN and the extension bus (called Board 2 before `2026-12-01`) ([Baseboard and final PCB](../hardware/baseboard-pcb.md)) |
| Main board | The new audio, amplifier and power board (called Board 1 before `2026-12-01`). On the prototype it is split into **Main board 1** (amplifier) and **Main board 2** (power). Not to be confused with the **stock main board**, the Visteon board being replaced ([Baseboard and final PCB](../hardware/baseboard-pcb.md#prototype-three-boards-2026-12-01)) |
| Baseboard (`Main board + Faceplate board`) | The custom 2-Board Universal Radio-Modernisation PCBA stack mounted inside the gutted radio cavity behind the stock faceplate ([Baseboard and final PCB](../hardware/baseboard-pcb.md)) |
| BCM | Body Control Module (the facelift Mondeo's GEM equivalent); `HS↔MS` CAN gateway, houses the 15 A radio supply fuse `F21`, and sleeps at `~6 mA` `[S, community]` |
| Button PCB (Faceplate) | The stock Ford 6000 CD front PCB (`IS3911AB02989`) carrying the 25 pushbuttons, rotary volume encoder, `IC1` (`MC68HRC908JL3E`) MCU, and removable 6-pin red segmented LCD (`VP7S7F-ASY105A-AB`); the only electronic assembly of the stock radio kept in the final build |
| CDDJ | CD changer as an MM-CAN node (0x770) |
| CAN-H / CAN-L | The two CAN wires (A9 / A10 on the Quadlock = MM-CAN, unverified on this car) |
| CH340 / CH340C / CP2102 | USB-to-serial chips on dev boards, used only for flashing and the serial monitor |
| Convers+ | The colour screen in the Titanium cluster; shows audio source and text sent by the radio over CAN |
| DTC | Diagnostic trouble code (fault code) |
| EN / BOOT (IO0) | ESP32 reset pin / boot-mode pin. GPIO0 low during reset = flash mode |
| ESP-IDF | Espressif's official C SDK (FreeRTOS-based); the firmware framework for this project |
| FAKRA | Automotive RF connector used for the aerial. FL Mondeo: black (main antenna, no phantom power) and white (second antenna, phantom-powered amp) [S, community] |
| G2D114 | Ford ground point "IP bracket radio ground" for the radio and BT module [S, community] |
| Flow control (ISO-TP) | Multi-frame CAN messages (first frame, consecutive frames) where the receiver replies with a flow-control frame. Used for radio text on a Fiesta Mk5; on Mondeo/S-Max text IDs the reply comes on ID + 8 [S] |
| GEM | Generic Electronic Module (body controller), one of the CAN gateways; holds an MS-CAN terminator per the 2007.5 workshop manual |
| HFP | Bluetooth hands-free profile (calls), uses SCO audio |
| HS-CAN | High-speed CAN, 500 kbps, engine/ABS. **Never touched** |
| I2S | Serial **audio** bus (clock, word select, data) from ESP32 to DAC/DSP |
| I2C | Low-speed **control** bus (e.g. configuring a DSP), not audio |
| Ignition sense | Detecting key-on: on this car via MM-CAN 0x285 (A16 is not populated) or a C21 pin 17 wire tap |
| IPC | Instrument panel cluster (the Convers+ cluster); MS↔MM gateway; holds the MM-CAN terminators per the mk4-wiki; controls the radio's on/off over 0x285 |
| Kill-switch jumper | Removable jumper on the transceiver's TXD (or enable); pulling it makes the ESP32 listen-only in hardware |
| KL15 / KL58 | German terminal names: KL15 = ignition-switched 12 V, KL58 = illumination/dimmer |
| Listen-only | CAN controller mode that never sends anything (no ACK, no error frames) |
| MS-CAN | Medium-speed CAN, 125 kbps, comfort modules (OBD 3/11). Not the radio's bus |
| MM-CAN | Multimedia CAN, 125 kbps: radio (ACM), CD changer, BT module, DAB; the cluster is the gateway; tapped at Quadlock A9/A10. **The radio lives here** |
| NM ring | OSEK-style network-management frames at 0x500 + node ID (radio 0x50C) [S, from an S-Max capture] |
| PSRAM | External RAM on WROVER modules (uses GPIO16/17). The product board uses a `WROVER-E` with 8 MB PSRAM for ESP32 #1 (decided 2026-12-01); the prototype most likely runs without PSRAM on the WROOM dev board |
| Quadlock | The 40-pin radio connector, blocks A (16), B (12), C (12) |
| Resistive vs CAN plug | Resistive: analogue ignition/dimmer wires on the plug. CAN: those come from the bus. On the Mondeo Mk4 the SWC stay a B6/B8 resistor ladder either way |
| Sampler (`probe/sampler`) | An ESP32 running the `ok-home/logic_analyzer` ESP-IDF component in 16-channel DMA mode (`chn=16`, up to 40 MHz, 40,000 samples / 80 KB per `.bin`) paired with `live_dashboard.py` to capture and decode the faceplate `J1` signals |
| SLCAN | Lawicel serial CAN text protocol used by `probe/sniffer` at `460800` baud |
| SRM | Sound & Connect / factory Bluetooth module, an MM-CAN node (`0x772`) mounted above the glovebox |
| SUMP | Open Logic Sniffer serial protocol supported by PulseView |
| SW A+ | `Quadlock B2`: switched `+12 V` output from the radio while powered on (`≤ 400 mA`), powering the rear window antenna amplifier |
| SBC | Standard Bluetooth `A2DP` audio codec (`16-bit`) |
| SCO | Synchronous Connection-Oriented Bluetooth voice link used by `HFP` calls (`~7.5 ms` timing window `[S]`) |
| SN65HVD230 | `3.3 V` ISO 11898-2 CAN transceiver IC (the probing modules) |
| SRS | Supplemental Restraint System (airbags); identified by yellow connectors and never touched or probed |
| SWC | Steering-Wheel Controls (`Quadlock B6/B8` analogue resistor ladder on the Mondeo Mk4) |
| TAS5825M | Texas Instruments stereo Class-D amplifier in a 5 × 5 mm VQFN, the part first planned for Main board and replaced by the `TAS5830`: `2 × 30 W` into `8 Ω` at `24 V`, about `31 W` per channel into `4 Ω` at `19 V` on TI's curves; its `53 W / 65 W` headline is for mono bridged (PBTL) mode only `[S]` |
| TAS5830 | Texas Instruments digital-input (`I²S`) closed-loop Class-D stereo power amplifier IC chosen for Main board (`2026-11-30`): 32-pin pad-up HTSSOP, `2 × 65 W` into `4 Ω` at `26 V`, `1 %` THD+N, `PVDD` up to `30 V`, `15` biquads per channel, `0.015 %` THD+N at `1 W`, Class-H output for a tracking supply (not used in this design, which keeps a fixed rail), I²C address set by the `ADR` resistor (`0x60..0x65`) `[S]`; four of them drive the eight door speakers |
| TAS5828M | Texas Instruments stereo Class-D amplifier in the same 32-pin pad-up HTSSOP (`2 × 50 W` into `4 Ω` at `23 V`, `1 %` THD+N, `12` biquads per channel `[S]`); evaluated and not chosen because `50 W` is already its clipping point |
| TCAN1043H-Q1 | Automotive CAN transceiver on the Faceplate board (`60 V` supply rating); its `INH` output wakes the system on CAN activity, and an open `TXD` jumper keeps it listen-only ([Faceplate board](../hardware/faceplate-board.md)) |
| TDM | Time-Division Multiplexed multi-channel digital audio (not supported on the classic ESP32 in ESP-IDF `[S]`) |
| TVS | Transient Voltage Suppressor diode (`SMBJ33CA` at the input, `SMBJ33A` or `SM8S33AHM3` before and after the inrush limiter) clamping load-dump and inductive spikes on the 12 V input |
| TWAI | Espressif's Two-Wire Automotive Interface (CAN 2.0A/B controller) |
| TXS0108E | 8-channel auto-direction level shifter; suitable when the ESP32 is the master driving 5 V lines, but **never** used to passively tap a live link |
| VFD | Vacuum Fluorescent Display |
| WROOM-32E / WROVER-E | Classic ESP32 surface-mount modules (`WROVER-E` adds external PSRAM on `GPIO 16/17` and measures `18.0 × 31.4 mm` vs `18.0 × 25.5 mm` for `WROOM-32E` `[S]`) |
| Quadlock pigtail / T-cable | Male-to-female 40-pin Quadlock adapter harness providing a clean, reversible interface between the vehicle wiring loom and the replacement radio |
