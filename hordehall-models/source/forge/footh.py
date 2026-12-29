"""footh.py models... : height of each foot's lowest corner through the walk, percent of the height"""
import sys,numpy as np
from slide import load,skin
for m in sys.argv[1:]:
    h,A,M=load(f'out/{m}.bin'); b0=np.round(A[:,8]).astype(int)%64; H=h['height']; c={x[0]:x for x in h['clips']}['walk']; L=[]
    for s in 'lr':
        n=next(b for b in (f"foot_{s}",f"leg_{s}") if b in h['bones']); q=np.where((b0==h['bones'].index(n))&(A[:,9]>.6))[0]; q=q[A[q,1]<A[q,1].min()+.05*H][:60]; L.append([round(float(skin(A,M,c[1]+k,q)[:,1].min()/H*100),1) for k in range(c[2])])
    print(m); print('  l',*L[0]); print('  r',*L[1])
