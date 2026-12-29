"""python3 tools/sculpt/preview.py out.png name [turn | clip names...]   A contact sheet without starting the game."""
import json, struct, sys, os, math
import numpy as np
from numba import njit
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game")

def far_tex(name): return np.asarray(Image.open(f"{R}/textures/{name}_far.png").convert("RGBA")).astype(np.float32) / 255
def load(name):
    b = open(f"{R}/models/{name}.bin", "rb").read(); b = __import__("gzip").decompress(b) if b[:2] == b"\x1f\x8b" else __import__("brotli").decompress(b); n = struct.unpack("<I", b[:4])[0]; h = json.loads(b[4:4 + n]); d = b[4 + n:]
    m = {k: (np.frombuffer(d, "<f4", v[1] * 10, v[0]).reshape(-1, 10), np.frombuffer(d, "<i4", v[3], v[2]).reshape(-1, 3)) for k, v in h["meshes"].items()}
    a = np.frombuffer(d, "<f4", h["frames"] * len(h["bones"]) * 12, h["anim"]).reshape(h["frames"], len(h["bones"]), 3, 4)
    return h, m, a, np.asarray(Image.open(f"{R}/textures/{name}.png").convert("RGBA")).astype(np.float32) / 255

def skin(v, M):
    if M is None: return v[:, :3], v[:, 3:6]
    c = v[:, 8].astype(int); a, b, w = M[c % 64], M[c // 64], v[:, 9][:, None, None]; Q = a * w + b * (1 - w)
    return np.einsum("nij,nj->ni", Q[:, :, :3], v[:, :3]) + Q[:, :, 3], np.einsum("nij,nj->ni", Q[:, :, :3], v[:, 3:6])

@njit(cache=True)
def draw(img, zb, sx, sy, sz, lit, uv, T, tex):
    H, W = zb.shape; th, tw = tex.shape[:2]
    for i in range(len(T)):
        a, b, c = T[i]
        d = (sx[b] - sx[a]) * (sy[c] - sy[a]) - (sx[c] - sx[a]) * (sy[b] - sy[a])
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(sy[a], sy[b], sy[c]))), min(H, int(max(sy[a], sy[b], sy[c]) + 2))):
            for x in range(max(0, int(min(sx[a], sx[b], sx[c]))), min(W, int(max(sx[a], sx[b], sx[c]) + 2))):
                w1 = ((x - sx[a]) * (sy[c] - sy[a]) - (sx[c] - sx[a]) * (y - sy[a])) / d; w2 = ((sx[b] - sx[a]) * (y - sy[a]) - (x - sx[a]) * (sy[b] - sy[a])) / d
                if w1 < 0 or w2 < 0 or w1 + w2 > 1: continue
                w0 = 1 - w1 - w2; z = sz[a] * w0 + sz[b] * w1 + sz[c] * w2
                if z >= zb[y, x]: continue
                zb[y, x] = z
                u = uv[a, 0] * w0 + uv[b, 0] * w1 + uv[c, 0] * w2; v = uv[a, 1] * w0 + uv[b, 1] * w1 + uv[c, 1] * w2
                p = tex[min(th - 1, max(0, int(v * th))), min(tw - 1, max(0, int(u * tw)))]; l = lit[a] * w0 + lit[b] * w1 + lit[c] * w2
                k = l + (1 - l) * (1 - p[3])
                for q in range(3): img[y, x, q] = p[q] * k

def shot(v, t, tex, M=None, yaw=0, pitch=18, size=260, H=2.0, gray=False, cy=None):
    p, n = skin(v, M); y, x = math.radians(yaw), math.radians(pitch)
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]); Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    p, n = p @ (Rx @ Ry).T, n @ (Rx @ Ry).T; n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
    k = size / (H * 1.35); img = np.full((size, size, 3), .23); zb = np.full((size, size), 1e9)
    L = np.array([-.35, .75, .55]); lit = np.clip(.5 + .62 * np.clip(n @ L, 0, 1), 0, 1.15)
    te = np.ones_like(tex) * np.array([.75, .75, .75, 1]) if gray else tex
    draw(img, zb, size / 2 + p[:, 0] * k, size * .5 - (p[:, 1] - (H / 2 if cy is None else cy)) * k, -p[:, 2], lit, v[:, 6:8].astype(float), t.astype(np.int64), te.astype(float))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

if __name__ == "__main__":
    out, name, *what = sys.argv[1:]; h, m, a, tex = load(name); v, t = m["near"]; H = float(v[:, 1].max()); rows = []
    clips = {c[0]: c for c in h["clips"]}
    for w in what or ["turn"]:
        if w == "turn": rows.append([shot(v, t, tex, None, y, 12, H=H) for y in (0, 45, 90, 180, 225, 315)]); rows.append([shot(v, t, tex, None, y, 30, H=H, gray=True) for y in (0, 45, 90, 180, 225, 315)])
        elif w == "far": rows.append([shot(*m["far"], far_tex(name), None, y, 12, H=H) for y in (0, 45, 90, 180, 225, 315)])
        elif w == "tex": rows.append([np.asarray(Image.fromarray((tex[..., :3] * 255).astype(np.uint8)).resize((1560, 1560)))])
        else: c = clips[w]; rows.append([shot(v, t, tex, a[c[1] + int(c[2] * i / 8)], 0 if w != "die" else 30, 22, 195, H=H * 1.25) for i in range(8)])
    Image.fromarray(np.concatenate([np.concatenate(r, 1) for r in rows])).save(out)
