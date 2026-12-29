"""Turns a painted turnaround sheet into a small phone model wearing the painting itself.

A sheet shows front, side (facing left) and back on one row, feet on one line. Shapes are given in the sheet's own
pixels, so numbers are read straight off the picture. Every face then takes its paint from the view it points at.

  key rows:  (row, left, right, front, back)   left/right in the FRONT view, front/back in the SIDE view
  loft(...)  skins those rows into a rounded shape.  ball/tube/box add simple shapes, also in sheet pixels.

Parts for crowd models are stored in UV2: x = part, y = height of the point it swings from (see blocks.py).
"""
import bpy, math, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
BODY, ARM_L, ARM_R, LEG_L, LEG_R, HEAD, FLAME = range(7)


class Sheet:
    def __init__(s, path, name, height, front, side, back, top, feet, width=512, glow=None, pad=10, gain=1.0, back_rows=0):
        """front, side, back = x of the body's middle line in each view. top, feet = rows that are `height` apart."""
        s.name, s.k, s.feet = name, height / (feet - top), feet
        s.fx, s.sx, s.bx = front, side, back
        im = Image.open(path).convert("RGB")
        s.W, s.H = im.size
        a = np.asarray(im).astype(float)
        bg = np.median(np.concatenate([a[:, :8], a[:, -8:]], 1), axis=1)[:, None]
        d = np.abs(a - bg).max(2)
        m = nd.binary_fill_holes(nd.binary_opening(d > 13, iterations=1))
        lab, n = nd.label(m)
        size = nd.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, v in enumerate(size) if v > 260])
        s.mask = m
        ys, xs = np.where(m)
        s.crop = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(s.W, xs.max() + pad), min(s.H, ys.max() + pad))
        # paint runs on past the outline, so an edge never shows the gray behind it
        inner = nd.binary_erosion(m, iterations=3)
        iy, ix = nd.distance_transform_edt(~inner, return_distances=False, return_indices=True)
        paint = a[iy, ix]
        g = np.zeros((s.H, s.W))
        if glow:
            r_, g_, b_ = paint[..., 0], paint[..., 1], paint[..., 2]
            for (x0, y0, x1, y1), kind in glow:
                q = np.clip((np.maximum(r_, g_) - b_ - 120) / 60, 0, 1) * np.clip((np.maximum(r_, g_) - 175) / 45, 0, 1)
                if kind == "all": q = np.ones_like(q)
                w = np.zeros_like(g); w[y0:y1, x0:x1] = 1
                g = np.maximum(g, q * w)
        paint = np.clip(255 * (1 - (1 - paint / 255) ** gain), 0, 255) if gain != 1 else paint
        g = nd.gaussian_filter(g, 1.2)
        x0, y0, x1, y1 = s.crop
        size = (width, max(4, round(width * (y1 - y0) / (x1 - x0) / 4) * 4))
        crop = Image.fromarray(paint.astype("uint8")).crop(s.crop).resize(size, Image.LANCZOS)
        crop.putalpha(Image.fromarray((255 - g * 250).astype("uint8")).crop(s.crop).resize(size, Image.BILINEAR))
        p = f"{ROOT}/game/textures/{name}.png"
        crop.save(p, optimize=True)
        s.objs = []
        bpy.ops.wm.read_factory_settings(use_empty=True)

    # ---- sheet pixels to model space
    def x(s, px): return (px - s.fx) * s.k
    def y(s, px): return (px - s.sx) * s.k
    def z(s, row): return (s.feet - row) * s.k

    def _uv(s, view, co):
        row = s.feet - co[2] / s.k
        px = {"f": s.fx + co[0] / s.k, "s": s.sx + co[1] / s.k, "b": s.bx - co[0] / s.k}[view]
        x0, y0, x1, y1 = s.crop
        return ((px - x0) / (x1 - x0), 1 - (row - y0) / (y1 - y0))

    def _add(s, verts, faces, part, pivot, group, smooth=True, view=None, rect=None, stamp=None, color=(1, 1, 1), glow=False, side_bias=1.0, back_bias=1.0):
        me = bpy.data.meshes.new("m")
        me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
        me.update()
        o = bpy.data.objects.new("m", me)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        me = o.data
        if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        a, b = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Part")
        col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        lo = np.min([v.co for v in me.vertices], 0); hi = np.max([v.co for v in me.vertices], 0)
        for p in me.polygons:
            n = p.normal
            v = view or max((("f", -n.y), ("b", n.y * back_bias), ("s", abs(n.x) * .92 * side_bias)), key=lambda t: t[1])[0]
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                if rect:   # wear a patch of the sheet instead: u goes round, v goes along the longest side
                    ax = int(np.argmax(hi - lo)); o1, o2 = [i for i in range(3) if i != ax]
                    c = (lo + hi) / 2
                    t = (math.atan2(co[o1] - c[o1], co[o2] - c[o2]) / math.tau * 2) % 1
                    t = 1 - abs(2 * t - 1)
                    q = (co[ax] - lo[ax]) / max(1e-6, hi[ax] - lo[ax])
                    x0, y0, x1, y1 = s.crop
                    a.data[li].uv = ((rect[0] + (rect[2] - rect[0]) * t - x0) / (x1 - x0), 1 - (rect[1] + (rect[3] - rect[1]) * q - y0) / (y1 - y0))
                elif stamp:   # wear one small picture from the sheet, the same from every side
                    h = 0 if v != "s" else 1
                    q, t = (co[h] - lo[h]) / max(1e-6, hi[h] - lo[h]), (hi[2] - co[2]) / max(1e-6, hi[2] - lo[2])
                    x0, y0, x1, y1 = s.crop
                    a.data[li].uv = ((stamp[0] + (stamp[2] - stamp[0]) * q - x0) / (x1 - x0), 1 - (stamp[1] + (stamp[3] - stamp[1]) * t - y0) / (y1 - y0))
                else: a.data[li].uv = s._uv(v, co)
                b.data[li].uv = (part, 1.0 - (s.z(pivot) if pivot is not None else 0))
                col.data[li].color = (*color, 0.0 if glow else 1.0)
        me.color_attributes.render_color_index = 0
        o["group"] = group
        s.objs.append(o)
        return o

    def loft(s, keys, part=BODY, pivot=None, group="mesh", rings=8, seg=10, n=2.3, round_top=True, round_bottom=True, **kw):
        k = np.array(sorted(keys), float)
        t = np.linspace(0, 1, rings)
        # rings sit closer together at rounded ends
        e = .5 - .5 * np.cos(np.pi * t)
        t = np.where(t < .5, e if round_top else t, e if round_bottom else t)
        rows = k[0, 0] + (k[-1, 0] - k[0, 0]) * t
        v, f = [], []
        for r in rows:
            x0, x1, y0, y1 = (np.interp(r, k[:, 0], k[:, i]) for i in (1, 2, 3, 4))
            cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, max(.4, (x1 - x0) / 2), max(.4, (y1 - y0) / 2)
            for i in range(seg):
                a = math.tau * (i + .5) / seg
                c, d = math.cos(a), math.sin(a)
                q = (abs(c) ** n + abs(d) ** n) ** (-1 / n)
                v.append((s.x(cx + rx * q * c), s.y(cy + ry * q * d), s.z(r)))
        for j in range(rings - 1):
            for i in range(seg):
                f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
        f.append(tuple(range(seg)))
        f.append(tuple((rings - 1) * seg + i for i in range(seg)))
        return s._add(v, f, part, pivot, group, **kw)

    def ball(s, px, row, sy, r, part=BODY, pivot=None, group="mesh", ry=None, rz=None, seg=8, **kw):
        ry, rz = ry or r, rz or r
        v, f, rings = [], [], max(4, seg * 2 // 3)
        for j in range(rings + 1):
            p = math.pi * j / rings
            for i in range(seg):
                a = math.tau * i / seg
                v.append((s.x(px + r * math.sin(p) * math.cos(a)), s.y(sy + ry * math.sin(p) * math.sin(a)), s.z(row - rz * math.cos(p))))
        for j in range(rings):
            for i in range(seg): f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
        return s._add(v, f, part, pivot, group, **kw)

    def tube(s, a, b, r0, r1=None, part=BODY, pivot=None, group="mesh", seg=7, **kw):
        """a, b = (front px, row, side px)"""
        r1 = r0 if r1 is None else r1
        A, B = (np.array([s.x(p[0]), s.y(p[2]), s.z(p[1])]) for p in (a, b))
        d = B - A; d /= np.linalg.norm(d)
        u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
        v = [c + (u * math.cos(math.tau * i / seg) + w * math.sin(math.tau * i / seg)) * r * s.k for c, r in ((A, r0), (B, r1)) for i in range(seg)]
        f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg)), tuple(range(seg, 2 * seg))]
        return s._add(v, f, part, pivot, group, **kw)

    def box(s, x0, x1, r0, r1, y0, y1, part=BODY, pivot=None, group="mesh", bevel=0, **kw):
        v = [(s.x(x), s.y(y), s.z(r)) for r in (r0, r1) for y in (y0, y1) for x in (x0, x1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return s._add(v, f, part, pivot, group, smooth=False, **kw)

    def save(s, origins=None, face_away=False):
        """origins = {part name: (front px, row, side px)} for models whose parts move on their own."""
        origins = origins or {}
        mat = bpy.data.materials.new("paint")
        groups = {}
        for o in s.objs: groups.setdefault(o["group"], []).append(o)
        for g, os_ in groups.items():
            bpy.ops.object.select_all(action="DESELECT")
            for o in os_: o.select_set(True)
            bpy.context.view_layer.objects.active = os_[0]
            if len(os_) > 1: bpy.ops.object.join()
            o = bpy.context.object
            o.name = o.data.name = g
            o.data.materials.clear(); o.data.materials.append(mat)
            if face_away:
                o.rotation_euler = (0, 0, math.pi); bpy.ops.object.transform_apply(rotation=True)
            if g in origins:
                p = origins[g]; c = [s.x(p[0]), s.y(p[2]), s.z(p[1])]
                if face_away: c = [-c[0], -c[1], c[2]]
                bpy.context.scene.cursor.location = c
                bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        bpy.ops.export_scene.gltf(filepath=f"{ROOT}/game/models/{s.name}.glb", export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                                  export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True, export_apply=True, export_animations=False)
        print(s.name, sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons), "triangles")
