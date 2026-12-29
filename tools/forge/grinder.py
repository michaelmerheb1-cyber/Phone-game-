"""The Grinder, the second keeper: a lean knife-grinder in a dark red tailcoat, his great stone on his back.
No sheet of his own; he wears the Bellkeeper's bones, so every move fits. x = his left, y = back, z = up, 288 to a meter."""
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

# ------------------------------------------------------------------ head
HC = A([0, 0, 506.])
c = Clay(9); c.ball(HC, (43, 47, 50)); c.ball(HC + [0, -14, -24], (34, 36, 30)); c.ball(HC + [0, -49, -8], (11, 13, 11), k=7); c.line([HC + [0, -46, 8], HC + [0, -52, -6]], [7, 9], k=8)
for s in (1, -1): c.ball(HC + [s * 43, 0, -6], (8, 11, 14), k=5); c.ball(HC + [s * 22, -39, -14], (12, 9, 10), k=9)
c.line([(0, 6, 440), (0, 4, 486)], [33, 32], k=10); add("face", clay(c, 520, 2.2), "skin", "head", res=.75)
c = Clay(7)
for s in (1, -1): c.line([HC + [s * 3, -55, -21], HC + [s * 20, -53, -27], HC + [s * 37, -42, -26], HC + [s * 49, -33, -13]], [9, 11, 8.5, 4], k=6)
c.line([HC + [0, -47, -38], HC + [0, -46, -56], HC + [0, -40, -72]], [13, 11, 5], k=6)
ms = clay(c, 330, 1.9); ms[0].push(lambda V, N: 1.0 * np.sin((V[:, 2] * .9 + np.abs(V[:, 0]) * .55) * 1.05) * smooth(6, 14, np.abs(V[:, 0]))); add("tache", ms, "hair", "head", res=.75)
c = Clay(8)
for i, x in enumerate((-36, -20, -3, 14, 31)): c.line([HC + [x * .9, 34 - abs(x) * .45, 16], HC + [x * 1.12, 45 - abs(x) * .5, -14], HC + [x * 1.2 + (3 if i % 2 else -3), 50 - abs(x) * .45, -36 - 5 * (i % 2)]], [15, 14, 6], k=7)
for s in (1, -1): c.line([HC + [s * 38, 8, 14], HC + [s * 44, 12, -12], HC + [s * 45, 8, -28]], [11, 10, 5], k=6)
hr = clay(c, 420, 2.1); hr[0].push(lambda V, N: .9 * np.sin(V[:, 0] * .95 + .10 * V[:, 2] + 2 * pt.noise(V, 26, 5, 1))); add("hair", hr, "hair", "head", res=.85)
GD = [unit((s * .30, -1, .02)) for s in (1, -1)]; GC = [HC + [s * 19.5, -45, 7] for s in (1, -1)]
add("gog", group([turned([(12.5, -10), (19, -10), (20, 2), (18.5, 8), (15, 9.5), (12.5, 7)], [1, 1, 2, 2, 1.5, 1], GC[i], GD[i], seg=16, ring=True, arc=1) for i in (0, 1)] + [block((14, 8, 8), 2, HC + [0, -52, 9])]), "trim", "head", res=1)
add("lens", group([turned([(14, 0), (13, 4), (8, 7), (0, 8.5)], [0, 2, 3, 0], GC[i], GD[i], seg=12) for i in (0, 1)]), "glass", "head", res=.8, noao=True)
a_ = np.linspace(math.radians(-38), math.radians(218), 15); add("gogstrap", sweep([HC + [47 * math.cos(t), 50.5 * math.sin(t), 7] for t in a_], band(6.5, -2, 3), TR, up=lambda p: unit((p - HC) * [1, 1, 0]), lo=11, arc=0), "strap", "head", res=.7)
# the hat: a short stovepipe with a rolled brim, worn a little crooked
HT = rot("y", -5) @ rot("x", -7); HO = A([0, 6, 533.])
def brimz(x, y): return 13 * (np.abs(x) / 88) ** 2.4 - 6 * (np.abs(y) / 88) ** 2
br = turned([(40, -4), (62, -5), (82, -6), (91, -2), (92, 4), (87, 8), (78, 3), (60, 3), (40, 5)], [0, 6, 8, 4, 3, 4, 6, 4, 0], (0, 0, 0), (0, 0, 1), seg=30, ring=True, arc=1, squash=(.98, 1.02))
for m in br: m.V[:, 2] += brimz(m.V[:, 0], m.V[:, 1]) + 2.0 * np.sin(np.arctan2(m.V[:, 1], m.V[:, 0]) * 3 + 1) * (np.hypot(m.V[:, 0], m.V[:, 1]) / 90) ** 3
br[0].push(lambda V, N: -2.2 * smooth(.80, .92, pt.noise(V, 18, 8)) * (np.hypot(V[:, 0], V[:, 1]) > 84) + .8 * (pt.noise(V, 26, 9, 1) - .5)); add("brim", moved(br, HT, HO), "hat", "head", res=1.1)
cr = turned([(50, -4), (51, 10), (50, 30), (54, 58), (56, 66), (50, 71), (30, 68), (0, 66)], [0, 10, 20, 8, 4, 6, 10, 0], (0, 0, 0), (0, 0, 1), seg=30, squash=(.97, 1.03), arc=2)
def dentz(V): return -7 * g3(V, (24, 34, 66), (26, 22, 16)) - 5 * g3(V, (-46, 24, 44), (10, 20, 14)) - 4 * g3(V, (12, 52, 34), (16, 8, 9))
for m in cr: m.V[:, 2] += dentz(m.V) * (m.V[:, 2] > 50); m.V[:, :2] *= (1 + .010 * dentz(m.V) * (m.V[:, 2] <= 50))[:, None]
cr[0].push(lambda V, N: .9 * (pt.noise(V, 24, 12, 2) - .5) - 1.6 * np.exp(-((np.abs(V[:, 0] + 28) - 0) / 1.4) ** 2) * (V[:, 1] > 0) * (V[:, 2] < 62)); add("crown", moved(cr, HT, HO), "hat", "head", res=1.15)
hb = turned([(49, 4), (55.5, 5), (57, 8), (57, 19), (55, 22), (49, 23)], [0, 2, 2, 2, 2, 0], (0, 0, 0), (0, 0, 1), seg=24, squash=(.97, 1.03), ring=True, arc=1); hb[0].push(nick(15, 1.2, 10)); add("hatband", moved(hb, HT, HO), "trim", "head", res=1.0)
add("hatbits", group([moved(rivet((55 * math.cos(t), 58 * math.sin(t), 13.5), (math.cos(t), math.sin(t), 0), 4.5, 4, seg=7), HT, HO) for t in np.radians([40, 65, 90, 115, 140, 10, 170])]), "trim", "head", res=.8)
fq = [HO + HT @ A(p, float) for p in ((54, 10, 8), (68, 18, 34), (76, 34, 60), (74, 56, 82))]
fe = sweep(fq, [(-9, -1.2), (0, -2.4), (9, -1.2), (9, 1.2), (0, 2.4), (-9, 1.2)], 0, up=(.9, -.2, .3), lo=7, arc=0, size=lambda k: (max(.12, math.sin(math.pi * min(1, .12 + k * .88)) ** .55 * (1.15 if k < .8 else 1)), 1)); add("feather", fe, "feather", "head", res=.9)

