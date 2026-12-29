#!/bin/bash
# six.sh out [rush=1 ...]  the six halls with their own monsters at the phone's real size
O=$1; shift; cd /root/w/forge
h(){ SZ=1206x2609 CROP=100,760,1106,1500 K=0.9 COL=1 timeout 60 ./dh.sh s_${O}_$1 hall=$2 no=$1 kinds=$3 moves=0 beats=0.3 first=-7 "${@:4}" >/dev/null 2>&1; }
h 1 crypt censer,ramhorn,cinderling,powderback,doorman,raiser "$@" & h 2 choir singer,drip,mender "$@" & h 3 orangery briar,sprout,plater "$@" & wait
h 4 vault lancer,rime,smith "$@" & h 5 treasury mimic,penny,crankman "$@" & h 6 belfry shade,hush,ringer "$@" & wait
/root/w/v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(1830,2020))
for i in range(6): W.paste(Image.open(f'/root/w/tmp/dh_s_${O}_{i+1}.png').convert('RGB'),((i%2)*915,i//2*673))
W.save('/root/w/tmp/r4/$O.png')"
