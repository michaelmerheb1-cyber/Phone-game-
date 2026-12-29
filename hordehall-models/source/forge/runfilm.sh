#!/bin/bash
# runfilm.sh : all five heroes running straight ahead as the game shows them, 10 pictures at 20 a second each -> tmp/run5.png
cd /root/w/forge; f(){ rm -f /root/w/tmp/r_$1_*; SZ=600x1298 timeout 80 ./film.sh /root/w/tmp/r_$1_ 4 0.5 fps=20 keeper=$1 hall=$2 no=$3 nohud=1 still=1 </dev/null 2>&1 | grep -i "script\|parse" | head -3; }
f bell crypt 1 & f grinder choir 2 & f cantor orangery 3 & wait; f sexton vault 4 & f glazier belfry 6 & wait
/root/w/v/bin/python - <<'Q'
import glob; from PIL import Image
W = Image.new('RGB', (2000, 1000))
for r, k in enumerate(('bell','grinder','cantor','sexton','glazier')):
    for i, f in enumerate(sorted(glob.glob(f'/root/w/tmp/r_{k}_[0-9]*.png'))[:10]):
        a = Image.open(f).convert('RGB'); t = int(a.size[1] * .555); W.paste(a.crop((115, t+10, 375, t + 270)).resize((200, 200), 3), (i * 200, r * 200))
W.save('/root/w/tmp/run5.png')
Q