# ------------------------------------------------------------------ coat
def skew(V, N):
    a = np.arctan2(V[:, 1], V[:, 0]); sp = np.exp(-(V[:, 0] / 1.5) ** 2) * (V[:, 1] > 0) * 2.0; ps = np.exp(-((np.abs(V[:, 0]) - (46 + .12 * (V[:, 2] - 220))) / 1.5) ** 2) * (V[:, 1] > 0) * 1.6
    return 2.0 * np.sin(a * 5 + .03 * V[:, 2]) * smooth(400, 300, V[:, 2]) * .6 + 1.4 * (pt.noise(V, 50, 21, 1) - .5) - sp - ps - 1.6 * np.exp(-((V[:, 2] - (262 + 6 * np.cos(a * 3))) / 5) ** 2)
CB = lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(215, 290, V[:, 2]))
body = bodyform([(214, -101, 101, -92, 88), (246, -94, 94, -87, 83), (290, -89, 89, -79, 77), (350, -97, 97, -80, 82), (404, -99, 99, -72, 84), (440, -90, 90, -60, 76), (462, -70, 70, -46, 62), (478, -42, 42, -34, 46)], lo_rows=9, seg=20, n=2.35); body[0].push(skew); add("coat", body, "coat", CB, res=.95)
# collar turned up behind the neck, lapels in front
def collar(u, v):
    t = math.radians(-64) + (math.radians(244) - math.radians(-64)) * u; r = 47 + 15 * v + 3 * np.sin(t * 2) * v; z = 456 + (30 + 12 * np.clip(np.sin(t), 0, 1)) * v - 12 * (1 - np.clip(np.sin(t) + .6, 0, 1)); return np.stack([r * np.cos(t) * 1.02, 6 + r * np.sin(t) * 1.02, z], -1)
co = shell(collar, 20, 4, 7, (260, 50)); add("collar", co, "coat", "chest", res=1.05, sheet=60)
def lapel(u, v): z = 446 - 178 * u; w = (12 + 34 * np.sin(np.minimum(u * 1.25, 1) * math.pi) ** .8) * v; x = 10 + 26 * (1 - u) ** 1.2 + w; return np.stack([x, -np.interp(z, [240, 290, 350, 404, 440, 462], [84, 84, 86, 79, 68, 54]) * np.sqrt(np.clip(1 - (x / 118) ** 2.6, .05, 1)) - 6, z], -1)
two("lapel", shell(lapel, 9, 4, 5, (150, 50)), "coat", "chest", res=.7, sheet=60)
add("buttons", group([rivet((s * 17, -86 - (3 if z > 300 else 0), z), (0, -1, 0), 6.5, 5, seg=8) for z in (330, 296, 262) for s in (1, -1)]), "trim", CB, res=.7)
# tails: short in front, two long points behind
wx = PchipInterpolator([44, 110, 170, 218, 236], [150, 153, 143, 112, 96]); wf = PchipInterpolator([44, 110, 170, 218, 236], [118, 116, 108, 95, 90]); wb = PchipInterpolator([44, 110, 170, 218, 236], [122, 116, 106, 92, 86])
def hemz(a): return 142 - 4 * np.sin(a * 9) - 68 * smooth(.44, .80, a) + 20 * smooth(.88, 1, a) + 10 * smooth(.10, 0, a) + 1.0 * np.sin(a * 31) + 11 * np.maximum(0, 1 - np.abs(a - .60) / .020) + 9 * np.maximum(0, 1 - np.abs(a - .885) / .014)
def tailat(V):
    zz = np.clip(V[:, 2], 44, 236); y = V[:, 1]; th = np.arctan2(y / np.where(y < 0, wf(zz), wb(zz)), np.abs(V[:, 0]) / wx(zz)); a = np.clip(th / math.pi + .5, 0, 1); return a, V[:, 2] - hemz(a), np.clip((232 - V[:, 2]) / 150, 0, 1)
def tail(sg):
    def fn(u, v):
        a = .035 + (1 - .035 - .004) * u; z = 236 + (hemz(a) - 236) * v; th = -math.pi / 2 + a * math.pi - .055 * v ** 1.5 * smooth(.80, 1, a); c, s = np.cos(th), np.sin(th); k = sup(c, s, 2.4); zz = np.clip(z, 44, 236)
        f = v ** 1.3 * (5.5 * np.sin(a * math.tau * 3.1 + .6) + 2 * np.sin(a * math.tau * 6.3)) + 9 * v ** 2 * smooth(.6, .95, a); return np.stack([sg * (wx(zz) + f) * c * k, (np.where(s < 0, wf(zz), wb(zz)) + f) * s * k, z], -1)
    return fn
def tailbone(V):
    a = np.arctan2(V[:, 0], -V[:, 1]); t = smooth(231, 176, V[:, 2]); w = np.array([np.maximum(0, np.cos(a - c)) ** 3 for c in np.radians([28, 90, 150, -150, -90, -28])]); w /= w.sum(0); return [("hips", 1 - t)] + [(n, t * w[i]) for i, n in enumerate(("sk_fl", "sk_l", "sk_bl", "sk_br", "sk_r", "sk_fr"))]
