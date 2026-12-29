"""Lean of the upper half in all five dances, every kind against the coal imp. python swayall.py [names]"""
import sys, numpy as np; sys.path.insert(0,'.')
from slide import load, skin
N="cinderling censer ramhorn powderback doorman raiser singer drip briar sprout lancer rime mimic penny shade hush mender plater smith crankman ringer".split(); N=["cinderling"]+sys.argv[1:] if sys.argv[1:] else N; ref={}
for n in N:
    h,A,M=load(f"out/{n}.bin"); C={x[0]:x for x in h["clips"]}; out=[]
    for c in ("sway","star","pull","bang","stomp"):
        F0,F=C[c][1],C[c][2]; ix=np.arange(0,len(A),4); V=np.array([skin(A,M,F0+f,ix) for f in range(F)]); H=A[:,1].max(); hi=A[ix,1]>np.median(A[:,1]); x=np.interp(np.arange(40)/40,np.arange(F+1)/F,np.append(V[:,hi,0].mean(1),V[0,hi,0].mean())); x=x-x.mean(); ref.setdefault(c,x); out.append(f"{c} {np.corrcoef(x,ref[c])[0,1]:+.2f}/{np.ptp(x)/H*100:.0f}%")
    print(f"{n:11s}","  ".join(out))
