#!/bin/bash
# dh.sh name key=value... : a full dancing hall from the game's camera -> tmp/dh_<name>.png (one picture per beat step)
N=$1; shift; O=$HOME/w/tmp/dhf_$N; rm -f ${O}_*; cp $HOME/w/forge/godot/dancehall.gd $HOME/w/game_test/game/tests/
timeout 100 xvfb-run -a -s "-screen 0 1400x1400x24" $HOME/w/dl/Godot_v4.8-stable_linux.x86_64 --path $HOME/w/game_test/game --audio-driver Dummy --rendering-driver opengl3 --resolution ${SZ:-390x844} -s tests/dancehall.gd -- out=${O}_ size=${SZ:-390x844} "$@" </dev/null 2>&1 | grep -iE "error|at:" | grep -v "leaked\|RID\|cleanup\|ObjectDB\|in use\|V-Sync" | head -5
$HOME/w/v/bin/python - <<Q
from PIL import Image; import glob
L=sorted(glob.glob('${O}_*.png')); n=len(L); c=min(n,${COL:-8}); x0,y0,x1,y1=${CROP:-20,150,370,560}; w,h=x1-x0,y1-y0; k=${K:-0.68}*1.0; W=Image.new('RGB',(int(c*w*k),int((n+c-1)//c*h*k)))
for i,f in enumerate(L): W.paste(Image.open(f).convert('RGB').crop((x0,y0,x1,y1)).resize((int(w*k),int(h*k)),3),(int(i%c*w*k),int(i//c*h*k)))
W.save('$HOME/w/tmp/dh_$N.png')
Q
