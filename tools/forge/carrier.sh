#!/bin/bash
# carrier.sh out key=value... : the carrier in hall light, dyed
G=$HOME/w/game_test/game; O=$1; shift; cp $HOME/w/forge/out/carrier.bin $G/models/; cp $HOME/w/forge/godot/carrierstudio.gd $G/tests/; cp $HOME/w/forge/godot/crowd.gdshader $G/view/crowd.gdshader
SZ=400x480; for x in "$@"; do case $x in size=*) SZ=${x#size=};; esac; done
timeout 80 xvfb-run -a -s "-screen 0 1400x1400x24" $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --path $G --audio-driver Dummy --rendering-driver opengl3 --resolution $SZ -s tests/carrierstudio.gd -- model=carrier look=hall out=$O size=$SZ "$@" </dev/null 2>&1 | grep -iE "error" | grep -v "leaked\|RID\|cleanup" | head -5
