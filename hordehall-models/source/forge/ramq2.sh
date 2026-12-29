cd ~/w/forge; ./mon.sh ramhorn </dev/null; (SZ=1206x2609 CROP=100,700,1106,1750 K=0.8 COL=1 ./dh.sh rab hall=crypt no=1 kinds=cinderling,ramhorn,cinderling moves=1 beats=0.3 hot=0 first=-7 >/dev/null & Z=1.45 ./cview.sh ramhorn 06-ramhorn.png 720 260 1.8 230 765 1310 </dev/null >/dev/null 2>&1; wait); cd ../tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('dh_rab.png').convert('RGB'); b=Image.open('v_ramhorn.png').convert('RGB').crop((0,700,1200,1400)); W=Image.new('RGB',(a.size[0]+1200,a.size[1])); W.paste(a,(0,0)); W.paste(b,(a.size[0],0)); W.save('ramq2.png')"
