#!/bin/bash
# Pictures of the real game, played by the computer player. Needs xvfb-run and Pillow.
#   tools/play/stills.sh OUT.jpg hall=choir no=2 seed=5 runes=side:2,crank:2 plan=100,130,195,212
# hall and no: crypt 1, choir 2, orangery 3, vault 4, treasury 5, belfry 6. plan: seconds into the hall (rush about 87 to 103, boss from about 201)
# More switches: lesson=9 hides the first-run tips, put=mender walks one monster up, kill=212 makes the boss fall, nobell=1, screen=shop,keep
# It refills his health below 40 %, so don't judge damage by these pictures.
cd "$(dirname "$0")/../.."; out=$1; shift; d=$(mktemp -d)
timeout 240 xvfb-run -a -s "-screen 0 800x1700x24" godot4 --path game --rendering-driver opengl3 --audio-driver Dummy --resolution 390x844 -s tests/shots.gd -- out=$d/s size=804x1748 safe=62,34 lesson=9 tail=3 "$@" 2>&1 | grep -E "^saved|SCRIPT ERROR|SHADER ERROR|Parse"
python3 - "$d" "$out" <<'P'
import sys, glob
from PIL import Image
key = lambda f: float(f.split("/s_")[1][:-4].replace("_", ".", 1)) if f.split("/s_")[1][:1].isdigit() else 1e9
L = sorted(glob.glob(sys.argv[1] + "/s_*.png"), key=key)
if not L: sys.exit("no pictures: see the lines above")
W = Image.new("RGB", (390 * len(L), 848))
for i, f in enumerate(L): W.paste(Image.open(f).convert("RGB").resize((390, 848)), (i * 390, 0))
W.save(sys.argv[2], quality=90); print(sys.argv[2], len(L), "pictures")
P
rm -rf "$d"
