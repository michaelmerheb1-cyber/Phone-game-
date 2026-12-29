cd ~/w/forge; for f in out/gardener.* out/gardener_*; do cp $f ${f/gardener/gardeners}; done; ./mon.sh gardeners
(SZ=1206x2609 ./film.sh ~/w/tmp/ga_ 6.5 4 fps=1 hall=orangery no=3 jump=5 nohud=1 </dev/null >/dev/null) & (./cview.sh gardener 22-big-gardener.png 855 127 6.0 295 750 1235 </dev/null >/dev/null 2>&1); wait; cd ../tmp; ../v/bin/python -c "
from PIL import Image; import glob
L=sorted(glob.glob('ga_0*.png'))[:4]; W=Image.new('RGB',(2000,1450))
for i,f in enumerate(L): W.paste(Image.open(f).convert('RGB').crop((0,480,1206,1700)).resize((500,506),3),(i*500,0))
v=Image.open('v_gardener.png').resize((1210,941)); W.paste(v,(0,508)); W.paste(Image.open(L[0]).convert('RGB').crop((250,550,1000,1450)).resize((784,941),3),(1214,508)); W.save('gaq.png')"
