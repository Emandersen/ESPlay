# Cables, harnesses and dev-board pinouts

[Index](../../INDEX.md) · [Prototype PCBs](../prototype-pcbs.md) · [Power board notes](power-board-notes.md) · [Amplifier board notes](amplifier-board-notes.md) · [Faceplate board notes](faceplate-board-notes.md)

Every board-to-board cable and adapter harness pin by pin, the Molex numbering read from the drawings, the ground scheme, and the header pinouts of the two ESP32 dev boards.

## Board-to-board links and adapter harnesses


Checked on 2026-12-01 against the schematic plans of all three boards and again against the reviewed netlists. Every cable is wired pin n to pin n (straight through) unless noted. **Molex Micro-Fit 3.0 numbering confirmed from drawing SD-43045-005 (430450812_sd.pdf): circuits 1 and 2 are in the same column, one per row — odd circuits in one row, even in the other** [S]. So on the 2×4 headers the column pairs are (1,2), (3,4), (5,6), (7,8): every supply pin (1, 3) sits opposite a GND pin (2, 4) ✔. Mini-Fit Jr. assumed to follow the same convention [U].

#### L1 — Power: MB2 J2 ↔ MB1 J2 (Mini-Fit Jr. 2×2, 5566-04A headers, 5557-04R plugs, 5556 terminals)
| Pin | MB2 J2 | MB1 J2 | Wire |
|---|---|---|---|
| 1 | `VAMP` | `VAMP` | 18 AWG red |
| 2 | `VAMP` | `VAMP` | 18 AWG red |
| 3 | `PGND` | `PGND` | 18 AWG black |
| 4 | `PGND` | `PGND` | 18 AWG black |
Current 4.15 A continuous at 26 V (108 W), 2 pins each way = 18 A rating [S docs 9 A/pin]. Length ≤ 150 mm. Drop at 4.15 A over 2 × 150 mm of two parallel 18 AWG (≈ 21 mΩ/m each → 3.2 mΩ round trip): 13 mV [I]. ✔ consistent.

#### L2 — MB2 J3 ↔ MB1 J3 (Micro-Fit 3.0 2×4, 43045-0812 headers, 43025-0800 plugs)
| Pin | MB2 J3 (source) | MB1 J3 (use) | Dir (MB2 view) | ✔ |
|---|---|---|---|---|
| 1 | `5V_DIG_MB1` (1.1 A PTC) | `5V_DIG` → D1, U6 | out | ✔ |
| 2 | GND | GND | | ✔ |
| 3 | `12V_AUX_MB1` (0.3 A PTC) | fan J11 pin 2 | out | ✔ |
| 4 | GND | GND | | ✔ |
| 5 | `VSET_PWM` → R22 7.5 k (no pull-down) | ESP32 #1 GPIO27 via 100 Ω | in | ✔ |
| 6 | `BOOST_EN` → R17 1 k, R18 100 k pull-down | GPIO23 via 100 Ω | in | ✔ |
| 7 | `PGOOD` (LM5069 PGD, open drain) | GPIO39, 10 k pull-up to 3V3_D | out | ✔ |
| 8 | `REMOTE_EN` → R47 1 k, R48 100 k pull-down | GPIO2 via 100 Ω | in | ✔ |
22–24 AWG, ≤ 150 mm.

#### L3 — MB2 J4 ↔ Faceplate J2 (Micro-Fit 3.0 2×4)
| Pin | MB2 J4 | Faceplate J2 | ✔ |
|---|---|---|---|
| 1 | `5V_DIG_FP` (1.1 A PTC) | D1 → dev board, U1 VCC | ✔ |
| 2 | GND | GND | ✔ |
| 3 | `12V_AUX_FP` (2 A PTC, MF-R200) | U2 TPS1H000-Q1 (B2, 0.30 A), U3 TPS1H100-Q1 (J1-5, 1.52 A) | ✔ |
| 4 | GND | GND | ✔ |
| 5 | `V12_AON` (V_RP via 1 kΩ) | U1 VSUP | ✔ |
| 6 | `3V3_AON` (U5 not fitted, so unpowered) | not used | ✔ |
| 7 | `ENABLE` (1.1 MΩ pull-up to V_RP, Q3 base, D6 to LM2576 ON/OFF) | Q1 (INH inverter) and Q2 (hold) drains | ✔ |
| 8 | spare | NC | ✔ |
22–24 AWG; length set by where the Faceplate board ends up (≤ 300 mm).
**Note:** with the confirmed numbering, pin 7 (`ENABLE`, up to 53 V idle) pairs with pin 8 (spare) and neighbours pins 5/6 (`V12_AON`, `3V3_AON`) — a short to `V12_AON` would only hold the system on [I].

