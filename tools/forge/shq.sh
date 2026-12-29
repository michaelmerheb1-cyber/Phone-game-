cd ~/w/forge; ./mon.sh shade;(SZ=780x1688 CROP=40,520,740,900 K=0.95 COL=2 ./dh.sh h6 hall=belfry no=6 kinds=hush,shade moves=1 beats=0.3,1.3 >/dev/null & ./cview.sh shade 30-shade.png 1000 25 2.0 300 775 1307 </dev/null;wait);  cd ../tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('dh_h6.png');c=Image.open('v_shade.png').crop((0,700,1800,1400)).resize((1330,517));W=Image.new('RGB',(1330,a.size[1]+517));W.paste(a,(0,0));W.paste(c,(0,a.size[1]));W.save('sh6.png')"
