"""heel.py name [clips]: pokes of legs and boots through the back of the skirt, per clip, in sheet pixels. 0 = none."""
import sys, pickle, importlib, numpy as np
from rig import Rig
from bake import Rays
from shapes import Mesh
import make
def poke(n, names=("run", "run_l", "run_r", "walk", "side_l", "side_r"), clips=None):
    m = pickle.load(open(f"{make.CACHE}/{n}_mesh.pkl", "rb")); mod = importlib.import_module(n); P = [p.name for p in mod.parts]; pid = m["pid"]; rig = Rig(m["bones"]); wi, ww = m["wi"]; T = m["T"]
    sk = np.isin(pid[T[:, 0]], [i for i, q in enumerate(P) if q.startswith(("skirt_", "tail_"))]); lg = np.where(np.isin(pid, [i for i, q in enumerate(P) if q.split("_")[0] in ("boot", "sole", "foot", "toe", "heel")]))[0]
    if clips is None: clips = importlib.import_module(n + "_moves").clips(m["bones"])
    out = {}
    for c in names:
        if c not in clips: continue
        F, Rl, tl, loop, ex = (list(clips[c]) + [None] * 5)[:5]; worst = []
        for f in range(0, F, 2):
            G, Tr, _, _ = rig.solve({b: (Rl[f, k], tl[f, k]) for k, b in enumerate(rig.names)}); w = ww / ww.sum(1, keepdims=True); V = np.zeros_like(m["V"])
            for j in range(wi.shape[1]): b = wi[:, j]; V += w[:, j:j + 1] * (np.einsum("nij,nj->ni", G[b], m["V"] - rig.at[b]) + Tr[b])
            h = Tr[rig.i["hips"]]; R_ = Rays(Mesh(V, T[sk])); q = V[lg]; q = q[q[:, 1] > h[1] + 10]
            if not len(q): worst.append(0); continue
            o = h + G[rig.i["hips"]] @ np.array([0, 0, -46.]); d = o - q; L = np.linalg.norm(d, axis=1); a = R_.shoot(q, d / L[:, None], 1e4); bad = (a[0] >= 0) & (a[1] < L * .9); worst.append(float(np.minimum(a[1], L)[bad].max()) if bad.any() else 0)      # the skirt lies between the boot and the hips: it pokes through
        out[c] = (round(max(worst), 1), sum(x > 2 for x in worst), len(worst))
    return out
if __name__ == "__main__":
    for n in sys.argv[1:]: print(n, poke(n))
