"""The Glazier, the fifth keeper: slim and quick, a maker of windows in a pale linen coat, a rack of leaded glass on their back.
No sheet of their own; they wear the Bellkeeper's bones, so every move fits. x = their left, y = back, z = up, 288 to a meter."""
import math, os, pickle
import numpy as np
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
import paint as pt, mats
HERE = os.path.dirname(os.path.abspath(__file__))
BONES = pickle.load(open(HERE + "/cache/bellkeeper_mesh.pkl", "rb"))["bones"]; AT = {n: np.array(a, float) for n, _, a in BONES}
SCALE = 2.0 / 576; parts = []; A = np.array
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
def two(name, pair_, mat, bone, skip="", **k):
    sw = lambda b: (b[:-2] + "_r" if b.endswith("_l") else b) if isinstance(b, str) else (lambda V: [(sw(n), w) for n, w in b(V * [-1, 1, 1])])
    r = mirrored(pair_)
    if skip != "l": add(name + "_l", pair_, mat, bone, **k)
    if skip != "r": add(name + "_r", r, mat, sw(bone), **k)
def blend(a, b, at, d, soft): at, d = A(at, float), unit(d); return lambda V: (lambda w: [(a, 1 - w), (b, w)])(smooth(-soft, soft, (V - at) @ d))
g3 = lambda P_, c, r: np.exp(-(((P_ - A(c, float)) / A(r, float)) ** 2).sum(1))
def nick(seed, amt=1.6, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .4 * (pt.noise(V, 44, seed + 1, 1) - .5)
def sup(c, s, e=2.3): return (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e)
TR = [1, 1, 2.6, 2.6, 2.6, 2.6]
def band(w, t0=-3, t1=5): return [(-w, t0), (w, t0), (w, t1 - 2), (w - 2.5, t1), (-w + 2.5, t1), (-w, t1 - 2)]
def frame_link(w, hh, bar, R_, at): p = outline([(-w, -hh), (w, -hh), (w, hh), (-w, hh)], min(w, hh) * .5, True, False, arc=2); p = np.c_[p, 0 * p[:, 0]]; return moved(sweep(p, [(-bar, -bar * .8), (bar, -bar * .8), (bar, bar * .8), (-bar, bar * .8)], bar * .38, up=(0, 0, 1), closed=True, smooth_=False, arc=1), R_, at)

# ------------------------------------------------------------------ head: beret, goggles pushed up, a kerchief over the nose against the dust
HC = A([0, -2, 504.])
c = Clay(9); c.ball(HC, (39, 43, 46)); c.ball(HC + [0, -12, -22], (30, 33, 29)); c.ball(HC + [0, -44, -8], (8, 11, 10), k=7); c.line([HC + [0, -41, 8], HC + [0, -46, -6]], [6, 7.5], k=8)
for s in (1, -1): c.ball(HC + [s * 39, 0, -6], (7, 10, 13), k=5); c.ball(HC + [s * 21, -33, -13], (11, 8, 9), k=9); c.ball(HC + [s * 16, -42, 5], (10, 6, 7.5), k=4, cut=True)
c.line([(0, 6, 440), (0, 4, 484)], [27, 27], k=10); add("face", clay(c, 520, 2.1), "skin", "head", res=.8)
add("eyes", group([turned([(8.2, -5), (7.6, 0), (4.6, 3.2), (0, 4.4)], [0, 3, 3, 0], HC + [s * 15.5, -37.5, 4.5], unit((s * .28, -1, .02)), seg=10, squash=(1.0, 1.15)) for s in (1, -1)]), "eye", "head", res=1.0)
c = Clay(4)
for s in (1, -1): c.line([HC + [s * 7, -45, 14], HC + [s * 17, -43.5, 18], HC + [s * 28, -34, 13]], [2.6, 3.6, 1.8], k=3)
add("brows", clay(c, 90, 1.4), "hair", "head", res=.7)
# hair: a short copper bob, longer behind the ears, blown about by the running
c = Clay(8)
for i, x in enumerate((-37, -25, -12, 1, 14, 27, 38)): c.line([HC + [x * .85, 28 - abs(x) * .5, 14], HC + [x * 1.10, 42 - abs(x) * .55, -12], HC + [x * 1.25 + (4 if i % 2 else -3), 47 - abs(x) * .45, -34 - 7 * (i % 2)], HC + [x * 1.42 + (6 if i % 2 else -5), 56 - abs(x) * .5, -45 - 9 * (i % 2)]], [14, 14, 9.5, 3], k=6)
for s in (1, -1): c.line([HC + [s * 34, -6, 16], HC + [s * 42, -8, -6], HC + [s * 43, -13, -24], HC + [s * 47, -16, -34]], [10, 10, 7, 2.5], k=6); c.line([HC + [s * 37, 10, 14], HC + [s * 45, 12, -12], HC + [s * 50, 15, -36]], [11, 11, 3.5], k=6)
c.line([HC + [30, -32, 26], HC + [12, -45, 24], HC + [-6, -47, 17]], [9, 8, 2.5], k=6)
hr = clay(c, 760, 2.0); hr[0].push(lambda V, N: 1.0 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 26 + .06 * V[:, 2] + 2 * pt.noise(V, 24, 5, 1))); add("hair", hr, "hair", "head", res=.95)
# kerchief: a fold over nose and mouth, a point on the breast, a knot behind
def mask(u, v):
    t = math.radians(-172) + (math.radians(-8) - math.radians(-172)) * u; m = np.clip(-np.sin(t), 0, 1); z = HC[2] - 7 + 3.5 * m - v * (46 + 34 * m ** 2.2); k = 1 + .10 * np.sin(v * math.pi) - .10 * smooth(.45, .8, v) + .30 * smooth(.75, 1, v); no = 11 * np.exp(-((t + math.pi / 2) / .20) ** 2) * (1 - smooth(0, .42, v)); return np.stack([(42 * k) * np.cos(t), -4 + (42 * k + no) * np.sin(t) - 5 * v, z], -1)
