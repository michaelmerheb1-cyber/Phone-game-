"""Soft clay: shapes that melt into each other, for hands, wax, coal and flesh."""
import math
import numpy as np
from numba import njit, prange
from skimage.measure import marching_cubes
from shapes import Mesh, unit, rot
import meshoptimizer

# op codes: 0 capsule (ax ay az bx by bz ra rb), 1 ellipsoid (c, r, R rows), 2 box (c, half, round, R rows)
@njit(parallel=True, fastmath=True, cache=True)
def _field(P, ops, out):
    n = len(P)
    for i in prange(n):
        x, y, z = P[i]; d = 1e9
        for o in range(len(ops)):
            q = ops[o]; t = int(q[0]); k = q[1]; sg = q[2]
            if t == 0:
                ax, ay, az, bx, by, bz, ra, rb = q[3], q[4], q[5], q[6], q[7], q[8], q[9], q[10]
                ux, uy, uz = bx - ax, by - ay, bz - az; w = ux * ux + uy * uy + uz * uz + 1e-9
                h = min(1.0, max(0.0, ((x - ax) * ux + (y - ay) * uy + (z - az) * uz) / w)); 
                e = math.sqrt((x - ax - h * ux) ** 2 + (y - ay - h * uy) ** 2 + (z - az - h * uz) ** 2) - (ra + (rb - ra) * h)
            else:
                X, Y, Z = x - q[3], y - q[4], z - q[5]
                a = q[10] * X + q[13] * Y + q[16] * Z; b = q[11] * X + q[14] * Y + q[17] * Z; c = q[12] * X + q[15] * Y + q[18] * Z
                if t == 1:
                    l = math.sqrt((a / q[6]) ** 2 + (b / q[7]) ** 2 + (c / q[8]) ** 2); g = math.sqrt((a / q[6] ** 2) ** 2 + (b / q[7] ** 2) ** 2 + (c / q[8] ** 2) ** 2)
                    e = l * (l - 1) / max(g, 1e-9) if l > 1e-6 else -min(q[6], q[7], q[8])
                else:
                    r = q[9]; a, b, c = abs(a) - q[6] + r, abs(b) - q[7] + r, abs(c) - q[8] + r
                    e = math.sqrt(max(a, 0) ** 2 + max(b, 0) ** 2 + max(c, 0) ** 2) + min(max(a, b, c), 0) - r
            if sg > 0:
                if k > 0: h = max(k - abs(d - e), 0) / k; d = min(d, e) - h * h * k * .25
                else: d = min(d, e)
            else:
                if k > 0: h = max(k - abs(d + e), 0) / k; d = max(d, -e) + h * h * k * .25
                else: d = max(d, -e)
        out[i] = d


class Clay:
    def __init__(s, k=6): s.k, s.o, s.lo, s.hi, s.extra = k, [], [], [], []
    def _add(s, t, k, cut, vals, lo, hi):
        q = np.zeros(19); q[0], q[1], q[2] = t, s.k if k is None else k, -1 if cut else 1; q[3:3 + len(vals)] = vals; s.o.append(q)
        if not cut: s.lo.append(lo); s.hi.append(hi)
        return s
    def cap(s, a, b, ra, rb=None, k=None, cut=False):
        a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; R = max(ra, rb)
        return s._add(0, k, cut, [*a, *b, ra, rb], np.minimum(a, b) - R, np.maximum(a, b) + R)
    def line(s, pts, rad, k=None, cut=False):
        for i in range(len(pts) - 1): s.cap(pts[i], pts[i + 1], rad[i], rad[i + 1], k, cut)
        return s
    def ball(s, c, r, R=None, k=None, cut=False):
        c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), (3,)); R = np.eye(3) if R is None else R
        return s._add(1, k, cut, [*c, *r, 0, *R.ravel()], c - r.max(), c + r.max())
    def box(s, c, h, rnd=4, R=None, k=None, cut=False):
        c = np.asarray(c, float); h = np.asarray(h, float); R = np.eye(3) if R is None else R; e = np.abs(R) @ h
        return s._add(2, k, cut, [*c, *h, rnd, *R.ravel()], c - e, c + e)
    def also(s, fn): s.extra.append(fn); return s          # fn(points, distance) -> distance
    def field(s, P):
        out = np.empty(len(P)); _field(np.asarray(P, float), np.array(s.o), out)
        for f in s.extra: out = f(P, out)
        return out
    def mesh(s, step=2.0, soften=2):
        lo, hi = np.min(s.lo, 0) - s.k - 3 * step, np.max(s.hi, 0) + s.k + 3 * step; n = np.ceil((hi - lo) / step).astype(int) + 1
        g = np.stack(np.meshgrid(*[lo[i] + step * np.arange(n[i]) for i in range(3)], indexing="ij"), -1)
        f = s.field(g.reshape(-1, 3)).reshape(n).astype(np.float32); v, t, _, _ = marching_cubes(f, 0.0, spacing=(step,) * 3)
        m = Mesh(v + lo, t); a, b, c = (m.V[m.F[:, i]] for i in range(3))
        if (np.cross(a - lo, b - lo) * (c - lo)).sum() < 0: m.F = m.F[:, ::-1]
        for _ in range(soften): relax(m, .5)
        for _ in range(2): m.V -= m.normals() * np.clip(s.field(m.V), -step, step)[:, None] * .9
        return m


def relax(m, k=.5):
    n = len(m.V); S = np.zeros((n, 3)); c = np.zeros(n)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for p, q in ((a, b), (b, a)):
            for j in range(3): S[:, j] += np.bincount(m.F[:, p], m.V[m.F[:, q], j], n)
            c += np.bincount(m.F[:, p], minlength=n)
    m.V += (S / np.maximum(c, 1)[:, None] - m.V) * k; return m


def lighten(m, tris, err=1.0, lock=False):
    """Fewer triangles, keeping the shape. Corners stay on the dense surface."""
    V = np.ascontiguousarray(m.V.astype("f4")); T = np.ascontiguousarray(m.F.astype("u4").ravel()); o = np.zeros_like(T)
    n = meshoptimizer.simplify(o, T, V, target_index_count=int(tris) * 3, target_error=err); T = o[:n].reshape(-1, 3); u, inv = np.unique(T, return_inverse=True)
    return Mesh(m.V[u], inv.reshape(-1, 3), {k: v[u] for k, v in m.A.items()})
def clay(c, tris, step=2.0, soften=2):
    h = c.mesh(step, soften); return h, lighten(h, tris)
