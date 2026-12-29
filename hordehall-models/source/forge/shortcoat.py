"""Shorter coats and a flatter bell, so that both boots and shins show from the game's camera, high up behind him.
Works on the finished mesh: paint and rig stay as they are. python shortcoat.py [names]   always starts from the long original"""
import sys, os, shutil, pickle, importlib, numpy as np
import make
from shapes import unit
CLOTH = ("skirt_", "tail_", "lining", "patch", "stitches", "fringe", "apron")
#            waist, hem over the legs at the back, hem of the narrow tail between them, hem in front, how much flare is kept
KEEP = {"bellkeeper": (238, 172, 122, 140, .84), "grinder": (240, 170, 100, 132, .78), "cantor": (240, 176, 126, 140, .84), "sexton": (242, 168, 96, 130, .78), "glazier": (242, 176, 128, 134, .88)}
ss = lambda u: (lambda c: c * c * (3 - 2 * c))(np.clip(u, 0, 1))
def go(n):
    f = f"{make.CACHE}/{n}_mesh.pkl"; long = f"{make.CACHE}/{n}_long.pkl"
    if not os.path.exists(long): shutil.copy(f, long)
    m = pickle.load(open(long, "rb")); P = [p.name for p in importlib.import_module(n).parts]; V = m["V"].copy(); N = m["N"].copy(); top, back, tail, front, fl = KEEP[n]
    sel = lambda ks: np.isin(m["pid"], [i for i, q in enumerate(P) if q.startswith(ks)])
    s = sel(CLOTH) & (V[:, 2] < top); old = V[sel(("skirt_", "tail_")), 2].min(); v = V[s]; hem = front + (back - front) * ss((v[:, 1] + 75) / 75); low = (top - v[:, 2]) / (top - old); mid = (1 - ss((np.abs(v[:, 0]) - 30 - 8 * low) / 18)) * (v[:, 1] > 0); hem = hem + (tail - hem) * mid + 10 * sel(('lining',))[s]; k = (top - hem) / (top - old)
    down = np.clip((top - v[:, 2]) / (top - old), 0, 1); V[s, 2] = top - (top - v[:, 2]) * k; r = 1 - (1 - fl) * down; V[s, 0] = v[:, 0] * r; V[s, 1] = v[:, 1] * r; q = N[s]; q[:, 2] *= .8; N[s] = unit(q)
    bones = [list(b) for b in m["bones"]]
    if n == "bellkeeper":
        wi, ww = m["wi"]; ids = [i for i, b in enumerate(bones) if b[0] in ("bell", "clap")]; piv = np.array(bones[ids[0]][2], float); S = np.array([.74, .62, .74]); w = (ww * np.isin(wi, ids)).sum(1) / ww.sum(1); s = w > .5
        mv = lambda X: piv + (X - piv) * S + [0, -10, 10]; V[s] = mv(V[s]); N[s] = unit(N[s] / S); bones[ids[1]][2] = tuple(mv(np.array(bones[ids[1]][2], float)))
    m["V"], m["N"], m["bones"] = V, N, [tuple(b) for b in bones]; pickle.dump(m, open(f, "wb")); print(n, "hem", round(V[sel(("skirt_", "tail_")), 2].min()), "was", round(old))
for n in sys.argv[1:] or list(KEEP): go(n)
