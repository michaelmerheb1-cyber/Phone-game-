"""How far each clip goes under the floor, in percent of the model's height; worst corner and its bone. python floor.py names"""
import sys, numpy as np; sys.path.insert(0,'.')
from slide import load, skin
for n in sys.argv[1:]:
    h,A,M=load(f"out/{n}.bin"); H=A[:,1].max(); out=[]
    ix=np.arange(0,len(A),3)
    for c in h["clips"]:
        lo=(0,0,0)
        for f in range(c[2]):
            y=skin(A,M,c[1]+f,ix)[:,1]; j=y.argmin(); lo=min(lo,(y[j]/H*100,f,int(round(A[ix[j],8]))%64))
        if lo[0]<-3: out.append(f"{c[0]} {lo[0]:.0f}% at {lo[1]}/{c[2]} {h['bones'][lo[2]] if isinstance(h['bones'][0],str) else lo[2]}")
    print(f"{n:12s}", "; ".join(out) or "clean",flush=True)
