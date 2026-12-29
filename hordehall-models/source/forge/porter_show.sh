#!/bin/bash
# porter_show.sh kinds... : paint front, three quarters, back, then hall light from the game's height -> tmp/ps.png
cd /root/w/forge; for m in "$@"; do ./cs.sh $m out=/root/w/tmp/ps_${m}_s size=460x560 fit=3.2 h=1.42 fov=12 views=0:4,40:10,180:4 </dev/null; ./cs.sh $m look=hall out=/root/w/tmp/ps_${m}_h size=460x560 fit=3.2 h=1.42 fov=12 views=20:28 </dev/null; done
/root/w/v/bin/python - "$@" <<'Q'
import sys; from PIL import Image
K=sys.argv[1:]; W=Image.new('RGB',(460*4,560*len(K)))
for j,m in enumerate(K):
    for i,f in enumerate([f's_rest0',f's_rest1',f's_rest2','h_rest0']): W.paste(Image.open(f'/root/w/tmp/ps_{m}_{f}_000.png').convert('RGB'),(i*460,j*560))
W.save('/root/w/tmp/ps.png')
Q
