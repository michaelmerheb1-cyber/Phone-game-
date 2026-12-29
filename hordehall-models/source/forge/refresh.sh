#!/bin/bash
# refresh.sh : takes the newest shared game as my own test copy, then lets each model bring its own stride
D=/root/w/game_test/new_$$; mkdir -p $D; cp -r /mnt/project-files/hordehall-game/game $D/; S=$D/game
cp /root/w/forge/godot/{studio,film,crowdstudio,kcost}.gd $S/tests/
[ -d /root/w/game_test/game/.godot ] && cp -r /root/w/game_test/game/.godot $S/ 2>/dev/null
python3 /root/w/forge/gamepatch.py $S/view/hall_view.gd
mv /root/w/game_test/game /root/w/game_test/old_$$; mv $S /root/w/game_test/game; rmdir $D
