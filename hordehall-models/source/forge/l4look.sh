#!/bin/bash
# l4look.sh : the four in their halls (dance and walk) -> tmp/l4.png
cd /root/w/forge; h(){ SZ=1206x2609 CROP=100,760,1106,1500 K=0.9 COL=1 timeout 60 ./dh.sh l4_$1 hall=$2 no=$3 kinds=$4 moves=0 beats=0.3 first=-7 "${@:5}" >/dev/null 2>&1; }
A=raiser,doorman,ramhorn,cinderling,powderback,censer
h a crypt 1 $A & h b crypt 1 $A rush=1 & wait; h c belfry 6 shade,hush,ringer & h d belfry 6 shade,hush,ringer rush=1 & wait; h e orangery 3 sprout,briar,plater & h f orangery 3 sprout,briar,plater rush=1 & wait
/root/w/v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(1810,1998))
for i,k in enumerate('abcdef'): W.paste(Image.open(f'/root/w/tmp/dh_l4_{k}.png').convert('RGB'),(i%2*905,i//2*666))
W.save('/root/w/tmp/l4.png')"
