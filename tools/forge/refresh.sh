#!/bin/bash
# refresh.sh : takes the newest shared game as my own test copy, then lets each model bring its own stride
D=$HOME/w/game_test/new_$$; mkdir -p $D; cp -r /mnt/project-files/hordehall-game/game $D/; S=$D/game
cp $HOME/w/forge/godot/{studio,film,crowdstudio,kcost}.gd $S/tests/
[ -d $HOME/w/game_test/game/.godot ] && cp -r $HOME/w/game_test/game/.godot $S/ 2>/dev/null
python3 $HOME/w/forge/gamepatch.py $S/view/hall_view.gd
mv $HOME/w/game_test/game $HOME/w/game_test/old_$$; mv $S $HOME/w/game_test/game; rmdir $D
