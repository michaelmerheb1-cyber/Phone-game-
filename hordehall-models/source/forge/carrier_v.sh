#!/bin/bash
# five colors, front side back -> tmp/v_carrier.png
cd /root/w/forge; for t in 37c45e 9db4d8 e0382c f08a1c f2cf3a; do ./carrier.sh /root/w/tmp/cr_$t tint=$t views=20:18,90:8,180:18 fit=2.9 h=1.2 size=400x480; done
/root/w/v/bin/python - <<Q
from PIL import Image
W=Image.new('RGB',(2000,1440))
for i,t in enumerate('37c45e 9db4d8 e0382c f08a1c f2cf3a'.split()):
    for v in range(3): W.paste(Image.open(f'/root/w/tmp/cr_{t}_rest{v}_000.png').convert('RGB'),(i*400,v*480))
W.save('/root/w/tmp/v_carrier.png')
Q
