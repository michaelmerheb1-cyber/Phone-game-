import sys
from preview import *
names=sys.argv[2:]; rows=[]
for n in names:
    h,m,a,tex=load(n); v,t=m["near"]; H=float(v[:,1].max()); g=n.startswith("gun"); H=1.5 if g else H; cy=0 if g else None
    rows.append([shot(v,t,tex,None,y,p,300,H=H,cy=cy) for y,p in ((0,15),(45,15),(135,20),(180,20),(-50,15))])
Image.fromarray(np.concatenate([np.concatenate(r,1) for r in rows])).save(sys.argv[1])
