#!/bin/bash
# deaths.sh hall no model : the boss dies in the game, ten pictures a second -> tmp/death_<model>.png
cp $HOME/w/forge/godot/film.gd $HOME/w/game_test/game/tests/; SZ=390x844 $HOME/w/forge/film.sh $HOME/w/tmp/dd_$3_ 9.0 3.2 fps=10 hall=$1 no=$2 jump=5 kill=9 nohud=1 | grep -v Leaked
$HOME/w/v/bin/python - <<Q
from PIL import Image; import glob
L=sorted(glob.glob('$HOME/w/tmp/dd_$3_*.png'))[::2][:16]; W=Image.new('RGB',(8*260,2*300))
for i,f in enumerate(L): W.paste(Image.open(f).convert('RGB').crop((20,60,370,464)).resize((260,300)),(i%8*260,i//8*300))
W.save('$HOME/w/tmp/death_$3.png')
Q
