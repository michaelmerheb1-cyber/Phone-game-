"""cmp.py out sheet feet_row top_row box_front box_side box_back shots...  the sheet above, ours below, same size"""
import sys; from PIL import Image
o,sh,feet,top,*r=sys.argv[1:]; feet,top=int(feet),int(top); boxes=[tuple(map(int,x.split(','))) for x in r if ',' in x]; f=[x for x in r if ',' not in x]
a=Image.open('/root/w/art/art/sheets/'+sh).convert('RGB'); I=[Image.open(x).convert('RGB') for x in f]; w,h=I[0].size; W=Image.new('RGB',(w*len(I),h*2)); 
# fit 2.35 units over the picture height, middle at 1.0 (figure 2.0 tall)
k=(h/2.35*2.0)/(feet-top)
for i,(cx,) in enumerate(boxes and [(b[0],) for b in boxes]):
    W.paste(a.transform((w,h),Image.AFFINE,(1/k,0,cx-w/2/k,0,1/k,(feet+top)/2-h/2/k),3),(i*w,0)); W.paste(I[i],(i*w,h))
W.save(o)
