#!/bin/bash
# film.sh out from take [args]  -> frames out0000.png ... from the real game
O=$1; F=$2; K=$3; shift 3; rm -f ${O}[0-9]*.png
timeout 115 xvfb-run -a -s "-screen 0 1400x1400x24" /root/w/dl/Godot_v4.8-stable_linux.x86_64 --path /root/w/game_test/game --audio-driver Dummy --rendering-driver opengl3 --resolution ${SZ:-390x844} -s tests/bossfilm.gd -- out=$O from=$F take=$K size=${SZ:-390x844} "$@" 2>&1 | grep -iE "error|warn" | grep -v "leaked\|RID\|cleanup\|ObjectDB\|in use\|V-Sync" | head
