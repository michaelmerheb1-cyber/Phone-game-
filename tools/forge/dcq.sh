#!/bin/bash
# dcq.sh : drip and the two carriers in their halls and close up -> tmp/dcq.png
cd $HOME/w/forge; export SZ=1206x2609 CROP=100,760,1106,1500 K=0.9 COL=1; (./dh.sh drb hall=choir no=2 kinds=drip,singer moves=1 beats=0.3 hot=0 first=-7 >/dev/null & ./dh.sh cab hall=crypt no=1 kinds=smith,crankman,mender,ringer moves=1 beats=0.3 hot=0 first=-7 >/dev/null & wait)
i=0; for q in "drip 1.4 .62" "smith 3.0 1.25" "crankman 3.0 1.25"; do set -- $q; ./cs.sh $1 out=$HOME/w/tmp/dq_$1 views=0:12,40:12 fit=$2 h=$3 size=300x360 </dev/null; done
$HOME/w/v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(1810,1030))
for i,n in enumerate(('drb','cab')): W.paste(Image.open(f'$HOME/w/tmp/dh_{n}.png').convert('RGB'),(i*905,0))
for i,n in enumerate(('drip','smith','crankman')):
  for j in (0,1): W.paste(Image.open(f'$HOME/w/tmp/dq_{n}_rest{j}_000.png').convert('RGB'),((i*2+j)*300,668))
W.save('$HOME/w/tmp/dcq.png')"
