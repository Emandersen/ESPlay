# Baseboard and final PCB

[Index](../INDEX.md) · Designed **last**, in [step 6](../steps/06-final-pcb-polish.md), after the faceplate and CAN unknowns close · See also: [Power](power.md) · [CAN transceiver](can-transceiver.md) · [Level shifters](level-shifters.md) · [ESP32](esp32.md) · [Pin plan](../firmware/pin-plan.md) · [Audio and DSP](audio-dsp.md) · [Quadlock pinout](../car/quadlock-pinout.md)

Staging (breadboard → perfboard → final PCB) is in the [Overview](../overview.md#build-staging) ([F8](../decisions.md#made)).

## Where it lives

**Owner decision (2026-11-24, [Q30](../open-questions.md#questions), [F18](../decisions.md#made)):** everything is removed from the stock radio **except the button PCB** (the faceplate), and the DIY PCB is mounted **inside the radio cavity**, behind the stock faceplate.

What is known about the cavity: the 6000CD "flush fit" opening is **172 × 98 mm**, and 6000CD fascia kits come with a **103 mm** cage (double-DIN needs 113 mm) [S, snippet only, [incartec 50-876](https://www.incartec.co.uk/product/Ford-6000CD-Double-DIN-car-radio-fascia-adapter-cage-kit-OVAL-SHAPE-BLACK-50-876); page not fetched]. Cages vary by unit (the NX uses order no. 1677922) [S, W [kombinationsmatrix](https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix)]. Ford radios use **4 release keys**, the same for all Ford units [S, W [Entriegelungsschlüssel](https://mk4-wiki.denkdose.de/artikel/audio_navigation/entriegelungsschluessel)]. 

**Mondeo Mk4 facelift (2011+) cavity dimensions** [S, forum measurement]:
- **Standard 2-DIN faceplate:** 180 mm width × 100 mm height (ISO spec)
- **Mondeo cavity:** Top width ~245 mm, bottom width ~235 mm (trapezoidal; narrows toward rear) 
- **Typical mounting depth:** ~105 mm (behind faceplate)
- **6000CD radio form:** 2-DIN, square corners, retention keys near top/bottom

**Unknown, measure in steps 1A/2:** exact cavity depth; mounting bracket positions and cage structure; harness slack; rear-panel connector clearances (one 40-pin Quadlock plus a black and a white FAKRA expected, no PSS socket on a 6000CD [S/I]).

## Final PCB contents ([F9](../decisions.md#made))

| Block | Content |
|---|---|
| Input | Quadlock-side connector (or plug-in adapter lead, e.g. from an ACV T-Kabel, [Quadlock pinout](../car/quadlock-pinout.md#connector-and-parts)), 2 A fuse [I], LM74700-Q1 + N-FET reverse protection [S], **SMBJ33A or SM8S33A TVS** [S], bulk cap, LC filter ([Power](power.md#component-rules)) |
| Power | **TPS54360 (60 V) buck to 5 V** [S]; separate filtered rail for audio/DSP; spare rail for the faceplate; amp-remote switch |
| Stock-like outputs | **A13 tied to ground** like the stock radio (BCM anti-theft line) [S/I]; **B2 SW A+: switched 12 V while "on", current-limited well under 400 mA** for the antenna amplifier [S/I] ([Quadlock pinout](../car/quadlock-pinout.md#block-a-16-pins-black)) |
| Sense | SWC ladder input on B6/B8 to ADC1 (needed: the Mk4 SWC is a ladder [S]); optional ignition input from the C21 pin 17 tap: divider **68k + 10k** (not 47k + 10k) + Schottky clamp to 3V3 + 100 nF, to ADC1 (GPIO34) [I]/[S]. No illumination wire (dimming from MM-CAN 0x287/0x289) |
| CAN | SN65HVD230 or **TCAN1043-Q1/TJA1043 (silent-mode jumper on EN = hardware listen-only; INH can switch the buck for wake)**, or isolated ISO1050/ADM3053; ESD2CAN24-Q1; **kill-switch jumper on TXD**; 120 Ω DNP [S] ([CAN transceiver](can-transceiver.md#final-pcb-notes)). Connects to A9/A10 = MM-CAN |
| MCU | Socket for an ESP32 dev board, **or** WROOM-32E/WROVER-E module on a breakout. GPIO16/17 left free. **WROVER-E is 18.0 × 31.4 mm vs WROOM-32E 18.0 × 25.5 mm: lay out for the larger outline and antenna keep-out** [S]. Antenna end overhanging the board edge, no copper under it |
| Flashing | 6-pin header (3V3, GND, TX, RX, EN, IO0) + EN and BOOT buttons; **3.3 V logic adapter only** [S] |
| Faceplate | Connector matching the stock faceplate (type/pitch from [step 2](../steps/02-bench-faceplate.md)); level shifting per the [Level shifters](level-shifters.md#button-pcb-which-shifter-decide-after-step-2) table (LVC245A / AHCT125 / BSS138 / none; probably none, the link is probably 3.3 V [I]); LED/backlight PWM for dimming from CAN |
| Audio | Connectors for a finished DSP board stacked on top ([F11](../decisions.md#made)): I2S (no MCLK from the ESP32), I2C, power, ground |
| Mic | Input for an I2S mic or analog mic preamp |
| Optional | UART header to a second ESP32 (D7); RTC; status LED |
| Layout | Star ground, audio ground separate, short CAN stubs, mounting to suit the radio cavity ([Q30](../open-questions.md#questions)) |

## Why not design it now

The faceplate connector, its voltage, the display driver location and the cavity dimensions are all unknown. Designing first means redesigning. Keep the same GPIO assignment from the prototype ([Pin plan](../firmware/pin-plan.md)) so firmware carries over.
