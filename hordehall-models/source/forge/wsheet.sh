#!/bin/bash
# wsheet.sh clip frames models... : side and game view of a move, one row of each per model -> tmp/ws_<clip>.png
C=$1; F=$2; shift 2; cd /root/w/forge; i=0
one(){ H=$(/root/w/v/bin/python -c "
import gzip,json,struct; b=gzip.decompress(open('out/$1.bin','rb').read()); n,=struct.unpack('<I',b[:4]); print(json.loads(b[4:4+n])['height'])"); f=$(python3 -c "print($H*1.75)"); h=$(python3 -c "print($H*.48)"); O=/root/w/tmp/ws/$1_$C; mkdir -p /root/w/tmp/ws; timeout 60 ./cs.sh $1 clip=$C frames=$F views=20:24,90:6 out=$O size=${SZ:-190x190} fit=$f h=$h </dev/null >/dev/null 2>&1; }
for m in "$@"; do one $m & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
/root/w/v/bin/python - <<Q
from PIL import Image; import glob
r=[]
for m in "$*".split():
    L=sorted(glob.glob(f'/root/w/tmp/ws/{m}_$C*.png'))[-2*$F:]
    if m==("$*".split())[0]: print(len(L),L[:3])
    r+= [L[:$F],L[$F:]]
w,h=Image.open(r[0][0]).size; W=Image.new('RGB',(w*$F,h*len(r)))
for y,R in enumerate(r):
    for x,f in enumerate(R): W.paste(Image.open(f).convert('RGB'),(x*w,y*h))
W.save('/root/w/tmp/ws_$C.png'); print(W.size)
Q
