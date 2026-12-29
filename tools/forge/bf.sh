#!/bin/bash
# bf.sh out hall no from take fps cols [args] : a boss fight from the game's camera, cut to the boss -> tmp/b3/<out>.png
O=$1 H=$2 N=$3 F=$4 K=$5 P=$6 C=$7; shift 7; mkdir -p $HOME/w/tmp/b3; cd $HOME/w/forge
rm -f $HOME/w/tmp/b3/f_${O}_0*.png $HOME/w/tmp/b3/f_${O}_1*.png
SZ=600x1298 timeout 88 ./bossfilm.sh $HOME/w/tmp/b3/f_${O}_ $F $K fps=$P hall=$H no=$N jump=5 nohud=1 "$@" </dev/null 2>&1 | grep -i "script\|parse\|invalid" | head -3
$HOME/w/v/bin/python - <<Q
import glob; from PIL import Image
F=sorted(glob.glob('$HOME/w/tmp/b3/f_${O}_[0-9]*.png')); C=$C; a,b,c,d=map(int,'${BOX:-20,180,580,800}'.split(',')); w=1980//C; h=int(w*(d-b)/(c-a)); W=Image.new('RGB',(C*w,-(-len(F)//C)*h))
for i,f in enumerate(F): W.paste(Image.open(f).convert('RGB').crop((a,b,c,d)).resize((w,h),3),(i%C*w,i//C*h))
W.save('$HOME/w/tmp/b3/$O.png'); print(len(F),W.size)
Q
