#!/bin/bash
# The heaviest moments of the rushes in halls 2 to 6. Keep them under about 350,000 triangles. tools/play/triangles.sh SEED...
cd "$(dirname "$0")/../.."; d=$(mktemp -d)
for s in "${@:-8}"; do for h in "choir 2" "orangery 3" "vault 4" "treasury 5" "belfry 6"; do set -- $h
(timeout 240 xvfb-run -a -s "-screen 0 800x1700x24" godot4 --path game --rendering-driver opengl3 --audio-driver Dummy --resolution 390x844 -s tests/shots.gd -- out=$d/$2_$s size=804x1748 safe=62,34 seed=$s tail=4 lesson=9 hall=$1 no=$2 runes=heavy:$2,crank:$2 plan=95,103,180,188,196,204 2>&1 | grep "^saved" | sed "s/saved/hall $2 seed $s at/") & done; wait; done > $d/all.txt
sed 's/.*tris \([0-9]*\).*/\1 &/' $d/all.txt | sort -rn | head -6; rm -rf "$d"
