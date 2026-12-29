cd $HOME/w/forge; ./mon.sh lancer; (SZ=780x1688 CROP=0,380,780,1200 K=0.9 COL=1 ./dh.sh lan hall=vault no=4 kinds=rime,lancer,rime moves=1 beats=0.3 hot=0 first=-6 >/dev/null & ./cview.sh lancer 26-ice-lancer.png 1000 143 2.23 318 780 1290 </dev/null; wait); cd ../tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('dh_lan.png');b=Image.open('v_lancer.png');b=b.resize((949,738)) ;W=Image.new('RGB',(a.size[0]+949,738));W.paste(a,(0,0));W.paste(b,(a.size[0],0));W.save('lanq.png')"
