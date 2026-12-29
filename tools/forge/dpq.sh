#!/bin/bash
# dpq.sh model hall no kinds : near views, then the hall calm and rushing at phone size -> tmp/dpq_<model>.png
cd $HOME/w/forge; M=$1; ./mon.sh $M >/dev/null 2>&1; H=${5:-1.0}; F=${6:-2.4}
SZ=420x460 ./strip.sh $M walk 1 0:20 fit=$F h=$H </dev/null >/dev/null 2>&1; cp ../tmp/strip_${M}_walk.png /tmp/${M}a.png; SZ=420x460 ./strip.sh $M walk 1 35:20 fit=$F h=$H </dev/null >/dev/null 2>&1; cp ../tmp/strip_${M}_walk.png /tmp/${M}b.png
q(){ SZ=1206x2609 CROP=100,760,1106,1500 K=0.9 COL=1 ./dh.sh dq$1 hall=$2 no=$3 kinds=$4 moves=1 beats=0.3 hot=$5 first=-7 $6 >/dev/null 2>&1; }
q ${M}0 $2 $3 $4 0; q ${M}1 $2 $3 $4 1 rush=1
$HOME/w/v/bin/python - <<P
from PIL import Image
a,b=[Image.open('/tmp/${M}%s.png'%k).convert('RGB') for k in 'ab']; c,d=[Image.open('$HOME/w/tmp/dh_dq${M}%d.png'%k).convert('RGB') for k in (0,1)]; w=c.size[0]; W=Image.new('RGB',(w*2,460+c.size[1])); W.paste(a,(0,0)); W.paste(b,(440,0)); W.paste(c,(0,460)); W.paste(d,(w,460)); W.save('$HOME/w/tmp/dpq_$M.png')
P
