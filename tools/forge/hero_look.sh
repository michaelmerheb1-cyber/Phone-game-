#!/bin/bash
# hero_look.sh : beside the sheet and in the game -> tmp/t1.png t2.png hs_c.png
cd ~/w/forge; ./view.sh 2>&1 | tail -2; ./sync.sh bellkeeper gun_chain; SZ=780x1688 ./film.sh ~/w/tmp/hs_ ${1:-8} .3 fps=30 nohud=1 ${@:2} | grep -v Leak; cd ~/w/tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('hs_0001.png').convert('RGB'); a.crop((${B:-150,850,630,1330})).resize((1200,1200),3).save('hs_c.png')"
