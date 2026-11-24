# Roadmap (steps in order)

[Index](../INDEX.md) · See also: [Status](../status.md) · [Safety](../safety.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md)

Work through the steps in order. Each step page lists what it depends on, the docs it uses, its tasks, what to record and its exit criteria. **Rule:** don't buy hardware for step N+1 until step N's exit criteria pass ([Overview](../overview.md#rule-for-every-phase)).

This table is the single place where step status is tracked.

| Step | Page | Depends on | Status |
|---|---|---|---|
| 0 | [Desk prep, parts and tools](00-desk-prep.md) | — | in progress |
| 1A | [Look, film Convers+, remove radio](01a-look-and-remove.md) | 0 | todo |
| 1B | [Resistance checks](01b-resistance.md) | 1A | todo |
| 1C | [Voltage checks (confirms D1: CAN plug per Mk4 sources)](01c-voltage.md) | 1B | todo |
| 1D | [Listen to MM-CAN, radio unplugged](01d-can-listen.md) | 1C, sniffer firmware | todo (hardware being soldered) |
| 1E | [Y-harness capture with stock radio (emulation stage A)](01e-y-harness-capture.md) | 1D, Y-harness | blocked (no Y-harness yet; candidate found: ACV T-Kabel, [Inventory](../hardware/inventory.md#still-to-buy)) |
| 2 | [Bench: faceplate teardown and protocol (decides D3), radio cavity measurements](02-bench-faceplate.md) | 1A (can run in parallel with 1B-1E) | todo; capture method open ([Q29](../open-questions.md#questions)) |
| 3 | [Bench: drive faceplate, Bluetooth, CAN rehearsal (stage B)](03-bench-emulation.md) | 2, 1E | todo |
| 4 | [In-car integration on perfboard (stages C-F)](04-in-car-integration.md) | 3 | todo |
| 5 | [Audio, DSP, amps, speakers](05-audio-dsp.md) | 4 | todo |
| 6 | [Final custom PCB and polish](06-final-pcb-polish.md) | 5, 2 | todo |

Convers+ emulation stages map onto steps: A = 1E, B = 3, C-F = 4 ([staged gates](../emulation/convers-plus-emulation.md#staged-gates)).

## Dependency map

```mermaid
flowchart TD
  S0[0 desk prep] --> S1A[1A look + remove]
  S1A --> S1B[1B resistance] --> S1C[1C voltage] --> S1D[1D CAN listen]
  S1D --> S1E[1E Y-harness capture = stage A]
  S1A --> S2[2 bench faceplate]
  S1E --> EMU[Convers+ emulation stages B-F]
  S2 --> S3[3 bench emulation = stage B]
  EMU --> S3
  S3 --> S4[4 in-car integration = stages C-F]
  S4 --> S5[5 audio + DSP]
  S5 --> S6[6 final PCB + polish]
  S2 --> S6
```