def tailsculpt(V, N):
    a, h, v = tailat(V); out = (V[:, 0] * N[:, 0] + V[:, 1] * N[:, 1]) > 0; e = np.minimum(h, np.minimum(a - .035, 1 - a) * 420); o = -1.4 * np.exp(-((e - 12) / 1.5) ** 2) + 1.6 * smooth(12, 9, e)
    for c_ in (.30, .52, .72, .90): o -= 2.4 * np.exp(-((a - c_ - .01 * np.sin(v * 5)) / (.010 + .012 * v)) ** 2) * smooth(.2, .9, v)
    return o * out + .8 * (pt.noise(V, 40, 24, 1) - .5)
for s, n in ((1, "l"), (-1, "r")): f = shell(tail(s), 26, 10, 6, hi_n=(420, 160)); f[0].push(tailsculpt); add("tail_" + n, f, "coat", tailbone, res=.95, sheet=50)
add("lining", bodyform([(138, -138, 138, -98, 92), (170, -132, 132, -98, 92), (222, -100, 100, -86, 80)], lo_rows=3, seg=16, n=2.4, caps=(True, False)), "lining", tailbone, res=.3)
# belt, buckle, pouches, tools
def onbelt(a, z, e=0): th = a - math.pi / 2; c, s = math.cos(th), math.sin(th); k = sup(c, s, 2.4); return A([(float(wx(z)) + e) * c * k, (float(wf(z) if s < 0 else wb(z)) + e) * s * k, z]), unit((c, s, 0))
ba = np.linspace(-math.pi, math.pi, 28, endpoint=False)
bt = sweep([onbelt(a, 230 - 5 * math.cos(a), 2)[0] for a in ba], band(15, -3, 6), TR, up=lambda p: unit(p * [1, 1, 0]), closed=True, lo=26, arc=1); bt[0].push(nick(31, 1.2, 14)); add("belt", bt, "strap", "hips", res=1.0)
def frame_link(w, hh, bar, R_, at): p = outline([(-w, -hh), (w, -hh), (w, hh), (-w, hh)], min(w, hh) * .5, True, False, arc=2); p = np.c_[p, 0 * p[:, 0]]; return moved(sweep(p, [(-bar, -bar * .8), (bar, -bar * .8), (bar, bar * .8), (-bar, bar * .8)], bar * .38, up=(0, 0, 1), closed=True, smooth_=False, arc=1), R_, at)
bp, bn = onbelt(0, 225, 13); add("buckle", frame_link(26, 19, 6.5, frame(bn, (0, 0, 1)), bp), "trim", "hips")
def pouch(a, z, w, h, d):
    p, n = onbelt(a, z, 1 + d / 2); R_ = frame(n, (0, 0, 1)); q = block((w, h, d), 6, p, R_); q[0].push(lambda V, N: 1.4 * (pt.noise(V, 22, 33) - .5)); f = block((w + 5, h * .45, 7), 3, p + R_[:, 1] * h * .27 + n * d * .46, R_); return q, f, rivet(p + R_[:, 1] * h * .13 + n * (d * .46 + 3), n, 5, 4, seg=8)
po = [pouch(math.radians(128), 204, 40, 44, 24), pouch(math.radians(-126), 204, 40, 44, 24), pouch(math.radians(-94), 204, 34, 46, 22)]
add("pouches", group([p[0] for p in po]), "pouch", "hips", res=.95); add("flaps", group([p[1] for p in po]), "strap", "hips", res=.95); add("studs", group([p[2] for p in po]), "trim", "hips", res=.7)
def tool(a, z, L, R0, kind):
    p, n = onbelt(a, z, 12); d = unit(A([0, 0, -1.]) + .34 * n); h = limb([p + d * -4, p + d * -22, p + d * -40], [6, 7.5, 6], lo=4, seg=7); b = sweep([p + d * -2, p + d * L * .5, p + d * L], [(-R0, -2.4), (R0, -2.4), (R0, 2.4), (-R0, 2.4)], 0, up=n, lo=3, arc=0, size=(lambda k: (1 - .55 * k, 1 - .5 * k)) if kind else (lambda k: (.55 + .45 * smooth(.4, .6, k), 1))); return h, b
tl = [tool(math.radians(150), 214, 52, 7, 1), tool(math.radians(163), 214, 60, 6, 0), tool(math.radians(-158), 214, 56, 8, 1), tool(math.radians(-144), 214, 48, 6, 0)]
add("tool_h", group([t[0] for t in tl]), "wood", "hips", res=.9); add("tool_b", group([t[1] for t in tl]), "steel", "hips", res=.9)
# the lamp on his left hip
LP, LN = onbelt(math.radians(98), 168, 18); lamp = [turned([(0, 34), (8, 33), (10, 26), (19, 20), (20, 15), (15, 14), (0, 14)], [0, 2, 3, 3, 2, 0, 0], LP, (0, 0, 1), seg=12, arc=1), turned([(0, -26), (18, -26), (20, -22), (18, -17), (0, -17)], [0, 2, 2, 1, 0], LP, (0, 0, 1), seg=12, arc=1)] + [limb([LP + [17 * math.cos(t), 17 * math.sin(t), 16], LP + [18.5 * math.cos(t), 18.5 * math.sin(t), -2], LP + [17 * math.cos(t), 17 * math.sin(t), -19]], [2.6] * 3, lo=3, seg=5, round_=(False, False)) for t in np.arange(5) / 5 * math.tau] + [frame_link(8, 10, 2.8, frame(LN, (0, 0, 1)), LP + [0, 0, 42]) , limb([LP + [0, 0, 48], LP - LN * 16 + [0, 0, 56], LP - LN * 44 + [0, 0, 60]], [3, 3, 3], lo=2, seg=5)]
add("lamp", group(lamp), "trim", "sk_l", res=.9); add("lampglass", turned([(0, -17), (13, -17), (15, -2), (13, 14), (0, 14)], [0, 2, 8, 2, 0], LP, (0, 0, 1), seg=12, arc=1), "glass", "sk_l", res=.8, noao=True)

