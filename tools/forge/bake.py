"""From parts to a textured model: unwraps the light mesh, reads the dense mesh through it with rays, and hands the
painter one record per texel (place, direction, hollows, edges, part)."""
import math
import numpy as np
from numba import njit, prange
from scipy import ndimage as nd
import bpy, bmesh
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from shapes import Mesh, unit


class Part:
    """name, (dense, light), mat = paint, bone = a bone name or fn(V) -> [(bone, weight array) ...], res = share of texture"""
    def __init__(s, name, pair, mat, bone, res=1.0, noao=False, tag=0, solo=None, light=None, **kw):
        s.name, s.hi, s.lo, s.mat, s.bone, s.res, s.noao, s.tag, s.kw = name, pair[0], pair[1], mat, bone, res, noao, tag, kw
        s.solo = solo


def unwrap(parts, size, margin=3, angle=66):
    """One UV map for all parts. Returns light mesh arrays split at the seams."""
    bpy.ops.wm.read_factory_settings(use_empty=True); obs = []
    for i, p in enumerate(parts):
        me = bpy.data.meshes.new(p.name); me.from_pydata((p.lo.V * p.res).tolist(), [], p.lo.F.tolist()); me.update()
        o = bpy.data.objects.new(p.name, me); bpy.context.collection.objects.link(o); o.select_set(True); obs.append(o)
        at = me.attributes.new("part", "INT", "FACE"); at.data.foreach_set("value", np.full(len(me.polygons), i, np.int32))
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0, area_weight=.4, correct_aspect=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # open sheets of metal and cloth are laid out in one piece, so no seam crosses the middle
    for o, p in zip(obs, parts):
        if not p.kw.get("sheet"): continue
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bm = bmesh.from_edit_mesh(o.data)
        for e in bm.edges: e.seam = (not e.is_manifold) or e.calc_face_angle(0) > math.radians(p.kw["sheet"])
        bmesh.update_edit_mesh(o.data); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0); bpy.ops.object.mode_set(mode="OBJECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=margin / size, rotate=True, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT"); me = o.data; nl = len(me.loops)
    uv = np.empty(nl * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    vi = np.empty(nl, int); me.loops.foreach_get("vertex_index", vi); pf = np.empty(len(me.polygons), np.int32); me.attributes["part"].data.foreach_get("value", pf)
    ls = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_start", ls)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    key = np.concatenate([vi[:, None], np.round(uv * 65536).astype(np.int64)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    T = inv[np.stack([ls, ls + 1, ls + 2], 1)]; pid = np.zeros(len(first), int); pid[T.ravel()] = np.repeat(pf, 3)
    return co[vi[first]] / np.array([p.res for p in parts])[pid][:, None], T, uv[first], pid


@njit(cache=True)
def _raster(X, B, uv, T, grow):
    S = X.shape[0]
    for i in range(len(T)):
        a, b, c = uv[T[i, 0]], uv[T[i, 1]], uv[T[i, 2]]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(a[1], b[1], c[1]) - 1)), min(S, int(max(a[1], b[1], c[1]) + 2))):
            for x in range(max(0, int(min(a[0], b[0], c[0]) - 1)), min(S, int(max(a[0], b[0], c[0]) + 2))):
                px, py = x + .5, y + .5; w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d; w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d
                m = min(w1, w2, 1 - w1 - w2)
                if m >= -1e-6 or (X[y, x] < 0 and m > -grow): X[y, x] = i; B[y, x, 0] = 1 - w1 - w2; B[y, x, 1] = w1; B[y, x, 2] = w2


class Rays:
    def __init__(s, m):
        s.sc = rs.EmbreeScene(); s.m = m; V = m.V.astype(np.float32); s.tm = TriangleMesh(s.sc, V[m.F]); s.N = m.normals()
    def shoot(s, o, d, far=1e6):
        q = s.sc.run(o.astype(np.float32), d.astype(np.float32), np.full(len(o), far, np.float32), output=True)
        return q["primID"], q["tfar"], q["u"], q["v"]
    def hit(s, o, d, far=1e6): return s.sc.run(o.astype(np.float32), d.astype(np.float32), np.full(len(o), far, np.float32), query="OCCLUDED") >= 0


def curvature(m, k=(2, 12)):
    """How much a point sticks out (+) or in (-), at a fine and a broad scale."""
    from sdf import relax
    N = m.normals(); out = []; q = m.copy(); done = 0; E = np.linalg.norm(m.V[m.F[:, 0]] - m.V[m.F[:, 1]], axis=1).mean()
    for n in k:
        for _ in range(n - done): relax(q, .7)
        done = n; out.append(((m.V - q.V) * N).sum(1) / E)
    return out


