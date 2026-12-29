cd ~/w/forge; ./mon.sh lancer; (SZ=1206x2609 CROP=100,700,1106,1750 K=0.8 COL=1 ./dh.sh lab hall=vault no=4 kinds=rime,lancer moves=1 beats=0.3 hot=0 first=-7 >/dev/null & ./cview.sh lancer 26-ice-lancer.png 960 25 2.2 300 775 1290 </dev/null; wait); cd ../tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('dh_lab.png').convert('RGB'); c=Image.open('v_lancer.png').convert('RGB').crop((0,700,1800,1400)); c=c.resize((int(1800*.72),504)); W=Image.new('RGB',(a.size[0]+1296,a.size[1])); W.paste(a,(0,0)); W.paste(c,(a.size[0],150)); W.save('lz.png')"
