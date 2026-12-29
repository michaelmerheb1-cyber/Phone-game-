#!/bin/bash
# cs.sh model key=value...  crowd studio
G=$HOME/w/game_test/game; M=$1; shift; cp $HOME/w/forge/out/$M.bin $G/models/; cp $HOME/w/forge/godot/crowdstudio.gd $G/tests/; cp $HOME/w/forge/godot/crowd_plain.gdshader $HOME/w/forge/godot/crowd.gdshader $HOME/w/forge/godot/boss.gdshader $G/view/
SZ=560x620; for x in "$@"; do case $x in size=*) SZ=${x#size=};; esac; done
timeout ${T:-100} xvfb-run -a -s "-screen 0 1400x1400x24" $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --path $G --audio-driver Dummy --rendering-driver opengl3 --resolution $SZ -s tests/crowdstudio.gd -- model=$M "$@" 2>&1 | grep -iE "error|warn" | grep -v "leaked\|RID\|cleanup\|ObjectDB\|in use\|V-Sync" | head -${N:-12}
