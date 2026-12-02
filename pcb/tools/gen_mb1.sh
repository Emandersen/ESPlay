#!/usr/bin/env bash
# Generates the KiCad (export version E) netlist for Main board 1 (amplifier board), see docs/hardware/amplifier-board.md
set -e
declare -A NET
declare -a ORDER
COMPS=""
comp(){ COMPS+="    (comp (ref \"$1\") (value \"$2\") (footprint \"$3\"))"$'\n'; }
n(){ local net=$1; shift; while [ $# -gt 0 ]; do
  if [ -z "${NET[$net]+x}" ]; then ORDER+=("$net"); NET[$net]=""; fi
  NET[$net]+=" (node (ref \"$1\") (pin \"$2\"))"; shift 2; done; }
R0805="Resistor_SMD:R_0805_2012Metric"; C0805="Capacitor_SMD:C_0805_2012Metric"
C1206="Capacitor_SMD:C_1206_3216Metric"; C1210="Capacitor_SMD:C_1210_3225Metric"
TAS="Package_SO:HTSSOP-32-1EP_6.1x11mm_P0.65mm_EP5.2x11mm_Mask4.11x4.36mm_ThermalVias"
# ---- amplifiers ----
ADR=( "0" "1.00k" "4.70k" "15.0k" )
for n_ in 1 2 3 4; do
  U="U$n_"; comp $U "TAS5830DADR" "$TAS"
  comp "CB$n_" "2200u 50V" "Capacitor_THT:CP_Radial_D18.0mm_P7.50mm"
  for k in 1 2 3 4; do comp "C${n_}0$k" "10u 50V" "$C1210"; done
  comp "C${n_}05" "100n 50V" "$C0805"; comp "C${n_}06" "100n 50V" "$C0805"
  comp "C${n_}07" "1u" "$C0805"; comp "C${n_}08" "1u" "$C0805"; comp "C${n_}09" "1u" "$C0805"
  comp "C${n_}10" "4.7u" "$C0805"; comp "C${n_}11" "100n" "$C0805"; comp "C${n_}12" "1u" "$C0805"
  for k in 13 15 18 20; do comp "C${n_}$k" "0.68u 50V" "$C1206"; done
  for k in 14 16 17 19; do comp "C${n_}$k" "0.47u 50V" "$C0805"; done
  for k in 1 2 3 4; do comp "L${n_}$k" "10uH TMPC1265HP-100MG-D" "Inductor_SMD:L_12x12mm_H6mm"; done
  comp "RA$n_" "${ADR[$((n_-1))]}" "$R0805"
  comp "J$((n_+4))" "Speaker 4p 3.81mm" "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MC-G_1x04_P3.81mm_Horizontal"
  J="J$((n_+4))"
  n VAMP $U 17 $U 18 $U 31 $U 32 CB$n_ 1 C${n_}01 1 C${n_}02 1 C${n_}03 1 C${n_}04 1 C${n_}05 1 C${n_}06 1
  n GND $U 1 $U 16 $U 21 $U 22 $U 27 $U 28 $U 33 CB$n_ 2 C${n_}01 2 C${n_}02 2 C${n_}03 2 C${n_}04 2 C${n_}05 2 C${n_}06 2 \
        C${n_}07 2 C${n_}08 2 C${n_}09 2 C${n_}10 2 C${n_}11 2 C${n_}12 2 C${n_}13 2 C${n_}15 2 C${n_}18 2 C${n_}20 2 RA$n_ 2
  n AVDD$n_ $U 2 C${n_}07 1; n GVDD$n_ $U 3 C${n_}08 1; n VRDIG$n_ $U 14 C${n_}09 1
  n 3V3_D $U 15 C${n_}10 1 C${n_}11 1 C${n_}12 1
  n AMP_PDN_BUF $U 4; n SCL $U 5; n SDA $U 6; n I2S_DOUT $U 7; n I2S_BCLK $U 8; n I2S_LRCK $U 9
  n WARN$n_ $U 10; n CLASSH$n_ $U 11; n FLT$n_ $U 12; n ADR$n_ $U 13 RA$n_ 1
  n OUT${n_}AP $U 19 C${n_}14 2 L${n_}1 1; n BST${n_}AP $U 20 C${n_}14 1; n SPK${n_}AP L${n_}1 2 C${n_}13 1 FB${n_}1 1; n JSPK${n_}AP FB${n_}1 2 CE${n_}1 1 $J 1
  n OUT${n_}AM $U 23 C${n_}16 2 L${n_}2 1; n BST${n_}AM $U 24 C${n_}16 1; n SPK${n_}AM L${n_}2 2 C${n_}15 1 FB${n_}2 1; n JSPK${n_}AM FB${n_}2 2 CE${n_}2 1 $J 2
  n OUT${n_}BM $U 26 C${n_}17 2 L${n_}3 1; n BST${n_}BM $U 25 C${n_}17 1; n SPK${n_}BM L${n_}3 2 C${n_}18 1 FB${n_}3 1; n JSPK${n_}BM FB${n_}3 2 CE${n_}3 1 $J 4
  n OUT${n_}BP $U 30 C${n_}19 2 L${n_}4 1; n BST${n_}BP $U 29 C${n_}19 1; n SPK${n_}BP L${n_}4 2 C${n_}20 1 FB${n_}4 1; n JSPK${n_}BP FB${n_}4 2 CE${n_}4 1 $J 3
  for k in 1 2 3 4; do comp "FB${n_}$k" "0R (ferrite bead position)" "Inductor_SMD:L_0805_2012Metric"; comp "CE${n_}$k" "1n 100V C0G DNP" "$C0805"; n GND CE${n_}$k 2; done
done
# ---- DAC ----
comp U5 "PCM5122PWR" "Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm"
for c in C10 C16 C19 C20; do comp $c "10u" "$C0805"; done
for c in C11 C17 C18 C21; do comp $c "100n" "$C0805"; done
comp C12 "2.2u 25V" "$C0805"; comp C13 "2.2u 25V" "$C0805"; comp C14 "2.2n C0G" "$C0805"; comp C15 "2.2n C0G" "$C0805"
comp R12 "470" "$R0805"; comp R13 "470" "$R0805"; comp R20 "1k" "$R0805"; comp RM2 "10k" "$R0805"
comp J9 "RCA SUB_L" "TBD:SameSky_RCJ-01x"; comp J10 "RCA SUB_R" "TBD:SameSky_RCJ-01x"
n 3V3_A U5 1 C10 1 C11 1 U5 8 C16 1 C17 1
n CAPP U5 2 C12 1; n CAPM U5 4 C12 2; n VNEG U5 5 C13 1
n GND U5 3 U5 9 U5 10 U5 16 U5 17 U5 20 U5 24 U5 27 C10 2 C11 2 C13 2 C14 2 C15 2 C16 2 C17 2 C18 2 C19 2 C20 2 C21 2 J9 2 J10 2
n DAC_L U5 6 R12 1; n SUB_L R12 2 C14 1 J9 1; n DAC_R U5 7 R13 1; n SUB_R R13 2 C15 1 J10 1
n SDA U5 11; n SCL U5 12; n MODE2 U5 18 RM2 2; n 3V3_D RM2 1 U5 28 C20 1 C21 1
n I2S_BCLK U5 21; n I2S_DOUT U5 22; n I2S_LRCK U5 23; n XSMT U5 25 R20 2; n AMP_PDN_BUF R20 1; n LDOO U5 26 C18 1 C19 1
# ---- power entry, LDO, buffer ----
comp J2 "Mini-Fit Jr 2x2" "Connector_Molex:Molex_Mini-Fit_Jr_5566-04A_2x02_P4.20mm_Vertical"
comp J3 "Micro-Fit 2x4 (MB2)" "Connector_Molex:Molex_Micro-Fit_3.0_43045-0812_2x04_P3.00mm_Vertical"
comp J4 "Micro-Fit 2x3 (FP)" "Connector_Molex:Molex_Micro-Fit_3.0_43045-0612_2x03_P3.00mm_Vertical"
comp D1 "SS34" "Diode_SMD:D_SMC"; comp U6 "TLV76133DCYR" "Package_TO_SOT_SMD:SOT-223-3_TabPin2"
comp C1 "10u" "$C0805"; comp C2 "1u 25V" "$C0805"; comp C3 "10u" "$C0805"; comp C4 "10u" "$C0805"; comp C5 "100n" "$C0805"
comp FB1 "600R@100MHz" "Inductor_SMD:L_0805_2012Metric"; comp C6 "10u" "$C0805"; comp C7 "100n" "$C0805"
comp U8 "SN74LVC125ADR" "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"; comp C23 "100n" "$C0805"
for r in R5 R6 R7 R1 R2 R4 RU1 RU2; do comp $r "100" "$R0805"; done
for r in R5b R6b R7b; do comp $r "33" "$R0805"; done
comp R3 "10k" "$R0805"; comp R8 "2.2k" "$R0805"; comp R9 "2.2k" "$R0805"; comp R10 "10k" "$R0805"; comp R11 "10k" "$R0805"
n VAMP J2 1 J2 2 R14 1; n GND J2 3 J2 4 J3 2 J3 4 J4 3 J4 4 U6 1 C1 2 C2 2 C3 2 C4 2 C5 2 C6 2 C7 2 U8 7 U8 1 U8 4 U8 10 U8 13 C23 2 R10 2 DEV GND
n 5V_DIG J3 1 D1 2 U6 3 C2 1 C3 1; n 5V_ESP D1 1 C1 1 DEV 5V
n 3V3_D U6 2 C4 1 C5 1 FB1 1 U8 14 C23 1 R3 1 R8 1 R9 1 R11 1 R16 1 D2 2; n 3V3_A FB1 2 C6 1 C7 1
n G26 DEV GPIO26 R5 1; n B_IN R5 2 U8 2; n B_OUT U8 3 R5b 1; n I2S_BCLK R5b 2
n G25 DEV GPIO25 R6 1; n L_IN R6 2 U8 5; n L_OUT U8 6 R6b 1; n I2S_LRCK R6b 2
n G13 DEV GPIO13 R7 1; n D_IN R7 2 U8 12; n D_OUT U8 11 R7b 1; n I2S_DOUT R7b 2
n AMP_PDN DEV GPIO12 R10 1 U8 9; n AMP_PDN_BUF U8 8
n SCL DEV GPIO22 R9 2; n SDA DEV GPIO21 R8 2; n AMP_FAULT DEV GPIO34 R11 2
n VSET_PWM J3 5 R1 2; n G27 R1 1 DEV GPIO27; n BOOST_EN J3 6 R2 2; n G23 R2 1 DEV GPIO23
n PGOOD J3 7 R3 2 DEV GPIO39; n REMOTE_EN J3 8 R4 2; n G2 R4 1 DEV GPIO2
n UART_TX DEV GPIO19 RU1 1; n LINK_TX RU1 2 J4 1; n UART_RX J4 2 RU2 1; n G18 RU2 2 DEV GPIO18
# ---- monitoring, fan, mic ----
comp R14 "120k" "$R0805"; comp R15 "10.0k" "$R0805"; comp C22 "100n" "$C0805"; comp D2 "BAT54S" "Package_TO_SOT_SMD:SOT-23"
comp J11 "Fan 4-pin" "Connector:FanPinHeader_1x04_P2.54mm_Vertical"; comp Q1 "2N7002" "Package_TO_SOT_SMD:SOT-23"
comp R16 "10k" "$R0805"; comp R17 "1k" "$R0805"; comp R18 "100" "$R0805"; comp R19 "100k" "$R0805"
comp D3 "BAT54A" "Package_TO_SOT_SMD:SOT-23"; comp D4 "BAT54A" "Package_TO_SOT_SMD:SOT-23"
n AMP_FAULT D3 3 D4 3; n FLT1 D3 1; n FLT2 D3 2; n FLT3 D4 1; n FLT4 D4 2
comp Q2 "SI2309CDS (-60V P-FET)" "Package_TO_SOT_SMD:SOT-23"; comp Q3 "2N7002" "Package_TO_SOT_SMD:SOT-23"
comp R60 "10k" "$R0805"; comp R61 "10k" "$R0805"; comp R62 "1k" "$R0805"; comp R63 "100k" "$R0805"
comp J12 "INMP441 1x6" "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical"
comp DEV "ESP32 38-pin DevKitC socket (WROVER-E later)" "TBD:ESP32_30pin_socket_MEASURE_FIRST"
n VAMP_SNS R14 2 R15 1 C22 1 D2 3 DEV GPIO36; n GND R15 2 C22 2 D2 1 J11 1 Q1 2 R19 2 J12 2 J12 6
n 12V_AUX J3 3 Q2 2 R60 1; n FAN_12V Q2 3 J11 2; n FAN_PG Q2 1 R60 2 R61 1; n FAN_SWD R61 2 Q3 3; n FANEN_G Q3 1 R62 2 R63 1; n G5 R62 1 DEV GPIO5; n GND Q3 2 R63 2; n FAN_TACH J11 3 R16 2 R17 1; n G14 R17 2 DEV GPIO14; n FAN_PWM J11 4 Q1 3; n FAN_G Q1 1 R18 2 R19 1; n G15 R18 1 DEV GPIO15
n 3V3_ESP DEV 3V3 J12 1; n MIC_SD J12 3 DEV GPIO35; n MIC_SCK J12 4 DEV GPIO32; n MIC_WS J12 5 DEV GPIO33
# ---- DAB+ header J13 ----
comp J13 "DAB+ 2x5 box header" "Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical"; comp F6 "0.5A PTC 1206" "Fuse:Fuse_1206_3216Metric"
for r in R54 R55 R56 R58 R59; do comp $r "100" "$R0805"; done; comp R57 "100k" "$R0805"
n 5V_DIG F6 1; n DAB_5V F6 2 J13 1; n GND J13 2 J13 4 J13 6 J13 10 R57 2
n I2S_BCLK R54 1; n DAB_BCLK R54 2 J13 3; n I2S_LRCK R55 1; n DAB_LRCLK R55 2 J13 5
n DAB_SD J13 7 R56 1; n G4 R56 2 R57 1 DEV GPIO4; n DAB_SDA J13 8 R58 2; n SDA R58 1; n DAB_SCL J13 9 R59 1; n SCL R59 2
# ---- output ----
echo '(export (version "E")'
echo '  (design (source "pcb/tools/gen_mb1.sh") (date "2026-12-01") (tool "gen_mb1.sh, check before use"))'
echo '  (components'; printf '%s' "$COMPS"; echo '  )'
echo '  (nets'; i=1; for k in "${ORDER[@]}"; do echo "    (net (code \"$i\") (name \"$k\")${NET[$k]})"; i=$((i+1)); done; echo '  )'
echo ')'
