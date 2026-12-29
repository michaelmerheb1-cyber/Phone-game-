"""python make.py bellkeeper [size] [again]   parts -> baked maps -> paint -> glb + pictures in out/"""
import sys, os, importlib, math, time, pickle, json
import numpy as np
from PIL import Image
import bake as bk, mats, paint, glb
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get("FORGE_OUT", HERE + "/out"); CACHE = HERE + "/cache"; os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)


def weights(parts, bones, V, pid):
    idx = {b[0]: i for i, b in enumerate(bones)}; W = np.zeros((len(V), len(bones)))
    for i, p in enumerate(parts):
        q = pid == i
        if isinstance(p.bone, str): W[q, idx[p.bone]] = 1; continue
        for n, w in p.bone(V[q]): W[q, idx[n]] += np.clip(w, 0, 1)
    o = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < .01] = 0; return np.where(w > 0, o, 0), w / w.sum(1, keepdims=True)


def painted(parts, M, G, own={}):
    n = len(G["part"]); C = np.zeros((n, 3)); g = np.zeros(n); e = np.zeros(n); me = np.zeros(n); N = G["nor"].copy()
    for i, p in enumerate(parts):
        q = np.where(G["part"] == i)[0]
        if not len(q): continue
        t = mats.Tx(G, q, 100 + 37 * i); f = p.kw.get("paint") or own.get(p.name) or mats.MATS.get(p.mat); c, h, gl, em, mt = f(t)
        if h is not None: N[q], _ = paint.bump(N[q], t.p, h, .9, p.kw.get("bump", .55))
        C[q], g[q], e[q], me[q] = c, gl, em, mt
    return C, N, g, e, me


def save_tex(name, G, M, C, N, g, e, me):
    a = bk.picture(G, np.c_[np.clip(C, 0, 255), 255 - np.clip(e, 0, 1) * 250]); Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.png")
    n = bk.normal_map(M, G, N); b = bk.picture(G, np.c_[n[:, :2] * .5 + .5, np.clip(g, 0, 1)]); Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_n.png")


def main(name, size=2048, again=False, clips=None):
    t0 = time.time(); cf = f"{CACHE}/{name}_{size}.pkl"; mod = importlib.import_module(name)
    if again and os.path.exists(cf): M, G = pickle.load(open(cf, "rb"))
    else:
        M, G = bk.bake(mod.parts, size); bk.tangents(M); pickle.dump((M, G), open(cf, "wb")); print("baked", round(time.time() - t0), "s, missed", {p.name: round(float(p.miss), 3) for p in mod.parts if getattr(p, "miss", 0) > .02}, "texture used", round(len(G["part"]) / size ** 2, 2))
    C, N, g, e, me = painted(mod.parts, M, G, getattr(mod, "PAINT", {})); save_tex(name, G, M, C, N, g, e, me); print("painted", round(time.time() - t0))
    pickle.dump(dict(V=M["V"], N=M["N"], T=M["T"], uv=M["uv"], pid=M["pid"], tan=M["tan"], sgn=M["sgn"], bones=mod.BONES, wi=weights(mod.parts, mod.BONES, M["V"], M["pid"]), scale=mod.SCALE), open(f"{CACHE}/{name}_mesh.pkl", "wb"))
    pack(name, getattr(mod, "CLIPS", lambda: {})()); print(name, len(M["T"]), "tris", len(M["V"]), "corners", round(time.time() - t0), "s")


def pack(name, clips, out=None, extras=None):
    if clips and "run" in clips and any(b[0] == "sk_l" for b in pickle.load(open(f"{CACHE}/{name}_mesh.pkl", "rb"))["bones"]): import skirtfix; clips = skirtfix.fix(name, clips)
    m = pickle.load(open(f"{CACHE}/{name}_mesh.pkl", "rb")); wi, ww = m["wi"]
    glb.write(out or f"{OUT}/{name}.glb", name, m["V"], m["N"], m["T"], m["uv"], m["tan"], m["sgn"], wi, ww, m["bones"], clips, m["scale"], (name + ".png", name + "_n.png"), extras, fps=60 if clips else 30)


if __name__ == "__main__":
    a = sys.argv[1:]; main(a[0], int(a[1]) if len(a) > 1 and a[1].isdigit() else 2048, "again" in a)