mk = shell(mask, 17, 7, 4, (240, 110)); mk[0].push(lambda V, N: 1.3 * np.sin(V[:, 2] * .55 + 1.8 * np.cos(np.arctan2(V[:, 1], V[:, 0]) * 2)) * smooth(HC[2] - 8, HC[2] - 26, V[:, 2]) + .7 * (pt.noise(V, 16, 41, 2) - .5)); add("mask", mk, "scarf", "head", res=1.0, sheet=70)
c = Clay(6); q = [(47 * math.cos(t), 4 + 45 * math.sin(t), 458 + 5 * math.sin(t * 2) + 8 * math.sin(t)) for t in np.linspace(0, math.tau, 15)]; c.line(q, [11] * 15, k=5); q = [(43 * math.cos(t), 4 + 41 * math.sin(t), 470 + 3 * math.sin(t * 3) + 6 * math.sin(t)) for t in np.linspace(0, math.tau, 15)]; c.line(q, [9] * 15, k=5)
c.line([(0, 52, 464), (-14, 64, 448), (-24, 72, 424)], [9, 9, 4], k=5); c.line([(0, 52, 464), (12, 66, 452), (16, 76, 436)], [9, 9, 4], k=5); c.ball((0, 52, 464), (10, 8, 9))
sc = clay(c, 560, 2.2); sc[0].push(lambda V, N: 1.2 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 8 + V[:, 2] * .25)); add("scarf", sc, "scarf", "chest", res=.85)
# the beret: a big soft disc pulled to their left, a band, a stalk
BR = rot("y", 13) @ rot("x", -9); BO = A([3, 4, 531.])
be = turned([(41, -7), (47, -5), (58, 1), (73, 9), (79, 18), (74, 27), (56, 34), (30, 37), (0, 37.5)], [0, 4, 10, 10, 9, 10, 14, 10, 0], (0, 0, 0), (0, 0, 1), seg=26, squash=(.98, 1.03), arc=2)
def soft(V): a = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]) / 76; return r, a
for m in be: r, a = soft(m.V); m.V[:, 2] += (-9 * np.cos(a - .5) * r ** 2 + 2.5 * np.sin(a * 3 + .8) * r ** 2 + 3 * np.sin(a * 2) * r) * smooth(-6, 14, m.V[:, 2]); m.V[:, 0] += 10 * smooth(-4, 20, m.V[:, 2]); m.V[:, 1] += 5 * smooth(-4, 20, m.V[:, 2])
be[0].push(lambda V, N: (lambda ra: 1.8 * np.sin(ra[1] * 11 + 2 * np.sin(ra[1] * 2)) * smooth(.95, .62, ra[0]) * smooth(10, -2, V[:, 2]) - 2.2 * np.exp(-((V[:, 2] - 19 + 8 * np.cos(ra[1] - .5) * ra[0] ** 2) / 1.8) ** 2) * (ra[0] > .8) + 1.1 * (pt.noise(V, 26, 9, 2) - .5) - 1.4 * np.exp(-(((ra[1] / math.tau * 6) % 1 - .5) * ra[0] * 60 / 1.6) ** 2) * (V[:, 2] > 20))(soft(V))); add("beret", moved(be, BR, BO), "beret", "head", res=1.25)
bb = turned([(36, -12), (43, -13), (45, -10), (45, -3), (43, 0), (36, 0)], [1, 2, 2, 2, 2, 1], (0, 0, 0), (0, 0, 1), seg=22, squash=(.98, 1.05), ring=True, arc=1); add("berband", moved(bb, BR, BO), "strap", "head", res=.9)
add("stalk", moved(limb([(8, 5, 34), (9, 6, 41), (14, 9, 45)], [4.5, 3.6, 3], lo=3, seg=6), BR, BO), "beret", "head", res=.7)
# goggles pushed up on the brow, their strap round the beret
GN = [unit((s * .30, -1, .42)) for s in (1, -1)]; GC = [HC + [s * 18 + 1, -43, 33] for s in (1, -1)]
add("gog", group([turned([(11.5, -9), (17.5, -9), (18.5, 1), (17.5, 8), (14, 10), (11.5, 8)], [1, 1, 2, 2, 1.5, 1], GC[i], GN[i], seg=16, ring=True, arc=1) for i in (0, 1)] + [block((12, 7, 7), 2, HC + [1, -51, 32])]), "trim", "head", res=1)
add("goglens", group([turned([(13, 1), (12, 5), (7, 8), (0, 9.5)], [0, 2, 3, 0], GC[i], GN[i], seg=12) for i in (0, 1)]), "glass", "head", res=.8, noao=True)
loupe = turned([(9, -5), (13, -5), (14, 0), (12, 5), (9, 5)], [1, 1, 2, 1.5, 1], GC[0] + [23, -4, 9], unit((.55, -1, .5)), seg=12, ring=True, arc=0); add("loupe", group([loupe, limb([GC[0] + [14, -3, 8], GC[0] + [22, 2, 12]], [3, 3], lo=2, seg=5)]), "trim", "head", res=.8); add("loupe_g", turned([(0, -1), (9.5, -1), (8, 3), (0, 4)], [0, 0, 2, 0], GC[0] + [23, -4, 9], unit((.55, -1, .5)), seg=10, arc=0), "bluelens", "head", res=.8, noao=True)
# ------------------------------------------------------------------ coat: linen, narrow, belted high
def skew(V, N):
    a = np.arctan2(V[:, 1], V[:, 0]); z = V[:, 2]; bk = V[:, 1] > 0; yoke = np.exp(-((z - (392 - 9 * np.cos((V[:, 0]) / 40))) / 1.7) ** 2) * bk * 1.8; ps = np.exp(-((np.abs(V[:, 0]) - (30 + .10 * (z - 230))) / 1.5) ** 2) * bk * (z < 392) * 1.5
    gath = 1.7 * np.sin(a * 21) * smooth(268, 236, z) + 1.3 * np.sin(a * 8 + .05 * z) * smooth(400, 300, z) * smooth(225, 260, z); return gath + 1.2 * (pt.noise(V, 44, 21, 1) - .5) - yoke - ps
CB = lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(212, 282, V[:, 2]))
body = bodyform([(212, -72, 72, -62, 62), (240, -66, 66, -57, 58), (290, -69, 69, -60, 62), (350, -80, 80, -66, 72), (400, -86, 86, -61, 74), (434, -78, 78, -50, 66), (456, -56, 56, -40, 52), (470, -36, 36, -30, 40)], lo_rows=9, seg=20, n=2.3); body[0].push(skew); add("coat", body, "coat", CB, res=1.0)
def collar(u, v):
    t = math.radians(-58) + (math.radians(238) - math.radians(-58)) * u; r = 41 + 17 * v ** .8; z = 463 + 15 * np.sin(v * math.pi * .62) - 20 * smooth(.45, 1, v) + 4 * np.sin(t); return np.stack([r * np.cos(t) * 1.08, 5 + r * np.sin(t) * 1.02, z], -1)
add("collar", shell(collar, 20, 5, 5, (240, 60)), "coat", "chest", res=.95, sheet=60)
# skirt: to the knee behind, split at the back, open in front under the apron
wx = PchipInterpolator([70, 120, 170, 210, 236], [121, 121, 116, 97, 70]); wf = PchipInterpolator([70, 120, 170, 214, 236], [100, 98, 90, 72, 60]); wb = PchipInterpolator([70, 120, 170, 214, 236], [102, 100, 91, 72, 61])
def hemz(a): return 134 - 3 * np.sin(a * 9) - 16 * smooth(.5, .85, a) + 12 * smooth(.92, 1, a) + 14 * smooth(.14, 0, a) + 1.0 * np.sin(a * 29) + 8 * np.maximum(0, 1 - np.abs(a - .68) / .018)
def tailat(V):
    zz = np.clip(V[:, 2], 70, 236); y = V[:, 1]; th = np.arctan2(y / np.where(y < 0, wf(zz), wb(zz)), np.abs(V[:, 0]) / wx(zz)); a = np.clip(th / math.pi + .5, 0, 1); return a, V[:, 2] - hemz(a), np.clip((232 - V[:, 2]) / 130, 0, 1)
def tail(sg):
    def fn(u, v):
        a = .05 + (1 - .05 - .003) * u; z = 238 + (hemz(a) - 238) * v; th = -math.pi / 2 + a * math.pi - .05 * v ** 1.5 * smooth(.80, 1, a); c, s = np.cos(th), np.sin(th); k = sup(c, s, 2.35); zz = np.clip(z, 70, 236)
        f = v ** 1.15 * (5.2 * np.sin(a * math.tau * 4.1 + .6) + 2.4 * np.sin(a * math.tau * 8.3)) + 8 * v ** 2 * smooth(.6, .95, a); return np.stack([sg * (wx(zz) + f) * c * k, (np.where(s < 0, wf(zz), wb(zz)) + f) * s * k, z], -1)
    return fn
def tailbone(V):
    a = np.arctan2(V[:, 0], -V[:, 1]); t = smooth(231, 180, V[:, 2]); w = A([np.maximum(0, np.cos(a - c)) ** 3 for c in np.radians([28, 90, 150, -150, -90, -28])]); w /= w.sum(0); return [("hips", 1 - t)] + [(n, t * w[i]) for i, n in enumerate(("sk_fl", "sk_l", "sk_bl", "sk_br", "sk_r", "sk_fr"))]
