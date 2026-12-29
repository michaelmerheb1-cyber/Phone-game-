"""The light version of a crowd model for far down the hall: its own simple mesh with its own unwrap, and its paint taken off
the full model. The old way kept the full model's texture cuts, and those stopped it at 1,500 to 2,300 triangles."""
import numpy as np, meshoptimizer
from PIL import Image
from scipy.spatial import cKDTree
from shapes import Mesh, unit
import bake as bk


def weld(V, T):
    k = np.round(V * 50).astype(np.int64); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); t = inv.ravel()[T]
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); return first, t[ok]


def kept(P, t, q, n=1500):
    """How much of a part's skin still has skin near it that looks the same way."""
    rng = np.random.default_rng(0)
    def dots(f, n):
        c = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); a = np.linalg.norm(c, axis=1) + 1e-12; k = rng.choice(len(f), n, p=a / a.sum()); r = rng.random((n, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r)
        return P[f[k, 0]] + (P[f[k, 1]] - P[f[k, 0]]) * r[:, :1] + (P[f[k, 2]] - P[f[k, 0]]) * r[:, 1:], (c / a[:, None])[k]
    if not len(q): return 0
    x, n0 = dots(t, n); y, n1 = dots(q, 6000); size = np.ptp(P, axis=0).max(); d, _ = cKDTree(np.c_[y, n1 * size * .12]).query(np.c_[x, n0 * size * .12]); return (d < size * .13).mean()


def build(m, big, tris, size=256, ss=3, small=.35):
    V, T, uv, N, pid = m["V"], m["T"], m["uv"], m["N"], m["pid"]; tp = pid[T[:, 0]]; ids = np.unique(tp); area = lambda P, t: np.linalg.norm(np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]), axis=1).sum() / 2
    H = np.ptp(V[:, 2]); W = []; rows = []
    for i in ids:
        f, t = weld(V[np.unique(T[tp == i])], np.searchsorted(np.unique(T[tp == i]), T[tp == i])); g = np.unique(T[tp == i])[f]; a = area(V[g], t); rows.append([i, g, t, a]); W.append(a ** .62)
    W = np.array(W) / sum(W); parts, src = [], []
    for (i, g, t, a), w in zip(rows, W):
        if a < 2e-4 * H * H: continue      # a stud or a buckle is less than a pixel out there
        goal = max(8, int(tris * w)); P = np.ascontiguousarray(V[g].astype("f4")); q = np.ascontiguousarray(t.astype("u4").ravel()); o = np.zeros_like(q)
        full = q
        for more in (1, 1.6, 2.4, 3.6, 5):      # a part that lost a side of itself gets more triangles
            if len(t) <= goal * more: q = full; break
            n = meshoptimizer.simplify(o, full, P, target_index_count=int(goal * more) * 3, target_error=1.0); q = o[:n].copy(); z = np.unique(q)
            if len(z) and (np.ptp(P[z], axis=0) > .82 * np.ptp(P, axis=0) - .01 * H).all() and kept(P, t, q.reshape(-1, 3)) > .93: break
        q = q.reshape(-1, 3); u, inv = np.unique(q, return_inverse=True); parts.append(bk.Part("f%d" % i, (None, Mesh(V[g][u], inv.reshape(-1, 3))), "", "", 1.0)); src.append((i, g[u]))
    v, t, w, p = bk.unwrap(parts, size, margin=2.0); S = size * ss; X = np.full((S, S), -1, np.int32); B = np.zeros((S, S, 3), np.float32); bk._raster(X, B, w * S, t, .4)
    yy, xx = np.where(X >= 0); k = t[X[yy, xx]]; pos = (v[k] * B[yy, xx][..., None]).sum(1); fn = unit(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]))[X[yy, xx]]; pp = p[k[:, 0]]
    im = np.asarray(big).astype(float); q = big.size[0]; out = np.zeros((len(yy), 4)); rng = np.random.default_rng(1); vid = np.zeros(len(v), int)
    for j, (i, g) in enumerate(src):
        s = np.where(pp == j)[0]; f = T[tp == i]; ar = np.linalg.norm(np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]), axis=1); c = rng.choice(len(f), 60000, p=ar / ar.sum()); r = rng.random((60000, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); b = np.c_[1 - r.sum(1), r]
        A = (V[f[c]] * b[..., None]).sum(1); U = (uv[f[c]] * b[..., None]).sum(1); Nf = unit((N[f[c]] * b[..., None]).sum(1)); sc = H * .035      # near in place and facing the same way
        _, h = cKDTree(np.c_[A, Nf * sc]).query(np.c_[pos[s], fn[s] * sc]); x = np.clip(U[h, 0] * q, 0, q - 1).astype(int); y = np.clip((1 - U[h, 1]) * q, 0, q - 1).astype(int); out[s] = im[y, x]
        z = np.where(p == j)[0]; vid[z] = g[cKDTree(V[g]).query(v[z])[1]]
    a = bk.picture(dict(S=S, yy=yy, xx=xx, part=pp), out); a = np.clip(a, 0, 255); a = a.reshape(size, ss, size, ss, -1).mean((1, 3)); a = Image.fromarray((a + .5).astype(np.uint8), "RGBA")
    # directions of the welded corners, so no seam shows
    Nw = np.zeros((len(v), 3)); fc = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); _, inv = np.unique(np.c_[np.round(v * 50).astype(np.int64), p], axis=0, return_inverse=True); inv = inv.ravel(); acc = np.zeros((inv.max() + 1, 3)); [np.add.at(acc, inv[t[:, c]], fc) for c in range(3)]; Nw = unit(acc[inv])
    return dict(V=v, N=Nw, T=t, uv=w, src=vid), a
