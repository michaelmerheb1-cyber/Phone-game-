#!/bin/bash
cd /root/w/forge; ./sync.sh cantor
i=0; for h in "orangery 3" "crypt 1"; do set -- $h; i=$((i+1)); SZ=1206x2609 ./film.sh /root/w/tmp/ca${i}_ 9 0.6 fps=5 keeper=cantor hall=$1 no=$2 nohud=1 </dev/null >/dev/null & done; wait
/root/w/v/bin/python - <<Q
from PIL import Image; import glob
W=Image.new('RGB',(1680,882))
for i in (1,2):
    f=sorted(glob.glob(f"/root/w/tmp/ca{i}_*.png"))[1]; x=(120,150)[i-1]; W.paste(Image.open(f).convert("RGB").crop((x,1400,x+800,2240)).resize((840,882),3),((i-1)*840,0))
W.save('/root/w/tmp/ca.png')
Q