def tailsculpt(V, N):
    a, h, v = tailat(V); out = (V[:, 0] * N[:, 0] + V[:, 1] * N[:, 1]) > 0; e = np.minimum(h, np.minimum(a - .05, 1 - a) * 360); o = -1.4 * np.exp(-((e - 11) / 1.4) ** 2) + 1.2 * smooth(11, 8.5, e) + 1.6 * np.sin(a * 62) * smooth(.34, .02, v)
    for c_ in (.24, .40, .55, .70, .86): o -= 2.2 * np.exp(-((a - c_ - .01 * np.sin(v * 5)) / (.010 + .012 * v)) ** 2) * smooth(.15, .8, v)
    return o * out + .8 * (pt.noise(V, 34, 24, 1) - .5)
for s, n in ((1, "l"), (-1, "r")): f = shell(tail(s), 28, 10, 5, hi_n=(420, 160)); f[0].push(tailsculpt); add("tail_" + n, f, "coat", tailbone, res=1.0, sheet=50)
add("lining", bodyform([(162, -102, 102, -78, 76), (184, -100, 100, -76, 74), (224, -74, 74, -60, 58)], lo_rows=3, seg=16, n=2.4, caps=(True, False)), "lining", tailbone, res=.3)
# belt, apron, crossed strings, bow
def onbelt(a, z, e=0): th = a - math.pi / 2; c, s = math.cos(th), math.sin(th); k = sup(c, s, 2.35); return A([(float(wx(z)) + e) * c * k, (float(wf(z) if s < 0 else wb(z)) + e) * s * k, z]), unit((c, s, 0))
def apron(u, v):
    w = .94 - .10 * v; a = (u - .5) * 2 * w; z = 246 - 142 * v + 6 * np.cos(a * 3) * v; th = a - math.pi / 2; c, s = np.cos(th), np.sin(th); k = sup(c, s, 2.35); zz = np.clip(z, 70, 236); e = 6.5 + 3.5 * v * np.sin(a * 7 + .4) + 5 * v; return np.stack([(wx(zz) + e) * c * k, (wf(zz) + e) * s * k, z], -1)
def aprsc(V, N): a = np.arctan2(V[:, 0], -V[:, 1]); w = .9; return -1.5 * np.exp(-((np.abs(a) - .52 - .0006 * (V[:, 2] - 90)) / .012) ** 2) * (V[:, 2] < 190) - 1.5 * np.exp(-((V[:, 2] - 190) / 1.5) ** 2) * (np.abs(a) < .55) + 1.3 * (pt.noise(V, 24, 27, 2) - .5)
ap = shell(apron, 15, 8, 5, (300, 200)); ap[0].push(aprsc); add("apron", ap, "apron", tailbone, res=.95, sheet=60)
def bfront(x, z): zs = [236, 290, 350, 400, 434]; y0 = np.interp(z, zs, [59, 61, 67, 62, 51]); hw = np.interp(z, zs, [68, 70, 81, 87, 79]); return -y0 * np.clip(1 - np.abs(x / hw) ** 2.3, .02, 1) ** (1 / 2.3)
def bib(u, v): z = 240 + 158 * v; w = 56 - 22 * v; x = (u - .5) * 2 * w; return np.stack([x, bfront(x, z) - 5.5, z], -1)
bi = shell(bib, 8, 7, 5, (150, 190)); bi[0].push(lambda V, N: 1.0 * (pt.noise(V, 24, 29, 2) - .5) - 1.4 * np.exp(-((V[:, 2] - 334) / 1.5) ** 2) * (np.abs(V[:, 0]) < 30) - 1.4 * np.exp(-((np.abs(V[:, 0]) - 30) / 1.4) ** 2) * (V[:, 2] < 334) * (V[:, 2] > 286)); add("bib", bi, "apron", CB, res=.95, sheet=60)
ba = np.linspace(-math.pi, math.pi, 26, endpoint=False); bz = lambda a: 238 - 4 * math.cos(a)
def beltp(a, e=0): th = a - math.pi / 2; c, s = math.cos(th), math.sin(th); k = sup(c, s, 2.35); return A([(69 + e) * c * k, (62 + e) * s * k, bz(a)])
bt = sweep([beltp(a, 5) for a in ba], band(11, -3, 5), TR, up=lambda p: unit(p * [1, 1, 0]), closed=True, lo=24, arc=1); bt[0].push(nick(31, 1.2, 14)); add("belt", bt, "strap", "hips", res=.95)
add("buckle", frame_link(19, 15, 5, frame((0, -1, 0), (0, 0, 1)), beltp(0, 13)), "trim", "hips")
def backy(x, z): zs = [236, 290, 350, 400, 434, 456]; y0 = np.interp(z, zs, [59, 62, 72, 74, 66, 52]); hw = np.interp(z, zs, [67, 70, 81, 87, 79, 57]); return y0 * np.clip(1 - np.abs(x / hw) ** 2.3, .02, 1) ** (1 / 2.3)
for s, n in ((1, "a"), (-1, "b")):      # from the bib over the shoulder, crossed between the shoulder blades and down to the belt
    P_ = [A([s * 34, bfront(34, 392) - 8, 394]), A([s * 42, bfront(42, 430) - 7, 432]), A([s * 46, -22, 455]), A([s * 46, 14, 463]), A([s * 42, backy(42, 446) + 6, 446])] + [A([x * s, backy(x, z) + 7 + (3 if s < 0 and abs(x) < 14 else 0), z]) for x, z in ((32, 400), (24, 350), (8, 300), (-10, 266), (-26, 240))]
    ss = sweep(P_, band(8, -3, 4), TR, up=lambda p: unit((p - [0, 4, 330]) * [.5, 1, .55 * 0 + .5]), lo=15, arc=1); ss[0].push(nick(35, 1.0, 12)); add("string_" + n, ss, "strap", "chest", res=.95)
add("string_bk", group([frame_link(11, 9, 3.4, frame(unit((0, -1, .12)), (0, 0, 1)), (s * 36, bfront(36, 398) - 13, 402)) for s in (1, -1)]), "trim", "chest", res=.8)
bw = A([0, 74, 240.]); BL_ = [turned([(6, -4), (12, -4), (12, 4), (6, 4)], [1, 2, 2, 1], bw, (0, 1, .1), seg=8, arc=0)]
for s in (1, -1):
    BL_.append(sweep([bw, bw + [s * 20, 5, 11], bw + [s * 38, 4, 10], bw + [s * 41, 3, -2], bw + [s * 26, 7, -8], bw + [0, 3, -2]], [(-7, -1.8), (7, -1.8), (7, 1.8), (-7, 1.8)], 0, up=lambda p: np.tile([0, .35, 1.], (len(p), 1)) if 0 else (0, 1, .0), lo=9, arc=0))
