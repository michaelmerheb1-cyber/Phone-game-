"""Sculpts a character from its painted turnaround sheet.

Shapes are soft solids given in the sheet's own pixels: P(front px, row, side px). They melt into each other, get
trimmed to the painted outlines, and become one mesh per part. The paint is then baked on from front, side and back,
hidden spots are filled from the nearest visible paint, and corners are darkened. Parts follow bones, and the clips
(walk, dance, hit, death ...) are worked out here and stored as finished bone positions, so a crowd is cheap to draw.
Output: game/models/<name>.bin + game/textures/<name>.png
"""
import json, math, os, struct, sys
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import bpy, meshoptimizer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")


def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)


class Part:
    def __init__(s, name, bone, tris, k=8, hull="fs", step=4, lod=None, paint=None, tile=1.0):
        s.name, s.bone, s.tris, s.k, s.hull, s.step, s.lod, s.paint = name, bone, tris, k, hull, step, lod, paint
        s.ops, s.lo, s.hi, s.bend, s.tile = [], [], [], None, tile


class Sculpt:
    def __init__(s, path, name, height, front, side, back, top, feet, tex=512, glow=None, gain=1.0, glow_cut=(120, 175)):
        s.name, s.k, s.feet, s.fx, s.sx, s.bx, s.tex = name, height / (feet - top), feet, front, side, back, tex
        a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
        s.H, s.W = a.shape[:2]
        bg = np.median(np.concatenate([a[:, :8], a[:, -8:]], 1), axis=1)[:, None]
        d = np.abs(a - bg).max(2)
        m = nd.binary_fill_holes(nd.binary_opening(d > 13))
        lab, n = nd.label(m); size = nd.sum(m, lab, range(1, n + 1))
        s.mask = m = np.isin(lab, [i + 1 for i, v in enumerate(size) if v > 260])
        s.sd = (nd.distance_transform_edt(~m) - nd.distance_transform_edt(m)).astype(np.float32)
        s.sd = nd.gaussian_filter(s.sd, 1.0)
        inner = nd.binary_erosion(m, iterations=4)
        iy, ix = nd.distance_transform_edt(~inner, return_distances=False, return_indices=True)
        paint = a[iy, ix]
        g = np.zeros((s.H, s.W), np.float32)
        hot = np.maximum(paint[..., 0], paint[..., 1])
        q = np.clip((hot - paint[..., 2] - glow_cut[0]) / 60, 0, 1) * np.clip((hot - glow_cut[1]) / 45, 0, 1)
        for x0, y0, x1, y1 in (glow or []): g[y0:y1, x0:x1] = q[y0:y1, x0:x1]
        s.paint = np.clip(255 * (1 - (1 - paint / 255) ** gain), 0, 255).astype(np.float32) if gain != 1 else paint
        s.glow = nd.gaussian_filter(g, 1.0)
        s.parts, s.bones, s.clips = [], [], []
        s.far_tex = max(128, tex // 2); s.views = None

    # ---- model pixels: x right, y back, z up, feet on 0
    def P(s, px, row, sy): return np.array([px - s.fx, sy - s.sx, s.feet - row], float)
    def bone(s, name, parent, px, row, sy):
        s.bones.append((name, parent, s.P(px, row, sy))); return len(s.bones) - 1
    def part(s, name, bone, tris, **kw):
        p = Part(name, bone, tris, **kw); s.parts.append(p); s.cur = p; return p
    def _op(s, f, lo, hi, cut=False, k=None):
        s.cur.ops.append((f, cut, s.cur.k if k is None else k))
        if not cut: s.cur.lo.append(lo); s.cur.hi.append(hi)

    # ---- shapes
    def loft(s, keys, n=2.3, rnd=10, **kw):
        q = np.array(sorted(keys, key=lambda t: -t[0]), float)
        z = s.feet - q[:, 0]
        x0, x1, y0, y1 = (PchipInterpolator(z, q[:, i] - (s.fx if i < 3 else s.sx)) for i in (1, 2, 3, 4))
        zl, zh = z[0], z[-1]
        def f(p):
            zc = np.clip(p[..., 2], zl, zh)
            a, b, c, d = x0(zc), x1(zc), y0(zc), y1(zc)
            rx, ry = np.maximum((b - a) / 2, .5), np.maximum((d - c) / 2, .5)
            u, v = np.abs(p[..., 0] - (a + b) / 2) / rx, np.abs(p[..., 1] - (c + d) / 2) / ry
            r = (u ** n + v ** n) ** (1 / n)
            e = (r - 1) * np.minimum(rx, ry)
            w = np.abs(p[..., 2] - (zl + zh) / 2) - (zh - zl) / 2
            return smax(e, w, rnd)
        s._op(f, [q[:, 1].min() - s.fx, q[:, 3].min() - s.sx, zl], [q[:, 2].max() - s.fx, q[:, 4].max() - s.sx, zh], **kw)
    def ball(s, c, r, **kw):
        c = s.P(*c); r = np.array([r] * 3 if np.isscalar(r) else (r[0], r[2], r[1]), float)
        def f(p):
            q = (p - c) / r; l = np.sqrt((q ** 2).sum(-1))
            return (l - 1) * r.min() if r.max() / r.min() > 2.5 else l * (l - 1) / np.maximum(np.sqrt(((q / r) ** 2).sum(-1)), 1e-6)
        s._op(f, c - r, c + r, **kw)
    def cap(s, a, b, r0, r1=None, **kw):
        a, b, r1 = s.P(*a), s.P(*b), r0 if r1 is None else r1
        d = b - a; dd = d @ d
        def f(p):
            t = np.clip(((p - a) @ d) / dd, 0, 1)
            return np.sqrt(((p - a - t[..., None] * d) ** 2).sum(-1)) - (r0 + (r1 - r0) * t)
        R = max(r0, r1); s._op(f, np.minimum(a, b) - R, np.maximum(a, b) + R, **kw)
    def path(s, pts, r, twist=0, amp=0, **kw):
        """A rope or bar through points. twist = turns of a rope lay over its whole length."""
        q = np.array([s.P(*p) for p in pts]); t = np.r_[0, np.cumsum(np.sqrt((np.diff(q, axis=0) ** 2).sum(1)))]
        n = max(12, int(t[-1] / 7)); c = np.stack([PchipInterpolator(t, q[:, i])(np.linspace(0, t[-1], n)) for i in range(3)], 1)
        tree = cKDTree(c); tan = np.gradient(c, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
        up = np.array([.3, .9, .2]); u = np.cross(tan, up); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(tan, u)
        def f(p):
            sh = p.shape[:-1]; P_ = p.reshape(-1, 3); _, i = tree.query(P_)
            v = P_ - c[i]; al = np.clip((v * tan[i]).sum(1), -4, 4); v = v - al[:, None] * tan[i]
            d = np.linalg.norm(v, axis=1)
            if twist:
                an = np.arctan2((v * w[i]).sum(1), (v * u[i]).sum(1))
                d = d - amp * np.cos(3 * (an - math.tau * twist * (i + al * n / t[-1]) / n))
            return (d - r).reshape(sh)
        s._op(f, c.min(0) - r - amp, c.max(0) + r + amp, **kw)
    def rod(s, a, b, r, inner=0, rnd=3, **kw):
        """A flat-ended round bar, or a pipe or ring when it has an inner radius."""
        a, b = s.P(*a), s.P(*b); d = b - a; L = np.linalg.norm(d); d = d / L
        def f(p):
            q = p - a; t = q @ d; e = np.sqrt(np.maximum(((q - t[..., None] * d) ** 2).sum(-1), 0))
            h = np.abs(t - L / 2) - L / 2
            g = smax(e - r, h, rnd)
            return smax(g, inner - e, rnd) if inner else g
        s._op(f, np.minimum(a, b) - r, np.maximum(a, b) + r, **kw)
    def turned(s, a, b, prof, squash=1.0, wall=0, rnd=3, **kw):
        """Turned on a lathe from a to b. prof = [(0..1 along, radius)]. squash flattens it front to back. wall = hollow from the b end."""
        a, b = s.P(*a), s.P(*b); d = b - a; L = np.linalg.norm(d); d /= L; u = np.array([1., 0, 0]) if abs(d[0]) < .9 else np.array([0., 0, 1]); u -= d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u)
        q = np.array(prof, float); R = PchipInterpolator(q[:, 0] * L, q[:, 1])
        def f(p):
            v = p - a; t = v @ d; r = R(np.clip(t, 0, L)); e = np.sqrt((v @ u) ** 2 + ((v @ w) / squash) ** 2)
            g = smax((e - r) * min(1, squash), np.maximum(-t, t - L), rnd)
            return smax(g, -np.maximum(e - r + wall, wall * .8 - t), rnd) if wall else g
        m = q[:, 1].max(); s._op(f, np.minimum(a, b) - m, np.maximum(a, b) + m, **kw)
    def box(s, c, h, rnd=6, rot=None, **kw):
        c = s.P(*c); h = np.array([h[0], h[2], h[1]], float)
        R = euler(*(rot or (0, 0, 0)))
        def f(p):
            q = np.abs((p - c) @ R) - h + rnd
            return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - rnd
        e = np.abs(R) @ h; s._op(f, c - e, c + e, **kw)
    def ring(s, c, R, r, axis="y", squash=1.0, flat=1.0, **kw):
        c = s.P(*c); i = {"x": 0, "y": 1, "z": 2}[axis]; o = [j for j in range(3) if j != i]
        def f(p):
            q = p - c
            e = np.sqrt(q[..., o[0]] ** 2 + (q[..., o[1]] / squash) ** 2) - R
            return np.sqrt(e ** 2 + (q[..., i] / flat) ** 2) - r
        m = np.full(3, R * max(1, squash) + r); s._op(f, c - m, c + m, **kw)

    # ---- fields
    def _sample2(s, img, col, row): return nd.map_coordinates(img, [row, col], order=1, mode="nearest")
    def _hull(s, p, kind, k=5):
        d = None
        if "f" in kind: d = s._sample2(s.sd, p[..., 0] + s.fx, s.feet - p[..., 2])
        if "b" in kind: d = s._sample2(s.sd, s.bx - p[..., 0], s.feet - p[..., 2])
        if "s" in kind:
            e = s._sample2(s.sd, p[..., 1] + s.sx, s.feet - p[..., 2]); d = e if d is None else smax(d, e, k)
        return d
    def field(s, part, p):
        d = None
        for f, cut, k in part.ops:
            e = f(p)
            d = e if d is None else (smax(d, -e, k) if cut else smin(d, e, k))
        if part.hull: d = smax(d, s._hull(p, part.hull) + .5, 4)
        return d

    # ---- meshing
    def _mesh(s, part, step=None):
        lo, hi = np.min(part.lo, 0) - 9, np.max(part.hi, 0) + 9
        st = step or part.step; n = np.ceil((hi - lo) / st).astype(int) + 1
        ax = [lo[i] + st * np.arange(n[i]) for i in range(3)]
        g = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
        F = s.field(part, g)
        v, f, _, _ = marching_cubes(F.astype(np.float32), 0.0, spacing=(st, st, st)); v = v + lo
        return v, f[:, ::-1] if _inward(v, f) else f
    def _reduce(s, v, f, tris):
        V, T = np.ascontiguousarray(v.astype("f4")), np.ascontiguousarray(f.astype("u4").ravel())
        out = np.zeros_like(T)
        n = meshoptimizer.simplify(out, T, V, target_index_count=int(tris) * 3, target_error=1.0)
        T = out[:n].reshape(-1, 3); used, inv = np.unique(T, return_inverse=True); return V[used].astype(float), inv.reshape(-1, 3)
    def _fit(s, p, v, f, tris):
        """Fewer triangles, then every corner is pulled back onto the true surface."""
        st = p.step
        while len(f) > tris * 90: st *= 1.3; v, f = s._mesh(p, st)
        V, T = s._reduce(v, f, tris)
        for _ in range(3):
            d = s.field(p, V); V = V - s._normal(p, V) * np.clip(d, -6, 6)[:, None] * .8
        return V, T
    def _normal(s, part, v, h=2.0):
        g = np.stack([s.field(part, v + np.eye(3)[i] * h) - s.field(part, v - np.eye(3)[i] * h) for i in range(3)], -1)
        return g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]
    def _weights(s, part, v):
        """part.bone: one bone, or [(bone, z or point) ...] blended along the way."""
        if isinstance(part.bone, int): return np.full(len(v), part.bone), np.zeros(len(v), int), np.ones(len(v))
        b = part.bone; axis, soft = b["axis"], b["soft"]
        c = s.P(*b["at"]); t = np.clip(((v - c) @ np.array(axis, float)) / soft + .5, 0, 1); t = t * t * (3 - 2 * t)
        return np.full(len(v), b["a"]), np.full(len(v), b["b"]), 1 - t

    def build(s, face="toward", look=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        A, L = [], []
        for i, p in enumerate(s.parts):
            v, f = s._mesh(p); V, T = s._fit(p, v, f, p.tris); A.append((i, V, T))
            if p.lod is not False:
                W, U = s._fit(p, v, f, p.lod or max(16, p.tris // 4)); L.append((i, W, U))
        meshes = {}
        for kind, M, size in (("near", A, s.tex), ("far", L, s.far_tex)):
            if not M: continue
            V, T, pid = _cat(M); N = np.concatenate([s._normal(s.parts[i], v) for i, v, _ in M])
            uv, Tuv, vmap = s._unwrap(V, T, pid)
            V2, N2, pid2 = V[vmap], N[vmap], pid[vmap]
            img = s._bake(V2, N2, Tuv, uv, pid2, V, T, size)
            Image.fromarray(img).save(f"{ROOT}/game/textures/{s.name}{'' if kind == 'near' else '_far'}.png", optimize=True)
            W = [s._weights(s.parts[i], v) for i, v, _ in M]
            b0, b1, w = (np.concatenate([x[j] for x in W])[vmap] for j in range(3))
            meshes[kind] = s._pack(V2, N2, uv, b0, b1, w, Tuv)
            if kind == "near": V0, T0 = V, T
        s._write(meshes, face)
        print(f"{s.name}: " + ", ".join(f"{k} {len(v[1])} tris {len(v[0])} verts" for k, v in meshes.items()) + f", {len(s.bones)} bones, match {s.match(V0, T0)}")

    def match(s, V, T):
        """How well the outline fits the sheet, front and side, 1 = the same."""
        out = []
        for ax, cx in ((0, s.fx), (1, s.sx)):
            m = np.zeros((s.H, s.W), bool); _fill(m, V[:, ax] + cx, s.feet - V[:, 2], T)
            x0, x1 = int(max(0, (V[:, ax] + cx).min() - 25)), int((V[:, ax] + cx).max() + 25)
            a, b = m[:, x0:x1], s.mask[:, x0:x1]; out.append(round(float((a & b).sum() / max(1, (a | b).sum())), 3))
        return out

    def _unwrap(s, V, T, pid):
        me = bpy.data.meshes.new("u"); me.from_pydata(V.tolist(), [], T.tolist()); me.update()
        o = bpy.data.objects.new("u", me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.004, area_weight=0.2)
        bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode="OBJECT"); me = o.data
        U = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", U); U = U.reshape(-1, 2)
        vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi)
        key = np.concatenate([vi[:, None], np.round(U * 4096).astype(int)], 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel(); P = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_start", P)
        F = np.stack([inv[P], inv[P + 1], inv[P + 2]], 1)
        bpy.data.objects.remove(o); return U[first], F, vi[first]

    def _bake(s, V, N, T, uv, pid, V0, T0, S):
        X = np.full((S, S), -1, np.int32); B = np.zeros((S, S, 3), np.float32)
        _raster(X, B, uv * S, T)
        yy, xx = np.where(X >= 0); t = T[X[yy, xx]]; b = B[yy, xx][..., None]
        pos = (V[t] * b).sum(1); nor = (N[t] * b).sum(1); part = pid[t[:, 0]]
        for i, p in enumerate(s.parts):
            q = part == i
            if q.any(): nor[q] = s._normal(p, pos[q], 1.5)
        rgb = np.zeros((len(pos), 3), np.float32); glow = np.zeros(len(pos), np.float32); W = np.zeros(len(pos), np.float32)
        views = {"f": (0, s.fx, 1, 1, -1), "b": (0, s.bx, -1, 1, 1), "s": (1, s.sx, 1, 0, 1), "m": (1, s.sx, 1, 0, -1)}
        noside = np.array([bool(p.paint and "noside" in p.paint) for p in s.parts])[part]
        if s.views: views = s.views
        for v, (ax, cx, sg, dax, dsg) in views.items():
            D = np.full((s.H, s.W), 1e9, np.float32)
            col0 = cx + sg * V0[:, ax]
            _depth(D, col0, s.feet - V0[:, 2], -dsg * V0[:, dax], T0)
            col, row = cx + sg * pos[:, ax], s.feet - pos[:, 2]
            d = s._sample2(np.minimum(D, 5e3), col, row)
            face = nor[:, dax] * dsg
            w = np.clip((face - .12) / .6, 0, 1) ** 2 * (-dsg * pos[:, dax] < d + 7)
            w = w * (s._sample2(s.sd, col, row) < 1.5)
            if v in "sm": w = np.where(noside, 0, w)
            w = w.astype(np.float32) + 0
            for c in range(3): rgb[:, c] += w * s._sample2(s.paint[..., c], col, row)
            glow += w * s._sample2(s.glow, col, row); W += w
        ok = W > .03
        rgb[ok] /= W[ok, None]; glow[ok] /= W[ok]
        for i, p in enumerate(s.parts):
            q = part == i
            if p.paint and "stamp" in p.paint: s._stamp(p, pos, nor, q, rgb, glow, ok)
        # hidden spots: a blend of the nearest seen paint on the same part, facing much the same way
        for i in range(len(s.parts)):
            q = part == i; a, h = q & ok, q & ~ok
            if not h.any(): continue
            if a.sum() < 20: a = ok
            feat = lambda m: np.concatenate([pos[m], nor[m] * 45], 1)
            dist, j = cKDTree(feat(a)).query(feat(h), k=6)
            w = 1 / (dist + 3) ** 2; w /= w.sum(1)[:, None]
            rgb[h] = (rgb[a][j] * w[..., None]).sum(1); glow[h] = (glow[a][j] * w).sum(1) * .6
        for i, p in enumerate(s.parts):     # a brighter coat, and a small ember painted on one spot
            q = part == i
            if p.paint and "lift" in p.paint: rgb[q] = np.minimum(255, rgb[q] * p.paint["lift"] + np.array(p.paint.get("warm", (0, 0, 0)), np.float32))
            if p.paint and "ember" in p.paint:
                x, r, y, R = p.paint["ember"]; w = np.clip((R - np.linalg.norm(pos[q] - s.P(x, r, y), axis=1)) / (R * .45), 0, 1)
                rgb[q] = rgb[q] * (1 - w[:, None]) + np.array([255, 150, 40], np.float32) * w[:, None]; glow[q] = np.maximum(glow[q] * (w <= 0), w)
        ao = s._ao(pos, nor); keep = np.clip(glow, 0, 1)
        rgb = rgb * (ao * (1 - keep) + keep)[:, None]
        img = np.zeros((S, S, 4), np.float32); img[yy, xx, :3] = rgb; img[yy, xx, 3] = 255 - np.clip(glow, 0, 1) * 250
        have = np.zeros((S, S), bool); have[yy, xx] = True
        iy, ix = nd.distance_transform_edt(~have, return_distances=False, return_indices=True)
        return np.clip(img[iy, ix], 0, 255).astype(np.uint8)[::-1]

    def _stamp(s, p, pos, nor, q, rgb, glow, ok):
        """Wears a patch of the sheet: u round the part's long axis, v along it."""
        x0, y0, x1, y1 = p.paint["stamp"]; P_ = pos[q]
        if not len(P_): return
        lo, hi = P_.min(0), P_.max(0); ax = p.paint.get("axis", int(np.argmax(hi - lo)))
        o = [i for i in range(3) if i != ax]; c = (lo + hi) / 2
        a = np.arctan2(P_[:, o[0]] - c[o[0]], P_[:, o[1]] - c[o[1]]) / math.tau * p.paint.get("rep", 2) % 1; a = 1 - np.abs(2 * a - 1)
        t = (P_[:, ax] - lo[ax]) / max(1e-6, hi[ax] - lo[ax])
        if p.paint.get("flip"): t = 1 - t
        if p.paint.get("planar"):      # one small picture, the same from every side
            i = np.where(np.abs(nor[q][:, 0]) > np.abs(nor[q][:, 1]), 1, 0); r = np.arange(len(P_))
            a = (P_[r, i] - lo[i]) / np.maximum(1e-6, (hi - lo)[i]); t = (hi[2] - P_[:, 2]) / max(1e-6, hi[2] - lo[2])
        col, row = x0 + (x1 - x0) * a, y0 + (y1 - y0) * t
        for c_ in range(3): rgb[q, c_] = s._sample2(s.paint[..., c_], col, row)
        glow[q] = s._sample2(s.glow, col, row); ok[q] = True

    def _ao(s, pos, nor):
        """Darkens creases: walks out along the normal and checks how close everything else is."""
        lo = np.min([np.min(p.lo, 0) for p in s.parts], 0) - 40; hi = np.max([np.max(p.hi, 0) for p in s.parts], 0) + 40; st = 8
        ax = [np.arange(lo[i], hi[i] + st, st) for i in range(3)]
        g = np.stack(np.meshgrid(*ax, indexing="ij"), -1); F = None
        for p in s.parts:
            if p.paint and "noao" in p.paint: continue
            e = s.field(p, g); F = e if F is None else np.minimum(F, e)
        s.F, s.Flo, s.Fst = F, lo, st
        o = np.zeros(len(pos))
        for h, w in ((8, .30), (18, .28), (36, .24), (64, .18)):
            d = nd.map_coordinates(F, ((pos + nor * h - lo) / st).T, order=1, mode="nearest")
            o += w * np.clip((h - d) / h, 0, 1.3)
        o += .14 * np.clip(-nor[:, 2], 0, 1)
        return np.clip(1.06 - .95 * o, .3, 1.06)

    def _pack(s, V, N, uv, b0, b1, w, T):
        k = s.k; P_ = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) * k; Q = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1)
        vert = np.concatenate([P_, Q, uv[:, :1], 1 - uv[:, 1:], (b0 + 64 * b1)[:, None], w[:, None]], 1).astype("<f4")
        return vert, T[:, ::-1].astype("<i4")      # the engine wants clockwise faces

    def clip(s, name, frames, fn, loop=True, beats=2):
        """fn(t 0..1) gives {bone: dict(r=(x,y,z degrees), t=(x,y,z) in body heights, s=scale)}"""
        s.clips.append((name, frames, fn, loop, beats))
    def _matrices(s):
        k = s.k; idx = {b[0]: i for i, b in enumerate(s.bones)}; H = max(1.0, (s.feet - 0) * k)
        piv = [np.array([b[2][0], b[2][2], -b[2][1]]) * k for b in s.bones]; rows = []; meta = []; at = 0
        for name, frames, fn, loop, beats in s.clips:
            for i in range(frames):
                pose = fn(i / frames if loop else i / (frames - 1)); G = []
                for j, (bn, par, _) in enumerate(s.bones):
                    q = pose.get(bn, {}); R = euler(*q.get("r", (0, 0, 0)))
                    sc = q.get("s", 1); sc = np.diag([sc] * 3 if np.isscalar(sc) else sc)
                    M = np.eye(4); M[:3, :3] = R @ sc; M[:3, 3] = piv[j] + np.array(q.get("t", (0, 0, 0))) - M[:3, :3] @ piv[j]
                    G.append(G[idx[par]] @ M if par else M)
                rows.append(np.stack([g[:3] for g in G]))
            meta.append([name, at, frames, loop, beats]); at += frames
        return np.array(rows, "<f4"), meta
    def _write(s, meshes, face):
        M, meta = s._matrices() if s.clips else (np.zeros((0, 0, 3, 4), "<f4"), [])
        head = {"name": s.name, "bones": [b[0] for b in s.bones], "pivots": [[float(b[2][0] * s.k), float(b[2][2] * s.k), float(-b[2][1] * s.k)] for b in s.bones], "clips": meta, "frames": len(M), "meshes": {}}
        blob = b""
        for n, (v, t) in meshes.items():
            head["meshes"][n] = [len(blob), len(v), len(blob) + v.nbytes, len(t) * 3]; blob += v.tobytes() + t.tobytes()
        head["anim"] = len(blob); blob += M.tobytes()
        h = json.dumps(head).encode(); h += b" " * (-(len(h) + 4) % 4)
        open(f"{ROOT}/game/models/{s.name}.bin", "wb").write(__import__("gzip").compress(struct.pack("<I", len(h)) + h + blob, 9, mtime=0))


