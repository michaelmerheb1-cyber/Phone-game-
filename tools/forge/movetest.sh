#!/bin/bash
# movetest.sh : my newest models + the smoother moves in the test copy, then twelve seconds of every hall written down and measured
cd $HOME/w/forge; G=$HOME/w/game_test/game; cp godot/film.gd $G/tests/
for m in cinderling censer ramhorn powderback doorman raiser singer drip briar sprout lancer rime mimic penny shade hush mender plater smith crankman ringer; do cp out/$m.bin $G/models/; done
t(){ ./film.sh /tmp/x_ ${FROM:-14} ${TAKE:-12} nopic=1 trace=/tmp/tn_$3.json hall=$1 no=$2 </dev/null 2>&1 | grep -v Leaked | head -3; }
(t crypt 1 h1 & t choir 2 h2 & t orangery 3 h3 & wait); (t vault 4 h4 & t treasury 5 h5 & t belfry 6 h6 & wait)
for i in 1 2 3 4 5 6; do timeout 100 ../v/bin/python motion.py /tmp/tn_h$i.json > /tmp/mn_$i.txt 2>&1 & done; wait
cat /tmp/mn_?.txt | grep -v "median   0.0 max   0.0" | cut -c1-420
