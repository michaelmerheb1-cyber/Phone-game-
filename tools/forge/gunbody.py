"""gunbody.py : what all five guns share. A bolder body, and colors that part the gun from the man who holds it."""
import numpy as np, mats, paint as pt
def fat(parts, k, names=None, but=()):
    """Wider and taller round the middle of the forearm; the length, and so the muzzle and the grip, stays."""
    for p in parts:
        if (names is None or p.name in names) and p.name not in but:
            for m in (p.hi, p.lo): m.V[:, 0] *= k; m.V[:, 2] *= k
def met(tones, edge, dark, **k): q = dict(plate=24, gloss=.85, hammer=.3, patch=.4, vein=.2, trim=1.0); q.update(k); return lambda t: mats.metal(t, tones, edge, dark, **q)
BLUED = met([(13, 17, 28), (28, 36, 56), (52, 66, 96), (104, 124, 160)], (186, 204, 232), (5, 6, 11), gloss=.80, vein=.12)
BRASS = met([(120, 74, 18), (208, 146, 46), (252, 204, 92), (255, 238, 164)], (255, 246, 206), (56, 30, 8), plate=18)
STEEL = met([(92, 98, 112), (150, 158, 174), (200, 208, 220), (238, 242, 248)], (255, 255, 255), (34, 36, 46))
IRON = met([(15, 15, 20), (30, 31, 39), (54, 56, 68), (98, 102, 118)], (190, 194, 208), (6, 6, 9), gloss=.72, hammer=.45)
WGOLD = met([(150, 120, 70), (222, 194, 130), (252, 234, 182), (255, 248, 222)], (255, 252, 236), (70, 48, 20), plate=20)
def ember(lo=.72, hi=.79):
    def f(t): v = .5 + .7 * (pt.noise(t.p, 16, 77, 2) - .5) + .25 * t.n[:, 2]; return pt.ramp(v, (0, (226, 66, 6)), (.45, (255, 122, 16)), (.9, (255, 184, 62))).astype(float), None, .2 + 0 * v, lo + (hi - lo) * np.clip(v, 0, 1), 0 * v
    return f
def grow(parts, k, names, at=(0, 0, 0), shift=(0, 0, 0)):
    """Bigger all round one point, then moved."""
    at = np.asarray(at, float)
    for p in parts:
        if p.name in names:
            for m in (p.hi, p.lo): m.V[:] = (m.V - at) * k + at + np.asarray(shift, float)
def thicker(parts, k, names, axes):
    """Things with an axis of their own (start, way) get thicker round it."""
    for p in parts:
        if p.name in names:
            for m in (p.hi, p.lo):
                best = np.full(len(m.V), 1e9); new = m.V.copy()
                for b, d in axes: w = m.V - b; q = np.outer(w @ d, d); rr = np.linalg.norm(w - q, axis=1); c = rr < best; best[c] = rr[c]; new[c] = (b + q + (w - q) * k)[c]
                m.V[:] = new
