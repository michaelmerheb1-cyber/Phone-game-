"""jerk.py model : the biggest turn of any bone between two pictures in each move, and the seam of the loops"""
import json,struct,sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
b=open(f'/root/w/forge/out/{sys.argv[1]}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); bin=b[28+n:]
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'<f4',5122:'<i2',5120:'i1'}[a['componentType']]; k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; x=np.frombuffer(bin,t,a['count']*k,o).reshape(-1,k).astype(float); return x/32767 if t=='<i2' else x
names=[x.get('name') for x in g['nodes']]
for an in g['animations']:
    out=[]
    for c in an['channels']:
        if c['target']['path']!='rotation': continue
        q=acc(an['samplers'][c['sampler']]['output'])
        if len(q)<3: continue
        r=Ro.from_quat(q); d=(r[1:]*r[:-1].inv()).as_rotvec(degrees=True); m=np.linalg.norm(d,axis=1); j=np.linalg.norm(np.diff(d,axis=0),axis=1); out.append((round(j.max(),1),names[c['target']['node']],int(j.argmax()),round(m.max(),1)))
    out.sort(reverse=True); print(f"{an['name']:7}",'  '.join(f"{b_} {a_} @{c_} (max turn {d_})" for a_,b_,c_,d_ in out[:6]))
