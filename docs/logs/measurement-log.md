# Measurement log

[Index](../INDEX.md) · Recorded during [Vehicle inspection and radio removal](../steps/01a-look-and-remove.md), [Harness resistance checks](../steps/01b-resistance.md), [Harness voltage checks](../steps/01c-voltage.md), and [MM-CAN traffic capture](../steps/01e-y-harness-capture.md#radio-on-quadlock-readings) · See also: [Quadlock pinout](../car/quadlock-pinout.md) · [Faceplate log](faceplate-log.md)

Every reading logged here from the vehicle or radio hardware is tagged `[M]` (measured) and overrides any community lead.

## Session log

| Date | Ignition state | Battery | Radio state | Instruments used | Notes |
|---|---|---|---|---|---|
| 2026-11-25 | Off / On | Connected | Fitted → removed → refitted | Phone camera, `ELM327`, digital multimeter, ESP32 listen-only CAN probe (`40:22:d8:ff:43:50`) | Recorded Convers+ baseline video; photographed preset `1+6` diagnostic screens and casing labels; verified radio code `6701`; checked `A11/A12` grounds and `A15` +12 V; verified no external factory amplifier |
| 2026-11-26 | Bench (unpowered) | Disconnected | Opened on bench | Digital multimeter (`200 Ω / 2 kΩ / 20 kΩ` + diode mode), macro camera | Full unpowered continuity and diode map of faceplate `J1`, 14-wire ribbon, 6-pin LCD module (`VP7S7F-ASY105A-AB`), and main board; soldered `J1` tap leads (**39/39 checks passed**) |
| 2026-11-27 | On (3 dimmer states) | Connected | Connected at cavity mouth | Digital multimeter (`DC V`) | Measured all `J1` tap leads across headlights off, headlights on + dimmer max, and headlights on + dimmer min ([Faceplate log](faceplate-log.md)) |
| 2026-11-28 | On | Connected | Connected at cavity mouth | ESP32 16-ch DMA logic sampler (`probe/sampler`) + 4-wire `10k/20k` divider harness + `live_dashboard.py` | Recorded 187 raw `.bin` captures across all 27 controls and dimmer sweep; decoded `125 kHz` `PCF8576` display I²C (`0x70`), `2.4 kHz` `IC1` key/dimmer I²C (`0x80/0x81`), and rotary encoder (`J1-6/7`) |
| 2026-12-01 | Bench | Disconnected | Opened on bench | Vernier calipers | Measured the stock main board, its three mounting holes, the Quadlock position and the case inner height ([below](#radio-case-and-stock-main-board-dimensions-2026-12-01-m)) |

## Vehicle inspection observations (`2026-11-25 [M]`)

- **Radio identification and photos:** Casing labels and preset `1+6` diagnostic screens photographed and archived in [`docs/hardware/photos/`](../hardware/photos/) (`radio-info-screen-1..7`, `radio-label-*`).
- **Radio unlock code:** Serial **`V014474`** yielded unlock code **`6701`**, which was entered via the keypad (`*` to confirm) and **verified working on the radio on 2026-11-25 `[M]`**.

| Item | Measured / Observed Value |
|---|---|
| Radio Ford part number and label text | **`BS7T-18C815-AF`** `[M, casing label]`; casing sticker prints `MODEL CD345 - MCA PREMIUM`; made in Portugal `0259A`; Visteon manufacturing label `VPAELF18C844CB / VSM118335`; dealer-fit `30.11.2011`; **serial `V014474`** |
| Preset `1+6` diagnostic screen sequence | Scrolls `CD C6 08 01` → `FD 07-02-08` → `09/03/2011` → `SN` → `FDMCA1 B V014474` → `CS 7D14ASSB` `[M, 7 photos]` (note: `07-02-08` matches the periodic `IC1` heartbeat payload `80-22-07-02-08-33` captured on `J1-9/10` on 2026-11-28!) |
| Head unit variant | **Ford 6000 CD oval faceplate** `[M]` (faceplate PCB `IS3911AB02989`, main board `VPAELF-14A608-AD / PWB17133`, removable 6-pin red segmented LCD `VP7S7F-ASY105A-AB`) |
| External factory amplifier check | **No external amplifier `[M, visual, 2026-11-25]`** — nothing mounted behind the driver-side lower dash / OBD compartment. Door speakers wire directly to the radio |
| Factory Bluetooth (`Sound & Connect`) check | **No phone-pairing menu in Convers+** `[M, 2026-11-25]`; microphone grille is present in the headliner |
| Harness slack at radio cavity | **Confirmed sufficient `[M, 2026-11-27]`:** with the FAKRA antenna leads unplugged, the radio can sit at the mouth of the cavity with the car-side Quadlock connected |
| Stored OBD fault codes (ELM327 baseline) | **None (`0 stored DTCs`)** `[M, 2026-11-25]` |

## Harness resistance checks (battery disconnected)

| Check | Pins | Expected | Measured | Notes |
|---|---|---|---|---|
| Ground | `A11` to chassis ground | `~0 Ω` | **Ground confirmed `[M]`** | Wire colour **black/blue (`BK/BU`)** — matches Mondeo Mk4 wiring table `[S]` |
| Ground | `A12` to chassis ground | `~0 Ω` | **Ground confirmed `[M]`** | Wire colour **black/blue (`BK/BU`)** — matches Mondeo Mk4 wiring table `[S]` |
| Ground | `C6` to chassis ground | `~0 Ω` | | Audio / AUX shield ground |
| Ground | `B8` to chassis ground | `~0 Ω` | | Steering-wheel control ladder return |
| Speakers | `A1–A5` (RR), `A2–A6` (RF), `A3–A7` (LF), `A4–A8` (LR) | `3–6 Ω` each | | Direct door speaker loops |
| Speakers | Speaker leads to `A12` / `A15` | `OL` (open) | | Isolation check |
| MCA-only pins | `C1–C7` (centre), `C2–C8` (sub out), `C4` | `OL` (empty) | | Populated on MCA nav units only |
| MM-CAN pair | `A9–A10` | `~60 Ω` | | Confirms two 120 Ω bus terminators in parallel and solid tap contact |
| SWC ladder | `B6–B8` idle and per wheel button | Idle `~5060 Ω`, Vol+ `150 Ω`, Vol− `54 Ω`, Seek< `562 Ω`, Seek> `300 Ω`, Mode `1040 Ω` `[S]` | | Record each button, including voice/phone keys |

## Harness voltage checks

| Check | Pin | Condition | Expected | Measured | Notes |
|---|---|---|---|---|---|
| Permanent +12 V | `A15` | Ignition off | `~12 V` | **`~12 V` confirmed `[M]`** | Wire colour on this car is **plain grey** (differs from the `BN/RD` community lead `[S]`) |
| Ignition cavity | `A16` | Ignition off / on | `0 V` / empty (`CAN-type` plug `[S]`) | | |
| Illumination cavity | `A14` | Headlights & dimmer sweep | `0 V` / empty (dimming on MM-CAN `[S]`) | | |
| Anti-theft sense | `A13` | Ignition off / on (radio unplugged) | BCM open-circuit sense voltage (grounded inside radio when fitted `[S]`) | | |
| Antenna remote | `B2` | Ignition off (radio unplugged) | `~0 V` | | |
| Reverse & speed | `B11`, `B12` | Ignition on / reverse | `0 V` / empty (CAN only `[S]`) | | |
| MM-CAN pair | `A9`, `A10` | Ignition on (bus awake) | `~2.5 V` each to ground | | |
| Mic bias | `C12` | Ignition on | `0 V` if loop plug `CB` is fitted `[S]` | | |
| Battery saver | `A15` | Several hours after car sleeps | `~12 V` if unswitched `Kl.30` | | |
| Vehicle sleep current | Battery `−` | After 15-min IPC timeout | Unknown baseline | | Start on `10 A` multimeter jack first |

## Radio-on Quadlock readings (Phase 3)

Measured from the wire side of the Quadlock connector with the stock radio connected and powered on:

| Pin | Condition | Expected | Measured | Notes |
|---|---|---|---|---|
| `B2` (`SW A+`) | Stock radio ON vs OFF | Switched `+12 V` when ON (`≤ 400 mA` `[S]`), `0 V` when OFF | | Powers rear window antenna amplifier |
| `A15` (`+12 V`) | Stock radio ON under load | `~12 V` | | |
| White FAKRA center to shell | Stock radio ON, white FAKRA unplugged | Coax phantom voltage for secondary window antenna isolator | | Probe carefully without shorting center to shell |

## Radio case and stock main board dimensions (`2026-12-01 [M]`)

Measured on the bench with vernier calipers that have outside jaws only and are shorter than the board is wide. Every value here is rough: longer spans were added up from two or three part readings, but the readings should be accurate to within a few millimetres. Hole positions are the caliper reading from the board edge to the far side of a screw fitted in the hole, minus half the thread diameter (`2.96 mm` thread, so `1.48 mm`). Coordinates use the front-left corner of the board, seen from the top, as the origin.

| Item | Measured | Notes |
|---|---|---|
| Main board length, front to back | `144 mm` | |
| Main board width, left to right | `~179.1 mm` | `66.6 + 102 + 10.5`, added up from three readings |
| PCB thickness | `2 mm` | |
| Tallest part, top side | `44.2 mm` | The Quadlock connector |
| Tallest part, bottom side | `4 mm` | An SMD part |
| Mounting holes | 3 | Hole diameter `3.84 mm`; screws are `2.96 mm` across the thread, which fits M3 |
| Hole A, front left | `4.4 mm` from left, `7.3 mm` from front | |
| Hole B, rear left near the antenna connector | `4.1 mm` from left, `25.6 mm` from rear (`118.4 mm` from front) | |
| Hole C, front right | `5.5 mm` from right, `6.3 mm` from front | About `169 mm` from hole A, depending on the board width |
| Hole A to hole B, direct check | `113.0 mm` | `116 mm` across both threads minus one thread; the edge readings give `111.0 mm`, so this spacing is known to about `±1 mm` |
| Quadlock connector | `15.1 mm` from the right rear edge, sticks out `9 mm` behind the board | |
| Case inner height, floor to lid | `100 mm` | |
| Case size estimated from the outside | `~175.5 × 96.5 × 145 mm` (width × height × depth) | Outside readings minus the wall thickness. The width is smaller than the board and the height smaller than the direct inner reading, so the outside estimate runs about `3.5 mm` low; prefer the direct readings above |

The bare board sits in the empty case with little side play, so the inner case width is about the board width, roughly `179–180 mm` `[M]`; the outside-minus-wall width estimate was the low reading. The rear wall of the case is a large flat metal plate that acts as the stock heatsink. The inner case depth was not measured; on 2026-12-01 it was settled at about `142 mm` (the outer estimate minus a few millimetres), which is enough for the board stack.
