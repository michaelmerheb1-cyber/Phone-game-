#!/bin/bash
# imq.sh model fit h : walk (front, side), sway, lunge, die in rows
M=$1; cd $HOME/w/forge; export SZ=230x250 COL=10
for q in "walk 20:14 a" "walk 90:5 b" "sway 10:16 c" "lunge 25:14 d" "die 25:18 e"; do set -- $q $1; (./strip.sh $M $1 10 $2 fit=${F:-2.4} h=${HH:-.62} </dev/null >/dev/null 2>&1; mv $HOME/w/tmp/strip_${M}_$1.png /tmp/iq_$3.png); done
$HOME/w/v/bin/python -c "
from PIL import Image
L=[Image.open(f'/tmp/iq_{k}.png').convert('RGB') for k in 'abcde']; W=Image.new('RGB',(L[0].size[0],sum(a.size[1] for a in L))); y=0
for a in L: W.paste(a,(0,y)); y+=a.size[1]
W.save('$HOME/w/tmp/iq_$M.png')"
