import sys, importlib, numpy as np
from PIL import Image
import look
m=importlib.import_module(sys.argv[1]); look.GRAY.update({"coal":(.35,.27,.26),"eye":(1,.7,.1),"flame":(1,.6,.1),"wax":(.8,.7,.55),"robe":(.35,.27,.33)})
print({p.name:(len(p.hi.F),len(p.lo.F)) for p in m.parts}, sum(len(p.lo.F) for p in m.parts))
v=sys.argv[2:] or ["f","l","b"]
Image.fromarray(np.concatenate([np.concatenate([look.shot(m.parts,q,px=460,ao=6) for q in v],1), np.concatenate([look.shot(m.parts,q,px=460,ao=4,which="lo") for q in v],1)],0)).save("/root/w/tmp/look.png")
