"""hero_strip.py prefix from to step out: his place cut from film frames, in rows"""
import sys,glob; from PIL import Image
p,a,b,st,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; L=sorted(glob.glob(p+'[0-9]*.png'))[a:b:st]; w,h=Image.open(L[0]).size; bx=(int(w*.18),int(h*.56),int(w*.82),int(h*.56)+int(w*.64)); s=260; c=8; W=Image.new('RGB',(c*s,(len(L)+c-1)//c*s))
for i,f in enumerate(L): W.paste(Image.open(f).convert('RGB').crop(bx).resize((s,s),3),(i%c*s,i//c*s))
W.save(o)