add("bow", group(BL_ + [block((16, 9, 16), 4, bw + [0, 4, 0])]), "strap", "hips", res=.9)
for s, n, b_ in ((1, "l", "sk_bl"), (-1, "r", "sk_br")): add("bowend_" + n, sweep([bw + [s * 3, 6, -4], bw + [s * 10, 18, -24], bw + [s * 15, 30, -54], bw + [s * 24, 37, -84]], [(-6.5, -1.8), (6.5, -1.8), (6.5, 1.8), (-6.5, 1.8)], 0, up=(0, 1, .3), lo=6, arc=0), "strap", b_, res=.9)
# glass-cutting tools, a coil of lead strip, a pouch of shards
def tool(a, z, L, kind):
    p, n = onbelt(a, z, 15); d = unit(A([0, 0, -1.]) + .46 * n); fr_ = frame(d, n)
    if kind == "pliers": return group([limb([p + fr_[:, 0] * s * 3 + d * 0, p + fr_[:, 0] * s * 8 - d * -14, p + fr_[:, 0] * s * 7 + d * 30, p + fr_[:, 0] * s * 2 + d * 40], [3.4, 3.8, 3.4, 4], lo=5, seg=6) for s in (1, -1)] + [turned([(0, -5), (6, -5), (6, 5), (0, 5)], [0, 1, 1, 0], p + d * 40, n, seg=9, arc=0)]), sweep([p + d * 38, p + d * 50, p + d * L], [(-8, -4), (8, -4), (8, 4), (-8, 4)], 1, up=n, lo=3, arc=0)
    if kind == "cutter": return limb([p, p + d * 16, p + d * 32, p + d * 40], [4.5, 6.5, 5, 3.5], lo=5, seg=7), group([sweep([p + d * 38, p + d * L], [(-4, -3), (4, -3), (4, 3), (-4, 3)], 0, up=n, lo=2, arc=0), turned([(0, -2.5), (8, -2.5), (9, 0), (8, 2.5), (0, 2.5)], [0, .5, .5, .5, 0], p + d * L, n, seg=12, arc=0)])
    return limb([p + d * -6, p + d * 20, p + d * L], [4.4, 5, 4.4], lo=4, seg=7), sweep([p + d * (L - 3) - fr_[:, 0] * 14, p + d * (L - 3) + fr_[:, 0] * 14], [(-6, -5), (6, -5), (6, 5), (-6, 5)], 1.5, up=n, lo=2, arc=0)
tl = [tool(math.radians(122), 216, 62, "pliers"), tool(math.radians(143), 216, 56, "cutter"), tool(math.radians(-140), 216, 58, "hammer")]
add("tool_h", group([t[0] for t in tl]), "wood", "hips", res=.9); add("tool_b", group([t[1] for t in tl]), "steel", "hips", res=.9)
def pouch(a, z, w, h, d):
    p, n = onbelt(a, z, 1 + d / 2); R_ = frame(n, (0, 0, 1)); q = block((w, h, d), 6, p, R_); q[0].push(lambda V, N: 1.4 * (pt.noise(V, 22, 33) - .5)); f = block((w + 5, h * .42, 7), 3, p + R_[:, 1] * h * .29 + n * d * .46, R_); return q, f, rivet(p + R_[:, 1] * h * .13 + n * (d * .46 + 3), n, 4.6, 4, seg=8), p, R_
po = pouch(math.radians(-104), 200, 38, 44, 24); add("pouch", po[0], "strap", "hips", res=.9); add("flap", po[1], "apron", "hips", res=.9); add("stud", po[2], "trim", "hips", res=.7)
CLP, CLN = onbelt(math.radians(88), 186, 13)
add("leadcoil", group([turned([(24 + 2 * (i % 2), -w), (30 + 2 * (i % 2), -w), (30 + 2 * (i % 2), w), (24 + 2 * (i % 2), w)], [2, 2, 2, 2], CLP + CLN * o + [0, i * 1.5, -i], unit(CLN + [0, .06 * i, .05 * i]), seg=20, ring=True, arc=0) for i, (o, w) in enumerate(((-6, 3), (0, 3), (6, 3)))]), "lead", "sk_l", res=.85)
add("coilloop", sweep([CLP + [-10, 0, 44], CLP + CLN * 10 + [0, 0, 38], CLP + CLN * 14 + [0, 0, 24], CLP - CLN * 10 + [0, 0, 18]], [(-5, -1.8), (5, -1.8), (5, 1.8), (-5, 1.8)], 0, up=lambda p: unit(p - (CLP + [0, 0, 30]) + 1e-3), lo=5, arc=0), "strap", "sk_l", res=.7)

# ------------------------------------------------------------------ shoulders and arms
def pad(u, v):
    f_ = (u - .5) * 2; ph = f_ * math.radians(70) * (1 - .22 * smooth(.5, 1, v) * np.abs(f_) ** 2); x = 66 + 12 * np.abs(f_) ** 2.2 + (58 - 22 * np.abs(f_) ** 2.4) * np.sin(v * math.pi / 2) ** .9; k = np.clip((x - 56) / 80, 0, 1); rho = 46 * np.sqrt(np.maximum(1 - k ** 2.4, 0)) + 6; return np.stack([x, 14 + rho * np.sin(ph), 392 + rho * np.cos(ph) * 1.04], -1)
pd = shell(pad, 9, 6, 5, hi_n=(150, 90)); pd[0].push(lambda V, N: 1.0 * (pt.noise(V, 26, 43, 1) - .5) - 1.6 * np.exp(-((V[:, 0] - 106) / 1.5) ** 2)); two("pad", pd, "apron", "pad_l", res=.95, sheet=50)
S_, E_, W_ = AT["uarm_l"], AT["farm_l"], AT["hand_l"]; ad = unit(W_ - S_)
def rolls(V, N): q = (V - S_) @ ad + pt.noise(V, 60, 51, 1) * 10 - 5 + .22 * V[:, 1]; k = lambda c_, s: np.exp(-((q - c_) / s) ** 2); return 3.0 * k(62, 6) + 2.8 * k(42, 7) + 2.0 * k(20, 8) - 2.2 * k(52, 2.4) - 1.8 * k(31, 2.6)
arm = limb([S_ - [24, 0, -4], S_ + (E_ - S_) * .35 + [2, 0, 3], E_ + [1, 0, 2], E_ + (W_ - E_) * .12], [(32, 33), (32, 33), (28, 28), (27, 27)], lo=7, seg=12, sect_n=2.1); arm[0].push(rolls); add("sleeve_l", arm, "coat", blend("uarm_l", "farm_l", E_, W_ - S_, 20), res=.95)
arR = limb([S_ - [24, 0, -4], S_ + (E_ - S_) * .35 + [2, 0, 3], E_ + [1, 0, 2], E_ + (W_ - E_) * .4], [(32, 33), (32, 33), (30, 30), (29, 29)], lo=8, seg=12, sect_n=2.1); arR[0].push(rolls); sw = lambda V: [(n[:-2] + "_r", w) for n, w in blend("uarm_l", "farm_l", E_, W_ - S_, 20)(V * [-1, 1, 1])]; add("sleeve_r", mirrored(arR), "coat", sw, res=.8)
cd = unit(W_ - E_); CU = E_ + (W_ - E_) * .02
ro = group([turned([(20, -w), (31 + e, -w - 1), (35 + e, -w * .4), (35 + e, w * .4), (31 + e, w + 1), (20, w)], [1, 4, 4, 4, 4, 1], CU + cd * o, cd, seg=18, ring=True, arc=1) for o, e, w in ((0, 1.5, 9), (12, -1, 7))]); ro[0].push(lambda V, N: 1.2 * (pt.noise(V, 16, 53, 2) - .5)); add("roll_l", ro, "coat2", "farm_l", res=.95)
H0 = W_ + cd * 2; hd = unit((.16, -.05, -1.0)); hsp = H0 + hd * 38
c = Clay(7); c.line([CU + cd * 26, E_ + (W_ - E_) * .55, H0 - [2, 0, 4]], [25.5, 23.5, 16.5]); c.ball(H0 + hd * 25 + [2, 0, 0], (17, 25, 28), k=11); fr = A([0., -1, 0]); kn = [H0 + hd * 38 + fr * d + [4, 0, 0] for d in (19, 6.5, -6.5, -18.5)]
for i, k0 in enumerate(kn): L = (25, 30, 29, 22)[i]; p1 = k0 + hd * L * .75 + [3, 0, 0]; p2 = p1 + hd * L * .66 + [-7, 0, 0]; c.line([k0, p1], [9.2, 8.4], k=4); c.line([p1, p2, p2 + hd * 5 + [-9, 0, 0]], [8.4, 7.8, 6.6], k=3)
th0 = H0 + hd * 12 + fr * 18 + [-5, 0, 0]; c.line([th0, th0 + hd * 16 + fr * 11 + [-4, 0, 0], th0 + hd * 34 + fr * 12 + [-8, 0, 0]], [10, 9, 7.4], k=7)
hn = clay(c, 760, 1.9); hn[0].push(lambda V, N: .6 * (pt.noise(V, 18, 54, 1) - .5) + 1.5 * np.sin(((V - E_) @ cd) * .42 + V[:, 1] * .08) * smooth(-26, -6, (H0 - V) @ cd - 34) * 1 - 1.4 * np.exp(-((V[:, 1] - 14) / 1.4) ** 2) * (V[:, 0] > 170) * (V[:, 2] > 290)); add("hand_l", hn, "glove_", lambda V: (lambda w, u: [("farm_l", 1 - w), ("hand_l", w * (1 - u)), ("fing_l", w * u)])(smooth(-6, 8, (V - W_) @ hd), smooth(-5, 9, (V - hsp) @ hd)), res=1.0)
gct = turned([(18, -9), (28.5, -9), (31, -5), (29, 8), (26.5, 11), (18, 11)], [1, 2, 3, 3, 2, 1], CU + cd * 33, cd, seg=16, ring=True, arc=1); add("gcuff_l", gct, "strap", "farm_l", res=.85)

