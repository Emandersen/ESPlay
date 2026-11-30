# TEMP NOTES — bench faceplate session 2026-11-30 (dump for later docs update; NOT a doc, root temp file)
Evidence: [M]=measured on bench/car, [I]=inferred, [U]=unverified. Docs not yet edited (rule: ask first).

## Repo/git state
- UNCOMMITTED/UNPUSHED: README.md earlier edits are pushed; NEW since then: probe/faceplate-emu/ (firmware + tools), report-2026-11-29-faceplate-bench-wiring.html (gitignored report), this file.
- Port 8766 = faceplate dashboard, 8767 = camera calibrator (both daemons running, ESP32 on /dev/ttyUSB0 after `sudo chmod 666`).

## Bench wiring (breadboard-free, ♀↔♀ Dupont) [M works]
- 12V supply(+) -> J1-5 grey ONLY. 12V(-) -> J1-14 black. ESP32 GND -> J1-2 black (J1-2/J1-14 bridged ~0.9 ohm on faceplate PCB).
- ESP32 3V3 -> J1-3 purple (IC1 VDD). Main-board ribbon unplugged.
- J1-9 white -> GPIO18 (IC1 SDA), J1-10 yellow -> GPIO19 (IC1 SCL), J1-13 orange -> GPIO23 (IRQ), J1-4 brown -> GPIO27 (input pullup, steady high).
- J1-11 blue -> GPIO21 (LCD SDA, 0x70), J1-12 blue-up -> GPIO22 (LCD SCL).
- J1-6 green -> GPIO32 (enc A), J1-7 red -> GPIO33 (enc B). Internal ESP32 pull-ups only, NO external resistors, NO level shifters needed.
- Open-circuit check of J1-9..12 with main board unplugged read max 3.3 V [M] (4.9 V in car came from main-board pull-ups).
- J1-8 (knob push) wire is detached -> knob push does not register [M]. Fix: re-solder wire to J1 pin 8, plan GPIO25 [I].
- Power order: GND first; USB then 12V. Pre-flash `esptool erase_flash` done. Serial perms needed `sudo chmod 666 /dev/ttyUSB0` (user not in dialout).

## Protocol findings (bench) [M]
- ESP32 is I2C SLAVE on J1-9/10 for IC1: IC1 is sole SCL master. After ESP32 pulls J1-13 IRQ LOW, IC1 starts a transaction: addr 0x81 = IC1 reads 5 bytes from ESP32 (81-50-<byte2>-<byte3>-<state>-<chk>), addr 0x80 = IC1 writes 5 bytes to ESP32 (buttons/heartbeat 80-22-07-02-08-33). ACK mask 0x1F confirmed. Works with ~15-25 ms IRQ hold.
- 81-50 payload: byte2 (0x00..0x1E) = BUTTON backlight, byte3 (0x00..0x64) = RED LCD backlight [M, user observed; earlier docs said opposite/inferred]. Button illumination on this facelift unit is RED not green [M-ish]. state 0x1F=ON, 0x13=standby.
- Key ACK 81-70-00-00-00-70 sent ~30 ms after button-down; works.
- All 25 buttons + knob rotation working [M]. Encoder direction: clockwise = volume up required swapping sign (fixed in firmware: enc_accum>0 -> -1).
- LCD: bit-banged I2C ~25 kHz (20 us half-period) to 0x70, 52/52 ACKs [M]. Must re-send frame ~1 Hz (firmware refreshes continuously incl. custom frames).
- Wake/lamp test: !LCD with 40x 0xFF lights everything.

## LCD RAM layout (40 bytes = 80 nibbles, hex string index n[0..79]) [M, partial]
- 12 character cells, each 5 nibbles [N0..N4]. Cell->nibble mapping:
  C1 n[20:25] fwd; C2 n[15:20] fwd; C3 n1,n0,n12,n13,n14 (=N0..N4); C4 n[2:7] reversed; C5 n[7:12] reversed;
  C6 n[68:73] rev; C7 n[73:78] rev; C8 n[63:68] fwd; C9 n[58:63] fwd; C10 n[53:58] fwd; C11 n[48:53] fwd; C12 n[43:48] fwd.
  (Earlier mistake: 11 cells + cell10 reversed; correct is 12 cells, C10 forward.)
