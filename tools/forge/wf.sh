#!/bin/bash
# wf.sh models... : my moves in my own copy of the game, nine seconds of halls 1, 3 and 4 written down and measured
G=$HOME/w/game_test/walkfork/game; cd $HOME/w/forge
for m in "$@"; do cp out/$m.bin $G/models/; done
t(){ timeout 85 xvfb-run -a -s "-screen 0 800x1400x24" $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --path $G --audio-driver Dummy --rendering-driver opengl3 --resolution 390x844 -s tests/film.gd -- out=/tmp/wq_ from=${FROM:-14} take=${TAKE:-9} size=390x844 nopic=1 trace=/tmp/wt_$2.json hall=$1 no=$2 </dev/null 2>&1 | grep -i "script\|parse" | head -3; }
t crypt 1 & t orangery 3 & t vault 4 & wait
for i in 1 3 4; do timeout 60 ../v/bin/python motion.py /tmp/wt_$i.json 2>&1 | cut -c1-330 & done; wait
