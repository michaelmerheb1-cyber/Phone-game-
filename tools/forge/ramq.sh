cd ~/w/forge; ./mon.sh ramhorn </dev/null
SZ=780x1688 CROP=0,380,780,1200 K=0.9 COL=1 ./dh.sh ram hall=crypt no=1 kinds=ramhorn,cinderling,cinderling moves=1 beats=0.3 hot=0 first=-6 </dev/null >/dev/null & cd ~/w/forge; Z=1.45 ./cview.sh ramhorn 06-ramhorn.png 720 260 1.8 230 765 1310 </dev/null >/dev/null 2>&1; wait
cd ../tmp; ../v/bin/python -c "
from PIL import Image
a=Image.open('dh_ram.png').convert('RGB'); W=Image.new('RGB',(702+1100,738)); W.paste(a,(0,0))
b=Image.open('v_ramhorn.png').crop((0,700,1800,1400)).resize((1100,428)); W.paste(b,(702,0)); W.paste(a.crop((90,340,250,500)).resize((310,310),3),(702,428)); W.paste(a.crop((470,340,610,500)).resize((290,310),3),(1030,428)); W.paste(a.crop((300,170,480,350)).resize((310,310),3),(1340,428)); W.save('ramq.png')"
