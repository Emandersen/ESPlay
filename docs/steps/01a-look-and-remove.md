# Vehicle inspection and radio removal

[Index](../INDEX.md) · [Roadmap](roadmap.md) · Previous: [Desk prep](00-desk-prep.md) · Next: [Harness resistance checks](01b-resistance.md)

**Prerequisites:** [Desk prep](00-desk-prep.md).
**References:** [Radio variants and amp](../car/radio-variants-and-amp.md) · [Quadlock pinout](../car/quadlock-pinout.md) · [Faceplate and display](../car/faceplate-display.md) · [Safety](../safety.md) · [Measurement log](../logs/measurement-log.md)

**Goal:** Record baseline behavior of the stock radio and Convers+ instrument cluster, confirm the head unit part number and whether an external factory amplifier exists, and remove the radio cleanly.

## Equipment

Phone camera, `ELM327` OBD-II scanner, and 4 Ford radio release keys.

## Tasks

- [x] **1. Radio unlock code (`6701`):** Obtained serial **`V014474`** from the preset `1+6` diagnostic screen and casing labels on 2026-11-25, and verified unlock code **`6701`** working on the radio `[M]`.
- [x] **2. Film Convers+ baseline (`2026-11-25 [M]`):** Recorded video of the Convers+ cluster screen while operating the stock radio across sources, station/track changes, steering-wheel controls, and the cluster audio menu (`docs/hardware/photos/convers_reference.mp4`, kept local and gitignored due to file size).
- [x] **3. Photograph preset `1+6` diagnostic screens (`2026-11-25 [M]`):** Held presets `1` and `6` for ~10 seconds and photographed the diagnostic screens (7 photos of `CD C6 08 01`, `FD 07-02-08`, `09/03/2011`, `SN`, `FDMCA1 B V014474`, `CS 7D14ASSB`; archived in `docs/hardware/photos/`).
- [ ] **4. Speaker balance and fader sweep:** Sweep balance and fader on the stock radio to confirm all four speaker channels play cleanly before retiring the stock main board ([complete-before-gutting checklist](roadmap.md#complete-before-gutting-checklist)).
- [x] **5. ELM327 fault code baseline (`2026-11-25 [M]`):** Read stored DTCs before unplugging the radio (**0 stored fault codes**), then unplugged the OBD dongle.
- [x] **6. External factory amplifier inspection (`2026-11-25 [M, visual]`):** Inspected behind the driver-side lower dash storage / OBD compartment where the facelift Premium Sound System (PSS) amplifier mounts `[S, community]`—**confirmed no external amplifier is fitted**. (Secondary check of rear fuse box `FC9` 20 A and `A1–A8` speaker resistance remains optional.)
- [x] **7. Factory Bluetooth (`Sound & Connect`) check (`2026-11-25 [M]`):** Verified that Convers+ has no phone-pairing menu, although a microphone grille is present in the headliner. Note: the factory Bluetooth module bracket sits above the glovebox directly in front of the passenger airbag (`[Safety](../safety.md#car-and-wiring)`)—inspect visually only, never probe near yellow SRS connectors.
- [x] **8. Remove the radio (`2026-11-25 [M]`):** Released the head unit using the 4 release keys and verified on 2026-11-27 that with the two FAKRA antenna leads unplugged, the Quadlock harness has enough slack for the radio to sit at the mouth of the cavity while connected.
- [x] **9. Photograph labels, connectors, and boards (`2026-11-25/26 [M]`):** Photographed the casing labels (`Visteon BS7T-18C815-AF`, serial `V014474`, dealer-fit `30.11.2011`, casing text `MODEL CD345 - MCA PREMIUM`), the faceplate, and the Quadlock harness (`docs/hardware/photos/`).
- [ ] **10. Cluster observation with radio unplugged:** During Phase 3, observe what the Convers+ screen displays with ignition on and the radio unplugged (the radio menu entry is expected to disappear cleanly `[S]`), followed by a post-unplug `ELM327` DTC scan.

## Logged results

All observations and label transcripts are recorded in the [Measurement log](../logs/measurement-log.md#vehicle-inspection-observations-2026-11-25-m).
