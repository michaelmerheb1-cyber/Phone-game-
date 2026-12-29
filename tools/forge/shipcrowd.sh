#!/bin/bash
# shipcrowd.sh models...  into the shared folder, for the game's thread
D=/mnt/project-files/hordehall-models; mkdir -p $D/crowd $D/godot
for m in "$@"; do cp $HOME/w/forge/out/$m.bin $HOME/w/forge/out/$m.png $HOME/w/forge/out/${m}_far.png $D/crowd/; [ -f $HOME/w/forge/out/${m}_gloss.png ] && cp $HOME/w/forge/out/${m}_gloss.png $D/crowd/; done; cp $HOME/w/forge/godot/{boss.gdshader,crowd.gdshader,keeper.gd,figure.gdshader} $D/godot/; ls -la $D/crowd
