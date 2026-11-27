# Faceplate sampler (ESP32)

Passive logic analyser for the step-2 in-car faceplate session
([docs/steps/02-bench-faceplate.md](../../docs/steps/02-bench-faceplate.md)).
Firmware = [ok-home/logic_analyzer](https://github.com/ok-home/logic_analyzer) in CLI mode, UART0 921600.
It only reads pins; nothing is driven. Either ESP32 board can be flashed with this firmware.

## Channel map (`tools/la_cfg.json`)

| Channel | ESP32 GPIO | J1 pin | Wire | Signal |
|---|---|---|---|---|
| 0 | 34 (input-only) | 11 | blue | display line → pad 5 |
| 1 | 35 (input-only) | 12 | blue (points up) | display line → pad 4 |
| 2 | 36 (input-only) | 4 | brown | IC1 PTB4 |
| 3 | 39 (input-only) | 9 | white | IC1 PTA0/KBI0 |
| 4 | 32 | 10 | yellow | IC1 PTB5 |
| 5 | 25 | 13 | orange | IC1 IRQ |
| GND | GND | 2 / 14 | black | — |

Each signal wire through 10 kΩ at the radio end. Only connect after the in-car voltage check shows ≤ 3.3 V.
J1 3, 5, 6, 7, 8 are **not** connected.

## Use

```sh
cd probe/sampler
idf.py build flash            # either ESP32 board, e.g. -p /dev/ttyUSB0
cd tools
canpy logic_analyzer_cli.py la_cfg.json   # writes capture.bin
```

Settings in `la_cfg.json` → `EspCfg`: `clk` sample rate (Hz), `smp` samples (8-channel mode: 1 byte each,
keep ≤ ~40000), `trg` trigger GPIO (-1 = none), `edg` 1 = rising / 2 = falling, `chn` 8.
Set `PyCfg.PortName` to the board's port.

PulseView: Import → Raw binary logic data → 8 channels, unit size 1, samplerate = `clk`.
