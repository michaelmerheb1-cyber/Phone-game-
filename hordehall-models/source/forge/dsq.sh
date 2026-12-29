#!/bin/bash
cd ~/w/forge; ./mon.sh doorman singer; q(){ SZ=780x1688 CROP=0,380,780,1200 K=0.9 COL=1 ./dh.sh $1 hall=$2 no=$3 kinds=$4 moves=1 beats=0.3 hot=0 first=-6 >/dev/null; }
(q dor crypt 1 doorman,cinderling,cinderling & q sin choir 2 drip,singer,drip & ./cview.sh doorman 08-doorman.png 1000 170 1.8 250 760 1290 </dev/null & wait); ./cview.sh singer 17-drowned-singer.png 990 40 2.0 315 750 1250 </dev/null; cd ../tmp; ../v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(1600,1500)); W.paste(Image.open('dh_dor.png').resize((800,841)),(0,0)); W.paste(Image.open('dh_sin.png').resize((800,841)),(800,0))
for i,n in enumerate(('doorman','singer')): W.paste(Image.open(f'v_{n}.png').crop((0,700,1800,1400)).resize((800,311)),(i*800,845)); W.paste(Image.open(f'v_{n}.png').crop((0,0,1800,700)).resize((800,311)),(i*800,1160))
W.save('dsq.png')"
