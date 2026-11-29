#!/usr/bin/env bash
# Desk CAN test: flash sniffer + desk-sender, record with capture.py, verify with soakcheck.py.
# Run inside `nix develop` from probe/:  bash tools/desk-check.sh <seconds> <label> [noflash]
# Both 30-pin ESP32 boards are interchangeable (2026-11-27); default MAC mapping for this two-board desk test:
#   sniffer (listen-only)  40:22:d8:ff:43:50  ZAVE USB-C board (override with SNIFFER_MAC)
#   sender (desk only)     c8:f0:9e:30:5b:00  older micro-USB board (override with SENDER_MAC)
set -euo pipefail
cd "$(dirname "$0")/.."
secs=${1:-120}; label=${2:-desk}; flash=${3:-flash}
PROBE_MAC=${SNIFFER_MAC:-40:22:d8:ff:43:50}; BENCH_MAC=${SENDER_MAC:-c8:f0:9e:30:5b:00}
PROBE=""; BENCH=""
for p in /dev/ttyUSB*; do
  mac=$(esptool.py --port "$p" read_mac 2>/dev/null | grep -m1 "MAC:" | awk '{print $2}')
  [ "$mac" = "$PROBE_MAC" ] && PROBE=$p
  [ "$mac" = "$BENCH_MAC" ] && BENCH=$p
done
echo "PROBE=$PROBE BENCH=$BENCH"
[ -n "$PROBE" ] && [ -n "$BENCH" ] || { echo "board(s) missing"; exit 1; }
if [ "$flash" = flash ]; then
  idf.py -C sniffer build 2>&1 | grep -E "warning:|error:|Project build complete"
  idf.py -C desk-sender build 2>&1 | grep -E "warning:|error:|Project build complete"
  idf.py -C sniffer -p "$PROBE" flash 2>&1 | grep -E "MAC:|rror"
  idf.py -C desk-sender -p "$BENCH" flash 2>&1 | grep -E "MAC:|rror"
fi
mkdir -p test-runs
slog=test-runs/$(date +%Y%m%d_%H%M)_${label}-sender.log
canpy tools/serlog.py "$BENCH" "$slog" $((secs + 8)) &
sleep 1
canpy tools/capture.py --port "$PROBE" --label "$label" --duration "$secs" --expect-mac "$PROBE_MAC" --out-root test-runs < /dev/null
wait
d=$(ls -d test-runs/*_"$label" | tail -1)
canpy tools/soakcheck.py "$d" "$slog"
echo "recovered lines: $(grep -c RECOVERED "$d/status.log" || true)   rejected lines: $(grep -c ' BAD ' "$d/status.log" || true)"
grep ' BAD ' "$d/status.log" | head -5 || true
