"""cliptest.py names... : biggest move of any corner between two pictures of a clip as the game plays it (percent of height, 60 a second), above what its neighbours do."""
import sys, numpy as np
from slide import load, skin
SEC = {"lunge": 1.0, "die": .5, "rise": .6, "enter": 3.0, "slam": 1.4, "pour": 1.4, "roar": 1.6, "hurt": .5}      # how long the game takes over each
def test(n):
    h, A, M = load(f"/root/w/forge/out/{n}.bin"); ix = np.random.default_rng(2).choice(len(A), min(220, len(A)), replace=False); out = []
    for c in h["clips"]:
        nm, F0, F, loop = c[:4]; V = np.array([skin(A, M, F0 + f, ix) for f in range(F)]); d = np.linalg.norm(np.diff(V, axis=0), axis=2) / h["height"] * 100
        dd = d.max(1); sec = SEC.get(nm); fps = (F - 1) / sec if sec else 40; per = dd * fps / 60      # percent per picture
        nb = np.array([max(np.r_[dd[max(0, k - 2):k], dd[k + 1:k + 3]].min(initial=dd[k]), .01) for k in range(len(dd))]); r = dd / nb; k = int(np.argmax(np.where(per > 5, r, 0)))
        if loop: e = np.linalg.norm(V[0] - V[-1], axis=1).max() / h["height"] * 100
        if per[k] > 6 and r[k] > 2.2: out.append(f"{nm}@{k}/{F} {per[k]:.0f}% ({r[k]:.1f}x)")
        if loop and e > 2.5 * max(dd[0], dd[-1], 1): out.append(f"{nm} loop seam {e:.0f}% vs {dd[0]:.0f}%")
    return out
if __name__ == "__main__":
    for n in sys.argv[1:]: print(n, test(n))
