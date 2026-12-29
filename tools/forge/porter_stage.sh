#!/bin/bash
# porter_stage.sh out who [args]: a still of the real game with carriers placed at chosen distances
timeout 60 xvfb-run -a -s "-screen 0 1400x1800x24" $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --path $HOME/w/game_test/game --audio-driver Dummy --rendering-driver opengl3 --resolution 780x1688 -s tests/porterstage.gd -- out=$1 who=$2 size=780x1688 "${@:3}" </dev/null 2>&1 | grep -iE "error" | grep -v "leaked\|RID" | head -5
