#!/bin/bash
# cview.sh model sheet feet_row top_row height front_x side_x back_x : crowd model under its sheet -> tmp/v_<model>.png
M=$1; H=$5; O=$HOME/w/tmp/v_$M; F=$(python3 -c "print($H*${Z:-1.18})"); C=$(python3 -c "print($H*.5)"); rm -f ${O}_*
$HOME/w/forge/cs.sh $M out=$O size=600x700 fit=$F h=$C which=${W:-near} fov=12
$HOME/w/v/bin/python - <<Q
from PIL import Image
a=Image.open('$HOME/w/art/art/sheets/$2').convert('RGB'); w,h=600,700; k=h/${Z:-1.18}/($3-$4); W=Image.new('RGB',(1800,1400))
for i,cx in enumerate(($6,$7,$8)):
    W.paste(a.transform((w,h),Image.AFFINE,(1/k,0,cx-w/2/k,0,1/k,($3+$4)/2-h/2/k),3),(i*w,0)); W.paste(Image.open('$O'+f'_rest{i}_000.png').convert('RGB'),(i*w,h))
W.save('$O.png')
Q