# ------------------------------------------------------------------ scarf and shoulders
c = Clay(7)
for i, (r, z, w) in enumerate(((52, 458, 13), (50, 470, 12))): q = [(r * math.cos(t) * 1.02, 4 + r * math.sin(t), z + 4 * math.sin(t * 2 + i) - (12 if i == 0 else 6) * max(0, -math.sin(t)) ** 2) for t in np.linspace(0, math.tau, 17)]; c.line(q, [w] * 17, k=5)
c.ball((8, -58, 446), (15, 12, 13)); c.line([(4, -62, 442), (-8, -76, 416), (-14, -82, 392)], [9, 13, 9], k=6); c.line([(12, -62, 442), (22, -78, 420), (30, -84, 402)], [8, 12, 8], k=6)
sc = clay(c, 620, 2.4); sc[0].push(lambda V, N: 1.3 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 9 + V[:, 2] * .22) * smooth(440, 455, V[:, 2]) + .8 * (pt.noise(V, 14, 41, 2) - .5)); add("scarf", sc, "scarf", "chest", res=.9)
def pad(u, v):
    f_ = (u - .5) * 2; ph = f_ * math.radians(80) * (1 - .22 * smooth(.5, 1, v) * np.abs(f_) ** 2); x = 68 + 14 * np.abs(f_) ** 2.2 + (72 - 26 * np.abs(f_) ** 2.4) * np.sin(v * math.pi / 2) ** .9; k = np.clip((x - 58) / 92, 0, 1); rho = 60 * np.sqrt(np.maximum(1 - k ** 2.4, 0)) + 7; return np.stack([x, 14 + rho * np.sin(ph), 392 + rho * np.cos(ph) * 1.02], -1)
pd = shell(pad, 10, 7, 6, hi_n=(160, 100)); pd[0].push(lambda V, N: .9 * (pt.noise(V, 30, 43, 1) - .5) - 1.8 * np.exp(-((V[:, 0] - 108) / 1.6) ** 2)); two("pad", pd, "strap", "pad_l", res=1.0, sheet=50)
rmn = lambda p: unit((p - [66, 14, 392]) * [.75, 1, 1]); rm = [pad(A(u), A(1.)) + 2.5 * rmn(pad(A(u), A(1.))) for u in np.linspace(0, 1, 15)]; rr = sweep(rm, band(7, -4, 6), TR, up=rmn, lo=13, arc=1); rr[0].push(nick(44, 1.2, 10)); two("pad_rim", rr, "trim", "pad_l", res=1.0)
two("pad_rv", group([rivet(pad(A(u), A(.45)), rmn(pad(A(u), A(.45))), 6, 5, seg=8) for u in (.28, .5, .72)]), "trim", "pad_l", res=.8)

# ------------------------------------------------------------------ arms
S_, E_, W_ = AT["uarm_l"], AT["farm_l"], AT["hand_l"]; ad = unit(W_ - S_)
def rolls(V, N): q = (V - S_) @ ad + pt.noise(V, 60, 51, 1) * 10 - 5 + .22 * V[:, 1]; k = lambda c_, s: np.exp(-((q - c_) / s) ** 2); return 3.4 * k(66, 8) + 3.2 * k(44, 8) + 2.0 * k(20, 9) - 2.4 * k(55, 2.6) - 2.0 * k(32, 2.8)
arm = limb([S_ - [18, 0, -10], S_ + (E_ - S_) * .35 + [3, 0, 3], E_ + [1, 0, 2], E_ + (W_ - E_) * .22], [(43, 41), (42, 42), (37, 37), (36, 36)], lo=7, seg=12, sect_n=2.15); arm[0].push(rolls); add("sleeve_l", arm, "coat", blend("uarm_l", "farm_l", E_, W_ - S_, 22), res=.95)
arR = limb([S_ - [18, 0, -10], S_ + (E_ - S_) * .35 + [3, 0, 3], E_ + [1, 0, 2], E_ + (W_ - E_) * .5], [(43, 41), (42, 42), (38, 38), (36, 36)], lo=8, seg=12, sect_n=2.15); arR[0].push(rolls); sw = lambda V: [(n[:-2] + "_r", w) for n, w in blend("uarm_l", "farm_l", E_, W_ - S_, 22)(V * [-1, 1, 1])]; add("sleeve_r", mirrored(arR), "coat", sw, res=.8)
cd = unit(W_ - E_); CU = E_ + (W_ - E_) * .16
ro = group([turned([(28, -w), (39 + e, -w - 1), (43.5 + e, -w * .4), (43.5 + e, w * .4), (39 + e, w + 1), (28, w)], [1, 4, 4, 4, 4, 1], CU + cd * o, cd, seg=18, ring=True, arc=1) for o, e, w in ((0, 1, 10), (14, -1.5, 8))]); ro[0].push(lambda V, N: 1.2 * (pt.noise(V, 18, 53, 2) - .5)); add("roll_l", ro, "shirt", "farm_l", res=.95)
H0 = W_ + cd * 6; hd = unit((.16, -.05, -1.0)); hs = unit(np.cross(hd, (0, 1, 0))); fr = A([0., -1, 0]); hsp = H0 + hd * 41
c = Clay(8); c.line([CU + cd * 10, E_ + (W_ - E_) * .55, H0 - [2, 0, 4]], [28, 26.5, 21]); c.ball(H0 + hd * 28 + [2, 0, 0], (22, 31, 32), k=12); kn = [H0 + hd * 43 + fr * d + [5, 0, 0] for d in (23, 8, -8, -23)]
for i, k0 in enumerate(kn): L = (25, 29, 28, 22)[i]; p1 = k0 + hd * L * .75 + [3, 0, 0]; p2 = p1 + hd * L * .62 + [-9, 0, 0]; c.line([k0, p1], [11.8, 10.8], k=5); c.line([p1, p2, p2 + hd * 3 + [-14, 0, 0]], [10.8, 10, 8.8], k=4)
th0 = H0 + hd * 14 + fr * 23 + [-6, 0, 0]; c.line([th0, th0 + hd * 17 + fr * 11 + [-5, 0, 0], th0 + hd * 34 + fr * 11 + [-9, 0, 0]], [12.5, 11.5, 9.5], k=8)
hn = clay(c, 760, 2.1); hn[0].push(lambda V, N: .5 * (pt.noise(V, 22, 54, 1) - .5) + 1.7 * smooth(-3, 0, (V - H0) @ hd) * smooth(62, 59, (V - H0) @ hd)); add("hand_l", hn, "hand", lambda V: (lambda w, u: [("farm_l", 1 - w), ("hand_l", w * (1 - u)), ("fing_l", w * u)])(smooth(-6, 8, (V - W_) @ hd), smooth(-5, 9, (V - hsp) @ hd)), res=1.0)
add("wrist_l", turned([(18, -7), (27.5, -8), (29.5, -5), (29.5, 5), (27.5, 8), (18, 7)], [1, 2, 2, 2, 2, 1], H0 - cd * 4, cd, seg=14, ring=True, arc=1), "strap", "farm_l", res=.8)

