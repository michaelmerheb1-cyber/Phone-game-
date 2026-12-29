#!/bin/bash
# fights.sh : the six bosses in their own fights, 10 pictures one second apart -> tmp/r4/fight_<hall>.png
cd /root/w/forge
f(){ SZ=600x1298 timeout 110 ./film.sh /root/w/tmp/f4_$1_ 7 11 fps=1 hall=$1 no=$2 jump=5 nohud=1 </dev/null 2>&1 | grep -i "script\|parse" | head -3; }
f crypt 1 & f choir 2 & f orangery 3 & wait; f vault 4 & f treasury 5 & f belfry 6 & wait
/root/w/v/bin/python - <<'Q'
import glob; from PIL import Image
for a, L in (('a', ('crypt','choir','orangery')), ('b', ('vault','treasury','belfry'))):
    W = Image.new('RGB', (2000, 1500))
    for r, k in enumerate(L):
        F = sorted(glob.glob(f'/root/w/tmp/f4_{k}_[0-9]*.png'))[:8]; print(k, len(F))
        for i, f in enumerate(F): W.paste(Image.open(f).convert('RGB').crop((0, 150, 600, 1050)).resize((250, 375), 3).crop((0, 0, 250, 375)), (i * 250, r * 500))
    W.save(f'/root/w/tmp/r4/fight_{a}.png')
Q
