cd ~/w/forge; rm -f ~/w/tmp/cm_0*; SZ=585x1266 ./film.sh ~/w/tmp/cm_ 6.5 4 fps=1 hall=crypt no=1 jump=5 nohud=1 </dev/null >/dev/null; cd ../tmp; ../v/bin/python -c "
from PIL import Image;import glob
W=Image.new('RGB',(2000,520+780))
for i,f in enumerate(sorted(glob.glob('cm_0*.png'))[:4]): W.paste(Image.open(f).convert('RGB').crop((60,220,525,695)).resize((500,512)),(i*500,0))
v=Image.open('v_candlemaker.png').crop((0,700,1800,1400)); W.paste(v.resize((2000,778)),(0,520)); W.save('cm.png')"
