# Measurement log

[Index](../INDEX.md) · Filled in steps [1A](../steps/01a-look-and-remove.md), [1B](../steps/01b-resistance.md), [1C](../steps/01c-voltage.md), [1E](../steps/01e-y-harness-capture.md#radio-on-quadlock-readings) (radio-on readings) · See also: [Quadlock pinout](../car/quadlock-pinout.md) · [Open questions](../open-questions.md)

Fill in on the car. Every value here becomes [M] (measured) and overrides any lead. Date each session.

## Session info

| Date | Ignition state | Battery | Radio | Who | Meter model, CAT rating, fuses | Notes |
|---|---|---|---|---|---|---|
| | | | | | | |

## Observations (step 1A)

> **Session 2026-11-25 (radio still in car, photos only; no meter yet).** Radio serial and unit identification captured from the preset-1+6 info screens and the casing/keycode/Visteon labels. Photos in [`../hardware/photos/`](../hardware/photos/) (`radio-info-screen-1..7`, `radio-label-*`).
> **Radio code:** serial **V014474** → unlock code **`6701`** — **CONFIRMED WORKING on the radio 2026-11-25 [M]** (entered on the numeric keypad, then `*`/OK; radio unlocked). Source was the free lookup chrisjuby.com/radiocodes (a V-series database hit that proved correct for this serial). Dealer route (serial + VIN) no longer needed. See [Q2](../open-questions.md#questions).

| Item | Value |
|---|---|
| Radio Ford part number / label text (expected BS7T-18C815-AD) | **BS7T-18C815-AF** [M, casing label]; MODEL text **"CD345 - MCA PREMIUM"**; made in Portugal 0259A; Visteon mfg label VPAELF18C844CB / VSM118335; dealer-fit 30.11.2011; **serial V014474** |
| Presets 1+6 info screen | Scrolls `CD C6 08 01`; `FD 07-02-08`; `09/03/2011`; `SN`; `FDMCA1 B V014474`; `CS 7D14ASSB` [M, 7 photos]. Curved alphanumerics = dot-matrix, not 7-segment [I] → [K11](../open-questions.md#conflicts-between-sources) |
| Variant (6000CD square/oval, Sony, nav) | 6000 CD oval faceplate [M]. ⚠️ Casing MODEL = "CD345 - MCA PREMIUM" conflicts with the 6000CD/-AD expectation ([Q1](../open-questions.md#questions)) — unresolved, needs research |
| Plug type (40-pin A/B/C or other), pin 1 location, populated B/C cavities, moulded part numbers | |
| Factory amp (yes/no; looked under the light switch / OBD compartment; rear fuse FC9 fitted?) | **No amp** — nothing found behind the light-switch/OBD compartment, 2026-11-25 [M, visual]. FC9 (boot) not yet checked; B2 speaker resistance will confirm direct 4-ch drive. ⇒ "MCA PREMIUM" label does **not** mean an external PSS amp here ([Q10](../open-questions.md#questions)/D2) |
| BCM fuse F21 rating fitted | |
| Factory BT/voice module (yes/no) | **No phone-pairing menu in Convers+** [M, 2026-11-25]; mic(s) present (owner: "for the phone call thingy"). Ambiguous — likely no factory BT pairing, mic may be for a voice/eCall feature. Not pursued (owner, low relevance) ([Q13](../open-questions.md#questions)/[Q15](../open-questions.md#questions)) |
| Mic location | Present (owner noted); exact location not recorded |
| All four speakers play (balance/fader sweep, A2c) | |
| Radio comes out of the cavity while still connected? How far ([Q36](../open-questions.md#questions)) | |
| Cluster with radio unplugged (messages/lamps) | |
| DTCs before radio removal | **None** — no stored fault codes read via ELM327, 2026-11-25 [M] |
| DTCs after radio removal | |

## Resistance (step 1B, battery disconnected)

| Step | Pins | Expected | Measured | Notes |
|---|---|---|---|---|
| B1 | A11 to ground | ~0 Ω | ground confirmed [M] | wire **black/blue** — matches BK/BU lead [S]. (exact Ω tbc) |
| B1 | A12 to ground | ~0 Ω | ground confirmed [M] | wire **black/blue** — matches BK/BU lead [S]. (exact Ω tbc) |
| B1 | C6 to ground | ~0 Ω | | |
| B1 | B8 to ground | ~0 Ω | | |
| B2 | A1-A5 (RR) | 3-6 Ω | | |
| B2 | A2-A6 (RF) | 3-6 Ω | | |
| B2 | A3-A7 (LF) | 3-6 Ω | | |
| B2 | A4-A8 (LR) | 3-6 Ω | | |
| B2 | Speaker leads to A12 / A15 | open | | |
| B2 | C1-C7 (centre), C2-C8 (sub out), C4 | open (MCA only) | | |
| B3 | A9-A10 | ~60 Ω | | |
| B4 | B6-B8 idle | ~5060 Ω [S] | | |
| B4 | B6-B8 per button | Vol+ 150, Vol− 54, Seek< 562, Seek> 300, Mode 1040 Ω [S] | | list each button, incl. voice/phone keys |
| B5 | B2 to antenna-amp GN-VT wire (optional) | continuity? | | Q35 |

## Voltage (step 1C)

| Step | Pin | Condition | Expected | Measured | Notes |
|---|---|---|---|---|---|
| C1 | A15 | ign off | 12 V | ~12 V confirmed [M] | wire **plain GREY** — ⚠ conflicts with sourced BN/RD lead [S] (colours differ on this car; ground BK/BU did match). Exact V tbc |
| C2 | A16 | ign off | ~0 V | | |
| C2 | A14 | ign off | ~0 V | | |
| C2 | A13 | ign off | BCM anti-theft signal level? (grounded by the radio when fitted) | | |
| C2 | B2 | ign off | ~0 V | | |
| C2 | B5 / B11 / B12 | ign off | ~0 V / empty (no reverse or speed wire [S]) | | |
| C3 | A16 | ign on | 0 V / empty = CAN plug (expected [S]); 12 V = resistive | | |
| C4 | A14 | dimmer min → max, lights on/off | no change (not populated [S]) | | |
| C4 | A13 | dimmer, lights | no change (not illumination [S]) | | |
| C5 | B11 | reverse | nothing (no reverse wire [S]) | | |
| C6 | A9 | ign on | ~2.5 V | | |
| C6 | A10 | ign on | ~2.5 V | | |
| C8 | C12 | ign on | bias? | | |
| — | A15 | hours after the car sleeps | 12 V if unswitched Kl.30 | | Q33 (battery saver) |
| — | Car sleep current | after sleep (allow 15 min IPC timeout) | unknown | | baseline for drain |

## Radio-on readings (step 1E)

Poked at the radio connection with the stock radio still connected and on ([step 1E](../steps/01e-y-harness-capture.md#radio-on-quadlock-readings), back-probed from the wire side, [F6](../decisions.md#made)). One probe at a time.

| Pin | Condition | Expected | Measured | Notes |
|---|---|---|---|---|
| B2 | radio on | switched 12 V? (SW A+, ≤ 400 mA [S]) | | Q35 |
| B2 | radio off | ~0 V? | | Q35 |
| A15 | radio on (under load) | ~12 V | | |
| White FAKRA centre to shell | radio on, white lead unplugged at the radio | phantom voltage unknown [U] | | don't bridge centre and shell |