# ------------------------------------------------------------------ legs: slim trousers, buttoned gaiters, light boots
lg = limb([(58, 4, 205), (77, 4, 160), (87, 3, 118), (90, 6, 84)], [(27, 32), (32, 35), (26, 28), (24, 26)], lo=7, seg=11); lg[0].push(lambda V, N: 1.8 * np.sin(V[:, 2] * .18 + .04 * V[:, 0]) * smooth(160, 120, V[:, 2]) + 1.0 * (pt.noise(V, 24, 61) - .5)); two("leg", lg, "trouser", blend("thigh_l", "shin_l", (88, 0, 116), (0, 0, -1), 18), res=.65)
c = Clay(11); c.box((93, 10, 54), (25, 27, 38), 24); c.ball((97, -36, 22), (34, 40, 27)); c.box((95, 18, 26), (30, 38, 18), 17); c.also(lambda V, d: np.maximum(d, 12 - V[:, 2]))
ft = clay(c, 560, 1.9, 1); ft[0].push(lambda V, N: -2.0 * np.exp(-(pt.line_dist(np.c_[V[:, 1:], 0 * V[:, 0]], [(-36, 54, 0), (-18, 40, 0), (-14, 12, 0)])[0] / 1.6) ** 2) + .8 * (pt.noise(V, 24, 63, 1) - .5))
def bootbone(V): w = smooth(48, 70, V[:, 2]); u = smooth(-14, 14, (V - [98, -40, 20]) @ A([0, -1., 0])); return [("shin_l", w), ("foot_l", (1 - w) * (1 - u)), ("toe_l", (1 - w) * u)]
two("boot", ft, "boot_", bootbone, res=.9)
def gaiter(hi):
    n = 200 if hi else 20; a = np.arange(n) / n * math.tau; c_, s_ = np.cos(a), np.sin(a); fw = np.clip(-s_, 0, 1); rows = []
    for e, z, k in ([(0, 128, 0), (3, 131, 0), (6, 130, 0)] + [(6, 122, 0), (6, 100, 0), (6, 80, .1), (8, 62, .45), (11, 46, .9), (11, 41, 1), (6, 40, 1), (0, 44, .8)] if not hi else [(0, 128, 0), (3, 131, 0), (6, 130, 0)] + [(6 + 5 * smooth(75, 45, z), z, float(smooth(85, 44, z))) for z in np.arange(128, 42, -1.7)] + [(9, 40, 1), (0, 42, .9)]):
        r0 = float(np.interp(z, [40, 62, 84, 110, 131], [31, 28, 26, 28.5, 30])); rows.append(np.stack([np.interp(z, [40, 84, 131], [94, 91, 88]) + (r0 + e) * c_, np.interp(z, [40, 84, 131], [10, 9, 4]) + (r0 + 4 + e + 30 * k * fw ** 2.2) * s_, z - 14 * k * fw ** 1.5 * 0 + 0 * a], -1))
    return outward(skin(A(rows)))
ga = pair(gaiter); ga[0].push(lambda V, N: 1.5 * np.sin(V[:, 2] * .40 + V[:, 1] * .10 + .05 * V[:, 0]) * smooth(98, 80, V[:, 2]) * smooth(48, 62, V[:, 2]) - 1.7 * np.exp(-((np.arctan2(V[:, 1] - 8, V[:, 0] - 91) + .10) / .04) ** 2) * (V[:, 0] > 95) + .8 * (pt.noise(V, 22, 66, 1) - .5)); two("gaiter", ga, "gaiter", blend("foot_l", "shin_l", (97, 8, 56), (0, 0, 1), 14), res=.95)
gb = lambda z: A([np.interp(z, [40, 84, 131], [94, 91, 88]) + np.interp(z, [40, 62, 84, 110, 131], [40, 36, 32, 34.5, 36]), 2 + (4 if z > 60 else 0), z])
two("gbutton", group([rivet(gb(z), (1, -.05, 0), 4.4, 4, seg=7) for z in (120, 104, 88, 72, 56)]), "trim", blend("foot_l", "shin_l", (97, 8, 56), (0, 0, 1), 14), res=.7)
gs = sweep([(90 + 35 * math.cos(t), 5 + 39 * math.sin(t), 124) for t in np.linspace(0, math.tau, 14, endpoint=False)], band(5, -3, 3), TR, up=lambda p: unit((p - [90, 5, 124]) * [1, 1, 0]), closed=True, lo=14, arc=0); two("gstrap", gs, "strap", "shin_l", res=.8)
def sole(hi):
    n = 200 if hi else 18; a = np.arange(n) / n * math.tau; c_, s_ = np.cos(a), np.sin(a); k = sup(c_, s_, 2.5); rows = []
    for e, z in outline([(-32, 0), (-2, 0), (0, 3), (0, 11), (-2, 14), (-32, 14)], [0, 2, 2, 2, 2, 0], False, hi, arc=None if hi else 1): rows.append(np.stack([96 + (36 + e) * c_ * k, -7 + (71 + e) * s_ * k, np.full(n, z)], -1))
    return outward(skin(A(rows), cap=(True, True)))
so = pair(sole); so[0].push(lambda V, N: -2.0 * smooth(.80, .90, pt.noise(V * [1, 1, .4], 18, 65, 1)) * (V[:, 2] > 2)); two("sole", so, "sole_", blend("foot_l", "toe_l", (98, -40, 20), (0, -1, 0), 14), res=.7)

# ------------------------------------------------------------------ the rack: three leaded windows in a brass frame, folded out like wings
SD = unit((0, .965, .262)); SU = unit(A([0, 0, 1.]) - SD * SD[2]); SX = A([1., 0, 0]); PC = A([0, 117., 392]); W0, Z0, Z1, CC = 54., -84., 26., 26.; TH = 5.5
def lancet(w, z0, z1, c, inset=0, n=14):
    """Outline of a pointed window, from the lower left corner round."""
    R_ = w + c - inset; t1 = math.acos(np.clip(c / R_, -1, 1)); o = [(-w + inset, z0 + inset), (w - inset, z0 + inset)]
    o += [(-c + R_ * math.cos(t), z1 + R_ * math.sin(t)) for t in np.linspace(0, t1, n)]; o += [(c - R_ * math.cos(t), z1 + R_ * math.sin(t)) for t in np.linspace(t1, 0, n)[1:]]; return A(o)
