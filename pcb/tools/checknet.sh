#!/usr/bin/env bash
# Structural checks for a KiCad export netlist: bracket balance, declared vs used refs,
# two-pin parts (R, C, L, FB ...) on exactly two nets, and no pin on more than one net.
# Parts with a pin number above 2 (for example a 4-pin common-mode choke) are not treated as two-pin.
f="$1"; t=$(mktemp -d)
echo "open=$(tr -cd '(' < "$f" | wc -c) close=$(tr -cd ')' < "$f" | wc -c) comps=$(grep -c '(comp ' "$f") nets=$(grep -c '(net (code' "$f")"
grep -oE '\(comp \(ref "[^"]+"' "$f" | grep -oE '"[^"]+"' | sort > "$t/decl"
grep -oE '\(node \(ref "[^"]+"' "$f" | grep -oE '"[^"]+"' | sort -u > "$t/used"
echo "duplicate refs: $(uniq -d "$t/decl" | tr '\n' ' ')"
echo "declared but unused: $(comm -23 <(sort -u "$t/decl") "$t/used" | tr '\n' ' ')"
echo "used but undeclared: $(comm -13 <(sort -u "$t/decl") "$t/used" | tr '\n' ' ')"
grep -oE '\(node \(ref "[^"]+"\) \(pin "([3-9]|[1-9][0-9]+)"\)' "$f" | grep -oE 'ref "[^"]+"' | sort -u > "$t/multi"
echo "two-pin parts not used exactly twice:"
grep -oE '\(node \(ref "(R|C|L|FB|RA|RU|RM|CB)[A-Za-z0-9]*"\) \(pin "[^"]+"\)' "$f" | sort | uniq -c | awk '$1>1{print "  duplicate pin:",$0}'
grep -oE '\(node \(ref "(R|C|L|FB|RA|RU|RM|CB)[A-Za-z0-9]*"\)' "$f" | grep -v -F -f <(sed 's/^/(node (/; s/$/)/' "$t/multi"; echo '@@none@@') | sort | uniq -c | awk '$1!=2{print "  ",$0}'
echo "pins on more than one net:"
grep -oE '\(node \(ref "[^"]+"\) \(pin "[^"]+"\)' "$f" | sort | uniq -d
rm -rf "$t"
