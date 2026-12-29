"""legpoke.py names : legs and boots coming through the carriers' robes in the walk (sheet pixels, 0 = none) and how much boot shows under the hem in front."""
import sys, pickle, importlib, numpy as np
from bake import Rays
from shapes import Mesh
from slide import load, skin
import make
for n in sys.argv[1:]:
    m = pickle.load(open(f"{make.CACHE}/{n}_mesh.pkl", "rb")); P = [p.name for p in importlib.import_module(n).parts]; h, A, M = load(f"out/{n}.bin"); pid = m["pid"]; T = m["T"]; s = m["scale"]; out = {}
    rb = T[np.isin(pid[T[:, 0]], [P.index("robe"), P.index("band")])]; lg = np.where(np.isin(pid, [i for i, q in enumerate(P) if q.split("_")[0] in ("boot", "hose", "sole")]))[0]; hip = h["bones"].index("body")
    for c in h["clips"]:
        if c[0] not in ("walk", "sway", "stomp", "star", "pull"): continue
        w = []
        for f in range(c[2]):
            V = skin(A, M, c[1] + f, np.arange(len(A))); mid = V[np.unique(rb)].mean(0) + [0, .1, 0]; q = V[lg]; d = (mid - q) * [1, 0, 1]; L = np.linalg.norm(d, axis=1); a = Rays(Mesh(V, rb)).shoot(q, d / L[:, None], 1e4); bad = (a[0] >= 0) & (a[1] < L * .95); w.append(float(np.minimum(a[1], L)[bad].max() / s) if bad.any() else 0)
        out[c[0]] = (round(max(w), 1), sum(x > 2 for x in w), len(w))
    print(n, out)
