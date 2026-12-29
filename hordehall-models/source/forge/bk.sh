#!/bin/bash
# bk.sh model height : the boss in hall light, front and three quarters, with and without the shine -> tmp/bk_<model>.png
M=$1; H=$2; cd /root/w/forge; for l in hall boss; do ./cs.sh $M look=$l out=/root/w/tmp/bk_${M}_$l views=${V:-0:4,50:10} fit=$(python3 -c "print($H*${Z:-1.2})") h=$(python3 -c "print($H*.5)") size=560x700; done; cd /root/w/tmp; /root/w/v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(2240,700))
for i,n in enumerate(['hall_rest0','boss_rest0','hall_rest1','boss_rest1']): W.paste(Image.open(f'bk_${M}_{n}_000.png').convert('RGB'),(i*560,0))
W.save('bk_$M.png')"