- Clock = bytes 15..19 (n[30:40]), 7-seg, colon = byte17 bit 0x40 (blinks 1 Hz in car frames). Example 12:50 -> C2 E8 40 A2 EA style bytes. Dashboard has encode_clock_5bytes (UNVERIFIED digit tables, partly guessed).
- Known-used bit mask: 133 unknown bits remain (192 char/clock bits solved). Candidates for icons: TP, TA-D/TA-L, NEWS, round icons (CD/phone?), decimal points. Nothing mapped yet.
- Car capture hint: byte12 bit1 (0x02) was ON until TA button press at cap #42 [I, may be TA icon].
- 14-seg font (nibble strings N0N1N2N3N4) in faceplate_dashboard.py FONT_14SEG: A 62426, B 62E08, C 0040E, D 60E08, E 0242E, F 02426, G 2240E, H 62026, I 00A00(guess), J 6000A, K 0C026, L 0000E, M 64046, N 68046, O 6040E, P 42426, Q 6840E, R 4A426, S 2242C, T 00E00, U 6000E, V 04086, W 68086, X 0C0C0, Y 04240 (fixed), Z 04488, 0 6040E, 1 60000, 2 4242A, 3 62428, 4 62024, 5 2242C, 6 2242E, 7 60400, 8 6242E, 9 6242C, - 02020, _ 00008, / 04080, etc. Several glyphs (I,K,Q,X,Z,J,W,Y, symbols) are guesses [U]. D/B drawn with centre vertical bar like factory [M-photo]. Lowercase looked bad -> display forced uppercase.
- Segment bit meaning guess per nibble: N0: 4=B,2=C,8=DP; N1: 8=M,4=J,2=G2; N2: 8=I,4=A,2=dot; N3: 8=K,4=H,2=G1; N4: 8=D,4=F,2=E [I].
- Factory text photos: "CD C6 08 01", "FD 07-02-08", "09/03/2011", "FDMCA1BV0144", "SN", "74", "CS7D14ASSB" (docs/hardware/photos/radio-info-screen-*.jpg).
- Public sources: no published segment map for VP7S7F-ASY105A-AB / MAJ050T001A; stock radio has no all-segments self-test; service mode = hold presets 1+6 (shows version/serial) [S via search, weak]. TA-D/TA-L = traffic announce distant/local, TP = traffic programme, NEWS = RDS news interrupt [S: Ford manual summaries].

## Firmware / tools created (all untracked in git)
- probe/faceplate-emu/ (ESP-IDF 5.5.2 app "faceplate-emu"): main/main.c, main/CMakeLists.txt, CMakeLists.txt, monitor_once.py. Core1 realtime task (IC1 slave, encoder poll 200 us, IRQ handling), app core: LCD I2C master, UART0 115200 commands: single-char (1-5 screens, a lamp, c clear, +/- dim, o power) and line cmds `!PWM d b s` (hex), `!SCR n`, `!LCD <80 hex chars>`. esp_task_wdt_deinit() used. Build/flash: `nix develop ./probe -c idf.py -C probe/faceplate-emu -p /dev/ttyUSB0 build flash`.
- probe/faceplate-emu/tools/faceplate_dashboard.py: web UI :8766 (virtual faceplate, button highlight, volume, PWM sliders labelled Byte2=buttons Byte3=display, 12-char text writer, clock box, icon bit stepper, 40-byte bit grid). Run: `nix develop ./probe -c python3 probe/faceplate-emu/tools/faceplate_dashboard.py --port /dev/ttyUSB0 --http-port 8766`.
- probe/faceplate-emu/tools/lcd_camera_calibrator.py: web UI :8767, getUserMedia camera, dark frame + lamp frame + sweep 133 unknown bits, saves jpgs + results.json into probe/faceplate-emu/calib/ (just started, not yet used). Drives LCD via dashboard :8766 /api/cmd.
- analysis scripts reused: analysis/summarize_display_frames.py etc (need live_session.json path).

## Docs that need updating when approved (ask first!)
- docs/car/faceplate-display.md, docs/logs/faceplate-log.md, docs/hardware/level-shifters.md (no shifters needed on bench), docs/firmware/pin-plan.md (bench GPIO: 18/19/21/22/23/27/32/33, push->25 planned; final PCB plan differs: 34/35 enc), docs/steps/03-bench-emulation.md (task 1 done: LCD text, buttons, knob, dimmer), docs/CHANGELOG.md, Status.html, faceplate-status.html, README.md (status cards: Board2 faceplate bring-up now working on bench).
- Corrections vs old docs: byte2/byte3 roles swapped; ESP32 acts as I2C slave for IC1 (not master clocking 0x81); no resistors/shifters needed on bench; 12 character cells; button LEDs red not green.
- report file: report-2026-11-29-faceplate-bench-wiring.html (gitignored temp, still says GPIO34/35 for knob in early diagram parts? final version uses 32/33).

## Open/next
- Run camera calibrator: map icons (TP, TA-D/L, NEWS, round icons, DPs) -> (byte,bit); then verify uncertain glyphs and clock digit tables; add SVG layout.
- Re-solder J1-8, test push (GPIO25).
- Commit+push probe/faceplate-emu and docs (user confirmation needed for docs; code commit rule: commit+push immediately but ask re force/etc not needed).