#### L4 — MB1 J4 ↔ Faceplate J3 (Micro-Fit 3.0 2×3, 43045-0612)
| Pin | MB1 J4 (ESP32 #1) | Faceplate J3 (ESP32 #2) | ✔ |
|---|---|---|---|
| 1 | UART2 TX (GPIO19, 100 Ω) | RX GPIO13 (100 Ω) | ✔ crossed by function, straight by pin |
| 2 | UART2 RX (GPIO18, 100 Ω) | TX GPIO14 (100 Ω) | ✔ |
| 3 | GND | GND | ✔ |
| 4 | GND | GND | ✔ |
| 5 | spare (GPIO5 now switches the fan on Main board 1) | NC | — |
| 6 | spare | spare | — |
3.3 V logic both ends ✔. 115 200–921 600 baud over ≤ 300 mm with 100 Ω series at both ends [I].

#### Ground scheme
- Star point: MB2 J1 (XT60 negative). Amplifier return current flows MB1 → L1 pins 3/4 → MB2 → XT60 only.
- Signal grounds: L2 and L3 GND pins (2 each), L4 GND pins.
- Loop: MB2 → L2 → MB1 → L4 → Faceplate → L3 → MB2. All three links carry only small currents, so the loop carries no amplifier current as long as L1 is the only heavy path [I].
- Second loop through the car: Faceplate J5 pins 6/8 (A13, A11/A12) → car chassis → battery negative ← XT60 wire. Unavoidable if A13 is grounded as the docs require; measure for hum (the hum check).

#### Adapter harness A — car signals: Quadlock → Faceplate J5 (Micro-Fit 3.0 2×4)
| J5 pin | Net | Quadlock / car pin | Wire (car colour per docs) |
|---|---|---|---|
| 1 | CANH | A9 | BU/GY, 0.35 mm² [S docs] |
| 2 | CANL | A10 | VT/GY |
| 3 | SWC_SIG | B6 | GY/YE |
| 4 | SWC_GND | B8 | BU/WH |
| 5 | B2_OUT | B2 | (antenna amp feed) |
| 6 | A13 / GND | A13 | YE/GY — tied to ground like the stock radio |
| 7 | IGN_IN (optional) | C21 pin 17 in the passenger footwell, fused at the tap | GY-BU 0.5 mm² |
| 8 | GND | A11 + A12 | BK/BU |
Keep CANH/CANL twisted to the board. Mating parts for the Quadlock side: see docs/car/quadlock-pinout.md (ACV T-cable or 98685-series inserts) [S docs].

#### Adapter harness B — speakers: Quadlock A1–A8 → MB1 J5–J8 (3.81 mm 4-pin plugs)
The stock harness carries 4 speaker pairs (each door woofer + tweeter share A1–A8 through the stock passive crossover [S docs speakers-and-sub.md]). The 8-channel active plan needs separate tweeter wiring in the doors; that is a car-side job outside these boards. Board side:
| MB1 connector | Pin 1 / 2 | Pin 3 / 4 | Car side |
|---|---|---|---|
| J5 (U1 0x60) | FL tweeter + / − | FR tweeter + / − | new tweeter wires |
| J6 (U2 0x61) | FL woofer + / − | FR woofer + / − | A3 / A7 (FL), A2 / A6 (FR) |
| J7 (U3 0x62) | RL tweeter + / − | RR tweeter + / − | new tweeter wires |
| J8 (U4 0x63) | RL woofer + / − | RR woofer + / − | A4 / A8 (RL), A1 / A5 (RR) |
Until the tweeters are rewired, J6/J8 alone drive the four stock speaker pairs through their passive crossovers [I].

#### Battery feed
XT60 female on a 2.5 mm² wire from a 20 A fuse at the battery (docs, settled). Battery negative: 2.5 mm² to the battery negative or a chassis ground point near it [S docs].

#### Connector drawings read (Chrome, molex.com sales drawings) [S]
- **Micro-Fit 3.0 43045 vertical (SD-43045-005, 430450812_sd.pdf):** 3.00 mm pitch both ways, PCB holes Ø 1.02 ± 0.05 mm, polarising pegs 3.00 mm behind the rows; circuit 1 and circuit 2 in the **same column** (odd / even rows). Recommended PCB 1.57 mm. Mates with receptacle series 43025.
- **Mini-Fit Jr. 5566 vertical (SD-5566-002, 039281043_sd.pdf):** 4.20 mm pitch, rows 5.50 mm apart, holes Ø 1.40 ± 0.05 mm for a 1.78 mm board; numbering **row-wise** (4-circuit: 1 2 over 3 4). So MB2/MB1 J2 has VAMP on one row (1, 2) and PGND on the other (3, 4) ✔. Mates with receptacle 5557.

## ESP32 dev-board header pinouts


Board: the **micro-USB** board (docs: `c8:f0:9e:30:5b:00`, CH340). Orientation: USB connector towards the viewer, pins counted from the USB end towards the ESP32 module.

| # from USB | Left row | Right row |
|---|---|---|
| 1 | 5V | CLK (GPIO6, flash) |
| 2 | CMD (GPIO11, flash) | SD0 (GPIO7, flash) |
| 3 | D3 (GPIO10, flash) | SD1 (GPIO8, flash) |
| 4 | D2 (GPIO9, flash) | GPIO15 |
| 5 | GPIO13 | GPIO2 |
| 6 | GND | GPIO0 |
| 7 | GPIO12 | **"1" — most likely GPIO4** (see note) |
| 8 | GPIO14 | GPIO16 |
| 9 | GPIO27 | GPIO17 |
| 10 | GPIO26 | GPIO5 |
| 11 | GPIO25 | GPIO18 |
| 12 | GPIO33 | GPIO19 |
| 13 | GPIO32 | GND |
| 14 | GPIO35 | GPIO21 |
| 15 | GPIO34 | RX (GPIO3) |
| 16 | SVN (GPIO39) | TX (GPIO1) |
| 17 | SVP (GPIO36) | GPIO22 |
| 18 | EN | GPIO23 |
| 19 | 3V3 | GND |

#### Findings
- **19 pins per side = a 38-pin board** (ESP32-DevKitC layout), not the "30-pin" board the docs listed at the time; the docs were corrected on 2026-12-01 [M].
- Position 7 on the right reads "1" but GPIO1 is already TX at position 16; on the standard 38-pin DevKitC layout position 7 is **GPIO4**. Espressif's DevKitC V4 header table confirms it, so GPIO4 **is** broken out, which corrected the docs' earlier "GPIO4 is not broken out" [M/S].
- "SVN / SVP" are the sensor pins GPIO39 / GPIO36 [I, standard naming].
- Every GPIO used by the three board designs is present on this header: ESP32 #1 uses 2, 5, 12, 13, 14, 15, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33, 34, 35, 36, 39; ESP32 #2 uses 2, 5, 12, 13, 14, 15, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33, 34, 35, 36, 39 ✔. If GPIO4 exists it can become the CAN RX pin again (as the docs' final PCB plan) and free GPIO35.
- The six flash pins (CLK, SD0, SD1, CMD, D2, D3 = GPIO6–11) must stay unconnected [S pin-plan].

#### Row spacing
- Measured on 2026-12-01 from the same face of Dupont housings plugged onto each row: read as 25.15 mm, which is **25.40 mm (1.0″)**, the nearest 2.54 mm multiple [M]. The footprint uses 25.40 mm (the earlier three-spacing hedge was dropped).

### USB-C "ZAVE" board (MAC 40:22:d8:ff:43:50), read 2026-12-01 [M]
USB connector towards the viewer, counted from the USB end towards the module. **15 pins per side = 30-pin "DOIT DevKit V1" layout.**
| # from USB | Left row | Right row |
|---|---|---|
| 1 | VIN (5 V in) | 3V3 |
| 2 | GND | GND |
| 3 | GPIO13 | GPIO15 |
| 4 | GPIO12 | GPIO2 |
| 5 | GPIO14 | **GPIO4** |
| 6 | GPIO27 | GPIO16 |
| 7 | GPIO26 | GPIO17 |
| 8 | GPIO25 | GPIO5 |
| 9 | GPIO33 | GPIO18 |
| 10 | GPIO32 | GPIO19 |
| 11 | GPIO35 | GPIO21 |
| 12 | GPIO34 | RX0 (GPIO3) |
| 13 | VN (GPIO39) | TX0 (GPIO1) |
| 14 | VP (GPIO36) | GPIO22 |
| 15 | EN | GPIO23 |
(Left pin 1 read as "VN or VIN": on this layout it is VIN — the 5 V input [I]; VN appears again at position 13.)

#### Consequences [I]
- **GPIO4 is broken out on the ZAVE board** (D4, right row pos. 5) and on the micro-USB board (its "1" sits at the DevKitC GPIO4 position). The docs were corrected on 2026-12-01.
- **The two boards have different headers** (38-pin DevKitC vs 30-pin DOIT), so one PCB socket cannot take both.
- **First decision, superseded the same evening:** both PCB sockets would use the 30-pin DOIT layout. **Final assignment (2026-12-01):** Main board 1 gets a **38-pin DevKitC socket** for the micro-USB board (and, if PSRAM is ever needed, an ESP32-DevKitC-VE with a WROVER-E, which uses the same header with GPIO16/17 reserved), and the Faceplate board gets a **30-pin DOIT socket** for the ZAVE board. All GPIOs the designs use are present on both layouts, and the 5 V input is the 5V pin (38-pin) or VIN pin (30-pin).
- With GPIO4 available, the Faceplate CAN RX could move to **GPIO4**, freeing GPIO35. GPIO35 stays the choice and GPIO4 is spare; it is not a strapping pin per the Espressif datasheet list 0/2/5/12/15 [S pin-plan].
- **Row spacing, measured 2026-12-01:** read as 23.09 mm from the same face of Dupont housings, which is **22.86 mm (0.9″)**, the nearest 2.54 mm multiple [M]. Both boards' readings sat about 0.24 mm low, a consistent offset of the method.

#### Socket pin mapping for the Faceplate board netlist (DEV footprint, 30-pin DOIT, rows 22.86 mm apart)
Pin numbering: left row 1–15 from the USB end, right row 16–30 from the USB end.
1 VIN(5V) · 2 GND · 3 G13 · 4 G12 · 5 G14 · 6 G27 · 7 G26 · 8 G25 · 9 G33 · 10 G32 · 11 G35 · 12 G34 · 13 G39 · 14 G36 · 15 EN
16 3V3 · 17 GND · 18 G15 · 19 G2 · 20 G4 · 21 G16 · 22 G17 · 23 G5 · 24 G18 · 25 G19 · 26 G21 · 27 RX0 · 28 TX0 · 29 G22 · 30 G23

#### Socket pin mapping for the Main board 1 netlist (DEV footprint, 38-pin DevKitC, rows 25.40 mm apart)
Pin numbering as in Espressif's DevKitC V4 tables: J2 (left row) 1–19 and J3 (right row) 20–38, each counted from the module end, so pin 1 is 3V3 and pin 19 is 5V next to the USB connector [S, ESP32-DevKitC user guide].
1 3V3 · 2 EN · 3 G36 (VP) · 4 G39 (VN) · 5 G34 · 6 G35 · 7 G32 · 8 G33 · 9 G25 · 10 G26 · 11 G27 · 12 G14 · 13 G12 · 14 GND · 15 G13 · 16 D2 · 17 D3 · 18 CMD · 19 5V
20 GND · 21 G23 · 22 G22 · 23 TX · 24 RX · 25 G21 · 26 GND · 27 G19 · 28 G18 · 29 G5 · 30 G17 · 31 G16 · 32 G4 · 33 G0 · 34 G2 · 35 G15 · 36 D1 · 37 D0 · 38 CLK
GPIO16/17 (pins 30/31), GPIO0 and the six flash pins stay unconnected. The netlist generator writes ESP32 pin names, and `pcb/tools/applymap.sh` with `devmap38.sed` turns them into these numbers.
