#!/bin/bash
# st.sh key=value ...   runs the studio
cp $HOME/w/forge/godot/figure.gdshader $HOME/w/game_test/game/view/; cp $HOME/w/forge/godot/*.gd $HOME/w/game_test/game/tests/ 2>/dev/null
SZ=560x620; for x in "$@"; do case $x in size=*) SZ=${x#size=};; esac; done
timeout ${T:-100} xvfb-run -a -s "-screen 0 1400x1400x24" $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --path $HOME/w/game_test/game --audio-driver Dummy --rendering-driver opengl3 --resolution $SZ -s tests/studio.gd -- "$@" 2>&1 | grep -iE "error|warn" | grep -v "leaked\|RID\|cleanup\|ObjectDB\|in use\|V-Sync" | head -${N:-12}
