"""crowdjerk.py models... : bones that flip between two pictures of a move"""
import sys,gzip,struct,json,numpy as np
for m in sys.argv[1:]:
    b=gzip.decompress(open(f'/root/w/forge/out/{m}.bin','rb').read()); n=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+n]); o=4+n+h['anim']; B=len(h['bones']); M=np.frombuffer(b,'<f4',h['frames']*B*12,o).reshape(-1,B,3,4)[:,:,:,:3].astype(float); M=M/np.maximum(np.linalg.norm(M,axis=2,keepdims=True),1e-6); bad=[]
    for c,a,f,loop,_ in h['clips']:
        X=M[a:a+f]; X=np.concatenate([X,X[:1]]) if loop else X; t=np.einsum('fbij,fbij->fb',X[1:],X[:-1]); d=np.degrees(np.arccos(np.clip((t-1)/2,-1,1)))
        for k in range(B):
            if d[:,k].max()>75: bad.append(f"{c}:{h['bones'][k]} {d[:,k].max():.0f}@{d[:,k].argmax()}")
    print(m,bad[:14])
