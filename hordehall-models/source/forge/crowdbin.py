"""Crowd models: python crowdbin.py cinderling [size] [again]. Same sculpting and painting as the hero, then one file the
game draws by the hundred: near and far mesh, finished poses for every frame, and one picture with the light painted in."""
import sys, os, importlib, json, struct, gzip, pickle, time
import numpy as np
from PIL import Image
import bake as bk, make, meshoptimizer
from rig import Rig
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)


def desnap(names, tup, what=""):
    """A joint that turns over between two pictures while it hardly moves before and after is a flip, not a hit: it is spread over nine pictures."""
    from scipy.spatial.transform import Rotation as Ro, Slerp
    F, Rl, tl, loop, ex = tup; Rl = np.array(Rl, float); n = F - 1 if loop else F; said = []
    if n < 12: return tup
    for k in range(Rl.shape[1]):
        X = Rl[:n, k]; Y = np.roll(X, -1, 0); a = np.degrees(np.arccos(np.clip((np.einsum("fij,fij->f", X, Y) - 1) / 2, -1, 1)))
        if not loop: a = a[:-1]
        m = len(a); f = 0; hot = a > (32 if what == "die" else 62); hot[-1] |= loop and a[-1] > 35 and not names[k].startswith(("arm", "fore", "leg", "shin", "foot", "hoof", "body"))      # quick hits on the beat stay as they are
        while f < m:
            if not hot[f]: f += 1; continue
            e = f
            while e + 1 < m and hot[e + 1]: e += 1
            ix = [q for q in list(range(f - 5, f)) + list(range(e + 1, e + 6)) if loop or 0 <= q < m]; around = np.median(a[np.array(ix) % m]) if ix else 0
            if e - f <= 2 and a[f:e + 1].max() > 3.2 * max(around, 2):
                if not loop and f == 0: Rl[:e + 1, k] = Rl[e + 1, k]
                else:
                    lo, hi = f - 4, e + 5
                    if not loop: lo, hi = max(0, lo), min(n - 1, hi)
                    fr = np.arange(lo, hi + 1); u = (fr - lo) / (hi - lo); u = u * u * (3 - 2 * u); Rl[fr % n, k] = Slerp([0, 1], Ro.from_matrix(Rl[[lo % n, hi % n], k]))(u).as_matrix()
                said.append(f"{what}:{names[k]}@{f} {a[f:e + 1].max():.0f}")
            f = e + 1
    if loop: Rl[-1] = Rl[0]
    if said: print("  smoothed", *said)
    return F, Rl, tl, loop, ex


def poses(rig, clips, scale):
    """clips = {name: (rig.bake result, beats)} -> frames x bones x 3 x 4, and the list of clips"""
    rows, meta, at = [], [], 0; A = rig.at
    for n, (tup, beats) in clips.items():
        F, Rl, tl, loop, ex = desnap(rig.names, tup, n)
        F = F - 1 if loop else F; S = (ex or {}).get("S")
        for f in range(F):
            pose = {b: (Rl[f, k], tl[f, k]) for k, b in enumerate(rig.names)}; G, T, _, _ = rig.solve(pose); M = np.zeros((len(A), 3, 4))
            for k in range(len(A)):
                g = G[k] if S is None else G[k] @ S[f % len(S), k]; M[k, :, :3] = C @ g @ C.T; M[k, :, 3] = C @ (T[k] - g @ A[k]) * scale
            rows.append(M)
        meta.append([n, at, F, bool(loop), beats]); at += F
    return np.array(rows, "<f4"), meta


