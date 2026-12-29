#!/bin/bash
# puts the newest models in the test copy of the game
G=$HOME/w/game_test/game; cp $HOME/w/forge/godot/figure.gdshader $HOME/w/forge/godot/keeper.gd $G/view/; cp $HOME/w/forge/godot/studio.gd $HOME/w/forge/godot/film.gd $G/tests/ 2>/dev/null
[ "$1" = keepers ] && set -- bellkeeper grinder cantor sexton glazier
[ "$1" = guns ] && set -- gun_chain gun_rapid gun_fan gun_heavy gun_lens
for m in "$@"; do cp $HOME/w/forge/out/$m.glb $HOME/w/forge/out/$m.png $HOME/w/forge/out/${m}_n.png $G/models/; done
timeout 110 $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --headless --path $G --import 2>&1 | grep -iE "error|warn" | grep -v "leak\|RID" | head
