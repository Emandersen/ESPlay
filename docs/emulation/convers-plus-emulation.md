# Convers+ emulation (fixed requirement F2)

[Index](../INDEX.md) · Runs alongside steps [1E](../steps/01e-y-harness-capture.md) to [4](../steps/04-in-car-integration.md) (see [Roadmap](../steps/roadmap.md)) · See also: [CAN bus](../car/can-bus.md) · [Sniffer spec](../firmware/can-sniffer-spec.md) · [CAN transceiver](../hardware/can-transceiver.md) · [CAN capture log](../logs/can-capture-log.md) · [Safety](../safety.md#can-bus)

## Goal

The ESP32 takes the stock radio's place as a node on **MM-CAN** (the radio's bus, 125 kbps, A9/A10; [CAN bus](../car/can-bus.md#buses-and-where-the-radio-sits)), so the Convers+ cluster screen shows what it showed with the stock radio (audio source, station/track text) and raises no "radio missing" warnings ([F2](../decisions.md#made)).

Every aftermarket vendor says Convers+ is **lost** when the radio is removed [S]. W's aftermarket-radio page lists "cooperation with the cluster (title display)" as a typical loss [S, W [pro und contra](https://mk4-wiki.denkdose.de/doku.php?id=artikel:zubehoer_radio_einbauen:pro_und_contra)]. With the radio removed or silent, all radio/navigation menu entries disappear from the cluster [S, W [IPC loses radio](https://mk4-wiki.denkdose.de/doku.php?id=artikel:ipc:kombiinstrument_verliert_verbindung_zum_radio)]; menus are driven by presence broadcasts [S, W [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq)].

Mondeo Mk4 ID **leads** are now public (Go4IT CAN-DB, mk4-wiki, MicroHacker, an S-Max capture; [CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)), but **no public project has replaced the radio (ACM) itself and kept the Convers+ audio menus working** [S, absence]. Payloads also differ per car (e.g. 0x4D0) [S]. So the method stays **capture → diff → replay** of this car's own frames.

## Rules

- Transmit **only recorded frames** from this car's stock radio, at recorded rates and layouts. **MM-CAN only** (the radio's bus), never HS-CAN. IDs from the lead tables are never transmitted.
- Hardware **kill-switch jumper** on transceiver TXD (or enable); pull it and the ESP32 is listen-only instantly.
- **Never transmit to a sleeping bus**: no frame after MM-CAN traffic has stopped, so the ESP32 cannot wake the car ([Power](../hardware/power.md#wake-and-sleep)).
- Stock radio ready to plug back in within minutes.
- Stop on any new lamp, message or fault. Log everything sent.
- Never reprogram the cluster, BCM/GEM or any module. No termination added. FORScan/UDS **reads** of the CCC (as-built) parameters are fine; writes are forbidden.

## What the radio probably sends [I]

| Message type | What to look for | Leads [S] ([CAN bus](../car/can-bus.md#mondeo-mk4-id-leads)) |
|---|---|---|
| Presence / network management | Periodic frames that stop when the radio is unplugged; sleep/wake behaviour | ACM 1 s set (0x1E9, 0x2D5, 0x2D8-0x2DC, 0x2E3, 0x4D0); NM ring 0x50C |
| Audio state | On/off, source, mute, volume changing with each action | 0x2E3 on/off, 0x2D8 volume, 0x2D9 mute, 0x1E6 source |
| Text | Station/track strings split across frames; first frame + consecutive frames + a flow-control frame from the cluster | 0x4C1, 0x4B2/0x4B3, 0x4C7, 0x4B0, 0x1E9; flow control on ID + 8 |
| Replies expected by the cluster | Frames the cluster sends right after a radio frame | ID + 8 replies (PB) |
| Inputs from the cluster/car | Ignition, dimming, menu source select | 0x285, 0x287/0x289, 0x1F2/0x1EE |
| Other | Clock, phone/BT status, chime requests, button consumption: unknown | 0x080 clock; 0x100 set-clock (a BCM write, out of scope) |

## Convers+ menu and text leads

All [S] as leads, from other cars or radios; **never transmit** them.

- **Presence semantics** (FX on a Mondeo, [MH t=127](https://microhacker.denkdose.de/viewtopic.php?t=127&start=20), ronald0001): `4D0 62 00 00 00` = Radio and AUX visible but not selectable; `2E3 00` off / `0A` on; `4DB 15 05…` = Navigation entry; `4DE 22 00…` = Telefon entry; `4DC 78 08…` = USB-AUX entry, "needs also any other id to be activated".
- **Text paths:** 0x1E9 = 8-char station name (FX/Travelpilot); 0x4C1 radiotext/nav targets; 0x4B2/0x4B3 station names; 0x4C7 USB MP3 titles (FL S&C); 0x4B0 BT [S, MH t=127]. Convers+ acceptance filter 4B1, 4B3, 4C0, 4C1, 4C6, 4C7, 4D0, 4D2, 4D4, 4D5; ISO-TP on 0x4C7 needs flow control [S, [CB](https://github.com/andrzejogh/convers-bt-audio)]. In the S-Max capture first frames are answered on **ID + 8** (0x4B0→0x4B8, 0x4B1→0x4B9, 0x4C3→0x4CB, 0x4C6→0x4CE) [S, [PB](https://pastebin.com/raw/J0ptY8nV)].
- **No Bluetooth track text:** DGAlexandru reports Convers+ shows **no track text for BT audio, only MP3 from CD/USB**; emulating "MP3 (CD or USB) mode" gives track/album/artist lines [S, MH t=127 (Mondeo/S-Max, 2020)]. This affects **stage F** (below).
- **CCC dependency:** menu availability also depends on the as-built CCC parameters (Bluetooth Handsfree, Microphone, Audio AUX input, Front Centre Mounted Display, …) [S, W [CCC audio/nav parameters](https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:ccc_audio_nav_parameter), W FAQ]. A FORScan **read** of these is useful; writing is forbidden.
- **Projects that emulated or injected:** ronald0001 (Raspberry Pi injecting station-name text, FX car, 2020, [video](https://youtu.be/tL-YkNvjr4w)); oscarboiro (Kuga Mk1 cluster text) [S, MH t=127]; CB (Convers+ firmware patch + 0x4C7 injection test) [S].
- **Dension Gateway (Ford):** a commercial box on the radio's CD-changer interface on a Mondeo 6000CD that shows ID3 text in the 6000CD's small red display **and** in the cluster [S, forum, [mk4-forum 8044](https://mk4-forum.denkdose.de/forum/thread/8044-cd-6000-mit-usb-adapter-von-ebay/) (Mondeo Mk4, 2012)]. The Mk4 CD changer is an MM-CAN node (CDDJ, 0x770) with analogue audio into the radio's AUX [S, W], so the Gateway most likely **emulates a CDDJ on MM-CAN** [I]. A second, independent route (keep the stock radio and pose as a CD changer); it does not fit the "gut the radio" plan, but it shows CDDJ-style emulation works [I].

Unknown: the minimum frame set that keeps the audio menu alive with a 6000CD; whether Convers+ needs NM ring membership (very likely [I]); what audio-source selection on the cluster pad does without 0x1F2 handling; the DTCs.

## Capture scenarios

Stage A, done in [step 1E](../steps/01e-y-harness-capture.md). **Deferred to a later milestone under the faceplate-first order ([F21](../decisions.md#made)):** the 2026-11-25 car session couldn't get a reliable A9/A10 tap, so this capture waits until the faceplate work is done and the tap is fixed (see [roadmap revised order](../steps/roadmap.md#revised-execution-order-owner-2026-11-25)); the method below is unchanged. Stock radio fitted, tap on A9/A10 (MM-CAN) with pins in the car-side Quadlock, listen-only, 125 kbps. One file per scenario, about 10 s idle before and after, mark every action, Convers+ filmed in sync.

The ordered list (17 scenarios, from bus wake-up through ignition states, crank, the 1-hour mode, volume, every source, text, every button, Convers+ menus, dimmer, chimes, reverse, sleep and the radio-unplugged run) is kept in one place: [step 1E capture scenarios](../steps/01e-y-harness-capture.md#capture-scenarios-ordered). The radio-unplugged repeats are in [step 1D](../steps/01d-can-listen.md#capture-scenarios-radio-unplugged). It replaces the earlier 13-item list here (2026-11-25); every earlier item is in it.

Frames that vanish when the radio is unplugged are the radio's own [I].

## Analysis

Sort by ID and rate; diff each scenario against idle; find multi-frame patterns (ISO-TP: first byte 0x1N = first frame, 0x2N = consecutive, 0x30 = flow control [U, general ISO-TP]; replies on ID + 8 per PB [S]); look for ASCII in payloads (station names). Compare against the [Mondeo Mk4 ID leads](../car/can-bus.md#mondeo-mk4-id-leads). Output: a table of radio-origin IDs with rate, payload layout and meaning, each marked observed or inferred. Scripts and raw output go in `analysis/` (for example `analysis/radio_ids.md`); the result table is copied into the [CAN capture log](../logs/can-capture-log.md#decoded-ids) so the docs stay the source of truth.

## Staged gates

| Stage | What | Pass criterion | Where |
|---|---|---|---|
| A | Passive capture | Table of radio-origin IDs, rates, text layout | [Step 1E](../steps/01e-y-harness-capture.md) |
| B | Bench rehearsal: second ESP32 plays the cluster on a bench bus (two transceivers, 120 Ω at each end); replay captured frames | Code reproduces the captured traffic and handles flow control | [Step 3](../steps/03-bench-emulation.md) |
| C | In car, presence only: stock radio removed, ESP32 sends only presence/idle frames on MM-CAN | No new lamp or message, no new stored faults on an ELM327 read | [Step 4](../steps/04-in-car-integration.md) |
| D | Audio state: add source and on/off | Convers+ shows the right source | [Step 4](../steps/04-in-car-integration.md) |
| E | Text with flow control | Text appears, scrolls and clears correctly | [Step 4](../steps/04-in-car-integration.md) |
| F | Live data: Bluetooth metadata into text frames | Track changes show on the cluster | [Step 4](../steps/04-in-car-integration.md) |

**Stage F limitation [S, MH t=127]:** Convers+ reportedly shows **no track text for a BT audio source**, only for MP3 from CD/USB. Stage F therefore probably has to present Bluetooth music as an "MP3 (CD or USB)" source to get track/album/artist lines [I]. Whether that is possible from captures of a 6000CD (which may never send the USB/MP3 frames) is unknown; if not, stage F may be limited to station-name-style text (0x1E9) [I]. Feeds into D5.

How far this gets is decision D5 ([Decisions](../decisions.md#open)).

## Fallback results (reduced, not the goal)

Presence-only (cluster quiet, no text), source display without text, or static text. Stages C and D are a useful interim state while E is worked on.
