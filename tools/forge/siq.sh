cd ~/w/forge; ./mon.sh silence; (SZ=585x1266 ./film.sh ~/w/tmp/si_ 6.5 4 fps=1 hall=belfry no=6 jump=5 nohud=1 </dev/null >/dev/null & ./cview.sh silence 31-silence.png 1000 60 7.6 300 775 1307 </dev/null; wait); cd ../tmp; ../v/bin/python -c "
from PIL import Image;import glob
W=Image.new('RGB',(4*468,700+700))
for i,f in enumerate(sorted(glob.glob('si_0*.png'))[:4]): W.paste(Image.open(f).convert('RGB').crop((40,190,545,945)).resize((468,700)),(i*468,0))
v=Image.open('v_silence.png').crop((0,700,1800,1400)); W.paste(v,(0,700)); W.save('si.png')"
