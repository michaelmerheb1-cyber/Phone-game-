"""Quick pictures of dense shapes, for checking against the art sheet."""
import math
import numpy as np
from PIL import Image
from bake import Rays
from shapes import Mesh, join, unit

GRAY = {"bronze": (.72, .46, .28), "trim": (.85, .55, .30), "coat": (.30, .28, .42), "glove": (.42, .29, .25), "rope": (.82, .56, .32), "glass": (1, .75, .2), "dark": (.25, .18, .16), "boot": (.55, .36, .24)}
def shot(parts, view="f", box=None, px=700, light=True, which="hi", persp=None, ao=12):
    ms = [getattr(p, which) for p in parts]; m = join([Mesh(q.V, q.F) for q in ms]); col = np.concatenate([np.tile(GRAY.get(p.mat, (.6, .6, .6)), (len(q.F), 1)) for p, q in zip(parts, ms)]); R = Rays(m)
    lo, hi = box or (m.V.min(0), m.V.max(0)); lo, hi = np.asarray(lo, float), np.asarray(hi, float); c = (lo + hi) / 2; H = (hi - lo).max() * 1.06
    yaw, pit = {"f": (0, 0), "l": (90, 0), "b": (180, 0), "r": (-90, 0), "fq": (35, 18), "bq": (205, 32), "g": (180, 38), "bl": (145, 20)}.get(view, view if not isinstance(view, str) else (0, 0)); a, e = math.radians(yaw), math.radians(pit)
    fw = np.array([-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)]); rt = np.array([math.cos(a), math.sin(a), 0]); up = np.cross(rt, fw)
    u, v = np.meshgrid((np.arange(px) + .5) / px - .5, .5 - (np.arange(px) + .5) / px); u, v = u.ravel() * H, v.ravel() * H
    o = c + rt * u[:, None] + up * v[:, None] - fw * H * 3; d = np.tile(fw, (len(u), 1)); h, t, bu, bv = R.shoot(o, d); im = np.full((len(u), 3), .38); q = h >= 0
    f = m.F[h[q]]; w = np.stack([1 - bu[q] - bv[q], bu[q], bv[q]], 1); n = unit((R.N[f] * w[..., None]).sum(1)); p = o[q] + d[q] * t[q][:, None]; pn = p + n * .7
    key = unit(np.array(rt * -.5 + up * .8 - fw * .7)); L = np.clip(n @ key, 0, 1) * ~R.hit(pn, np.tile(key, (len(p), 1))) ; rng = np.random.default_rng(0); A = np.zeros(len(p))
    for i in range(ao):
        s = unit(rng.normal(size=(len(p), 3)) + n * 1.01); A += ~R.hit(pn, s, 120)
    A /= ao; hv = unit(key - fw); sp = np.clip(n @ hv, 0, 1) ** 40 * .35
    im[q] = col[h[q]] * (.55 * A * (.6 + .4 * n[:, 2:3].ravel()) + .75 * L)[:, None] + (sp * A)[:, None]
    return (np.clip(im, 0, 1) ** .8 * 255).astype(np.uint8).reshape(px, px, 3)
def sheet(parts, views, path, **k): Image.fromarray(np.concatenate([shot(parts, v, **k) for v in views], 1)).save(path)
