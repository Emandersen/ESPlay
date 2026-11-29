# CAN sniffer firmware (`probe/sniffer/`, desk-tested 2026-11-24)

[Index](../INDEX.md) · Used in [MM-CAN passive baseline](../steps/01d-can-listen.md) and [MM-CAN traffic capture](../steps/01e-y-harness-capture.md) · See also: [CAN bus](../car/can-bus.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Pin plan](pin-plan.md) · [CAN capture log](../logs/can-capture-log.md)

> **Safety:** This firmware is hard-locked to listen-only mode and must never transmit. Never connect to HS-CAN. Full rules: [Safety](../safety.md#can-bus).

Implemented in ESP-IDF (`probe/sniffer/main/main.c`).

## Hard requirements

1. TWAI controller configured in **`TWAI_MODE_LISTEN_ONLY`**. No code path calls `twai_transmit()` or enters normal mode. Compile-time guards enforce this: `#pragma GCC poison twai_transmit`, a `_Static_assert` on `TWAI_MODE_LISTEN_ONLY`, and `#error` if `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM` is disabled; SLCAN transmit commands (`t`/`T`/`r`/`R`) are rejected `[S, probe/sniffer/main/main.c]`.
2. Bitrate locked to **125 kbit/s only** (the radio's MM-CAN bus, `TWAI_TIMING_CONFIG_125KBITS()`), accept-all filter, 11-bit and 29-bit IDs. Every other SLCAN bitrate command is refused.
3. Pins: on the 30-pin dev-board probing rig, TWAI RX is **`GPIO33`** ([Pin plan](pin-plan.md#probing-wiring-can-sniffer)); TX is assigned to `GPIO27` to satisfy the ESP-IDF driver initializer, while the physical wire is left unconnected and the transceiver's `D/TXD` pin is tied directly to `3.3 V`.
4. 256-frame RX queue reporting dropped frame and RX FIFO overrun counts.
5. Once-per-second status lines reporting TWAI `state` and `bus_err`. **`rx_err` is not a health indicator in listen-only mode** because the ESP-IDF legacy TWAI driver reports `rx_error_counter = 0` in listen-only mode by design `[S, ESP-IDF v5.5.2 components/driver/twai/twai.c]`.
6. Boot banner explicitly stating `LISTEN-ONLY` mode and the board's eFuse MAC address (`capture.py` refuses to record unless this banner is present).
7. Built with `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM=y` (forces `REC = 128` error-passive so the classic ESP32 TWAI controller cannot emit dominant error-frame bits in listen-only mode `[S, ESP-IDF v5.5.2]`).
8. Built with `CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID=y` (resets the peripheral internally on silicon errata 3.13.5 with zero bus transmission `[S]`).

## Output format: SLCAN at 460800 baud

Serial output runs over the dev board's CH340 bridge at **460800 baud** for both the SLCAN stream and the ESP-IDF boot console, with `\r` line endings for compatibility with `slcand` + `candump`, SavvyCAN, and `python-can`:

```
t2D58001000000000000012AB      std frame: id 2D5, dlc 8, data, 16-bit ms timestamp (Z1 on)
T0ABCDE1400112233A3F0          ext frame
```

Supported SLCAN commands (replies `\r` = OK, `\a` = refused):

| Command | Effect |
|---|---|
| `S4` | 125 kbit/s (**all other bitrates are refused**) |
| `L` or `O` | Open channel (both open in listen-only mode on this firmware) |
| `C` | Close channel |
| `Z0` / `Z1` | Millisecond timestamps off / on (`0–59999 ms`, wrapping) |
| `V`, `N`, `F` | Version, serial number, and status flags |
| `t T r R s` | **Always refused** (transmit and custom bit-timing commands) |
| `M<c>` | Marker extension: replies with `# MARK <c> t_us=<device time>` |

Status and marker lines begin with `#` (ignored by standard SLCAN parsers):

```
# t=12.0s frames=1534 drop=0 overrun=0 rx_err=0 bus_err=0 state=RUNNING ids=23
```

### Handling occasional CH340 / UART stray bytes

During high-rate desk soak testing (`2026-11-24`), approximately 1 serial line in 10,000–25,000 arrived at the host with **one extra duplicate byte prepended**, while the ESP32 sniffer's internal drop and error counters remained at `0`. `probe/tools/capture.py` validates exact SLCAN line lengths and automatically strips a single leading stray hex byte when the remaining string forms a valid exact-length frame (logging the event as `RECOVERED` in `status.log`). Because kernel `slcand` drops such lines, always use `capture.py` for archival recordings.

## Desktop recording tool (`probe/tools/capture.py`)

Run inside the `probe/` Nix development shell (`nix develop`):

```sh
canpy tools/capture.py --port /dev/ttyUSB0 --label 1D_idle
```

`capture.py` verifies the sniffer's `LISTEN-ONLY` banner and writes an immutable capture directory `captures/YYYYMMDD_HHMM_label/`:
- `frames.log`: standard `candump` format `(epoch.usec) slcan0 ID#DATA` (directly loadable in `canplayer`, `cantools`, `python-can`, and SavvyCAN)
- `marks.log`: interactive keypress markers with microsecond device timestamps
- `status.log`: once-per-second sniffer health lines plus any `RECOVERED` / `BAD` serial lines
- `meta.md`: pre-filled capture metadata template ([CAN capture log](../logs/can-capture-log.md))

For live SocketCAN viewing alongside SavvyCAN or `candump`: `can-up /dev/ttyUSB0` followed by `candump -ta slcan0`.

## Bench validation & 1-hour soak test (`2026-11-24/25 [M]`)

The sniffer was validated on an isolated two-ESP32 desk CAN bus using `probe/desk-sender` (which transmits synthetic sequence-numbered frames in `TWAI_MODE_NO_ACK` because the listen-only sniffer never sends ACK bits) and verified with `probe/tools/soakcheck.py` via `probe/tools/desk-check.sh`:

| Test Run | Frames Captured | Lost / Corrupt | Serial Lines Recovered / Rejected | Peak Rate | Sniffer Drops / Errors | Sender Errors |
|---|---|---|---|---|---|---|
| 30 s fixed-rate check | 299 | 0 / 0 | n/a | 10/s | 0 | 0 |
| 2 min random traffic mix | 67,359 | 0 / 0 | 10 / 0 | 1,476/s | 0 | 0 |
| **1 h saturated-bus soak test** | **2,038,216** | **0 / 0** | 245 / 0 | **1,495/s (bus saturated)** | **0 in 3,600 status lines** | **0 in 720** |
| **60 s post-`R2`-removal check (`2026-11-25`)** | **33,361** | **0 / 0** | — | — | **0** | **0** |

**Hardware zero-transmit proof (`2026-11-25 [M]`):** Running a normal-mode sender against the listen-only sniffer produced continuous ACK errors and retries on the sender, proving the sniffer never drives a dominant bit onto the bus.
