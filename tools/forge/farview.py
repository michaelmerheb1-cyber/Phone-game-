"""farview.py name clip out [near]: draws a crowd file's far mesh by itself, eight moments of a move, no game needed."""
import sys; sys.path.insert(0,'.')
import gzip,json,struct,numpy as np
from slide import skin
from PIL import Image
name,clip,out=sys.argv[1:4]; w=sys.argv[4] if len(sys.argv)>4 else 'far'
b=gzip.decompress(open(f'out/{name}.bin','rb').read()); n,=struct.unpack('<I',b[:4]); h=json.loads(b[4:4+n]); o=4+n; nb=len(h['bones'])
v0,nv,i0,ni=h['meshes'][w]; A=np.frombuffer(b,'<f4',nv*10,o+v0).reshape(nv,10); I=np.frombuffer(b,'<i4',ni,o+i0).reshape(-1,3); M=np.frombuffer(b,'<f4',h['frames']*nb*12,o+h['anim']).reshape(-1,nb,3,4)
T=np.asarray(Image.open(f'out/{name}{"_far" if w=="far" else ""}.png').convert('RGB')).astype(float); S=T.shape[0]
C={c[0]:c for c in h['clips']}; W=np.zeros((500,2000,3),np.uint8)+90; k=330/(h['height']*1.25)
for q in range(8):
    c=C[clip]; P=skin(A,M,c[1]+int(q/8*c[2]),np.arange(nv)); x=P[:,0]*k+125+q*250; y=440-P[:,1]*k*.92+P[:,2]*k*.4; z=P[:,2]*.92+P[:,1]*.4; Z=np.full((500,2000),-99.)
    for t in I:
        a=np.c_[x[t],y[t]]; d=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
        if d<=0: continue
        x0,y0=np.maximum(np.floor(a.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(a.max(0)).astype(int),(1999,499))
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); w1=((X-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(Y-a[0,1]))/d; w2=((a[1,0]-a[0,0])*(Y-a[0,1])-(X-a[0,0])*(a[1,1]-a[0,1]))/d; w0=1-w1-w2; m=(w0>=-.01)&(w1>=-.01)&(w2>=-.01); zz=w0*z[t[0]]+w1*z[t[1]]+w2*z[t[2]]; m&=zz>Z[Y,X]
        u=w0*A[t[0],6]+w1*A[t[1],6]+w2*A[t[2],6]; v=w0*A[t[0],7]+w1*A[t[1],7]+w2*A[t[2],7]; col=T[np.clip((v*S).astype(int),0,S-1),np.clip((u*S).astype(int),0,S-1)]; W[Y[m],X[m]]=col[m]; Z[Y[m],X[m]]=zz[m]
Image.fromarray(W).save(out)
