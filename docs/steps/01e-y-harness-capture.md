# Step 1E: Capture the stock radio's CAN traffic via Y-harness (emulation stage A)

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Step 1D](01d-can-listen.md) · Next: [Step 2](02-bench-faceplate.md)

**Depends on:** [Step 1D](01d-can-listen.md), a Quadlock Y-harness (**blocked:** not ordered; candidate ACV "T-Kabel Ford 40-pin Quadlock", see [Inventory](../hardware/inventory.md#still-to-buy)).
**Uses:** [Convers+ emulation](../emulation/convers-plus-emulation.md) · [CAN bus](../car/can-bus.md) · [Sniffer spec](../firmware/can-sniffer-spec.md) · [CAN capture log](../logs/can-capture-log.md) · [Safety](../safety.md#can-bus)

**Goal:** record everything the stock radio says on **MM-CAN** (its bus, A9/A10), so the ESP32 can reproduce it. This is **emulation stage A** and the most important capture in the project.

> **Safety:** listen-only, TXD tied to 3V3 (Rs to 3V3 if available), no terminator on the module. Never HS-CAN.

## Setup

Car harness → Y-harness → stock radio (working normally). ESP32 + CAN module (listen-only) on the Y-harness's A9/A10 tap. Laptop on battery. Module wiring as in [step 1D](01d-can-listen.md#wiring) (VCC 3.0-3.6 V from the ESP32 3V3, never 5 V [S]; D/TXD to 3V3; Rs to 3V3 if present).

## Tasks

- [ ] Run every [capture scenario](../emulation/convers-plus-emulation.md#capture-scenarios) 1-13, one file each, 10 s idle before/after, marker key at each action.
- [ ] Film the Convers+ screen during the captures, so video time lines up with markers.
- [ ] Repeat the radio-unplugged recording (same ignition state) for the diff ([Q9](../open-questions.md#questions)).
- [ ] With the radio on, also measure through the Y-harness if it exposes them: **B2** (SW A+, with the radio on and off, [Q35](../open-questions.md#questions)), B6-B8 (SWC), the **white FAKRA** centre pin to shield (phantom voltage) if reachable.

## Analysis (offline)

Diff fitted vs unplugged; table of radio-origin IDs, rates, payloads; ISO-TP text frames; cluster replies (ID + 8 pattern). Check the [Mondeo Mk4 ID leads](../car/can-bus.md#mondeo-mk4-id-leads) against this car. Method in [Convers+ emulation](../emulation/convers-plus-emulation.md#analysis); results into the [CAN capture log](../logs/can-capture-log.md#decoded-ids).

## Exit criteria

Table of radio-origin IDs with rate and payload meaning (observed/inferred), and at least one decoded text frame. That passes **stage A**.
