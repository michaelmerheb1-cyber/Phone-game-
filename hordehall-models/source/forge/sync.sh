#!/bin/bash
# puts the newest models in the test copy of the game
G=/root/w/game_test/game; cp /root/w/forge/godot/keeper.gd $G/view/; cp /root/w/forge/godot/studio.gd /root/w/forge/godot/film.gd $G/tests/ 2>/dev/null
[ "$1" = keepers ] && set -- bellkeeper grinder cantor sexton glazier
[ "$1" = guns ] && set -- gun_chain gun_rapid gun_fan gun_heavy gun_lens
for m in "$@"; do cp /root/w/forge/out/$m.glb /root/w/forge/out/$m.png /root/w/forge/out/${m}_n.png $G/models/; done
timeout 110 /root/w/dl/Godot_v4.8-stable_linux.x86_64 --headless --path $G --import 2>&1 | grep -iE "error|warn" | grep -v "leak\|RID" | head