# ------------------------------------------------------------------ legs
lg = limb([(72, 4, 215), (80, 4, 160), (88, 4, 116), (90, 6, 90)], [(46, 46), (43, 45), (36, 38), (33, 34)], lo=7, seg=11); lg[0].push(lambda V, N: 2.0 * np.sin(V[:, 2] * .16 + .04 * V[:, 0]) * smooth(150, 110, V[:, 2]) + 1.2 * (pt.noise(V, 24, 61) - .5)); two("leg", lg, "trouser", blend("thigh_l", "shin_l", (88, 0, 116), (0, 0, -1), 20), res=.6)
c = Clay(13); c.box((92, 18, 84), (38, 43, 78), 36); c.ball((99, -44, 24), (45, 44, 35)); c.box((97, 22, 34), (42, 50, 28), 26); c.also(lambda V, d: np.maximum(d, np.maximum(13 - V[:, 2], V[:, 2] - 104)))
ft = clay(c, 700, 2.0, 1); SEAM = [[(-34, 62), (-24, 50), (-20, 34), (-20, 14)], [(38, 104), (42, 60), (30, 42), (30, 14)]]
def seams(V, N): q = np.c_[V[:, 1:], 0 * V[:, 0]]; d = np.min([pt.line_dist(q, [(*p, 0) for p in l])[0] for l in SEAM], 0); return -2.4 * np.exp(-(d / 1.7) ** 2) + .8 * smooth(1.5, 6, d) + 2.2 * np.sin(V[:, 2] * .42 + V[:, 1] * .10) * smooth(44, 56, V[:, 2]) * smooth(86, 74, V[:, 2]) + .7 * (pt.noise(V, 26, 63, 1) - .5)
ft[0].push(seams)
def bootbone(V): w = smooth(48, 70, V[:, 2]); u = smooth(-14, 14, (V - [98, -40, 20]) @ A([0, -1., 0])); return [("shin_l", w), ("foot_l", (1 - w) * (1 - u)), ("toe_l", (1 - w) * u)]
two("boot", ft, "boot_", bootbone, res=1.0)
tp = turned([(30, -12), (42, -13), (45, -9), (45.5, 7), (42, 12), (34, 12), (30, 8)], [0, 3, 3, 3, 3, 2, 0], (92, 18, 101), (0, 0, 1), seg=18, squash=(1, 1.13), ring=True, arc=1); tp[0].push(nick(64, 1.2, 12)); two("boot_top", tp, "strap", "shin_l", res=.9)
two("boot_strap", group([sweep([(97 + 45 * math.cos(t), 8 + 50 * math.sin(t), 51 + 6 * math.sin(t)) for t in np.linspace(0, math.tau, 16, endpoint=False)], band(6, -4, 4), TR, up=lambda p: unit((p - [97, 8, 51]) * [1, 1, 0]), closed=True, lo=14, arc=0)]), "strap", blend("foot_l", "shin_l", (97, 8, 54), (0, 0, 1), 14), res=.8)
two("boot_bk", frame_link(9, 9, 3.4, frame((1, -.1, 0), (0, 0, 1)), (144, 4, 52)), "trim", blend("foot_l", "shin_l", (97, 8, 54), (0, 0, 1), 14), res=.8)
def sole(hi):
    n = 240 if hi else 20; a = np.arange(n) / n * math.tau; c_, s_ = np.cos(a), np.sin(a); k = sup(c_, s_, 2.6); rows = []
    for e, z in outline([(-45, 0), (-2, 0), (0, 3), (0, 14), (-2, 18), (-45, 18)], [0, 2, 2, 2, 2, 0], False, hi, arc=None if hi else 1): rows.append(np.stack([98 + (48 + e) * c_ * k, -8 + (84 + e) * s_ * k, np.full(n, z)], -1))
    return outward(skin(A(rows), cap=(True, True)))
so = pair(sole); so[0].push(lambda V, N: -2.6 * smooth(.80, .90, pt.noise(V * [1, 1, .4], 18, 65, 1)) * (V[:, 2] > 2)); two("sole", so, "sole_", blend("foot_l", "toe_l", (98, -40, 20), (0, -1, 0), 14), res=.8)

# ------------------------------------------------------------------ the pack: frame, stone, guard, crank, blades
SD = unit((0, .955, .295)); SC = A([0, 150., 354]); SU = unit(A([0, 0, 1.]) - SD * SD[2]); SX = np.cross(SU, SD); SR = 92; TH = 21
ps = [block((17, 17, 220), 4, (s * 44, 96, 352)) for s in (1, -1)] + [block((118, 15, 17), 4, (0, 98, z)) for z in (452, 262)]; [p[0].push(lambda V, N: 1.0 * (pt.noise(V * [1, 1, .1], 5, 71) - .5)) for p in ps]; add("posts", group(ps), "wood", "chest", res=.85); add("post_caps", group([block((22, 22, 13), 4, (s * 44, 96, 460)) for s in (1, -1)]), "trim", "chest", res=.8)
add("backpad", block((96, 22, 160), 9, (0, 84, 352)), "strap", "chest", res=.4)
st = turned([(0, -TH), (SR - 6, -TH), (SR, -TH + 6), (SR - 2.5, 0), (SR, TH - 6), (SR - 6, TH), (34, TH), (30, TH - 4), (0, TH - 4)], [0, 5, 5, 26, 5, 5, 4, 3, 0], SC, SD, SU, seg=40, arc=2)
def stonecut(V, N):
    q = V - SC; h = q @ SD; x, y = q @ SX, q @ SU; r = np.hypot(x, y); t = np.arctan2(y, x); f = h > TH - 8; o = 1.2 * (pt.noise(V, 30, 73, 3) - .5) + .7 * (pt.noise(V, 7, 74, 2) - .5) - .9 * np.exp(-((r - 58 - 3 * np.sin(t * 2)) / 2) ** 2) * f - .8 * np.exp(-((r - 75) / 1.6) ** 2) * f
    for a, d, w in ((.6, 7, .10), (2.3, 9, .13), (-1.2, 8, .11), (-2.4, 6, .08), (4.2, 5, .06)): o -= d * np.exp(-(((t - a + math.pi) % math.tau - math.pi) / w) ** 2) * smooth(SR - 15, SR - 3, r)
    return o - 2.6 * smooth(1.6, .3, stonecrack(V)) * f
