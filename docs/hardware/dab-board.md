# DAB+ board

[Index](../INDEX.md) · [Prototype PCBs](prototype-pcbs.md) · [Amplifier board](amplifier-board.md) · [Pin plan](../firmware/pin-plan.md#dab-board-link-esp32-1-decided-2026-12-01-i)

DAB+ replaces the stock FM/AM tuner (decided 2026-12-01). The receiver gets its **own small shielded board** so its RF section stays away from the boost converter and the class-D amplifiers, and so the product board stays free of RF parts. Only the header on Main board 1 and the rules below are designed so far; the DAB+ board itself is a later task.

## What the receiver needs

- A tuner such as the Skyworks (Silicon Labs) **`Si4684-A10`** covers DAB/DAB+ in Band III (168–240 MHz) and FM, is controlled over SPI or I²C, sends digital audio over I²S, runs its RF core from about 1.8 V and loads its firmware at start-up `[S,` [Si4684 product summary](https://www.skyworksinc.com/-/media/SkyWorks/SL/documents/public/product-summaries/Si4684-A10_PS.pdf)`]`. LCSC carries it as `C1526088` `[S]`.
- Open designs (DigiRadio, PE5PVB, Elektor's DAB+ radio) pair the tuner with its own ESP32, its own 19.2 MHz crystal and an SPI flash for the firmware `[S, project write-ups]`.
- **The DAB+ board therefore carries its own small MCU.** Neither main ESP32 has the free pins for a full SPI, reset and interrupt interface, and keeping the crystal, the 1.8 V supply and the flash on the shielded board is better for interference anyway `[I]`.

## Header `J13` on Main board 1

A 2 × 5 shrouded box header (2.54 mm) for a ribbon cable of 150 mm or less. Every signal has a ground next to it in the ribbon.

| Pin | Signal | Main board 1 side |
|---|---|---|
| 1 | 5 V | `5V_DIG` through a 0.5 A PTC fuse; the DAB+ board makes its own 3.3 V and 1.8 V |
| 2 | ground | |
| 3 | I²S `BCLK` out | amplifier bus through 100 Ω |
| 4 | ground | |
| 5 | I²S `LRCK` out | amplifier bus through 100 Ω |
| 6 | ground | |
| 7 | DAB+ audio in | ESP32 #1 `GPIO 4` (`I2S0` data in) through 100 Ω, 100 kΩ pull-down |
| 8 | I²C SDA | shared bus through 100 Ω; the DAB+ MCU answers at **0x30** |
| 9 | I²C SCL | shared bus through 100 Ω |
| 10 | ground | |

**Audio path `[I]`:** ESP32 #1 is already the `I2S0` master for the amplifiers and the DAC. The ESP32's I²S peripheral receives on the same clocks while it transmits, so the DAB+ board works as an I²S slave on the existing `BCLK`/`LRCK` and returns its stereo audio on one pin. No switch chip is needed and the microphone on `I2S1` is untouched. DAB+ audio is normally 48 kHz `[U]`, so the bus runs at 48 kHz while DAB+ is playing.

**Control:** the DAB+ MCU sits on the shared I²C bus at 0x30, clear of the amplifiers (0x60–0x63) and the DAC (0x4C). `GPIO 16/17` stay free for the `WROVER-E` PSRAM.

## Antenna

- A **passive** antenna (glass-mount strip, or a splitter on the car's rear-window antenna) needs no power.
- An **active** antenna has a small amplifier powered through the coax, typically 12 V at a few tens of mA. In a car the active type is the safer choice because glass-mount antennas rely on the gain.
- The Faceplate board's `B2` switch (0.3 A limit) can power the car's antenna amplifier or an active antenna; alternatively the DAB+ board feeds the coax itself.

## Layout rules for the DAB+ board

1. Mount it at least 100 mm from Main board 2's boost converter (the strongest VHF source) and away from the amplifier heatsink and the rear speaker wiring, ideally in a front corner of the case.
2. Put a shield can over the whole RF section (tuner, crystal, front end), soldered to a continuous ground ring stitched with vias every 3 mm or less.
3. Put the antenna jack (SMA, or Fakra for a car antenna) at the board edge, with a straight 50 Ω trace of 20 mm or less to the tuner input and no vias. Route the coax out along the case wall, away from power and speaker cables.
4. Use a solid ground plane. The board grounds only through the header ground pins and one chassis screw next to the antenna jack, never through speaker or power wiring.
5. Bring the 5 V in through a ferrite bead and 10 µF, then use linear regulators only (3.3 V and 1.8 V) with RF-grade decoupling at every supply pin. No switching regulator on this board.
6. Fit 33–100 Ω series resistors at the drivers on both boards, keep the I²S and I²C lines away from the RF section, and keep the clock and crystal inside the shield.
7. On Main board 1, place `J13` at the board edge closest to the DAB+ board, route its traces over solid ground and keep them at least 20 mm from the amplifier output inductors and the speaker blocks.
8. If reception drops while the boost runs, fit the gate resistors (2.2–4.7 Ω) and snubbers on Main board 2. Test by switching `BOOST_EN` on and off.
