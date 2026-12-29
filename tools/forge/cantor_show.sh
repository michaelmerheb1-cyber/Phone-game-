#!/bin/bash
# cantor_show.sh : the Cantor with his gun, front, side, back and from behind above -> tmp/v_cantor.png
cd $HOME/w/forge; ./st.sh models=cantor,gun_fan attach=gun views=0:0,90:0,180:0,180:32 size=560x760 fit=2.75 h=1.02 out=$HOME/w/tmp/cav ${@} </dev/null; cd ../tmp; ../v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(2240,760))
for i in range(4): W.paste(Image.open(f'cav_{i}_000.png').convert('RGB'),(i*560,0))
W.save('v_cantor.png')"
