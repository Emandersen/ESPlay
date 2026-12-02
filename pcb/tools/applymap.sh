#!/usr/bin/env bash
# Rename ESP32 pin names (GPIO26 ...) to socket pin numbers in KiCad netlists.
# Usage: applymap.sh <map.sed> <netlist>...   (devmap38.sed = 38-pin DevKitC socket, devmap.sed = 30-pin DOIT socket)
map="$1"; shift
for f in "$@"; do sed -i -f "$map" "$f"; done