def euler(x, y, z):
    """Turns about x, then z, then y, in degrees, y up."""
    a, b, c = (math.radians(q) for q in (x, y, z))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ Z @ X


def _cat(A):
    V, T, p, n = [], [], [], 0
    for i, v, t in A: V.append(v); T.append(t + n); p.append(np.full(len(v), i)); n += len(v)
    return np.concatenate(V), np.concatenate(T), np.concatenate(p)
def _inward(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; return (np.cross(a, b) * c).sum() < 0

@njit(cache=True)
def _raster(X, B, uv, T):
    S = X.shape[0]
    for i in range(len(T)):
        a, b, c = uv[T[i, 0]], uv[T[i, 1]], uv[T[i, 2]]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(a[1], b[1], c[1]) - 1)), min(S, int(max(a[1], b[1], c[1]) + 2))):
            for x in range(max(0, int(min(a[0], b[0], c[0]) - 1)), min(S, int(max(a[0], b[0], c[0]) + 2))):
                px, py = x + .5, y + .5
                w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d
                w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d
                if w1 >= -.001 and w2 >= -.001 and w1 + w2 <= 1.001: X[y, x] = i; B[y, x, 0] = 1 - w1 - w2; B[y, x, 1] = w1; B[y, x, 2] = w2

@njit(cache=True)
def _depth(D, col, row, dep, T):
    H, W = D.shape
    for i in range(len(T)):
        p, q, r = T[i]
        d = (col[q] - col[p]) * (row[r] - row[p]) - (col[r] - col[p]) * (row[q] - row[p])
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(row[p], row[q], row[r]))), min(H, int(max(row[p], row[q], row[r]) + 2))):
            for x in range(max(0, int(min(col[p], col[q], col[r]))), min(W, int(max(col[p], col[q], col[r]) + 2))):
                w1 = ((x - col[p]) * (row[r] - row[p]) - (col[r] - col[p]) * (y - row[p])) / d
                w2 = ((col[q] - col[p]) * (y - row[p]) - (x - col[p]) * (row[q] - row[p])) / d
                if w1 >= -.02 and w2 >= -.02 and w1 + w2 <= 1.02:
                    z = dep[p] * (1 - w1 - w2) + dep[q] * w1 + dep[r] * w2
                    if z < D[y, x]: D[y, x] = z

def _fill(m, col, row, T):
    D = np.full(m.shape, 1e9, np.float32); _depth(D, col, row, np.zeros(len(col)), T); m |= D < 1e8
