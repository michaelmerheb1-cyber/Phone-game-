#!/bin/bash
# shipcrowd.sh models...  into the shared folder, for the game's thread
D=/mnt/project-files/hordehall-models; mkdir -p $D/crowd $D/godot
for m in "$@"; do cp /root/w/forge/out/$m.bin /root/w/forge/out/$m.png /root/w/forge/out/${m}_far.png $D/crowd/; [ -f /root/w/forge/out/${m}_gloss.png ] && cp /root/w/forge/out/${m}_gloss.png $D/crowd/; done;  ls -la $D/crowd
