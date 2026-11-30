#!/bin/bash
# carousel_pngs.sh <dm-carousel-mood dir> <out dir>: one PNG per slide (slide n is on screen from n-1 to n s).
set -e
d=$1; o=$2; mkdir -p "$o"
n=$(grep -o 'data-duration="[0-9]*"' "$d/index.html" | head -1 | grep -o '[0-9]*')
at=$(python3 -c "print(','.join(str(i+0.5) for i in range($n)))")
cd "$d"; npx hyperframes snapshot --at "$at" >/tmp/dm-snap.log 2>&1
i=1; for f in $(grep -o '/[^ ]*frame-[0-9]*-at-[0-9.]*s.png' /tmp/dm-snap.log | awk '!s[$0]++' | head -n $n); do cp "$f" "$o/slide-$i.png"; i=$((i+1)); done
rm -rf .hyperframes; ls "$o"
