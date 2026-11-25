# Sources

[Index](../INDEX.md) · See also: [Working conventions](../conventions.md#evidence-labels) (evidence labels)

All links used in the project. Keys (H, F, S8, S9/S10; W, MH, DB, PB, GR, CB) are used in other docs.

## Car wiring and radio

| Key | Source | What it gave |
|---|---|---|
| H | havenbuilt Quadlock tables (2010 Galaxy, colours, author flags guesses): https://havenbuilt.blogspot.com/2021/12/ford-mondeo-2012-wiring-diagram.html | Pin functions + Galaxy colours |
| F | Ford Owners Club 97915 (2011 Focus): https://www.fordownersclub.com/forums/topic/97915-need-help-with-stereo-2011-focus/ | Pin functions |
| S8 | Ford Mondeo 2007.5 workshop manual 418-00 (third-party mirror): https://workshop-manuals.com/ford/mondeo_2007.5_02.2007/mechanical_repairs/4_electrical/418_electrical_distribution/418-00_module_communications_network/description_and_operation/communications_network/ | Buses, speeds, nodes, terminators. Treats MS and MM as one low-speed network; the radio's own bus is MM-CAN per W ([K10](../open-questions.md#conflicts-between-sources)) |
| S9/S10 | acv GmbH interface manuals: https://shop.acvgmbh.de/content/sunaddons/flextor/_upload/78/7478/0.pdf, https://shop.acvgmbh.de/content/sunaddons/flextor/_upload/58/158/0.pdf | CAN pins 9/10, KL15/KL58 analogue on some Fords, 17-pin exclusion |
| | pinouts.ru 6000CD: https://pinouts.ru/Car-Stereo-Ford-Volvo/ford6000_cd.shtml | Four speaker pairs, CAN on Quadlock |
| | FOC threads 100271, 83169, 51270, 10958, 105980, 109880, 87644, 24270 (https://www.fordownersclub.com/forums/topic/<id>-...) | Radio wiring, SWC, speed, aux, ignition tap, BT module location, aerial amp, Convers+ swap |
| | Fuse list (not tied to year): https://fuseandrelay.com/?p=5927 | F6/F21/F43, FC9/FC10 amp fuses. **Superseded** by the mk4-wiki FL fuse tables (below): F6 is not audio, F43 is DAB/BVC, BCM F21 15 A is the radio fuse |
| | Radio removal and code: https://fordbook.ru/en/mondeo/4/electrics/appliances/snyatie-i-ustanovka-avtomagnitoly | Removal, code after power loss |
| | Radio code (community, 2026-11-25): https://www.ecoustics.com/electronics/forum/car-audio/707182.html, https://www.honestjohn.co.uk/askhj/answer/68860/where-can-i-obtain-the-radio-code-for-my-ford-mondeo-, https://www.onlineradiocodes.co.uk/ford-6000-cd-radio-codes, https://getjerry.com/car-repair/ford-radio-code | Keycode card with the owner's manual; 6000CD serial M/V + 6 digits on the casing label; serial on screen (hold 6 + press 2); dealer gives code from serial + VIN. Ford's own radio-code page redirected and could not be read |
| | Celsus ICE Mondeo Mk4: https://celsusice.co.uk/what-fits-my-car/ford/mondeo-mk-4-2007-2015; ISO lead: https://celsusice.co.uk/iso-ford-quadlock | Convers+ lost without radio; plugs vary |
| | InCarTec Mondeo Mk4: https://www.incartec.co.uk/Ford/Mondeo-Mk4; 29-754-CAN: https://incartec.co.uk/product/Ford-Mondeo-quadlock-steering-wheel-interface-antenna-turnon-CAN-IGNITION-29-754-CAN; 25-514 PDF: https://www.brl.se/bilder/artiklar/pdf/400PC25514.pdf | CAN-derived ignition/illumination/SWC leads exist |
| | Connects2 CTSFO011 / CT-QUAD-CAN (install PDFs not fetchable) | CAN interfaces for Mondeo |
| | Radio MCU (TMS470 / NEC 70F3357): https://obdexpress.co.uk/service/obdstar-mt200-reads-and-modifies-ford-vehicle-radio-codes-tms470-nec70f3357.html | Main board MCUs on related radios |
| | Visteon schematics not released: https://forum.electronicwerkstatt.de/phpBB/topic112433_f22_bxtopic_timexDESC_by1_bz0_bs0.html | Faceplate gap |
| | elektrotanya "ford_6000cd_sch.rar" (not opened): https://elektrotanya.com/ford_6000cd_sch.rar/download.html | Possible schematic |

## Mondeo Mk4 community sources (key W and others)

**W** = MK4-Wiki (mk4-wiki.denkdose.de, German, Mondeo Mk4 only, vFL and FL pages; Go4IT / go4it / wikiadmin author family). Its tables quote Ford wiring-diagram names, so the author probably worked from Ford EWD/ETIS [I]; still a community source, and the pages are not independent of each other: **[S, community]**. Pages fetched 2026-11-24. **Every CAN ID from these sources is a lead only: never transmit it** (ADMIN_RULES 4).

| Key / page | URL | What it gave |
|---|---|---|
| W quadlock | https://mk4-wiki.denkdose.de/artikel/audio_navigation/quadlock | Mk4 Quadlock pinout with FL colours, populated pins, connector and terminal part numbers |
| W BCM C3 FL | https://mk4-wiki.denkdose.de/artikel/bcm/pinbelegung_c3_fl | A13 "RADIO ANTITHEFT IN" (C1BP02-C 15), A15 "AUDIO 30 FEED" (C1BP02-C 65), SW ILLUMINATION (54), BATT SAVER (63) |
| W BCM fuses FL | https://mk4-wiki.denkdose.de/artikel/bcm/sicherungen_fl | F21 15 A radio supply |
| W engine-bay fuses FL | https://mk4-wiki.denkdose.de/artikel/sicherungen/motorraum_fl | BJB F21 30 A, F43 15 A (DAB/BVC), F17/F18, F41 |
| W rear fuses FL / PSS fuses | https://mk4-wiki.denkdose.de/artikel/sicherungen/fl, https://mk4-wiki.denkdose.de/artikel/premium_sound_system/sicherungen | FC9 20 A PSS amp, FC10 10 A Sony, FC5 7.5 A CD changer |
| W S&C pinout / module / components | https://mk4-wiki.denkdose.de/artikel/sound_connect/pinout_srm, https://mk4-wiki.denkdose.de/artikel/sound_connect/sc_modul, https://mk4-wiki.denkdose.de/artikel/sound_connect/komponenten, https://mk4-wiki.denkdose.de/doku.php?id=artikel:sound_connect:varianten | C2MM01 pins, shared F21 feed, G2D114, module location (in front of the passenger airbag), USB only with S&C, generations |
| W aftermarket radio | https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/funktion, https://mk4-wiki.denkdose.de/artikel/zubehoer_radio_einbauen/zuendplus_erzeugen, https://mk4-wiki.denkdose.de/doku.php?id=artikel:zubehoer_radio_einbauen:pro_und_contra | Pin 16 not populated, lighting/speed over CAN, 0x285 ignition frame, C21 pin 17 ignition tap, Convers+ title display lost |
| W C21 / C23-AB / C23-CD | https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c21_fl, https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-ab_fl, https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/c23-cd_fl | Ignition tap pin; floor connectors, speaker colours/gauges, GN-VT antenna-amp feed |
| W connectors | https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/bezugsquellen_steckverbinder, https://mk4-wiki.denkdose.de/artikel/leitungsquerschnitte/start | Where to buy pins/housings; ≤ 5 A/mm² rule |
| W brightness | https://mk4-wiki.denkdose.de/artikel/can-bus/kommunikationen/radio_satnav_brightness | 0x287 / 0x289 dimming frames |
| W FAQ / kombinationsmatrix | https://mk4-wiki.denkdose.de/artikel/audio_navigation/faq, https://mk4-wiki.denkdose.de/artikel/audio_navigation/kombinationsmatrix | 15 min / 1 h radio timeouts, CAN-only lighting from mid-2008, oval = Mondeo, cages vary |
| W BCM current / function | https://mk4-wiki.denkdose.de/artikel/bcm/stromverbrauch, https://mk4-wiki.denkdose.de/artikel/bcm/funktion | BCM 6 mA deep sleep, wakes on any HS/MS frame; BCM reads the reverse switch |
| W power supply | https://mk4-wiki.denkdose.de/artikel/stromversorgung/start | "Abschaltplus", illumination wire alternative |
| W DAB | https://mk4-wiki.denkdose.de/artikel/dab/funktion, https://mk4-wiki.denkdose.de/artikel/dab/komponenten, https://mk4-wiki.denkdose.de/artikel/dab/dab_pinout, https://mk4-wiki.denkdose.de/artikel/dab/dab_antennen_isolator | DAB fitment (MCA only from MY2012), A15 feed doubts, antenna isolator power |
| W speakers / diagnosis | https://mk4-wiki.denkdose.de/artikel/audio_navigation/lautsprechersysteme, https://mk4-wiki.denkdose.de/artikel/audio_navigation/diagnose_radio_kein_ton | Speaker fits, 4 Ω 25 W 165 mm parts, 3-6 Ω check, amp-chip diagnostics |
| W PSS | https://mk4-wiki.denkdose.de/artikel/premium_sound_system/komponenten, https://mk4-wiki.denkdose.de/artikel/premium_sound_system/amplifier, https://mk4-wiki.denkdose.de/artikel/premium_sound_system/amplifier_pinout, https://mk4-wiki.denkdose.de/artikel/premium_sound_system/premium_sound_system_nachruesten_fl, https://mk4-wiki.denkdose.de/artikel/audio_navigation/sony_pss_pinout | PSS amp part, location (under the light switch), pinout; tweeter wiring; A-block insert removal |
| W audio components | https://mk4-wiki.denkdose.de/artikel/audio_navigation/komponenten | Speakers wired directly to the radio on non-PSS cars |
| W antenna | https://mk4-wiki.denkdose.de/artikel/audio_navigation/fakra_stecker, https://mk4-wiki.denkdose.de/artikel/kabelbaeume_steckverbinder/fakra, https://mk4-wiki.denkdose.de/artikel/antennendiversitaet/start, https://mk4-wiki.denkdose.de/artikel/radio_sony/unterschiede_vfl_fl_geraete | FAKRA colours and roles, window antennas, diversity |
| W SWC / wheel keys | https://mk4-wiki.denkdose.de/artikel/audio_navigation/lenkradfernbedienung, https://mk4-wiki.denkdose.de/artikel/lenkrad/lenkradtasten | B6/B8 ladder values; right pad to the IPC |
| W loop plug / glovebox | https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:loop_pinbelegung_ba, https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:loop_pinbelegung_cb, https://mk4-wiki.denkdose.de/artikel/audio_navigation/loop_position, https://mk4-wiki.denkdose.de/artikel/handschuhfach/komponenten | Mic and AUX routing, loop plug location, airbag-deactivation connector |
| W reverse camera | https://mk4-wiki.denkdose.de/artikel/rueckfahrkamera/funktion | Reverse on MS-CAN, forwarded to MM |
| W release keys | https://mk4-wiki.denkdose.de/artikel/audio_navigation/entriegelungsschluessel | 4 release keys, same for all Ford radios |
| W CAN bus | https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:mk4_can-bus_schema, https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:mk4_can-bus_modules, https://mk4-wiki.denkdose.de/doku.php?id=artikel:can-bus:komponenten | Radio on MM-CAN, IPC gateway and terminators, OBD 1/8, wire colours, UDS addresses |
| W CD changer | https://mk4-wiki.denkdose.de/doku.php?id=artikel:cd-wechsler:pinout_cd-changer_plug | Second MM-CAN access point in the boot |
| W IPC loses radio | https://mk4-wiki.denkdose.de/doku.php?id=artikel:ipc:kombiinstrument_verliert_verbindung_zum_radio | Menus vanish without the radio; IPC 15 min timeout |
| W radio variants | https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:geraeteuebersicht_fl, https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_6000cd:varianten, https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_sony:varianten, https://mk4-wiki.denkdose.de/doku.php?id=artikel:radio_sony:mittleren_drehregler_austauschen | FL head units, 6000CD BS7T-18C815-AD, Sony 18C939, Sony front removal |
| W CCC | https://mk4-wiki.denkdose.de/doku.php?id=artikel:audio_navigation:ccc_audio_nav_parameter | As-built parameters that gate Convers+ menus |
| W pages without a recorded URL | radio_informationen_auslesen, kommunikationen:datum_uhrzeit, can_zuendungs_status (URLs not recorded) | Presets 1+6 info; 0x080/0x100 clock; 0x048 ignition |
| MH | MicroHacker forum (same community): https://microhacker.denkdose.de/viewtopic.php?t=127&start=20, https://microhacker.denkdose.de/viewtopic.php?t=45, t=134 | Convers+ presence/menu/text IDs, no BT track text, FL has no pin-14 illumination, V850 in nav units, bench wake |
| DB | Go4IT Mondeo Mk4 FL CAN-DB (Google Sheet, CSV export): https://docs.google.com/spreadsheets/d/1MteFN0uow6brxCmZHlmiuFmBlM9Md6O85eT2f1Sy9wk | Mondeo Mk4 FL ID table |
| PB | In-car MM-CAN capture, 2012 S-Max, Convers+, Blaupunkt MCA, BT module, 3 307 frames: https://pastebin.com/raw/J0ptY8nV | Rates, NM ring, ID + 8 flow-control pattern |
| GR | Galaxy Mk3 6000CD bench RE: https://github.com/gorevyoneticisi/ford-6000cd-tms470-unlock-research | TMS470 3.3 V MCU, internal photos, ACM periodic frames, 1+6 serial |
| CB | Convers+ firmware RE: https://github.com/andrzejogh/convers-bt-audio | Convers+ acceptance filter, 0x4C7 ISO-TP, OBD 1/8 for MM-CAN |
| | mk4-forum 8044 (Dension Gateway on a Mondeo 6000CD): https://mk4-forum.denkdose.de/forum/thread/8044-cd-6000-mit-usb-adapter-von-ebay/ | CD-changer emulation precedent |
| | ronald0001 video: https://youtu.be/tL-YkNvjr4w | Raspberry Pi text injection into Convers+ |
| | fordownersclub 37190, 71262: https://www.fordownersclub.com/forums/topic/37190-amfm-button-does-not-work-on-my-mondeo-6000cd-stereo/, https://www.fordownersclub.com/forums/topic/71262-radio-display-broke/ | Green key LEDs; older 6000 LCD |
| | Part and connector listings (snippets): https://masori.de/en/products/t-kabel-ford-40pin-quadlock, https://dtsheet.com/model/632272, https://en.eeworld.com.cn/datasheet/view/4868366.html, https://uk.rs-online.com/web/p/automotive-connectors/7122520, https://incartec.co.uk/Pages/Product.aspx?P=2631, https://www.incartec.co.uk/product/Ford-6000CD-Double-DIN-car-radio-fascia-adapter-cage-kit-OVAL-SHAPE-BLACK-50-876, https://globalparts.co.uk/ecus-computer-modules/BS7T18C939FB/radio-cd-player-ford-mondeo-mk4-galaxy-mk3-sony-dab-radio-stereo-bs7t18c939fb, https://globalparts.co.uk/ecus-computer-modules/BS7T-18K931-AE/ford-mondeo-mk4-radio-stereo-head-unit-cd-player-control-panel-bs7t-18k931-ae | ACV T-Kabel Y-harness, Molex housing, TE MQS housing, 165 mm adapters, cavity/cage size, Sony and 18K931 part numbers |
| | LC75806PT datasheet: https://datasheetspdf.com/datasheet/LC75806PT.html | Example key-scan LCD driver |
| | Sale-listing photos of this car (owner's earlier research, not a URL) | 6000 CD faceplate, phone key, red display described as dot-matrix |

## CAN on other Fords (leads only)

Several of these IDs **do not match the Mondeo Mk4 meaning** (0x2D5, 0x285, 0x2A0/0x2A1): see [CAN bus](../car/can-bus.md#fiesta-and-other-ford-leads-do-not-match-the-mondeo).

| Source | What |
|---|---|
| Fiesta Mk5 MS-CAN decode: https://github.com/roncapat/Ford-Fiesta-MK5-MS-CAN-bus | 0x2D5 buttons, 0x201 speed, 0x285 key, 0x4C0/0x4C8/0x1E9 radio text via ISO-TP; tapped at Quadlock, 125 kbps, no extra terminator |
| Fiesta Mk7.5: https://github.com/fereste/tablero/wiki/Ford-Fiesta-CAN-bus-description | More IDs |
| mikrocontroller.net 211996: https://www.mikrocontroller.net/topic/211996 | 125 kbps infotainment CAN on a 2008 Mondeo; 0x265 indicators (Fiesta) |
| FORScan forum: https://forum.forscan.org/viewtopic.php?p=4 | OBD HS-CAN 6/14, MS-CAN 3/11 (MM-CAN 1/8 per W/CB) |
| pinouts.ru Ford OBD: https://pinouts.ru/reports/ford_obd_2.shtml | MS-CAN pins 3 (+) / 11 (−) |
| Mustang IDs: https://sourceforge.net/p/ecu/wiki/canbus | 0x201 RPM/speed on HS |
| electro-tech-online (low reliability): https://electro-tech-online.com/threads/ford-can-information.165502 | Guess: network management 0x500-0x5FF |
| elektroda S-MAX decode: **unreliable, AI-generated, do not use** | |

## ESP32, Bluetooth, audio

| Source | What |
|---|---|
| Espressif TWAI docs: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/twai.html | One TWAI, no CAN FD, listen-only mode; listen-only = no transmissions or ACKs; self-test (no-ACK) mode for a single sender; any GPIO for TX/RX; external transceiver needed |
| ESP-IDF v5.5.2 source, `components/driver/twai/Kconfig.twai` (the probe flake's ESP-IDF) | Erratum: ESP32 sends dominant error-frame bits in listen-only mode; workaround `CONFIG_TWAI_ERRATA_FIX_LISTEN_ONLY_DOM`. The legacy driver also needs a valid TX GPIO even in listen-only |
| ESP-IDF v5.5.2 source, `components/hal/twai_hal_v1.c` and `components/driver/twai/twai.c`: https://github.com/espressif/esp-idf/tree/v5.5.2 | Listen-only workaround = REC forced to 128 (error-passive), saved/restored across errata resets (`twai_hal_start`, `twai_ll_save_reg`); in listen-only the legacy driver reports `rx_error_counter = 0` by design, so `rx_err` is not a health signal |
| ok-home/logic_analyzer (README fetched 2026-11-24): https://github.com/ok-home/logic_analyzer | ESP-IDF logic-analyser component: classic ESP32 16 ch, up to 40 MHz, about 50 000 samples; SUMP to PulseView, web UI or CLI .bin; PulseView quirks. The faceplate sampler (Q29) |
| EUA/ESP32_LogicAnalyzer, fbiego fork, Ebiroll/esp32_sigrok: https://github.com/EUA/ESP32_LogicAnalyzer, https://github.com/fbiego/ESP32_LogicAnalyzer, https://github.com/Ebiroll/esp32_sigrok | Alternatives not used: Arduino/PlatformIO (against F17), or 10 kHz only |
| ESP-IDF RMT (v5.4): https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32/api-reference/peripherals/rmt.html | RMT RX for edge-timing logs (optional faceplate helper) |
| Espressif ESP32 datasheet v5.3: https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf | IO levels: VIH 0.75×VDD, VIL 0.25×VDD, VOH 0.8×VDD; strapping pins 0/2/5/12/15 |
| Last Minute Engineers ESP32 pinout: https://lastminuteengineers.com/esp32-pinout-reference/ | 30-pin DevKit; GPIO4/27 general purpose; 3V3 regulator up to 600 mA |
| TI SN65HVD23x datasheet SLOS346O (Apr 2018): https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf | Pinout; VCC 3.0-3.6 V; ICC 10 mA typ / 17 mA max; D open = recessive but weak bias (use 1k-10k pull or tie); Rs: GND = high speed, 10k-100k = slope control, >0.75 VCC = standby; recessive bus about 2.3 V typ at 3.3 V |
| Waveshare SN65HVD230 CAN Board schematic: https://files.waveshare.com/upload/c/c5/SN65HVD230-CAN-Board-Schematic.pdf | Header 3.3V/GND/CAN_TX/CAN_RX; Rs via 10 kΩ to GND (slope control); 120 Ω R2 across CANH/CANL. Clones assumed similar [U] |
| Core Electronics SN65HVD230 board: https://core-electronics.com.au/sn65hvd230-can-bus-transceiver-board-3-3v.html | These boards ship with a 120 Ω terminator fitted |
| walinsky a2dpSinkHfpClient: https://components.espressif.com/components/walinsky/a2dpsinkhfpclient/versions/0.2.2/readme | A2DP + AVRCP + HFP + PBAP in one component, new and lightly used |
| pschatzmann ESP32-A2DP: https://github.com/pschatzmann/ESP32-A2DP | Music only, no HFP. Arduino: **not used**, also not for bench tests ([F17](../decisions.md#made)) |
| HFP guide: https://applied-ee.github.io/embedded/docs/audio-projects/bluetooth-audio/hfp-voice-calls/ | SCO timing ~7.5 ms, Wi-Fi off during calls |
| ESP-SR AEC: https://docs.espressif.com/projects/esp-sr/en/latest/esp32/acoustic_echo_cancellation/README.html | Echo cancellation (S3-focused) |
| ESP32 chip guide 2026 (randomnerdtutorials), JLCPCB ESP32 versions guide (no URLs recorded) | Family comparison, see [ESP32](../hardware/esp32.md) |
| BTstack author on Pico W (May 2025) (no URL recorded) | CYW43439: A2DP works, SCO/HFP unsupported |
| can2040 (software CAN on RP2040 PIO) (no URL recorded) | Pico fallback |

## Datasheets and hardware references

Read 2026-11-24 for the rule-3 hardware pass. "[S, secondary]" in the docs marks rows where only a distributor or third-party summary was seen.

| Source | What |
|---|---|
| ESP32 Series Datasheet v5.3: https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf | Electrical limits, strapping pins and hold time, ADC range |
| ESP32 errata: https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/ (summary: https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32/02-errata-summary/index.html) | TWAI 3.13.5 (dummy-frame workaround, banned), 3.13.11; GPIO36/39 3.11 |
| ESP32-WROOM-32E / WROVER-E datasheets: https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf, https://www.espressif.com/sites/default/files/documentation/esp32-wrover-e_esp32-wrover-ie_datasheet_en.pdf | Module sizes 18.0 × 25.5 / 18.0 × 31.4 mm, GPIO16/17 NC on WROVER |
| ESP32-DevKitC guide: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html | One power source only |
| ESP-IDF I2S / TWAI / ADC: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/i2s.html, https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/twai.html, https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc/adc_oneshot.html, https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-reference/peripherals/adc.html | MCLK only on GPIO0/1/3; listen-only semantics; ADC2 vs Wi-Fi, 150-2450 mV range |
| ESP-IDF soc_caps (esp32, esp32s3): https://github.com/espressif/esp-idf/blob/master/components/soc/esp32/include/soc/soc_caps.h, https://github.com/espressif/esp-idf/blob/master/components/soc/esp32s3/include/soc/soc_caps.h | No TDM on the classic ESP32 |
| ESP-IDF Kconfig.twai (v5.4): https://github.com/espressif/esp-idf/blob/release/v5.4/components/driver/twai/Kconfig.twai | `CONFIG_TWAI_ERRATA_FIX_RX_FRAME_INVALID` (reset, no transmit) |
| randomnerdtutorials ESP32 pinout (secondary): https://randomnerdtutorials.com/esp32-pinout-reference-gpios/ | Boot-glitch pins; its "40 mA abs max" and "GPIO4 strap" claims conflict with the datasheet (K19) |
| TI TCAN1043-Q1, NXP TJA1043, TI ISO1050, ADI ADM3053, TI ESD2CAN24-Q1: https://www.ti.com/lit/ds/symlink/tcan1043-q1.pdf, https://www.nxp.com/docs/en/data-sheet/TJA1043.pdf, https://www.ti.com/lit/ds/symlink/iso1050.pdf, https://www.analog.com/en/products/adm3053.html, https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf | Final-PCB transceiver candidates, CAN ESD |
| TI TXS0108E, TXB0108, SN74LVC245A, SN74AHCT125; onsemi BSS138: https://www.ti.com/lit/ds/symlink/txs0108e.pdf, https://www.ti.com/lit/ds/symlink/txb0108.pdf, https://www.ti.com/lit/ds/symlink/sn74lvc245a.pdf, https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf, https://www.onsemi.com/pdf/datasheet/bss138-d.pdf | Level-shifter data and alternatives |
| TI TPS54360, LM2678, LM2596, LM74700-Q1: https://www.ti.com/lit/ds/symlink/tps54360.pdf, https://www.ti.com/lit/ds/symlink/lm2678.pdf, https://www.ti.com/lit/ds/symlink/lm2596.pdf, https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf | Buck and reverse-polarity ratings |
| AMS1117: http://www.advanced-monolithic.com/pdf/ds1117.pdf; XL4015 (copy): https://handsontec.com/dataspecs/IC/XL4015.pdf | Dev-board LDO; bench buck |
| Vishay SMBJ, SM8S: https://www.vishay.com/docs/88392/smbj.pdf, https://www.vishay.com/docs/88387/sm8s.pdf | TVS ratings |
| ISO 16750-2:2012 preview: https://cdn.standards.iteh.ai/samples/61280/676c660306554d6eb0c0777499830e62/ISO-16750-2-2012.pdf; ADI load-dump article: https://www.analog.com/en/resources/technical-articles/low-quiescent-current-surge-stopper-robust-automotive-supply-protection.html | 12 V stress levels; TVS VBR ≥ 35 V rule |
| TI PCM5102A: https://www.ti.com/lit/ds/symlink/pcm5102a.pdf; ADI ADAU1701 Rev. C: https://www.analog.com/media/en/technical-documentation/data-sheets/ADAU1701.pdf; ADI product pages ADAU1701 https://www.analog.com/en/products/adau1701.html, ADAU1452 https://www.analog.com/en/products/adau1452.html, AD1938 https://www.analog.com/en/products/ad1938.html, MAX9814 https://www.analog.com/en/products/max9814.html, MAX98357A https://www.analog.com/en/products/max98357a.html | Audio chain data; ADAU1701 clocking |
| Cirrus CS42448 (secondary): https://cirrus.com/products/cs42448; INMP441 (secondary): https://www.digikey.cn/htmldatasheets/production/1431884/0/0/1/inmp441-datasheet.html, https://uk.farnell.com/tdk-invensense/inmp441acez/mic-mems-omni-dir-9lga/dp/2070709 | Codec data; INMP441 omnidirectional |
| JBL CS1214 spec sheet: https://support.harmanaudio.com/on/demandware.static/-/Sites-masterCatalog_Harman/default/dw2c89c107/pdfs/Specification%20Sheet%20-%20CS1214%20(English%20EU).pdf; speakerboxlite (secondary): https://speakerboxlite.com/subwoofers/jbl-cs1214/specifications | Sub ratings; sealed volume and T/S |
| TE MQS: https://www.te.com/usa-en/products/connectors/automotive-connectors/intersection/mqs.html | MQS terminal sizes |

## DSP boards

| Source | What |
|---|---|
| DIYAudio cheap ADAU1452 boards: https://www.diyaudio.com/community/goto/post?id=5395873 | AliExpress/eBay boards, with/without codec |
| DIYAudio "Anybody played with this board?": https://www.diyaudio.com/community/goto/post?id=6262806 | ~USD 55-71 prices (older) |
| DIYAudio quality / AD1938 TDM: https://www.diyaudio.com/community/goto/post?id=6735639 | Boards outside spec |
| DIYAudio failure report: https://www.diyaudio.com/community/goto/post?id=6922817 | Boards died after >8 months |
| DIYAudio ADAU1467 vs 1452: https://www.diyaudio.com/community/goto/post?id=7089365 | 1467 board only slightly dearer |
| DIYAudio ADAU1701 extra outputs: https://www.diyaudio.com/community/goto/post?id=5922945 | Add DAC via serial out |
| DIYAudio ADAU1701 I2S slave: https://www.diyaudio.com/community/goto/post?id=6241609 | Input slave-only |
| Elektor ESP32 + ADAU1701: https://elektormagazine.com/labs/audio-dsp-fx-processor | Precedent |
| element14 ADAU1701 specs: https://community.element14.com/products/devtools/technicallibrary/w/documents/10601/analog-devices-eval-adau1701miniz-evaluation-board-for-adau1701-sigmadsp-28--56-bit-audio-processors | 4 DAC, 104 dB SNR |
| AliExpress 1005012872817134 (STM32F103 + ADAU1452, CS42448 6in8out), seen 2026-11-19: DKK 188.71 + DKK 106.15 shipping | Candidate board |

## Navigation, legal

| Source | What |
|---|---|
| gmapsparser: https://raw.githubusercontent.com/3v1n0/gmapsparser/master/README.md | Google Maps notification parsing, last push Aug 2022 |
| gmaps_nav_hud_frame: https://github.com/CitizenOneX/gmaps_nav_hud_frame | Same idea, Flutter, updates ~1/min |
| Google Maps Platform terms: https://cloud.google.com/maps-platform/terms | No Directions API in vehicle-embedded devices |
| FDM handheld phone fine: https://fdm.dk/nyheder/bilist/2018-12-handholdt-koster-klip-korekortet | DKK 1,500 + klip (2018) |
| Mobilsiden (2012): https://mobilsiden.dk/?p=87828 | Hands-free allowed (possibly outdated) |
| Lovguiden §15: https://www.lovguiden.dk/loven/bekendtgørelse-om-godkendelse-og-syn-af-køretøjer/15 | Type approval / syn |
| EMC: https://edlaw.eduverse.com/docs/jurisdiction/int/eu/product-safety/emc | 2014/30/EU scope unresolved |

## Provenance of these docs

These docs were built on 2026-11-24 from `mondeo-catalog.zip` (the "catalog"). The catalog itself was built from these earlier project documents, which are not in the project folder: "Mondeo Mk4 ESP32 radio hijack - research report", "Mondeo Mk4 hijack layout plan", "Mondeo Mk4 radio wiring diagrams", "Mondeo Mk4 probing guide - start here", "Quadlock pinout leads (unverified)", "ESP32 family chip comparison (Nov 2026)", and "Shopping lists - probing kit and build kit" (stale; [Inventory](../hardware/inventory.md) is current). Where they conflict with these docs, these docs are newer.
