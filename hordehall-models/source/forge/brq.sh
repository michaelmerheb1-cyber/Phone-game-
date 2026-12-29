cd ~/w/forge; ./mon.sh briar </dev/null; (SZ=1206x2609 CROP=100,700,1106,1750 K=0.8 COL=1 ./dh.sh brb hall=orangery no=3 kinds=sprout,briar moves=1 beats=0.3 hot=0 first=-7 >/dev/null & Z=1.3 ./cview.sh briar 21-briar.png 900 116 2.0 ${FX:-300 790 1300} </dev/null >/dev/null 2>&1; wait); cd ../tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('dh_brb.png').convert('RGB'); b=Image.open('v_briar.png').convert('RGB').crop((0,700,1200,1400)); W=Image.new('RGB',(a.size[0]+1200,a.size[1])); W.paste(a,(0,0)); W.paste(b,(a.size[0],0)); W.save('brq.png')"
