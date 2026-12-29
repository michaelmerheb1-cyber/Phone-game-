#!/bin/bash
# playshot.sh out from [args]: six crops, a tenth of a second apart
O=$1; F=$2; shift 2; SZ=780x1688 $HOME/w/forge/film.sh $HOME/w/tmp/pf_ $F 0.8 fps=10 "$@" | grep -v WARN; $HOME/w/v/bin/python - <<P
from PIL import Image
I=[Image.open(f'$HOME/w/tmp/pf_000{i}.png').convert('RGB').crop((0,750,780,1400)) for i in range(6)]
W=Image.new('RGB',(2340,1300));[W.paste(x,(i%3*780,i//3*650)) for i,x in enumerate(I)];W.save('$O')
P
