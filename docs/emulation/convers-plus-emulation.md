# Convers+ instrument cluster emulation

[Index](../INDEX.md) · Runs alongside [MM-CAN traffic capture](../steps/01e-y-harness-capture.md) through [In-car prototype integration](../steps/04-in-car-integration.md) (see [Roadmap](../steps/roadmap.md)) · See also: [CAN bus](../car/can-bus.md) · [CAN sniffer spec](../firmware/can-sniffer-spec.md) · [CAN transceiver](../hardware/can-transceiver.md) · [CAN capture log](../logs/can-capture-log.md) · [Safety](../safety.md#can-bus)

## Goal

`ESP32 #2` takes the stock radio's place as an Audio Control Module (`ACM`) node on **MM-CAN** (125 kbps, `Quadlock A9/A10`; [CAN bus](../car/can-bus.md#buses-and-where-the-radio-sits)), so the Convers+ colour screen between the instrument dials continues to display the audio menus, active source, and station/track text without raising missing-module warnings.

Every commercial aftermarket head-unit adapter warns that Convers+ audio integration is lost when the stock Ford radio is removed `[S, Celsus / InCarTec]`. The MK4-Wiki's aftermarket-radio guide lists "cooperation with the cluster (title display)" as a standard loss `[S, W` [pro und contra](https://mk4-wiki.denkdose.de/doku.php?id=artikel:zubehoer_radio_einbauen:pro_und_contra)`]`: as soon as the stock radio is unplugged or goes CAN-silent, all radio and audio menu entries vanish from the Convers+ screen `[S, W` [IPC loses radio](https://mk4-wiki.denkdose.de/doku.php?id=artikel:ipc:kombiinstrument_verliert_verbindung_zum_radio)`]` because those menus are gated by periodic presence broadcasts `[S, W` [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)`]`.

While Mondeo Mk4 CAN ID tables are public (Go4IT CAN-DB, MK4-Wiki, MicroHacker, and a 2012 S-Max capture; [CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)), no prior open-source project has replaced the 6000 CD head unit itself while keeping the Convers+ audio menus intact `[S]`, and presence payload bytes vary by vehicle configuration (for example on `0x4D0`). Our methodology is therefore a strict **capture → diff → replay** of this car's own stock radio frames.

## Hard safety rules

- Transmit **only frames recorded directly from this car's stock radio**, at their recorded periods and payload layouts, on **MM-CAN (`125 kbps`, `A9/A10`) only**—never on 500 kbps HS-CAN, and never using borrowed IDs from other vehicles or forums.
- Fit a hardware **kill-switch jumper** on the CAN transceiver's `TXD` (or enable) pin so pulling the jumper forces hardware listen-only mode immediately (on the Faceplate board this is `JP1` between ESP32 #2 and the `TCAN1043H-Q1` `TXD`, which has a `10 kΩ` pull-up, see [Faceplate board](../hardware/faceplate-board.md)).
- **Never transmit to a sleeping bus:** stop all CAN transmission within ~1 second after MM-CAN traffic ceases so `ESP32 #2` can never wake the IPC or BCM ([Power](../hardware/power.md#wake-and-sleep)).
- Keep the stock radio and Quadlock harness unmodified so the factory head unit can be plugged back in within minutes.
- Stop immediately on any new warning lamp, cluster message, or DTC, and log every frame transmitted.
- Never reprogram the instrument cluster, BCM/GEM, or any other vehicle module (read-only UDS/FORScan queries are fine; writes are forbidden).

## Expected radio message categories `[I]`

| Message category | Behavior to isolate in captures | Mondeo Mk4 community leads `[S]` ([CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)) |
|---|---|---|
| **Presence & network management** | Periodic frames that vanish when the radio is unplugged; OSEK ring participation | ACM 1 s periodic set (`0x1E9`, `0x2D5`, `0x2D8–0x2DC`, `0x2E3`, `0x4D0`); OSEK NM ring `0x50C` (`~300 ms`) |
| **Audio state** | Frames changing with power on/off, active source, mute, and volume | `0x2E3` (`0A` = on, `00` = off), `0x2D8` volume, `0x2D9` mute, `0x1E6` active source |
| **Multi-frame text (`ISO-TP`)** | Station/track strings split across first (`0x1N`) and consecutive (`0x2N`) frames, with cluster flow-control replies | `0x4C1`, `0x4B2/0x4B3`, `0x4C7`, `0x4B0`, `0x1E9` (8-char single-frame station name); cluster flow control on **`ID + 8`** |
| **Cluster-to-radio inputs** | Ignition state, dashboard illumination brightness, and cluster menu source selection | `0x285` (125 ms ignition), `0x287/0x289` (200 ms display/button brightness), `0x1F2/0x1EE` (source select) |

## Convers+ menu and text leads from related units

These external findings provide decoding context (`[S]`, never transmitted directly):
- **Presence bitfields** (FX nav unit on a Mondeo Mk4, [MH t=127](https://microhacker.denkdose.de/viewtopic.php?t=127&start=20)): `4D0 62 00 00 00` makes Radio and AUX visible in Convers+; `2E3 00` = off / `0A` = on; `4DB 15 05…` enables the Navigation menu; `4DE 22 00…` enables the Phone menu; `4DC 78 08…` enables the USB/AUX menu.
- **Text channels:** `0x1E9` carries an 8-character station name; `0x4C1` carries radiotext/navigation targets; `0x4B2/0x4B3` carry station list entries; `0x4C7` carries USB MP3 track titles; and `0x4B0` carries Bluetooth text `[S, MH t=127]`. Convers+ firmware disassembly shows an acceptance filter for `0x4B1, 0x4B3, 0x4C0, 0x4C1, 0x4C6, 0x4C7, 0x4D0, 0x4D2, 0x4D4, 0x4D5`, with `ID + 8` flow control (`0x4B0→0x4B8`, `0x4B1→0x4B9`, `0x4C3→0x4CB`, `0x4C6→0x4CE`, `0x4C7→0x4CF`) `[S,` [CB](https://github.com/andrzejogh/convers-bt-audio)`, ` [PB](https://pastebin.com/raw/J0ptY8nV)`]`.
- **Bluetooth vs MP3 track text quirk:** MicroHacker contributors report that Convers+ displays **no track title text when the active source is reported as Bluetooth audio, but does display track/album/artist text when the source is reported as MP3 (CD or USB)** `[S, MH t=127]`. In Stage F, `ESP32 #2` can therefore report Bluetooth `A2DP` playback using the stock radio's CD/MP3 source state frames so `AVRCP` track titles appear cleanly in the cluster.

## Capture and offline diff analysis

In Phase 3, the 17 ordered scenarios in [MM-CAN traffic capture](../steps/01e-y-harness-capture.md#capture-scenarios-ordered) are recorded with the stock radio fitted and diffed against the radio-unplugged baseline ([MM-CAN passive baseline](../steps/01d-can-listen.md)). Analysis scripts in `analysis/` extract the radio-origin IDs, transmission periods, state transitions, and ISO-TP text exchanges, which are then tabulated in the [CAN capture log](../logs/can-capture-log.md#decoded-ids).

## Staged verification gates

| Stage | Scope | Pass criterion | Phase |
|---|---|---|---|
| **Stage A** | Passive in-car capture of the stock radio across 17 scenarios | Complete table of radio-origin CAN IDs, periods, state bits, and text framing | [MM-CAN traffic capture](../steps/01e-y-harness-capture.md) |
| **Stage B** | Isolated two-ESP32 desk-bus rehearsal (second ESP32 plays the IPC cluster) | `ESP32 #2` reproduces the stock radio's traffic, handles `ID + 8` flow control, and sleeps within ~1 s of bus silence | [Bench faceplate and Bluetooth prototype](../steps/03-bench-emulation.md) |
| **Stage C** | In-car presence frames only (stock radio removed) | Convers+ audio menu remains present; zero warning lamps or new ELM327 DTCs | [In-car prototype integration](../steps/04-in-car-integration.md) |
| **Stage D** | Audio power and active-source state frames | Convers+ highlights the active audio source and tracks power on/off | [In-car prototype integration](../steps/04-in-car-integration.md) |
| **Stage E** | Static / test text frames with ISO-TP flow control | Text appears, scrolls, and clears cleanly on the Convers+ screen | [In-car prototype integration](../steps/04-in-car-integration.md) |
| **Stage F** | Live Bluetooth `AVRCP` metadata injected into cluster text frames | Track changes on the phone update both the red faceplate LCD and the Convers+ cluster display | [In-car prototype integration](../steps/04-in-car-integration.md) |
