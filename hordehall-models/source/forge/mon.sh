#!/bin/bash
# mon.sh models...  puts crowd models in the test copy and imports
G=/root/w/game_test/game
for m in "$@"; do cp /root/w/forge/out/$m.bin $G/models/; cp /root/w/forge/out/$m.png $G/textures/; cp /root/w/forge/out/${m}_far.png $G/textures/; [ -f /root/w/forge/out/${m}_gloss.png ] && cp /root/w/forge/out/${m}_gloss.png $G/textures/; done
timeout 110 /root/w/dl/Godot_v4.8-stable_linux.x86_64 --headless --path $G --import 2>&1 | grep -iE "error" | grep -v "leak\|RID" | head -5
