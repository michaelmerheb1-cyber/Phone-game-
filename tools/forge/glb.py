"""Writes the finished model: .glb with skeleton and moves, pictures beside it."""
import json, struct
import numpy as np
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)          # x right, y back, z up -> x right, y up, z toward the viewer


def quat(R):
    """Rotation matrices to x y z w."""
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(R).as_quat()


def write(path, name, V, N, T, uv, tan, sgn, wi, ww, bones, clips, scale, tex, extras=None, fps=30):
    """bones = [(name, parent index or -1, rest place in model units)]. clips = {name: (frames, R[f,b,3,3], t[f,b,3], loop, extra)} local, model axes."""
    buf = bytearray(); views, accs = [], []
    def acc(a, typ, target=None, mm=False, norm=False):
        a = np.ascontiguousarray(a); 
        while len(buf) % 4: buf.append(0)
        ct = {"float32": 5126, "uint8": 5121, "uint16": 5123, "uint32": 5125, "int16": 5122}[a.dtype.name]; views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, **({"target": target} if target else {})}); buf.extend(a.tobytes())
        d = {"bufferView": len(views) - 1, "componentType": ct, "count": len(a), "type": typ}
        if norm: d["normalized"] = True
        if mm: d["min"] = np.atleast_1d(a.min(0)).astype(float).tolist(); d["max"] = np.atleast_1d(a.max(0)).astype(float).tolist()
        accs.append(d); return len(accs) - 1
    P = (V @ C.T * scale).astype("f4"); Q = (N @ C.T).astype("f4"); G = np.c_[tan @ C.T, sgn].astype("f4"); U = np.c_[uv[:, 0], 1 - uv[:, 1]].astype("f4"); W = ww / ww.sum(1, keepdims=True)
    G[:, 3] *= 1
    prim = {"attributes": {"POSITION": acc(P, "VEC3", 34962, True), "NORMAL": acc(Q, "VEC3", 34962), "TANGENT": acc(G, "VEC4", 34962), "TEXCOORD_0": acc(U, "VEC2", 34962), "JOINTS_0": acc(wi.astype("u1"), "VEC4", 34962), "WEIGHTS_0": acc(W.astype("f4"), "VEC4", 34962)},
            "indices": acc(T.astype("u2" if len(V) < 65536 else "u4").ravel(), "SCALAR", 34963), "material": 0}
    rest = np.array([b[2] for b in bones], float) @ C.T * scale; ib = np.tile(np.eye(4), (len(bones), 1, 1)); ib[:, :3, 3] = -rest; nodes = []
    for i, (n, p, _) in enumerate(bones):
        d = {"name": n, "translation": (rest[i] - (rest[p] if p >= 0 else 0)).tolist()}; ch = [j + 0 for j, b in enumerate(bones) if b[1] == i]
        if ch: d["children"] = ch
        nodes.append(d)
    roots = [i for i, b in enumerate(bones) if b[1] < 0]; skin = {"joints": list(range(len(bones))), "inverseBindMatrices": acc(ib.transpose(0, 2, 1).astype("f4").reshape(-1, 16), "MAT4"), "skeleton": roots[0]}
    nodes.append({"name": name, "mesh": 0, "skin": 0}); nodes.append({"name": name + "_rig", "children": roots + [len(nodes) - 1]}); an = []
    for cn, (F, R, t, loop, ex) in clips.items():
        ti = acc((np.arange(F) / fps).astype("f4"), "SCALAR", None, True); ch, sm = [], []
        for b in range(len(bones)):
            r = quat(C @ R[:, b] @ C.T)
            for f in range(1, F):
                if (r[f] * r[f - 1]).sum() < 0: r[f] = -r[f]
            off = t[:, b] @ C.T * scale + nodes[b]["translation"]
            for path_, val, base in (("rotation", r, [0, 0, 0, 1]), ("translation", off, nodes[b]["translation"])):
                still = np.abs(val - val[0]).max() < 1e-5
                if still and np.abs(val[0] - base).max() < 1e-5: continue
                sm.append({"input": ti if not still else acc(np.zeros(1, "f4"), "SCALAR", None, True), "output": acc((val if not still else val[:1]).astype("f4"), "VEC4" if path_ == "rotation" else "VEC3"), "interpolation": "LINEAR"}); ch.append({"sampler": len(sm) - 1, "target": {"node": b, "path": path_}})
        an.append({"name": cn, "channels": ch, "samplers": sm, "extras": {"loop": bool(loop), **(ex or {})}})
    g = {"asset": {"version": "2.0", "generator": "hordehall forge"}, "scene": 0, "scenes": [{"nodes": [len(nodes) - 1]}], "nodes": nodes, "meshes": [{"name": name, "primitives": [prim]}], "skins": [skin], "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": 0}],
         "materials": [{"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": .6}, "normalTexture": {"index": 1}}], "textures": [{"source": 0}, {"source": 1}], "images": [{"uri": tex[0]}, {"uri": tex[1]}], **({"animations": an} if an else {}), "extras": extras or {}}
    while len(buf) % 4: buf.append(0)
    g["buffers"][0]["byteLength"] = len(buf); j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf))
