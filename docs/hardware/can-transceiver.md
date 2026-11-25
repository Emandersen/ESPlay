# CAN transceiver (SN65HVD230)

[Index](../INDEX.md) · See also: [CAN bus](../car/can-bus.md) · [Sniffer spec](../firmware/can-sniffer-spec.md) · [Pin plan](../firmware/pin-plan.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [Baseboard](baseboard-pcb.md)

> **Safety:** listen-only on the car until emulation stage C; never HS-CAN; no extra terminator on the car bus. Full rules: [Safety](../safety.md#can-bus).

## Why this chip

3.3 V transceiver, so it connects directly to ESP32 pins with no level shifting [S] (VIH 2.0 V, below). Two modules bought (one for the sniffer, one spare or for the fake-cluster bench node).

## Module pins (names vary, read the printing)

| Module pin | Typical labels | Connect to |
|---|---|---|
| 3V3 | VCC, 3.3V | ESP32 3V3 (3.0-3.6 V [S]). **Not 5 V** |
| GND | GND | ESP32 GND (which is tied to car ground) |
| TX | D, TXD, CTX | ESP32 TWAI TX (GPIO27). **Probing: tie to 3V3**, GPIO27 left unwired (done on the probe 2026-11-24 with a Dupont Y-lead from ESP32 3V3 to module 3V3 + CTX) |
| RX | R, RXD, CRX | ESP32 TWAI RX (see [Pin plan](../firmware/pin-plan.md); wired to GPIO33 on the desk boards, [ESP32](esp32.md#identified-on-the-desk-2026-11-24)) |
| Rs (if broken out) | RS, S | Left as the module has it; not used as a listen-only layer (owner, 2026-11-25) |
| CANH | H | Quadlock A9 (MM-CAN H) |
| CANL | L | Quadlock A10 (MM-CAN L) |

## SN65HVD230 electrical data (TI SLOS346O) [S] [datasheet](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf)

| Item | Value |
|---|---|
| VCC | 3.0-3.6 V (abs max 6 V) |
| D (TXD) / R (RXD) logic | VIH ≥ 2.0 V, VIL ≤ 0.8 V; inputs abs max VCC + 0.5 V → 3.3 V ESP32 GPIO direct, no shifter |
| D input default | internal ~100 kΩ pull-up to VCC (equivalent-input schematic) → open D = recessive, but weakly |
| R output current | ±8 mA recommended (abs ±11 mA) |
| Supply current | 10 mA typ / 17 mA max (recessive or dominant, no load); standby 370 µA typ / 600 µA max |
| Bus pins CANH/CANL abs max | −4 V to +16 V (transient ±25 V through 100 Ω) |
| Bus common mode (operating) | −2 V to +7 V |
| Driver short-circuit current | ±250 mA max |
| ESD | ±16 kV HBM on CANH/CANL/GND; ±4 kV other pins |
| Unpowered | bus pins high-impedance: an unpowered node does not disturb the bus |
| Rate | up to 1 Mbps (MM-CAN is 125 kbps) |

### Rs pin (pin 8) modes

[S, TI SLOS346O]
- Rs strongly to GND → high-speed mode (normal transmit).
- 10-100 kΩ Rs to GND → slope control (~15 V/µs at 10 kΩ, ~2 V/µs at 100 kΩ). (The Waveshare board ties Rs via 10 kΩ to GND [S]; clones assumed similar [U].)
- Rs ≥ 0.75 × VCC (tie to 3V3) → **standby, "listen only": driver switched off, receiver remains active**. Wake time 0.55 µs typ / 1.5 µs max.

This would make a **third hardware listen-only layer** possible on modules that expose Rs. **Not used** (owner, 2026-11-25): Rs is left as the module has it during probing. Whether the receiver in standby meets full timing at 125 kbps is not stated in the datasheet [U]. Verify on the desk bus (step 0) that frames are received with Rs = 3V3 before relying on it.

Module defaults (Rs strapping, whether Rs is broken out, terminator value) are not documented for the AliExpress modules [U]. Measure Rs-to-GND resistance unpowered, and read the board.

## Termination resistor: check before use

Many cheap SN65HVD230 boards have a **120 Ω resistor fitted between CANH and CANL** (often marked 121 / R2, sometimes with a solder jumper). The radio's MM-CAN is already terminated (in the cluster per the Mk4 wiki; GEM + cluster per the workshop manual, [K10](../open-questions.md#conflicts-between-sources)), and the radio has none [S]. Adding 120 Ω drops the bus to about 40 Ω, which weakens signalling for every module [I].

- Measure CANH to CANL on the module, unpowered. About 120 Ω means a terminator is fitted ([Q25](../open-questions.md#questions)).
- Remove it (desolder, or cut the jumper) on the module used in the car. Keep one module with the terminator for the two-node bench bus in [step 3](../steps/03-bench-emulation.md), where you need termination at both ends (or add resistors on the breadboard).
- Record which module is which (mark one "CAR, no term").

## Mounting (as built)

Headers **soldered pins-up** for female Dupont leads (2026-11-24, [F15](../decisions.md#made)). Fine for probing and breadboard work. The final PCB puts the transceiver chip directly on the board, so these modules are throwaway.

## Listen-only guarantee (two layers)

1. Firmware: TWAI mode `TWAI_MODE_LISTEN_ONLY` ([Sniffer spec](../firmware/can-sniffer-spec.md)).
2. Hardware: TX/D pin **tied to 3V3** (recessive), not wired to the ESP32. Leaving it open also reads recessive thanks to the internal ~100 kΩ pull-up [S], but TI calls that bias weak and recommends a 1k-10k pull-up or a firm tie [S, TI SLOS346O], and a long Dupont lead can pick up noise [I]; a direct tie also means a GPIO can't overpower it. From emulation stage C on, this becomes a **removable jumper** (the kill switch) ([Convers+ emulation](../emulation/convers-plus-emulation.md#rules)).
3. (Not used, owner 2026-11-25) Rs tied to 3V3 = standby / listen-only with the driver off [S] (see [Rs pin modes](#rs-pin-pin-8-modes)).

Why the hardware layer matters: the classic ESP32 has an erratum where listen-only mode can still send dominant error-frame bits. ESP-IDF's `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM` (default on) works around it in software [S, ESP-IDF v5.5.2 `driver/twai/Kconfig.twai`]; the TX tie blocks it in hardware. Another erratum (3.13.5) has a "dummy frame" workaround that **transmits: never use it on the car** ([Safety](../safety.md#can-bus)).

## Final PCB notes

Same TWAI TX/RX GPIOs as the prototype ([Pin plan](../firmware/pin-plan.md)), so firmware doesn't change. Kill-switch jumper on TXD, **no** 120 Ω (DNP footprint for bench use), CAN ESD diode, optional common-mode choke.

Transceiver candidates (all ISO 11898-2) [S]:

| Part | Supplies | Logic | Bus fault | Listen-only pin state | Notes |
|---|---|---|---|---|---|
| SN65HVD230 | VCC 3.0-3.6 V | 3.3 V direct | −4/+16 V | Rs ≥ 0.75 VCC = standby (driver off, RX on) | Current module; weakest bus protection |
| TCAN1043-Q1 (TI) | VSUP 4.5-45 V (H: 60 V), VCC 4.5-5.5 V, VIO 2.8-5.5 V | VIO = 3.3 V | ±58 V (H: ±70 V) | **Silent mode: EN = L, nSTB = H** (driver off, receiver fully on) | INH output + WAKE pin: can switch the 5 V buck on at bus wake-up (power option (b)); TXD dominant time-out; AEC-Q100 [datasheet](https://www.ti.com/lit/ds/symlink/tcan1043-q1.pdf) |
| TJA1043 (NXP) | VBAT 4.5-40 V (abs 58 V), VCC 4.5-5.5 V, VIO 2.8-5.5 V | VIO = 3.3 V | ±58 V | **Listen-only: STB_N = H, EN = L** | INH + WAKE like TCAN1043 [datasheet](https://www.nxp.com/docs/en/data-sheet/TJA1043.pdf) |
| ISO1050 (TI, isolated) | VCC1 3-5.5 V, VCC2 4.75-5.25 V (isolated 5 V needed) | 3.3/5 V | −27/+40 V | none (TXD high/jumper) | 2.5/5 kVrms [datasheet](https://www.ti.com/lit/ds/symlink/iso1050.pdf) |
| ADM3053 (ADI, isolated) | VCC 5 V, VIO 3.3/5 V; isoPower integrated | 3.3/5 V | [U: not read] | none | 2.5 kVrms [product page](https://www.analog.com/en/products/adm3053.html) |

Notes: TCAN1043 and TJA1043 need a 5 V VCC rail in addition to 3.3 V VIO [S]. With EN tied low through a jumper, the silent mode is a hardware listen-only guarantee that does not depend on the TXD line [I].

ESD diode: TI ESD2CAN24-Q1 (24 V working voltage, IEC 61000-4-2 ±30 kV contact, ISO 10605 ±27 kV, 3 pF) [S] [datasheet](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf). Common-mode choke part: not researched [U].