def into(x, y, w, z0, z1, c):
    """How deep a point lies inside the window."""
    d = np.minimum(w - np.abs(x), y - z0); r = np.hypot(np.abs(x) + c, y - z1); return np.where(y > z1, np.minimum(w + c - r, d + 1e3 * 0 + np.where(y > z1, 1e3, 0)), d)
class Win:
    def __init__(s, at, X, U, D, w, z0, z1, c, kind): s.at, s.X, s.U, s.D, s.w, s.z0, s.z1, s.c, s.kind = A(at, float), unit(X), unit(U), unit(D), w, z0, z1, c, kind
    def W(s, p, h=0.0): p = np.atleast_2d(p); return s.at + p[:, :1] * s.X + p[:, 1:2] * s.U + s.D * h
    def L(s, V): q = V - s.at; return q @ s.X, q @ s.U, q @ s.D
    def pane(s):
        def one(hi):
            if not hi:
                o = lancet(s.w - 3, s.z0 + 3, s.z1, s.c, n=5); V = np.concatenate([s.W(o, TH), s.W(o, -TH)]); n = len(o); m = s.W([[0, (s.z0 + s.z1) / 2]], TH)[0], s.W([[0, (s.z0 + s.z1) / 2]], -TH)[0]; V = np.concatenate([V, A(m)]); i = np.arange(n); j = (i + 1) % n
                F = np.concatenate([np.stack([0 * i + 2 * n, i, j], 1), np.stack([0 * i + 2 * n + 1, n + j, n + i], 1), np.stack([i, n + i, n + j], 1), np.stack([i, n + j, j], 1)]); return outward(Mesh(V, F))
            nx, ny = int(2 * s.w / 1.3), int((s.z1 - s.z0 + s.w * 1.6) / 1.3); top = float(lancet(s.w, s.z0, s.z1, s.c)[:, 1].max()); y = np.linspace(s.z0 + 3, top - 3.2, ny); hw = np.where(y > s.z1, np.sqrt(np.maximum((s.w - 3 + s.c) ** 2 - (y - s.z1) ** 2, 0)) - s.c, s.w - 3); hw = np.maximum(hw, .4); u = np.linspace(-1, 1, nx); P_ = [np.stack([np.stack([u * hw[k], np.full(nx, y[k])], 1) for k in range(ny)])]; g_ = P_[0].reshape(-1, 2)
            f, b = s.W(g_, TH).reshape(ny, nx, 3), s.W(g_, -TH).reshape(ny, nx, 3); ring_ = np.concatenate([f, b[:, ::-1]], 1); return outward(skin(ring_, cap=(True, True)))
        p = pair(one); p[0].push(lambda V, N: (lambda q: (2.6 * smooth(2.9, 1.4, s.lead(q[0], q[1])) - .9 * (pt.noise(V, 9, 91, 2) - .5) * smooth(2, 5, s.lead(q[0], q[1]))) * (np.abs(q[2]) > TH * .6) * (into(q[0], q[1], s.w, s.z0, s.z1, s.c) > 5))(s.L(V))); return p
    def look(s, x, y):
        """Which piece of glass, and how far the nearest lead is."""
        i = into(x, y, s.w, s.z0, s.z1, s.c); B = 15. if s.kind == "sun" else 11.; r = np.hypot(x, y - s.cy()); t = np.arctan2(y - s.cy(), x); sc_ = 1.0 if s.kind == "sun" else .62; r1, r2 = (15., 34.) if s.kind == "sun" else (11.5, 11.6)
        per = np.where(y > s.z1, 1000 + np.arctan2(y - s.z1, np.abs(x) + s.c) * (s.w + s.c), np.where(s.w - np.abs(x) < y - s.z0, y - s.z0, 500 + x)); pk = (per + 7) / 27.; dp = np.abs((pk + .5) % 1 - .5) * 27.; corner = np.abs((s.w - np.abs(x)) - (y - s.z0)) / 1.4
        inb = i < B; pet = (t / math.tau * 8 + .5); dpet = np.abs((pet + .5) % 1 - .5) / 8 * math.tau * np.maximum(r, 1); g = 26. if s.kind == "sun" else 22.; a_, b_ = (x * .8 + (y - s.cy()) * .6) / g + .5, (x * .8 - (y - s.cy()) * .6) / g + .5; dl = np.minimum(np.abs((a_ + .5) % 1 - .5), np.abs((b_ + .5) % 1 - .5)) * g
        d = np.minimum(np.abs(i - B), np.where(inb, np.minimum(dp, np.where(y < s.z1, corner, 99)), 99)); core = ~inb; d = np.where(core, np.minimum(d, np.minimum(np.abs(r - r2), np.where(r > r2, dl, np.where(r > r1, np.minimum(dpet, np.abs(r - r1)), np.abs(r - r1))))), d)
        k = np.where(inb, 100 + np.floor(pk).astype(int) % 2, np.where(r < r1, 0, np.where(r < r2, 10 + np.floor(pet).astype(int) % 2, 20 + (np.floor(a_).astype(int) * 3 + np.floor(b_).astype(int) * 5) % 4))); return k, d
    def cy(s): return 12. if s.kind == "sun" else 4.
    def lead(s, x, y): return s.look(x, y)[1]
    def rim(s, name, res=1.0):
        o = lancet(s.w, s.z0, s.z1, s.c, n=6); q = s.W(o); r = sweep(q, [(-6, -9), (5, -9), (7, -7), (7, 7), (5, 9), (-6, 9)], [1, 1.5, 1.5, 1.5, 1.5, 1], up=s.D, closed=True, smooth_=False, arc=0); mid = s.W([[0, 0]])[0]; r[0].push(nick(78, 1.5, 12)); add(name, r, "trim", "bell", res=res)
WM = Win(PC, SX, SU, SD, W0, Z0, Z1, CC, "sun")
def wing(s): th = math.radians(24); X = SX * math.cos(th) * s + SD * math.sin(th); return Win(PC + SX * s * (W0 + 9) + X * 38 - SU * 6 + SD * 2, X * s, SU, unit(np.cross(X * s, SU)) * (1 if np.cross(X * s, SU) @ SD > 0 else -1), 33., -66., 22., 14., "side")
WL, WR_ = wing(1), wing(-1)
for w, n in ((WM, "main"), (WL, "wl"), (WR_, "wr")): add("pane_" + n, w.pane(), "glaz", "bell", res=1.45 if n == "main" else 1.25, sheet=40); w.rim("rim_" + n, 1.0)
top = lancet(W0, Z0, Z1, CC)[:, 1].max(); fin = WM.W([[0, top]])[0]
add("finial", turned([(0, -4), (8, -4), (9, 0), (5, 4), (5, 6), (8.5, 10), (8.5, 15), (4, 20), (0, 22)], [0, 2, 2, 2, 2, 3, 3, 3, 0], fin, SU, seg=10, arc=1), "trim", "bell", res=.8)
add("hinges", group([turned([(0, -9), (6, -9), (6, 9), (0, 9)], [0, 1.5, 1.5, 0], PC + SX * s * (W0 + 7) + SU * z + SD * 3, SU, seg=8, arc=0) for s in (1, -1) for z in (-58, -20, 18)]), "steel", "bell", res=.7)
add("rackframe", group([sweep([PC + SX * s * 34 - SD * 8 + SU * 38, PC + SX * s * 34 - SD * 11 - SU * 20, PC + SX * s * 34 - SD * 9 - SU * 78], [(-6, -6), (6, -6), (6, 6), (-6, 6)], 2, up=SD, lo=3, arc=0) for s in (1, -1)] + [sweep([PC - SX * 50 - SD * 12 + SU * z, PC + SX * 50 - SD * 12 + SU * z], [(-7, -5), (7, -5), (7, 5), (-7, 5)], 2, up=SD, lo=2, arc=0) for z in (-52, 12)]), "wood", "bell", res=.75)
tray = sweep([PC + SU * (Z0 - 6) - SX * 62 + SD * 2, PC + SU * (Z0 - 9) + SD * 3, PC + SU * (Z0 - 6) + SX * 62 + SD * 2], [(-13, -5), (13, -5), (13, 5), (-13, 5)], 2, up=SU, lo=3, arc=1); tray[0].push(nick(79, 1.4, 12)); add("tray", tray, "wood", "bell", res=.85)
add("backpad", block((74, 20, 120), 8, (0, 78, 372)), "strap", "chest", res=.35)
two("sling", sweep([(43, 62, 452), (42, 82, 452), (38, 98, 440), (34, 104, 422)], band(6.5, -3, 3), TR, up=lambda p: unit((p - [0, 80, 400])), lo=5, arc=0), "strap", "bell", res=.7)
# a plumb bob on a cord, where the bell had its tongue
PB = AT["clap"]; pb0 = PC + SU * (Z0 - 12) + SD * 6 + [0, 0, 0]; add("cord", limb([pb0 + [0, 0, 4], pb0 - [0, -2, 18]], [1.8, 1.8], lo=2, seg=5), "dark", "clap", res=.5); add("bob", turned([(0, 0), (4, 0), (4, -5), (9, -9), (10.5, -16), (6, -28), (0, -38)], [0, 1, 1, 3, 4, 4, 0], pb0 - [0, -2, 16], (0, 0, 1), seg=11, arc=1), "trim", "clap", res=.9)

