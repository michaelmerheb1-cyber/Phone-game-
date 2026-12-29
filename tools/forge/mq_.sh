#!/bin/bash
# mq_.sh model : close look and four move rows -> tmp/mq_<model>.png
cd $HOME/w/forge; M=$1
./cs.sh $M clip=walk frames=2 views=0:30,30:12 out=$HOME/w/tmp/mqc_$M size=470x560 fit=${2:-3.4} h=${3:-1.3} >/dev/null 2>&1
for c in walk lunge die sway pull; do timeout 60 ./moves_sheet.sh $HOME/w/tmp/mqr_${M}_$c.png $c $M </dev/null >/dev/null 2>&1; done
$HOME/w/v/bin/python - <<Q
from PIL import Image
L=[Image.open(f'$HOME/w/tmp/mqc_${M}_walk{i}_00{j}.png').convert('RGB') for i,j in ((0,0),(1,0),(0,1),(1,1))]; S=[Image.open(f'$HOME/w/tmp/mqr_${M}_{k}.png').convert('RGB') for k in ('walk','lunge','die','sway','pull')]
W=Image.new('RGB',(1900,560+sum(s.height for s in S)))
for i,a in enumerate(L): W.paste(a,(i*475,0))
y=560
for s in S: W.paste(s,(0,y)); y+=s.height
W.save('$HOME/w/tmp/mq_$M.png')
Q
