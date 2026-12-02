#!/usr/bin/env bash
# Generates the KiCad (export version E) netlist for Main board 2 (power board), see docs/hardware/power-board.md
set -e
declare -A NET; declare -a ORDER; COMPS=""
comp(){ COMPS+="    (comp (ref \"$1\") (value \"$2\") (footprint \"$3\"))"$'\n'; }
n(){ local net=$1; shift; while [ $# -gt 0 ]; do
  if [ -z "${NET[$net]+x}" ]; then ORDER+=("$net"); NET[$net]=""; fi
  NET[$net]+=" (node (ref \"$1\") (pin \"$2\"))"; shift 2; done; }
R="Resistor_SMD:R_0805_2012Metric"; R12="Resistor_SMD:R_1206_3216Metric"; R25="Resistor_SMD:R_2512_6332Metric"
C="Capacitor_SMD:C_0805_2012Metric"; C12="Capacitor_SMD:C_1206_3216Metric"; C10="Capacitor_SMD:C_1210_3225Metric"
D2PAK="Package_TO_SOT_SMD:TO-263-2"; DPAK="Package_TO_SOT_SMD:TO-252-2"; S23="Package_TO_SOT_SMD:SOT-23"
LM5122="Package_SO:HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_ThermalVias"
# ---------------- input, reverse, TVS ----------------
comp J1 "XT60PW-M" "TBD:Amass_XT60PW-M"
comp C1 "100n 100V" $C12; comp C2 "100n 100V" $C12; comp C3 "1u 100V" $C10
comp D1 "SMBJ33CA" "Diode_SMD:D_SMB"
comp U1 "LM74700QDBVRQ1" "Package_TO_SOT_SMD:SOT-23-6"; comp Q1 "CSD19536KTT" $D2PAK
comp C4 "0.22u 25V" $C; comp C5 "100n 100V" $C12; comp R1 "100k" $R
comp D3A "SMBJ33A" "Diode_SMD:D_SMB"; comp D3B "SM8S33AHM3 (alt)" "Diode_SMD:D_DO-218AB"; comp C6 "1u 100V" $C10
n VBAT J1 1 C1 1 C2 1 C3 1 D1 1 Q1 3 U1 6 C4 2
n GND J1 2 C1 2 C2 2 C3 2 D1 2 U1 2 C5 2 D3A 1 D3B 1 C6 2
n Q1_G U1 5 Q1 1; n VCAP U1 1 C4 1; n U1_EN U1 3 R1 2
n V_RP Q1 2 U1 4 C5 1 D3A 2 D3B 2 C6 1
# ---------------- hot-swap ----------------
comp RS1 "3m 3W" $R25; comp U2 "LM5069MM-1/NOPB" "Package_SO:MSOP-10_3x3mm_P0.5mm"; comp Q2 "CSD19536KTT" $D2PAK
comp R2 "47.5k" $R; comp R3 "15.4k" $R; comp R4 "6.34k" $R; comp R5 "1M" $R; comp R6 "100k" $R; comp R7 "15.4k" $R; comp R8 "10" $R
comp C7 "10n 100V" $C; comp C8 "100n 100V" $C12; comp C9 "1.5u 16V" $C; comp Q3 "MMBT5401" $S23
comp D2A "SMBJ33A" "Diode_SMD:D_SMB"; comp D2B "SM8S33AHM3 (alt)" "Diode_SMD:D_DO-218AB"; comp R40 "4.7k" $R12
n V_RP RS1 1 U2 2 C8 1 Q3 2 R5 1
n SENSE RS1 2 U2 1 Q2 2
n 12V_PROT Q2 3 U2 9 R1 1 D2A 2 D2B 2 R40 1
n GND U2 5 C8 2 C9 2 R4 2 R7 2 C7 2 D2A 1 D2B 1 R40 2
n UV_TOP Q3 3 R2 1; n UVLO R2 2 R3 1 U2 3; n OVLO R3 2 R4 1 U2 4
n TIMER U2 6 C9 1; n PWR U2 7 R7 1; n PGOOD U2 8; n GATE U2 10 R8 1; n Q2_G R8 2 Q2 1
n Q3_B Q3 1 R5 2 R6 1; n ENABLE R6 2 C7 1
# ---------------- 12 V distribution ----------------
comp C10 "470u 50V" "Capacitor_THT:CP_Radial_D12.5mm_P5.00mm"; comp C11 "10u 50V" $C10; comp C12 "10u 50V" $C10
comp L1 "1uH MDA1050-1R0M" "TBD:KOHERelec_MDA1050"; comp C13 "470u 50V" "Capacitor_THT:CP_Radial_D12.5mm_P5.00mm"; comp C14 "470u 50V" "Capacitor_THT:CP_Radial_D12.5mm_P5.00mm"
comp F2 "MF-R200" "Fuse:Fuse_Bourns_MF-RG300"; comp F3 "MF-R030" "Fuse:Fuse_Bourns_MF-RG300"; comp R9 "1k" $R12
comp U5 "TPS7A1601DGNR DNP" "Package_SO:HVSSOP-8-1EP_3x3mm_P0.65mm_EP1.57x1.89mm"; comp R10 "100 DNP" $R; comp C15 "1u 100V DNP" $C10; comp C16 "10u 10V DNP" $C
comp R11 "1.00M DNP" $R; comp R12 "562k DNP" $R
n 12V_PROT C10 1 C11 1 C12 1 L1 1 F2 1 F3 1
n GND C10 2 C11 2 C12 2 C13 2 C14 2 U5 4 U5 9 C15 2 C16 2 R12 2
n 12V_BIN L1 2 C13 1 C14 1
n 12V_AUX_FP F2 2 J4 3; n 12V_AUX_MB1 F3 2 J3 3
n V_RP R9 1 R10 1; n V12_AON R9 2 J4 5
n U5_IN R10 2 U5 8 U5 5 C15 1; n 3V3_AON U5 1 C16 1 R11 1 J4 6; n U5_FB U5 2 R11 2 R12 1
# ---------------- boost, two phases ----------------
comp U3 "LM5122MH master" "$LM5122"; comp U4 "LM5122MH slave" "$LM5122"
for p in 1 2; do
  if [ $p = 1 ]; then U=U3; QL=Q6; QH=Q7; L=L2; RS=RS2; DB=D7; CB=C23; CV=C25; RV=R31; CVF=C27; RHO=R25; RLO=R26; RPD=R29; RSL=RSL1; RCP=RCS1; RCN=RCS2; CCS=CCS1; base=29; obase=37; RSN=R33; CSN=C41; DS=D9; RM=R35
  else U=U4; QL=Q8; QH=Q9; L=L3; RS=RS3; DB=D8; CB=C24; CV=C26; RV=R32; CVF=C28; RHO=R27; RLO=R28; RPD=R30; RSL=RSL2; RCP=RCS3; RCN=RCS4; CCS=CCS2; base=33; obase=39; RSN=R34; CSN=C42; DS=D10; RM=R36; fi
  comp $QL "IPD048N06L3 G" $DPAK; comp $QH "IPD048N06L3 G" $DPAK; comp $L "22uH PSPMAA1770-220M-CGP" "TBD:L_18x18_shared_PSPMAA1770_TMPA1265"
  comp $RS "7m 2W" $R25; comp $DB "1N4148W" "Diode_SMD:D_SOD-123"; comp $CB "0.47u 25V" $C; comp $CV "10u 25V" $C12
  comp $RV "3.3" $R; comp $CVF "1u 50V" $C; comp $RHO "0" $R; comp $RLO "0" $R; comp $RPD "10k" $R; comp $RSL "100k" $R
  comp $RCP "100" $R; comp $RCN "100" $R; comp $CCS "100p C0G" $C
  comp $RSN "4.7 DNP" $R12; comp $CSN "1n 100V DNP" $C; comp $DS "SS56 DNP" "Diode_SMD:D_SMC"; comp $RM "10k DNP" $R
  for k in 0 1 2 3; do comp C$((base+k)) "10u 50V" $C10; done
  for k in 0 1; do comp C$((obase+k)) "10u 50V" $C10; done
  n 12V_BIN $RS 1 $RV 1 $RCP 1 C$base 1 C$((base+1)) 1 C$((base+2)) 1 C$((base+3)) 1
  n CSP$p $RCP 2 $U 4 $CCS 1; n CSN$p $RCN 2 $U 3 $CCS 2; n LIN$p $RS 2 $L 1 $RCN 1
  n SW$p $L 2 $QL 2 $QH 3 $U 18 $CB 2 $RSN 1 $DS 2
  n VAMP $QH 2 C$obase 1 C$((obase+1)) 1 $CSN 2 $DS 1
  n SNB$p $RSN 2 $CSN 1
  n VIN$p $U 5 $RV 2 $CVF 1; n BUV $U 6; n SS $U 7; n COMP $U 11; n RES $U 14
  n VCC$p $U 17 $CV 1 $DB 1 $RM 1; n BST$p $U 20 $CB 1 $DB 2; n MODE$p $U 13 $RM 2
  n HO$p $U 19 $RHO 1; n QHG$p $RHO 2 $QH 1; n LO$p $U 16 $RLO 1; n QLG$p $RLO 2 $QL 1 $RPD 1
  n SLOPE$p $U 12 $RSL 1
  n GND $U 2 $U 9 $U 15 $U 21 $QL 3 $RPD 2 $RSL 2 $CVF 2 $CV 2 C$base 2 C$((base+1)) 2 C$((base+2)) 2 C$((base+3)) 2 C$obase 2 C$((obase+1)) 2
done
n SYNC U3 1 U4 8; n FB U3 10; n VCC2 U4 10
comp R43 "36.5k" $R; n RT U3 8 R43 1; n GND R43 2
comp R13 "24.9k" $R; comp R14 "3.92k" $R; comp C17 "1n" $C; n 12V_BIN R13 1; n BUV R13 2 R14 1 C17 1; n GND R14 2 C17 2
comp C19 "1u 16V" $C; comp C20 "2.2u 16V" $C; n SS C19 1; n RES C20 1; n GND C19 2 C20 2
comp R19 "49.9k 0.1%" $R; comp R20 "825 0.1%" $R; comp R21 "2.67k 0.1%" $R; comp R22 "7.50k" $R; comp R23 "7.50k" $R; comp C18 "4.7u 16V" $C
comp R24 "24.9k axial in socket" "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"; comp C21 "68n" $C; comp C22 "560p C0G" $C
n VAMP R19 1; n FBTOP R19 2 R20 1; n FB R20 2 R21 1 R23 2 C21 2 C22 2; n GND R21 2 C18 2
n VSET_PWM J3 5 R22 1; n VSF R22 2 C18 1 R23 1; n COMP R24 1 C22 1; n COMPZ R24 2 C21 1
comp C43 "330u 50V" "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"; comp C44 "330u 50V" "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"; comp C45 "330u 50V" "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"
comp F1 "15A ATM + Keystone 3568" "TBD:Keystone_3568"
n VAMP C43 1 C44 1 C45 1 F1 1; n GND C43 2 C44 2 C45 2; n VAMP_OUT F1 2 J2 1 J2 2
# BOOST_EN gate, PGD hold-down
comp Q4 "2N7002" $S23; comp Q5 "2N7002" $S23; comp R15 "100k" $R; comp R16 "100k" $R; comp R17 "1k" $R; comp R18 "100k" $R; comp Z2 "BZT52C15" "Diode_SMD:D_SOD-123"; comp D5 "BAS70" $S23
n 12V_PROT R15 1; n Q4_G Q4 1 R15 2 R16 1 Z2 1 Q5 3; n BUV Q4 3 D5 1; n GND Q4 2 Q5 2 R16 2 Z2 2 R18 2
n BOOST_EN J3 6 R17 1; n Q5_G R17 2 R18 1 Q5 1; n PGOOD D5 3 J3 7
# OVP + latch
comp R37 "5.36k" $R; comp R38 "4.70k" $R; comp R42 "trim DNP" $R; comp Z3 "BZX84B12LT1G" $S23; comp R39 "1.0k" $R; comp Q10 "MMBT3904" $S23; comp D12 "BAS70" $S23; comp R54 "10k" $R
comp Q12 "MMBT3906" $S23; comp R50 "4.7k" $R; comp R51 "10k" $R; comp R52 "47k" $R; comp R53 "10k" $R; comp JP2 "0R (latch)" $R; comp C51 "1n" $C
n VAMP R37 1; n OVS R37 2 R38 1 R42 1 Z3 3; n GND R38 2 R42 2 R39 2 Q10 2 C51 2
n OVB Z3 1 R39 1 Q10 1 JP2 2 C51 1; n OVC Q10 3 D12 3 R51 2 R54 2; n BUV D12 1; n 12V_BIN R54 1
n 12V_BIN R50 1; n Q12_E R50 2 Q12 2 R52 1; n Q12_B Q12 1 R51 1 R52 2; n Q12_C Q12 3 R53 1; n LATCH R53 2 JP2 1
# ---------------- 5 V buck ----------------
comp U6 "LM2576HVT-ADJ" "Package_TO_SOT_THT:TO-220-5_P3.4x3.7mm_StaggerOdd_Lead3.8mm_Vertical"
comp C46 "100u 50V" "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"; comp C47 "1u 50V" $C; comp L4 "150uH TMPC1206HP-151MG-D" "Inductor_SMD:L_12x12mm_H6mm"
comp D11 "SB560" "Diode_THT:D_DO-201AD_P15.24mm_Horizontal"; comp C48 "1000u 25V" "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"
comp R44 "3.32k" $R; comp R45 "1.00k" $R; comp R46 "47k" $R; comp D6 "BAS70" $S23
comp F4 "1.1A PTC 1206" "Fuse:Fuse_1206_3216Metric"; comp F5 "1.1A PTC 1206" "Fuse:Fuse_1206_3216Metric"
n 12V_PROT U6 1 C46 1 C47 1 R46 1; n SW5 U6 2 L4 1 D11 1; n GND U6 3 C46 2 C47 2 D11 2 C48 2 R45 2
n 5V_DIG L4 2 C48 1 R44 1 F4 1 F5 1; n FB5 U6 4 R44 2 R45 1; n ONOFF U6 5 R46 2 D6 1; n ENABLE D6 3
n 5V_DIG_MB1 F4 2 J3 1; n 5V_DIG_FP F5 2 J4 1
# ---------------- remote ----------------
comp U7 "BTS4140N" "Package_TO_SOT_SMD:SOT-223-3_TabPin2"; comp C49 "100n 100V" $C12; comp C50 "10n 100V" $C
comp Q11 "2N7002" $S23; comp R47 "1k" $R; comp R48 "100k" $R; comp J5 "2p 5.08mm" "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MSTBA-2,5-2-G-5.08_1x02_P5.08mm_Horizontal"
n 12V_PROT U7 2 U7 4 C49 1; n U7_IN U7 1 Q11 3; n AMP_REMOTE U7 3 C50 1 J5 1; n GND C49 2 C50 2 Q11 2 R48 2 J5 2
n REMOTE_EN J3 8 R47 1; n Q11_G R47 2 R48 1 Q11 1
# ---------------- connectors ----------------
comp J2 "Mini-Fit Jr 2x2" "Connector_Molex:Molex_Mini-Fit_Jr_5566-04A_2x02_P4.20mm_Vertical"
comp J3 "Micro-Fit 2x4 (MB1)" "Connector_Molex:Molex_Micro-Fit_3.0_43045-0812_2x04_P3.00mm_Vertical"
comp J4 "Micro-Fit 2x4 (FP)" "Connector_Molex:Molex_Micro-Fit_3.0_43045-0812_2x04_P3.00mm_Vertical"
n GND J2 3 J2 4 J3 2 J3 4 J4 2 J4 4; n ENABLE J4 7
# ---------------- output ----------------
echo '(export (version "E")'
echo '  (design (source "pcb/tools/gen_mb2.sh") (date "2026-12-01") (tool "gen_mb2.sh, check before use"))'
echo '  (components'; printf '%s' "$COMPS"; echo '  )'
echo '  (nets'; i=1; for k in "${ORDER[@]}"; do echo "    (net (code \"$i\") (name \"$k\")${NET[$k]})"; i=$((i+1)); done; echo '  )'
echo ')'