# ------------------------------------------------------------------ paints
LIN = dict(tones=[(104, 92, 78), (152, 138, 118), (198, 184, 160), (232, 220, 196)], edge=(252, 244, 224), dark=(62, 48, 40)); APR = dict(tones=[(48, 27, 17), (86, 50, 30), (124, 76, 46), (168, 110, 68)], edge=(222, 156, 100), dark=(28, 14, 9)); STRAP = dict(tones=[(34, 20, 15), (62, 37, 25), (92, 56, 37), (132, 84, 55)], edge=(192, 126, 82), dark=(22, 11, 8))
STEEL = dict(tones=[(44, 44, 50), (84, 86, 94), (128, 132, 140), (182, 186, 192)], edge=(240, 238, 230), dark=(22, 20, 24))
def hide(t, tones, edge, dark, gloss=.34, sc=1.0):
    big = pt.noise(t.p, 70 * sc, t.seed, 2); md = pt.noise(t.p, 17 * sc, t.seed + 1, 3); b = np.clip(t.broad, -1.2, 1.2); v = .44 + .20 * (big - .5) + .13 * (md - .5) + .18 * t.n[:, 2] + .24 * b; c = pt.ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = mats.shade(t, c, dark, .28)
    c = pt.mix(c, A(dark, float) * .55, np.clip(t.groove(.05, .30) * .85 + pt.smooth(.15, 1.0, -b) * .40, 0, 1)); sf = pt.smooth(.66, .86, pt.noise(t.p * [1, 1, .55], 12 * sc, t.seed + 4, 3)) * pt.smooth(.35, .7, big); e = np.clip(t.edge(.06, .26) * .72 + t.worn(.35, 1.3) * .28 + sf * .16, 0, 1) * pt.smooth(.2, .55, t.ao); c = pt.mix(c, A(edge, float), e)
    return c, lambda p: .55 * pt.noise(p, 5, t.seed + 2, 2) + .5 * pt.noise(p, 14, t.seed + 3, 1), gloss * (.75 + .5 * md) + .2 * e, 0 * v, 0 * v
def linen(t, k=1.0):
    """Washed linen: long soft folds, a hint of the thread, dust and a few splashes of color from the workshop."""
    c, h, g, e, m = mats.cloth(t, **LIN); w = pt.noise(t.p * [1, 1, .06], 2.6, 61, 1) + pt.noise(t.p * [.06, .06, 1], 2.6, 62, 1); c = c * (.965 + .035 * w)[:, None] * k; d = pt.smooth(190, 92, t.p[:, 2]) * (.35 + .65 * pt.noise(t.p, 24, 63, 3)); c = pt.mix(c, c * [.74, .64, .56], d * .55)
    for s_, col in ((71, (176, 62, 48)), (74, (52, 96, 150)), (77, (206, 140, 40))): c = pt.mix(c, c * .35 + A(col, float) * .65, pt.smooth(.955, .975, pt.noise(t.p, 12, s_, 2)) * .42)
    return c, lambda p: .5 * pt.noise(p, 13, 64, 2) + .22 * pt.noise(p * [1, 1, .1], 2.4, 65, 1), .08 + .06 * e, e * 0, m
def tailp(t):
    c, h, g, e, m = linen(t); a, z, v = tailat(t.p); ed = np.minimum(z, np.minimum(a - .05, 1 - a) * 360); out = pt.smooth(-.1, .3, (t.p[:, 0] * t.n[:, 0] + t.p[:, 1] * t.n[:, 1]) / np.hypot(t.p[:, 0], t.p[:, 1])); c = pt.mix(c, c * [.52, .46, .42], (1 - out) * .85); c = pt.mix(c, c * .55, np.exp(-((ed - 11) / 1.5) ** 2) * out * .8)
    c = pt.mix(c, A([58., 98, 104]) * (.80 + .3 * t.n[:, 2:]), pt.smooth(8.6, 7.6, ed) * out * .92); s = np.where(z < np.minimum(a, 1 - a) * 360, a * 420, t.p[:, 2]); return pt.mix(c, A([240., 220, 180]), pt.smooth(.30, .20, np.abs((s / 11) % 1 - .5)) * np.exp(-((ed - 4.2) / 1.0) ** 2) * out * .7), h, g, e, m
def apronp(t): c, h, g, e, m = hide(t, **APR, sc=.8); w = pt.noise(t.p, 34, 81, 3); return pt.mix(c, c * .55, pt.smooth(.62, .8, w) * .5), h, g, e, m
PAL = {0: ((255, 214, 90), (255, 176, 34)), 10: ((236, 56, 44), (176, 20, 30)), 11: ((255, 156, 52), (226, 96, 18)), 100: ((44, 108, 226), (20, 58, 164)), 101: ((226, 48, 50), (160, 16, 32)), 20: ((92, 178, 230), (44, 118, 194)), 21: ((70, 190, 140), (24, 128, 92)), 22: ((130, 206, 214), (70, 158, 180)), 23: ((52, 140, 206), (22, 86, 160))}
SIDE = {0: ((255, 208, 92), (250, 160, 28)), 10: ((52, 128, 232), (20, 66, 176)), 11: ((116, 200, 236), (54, 142, 204)), 100: ((255, 170, 48), (222, 104, 16)), 101: ((52, 176, 116), (16, 112, 76)), 20: ((232, 70, 58), (168, 24, 36)), 21: ((250, 140, 60), (212, 82, 24)), 22: ((206, 44, 66), (136, 14, 42)), 23: ((255, 186, 86), (228, 122, 30))}
def glazp(w, pal):
    def f(t):
        x, y, h_ = w.L(t.p); k, d = w.look(x, y); face = pt.smooth(TH * .5, TH * .8, np.abs(h_)); ins = into(x, y, w.w, w.z0, w.z1, w.c); st_ = pt.noise(np.c_[x, y * .35, 0 * x + k * 7.3], 10, 92, 3); v = pt.noise(np.c_[x, y, 0 * x + k * 3.1], 26, 93, 2); hi, lo = np.zeros((len(x), 3)), np.zeros((len(x), 3))
        for q, (a, b) in pal.items(): hi[k == q] = a; lo[k == q] = b
        c = pt.mix(lo, hi, np.clip(.15 + .9 * v + .5 * (st_ - .5) + .0025 * (y + 40), 0, 1)); c = pt.mix(c, A([255., 246, 220]), pt.smooth(.78, .90, st_) * .35); c = c * (.72 + .28 * pt.smooth(2.0, 6, d))[:, None]
        ld = pt.smooth(2.8, 2.0, d); lc = pt.ramp(.45 + .6 * (pt.noise(t.p, 7, 94, 2) - .5) + .30 * t.n[:, 2] + .25 * np.clip(t.broad, -1, 1), (0, (30, 28, 32)), (.5, (72, 70, 76)), (1, (146, 142, 144))).astype(float); ed = np.maximum(ld, 1 - face); ed = np.maximum(ed, pt.smooth(6, 4, ins)); c = pt.mix(c, lc, ed); return c, None, .92 - .35 * ed, .62 * (1 - ed), 0 * d
    return f