def bake(parts, size=2048, ss=1, reach=14, ao_rays=48, ao_far=90, ao_size=1024, unwrapped=None):
    V, T, uv, pid = unwrapped or unwrap(parts, size); S = size
    X = np.full((S, S), -1, np.int32); B = np.zeros((S, S, 3), np.float32); _raster(X, B, uv * S, T, .15)
    yy, xx = np.where(X >= 0); t = T[X[yy, xx]]; b = B[yy, xx].astype(float); part = pid[t[:, 0]]
    # the light mesh borrows its directions from the dense one, so the two agree
    N = np.zeros_like(V); from scipy.spatial import cKDTree
    for i, p in enumerate(parts):
        q = pid == i; Nh = p.hi.normals(); d, j = cKDTree(p.hi.V).query(V[q], k=8); w = 1 / (d + .6); N[q] = unit((Nh[j] * w[..., None]).sum(1))
    fn = unit(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]))
    P0 = (V[t] * b[..., None]).sum(1); D = unit((N[t] * b[..., None]).sum(1)); G = {}
    pos, nor = P0.copy(), D.copy(); fine = np.zeros(len(P0)); broad = np.zeros(len(P0)); extra = {}
    for i, p in enumerate(parts):
        q = np.where(part == i)[0]
        if not len(q): continue
        R = Rays(p.hi); rc = p.kw.get("reach", reach); o, d = P0[q] + D[q] * rc, -D[q]; h, tf, u, v = R.shoot(o, d, rc * 2)
        bad = h < 0
        if bad.any():       # missed: the nearest point will do
            _, j = cKDTree(p.hi.V).query(P0[q][bad]); 
        f = p.hi.F[np.maximum(h, 0)]; w = np.stack([1 - u - v, u, v], 1)
        if bad.any(): f[bad] = j[:, None]; w[bad] = 1 / 3
        c1, c2 = curvature(p.hi); get = lambda a: (a[f] * (w[..., None] if a.ndim == 2 else w)).sum(1)
        pos[q] = get(p.hi.V); nor[q] = unit(get(R.N)); fine[q] = get(c1); broad[q] = get(c2)
        for k, a in p.hi.A.items(): extra.setdefault(k, np.zeros(len(P0)))[q] = get(a)
        p.miss = bad.mean()
    # daylight that reaches each spot, with every part in place
    st = max(1, S // ao_size); low = ((yy % st == 0) & (xx % st == 0)) if st > 1 else np.ones(len(yy), bool)
    solid = [p for p in parts if not p.noao]; ao = np.ones(len(P0))
    from shapes import join
    R = Rays(join([Mesh(p.hi.V, p.hi.F) for p in solid])); idx = np.where(low)[0]; o = pos[idx] + nor[idx] * .8; acc = np.zeros(len(idx)); up = np.zeros(len(idx)); rng = np.random.default_rng(1)
    for k in range(ao_rays):
        z = (k + .5) / ao_rays; r = math.sqrt(z); a = rng.random(len(idx)) * math.tau; l = np.stack([r * np.cos(a), r * np.sin(a), np.full(len(idx), math.sqrt(1 - z))], 1)
        x = unit(np.cross(nor[idx], np.where(np.abs(nor[idx][:, :1]) > .8, [[0., 1, 0]], [[1., 0, 0]]))); y = np.cross(nor[idx], x); d = x * l[:, :1] + y * l[:, 1:2] + nor[idx] * l[:, 2:]
        acc += ~R.hit(o, d, ao_far)
        if k % 2 == 0: up += ~R.hit(o, d, 15)
    def spread(v):
      im = np.full((S // st, S // st), np.nan); im[yy[idx] // st, xx[idx] // st] = v; ok = ~np.isnan(im); w = nd.gaussian_filter(ok.astype(float), .8); im = nd.gaussian_filter(np.where(ok, im, 0), .8) / np.maximum(w, 1e-6)
      ok2 = w > .05; iy, ix = nd.distance_transform_edt(~ok2, return_distances=False, return_indices=True); im = im[iy, ix]
      return nd.map_coordinates(im, [(yy + .5) / st - .5, (xx + .5) / st - .5], order=1, mode="nearest") if st > 1 else im[yy, xx]
    ao = spread(acc / ao_rays); near = spread(up / ((ao_rays + 1) // 2))
    G = dict(S=S, yy=yy, xx=xx, part=part, pos=pos, nor=nor, fine=fine, broad=broad, ao=np.clip(ao, 0, 1), near=np.clip(near, 0, 1), P0=P0, **{"a_" + k: v for k, v in extra.items()})
    M = dict(V=V, T=T, uv=uv, pid=pid, N=N, b=b, t=t)
    return M, G


def tangents(M):
    me = bpy.data.meshes.new("t"); me.from_pydata(M["V"].tolist(), [], M["T"].tolist()); me.update(); l = me.uv_layers.new(name="u")
    l.data.foreach_set("uv", M["uv"][M["T"].ravel()].ravel()); me.normals_split_custom_set_from_vertices(M["N"].tolist()); me.calc_tangents(uvmap="u")
    t = np.empty(len(me.loops) * 3); me.loops.foreach_get("tangent", t); s = np.empty(len(me.loops)); me.loops.foreach_get("bitangent_sign", s); t = t.reshape(-1, 3); vi = M["T"].ravel(); n = len(M["V"])
    A = np.stack([np.bincount(vi, t[:, j], n) for j in range(3)], 1); sg = np.sign(np.bincount(vi, s, n) + 1e-9)
    A -= M["N"] * (A * M["N"]).sum(1)[:, None]; M["tan"] = unit(A); M["sgn"] = sg


def normal_map(M, G, nor):
    """Directions of the dense mesh, told relative to the light one."""
    if "tan" not in M: tangents(M)
    t, b = M["t"], M["b"][..., None]; N = (M["N"][t] * b).sum(1); T = (M["tan"][t] * b).sum(1); Bn = np.cross(M["N"], M["tan"]) * M["sgn"][:, None]; Q = (Bn[t] * b).sum(1)
    m = np.stack([T, Q, N], 2); n = np.linalg.solve(m + np.eye(3) * 1e-9, nor[..., None])[..., 0]; n[:, 2] = np.maximum(n[:, 2], .08); return unit(n)


def picture(G, val, fill=None):
    """Texels to an image, spread past the seams."""
    S = G["S"]; val = np.asarray(val, np.float32); val = val[:, None] if val.ndim == 1 else val
    im = np.zeros((S, S, val.shape[1]), np.float32); im[G["yy"], G["xx"]] = val; have = np.zeros((S, S), bool); have[G["yy"], G["xx"]] = True
    iy, ix = nd.distance_transform_edt(~have, return_distances=False, return_indices=True); return im[iy, ix][::-1]
