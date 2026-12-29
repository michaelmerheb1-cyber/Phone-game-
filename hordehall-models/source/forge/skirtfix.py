"""Lifts the coat off the boots. For every picture of a running or walking move it looks where a boot has gone through the skirt,
swings that panel out until it clears, and spreads the swing over the pictures before and after so nothing jumps."""
import pickle, importlib, math, numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation as Ro
from rig import Rig
from bake import Rays
from shapes import Mesh, unit
import make
PAN = ("sk_fl", "sk_l", "sk_bl", "sk_br", "sk_r", "sk_fr")
def fix(n, clips, names=("run", "run_l", "run_r", "walk", "side_l", "side_r"), rounds=8, cap=38.):
    m = pickle.load(open(f"{make.CACHE}/{n}_mesh.pkl", "rb")); P = [p.name for p in importlib.import_module(n).parts]; pid = m["pid"]; rig = Rig(m["bones"]); wi, ww = m["wi"]; ww = ww / ww.sum(1, keepdims=True); T = m["T"]; W0 = m["V"]
    sel = lambda f: np.isin(pid, [i for i, q in enumerate(P) if f(q)]); sk = T[sel(lambda q: q.startswith(("skirt_", "tail_")))[T[:, 0]]]; bt = np.where(sel(lambda q: q.split("_")[0] in ("boot", "sole", "foot", "toe", "heel")))[0][::2]; use = np.unique(sk); inv = np.zeros(len(W0), int); inv[use] = np.arange(len(use)); sk2 = inv[sk]
    pi = [rig.i[b] for b in PAN]; hp = rig.i["hips"]; o = np.array([rig.at[k] - rig.at[hp] for k in pi]); o[:, 2] = 0; o = unit(o); ax = np.cross([0, 0, -1.], o)
    own = np.stack([(ww[use] * (wi[use] == k)).sum(1) for k in pi], 1).argmax(1)      # which panel each corner of the skirt hangs on
    def skin(ix, G, Tr):
        V = np.zeros((len(ix), 3))
        for j in range(wi.shape[1]): b = wi[ix, j]; V += ww[ix, j:j + 1] * (np.einsum("nij,nj->ni", G[b], W0[ix] - rig.at[b]) + Tr[b])
        return V
    for c in names:
        if c not in clips: continue
        q0 = list(clips[c]); F, R0, tl = q0[0], np.array(q0[1], float), q0[2]; A = np.zeros((F, 6))
        for r in range(rounds):
            Rl = R0.copy()
            for j, k in enumerate(pi): Rl[:, k] = Ro.from_rotvec(ax[j] * np.radians(A[:, j:j + 1])).as_matrix() @ R0[:, k]
            if r == rounds - 1: break
            need = np.zeros((F, 6))
            for f in range(F - 1):
                G, Tr, _, _ = rig.solve({b: (Rl[f, k], tl[f, k]) for k, b in enumerate(rig.names)}); S = skin(use, G, Tr); q = skin(bt, G, Tr); h = Tr[hp] + G[hp] @ np.array([0, 0, -46.]); d = h - q; L = np.linalg.norm(d, axis=1); p, t, *_ = Rays(Mesh(S, sk2)).shoot(q, d / L[:, None], 1e4); bad = np.where((p >= 0) & (t < L * .9) & (t > 1))[0]
                if not len(bad): continue
                hit = q[bad] + d[bad] / L[bad][:, None] * t[bad][:, None]; pan = own[sk2[p[bad], 0]]
                for j in np.unique(pan):
                    z = pan == j; pv = Tr[pi[j]]; u, v = unit(q[bad][z] - pv), unit(hit[z] - pv); need[f, j] = min(14, np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1))).max() * .8 + 1)
            need[F - 1] = need[0]; A = np.minimum(np.maximum(A, A + need), cap)
            B = A[:-1]; B = maximum_filter1d(B, 3, axis=0, mode="wrap"); B = gaussian_filter1d(B, 1.5, axis=0, mode="wrap"); A = np.vstack([B, B[:1]])
        q0[1] = Rl; clips[c] = tuple(q0)
    return clips
if __name__ == "__main__":
    import sys, heel, time
    for n in sys.argv[1:]:
        t = time.time(); c = importlib.import_module(n + "_moves").clips(pickle.load(open(f"{make.CACHE}/{n}_mesh.pkl", "rb"))["bones"]); c = fix(n, c); print(n, heel.poke(n, clips=c), round(time.time() - t), "s")
