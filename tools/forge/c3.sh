#!/bin/bash
# c3.sh model... : bake again, four sides, attack and death -> tmp/c3_<m>.png
cd $HOME/w/forge; m=$1; timeout 170 ../v/bin/python crowdbin.py $m 1024 $2 </dev/null 2>&1 | tail -5; ./look3.sh $m; for c in lunge die walk; do ./moves_sheet.sh ../tmp/c3_${m}_$c.png $c $m </dev/null >/dev/null; done
../v/bin/python -c "
from PIL import Image
L=[Image.open(f'../tmp/{f}.png').convert('RGB') for f in ('look3_$m','c3_${m}_lunge','c3_${m}_die','c3_${m}_walk')]; W=Image.new('RGB',(1900,sum(a.height for a in L))); y=0
for a in L: W.paste(a,(0,y)); y+=a.height
W.save('../tmp/c3_$m.png')"; echo ok $m
