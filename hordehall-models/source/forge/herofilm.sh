#!/bin/bash
# herofilm.sh keeper hall no : side steps, a blow, the bell, a big pick-up and the win, 16 pictures each at 20 a second, his place cut out -> tmp/hf_<keeper>.png
cd /root/w/forge; K=${1:-bell}; H=${2:-crypt}; N=${3:-1}
f(){ SZ=600x1298 timeout 100 ./film.sh /root/w/tmp/h_${K}_$1_ 3 0.8 fps=20 keeper=$K hall=$H no=$N nohud=1 still=1 "${@:2}" </dev/null 2>&1 | grep -i "script\|parse" | head -3; }
(f sweep sweep=1 & f hit hitat=3.1 & wait); (f ring ringat=3.1 & f boost boostat=3.1 & wait)
/root/w/v/bin/python - $K <<'Q'
import sys, glob; from PIL import Image
W = Image.new('RGB', (2000, 2000)); y = 0
for k in ('sweep', 'hit', 'ring', 'boost'):
    F = sorted(glob.glob(f'/root/w/tmp/h_{sys.argv[1]}_{k}_[0-9]*.png'))[:16]; wide = k == 'sweep'; F = F[::2] if wide else F
    for i, f in enumerate(F):
        a = Image.open(f).convert('RGB'); w, h = a.size; t = int(h * .555); a = a.crop((0, t, 600, t + 300)).resize((500, 250), 3) if wide else a.crop((95, t, 395, t + 300)).resize((250, 250), 3); c = 4 if wide else 8; W.paste(a, (i % c * a.size[0], y + i // c * 250))
    y += 500
W.save(f'/root/w/tmp/hf_{sys.argv[1]}.png')
Q
