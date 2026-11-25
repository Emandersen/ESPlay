# CAN bus

[Index](../INDEX.md) · See also: [Quadlock pinout](quadlock-pinout.md) · [Convers+ emulation](../emulation/convers-plus-emulation.md) · [CAN transceiver](../hardware/can-transceiver.md) · [Sniffer spec](../firmware/can-sniffer-spec.md) · [CAN capture log](../logs/can-capture-log.md)

> **Safety:** listen only until emulation stage C. Never transmit on HS-CAN. No extra 120 Ω terminator. **Every ID on this page is a lead: never transmit any of them** ([ADMIN_RULES](../../ADMIN_RULES.md) 4). Full rules: [Safety](../safety.md#can-bus).

## Buses and where the radio sits

**The radio (ACM) is on MM-CAN, not MS-CAN** [S, community]. Both run at 125 kbps, so the hardware is the same, but they are different wires and carry different traffic:
- W's bus diagram ("CAN-Bus / LIN-Bus overview, Ford Mondeo MK4 (2007-2014)", v30.08.2017) puts the ACM (radio/nav), CDDJ (CD changer) and SRM (BT "Sound & Connect") on **"MM MS-CAN" (125 kbit/s)**, with only the IPC (cluster) as gateway node on that bus [S, W [CAN schema](https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:mk4_can-bus_schema)].
- W's module table lists the ACM (UDS 0x727) under MM-CAN, next to IPC 0x720, CDDJ 0x770, SRM 0x772 [S, W [modules](https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:mk4_can-bus_modules)].
- "Each CAN module is only ever connected to one bus"; the gateways are the IPC and BCM [S, W [komponenten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:komponenten)].
- The A9/A10 colours BU/GY + VT/GY are the MM-CAN colours [S, W] ([Quadlock pinout](quadlock-pinout.md#block-a-16-pins-black)).

The 2007.5 workshop manual (S8) treats MS and MM as one low-speed network, which explains the older "MS-CAN" wording; it does not change what is electrically on A9/A10 [I].

| Bus | Speed | Contents | Terminators | OBD pins | Wire colours (W) |
|---|---|---|---|---|---|
| HS-CAN | 500 kbps | PCM, steering wheel module, engine-bay modules, GEM/BCM link [S, S8] | 120 Ω in GEM and PCM [S, S8] | 6 / 14 [S] | WH/BU, WH |
| MS-CAN | 125 kbps | PAM, EATC, RCM, DDM/PDM, KVM, TRM, AHCM, DSM, IPC, BCM [S, W schema]. (S8 also listed "cluster, audio unit, CD changer, BT/voice, RSE, nav" here, treating MS+MM as one) | S8: 120 Ω in GEM and cluster [S] | 3 (+) / 11 (−) [S] [pinouts.ru](https://pinouts.ru/reports/ford_obd_2.shtml), [FORScan](https://forum.forscan.org/viewtopic.php?p=4) | GY/OG, VT/OG |
| **MM-CAN** | 125 kbps, 11-bit, CAN 2.0A | **ACM (radio)**, CDDJ, SRM/BT module, DAB module (FL, MCA only), PSS amp; IPC as gateway [S, W] | W schema: drawn **only at the IPC** (two bars; the IPC sits at both ends of the drawn loop); the ACM has none [S, W schema image]. Meaning [I]: **the cluster holds both MM-CAN terminators**. Expect ~60 Ω across A9/A10 with the car off | **1 (H) / 8 (L)** [S, community lead: W [komponenten](https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:komponenten); [CB](https://github.com/andrzejogh/convers-bt-audio) docs/TESTING.md]; unfiltered at the port [S, W] | **BU/GY, VT/GY** |
| LIN | ~20 kbps | Doors, switches, light/rain sensor, wipers, headlamps, alternator, TPMS, gear lever, horn/alarm; BCM LIN 1 to the steering-wheel module [S] | none | — | — |

Gateways: **IPC = MS↔MM**, **BCM = HS↔MS** [S, W]. So the ESP32's TWAI on A9/A10 sees only what the IPC gateways onto MM-CAN; the BCM's MS-CAN ignition frame 0x048 is not directly on that bus, and the radio gets MM **0x285** instead [S/I]. The terminator location differs between S8 (GEM + cluster) and W (IPC only on MM-CAN): recorded as [K10](../open-questions.md#conflicts-between-sources). Either way **the radio has no terminator** [S], so the ESP32 replacing it must not add one.

Expected bus readings [I]: about 60 Ω between CAN-H and CAN-L with the car unpowered (two 120 Ω in parallel); about 2.5 V each to ground at rest on a live bus. A DMM averages a live bus: CAN-H a little above and CAN-L a little below 2.5 V while traffic flows; recessive ≈ 2.5 V each [I]. The bus uses the two-wire ISO 11898-2 physical layer, consistent with the 120 Ω terminators [I]; the SN65HVD230 is an ISO 11898-2 part [S].

**OBD port (reference only):** MM-CAN is reported on OBD pins 1/8 [S, community lead; U on this car]. It is **not used as a tap** (owner, 2026-11-25): the tap is at the radio, A9/A10. A basic ELM327 clone may not see MS/MM modules.

**Second MM-CAN access point: the CD-changer plug** (boot, if wired): pin 1 MM_CAN_H (BU-GY), pin 7 MM_CAN_L (VT-GY), pin 3 GND, pin 9 +12 V (FC5 7.5 A), pins 5/6/11/12 stereo to the radio's AUX inputs [S, W [CD-changer plug](https://mk4-wiki.denkdose.de/doku.php?id=artikel:cd-wechsler:pinout_cd-changer_plug)]. Whether this car has the plug wired: unknown.

### Where the radio connects

A9 = MM-CAN H, A10 = MM-CAN L on the Quadlock [S, W + vendors + forums; U here]. **This is the tap point** (owner, 2026-11-25): pins poked into the car-side Quadlock at A9/A10, radio unplugged ([step 1D](../steps/01d-can-listen.md#wiring)) or connected ([step 1E](../steps/01e-y-harness-capture.md#setup), [K23](../open-questions.md#conflicts-between-sources)). Block A uses 2.8 mm sockets: pins that fit snugly without forcing, don't spread the socket. Bus identity check before recording: 0x285 every 125 ms and 0x287/0x289 every 200 ms = MM-CAN; **0x048 seen = MS-CAN, not MM-CAN** ([step 1D](../steps/01d-can-listen.md#confirm-the-bus-and-bitrate-listen-only-safe)).

## Mondeo Mk4 ID leads

A public **Mondeo Mk4 CAN table does exist** (the old docs said none did: corrected). Sources: **DB** = Go4IT Mondeo Mk4 FL CAN-DB (Google Sheet, CSV export) [DB](https://docs.google.com/spreadsheets/d/1MteFN0uow6brxCmZHlmiuFmBlM9Md6O85eT2f1Sy9wk); **W** = mk4-wiki pages; **PB** = an in-car MM-CAN capture from a **2012 S-Max** with Convers+, Blaupunkt MCA and a BT module, 3 307 frames [PB](https://pastebin.com/raw/J0ptY8nV); **GR** = bench reverse-engineering of a **Galaxy Mk3 6000CD** [GR](https://github.com/gorevyoneticisi/ford-6000cd-tms470-unlock-research); **MH** = MicroHacker forum [MH t=127](https://microhacker.denkdose.de/viewtopic.php?t=127&start=20); **CB** = Convers+ firmware RE [CB](https://github.com/andrzejogh/convers-bt-audio). See [Sources](../reference/sources.md#mondeo-mk4-community-sources-key-w-and-others).

**These are leads only. Never transmit any of them.** Only frames captured from **this** car may ever be replayed, only on MM-CAN, only from stage C ([Safety](../safety.md#can-bus)). Rates in PB were checked by frame counts [S, research count].

### Confirmed radio control IDs (Fiesta Mk5 / Mondeo Mk4 alignment)

[S, GitHub: roncapat/Ford-Fiesta-MK5-MS-CAN-bus & andrzejogh/convers-bt-audio]:
- **0x2D5** (MM-CAN, radio→): radio mode / seek buttons; byte 2 contains button state (Fiesta 6000CD matches Mondeo table row 55, confirming this is radio-state, not SWC)
- **0x2D8** (MM-CAN, radio→): radio volume; byte 2 = volume_raw, formula: real volume = volume_raw / 8 (matches Mondeo periodic set, row 55)
- **0x4B1** (MM-CAN, radio→IPC): Convers+ audio metadata, ISO-TP format [field][source][01][01][text]; source byte: 0x12 (Bluetooth), also carries USB and CD metadata (Mondeo Mk4 facelift + S-Max verified)

### Network Management (keep-alive ring)

[S, ElectroTech forum & GitHub captures]:
- **0x500–0x5FF range:** modules transmit in this range every 100–200 ms to keep the bus awake; silence >200 ms in this range → modules sleep
- **0x50C:** ACM (radio) network management node (matches Mondeo table row 59, OSEK ring)
- **Bench wake (isolated desk bus only, [F19](../decisions.md#made)):** Send 0x50C or other NM frame every 100 ms to keep the radio awake while testing

| ID (bus) | Dir | Meaning | Rate | Source and car |
|---|---|---|---|---|
| **0x285** (MM) | IPC→radio | **Ignition / radio enable.** DLC 3; `60 00 00` = Z2 (ignition on); mask bit 5 of D0 = "radio on". The ACC (Z1) value is unpublished | 125 ms | [S] W [zuendplus_erzeugen](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/zuendplus_erzeugen) (Mondeo); PB 206 frames, all `60 00 00` (S-Max) |
| 0x048 (**MS**, not MM) | BCM→all | Ignition state in D4: 0x21 Z0, 0x24 Z1 ACC, 0x26 Z2, 0x27 Z3 running/crank | ~60 ms (DB) | [S] W can_zuendungs_status (Mondeo/S-Max/Galaxy; full URL not recorded); bench use MH t=134 |
| **0x287** (MM) | IPC→radio | **Display backlight**, 16-bit LE, 0x0002 off … 0x03FF max, **0x0000 = full (lights off)**. Byte position conflicts: W says "3rd and 4th byte from the left" (D2-D3); PB payload `03 FC 03 00 03 FC 00 00` fits D1-D2 better ([K12](../open-questions.md#conflicts-between-sources)) | 200 ms | [S] W [radio_satnav_brightness](https://mk4-wiki.denkdose.de/artikel/can-bus/kommunikationen/radio_satnav_brightness) (Mondeo); PB |
| **0x289** (MM) | IPC→radio | **Key/LED brightness**, same encoding, 0x0000 = off | 200 ms | [S] W (Mondeo); PB all zeros (daylight?) |
| 0x080 (all buses) | BCM | Date/time YY MM DD HH MM SS 00 00 | 1 s (W) / 250 ms (DB) | [S] W datum_uhrzeit (Mondeo; full URL not recorded); PB |
| 0x100 (MS, via IPC from the radio) | radio→BCM | Set clock: sent twice, D1 = 01 then 00; the BCM accepts it without a lock. **A write to the BCM: out of scope unless the owner decides** | event | [S] W datum_uhrzeit (Mondeo) |
| 0x433 (MM, gatewayed) | IPC | Reverse gear D4.1, headlights D4.7 | 100 ms | [S] DB (Mondeo FL); PB |
| 0x201 (MM) | IPC | Unlabelled; on MS the speed is 0x084/0x08B. Speed on MM unconfirmed [U] | 100 ms | [S] DB |
| 0x400 / 0x405 (MM) | BCM via IPC | CCC (as-built) multiplex / VIN + odometer | 250 ms | [S] DB |
| 0x1F2, 0x1EE (MM) | IPC→radio | Source select from the Convers+ menu (radio / AUX-USB / BT / line-in; DAB) | event | [S] DB (Mondeo FL MCA); not in PB |
| 0x1EC (MM) | ? | `00 42` / `00 22` → `00 00` before a track change (skip?) | event | [S] PB (S-Max) only |
| **Radio (ACM) periodic set** 0x1E9, 0x2D5, 0x2D8, 0x2D9, 0x2DA, 0x2DB, 0x2DC, 0x2E3, 0x4D0 + NM 0x50C | radio→ | Presence / state. 0x2E3 `0A` = on; 0x2D8 volume; 0x2D9 mute; 0x1E9 = 8-char station name | 1 s | [S] GR bench (Galaxy 6000CD), matches DB ACM rows (Mondeo FL) and PB (S-Max MCA) |
| 0x1E6 (MM) | radio→IPC | Active source (`00 0C E8 xx 00` = on) | 1 s | [S] DB, PB (`00 0C E8 DB 00`); not seen from the GR bench 6000CD |
| 0x4D0 | radio→ | "Satnav/radio connected": Radio + AUX visible in Convers+ but not selectable alone. **Bytes differ per car** (PB `52 94 4A 20`, DB `62 94 CC 20`) | 1 s | [S] MH t=127 (FX), DB, PB |
| 0x4DB / 0x4DC / 0x4DE | radio→ | Show Navigation / USB-AUX / Telefon in the Convers+ list (0x4DB nav-only) | 1 s | [S] MH t=127 (FX) |
| **NM ring 0x500 + node** | all | OSEK-style ring: 0x50C (ACM, node 0x0C), 0x50F (BT ≈ 0x0F), 0x511 (IPC 0x11); D0 = successor | ~300 ms | [S] PB (S-Max): `50C 0F 02 08`, `50F 11 12/02 …`, `511 0C 02 20 …`; interpretation [I] |
| 0x4C1 / 0x4B2 / 0x4B3 / 0x4C7 / 0x4B0 / 0x4C3 / 0x4C6 | radio/SRM→IPC | Text, ISO-TP: radiotext + nav targets (4C1), station names (4B2/4B3), USB MP3 titles (4C7), BT (4B0), phone (4C3/4C6). In PB first frames are answered on **ID + 8** (0x4B0→0x4B8, 0x4B1→0x4B9, 0x4C3→0x4CB, 0x4C6→0x4CE) | event | [S] MH t=127 (Go4IT, Mondeo FL MCA); CB; PB |
| UDS | | ACM 0x727/0x72F; IPC 0x720 on MM and MS; CDDJ 0x770; SRM 0x772. **Reads only** (no writes, ADMIN_RULES 4) | — | [S] W modules; GR |
| Steering-wheel audio keys | **not CAN** | Resistor ladder on Quadlock B6/B8 straight to the radio | — | [S] W ([Quadlock pinout](quadlock-pinout.md#block-b-12-pins--xy-black)) |
| Vehicle speed | CAN only | "vehicle speed also comes over CAN in the Mondeo"; no wire | — | [S] W [zubehoer funktion](https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion) |

Convers+ acceptance filter (from the firmware RE): 4B1, 4B3, 4C0, 4C1, 4C6, 4C7, 4D0, 4D2, 4D4, 4D5; ISO-TP on 0x4C7 needs flow control [S, CB]. More on menus and text: [Convers+ emulation](../emulation/convers-plus-emulation.md#convers-menu-and-text-leads).

## Fiesta and other-Ford leads (do not match the Mondeo)

The IDs the docs listed before came from other Fords. **Several collide with different meanings on the Mondeo Mk4** [S, per W/DB/GR/PB above]. Keep them only for pattern recognition; for the Mondeo use the table above. Sources: [CAN on other Fords](../reference/sources.md#can-on-other-fords-leads-only).

| ID | Meaning on source car | Source | On the Mondeo Mk4 |
|---|---|---|---|
| 0x2D5 | Steering-wheel buttons, byte 2: Mode 0x10, Seek up 0x40, Seek down 0x80 | Fiesta Mk5 MS-CAN | **Does not match:** a periodic ACM (radio) frame; SWC are a B6/B8 ladder |
| 0x201 | Speed (byte 5, km/h = value/100); RPM on HS in other sheets | Fiesta Mk5; Mustang | Unlabelled IPC frame on MM; speed unconfirmed [U] |
| 0x285 | Key position, (byte1 & 0x30) >> 4 | Fiesta Mk5 | **Does not match:** IPC→ACM ignition/radio-enable frame on MM |
| 0x265 | Turn indicators (D0: 0x20 left, 0x40 right) | Fiesta 2008 | not checked |
| 0x433 | Doors / handbrake / reverse | Mk3 bench, Mazda3 | Reverse D4.1, headlights D4.7 (DB) |
| 0x2A0 / 0x2A1 | Backlight / dimmer | Fiesta | **Does not match:** Mondeo dimming is 0x287/0x289 |
| 0x4C0 | Radio text to cluster (ISO-TP multi-frame) | Fiesta Mk5 | In the Convers+ acceptance list, but observed Mondeo text IDs are 0x4C1/0x4C7/0x4B1/0x4B3 |
| 0x4C8 | Flow-control reply from cluster | Fiesta Mk5 | Would be the ID + 8 reply to 0x4C0 under the PB pattern [I]; not observed |
| 0x1E9 | Station name | Fiesta Mk5 | Matches: 8-char station name (GR, DB) |
| 0x420 / 0x430 | Odometer/clutch; cluster 10 Hz message | Mustang, Mazda3 | not checked |
| 0x500-0x5FF | Network management (guess, low reliability) | electro-tech-online | Narrower on the Mondeo: OSEK ring at 0x500 + node (PB) |

The Fiesta Mk5 author tapped CAN at the radio's Quadlock at 125 kbps with no extra terminator, the same method as this project [S].

## Controller notes (ESP32 TWAI)

- Listen-only mode: the node "only receives and does not transmit any dominant bits, including ACK and error frames" [S] [ESP-IDF TWAI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/twai.html).
- One TWAI controller, classic CAN only; CAN FD frames are seen as errors [S] (ESP-IDF docs, soc_caps).
- Errata on rev v3.0 (this chip) [S] [ESP32 errata](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/):
  - 3.13.5: a bit/stuff error in a frame can corrupt the next frame's data. ESP-IDF fix = peripheral reset (`CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID`, default y), no transmission. The errata's alternative **"dummy frame" workaround transmits: never use it on the car** ([Safety](../safety.md#can-bus)).
  - 3.13.11: RX FIFO overrun with ≥ 64 messages becomes unrecoverable; auto-worked-around in ESP-IDF ≥ v4.3.
  - Listen-only dominant bits: in listen-only the classic ESP32 can still send dominant error-frame bits unless `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM` is on. The workaround writes REC = 128 before leaving reset (error-passive: recessive bits only); TEC/REC stay frozen in listen-only, and the errata-reset path saves and restores REC, so the protection survives those resets [S, ESP-IDF v5.5 `components/driver/twai/Kconfig.twai`, `components/hal/twai_hal_v1.c`].
- In listen-only the legacy driver reports **`rx_error_counter = 0` by design**, so `rx_err` is not a health signal; watch the bus error count (`bus_err`) and `state` [S, ESP-IDF v5.5.2 `components/driver/twai/twai.c`] ([Sniffer spec](../firmware/can-sniffer-spec.md#hard-requirements)).

## Decoded IDs on this car

None yet. When [step 1D](../steps/01d-can-listen.md) and [1E](../steps/01e-y-harness-capture.md) produce results, the table lives in the [CAN capture log](../logs/can-capture-log.md#decoded-ids).

Unknown until captured on this car: the 0x285 ACC (Z1) value; the 0x287 byte order; this car's ACM frame set and byte values; whether a 6000CD sends 0x1E6; NM ring timings and successor (no BT module → probably 0x0C ↔ 0x11 [I]); whether 0x1F2 is used with a 6000CD; which DTCs appear with the radio unplugged (the IPC probably stores U0184 "lost communication with radio" [I, generic OBD meaning, no Mondeo source]).

## What the stock radio probably sends [I]

Presence / network management (periodic, plus the NM ring), audio state (on/off, source, mute, volume), text (ISO-TP multi-frame with cluster flow control on ID + 8), possibly clock, phone status, chime requests. Full plan in [Convers+ emulation](../emulation/convers-plus-emulation.md).

## Sleep and wake

- **The IPC controls the radio's on/off over MM-CAN** (0x285). After the IPC wakes (door opened) it has a **15-minute timeout**; if the ignition is not switched on it sleeps, **the MM-CAN messages stop, and the radio switches off**. Switched on again without ignition, the radio stays on for **1 h** [S, W [FAQ](https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq), [IPC loses radio](https://mk4-wiki.denkdose.de/doku.php?id=artikel:ipc:kombiinstrument_verliert_verbindung_zum_radio)].
- The Galaxy 6000CD on the bench is silent until it sees bus traffic and sleeps about 1 s after the bus goes silent [S, GR].
- The **BCM** draws **6 mA in deep sleep** (no CAN or LIN traffic), 240 mA awake with ignition on, and **wakes on any message on HS- or MS-CAN** [S, W [BCM Stromverbrauch](https://mk4-wiki.denkdose.de/artikel/bcm/stromverbrauch)].
- **ESP32 consequences [I]:** treat "MM-CAN messages stop" (and 0x285 going off) as the power-off cue; go silent within about 1 s of bus silence; **never transmit to a sleeping bus** (a frame from the ESP32 could wake the IPC, and through it the rest of the car). Details in [Power](../hardware/power.md#wake-and-sleep).
- Bench wake (desk bus only, [F19](../decisions.md#made), never the car): on MS-CAN, sending 0x048 with D4 = 0x26/0x27 every 200 ms-1 s wakes an IPC (MH t=134).