CRK = [(-26, -22), (-40, -34), (-46, -52), (-62, -60), (-70, -72)]; CRK2 = [(-46, -52), (-40, -66), (-44, -78)]
def stonecrack(V):
    q = V - SC; Q = np.c_[q @ SX, q @ SU, 0 * V[:, 0]]; Q[:, :2] += (np.stack([pt.noise(V, 9, 76, 2), pt.noise(V, 9, 77, 2)], 1) - .5) * 7; f3 = lambda l: [(a, b, 0) for a, b in l]; d, s = pt.line_dist(Q, f3(CRK)); e, _ = pt.line_dist(Q, f3(CRK2)); return np.minimum(d - 1.2 * (1 - s * .4), e - .4)
st[0].push(stonecut); add("stone", st, "stone", "bell", res=1.35)
gd_ = lambda t, r: SC + SX * r * math.cos(t) + SU * r * math.sin(t)
ga = np.radians(np.linspace(-8, 188, 25)); gu = sweep([gd_(t, SR + 11) for t in ga], [(-TH - 7, -4), (TH + 7, -4), (TH + 9, -14), (TH + 13, -14), (TH + 13, 3), (TH + 9, 6), (-TH - 9, 6), (-TH - 13, 3), (-TH - 13, -14), (-TH - 9, -14)], [1, 1, 1, 1, 2, 2, 2, 2, 1, 1], up=lambda p: unit((p - SC) - np.outer((p - SC) @ SD, SD)), lo=19, arc=0); gu[0].push(nick(78, 1.8, 13)); add("guard", gu, "trim", "bell", res=1.1)
add("guard_rv", group([rivet(gd_(t, SR + 16.5) + SD * s * 14, unit(gd_(t, 1) - SC), 5.5, 4, seg=8) for t in np.radians([10, 38, 66, 114, 142, 170]) for s in (1,)] ), "trim", "bell", res=.8)
yk = sweep([gd_(math.pi / 2, SR + 10) + SD * (TH + 10), gd_(math.pi / 2, 60) + SD * (TH + 11), gd_(math.pi / 2, 20) + SD * (TH + 11), gd_(-math.pi / 2, 14) + SD * (TH + 11)], band(13, -5, 5), TR, up=SD, lo=5, arc=1); yk[0].push(nick(79, 1.4, 12)); add("yoke", yk, "bronze", "bell", res=1.0)
add("yoke_b", yoke2 := group([sweep([gd_(math.radians(a), SR + 11) + SD * (TH + 9), gd_(math.radians(a), 50) + SD * (TH + 9), gd_(math.radians(a), 10) + SD * (TH + 9)], band(9, -5, 4), TR, up=SD, lo=4, arc=0) for a in (-4, 184)]), "bronze", "bell", res=.95)
add("hub", turned([(0, 0), (33, 0), (33, TH + 13), (28, TH + 18), (19, TH + 19), (17, TH + 26), (0, TH + 26)], [0, 0, 3, 3, 2, 2, 0], SC, SD, SU, seg=20, arc=1), "trim", "bell", res=1.05); add("hub_rv", group([rivet(gd_(t, 25) + SD * (TH + 17.5), SD, 4.6, 4, seg=7) for t in np.arange(6) / 6 * math.tau]), "trim", "bell", res=.8)
CP = SC + SD * (TH + 31); ca = limb([CP + SU * 8, CP - SU * 10, CP - SU * 40, CP - SU * 62], [(11, 7), (12, 7.5), (9.5, 6.5), (11, 7)], lo=6, seg=8, up=SD, sect_n=2.6); ca[0].push(nick(81, 1.0, 9)); add("crank", group([ca, turned([(0, -8), (14, -8), (15, 0), (12, 9), (0, 10)], [0, 2, 3, 3, 0], CP, SD, seg=12, arc=1)]), "steel", "clap", res=1.0)
KP = CP - SU * 58; add("crank_grip", turned([(0, 4), (7.5, 4), (8, 8), (11, 14), (14.5, 30), (13, 44), (7, 50), (0, 51)], [0, 1, 2, 5, 9, 7, 5, 0], KP, unit(SD + SU * .12), seg=12, arc=1), "wood", "clap", res=1.0)
two("harness", sweep([(40, -83, 300), (52, -84, 360), (60, -64, 424), (62, -8, 463), (56, 52, 462), (47, 90, 436)], band(10.5, -3, 5), TR, up=lambda p: unit((p - [0, 4, 350]) * [.5, 1, .9]), lo=11, arc=1), "strap", "chest", res=.9)
two("harness_bk", group([frame_link(14, 12, 4.5, frame(unit((.25, -1, .25)), (0, 0, 1)), (55, -88, 372))]), "trim", "chest", res=.8)
two("sling", sweep([(48, 104, 448), (60, 122, 448), (70, 138, 436), (78, 150, 414)], band(8, -3, 4), TR, up=lambda p: unit((p - [0, 100, 330])), lo=5, arc=1), "strap", "bell", res=.8)
# blades waiting to be ground, in a leather quiver by his left shoulder
QB, QT = A([84, 100, 330.]), A([98, 112, 428.]); qd = unit(QT - QB); qu = turned([(0, 0), (19, 0), (22, 6), (25, 88), (28, 91), (28, 99), (24, 101), (20, 96), (0, 90)], [0, 4, 8, 2, 2, 2, 2, 2, 0], QB, qd, seg=14, squash=(1, .8), arc=1); qu[0].push(lambda V, N: 1.5 * (pt.noise(V, 18, 83, 2) - .5)); add("quiver", qu, "pouch", "chest", res=.95); add("quiver_b", group([turned([(18, h), (28 - (6 if h < 50 else 0), h), (28 - (6 if h < 50 else 0), h + 10), (18, h + 10)], [0, 2, 2, 0], QB, qd, seg=14, squash=(1, .8), ring=True, arc=0) for h in (16, 74)]), "strap", "chest", res=.7)
bl = []
for dx, dy, L, w, ln in ((-10, 2, 92, 11, -.10), (4, -4, 112, 9, .02), (13, 6, 78, 13, .22)):
    p = QT + frame(qd, (0, 1, 0)) @ A([0, dy, -8.]) + [dx, 0, 0]; d = unit(qd + [ln, 0, 0]); bl.append(sweep([p, p + d * L * .4, p + d * L * .8, p + d * L + [w * .5, 0, 0]], [(-w, -2.6), (w * .7, -2.6), (w, 0), (w * .7, 2.6), (-w, 2.6)], 0, up=(0, 1, 0), lo=5, arc=0, size=lambda k: (1 if k < .7 else max(.10, 1 - ((k - .7) / .3) ** 1.6), 1)))
