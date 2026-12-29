#!/bin/bash
# mon.sh models...  puts crowd models in the test copy and imports
G=$HOME/w/game_test/game; cp $HOME/w/forge/godot/{crowd,boss}.gdshader $G/view/; cp $HOME/w/forge/godot/figure.gdshader $HOME/w/forge/godot/keeper.gd $G/view/
for m in "$@"; do cp $HOME/w/forge/out/$m.bin $G/models/; cp $HOME/w/forge/out/$m.png $G/textures/; cp $HOME/w/forge/out/${m}_far.png $G/textures/; [ -f $HOME/w/forge/out/${m}_gloss.png ] && cp $HOME/w/forge/out/${m}_gloss.png $G/textures/; done
timeout 110 $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --headless --path $G --import 2>&1 | grep -iE "error" | grep -v "leak\|RID" | head -5
