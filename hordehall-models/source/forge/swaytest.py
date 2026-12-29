"""swaytest.py names... : does the whole crowd lean to the same side at the same time as the coal imp?"""
import sys, numpy as np
from slide import load, skin
def run(names):
    ref = None
    for n in ["cinderling"] + names:
        h, A, M = load(f"/root/w/forge/out/{n}.bin"); c = {x[0]: x for x in h["clips"]}["sway"]; F0, F = c[1], c[2]; ix = np.arange(0, len(A), 5); V = np.array([skin(A, M, F0 + f, ix) for f in range(F)]) / h["height"]; top = A[ix, 1] > .6 * A[ix, 1].max(); x = V[:, top, 0].mean(1); x = np.interp(np.arange(32) / 32, np.arange(F) / F, x - x.mean()); ref = x if ref is None else ref
        print(f"{n:11s} with the imp {np.corrcoef(x, ref)[0, 1]:+.2f}  lean {np.ptp(x) * 100:.0f}%")
if __name__ == "__main__": run(sys.argv[1:])
