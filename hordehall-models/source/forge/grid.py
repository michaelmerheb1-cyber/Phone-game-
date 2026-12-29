"""grid.py sheet out [x0 y0 x1 y1]: the art sheet with a ruler over it"""
import sys; from PIL import Image, ImageDraw
sh,o,*b=sys.argv[1:]; a=Image.open('/root/w/art/art/sheets/'+sh).convert('RGB'); b=list(map(int,b)) or [0,0,*a.size]; k=max(1,1536//(b[2]-b[0])); a=a.crop(b).resize(((b[2]-b[0])*k,(b[3]-b[1])*k),3); d=ImageDraw.Draw(a)
st=50 if k==1 else 25
for x in range((b[0]//st+1)*st,b[2],st): d.line([((x-b[0])*k,0),((x-b[0])*k,a.size[1])],fill=(120,120,130) if x%100 else (170,170,185)); d.text(((x-b[0])*k+2,2),str(x),fill=(255,255,0))
for y in range((b[1]//st+1)*st,b[3],st): d.line([(0,(y-b[1])*k),(a.size[0],(y-b[1])*k)],fill=(120,120,130) if y%100 else (170,170,185)); d.text((2,(y-b[1])*k+1),str(y),fill=(255,255,0))
a.save(o)
