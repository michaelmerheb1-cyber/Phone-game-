#!/bin/bash
# moves_sheet.sh out clip models... : one row of 10 frames per model, seen from the game's side
O=$1; C=$2; shift 2; cd /root/w/forge; i=0
for m in "$@"; do H=$(/root/w/v/bin/python -c "
import gzip,json,struct; b=gzip.decompress(open('out/$m.bin','rb').read()); n,=struct.unpack('<I',b[:4]); print(json.loads(b[4:4+n])['height'])"); COL=10 SZ=190x190 ./strip.sh $m $C 10 20:22 fit=$(python3 -c "print($H*1.9)") h=$(python3 -c "print($H*.5)") </dev/null & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
/root/w/v/bin/python - <<Q
from PIL import Image
L=[Image.open(f'/root/w/tmp/strip_{m}_$C.png').convert('RGB') for m in "$*".split()]; W=Image.new('RGB',(max(a.size[0] for a in L),sum(a.size[1] for a in L))); y=0
for a in L: W.paste(a,(0,y)); y+=a.size[1]
W.save('$O'); print(W.size)
Q