def skinp(t): c, h, g, e, m = mats.leather(t, [(104, 56, 38), (164, 98, 68), (206, 136, 98), (236, 174, 134)], (250, 196, 156), (68, 30, 22), grain=60, gloss=.2); fk = pt.smooth(.80, .88, pt.noise(t.p, 5, 88, 1)) * g3(t.p, HC + [0, -42, -4], (30, 16, 10)); return pt.mix(c, A([150., 78, 50]), fk * .6), None, g, e, m
def eyep(t):
    c0 = np.where(t.p[:, :1] > 0, HC + [15.5, -37.5, 4.5], HC + [-15.5, -37.5, 4.5]); q = t.p - c0; d = np.hypot(q[:, 0] * 1.15, q[:, 2]); gl = np.hypot(q[:, 0] + 2.2, q[:, 2] - 2.6); c = pt.ramp(d, (0, (18, 12, 14)), (2.4, (20, 14, 16)), (2.9, (60, 120, 116)), (4.4, (34, 78, 80)), (4.9, (22, 14, 14)), (5.5, (238, 228, 212)), (8, (206, 190, 174))).astype(float); c = pt.mix(c, A([255., 255, 250]), pt.smooth(1.7, 1.0, gl)); lid = pt.smooth(2.9, 3.5, q[:, 2]); c = pt.mix(c, A([196., 128, 92]), lid); c = pt.mix(c, A([40., 18, 14]), np.exp(-((q[:, 2] - 2.9) / .6) ** 2) * .9); return c, None, .9 + 0 * d, .12 + 0 * d, 0 * d
def hairp(t): f = pt.noise(t.p * [1, 1, .22], 3.6, 97, 2); v = .46 + .55 * (f - .5) + .26 * np.clip(t.broad, -1, 1) + .14 * t.n[:, 2]; c = pt.ramp(v, (0, (70, 26, 12)), (.35, (130, 52, 22)), (.65, (186, 84, 34)), (1, (240, 140, 66))).astype(float); return mats.shade(t, c, (46, 16, 10), .3), None, .24 + 0 * v, 0 * v, 0 * v
def scarfp(t): c, h, g, e, m = mats.cloth(t, [(84, 14, 18), (138, 28, 30), (186, 48, 42), (228, 90, 70)], (250, 146, 112), (44, 8, 12)); q = t.p / 17.; d = np.linalg.norm((q - np.round(q)), axis=1); return pt.mix(c, A([246., 214, 176]), pt.smooth(.20, .14, d) * .7), h, g, e, m
BER = lambda t: mats.cloth(t, [(16, 40, 44), (30, 68, 72), (48, 100, 102), (84, 144, 142)], (138, 190, 180), (10, 22, 26)); STL = lambda t: mats.metal(t, **STEEL, plate=26, gloss=.85, hammer=.35, patch=.45, vein=.3, trim=1.0)
def lensp(t): i = (t.p[:, 0] < 1).astype(int); a = mats.glass(t, GC[0], GN[0], 13); b = mats.glass(t, GC[1], GN[1], 13); return pt.mix(a[0], b[0], i), None, a[2], np.where(i, b[3], a[3]), a[4]
_M = {"coat": linen, "coat2": lambda t: linen(t, 1.06), "strap": lambda t: hide(t, **STRAP, gloss=.38, sc=.7), "apron": apronp, "steel": STL, "skin": skinp, "eye": eyep, "hair": hairp, "scarf": scarfp, "beret": BER, "glove_": lambda t: hide(t, [(58, 32, 20), (102, 60, 36), (144, 90, 54), (190, 130, 82)], (232, 172, 116), (32, 16, 10), gloss=.36, sc=.8),
      "trouser": lambda t: mats.cloth(t, [(26, 30, 38), (44, 50, 62), (66, 74, 90), (98, 108, 124)], (140, 148, 160), (15, 16, 22)), "boot_": lambda t: hide(t, [(46, 24, 15), (84, 46, 27), (120, 70, 42), (164, 104, 64)], (222, 150, 94), (26, 12, 8), gloss=.5, sc=.8), "sole_": lambda t: mats.leather(t, [(30, 20, 16), (52, 34, 27), (78, 52, 40), (112, 78, 58)], (170, 118, 80), (18, 10, 8), grain=14, gloss=.2),
      "gaiter": lambda t: mats.cloth(t, [(74, 66, 54), (112, 102, 84), (152, 140, 118), (194, 182, 156)], (224, 212, 186), (42, 34, 28)), "lead": lambda t: mats.metal(t, [(40, 40, 46), (74, 74, 82), (108, 108, 116), (156, 156, 162)], (206, 206, 206), (20, 18, 22), plate=16, gloss=.5, hammer=.3, trim=1.0), "lining": lambda t: mats.cloth(t, [(24, 20, 18), (40, 33, 29), (58, 48, 42), (80, 68, 58)], (100, 86, 72), (14, 10, 9))}
PAINT = {p.name: _M[p.mat] for p in parts if p.mat in _M}; PAINT.update(tail_l=tailp, tail_r=tailp, goglens=lensp, pane_main=glazp(WM, PAL), pane_wl=glazp(WL, SIDE), pane_wr=glazp(WR_, SIDE), loupe_g=lambda t: (np.tile([120., 214, 240], (len(t.p), 1)) * (.75 + .3 * np.abs(t.n[:, 1:2])), None, .95 + 0 * t.ao, .7 + 0 * t.ao, 0 * t.ao))

def CLIPS():
    import glazier_moves as m; return m.clips(BONES)

if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), sorted(((len(p.lo.F), p.name) for p in parts), reverse=True)[:18])
    look.GRAY.update({"steel": (.6, .62, .66), "strap": (.35, .22, .15), "coat": (.82, .76, .66), "coat2": (.9, .84, .74), "apron": (.5, .32, .2), "beret": (.2, .42, .44), "hair": (.7, .35, .15), "scarf": (.75, .18, .16), "wood": (.6, .35, .18), "trouser": (.28, .32, .4), "gaiter": (.6, .56, .46), "glaz": (.35, .6, .85), "skin": (.85, .6, .45), "eye": (.1, .1, .1), "boot_": (.45, .28, .17), "sole_": (.25, .17, .13), "glove_": (.55, .36, .22), "lead": (.45, .45, .5)})
    B = ((-250, -180, 0), (250, 260, 610)); look.sheet(parts, ["f", "l", "b"], "/root/w/tmp/gl1.png", box=B, px=600); look.sheet(parts, ["fq", "bl", "g"], "/root/w/tmp/gl2.png", box=B, px=600)