def off_floor(M, meta, A, names, H, keep=.012):
    """No hand, hem or key under the floor: a joint that takes its part below it is held up by as much, softly before and after."""
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    co = np.round(A[:, 8]).astype(int); b0, b1, w = co % 64, co // 64, A[:, 9]; P = np.c_[A[:, :3], np.ones(len(A))]; said = []
    parts = [(k, np.where(((b0 == k) & (w > .5)) | ((b1 == k) & (w <= .5)))[0]) for k in range(len(names))]
    for c, at, F, loop, _ in meta:
        if c in ("rise", "enter") or F < 6: continue
        for turn in range(3):
            up = np.zeros((F, len(names)), "f4")
            for k, ix in parts:
                if len(ix): ix = ix[::max(1, len(ix) // 400)]; y = (np.einsum("fnj,nj->fn", M[at:at + F][:, b0[ix], 1], P[ix]) * w[ix] + np.einsum("fnj,nj->fn", M[at:at + F][:, b1[ix], 1], P[ix]) * (1 - w[ix])); up[:, k] = np.maximum(0, -y.min(1) - keep * H)
            if up.max() < .004 * H: break
            if turn == 0 and up.max() > .03 * H: k = int(up.max(0).argmax()); said.append(f"{c}:{names[k]} {up.max() / H * 100:.0f}%")
            md = "wrap" if loop else "nearest"; M[at:at + F, :, 1, 3] += gaussian_filter1d(maximum_filter1d(up, 5, axis=0, mode=md), 1.4, axis=0, mode=md)
    if said: print("  held above the floor", *said)
    return M


def far_mesh(V, N, uv, T, tris, W):
    """Fewer triangles on the same picture."""
    P = np.ascontiguousarray(V.astype("f4")); t = np.ascontiguousarray(T.astype("u4").ravel()); o = np.zeros_like(t); at = np.ascontiguousarray(np.c_[N * 1.0, uv * 1.5].astype("f4"))
    try: n = meshoptimizer.simplify_with_attributes(o, t, P, at, np.ones(5, "f4") * .25, target_index_count=tris * 3, target_error=1.0)
    except Exception: n = meshoptimizer.simplify(o, t, P, target_index_count=tris * 3, target_error=1.0)
    # never the sloppy kind: it swaps texture places between patches and the far monsters came out speckled
    t = o[:n]; u, inv = np.unique(t, return_inverse=True); return u, inv.reshape(-1, 3)


def write(path, name, m, rig, clips, far, extra):
    s = m["scale"]; wi, ww = m["wi"]; b0, b1 = wi[:, 0], wi[:, 1]; w0, w1 = ww[:, 0], ww[:, 1]; sh = w0 / (w0 + w1); b1 = np.where(sh > .995, b0, b1); sh = np.where(sh > .995, 1, sh)
    A = np.c_[m["V"] @ C.T * s, m["N"] @ C.T, m["uv"][:, 0], 1 - m["uv"][:, 1], b0 + 64 * b1, sh].astype("<f4"); T = m["T"]
    if "far" in m: g = m["far"]; q = g["src"]; Af = np.c_[g["V"] @ C.T * s, g["N"] @ C.T, g["uv"][:, 0], 1 - g["uv"][:, 1], (b0 + 64 * b1)[q], sh[q]].astype("<f4"); tf = g["T"]
    else: u, tf = far_mesh(m["V"], m["N"], m["uv"], T, far, None); Af = A[u]
    M, meta = poses(rig, clips, s); top = float((m["V"][:, 2] * s).max()); M = off_floor(np.array(M), meta, A, rig.names, top)
    head = {"name": name, "bones": rig.names, "pivots": (rig.at @ C.T * s).tolist(), "clips": meta, "frames": len(M), "meshes": {}, "height": top, "deep": 0.0, "forge": 1, **extra}; blob = b""
    for k, v, t in (("near", A, T), ("far", Af, tf)):
        t = t[:, ::-1].astype("<i4"); head["meshes"][k] = [len(blob), len(v), len(blob) + v.nbytes, len(t) * 3]; blob += v.tobytes() + np.ascontiguousarray(t).tobytes()
    head["anim"] = len(blob); blob += M.tobytes(); h = json.dumps(head).encode(); h += b" " * (-(len(h) + 4) % 4)
    import slim; open(path, "wb").write(slim.pack(gzip.compress(struct.pack("<I", len(h)) + h + blob, 1, mtime=0))); return len(T), len(tf), len(M), len(rig.names)


def main(name, size=1024, again=False, moves_only=False):
    t0 = time.time(); mod = importlib.import_module(name); cf = f"{make.CACHE}/{name}_{size}.pkl"; mf = f"{make.CACHE}/{name}_mesh.pkl"
    if not moves_only:
        if again and os.path.exists(cf): M, G = pickle.load(open(cf, "rb"))
        else:
            M, G = bk.bake(mod.parts, size, ao_size=512); bk.tangents(M); pickle.dump((M, G), open(cf, "wb")); print("baked", round(time.time() - t0), "s, missed", {p.name: round(float(p.miss), 3) for p in mod.parts if getattr(p, "miss", 0) > .02}, "used", round(len(G["part"]) / size ** 2, 2))
        Co, N, g, e, me = make.painted(mod.parts, M, G, mod.PAINT); a = bk.picture(G, np.c_[np.clip(Co, 0, 255), 255 - np.clip(e, 0, 1) * 255]); im = Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)); im.save(f"{make.OUT}/{name}_big.png")
        pics(name, im, getattr(mod, "TEX", 512))
        if getattr(mod, "GLOSS", 0):      # which way every spot faces in the rest pose, and how it shines
            b = bk.picture(G, np.c_[(N @ C.T) * .5 + .5, np.clip(g * (1 - e), 0, 1)]); q = Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)); k = mod.GLOSS; Image.merge('RGBA', [x.resize((k, k), Image.BOX) for x in q.split()]).save(f"{make.OUT}/{name}_gloss.png")
        pickle.dump(dict(V=M["V"], N=M["N"], T=M["T"], uv=M["uv"], pid=M["pid"], tan=M["tan"], sgn=M["sgn"], bones=mod.BONES, wi=make.weights(mod.parts, mod.BONES, M["V"], M["pid"]), scale=mod.SCALE), open(mf, "wb"))
    m = pickle.load(open(mf, "rb"))
    if not getattr(mod, "GLOSS", 0):
        import farmesh; m["far"], fa = farmesh.build(mod.farfix(dict(m)) if hasattr(mod, "farfix") else m, Image.open(f"{make.OUT}/{name}_big.png"), min(mod.FAR, 850)); fa.save(f"{make.OUT}/{name}_far.png")
    mv = importlib.import_module(name + "_moves"); rig = Rig(mod.BONES); rig.dense = 2.5; rig.dense_loop = getattr(mod, 'DENSE', 1); clips, extra = mv.clips(rig)
    r = write(f"{make.OUT}/{name}.bin", name, m, rig, clips, mod.FAR, extra); import restride; restride.main([name]) if hasattr(restride, "main") else 0; print(name, "tris near %d far %d, frames %d, bones %d" % r, round(time.time() - t0), "s")


def pics(name, im, s):
    def small(k):      # shrink color and glow apart, so glow does not darken paint
        a = np.asarray(im).astype(float); return Image.merge("RGBA", (*im.convert("RGB").resize((k, k), Image.LANCZOS).split(), im.getchannel("A").resize((k, k), Image.BOX)))
    small(s).save(f"{make.OUT}/{name}.png"); small(s // 2).save(f"{make.OUT}/{name}_far.png")


if __name__ == "__main__":
    a = sys.argv[1:]; main(a[0], next((int(x) for x in a[1:] if x.isdigit()), 1024), "again" in a, "moves" in a)
