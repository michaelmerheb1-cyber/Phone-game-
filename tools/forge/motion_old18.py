"""motion.py trace.json : reads the poses of the real game, 60 a second, and measures them on the real corners of each model.
slide  : how far a foot that carries weight moves over the floor, as a percent of the distance walked
pop    : the biggest move of any corner in one picture beyond what the picture before did, in percent of the model's height, by change of move"""
import json, sys, collections, numpy as np
from slide import load, skin
import os
def OLD(n):
    q = f"/root/w/old1/b18w/{n}.bin"; return q if os.path.exists(q) else f"/root/w/forge/out/{n}.bin"
def run(path, show=True):
    J = json.load(open(path)); fr = [[]]
    for r in J:
        if r[0] == "frame": fr[-1] = (r, fr[-1]); fr.append([])
        else: fr[-1].append(r)
    fr = [f for f in fr if isinstance(f, tuple)]; mod = {}; seen = {}; pops = collections.defaultdict(list); slide = collections.defaultdict(lambda: [0., 0.]); inside = collections.defaultdict(list)
    rng = np.random.default_rng(1)
    def get(n):
        if n not in mod:
            h, A, M = load(f"{OLD(n)}"); ix = rng.choice(len(A), min(160, len(A)), replace=False); b0 = np.round(A[:, 8]).astype(int) % 64; ft = []
            for sd in "lr":
                nm = next((b for b in (f"foot_{sd}", f"leg_{sd}") if b in h["bones"]), None)
                if nm: q = np.where((b0 == h["bones"].index(nm)) & (A[:, 9] > .6))[0]; ft.append(q[A[q, 1] < A[q, 1].min() + .05 * h["height"]][:24])
            mod[n] = (h, A, M, ix, ft)
        return mod[n]
    for k, (hd, rows) in enumerate(fr):
        for r in rows:
            n, sd, mv, f0, f1, t, sz, px, pz, dist = r; h, A, M, ix, ft = get(n); H = h["height"]
            P = lambda q: (skin(A, M, int(f0), q) * (1 - t) + skin(A, M, int(f1), q) * t) * sz
            V = P(ix); F = [P(q) + [px, 0, pz - dist] for q in ft]; key = (n, sd); o = seen.get(key)
            if o and o[0] == k - 1:
                d = np.linalg.norm(V - o[1], axis=1).max() / (H * sz) * 100; was = o[2]
                if mv != o[3]: pops[(n, o[3] + ">" + mv)].append(max(0, d - was))
                else: inside[(n, mv)].append(max(0, d - was))
                if mv == "walk" == o[3] and F and hd[2] == "walk":
                    go = abs((pz - dist) - (o[5]))
                    lo = min(min(x[:, 1].min() for x in F), min(x[:, 1].min() for x in o[4])); s = slide[n]; z = []
                    for a, b in zip(F, o[4]): q = (a[:, 1] < lo + .012 * H * sz) & (b[:, 1] < lo + .012 * H * sz); z += list(np.abs(a[q, 2] - b[q, 2]))      # the corners that touch the floor in both pictures
                    if z: s[0] += float(np.mean(z)); s[1] += go
                seen[key] = (k, V, d, mv, F, pz - dist)
            else: seen[key] = (k, V, 0, mv, F, pz - dist)
    if show:
        print(path, len(fr), "pictures"); print(" slide % of ground walked:", {n: round(100 * a / max(b, 1e-6)) for n, (a, b) in slide.items() if b > .5})
        for (n, c), v in sorted(pops.items(), key=lambda x: -np.median(x[1]))[:26]: print(f"  {n:11s} {c:14s} pop median {np.median(v):5.1f} max {max(v):5.1f}  n={len(v)}")
        print(" jumps inside one move (99th percentile > 6):", {f"{n}:{c}": round(float(np.percentile(v, 99)), 1) for (n, c), v in inside.items() if len(v) > 20 and np.percentile(v, 99) > 6})
    return pops, slide, inside
if __name__ == "__main__":
    for p in sys.argv[1:]: run(p)