add("blades", group(bl), "steel", "chest", res=1.05)

# ------------------------------------------------------------------ paints
RED = dict(tones=[(44, 13, 12), (82, 25, 21), (118, 40, 32), (160, 66, 48)], edge=(214, 112, 78), dark=(26, 8, 9)); STRAP = dict(tones=[(40, 22, 15), (70, 40, 26), (100, 60, 38), (138, 88, 56)], edge=(196, 128, 82), dark=(24, 12, 8)); STEEL = dict(tones=[(44, 44, 50), (84, 86, 94), (128, 132, 140), (182, 186, 192)], edge=(240, 238, 230), dark=(22, 20, 24))
def hide(t, tones, edge, dark, gloss=.34, sc=1.0):
    """Old leather without the crazed net: broad soft tones, scuffs where it rubs, a fine grain only in the bumps."""
    big = pt.noise(t.p, 70 * sc, t.seed, 2); md = pt.noise(t.p, 17 * sc, t.seed + 1, 3); b = np.clip(t.broad, -1.2, 1.2); v = .44 + .20 * (big - .5) + .13 * (md - .5) + .18 * t.n[:, 2] + .24 * b; c = pt.ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = mats.shade(t, c, dark, .28)
    c = pt.mix(c, A(dark, float) * .55, np.clip(t.groove(.05, .30) * .85 + pt.smooth(.15, 1.0, -b) * .40, 0, 1)); sf = pt.smooth(.66, .86, pt.noise(t.p * [1, 1, .55], 12 * sc, t.seed + 4, 3)) * pt.smooth(.35, .7, big); e = np.clip(t.edge(.06, .26) * .72 + t.worn(.35, 1.3) * .28 + sf * .16, 0, 1) * pt.smooth(.2, .55, t.ao); c = pt.mix(c, A(edge, float), e)
    return c, lambda p: .55 * pt.noise(p, 5, t.seed + 2, 2) + .5 * pt.noise(p, 14, t.seed + 3, 1), gloss * (.75 + .5 * md) + .2 * e, 0 * v, 0 * v
def coatp(t): c, h, g, e, m = hide(t, **RED, gloss=.34); big = pt.noise(t.p, 60, 91, 2); return c * (.90 + .22 * big)[:, None], h, g, e, m
def tailp(t):
    c, h, g, e, m = coatp(t); a, z, v = tailat(t.p); ed = np.minimum(z, np.minimum(a - .035, 1 - a) * 420); out = pt.smooth(-.1, .3, (t.p[:, 0] * t.n[:, 0] + t.p[:, 1] * t.n[:, 1]) / np.hypot(t.p[:, 0], t.p[:, 1])); c = pt.mix(c, A([60., 34, 26]), (1 - out) * .85)
    c = pt.mix(c, c * .42, np.exp(-((ed - 12) / 1.6) ** 2) * out * .85); c = pt.mix(c, A([206., 128, 58]) * (.82 + .3 * t.n[:, 2:]), pt.smooth(5.2, 4.2, ed) * out * .9); c = pt.mix(c, c * .5, np.exp(-((ed - 5.4) / .8) ** 2) * out * .7); s = np.where(z < np.minimum(a, 1 - a) * 420, a * 480, t.p[:, 2]); c = pt.mix(c, A([226., 142, 84]), pt.smooth(.30, .20, np.abs((s / 12) % 1 - .5)) * np.exp(-((ed - 8.8) / 1.0) ** 2) * out * .6); return c, h, g, e, m
def stonep(t):
    q = t.p - SC; x, y, h_ = q @ SX, q @ SU, q @ SD; r = np.hypot(x, y); w = pt.noise(t.p, 46, 93, 3); sp = pt.noise(t.p, 5, 94, 2); rg = pt.noise(np.c_[r * 1.0, 0 * r, 0 * r + 3], 4.5, 95, 2); v = .50 + .34 * (w - .5) + .22 * (sp - .5) + .22 * (rg - .5) + .12 * t.n[:, 2] + .18 * np.clip(t.broad, -1, 1)
    c = pt.ramp(v, (0, (92, 80, 70)), (.35, (142, 126, 108)), (.65, (184, 166, 142)), (1, (224, 206, 178))).astype(float); c = mats.shade(t, c, (62, 46, 40), .24); c = pt.mix(c, A([112., 84, 66]), pt.smooth(.60, .85, pt.noise(t.p * [1, 1, .4], 34, 96, 2)) * .35); c = pt.mix(c, A([250., 232, 200]), t.edge(.08, .3) * .6)
    c = pt.mix(c, A([48., 36, 32]), t.groove(.06, .35) * .7); d = stonecrack(t.p); f = h_ > TH - 9; c = pt.mix(c, A([246., 226, 192]), pt.smooth(3.6, 2, d) * f * .4); c = pt.mix(c, A([34., 24, 22]), pt.smooth(1.6, .5, d) * f); c = pt.mix(c, A([206., 196, 186]), pt.smooth(SR - 8, SR - 2, r) * (np.abs(h_) < TH - 5) * .5); return c, lambda p: .9 * pt.noise(p, 5, 94, 2), .14 + .1 * sp, 0 * v, 0 * v
