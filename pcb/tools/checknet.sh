#!/usr/bin/env bash
# Structural checks for a KiCad export netlist: bracket balance, declared vs used refs, 2-pin parts with exactly 2 nodes.
f="$1"; t=$(mktemp -d)
echo "open=$(tr -cd '(' < "$f" | wc -c) close=$(tr -cd ')' < "$f" | wc -c) comps=$(grep -c '(comp ' "$f") nets=$(grep -c '(net (code' "$f")"
grep -oE '\(comp \(ref "[^"]+"' "$f" | grep -oE '"[^"]+"' | sort > $t/decl
echo "duplicate refs: $(uniq -d $t/decl | tr '\n' ' ')"
grep -oE '\(node \(ref "[^"]+"' "$f" | grep -oE '"[^"]+"' | sort -u > $t/used
echo "declared but unused: $(comm -23 <(sort -u $t/decl) $t/used | tr '\n' ' ')"
echo "used but undeclared: $(comm -13 <(sort -u $t/decl) $t/used | tr '\n' ' ')"
echo "two-pin parts not used exactly twice:"
grep -oE '\(node \(ref "(R|C|L|FB|RA|RU|RM|CB)[A-Za-z0-9]*"\) \(pin "[^"]+"\)' "$f" | sort | uniq -c | awk '$1>1{print "  duplicate pin:",$0}'
grep -oE '\(node \(ref "(R|C|L|FB|RA|RU|RM|CB)[A-Za-z0-9]*"\)' "$f" | sort | uniq -c | awk '$1!=2{print "  ",$0}'
echo "pins on more than one net:"
grep -oE '\(net \(code "[0-9]+"\) \(name "[^"]+"\)|\(node \(ref "[^"]+"\) \(pin "[^"]+"\)' "$f" | awk '/\(net/{net=$0;next}{print $0}' | sort | uniq -c | awk '$1>1{print "  ",$0}'
