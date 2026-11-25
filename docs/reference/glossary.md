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
| Baseboard | The custom carrier PCB (power, protection, CAN, level shifting, faceplate connector, ESP32 socket), mounted inside the radio cavity |
| BCM | Body control module (the FL Mondeo's GEM equivalent); HS↔MS gateway, holds the radio fuse F21; sleeps at ~6 mA [S, community] |
| Bottom baseplate | The original radio's bottom plate. Earlier plan: the mounting base; superseded 2026-11-24 (only the button PCB is kept, the PCB mounts in the radio cavity, F18) |
| Button PCB | The stock faceplate board with the buttons (and display); the only part of the stock radio that is kept |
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
| GEM | Generic Electronic Module (body controller), one of the gateways; MS-CAN terminator per the workshop manual (K10) |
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
| PSRAM | External RAM on WROVER modules (uses GPIO16/17). Not needed to start |
| Quadlock | The 40-pin radio connector, blocks A (16), B (12), C (12) |
| Resistive vs CAN plug | Resistive: analogue ignition/dimmer wires on the plug. CAN: those come from the bus. On the Mondeo Mk4 the SWC stay a B6/B8 resistor ladder either way |
| Sampler (ESP32) | An owned ESP32 running the ok-home/logic_analyzer ESP-IDF component to record faceplate lines (16 ch, up to 40 MHz, about 50 000 samples) for PulseView; replaces a logic analyser (F16, Q29) |
| SLCAN | Lawicel serial CAN text protocol; the sniffer's output (460800 baud) |
| SRM | Sound & Connect / Bluetooth module, an MM-CAN node (0x772) above the glovebox |
| SUMP | Open Logic Sniffer serial protocol; PulseView talks to the ESP32 sampler with it |
| SW A+ | Quadlock B2: switched 12 V from the radio while it is on (≤ 400 mA), probably for the antenna amp |
| SBC | Bluetooth A2DP codec; 16-bit, lossy. The ESP32 classic receives SBC [U] |
| SCO | Bluetooth voice link for calls; no retransmission, tight timing (about 7.5 ms) [S] |
| SN65HVD230 | 3.3 V CAN transceiver chip (module used for probing and prototyping) |
| SRS | Supplemental restraint system (airbags); yellow connectors, never touched |
| SWC | Steering-wheel controls |
| TDM | Multi-channel audio on one data line (e.g. 8 channels). Not supported on the classic ESP32 in ESP-IDF [S] |
| TVS | Transient voltage suppressor diode, clamps spikes on the 12 V input |
| TWAI | Espressif's name for its CAN controller. Classic ESP32 has one, no CAN FD [S] |
| TXS0108E | 8-channel auto-direction level shifter; fine for SPI/UART/one-way when the ESP32 is the only driver, shaky for I2C; **not** for tapping a live link (pull-ups and edge accelerators drive the line) |
| VFD | Vacuum fluorescent display; needs filament and grid supplies, unlike an LCD |
| WROOM-32E / WROVER-E | Classic ESP32 modules; WROVER adds PSRAM. Same pad order (GPIO16/17 NC on WROVER) but WROVER-E is longer: 18.0 × 31.4 mm vs 18.0 × 25.5 mm [S] |
| Y-harness / T-cable | Plug-in lead between the car harness and the stock radio with a tap for CAN (and other) wires. **Not used** in this project (owner, 2026-11-25): the CAN tap is pins in the car-side Quadlock |