def skinp(t): c, h, g, e, m = mats.leather(t, [(92, 48, 34), (146, 84, 60), (186, 116, 84), (220, 152, 114)], (240, 176, 136), (60, 26, 20), grain=60, gloss=.22); nose = g3(t.p, HC + [0, -58, -10], (13, 14, 12)); return pt.mix(c, A([196., 88, 66]), nose * .5), None, g, e, m
def handp(t): c, h, g, e, m = skinp(t); k = (t.p - H0) @ hd; gl = pt.smooth(-3, -1, k) * pt.smooth(61, 59.5, k); l, _, gg, _, _ = hide(t, **STRAP); c = pt.mix(c, l, gl); c = pt.mix(c, c * .5, np.exp(-((k - 61) / 1.8) ** 2) * .7 + np.exp(-((k + 3) / 1.8) ** 2) * .7); return c, h, pt.mix(g[:, None], gg[:, None], gl)[:, 0], e, m
def hairp(t): f = pt.noise(t.p * [1, 1, .22], 3.6, 97, 2); v = .46 + .5 * (f - .5) + .24 * np.clip(t.broad, -1, 1) + .12 * t.n[:, 2]; c = pt.ramp(v, (0, (70, 62, 60)), (.35, (122, 112, 106)), (.65, (170, 160, 150)), (1, (220, 210, 196))).astype(float); return mats.shade(t, c, (46, 34, 32), .3), None, .2 + 0 * v, 0 * v, 0 * v
def scarfp(t): c, h, g, e, m = mats.cloth(t, [(110, 66, 22), (160, 104, 38), (202, 140, 60), (236, 180, 98)], (250, 206, 132), (66, 34, 14)); s = pt.smooth(.36, .28, np.abs((np.arctan2(t.p[:, 1], t.p[:, 0]) * 3.2 + t.p[:, 2] * .055) % 1 - .5)); return pt.mix(c, c * [.62, .40, .40], s * .55), h, g, e, m
def lensp(t): i = (t.p[:, 0] < 0).astype(int); a = mats.glass(t, GC[0], GD[0], 14); b = mats.glass(t, GC[1], GD[1], 14); return pt.mix(a[0], b[0], i), None, a[2], np.where(i, b[3], a[3]), a[4]
def lampp(t): z = (t.p[:, 2] - LP[2]) / 16; c = pt.ramp(np.abs(z + .2), (0, (255, 236, 130)), (.5, (255, 190, 40)), (1.1, (240, 104, 10))).astype(float); return c, None, .9 + 0 * z, .97 + 0 * z, 0 * z
def featherp(t): v = pt.noise(t.p @ A([[.3, .2, .9], [.8, .1, .3], [.2, .9, .2]]), 5, 98, 2); c = pt.ramp(.3 + .6 * v + .15 * t.n[:, 2], (0, (130, 46, 14)), (.5, (222, 104, 30)), (1, (255, 190, 90))).astype(float); return mats.shade(t, c, (70, 24, 10), .4), None, .2 + 0 * v, 0 * v, 0 * v
STL = lambda t: mats.metal(t, **STEEL, plate=26, gloss=.85, hammer=.35, patch=.45, vein=.3, trim=1.0)
HAT = lambda t: mats.cloth(t, [(24, 17, 17), (42, 30, 29), (62, 45, 42), (94, 70, 62)], (150, 110, 88), (14, 9, 9)); SHIRT = lambda t: mats.cloth(t, [(116, 98, 78), (164, 144, 116), (204, 184, 152), (236, 220, 190)], (252, 240, 214), (66, 48, 36))
TRO = lambda t: mats.cloth(t, [(30, 25, 24), (52, 43, 40), (76, 63, 57), (108, 92, 82)], (148, 124, 106), (18, 12, 12)); LTH = lambda t: hide(t, **STRAP, gloss=.38, sc=.7); PCH = lambda t: hide(t, [(66, 36, 19), (112, 64, 34), (152, 92, 50), (196, 130, 78)], (236, 170, 108), (38, 18, 10), gloss=.36, sc=.7); BOT = lambda t: hide(t, [(42, 24, 17), (76, 44, 29), (108, 66, 43), (150, 98, 64)], (212, 144, 94), (24, 12, 9), gloss=.46, sc=.8); SOL = lambda t: mats.leather(t, [(34, 22, 18), (58, 38, 30), (86, 58, 44), (120, 84, 62)], (178, 124, 84), (18, 10, 8), grain=14, gloss=.2)
_M = {"coat": coatp, "strap": LTH, "steel": STL, "stone": stonep, "skin": skinp, "hand": handp, "hair": hairp, "hat": HAT, "shirt": SHIRT, "scarf": scarfp, "trouser": TRO, "pouch": PCH, "boot_": BOT, "sole_": SOL, "feather": featherp, "lining": lambda t: hide(t, [(20, 10, 9), (34, 17, 14), (48, 25, 20), (66, 36, 28)], (90, 50, 38), (12, 6, 6), gloss=.1)}
PAINT = {p.name: _M[p.mat] for p in parts if p.mat in _M}; PAINT.update(tail_l=tailp, tail_r=tailp, lens=lensp, lampglass=lampp)

def CLIPS():
    import grinder_moves as m; return m.clips(BONES)

if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), sorted(((len(p.lo.F), p.name) for p in parts), reverse=True)[:16])
    look.GRAY.update({"steel": (.6, .62, .66), "stone": (.75, .7, .6), "strap": (.4, .26, .18), "coat": (.5, .18, .15), "hat": (.25, .2, .2), "wood": (.6, .35, .18), "scarf": (.8, .6, .3)})
    B = ((-250, -180, 0), (250, 260, 610)); look.sheet(parts, ["f", "l", "b"], "/root/w/tmp/gr1.png", box=B, px=600); look.sheet(parts, ["fq", "bl"], "/root/w/tmp/gr2.png", box=B, px=600)
