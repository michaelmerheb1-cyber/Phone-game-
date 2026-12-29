#!/bin/bash
# sexton_look.sh [game seconds] : studio front side back + game picture
cd $HOME/w/forge; ./sync.sh sexton gun_heavy </dev/null; ./st.sh models=sexton,gun_heavy attach=gun size=640x700 out=$HOME/w/tmp/sxs views=0:0,90:0,180:0 fit=2.5 h=1.03 </dev/null
./st.sh models=sexton,gun_heavy attach=gun size=960x700 out=$HOME/w/tmp/sxc views=180:28,215:25 fit=2.0 h=1.1 </dev/null
$HOME/w/v/bin/python tile.py $HOME/w/tmp/v_sexton.png 3 $HOME/w/tmp/sxs_0_000.png $HOME/w/tmp/sxs_1_000.png $HOME/w/tmp/sxs_2_000.png; $HOME/w/v/bin/python tile.py $HOME/w/tmp/sxc.png 2 $HOME/w/tmp/sxc_0_000.png $HOME/w/tmp/sxc_1_000.png
SZ=780x1688 timeout 80 ./film.sh $HOME/w/tmp/se_ ${1:-8} .3 fps=30 nohud=1 keeper=sexton </dev/null | grep -v Leak
