"""ramlow.py model clip : lowest point of every frame, share of the height"""
import sys,gzip,json,struct,numpy as np
m,cl=sys.argv[1:3]; b=gzip.decompress(open(f'/root/w/forge/out/{m}.bin','rb').read()); n,=struct.unpack('<I',b[:4]); h=json.loads(b[4:4+n]); o=4+n; v0,nv,_,_=h['meshes']['near']; A=np.frombuffer(b,'<f4',nv*10,o+v0).reshape(nv,10); nb=len(h['bones']); M=np.frombuffer(b,'<f4',-1,o+h['anim']).reshape(-1,nb,3,4)
c=next(c for c in h['clips'] if c[0]==cl); b0=(A[:,8]%64+.5).astype(int)%64; b1=(A[:,8]//64).astype(int); w=A[:,9:10]; V=np.c_[A[:,:3],np.ones(nv)]; H=h['height']; r=[]
for f in range(c[1],c[1]+c[2]): Y=np.einsum('ni,ni->n',M[f][b0][:,1],V)*w[:,0]+np.einsum('ni,ni->n',M[f][b1][:,1],V)*(1-w[:,0]); hd=np.isin(b0,[i for i,q in enumerate(h['bones']) if q in ('head','eyes','jaw')]) if m=='ramhorn' else np.zeros(nv,bool); k=np.where(hd,99,Y).argmin(); r.append(f"{(Y[hd].min() if hd.any() else 0)/H*100:.1f}|{Y[k]/H*100:.1f}:{h['bones'][b0[k]]}")
print(len(r), ' '.join(r))
