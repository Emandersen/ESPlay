# CAN sniffer firmware (spec; written in `probe/sniffer/`, desk-tested 2026-11-24)

[Index](../INDEX.md) · Needed for [step 1D](../steps/01d-can-listen.md) and [1E](../steps/01e-y-harness-capture.md) · See also: [CAN bus](../car/can-bus.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Pin plan](pin-plan.md) · [CAN capture log](../logs/can-capture-log.md)

> **Safety:** this firmware must never be able to transmit. Never HS-CAN. Full rules: [Safety](../safety.md#can-bus).

Written in ESP-IDF ([F17](../decisions.md#made)).

## Hard requirements

1. TWAI in **`TWAI_MODE_LISTEN_ONLY`**. No code path that calls `twai_transmit()`; no normal mode. As built, the guards are compile-time: `#pragma GCC poison twai_transmit`, a `_Static_assert` on listen-only mode, and `#error` if `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM` is off; SLCAN `t`/`T`/`r`/`R` are refused [S, `probe/sniffer/main/main.c`].
2. Bitrate **125 kbit/s only** (the radio's MM-CAN, [CAN bus](../car/can-bus.md#buses-and-where-the-radio-sits)) (`TWAI_TIMING_CONFIG_125KBITS()`), accept-all filter, 11-bit and 29-bit IDs. Every other bitrate is refused.
3. Pins: on the **probe** wiring, TWAI RX **GPIO33** ([Pin plan](pin-plan.md#probing-wiring-sniffer)); TX GPIO27 configured (the driver needs one) but the wire is not connected. Production pins stay per the [Pin plan](pin-plan.md#proposed-assignment).
4. Large RX queue (e.g. 256+ frames); report dropped frames and RX overrun counts.
5. Report TWAI `state` and the bus error count (`bus_err`) every second. Bus-off should never happen in listen-only; if `bus_err` climbs, the bitrate or wiring is wrong: stop. **`rx_err` is not a health signal in listen-only:** the ESP-IDF legacy driver reports `rx_error_counter = 0` in listen-only by design [S, ESP-IDF v5.5.2 `components/driver/twai/twai.c`].
6. Print a banner at boot that states listen-only mode (checked in [step 1D](../steps/01d-can-listen.md#capture-scenarios-radio-unplugged)).
7. Build with `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM=y` (classic ESP32 erratum: listen-only can otherwise send dominant error-frame bits) [S, ESP-IDF v5.5.2 `driver/twai/Kconfig.twai`]. The build must fail if it is off.
8. Keep `CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID=y` (errata 3.13.5; ESP-IDF resets the peripheral, no transmission) [S]. **Never** implement the errata's "dummy frame" workaround: it transmits ([Safety](../safety.md#can-bus)).

## Output format: SLCAN (owner's choice 2026-11-24, replaces the earlier CSV plan)

Serial over the devkit's CH340 at **460800 baud**, for both the SLCAN runtime output and the ESP-IDF boot console (owner, 2026-11-25: code fixed and pushed); every line ends in `\r` only (a `\n` breaks the Linux slcan line discipline). Standard Lawicel/SLCAN, so `slcand` + `candump`, SavvyCAN and python-can work with it:

```
t2D58001000000000000012AB      std frame: id 2D5, dlc 8, data, 16-bit ms timestamp (Z1 on)
T0ABCDE1400112233A3F0          ext frame
```

Commands the sniffer accepts (reply `\r` = OK, `\a` = refused):

| Command | Effect |
|---|---|
| `S4` | 125 kbit/s. **Every other bitrate is refused** (MS/MM-CAN only) |
| `L` or `O` | Open. Both are listen-only on this firmware |
| `C` | Close (stop output) |
| `Z0` / `Z1` | Timestamps off / on (ms, 0-59999, wraps) |
| `V`, `N`, `F` | Version, serial, status flags (fixed replies) |
| `t T r R s` | **Always refused** (transmit / custom bit timing) |
| `M<c>` | Extension: marker, answered with `# MARK <c> t_us=<device time>` |

Extension lines start with `#`, which SLCAN tools ignore: a status line every second while open, plus the boot banner (mode, bitrate, pins, MAC):

```
# t=12.0s frames=1534 drop=0 overrun=0 rx_err=0 bus_err=0 state=RUNNING ids=23
```

Read `bus_err` and `state`; `rx_err` always shows 0 in listen-only (requirement 5).

### Serial-link stray byte (known issue)

On the desk, about 1 line in 10,000-25,000 arrives with **one extra byte in front** (a copy of a byte sent a few bytes earlier). The sniffer itself loses nothing (its drop and error counters stay at 0). Not seen in a UART-only stream on the same boards (about 159k lines each, 0 bad), and not fixed by single-core FreeRTOS, by removing the UART TX ring buffer, or by lowering 921600 to 460800 baud (which did reduce it). Cause unknown; an ESP32 bus/FIFO erratum is suspected [U]. `probe/tools/capture.py` accepts a line only at its exact length and recovers this case by dropping the stray byte (logged as `RECOVERED`). `candump` via `slcand` cannot recover it, so use `capture.py` for recordings.

## Optional on-device summary mode

Toggle with a serial command: prints a table per ID (count, average period ms, last payload, which bytes changed since the last print). Useful in the car without a laptop script.

## Laptop side

`probe/tools/capture.py` (run in the probe shell: `canpy tools/capture.py --port /dev/ttyUSBx --label 1D_idle`) refuses to record unless the board's banner says listen-only (and supports an optional `--expect-mac` check if you want to verify a specific board MAC). It writes `captures/YYYYMMDD_HHMM_label/`:

- `frames.log`: candump log format, `(epoch.usec) slcan0 ID#DATA` (works with canplayer, cantools, python-can, SavvyCAN import)
- `marks.log`: every key pressed while recording, with device time (write in `meta.md` what each key meant)
- `status.log`: the sniffer's status lines, plus any `RECOVERED` / `BAD` lines
- `meta.md`: the [CAN capture log](../logs/can-capture-log.md) template, partly filled in

Ctrl-C stops. Opening the port resets most devkits; the script re-sends the setup commands. For live viewing: `can-up /dev/ttyUSBx` then `candump -ta slcan0` (listen-only open, 125 kbit/s only). Analysis (rates, diffs between recordings, ISO-TP detection) runs offline on the capture files.

## Bench test before the car

Test on the bench with the two CAN modules and the two ESP32 boards: one board as a **bench-only** sender, 120 Ω at each end of the bench bus ([step 0](../steps/00-desk-prep.md)). **Never put the sending test firmware near the car.** (Bench transmit before stage C is allowed on the isolated desk bus: [F19](../decisions.md#made).) The desk sender lives in `probe/` ([Working conventions](../conventions.md#project-file-layout-outside-docs)).

The desk sender must run in **`TWAI_MODE_NO_ACK` (self-test)**: the only other node is the listen-only sniffer, which sends no ACKs, so in normal mode every frame would fail and be resent forever [S, ESP-IDF TWAI docs]. Its IDs are synthetic (never from a car; standard IDs avoid 0x700-0x7FF) and every frame is generated from its sequence number, so `probe/tools/soakcheck.py` can check each received frame for loss, corruption and order. `probe/tools/desk-check.sh <seconds> <label>` finds both boards by MAC, flashes them, records and checks.

**Zero-transmit proof (done, owner 2026-11-25, [step 0](../steps/00-desk-prep.md); readings not recorded):** that "resent forever" behaviour is exactly the test. Run a sender in **normal** mode with the sniffer as the only other node: the sender must see ACK errors, a rising TEC and endless retries. If its frames succeed, something ACKed: stop. This is the single best proof that the sniffer sends no dominant bits at all; it needs a small normal-mode build of `probe/desk-sender` [I]. The other layers (code guards, errata fix, D/CTX at 3.3 V) are listed in [step 1D](../steps/01d-can-listen.md#zero-transmit-checks-before-connecting-to-the-car).

**Desk-bus replay (needed for [step 2](../steps/02-bench-faceplate.md#powered-bench-session-before-gutting)):** a replay mode in `probe/desk-sender` that sends this car's captured wake frames (from 1D/1E captures only) at the recorded rates, to wake the stock radio on the bench. New code [I]; isolated desk bus only ([F19](../decisions.md#made)).

**Results (2026-11-24, desk bus, both modules with their 120 Ω fitted):**

| Run | Frames | Lost / corrupt | Serial lines recovered / rejected | Peak rate | Sniffer drops / errors | Sender errors |
|---|---|---|---|---|---|---|
| 30 s, fixed frames, CSV build | 299 | 0 / 0 | n/a | 10/s | 0 | 0 |
| 2 min, random mix | 67,359 | 0 / 0 | 10 / 0 | 1,476/s | 0 | 0 |
| **1 h soak, random mix** | **2,038,216** | **0 / 0** | 245 / 0 | 1,495/s (bus saturated) | 0 in 3,600 status lines | 0 in 720 |

The soak mix cycled every 60 s through 20/s, about 330/s, saturated bus, 50-frame bursts and about 1,000/s, with 25 % extended IDs, 3 % remote frames, lengths 0-8 and about 510,000 distinct IDs.

## Later firmware versions

The emulation firmware reuses this receive path and adds transmit of recorded frames only, behind a runtime "armed" flag **and** the hardware kill-switch jumper. See [Convers+ emulation](../emulation/convers-plus-emulation.md#rules).
