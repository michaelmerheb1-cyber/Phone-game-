"""The Cantor, the third keeper: a tall choir master in teal, a stand of organ pipes on his back, a wide round hat.
No sheet of his own; he wears the Bellkeeper's bones, so every move fits. x = his left, y = back, z = up, 288 to a meter."""
import math
import numpy as np
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
import paint as pt, mats
import grinder as G
from grinder import BONES, AT, SCALE, A, blend, g3, nick, sup, band, TR, frame_link, hide
parts = []
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
def two(name, pair_, mat, bone, **k):
    sw = lambda b: (b[:-2] + "_r" if b.endswith("_l") else b) if isinstance(b, str) else (lambda V: [(sw(n), w) for n, w in b(V * [-1, 1, 1])])
    r = mirrored(pair_); add(name + "_l", pair_, mat, bone, **k); add(name + "_r", r, mat, sw(bone), **k)
D = math.radians

# ------------------------------------------------------------------ head: a long face, a long pointed beard
HC = A([0, 0, 508.])
c = Clay(9); c.ball(HC, (40, 45, 52)); c.ball(HC + [0, -14, -26], (30, 34, 32)); c.line([HC + [0, -42, 12], HC + [0, -58, -10], HC + [0, -52, -14]], [6, 9, 7], k=7)
for s in (1, -1): c.ball(HC + [s * 40, 2, -4], (8, 12, 17), k=5); c.ball(HC + [s * 21, -36, -14], (11, 9, 9), k=9)
c.line([(0, 6, 440), (0, 4, 486)], [30, 30], k=10); add("face", clay(c, 480, 2.2), "skin", "head", res=.7)
c = Clay(9)
for s in (1, -1): c.line([HC + [s * 4, -50, -22], HC + [s * 20, -47, -28], HC + [s * 35, -34, -34]], [8, 10, 7], k=6); c.line([HC + [s * 34, -18, 2], HC + [s * 34, -26, -26], HC + [s * 20, -42, -46]], [8, 13, 14], k=9); c.line([HC + [s * 8, -47, 14], HC + [s * 22, -45, 19], HC + [s * 36, -33, 12]], [5, 7, 4], k=4)
c.line([HC + [0, -44, -44], HC + [0, -56, -72], HC + [2, -70, -106], HC + [8, -78, -132]], [21, 19, 12, 4], k=10)
bd = clay(c, 560, 2.0); bd[0].push(lambda V, N: 1.1 * np.sin(V[:, 0] * .75 + .05 * V[:, 2] + 2.4 * pt.noise(V, 30, 5, 1)) * smooth(HC[2] + 10, HC[2] - 20, V[:, 2])); add("beard", bd, "hair", "head", res=.85)
two("eye", turned([(6.5, -2), (5.5, 2.5), (0, 4)], [0, 2, 0], HC + [17, -40.5, 3], unit((.25, -1, 0)), seg=8, arc=0), "glass", "head", res=.5, noao=True)
c = Clay(8)
for i, x in enumerate((-34, -17, 0, 17, 34)): c.line([HC + [x * .9, 32 - abs(x) * .4, 18], HC + [x * 1.1, 44 - abs(x) * .5, -16], HC + [x * 1.15, 48 - abs(x) * .45, -46]], [15, 14, 7], k=7)
hr = clay(c, 300, 2.3); hr[0].push(lambda V, N: .9 * np.sin(V[:, 0] * .85 + 2 * pt.noise(V, 26, 5, 1))); add("hair", hr, "hair", "head", res=.7)
# the hat: a wide round plate of felt with a gold rim, a low crown and a long tassel
HT = rot("x", -5) @ rot("y", 4); HO = A([0, 6, 540.]); BR = 104
br = turned([(30, -6), (70, -8), (96, -5), (BR, 3), (BR - 1, 8), (94, 6), (70, 1), (44, 3), (30, 4)], [0, 14, 10, 3, 3, 8, 14, 4, 0], seg=34, ring=True, arc=1)
def wave(V): t = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]) / BR; return (4.0 * np.sin(t * 2 + .6) + 2.0 * np.sin(t * 3 + 2)) * r ** 3
for m in br: m.V[:, 2] += wave(m.V)
br[0].push(lambda V, N: 1.0 * (pt.noise(V, 22, 9, 2) - .5) - 1.4 * np.exp(-((np.hypot(V[:, 0], V[:, 1]) - 82) / 1.6) ** 2)); add("brim", moved(br, HT, HO), "felt", "head", res=1.15)
ta = np.arange(36) / 36 * math.tau; rp = np.stack([(BR - 1) * np.cos(ta), (BR - 1) * np.sin(ta), 5 + 0 * ta], 1); rp[:, 2] += wave(rp); rmh = sweep(rp, [(-6.5, -6), (6.5, -6), (6.5, 6), (-6.5, 6)], 3.4, up=(0, 0, 1), closed=True, lo=32, arc=0); add("hat_rim", moved(rmh, HT, HO), "gold", "head", res=1.05)
cr = turned([(56, 0), (58, 6), (57, 22), (50, 37), (30, 46), (0, 48)], [0, 5, 14, 16, 26, 0], seg=26, arc=2); cr[0].push(lambda V, N: -1.9 * np.exp(-((((np.arctan2(V[:, 1], V[:, 0]) / math.tau * 8) % 1 - .5) * np.hypot(V[:, 0], V[:, 1]) * .785) / 1.8) ** 2) * (V[:, 2] > 20) + .9 * (pt.noise(V, 24, 12, 2) - .5)); add("crown", moved(cr, HT, HO), "felt", "head", res=1.15)
hb = turned([(52, 2), (61, 3), (62.5, 6), (62.5, 15), (61, 18), (52, 19)], [0, 2, 2, 2, 2, 0], seg=26, ring=True, arc=1); hb[0].push(nick(15, 1.2, 10)); add("hatband", moved(hb, HT, HO), "gold", "head", res=1.0)
add("hatbutton", moved(turned([(0, 44), (13, 45), (15, 50), (10, 57), (0, 60)], [0, 3, 4, 5, 0], seg=12, arc=1), HT, HO), "gold", "head", res=.9)
def tassel(at, L, r, d=(0, 0, -1.), mat="tass", n="tassel", bone="head"):
    at, d = A(at, float), unit(d); k = turned([(0, -4), (r * .55, -3), (r * .8, 4), (r * .62, 10), (0, 12)], [0, 2, 3, 2, 0], at, d, seg=9, arc=1); s = turned([(r * .5, 9), (r * .72, 14), (r * .86, L * .5), (r, L), (0, L - 2)], [0, 4, 8, 1, 0], at, d, seg=10, arc=1); fr = frame(d, (0, 1, 0))
    s[0].push(lambda V, N: 1.3 * np.sin(np.arctan2((V - at) @ fr[:, 1], (V - at) @ fr[:, 0]) * 13) * (np.linalg.norm(np.cross(V - at, d), axis=1) > r * .4)); add(n + "_k", k, "gold", bone, res=.8); add(n + "_s", s, mat, bone, res=.9)
hp = [HO + HT @ A(p, float) for p in ((0, 0, 58), (-30, 34, 48), (-52, 60, 22), (-66, 78, 12), (-74, 88, 0))]; add("hatcord", sweep(hp[:-1] + [HO + HT @ A([-75, 94, 10.]), HO + HT @ A([-80, 101, -6.])], [(-3.6, -3.6), (3.6, -3.6), (3.6, 3.6), (-3.6, 3.6)], 2.5, up=(0, 0, 1), lo=8, arc=0), "gold", "head", res=.8); tassel(HO + HT @ A([-81, 102, -10.]), 46, 11, (-.05, .10, -1), n="hattassel")

# ------------------------------------------------------------------ robe
def skew(V, N):
    a = np.arctan2(V[:, 1], V[:, 0]); return 1.9 * np.sin(a * 9 + .5 * np.sin(V[:, 2] * .03)) * smooth(400, 250, V[:, 2]) + 1.2 * (pt.noise(V, 50, 21, 1) - .5)
CB = lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(215, 290, V[:, 2]))
ROWS = [(214, -101, 101, -90, 88), (246, -92, 92, -84, 82), (290, -88, 88, -77, 76), (350, -95, 95, -78, 80), (404, -97, 97, -70, 82), (440, -88, 88, -58, 74), (462, -66, 66, -44, 60), (476, -42, 42, -34, 46)]
body = bodyform(ROWS, lo_rows=8, seg=18, n=2.35); body[0].push(skew); add("robe", body, "teal", CB, res=.85)
fy = PchipInterpolator([r[0] for r in ROWS], [-r[3] for r in ROWS]); hx = PchipInterpolator([r[0] for r in ROWS], [r[2] for r in ROWS])
wx = PchipInterpolator([70, 120, 175, 218, 236], [176, 164, 142, 112, 96]); wf = PchipInterpolator([70, 120, 175, 218, 236], [138, 126, 110, 95, 88]); wb = PchipInterpolator([70, 120, 175, 218, 236], [146, 132, 112, 93, 86])
def hemz(a): return 112 - 34 * smooth(.35, .95, a) + 2.0 * np.sin(a * 17) + 10 * smooth(.08, 0, a) + 9 * smooth(.94, 1, a)
def skirtat(V):
    zz = np.clip(V[:, 2], 70, 236); y = V[:, 1]; th = np.arctan2(y / np.where(y < 0, wf(zz), wb(zz)), np.abs(V[:, 0]) / wx(zz)); a = np.clip(th / math.pi + .5, 0, 1); return a, V[:, 2] - hemz(a), np.clip((232 - V[:, 2]) / 150, 0, 1)
def onskirt(a, z, e=0.0, sg=1):
    th = -math.pi / 2 + a * math.pi; c, s = np.cos(th), np.sin(th); k = sup(c, s, 2.4); zz = np.clip(z, 70, 236); v = np.clip((236 - z) / 150, 0, 1); f = v ** 1.3 * (10 * np.sin(a * math.tau * 4.0 + .6) + 2.5 * np.sin(a * math.tau * 9.3)) + e; return np.stack([sg * (wx(zz) + f) * c * k, (np.where(s < 0, wf(zz), wb(zz)) + f) * s * k, z + 0 * a], -1)
def skirt(sg):
    def fn(u, v): a = .012 + .981 * u; z = 236 + (hemz(a) - 236) * v; return onskirt(a, z, 0, sg)
    return fn
skb = G.tailbone
def skirtsculpt(V, N):
    a, h, v = skirtat(V); out = (V[:, 0] * N[:, 0] + V[:, 1] * N[:, 1]) > 0; e = np.minimum(h, np.minimum(a - .012, .993 - a) * 460); o = 2.2 * smooth(21, 19, e) - 1.6 * np.exp(-((e - 21.5) / 1.5) ** 2) - 1.2 * np.exp(-((e - 5) / 1.2) ** 2)
    for i in range(9): c_ = .09 + i * .103; o -= 2.8 * np.exp(-((a - c_ - .008 * np.sin(v * 5 + i)) / (.008 + .010 * v)) ** 2) * smooth(.12, .7, v) * (e > 20)
    return o * out + .7 * (pt.noise(V, 40, 24, 1) - .5)
for s, n in ((1, "l"), (-1, "r")): f = shell(skirt(s), 30, 8, 6, hi_n=(460, 150)); f[0].push(skirtsculpt); add("skirt_" + n, f, "teal", skb, res=.95, sheet=50)
add("lining", bodyform([(132, -148, 148, -112, 112), (170, -134, 134, -100, 98), (222, -100, 100, -84, 80)], lo_rows=3, seg=16, n=2.4, caps=(True, False)), "lining", skb, res=.3)
# the sash with its knot and two long ends behind
def onbelt(a, z, e=0): th = a - math.pi / 2; c, s = math.cos(th), math.sin(th); k = sup(c, s, 2.4); return A([(float(wx(z)) + e) * c * k, (float(wf(z) if s < 0 else wb(z)) + e) * s * k, z]), unit((c, s, 0))
ba = np.linspace(-math.pi, math.pi, 26, endpoint=False); sa = sweep([onbelt(a, 229, 3)[0] for a in ba], band(20, -4, 7), TR, up=lambda p: unit(p * [1, 1, 0]), closed=True, lo=24, arc=1)
sa[0].push(lambda V, N: 1.7 * np.sin(V[:, 2] * .55 + 1.6 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 5)) + .6 * (pt.noise(V, 20, 31) - .5)); add("sash", sa, "cream", "hips", res=1.0)
c = Clay(7); c.ball((0, 100, 229), (19, 13, 17)); c.line([(6, 101, 233), (40, 101, 246), (52, 96, 232), (30, 101, 222), (6, 102, 226)], [8, 11, 10, 9, 7], k=5); c.line([(-6, 101, 233), (-38, 101, 247), (-50, 96, 233), (-29, 101, 223), (-6, 102, 226)], [8, 11, 10, 9, 7], k=5); kn_ = clay(c, 420, 2.0); kn_[0].push(lambda V, N: .9 * np.sin(V[:, 0] * .5 + V[:, 2] * .35)); add("knot", kn_, "cream", "hips", res=.95)
def sashend(a0, w, z1, tilt):
    def fn(u, v): z = 226 + (z1 - 226) * v; a = a0 + tilt * v + (u - .5) * w * (.62 + .5 * v); return onskirt(a, z, 15 + 3 * np.sin(v * 9 + u * 2) * v)
    return fn
def ends(sg, a0, z1): f = shell(sashend(a0, .100, z1, -.034), 6, 9, 4, hi_n=(60, 170)); return f if sg > 0 else mirrored(f)
for n, sg, z1 in (("l", 1, 96), ("r", -1, 118)):
    f = ends(sg, .938, z1); f[0].push(lambda V, N: .8 * np.sin(V[:, 0] * .7 + V[:, 2] * .03)); add("sash_" + n, f, "sashend", skb, res=1.1, sheet=40)
SZ1 = dict(l=96, r=118)
# the stole: from the neck down his front, over the belt, to the knee
def stole(u, v):
    z = 452 + (142 - 452) * v; x = 24 + 10 * smooth(0, .35, v) + 30 * u + 8 * v; up = z > 236; zz = np.clip(z, 215, 476); yb = -fy(zz) * np.sqrt(np.clip(1 - (x / hx(zz)) ** 2.35, .05, 1)) ** (2 / 2.35)
    q = np.clip(z, 70, 236); f = np.clip((236 - z) / 150, 0, 1) ** 1.3 * 8; ys = -(wf(q) + f) * (np.clip(1 - (x / (wx(q) + f)) ** 2.4, .05, 1)) ** (1 / 2.4); y = np.where(up, yb, np.minimum(ys, yb * (z > 215))); y = y - 7 - 9 * np.exp(-((z - 229) / 20) ** 2); return np.stack([x, y, z], -1)
def stolebone(V): t = smooth(231, 176, V[:, 2]); w = smooth(215, 290, V[:, 2]); return [("hips", (1 - t) * (1 - w)), ("chest", w)] + [(n, t * k) for n, k in (("sk_fl", .82), ("sk_l", .18))]
sl = shell(stole, 5, 18, 4.5, hi_n=(50, 300)); sl[0].push(lambda V, N: .7 * (pt.noise(V, 26, 41) - .5)); two("stole", sl, "stole", stolebone, res=1.05, sheet=50)
two("fringe", group([limb([stole(A(u), A(1.)) + [0, 1, 3], stole(A(u), A(1.)) + [0, 0, -8], stole(A(u), A(1.)) + [0, 0, -19]], [2.6, 3.4, 3.6], lo=2, seg=5, round_=(False, False)) for u in (.10, .30, .5, .70, .90)]), "gold", stolebone, res=.7)
# scrolls of music on his belt, one with a seal
def scroll(a, z, L, r, lean, n):
    p, o = onbelt(a, z, 14 + r); t = unit(np.cross((0, 0, 1), o)); d = unit(t * math.cos(lean) + A([0, 0, 1.]) * math.sin(lean)); q = turned([(0, -L), (r * .7, -L), (r, -L), (r * .97, 0), (r, L), (r * .7, L), (r * .62, L - 4), (0, L - 4)], [0, 0, 2, 20, 2, 1, 0, 0], p, d, seg=12, arc=1); fr = frame(d, o)
    q[0].push(lambda V, N: 1.5 * smooth(.2, 0, np.abs(((np.arctan2((V - p) @ fr[:, 1], (V - p) @ fr[:, 0]) + 2.2) / 1.0))) + .6 * (pt.noise(V, 14, 47) - .5)); b = turned([(r - 2, -7), (r + 3, -6), (r + 3, 6), (r - 2, 7)], [0, 2, 2, 0], p, d, seg=12, ring=True, arc=0)
    return q, b, turned([(0, 0), (8, 0), (9, 2), (7, 5), (0, 5)], [0, 1, 2, 2, 0], p + o * (r + 2), o, seg=9, arc=0)
sc_ = [scroll(D(118), 212, 40, 12, .35, 0), scroll(D(131), 194, 34, 10, .2, 1), scroll(D(-122), 208, 40, 12, -.3, 2)]
add("scrolls", group([s[0] for s in sc_]), "paper", "hips", res=1.0); add("scrollband", group([s[1] for s in sc_]), "leath", "hips", res=.8); add("seals", group([s[2] for s in sc_]), "seal", "hips", res=.8)

# ------------------------------------------------------------------ shoulder cape and standing collar
from crowdkit import drape
def chem(a): return 11 * np.abs(np.sin(a * 6)) ** .7 - 10 + 10 * np.clip(np.sin(a), 0, 1) - 12 * np.abs(np.cos(a)) ** 3
CR_ = [(338, -184, 184, -98, 116), (366, -180, 180, -96, 114), (398, -162, 162, -90, 108), (426, -128, 128, -76, 96), (448, -90, 90, -60, 80), (464, -60, 60, -42, 58)]
FO = lambda a, z: .022 * np.sin(a * 12 + .4) * smooth(440, 360, z)
cp = drape(CR_, chem, 34, 8, 7, D(-90 + 27), D(270 - 27), folds=FO, hi_n=(560, 150))
def capeat(V): a = np.arctan2((V[:, 1] - 8) / 105, V[:, 0] / 160); return a, V[:, 2] - (338 - chem(a))
def capesculpt(V, N):
    a, h = capeat(V); o = -1.5 * np.exp(-((h - 17) / 1.5) ** 2) + 1.8 * smooth(17, 15, h); return o * (N[:, 2] > -.4) + .8 * (pt.noise(V, 34, 43, 1) - .5)
cp[0].push(capesculpt)
def capebone(V): w = smooth(66, 132, np.abs(V[:, 0])) * smooth(452, 420, V[:, 2]); l = V[:, 0] > 0; k = .55; return [("chest", 1 - w), ("pad_l", w * l * k), ("pad_r", w * ~l * k), ("uarm_l", w * l * (1 - k)), ("uarm_r", w * ~l * (1 - k))]
add("cape", cp, "cream", capebone, res=1.1, sheet=50)
def collar(u, v): t = D(-60) + D(300) * u; r = 46 + 17 * v; z = 452 + (40 + 8 * np.clip(np.sin(t), 0, 1)) * v - 8 * (1 - np.clip(np.sin(t) + .7, 0, 1)); return np.stack([r * np.cos(t) * 1.03, 7 + r * np.sin(t) * 1.03, z], -1)
add("collar", shell(collar, 20, 4, 6, (260, 50)), "teal", "chest", res=1.0, sheet=60); cl = [collar(A(u), A(1.)) for u in np.linspace(0, 1, 19)]; add("collar_rim", sweep(cl, [(-4.5, -4.5), (4.5, -4.5), (4.5, 4.5), (-4.5, 4.5)], 2.6, up=(0, 0, 1), lo=18, arc=0), "gold", "chest", res=.9)
two("clasp", turned([(0, 0), (12, 0), (14, 3), (12, 7), (7, 8), (5, 11), (0, 12)], [0, 2, 3, 2, 1, 2, 0], (47, -72, 428), (.25, -1, .3), seg=14, arc=1), "gold", "chest", res=.9)
ch_ = [(47, -80, 426), (24, -88, 412), (0, -92, 407), (-24, -88, 412), (-47, -80, 426)]; add("chain", sweep(ch_, [(-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)], 2, up=(0, -1, 0), lo=8, arc=0), "gold", "chest", res=.8)

# ------------------------------------------------------------------ arms: wide sleeves, pale gloves
S_, E_, W_ = AT["uarm_l"], AT["farm_l"], AT["hand_l"]; ad = unit(W_ - S_); cd = unit(W_ - E_)
def rolls(V, N): q = (V - S_) @ ad + pt.noise(V, 60, 51, 1) * 10 - 5 + .22 * V[:, 1]; k = lambda c_, s: np.exp(-((q - c_) / s) ** 2); return 2.8 * k(70, 9) + 2.6 * k(44, 9) - 2.2 * k(57, 2.8) - 1.8 * k(32, 2.8)
arm = limb([S_ - [18, 0, -10], S_ + (E_ - S_) * .4 + [2, 0, 2], E_ + [0, 0, 2], E_ + (W_ - E_) * .5], [(41, 40), (41, 41), (37, 38), (34, 36)], lo=7, seg=11, sect_n=2.15); arm[0].push(rolls); two("sleeve", arm, "teal", blend("uarm_l", "farm_l", E_, W_ - S_, 22), res=.8)
SB = E_ + cd * 2; fr_ = frame(cd, (0, 1, 0)); bs = turned([(30, -6), (38, 0), (43, 22), (55, 50), (67, 72), (66, 76), (61, 74), (48, 50), (38, 26), (0, 22)], [0, 8, 30, 30, 2, 2, 2, 30, 6, 0], SB, cd, (0, 1, 0), seg=20, squash=(.88, 1.14), arc=1)
def bs_(V, N): q = V - SB; t = np.arctan2(q @ fr_[:, 1], q @ fr_[:, 0]); h = q @ cd; return 2.2 * np.sin(t * 8) * smooth(10, 60, h) - 1.4 * np.exp(-((h - 57) / 1.5) ** 2)
bs[0].push(bs_); add("bellsleeve", bs, "bellsl", "farm_l", res=1.05); add("sleeve_rim", turned([(63, 69), (69, 69), (71, 72), (70, 78), (64, 79)], [1, 2, 2, 2, 1], SB, cd, (0, 1, 0), seg=20, squash=(.88, 1.14), ring=True, arc=0), "gold", "farm_l", res=.95)
KEEP = {"hand_l": "glove_", "wrist_l": "gold", "leg_l": "trouser", "leg_r": "trouser", "boot_l": "boot_", "boot_r": "boot_", "sole_l": "sole_", "sole_r": "sole_"}
for p in G.parts:
    if p.name in KEEP: p.mat = KEEP[p.name]; parts.append(p)

# ------------------------------------------------------------------ the organ on his back
OC = A([0, 150., 306]); OT = rot("x", -7)
def ob(size, r, at, seg=2): return moved(block(size, r, (0, 0, 0)), OT, OC + OT @ A(at, float))
ch = ob((206, 58, 50), 6, (0, 0, 0)); add("chest_", ch, "wood", "bell", res=1.1); add("ledges", group([ob((222, 70, 11), 4, (0, 0, 29)), ob((218, 66, 9), 3.5, (0, 0, -27))]), "gold", "bell", res=1.0)
def rosette(V, N): return 0 * V[:, 0]
add("panel", group([frame_link(38, 14, 3.6, OT @ frame((0, 1, 0), (0, 0, 1)), OC + OT @ A([s * 54, 30, 0.])) for s in (1, -1)]), "gold", "bell", res=.95); add("gem_ring", turned([(9, -3), (16, -3), (17, 2), (14, 6), (10, 6), (9, 3)], [0, 1, 2, 2, 1, 1], OC + OT @ A([0, 30, 0.]), OT @ A([0, 1., 0]), seg=14, ring=True, arc=1), "gold", "bell", res=.9); GP = OC + OT @ A([0, 30, 0.]); GDn = OT @ A([0, 1., 0]); add("gem", turned([(10, 0), (9, 4), (5, 7), (0, 8)], [0, 2, 3, 0], GP, GDn, seg=10, arc=1), "glass", "bell", res=.8, noao=True)
PIP = []
for i in range(-3, 4):
    j = abs(i); r = 13.2 + .9 * j; x = i * 28.6; top = (112, 152, 206, 268)[j]; d = unit(OT @ A([math.tan(D(5.0 * i * 1.0)), 0, 1.])); PIP.append((OC + OT @ A([x, 4 - 2.0 * j, 32.]), d, r, top, 34 + 9 * j))
def pipe(b, d, r, H, mz):
    q = turned([(0, 0), (6, 0), (r, 24), (r, H - 7), (r + 2.4, H - 6), (r + 2.4, H), (r - 2.2, H), (r - 3, H - 5), (r - 3, H - 22), (0, H - 24)], [0, 1, 4, .5, 1, 1, 1, 1, 2, 0], b, d, (0, 1, 0), seg=13, arc=0); R_ = frame(d, (0, 1, 0))
    def f(V, N):
        w = V - b; h = w @ d; x = w @ R_[:, 0]; y = w @ R_[:, 1]; back = smooth(.15, .5, y / r); tri = smooth(0, 3, (h - mz)) * smooth(34, 26, (h - mz) + np.abs(x) * 2.0); lo = smooth(0, -3, h - mz + 4) * smooth(-20, -14, h - mz - np.abs(x) * .7 * -1); return back * (-3.0 * tri * smooth(r, r * .3, np.abs(x)) - 1.6 * lo - 6.5 * smooth(4.2, 3.0, np.abs(h - mz + 2)) * smooth(r * .85, r * .7, np.abs(x)))
    q[0].push(f); return q
add("pipes", group([pipe(*p) for p in PIP]), "pipe", "bell", res=1.35)
def brace(z0, out, js):      # a gold stay across the pipes, following their fan
    pts = []
    for i in js: b, d, r, H, m = PIP[i + 3]; pts.append(b + d * (z0 + 7 * abs(i)) + OT @ A([0, out * (r + 2.5), 0.]))
    pts = [pts[0] + (pts[0] - pts[1]) * .55] + pts + [pts[-1] + (pts[-1] - pts[-2]) * .55]; return sweep(pts, band(6.5, -3, 4), TR, up=OT @ A([0, float(out), 0]), lo=11, arc=0)
add("stay", group([brace(78, 1, range(-3, 4)), brace(78, -1, range(-3, 4))]), "gold", "bell", res=.95); add("stay_rv", group([rivet(PIP[i + 3][0] + PIP[i + 3][1] * (78 + 7 * abs(i)) + OT @ A([0, PIP[i + 3][2] + 6., 0.]), OT @ A([0, 1., 0]), 4.4, 4, seg=7) for i in range(-3, 4)]), "gold", "bell", res=.7)
add("backpad", block((130, 46, 96), 10, (0, 100, 318)), "leath", "chest", res=.4)
for s, n in ((1, "a"), (-1, "b")): tassel(OC + OT @ A([s * 92., 12, -34]), 50, 12, (0, .05, -1), n="ot" + n, bone="bell")
add("clapcord", limb([(0, 158, 276), (0, 160, 262), (0, 160, 250)], [3.6] * 3, lo=2, seg=6), "gold", "clap", res=.7); tassel((0, 160, 248), 66, 16, n="clap", bone="clap")
two("harness", sweep([(66, -86, 372), (70, -84, 400), (74, -66, 438), (74, -20, 462), (70, 30, 466), (62, 82, 452), (54, 116, 424)], band(9, -3, 5), TR, up=lambda p: unit((p - [0, 4, 350]) * [.5, 1, .9]), lo=11, arc=1), "leath", "chest", res=.9)

# ------------------------------------------------------------------ paints
TEAL = [(10, 40, 40), (18, 72, 68), (30, 104, 95), (62, 146, 130)]; CREAM = [(120, 96, 68), (178, 154, 116), (220, 200, 160), (248, 236, 206)]; GOLD = dict(tones=[(116, 60, 14), (184, 110, 30), (234, 162, 58), (255, 210, 112)], edge=(255, 220, 132), dark=(60, 27, 6))
def soften(t, k=.62): t.ao = k + (1 - k) * t.ao; t.near = k + (1 - k) * t.near; return t
def teal(t): c, h, g, e, m = mats.cloth(t, TEAL, (128, 196, 172), (6, 24, 28)); return c, h, g, e, m
GLD = lambda t: mats.metal(t, **GOLD, plate=20, gloss=.86, hammer=.35, patch=.45, vein=.3, trim=1.0); CRM = lambda t: mats.cloth(t, CREAM, (255, 248, 224), (74, 50, 36))
def goldc(t, k=1.0): b = pt.noise(t.p, 7, t.seed + 70, 2); c = pt.ramp(.40 + .5 * (b - .5) + .22 * t.n[:, 2] + .2 * np.clip(t.broad, -1, 1), *zip((0, .35, .65, 1), GOLD["tones"])).astype(float); return mats.shade(t, c, GOLD["dark"], .35)
def capep(t):
    c, h, g, e, m = CRM(t); a, z = capeat(t.p); out = pt.smooth(-.35, -.1, t.n[:, 2]); gc = goldc(t); b = pt.smooth(17.2, 16, z) * out; c = pt.mix(c, gc, b); c = pt.mix(c, A([24., 84, 78]), np.exp(-((z - 24) / 2.2) ** 2) * out * .9); c = pt.mix(c, c * .5, np.exp(-((z - 17.6) / 1.2) ** 2) * out * .8)
    q = np.abs(((a * 160 / 40) % 1) - .5) * 40; dm = pt.smooth(9.5, 8, q * 1.15 + np.abs(z - 46)); c = pt.mix(c, gc, dm * out * .95); c = pt.mix(c, A([24., 84, 78]), pt.smooth(3.6, 2.6, q * 1.15 + np.abs(z - 46)) * out); return c, h, g + .5 * np.maximum(b, dm), e, m
def skirtp(t):
    c, h, g, e, m = teal(t); a, z, v = skirtat(t.p); ed = np.minimum(z, np.minimum(a - .012, .993 - a) * 460); out = pt.smooth(-.1, .3, (t.p[:, 0] * t.n[:, 0] + t.p[:, 1] * t.n[:, 1]) / np.hypot(t.p[:, 0], t.p[:, 1])); c = pt.mix(c, A([18., 46, 46]), (1 - out) * .8)
    b = pt.smooth(20.5, 19.5, z) * out; cr = CRM(t)[0]; c = pt.mix(c, cr, b); gl = np.maximum(pt.smooth(5.5, 4.5, ed), np.exp(-((z - 20) / 2.4) ** 2) * (z < 30)) * out; c = pt.mix(c, goldc(t), gl); s = np.abs((a * 460 / 26) % 1 - .5) * 26; c = pt.mix(c, A([24., 84, 78]), pt.smooth(5.4, 4.2, s + np.abs(z - 12.5)) * b * .95); return c, h, g + .4 * gl, e, m
def sashp(t):
    c, h, g, e, m = CRM(t); z1 = np.where(t.p[:, 0] > 0, 96, 118); z = t.p[:, 2] - z1; gc = goldc(t); f = np.maximum(pt.smooth(15, 13.5, z), np.maximum(np.exp(-((z - 24) / 2.2) ** 2), np.exp(-((z - 31) / 1.6) ** 2))); c = pt.mix(c, gc, f); c = pt.mix(c, c * .5, pt.smooth(.12, .02, np.abs((t.p[:, 0] / 5) % 1 - .5) ) * pt.smooth(14, 12, z) * .8); return c, h, g + .35 * f, e, m
def stolep(t):
    c, h, g, e, m = CRM(t); x = np.abs(t.p[:, 0]); z = t.p[:, 2]; v = (452 - z) / 310; x0 = 24 + 10 * pt.smooth(0, .35, v) + 8 * v; u = (x - x0) / 30; gc = goldc(t); k = np.maximum(pt.smooth(.12, .09, np.minimum(u, 1 - u)), pt.smooth(3.5, 2.5, np.abs(z - 152))); q = np.abs(((z - 14) / 44) % 1 - .5) * 44; dm = pt.smooth(10, 8.8, q + np.abs(u - .5) * 30); c = pt.mix(c, gc, np.maximum(k, dm)); c = pt.mix(c, A([24., 84, 78]), pt.smooth(4.4, 3.4, q + np.abs(u - .5) * 30)); return c, h, g + .4 * np.maximum(k, dm), e, m
def bellsl(t):
    soften(t, .6); c, h, g, e, m = teal(t); q = t.p - SB; hh = q @ cd; r = q - np.outer(hh, cd); inn = (r * t.n).sum(1) < 0; cr = CRM(t)[0]; b = pt.smooth(56, 57.5, hh); c = pt.mix(c, cr, b * ~inn); c = pt.mix(c, cr * .45, 1. * inn); c = pt.mix(c, goldc(t), np.exp(-((hh - 56) / 2.2) ** 2) * ~inn); return c, h, g, e, m
PIPM = dict(tones=[(120, 58, 16), (196, 108, 34), (244, 158, 62), (255, 206, 112)], edge=(255, 222, 140), dark=(48, 20, 6))
def pipep(t):
    c, h, g, e, m = mats.metal(t, **PIPM, plate=34, gloss=.92, hammer=.22, patch=.35, vein=.2, trim=1.0, edge_k=.45); dk = np.zeros(len(c)); lip = np.zeros(len(c)); best = np.full(len(c), 1e9); hi = np.zeros(len(c))
    for b, d, r, H, mz in PIP:
        w = t.p - b; hh = w @ d; rr = np.linalg.norm(w - np.outer(hh, d), axis=1); near = rr < r + 6; near &= rr < best; best = np.where(near, rr, best); R_ = frame(d, (0, 1, 0)); x = w @ R_[:, 0]; y = w @ R_[:, 1]; bk = y > .15 * r; dk = np.where(near, np.maximum(pt.smooth(4.4, 3.2, np.abs(hh - mz + 2)) * pt.smooth(r * .9, r * .75, np.abs(x)) * bk, ((hh > H - 26) & (rr < r - 2.4)) * pt.smooth(H - 1, H - 10, hh)), dk); tri = np.abs((hh - mz) + np.abs(x) * 2.0 - 30); lip = np.where(near, (np.exp(-(tri / 1.6) ** 2) * (hh > mz) + np.exp(-((hh - mz - 3.5) / 1.4) ** 2) * (np.abs(x) < r * .85)) * bk, lip); hi = np.where(near, hh / H, hi)
    c = c * (.80 + .26 * pt.smooth(0, .5, hi))[:, None]; c = pt.mix(c, A([255., 232, 176]), np.clip(lip, 0, 1) * .75); c = pt.mix(c, A([22., 11, 6]), dk * .97); return c, h, g * (1 - dk), e, m
FEL = lambda t: mats.cloth(t, [(9, 32, 36), (16, 54, 56), (26, 80, 78), (52, 116, 106)], (110, 172, 154), (5, 18, 22)); PAP = lambda t: mats.cloth(t, [(150, 116, 72), (206, 174, 122), (238, 214, 164), (254, 240, 204)], (255, 248, 220), (84, 54, 30))
LTH = lambda t: hide(t, [(40, 22, 15), (70, 40, 26), (100, 60, 38), (138, 88, 56)], (196, 128, 82), (24, 12, 8), gloss=.38, sc=.7); WD = lambda t: mats.woods(t, [(52, 24, 14), (92, 46, 24), (130, 72, 38), (176, 108, 60)], (226, 154, 92), (30, 13, 7), axis=0, ring=6)
TAS = lambda t: mats.ropes(t, [(96, 36, 20), (158, 66, 32), (204, 100, 48), (240, 150, 82)], (252, 180, 110), (54, 18, 10)); SKN = lambda t: mats.leather(t, [(78, 44, 32), (124, 76, 54), (160, 104, 76), (198, 142, 108)], (226, 172, 134), (46, 22, 16), grain=9, gloss=.3)
_M = {"teal": teal, "gold": GLD, "cream": CRM, "felt": FEL, "paper": PAP, "leath": LTH, "wood": WD, "tass": TAS, "skin": SKN, "hair": G.hairp, "pipe": pipep, "stole": stolep, "sashend": sashp, "bellsl": bellsl, "seal": lambda t: mats.leather(t, [(82, 14, 12), (136, 26, 20), (176, 44, 32), (214, 84, 62)], (246, 140, 104), (40, 6, 6), grain=20, gloss=.6),
      "glove_": lambda t: mats.leather(t, CREAM, (255, 246, 220), (74, 50, 36), grain=16, gloss=.25), "trouser": lambda t: teal(soften(t, .5)), "boot_": lambda t: hide(t, [(40, 23, 17), (72, 42, 29), (104, 64, 43), (146, 96, 64)], (222, 158, 96), (22, 11, 8), gloss=.46, sc=.8), "sole_": G.SOL, "lining": lambda t: mats.cloth(t, [(6, 20, 22), (10, 32, 34), (16, 46, 46), (28, 66, 62)], (40, 84, 78), (4, 10, 12))}
PAINT = {p.name: _M[p.mat] for p in parts if p.mat in _M}; PAINT.update(sleeve_l=lambda t: teal(soften(t)), sleeve_r=lambda t: teal(soften(t)), cape=capep, skirt_l=skirtp, skirt_r=skirtp, gem=lambda t: mats.glass(t, GP, GDn, 10), eye_l=lambda t: mats.glass(t, HC + [17, -42, 3], (0, 1, 0), 6), eye_r=lambda t: mats.glass(t, HC + [-17, -42, 3], (0, 1, 0), 6))

def CLIPS():
    import cantor_moves as m; return m.clips(BONES)

if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), sorted(((len(p.lo.F), p.name) for p in parts), reverse=True)[:18])
    look.GRAY.update({"teal": (.12, .42, .38), "gold": (.9, .68, .32), "cream": (.86, .8, .66), "felt": (.1, .3, .3), "pipe": (.85, .62, .32), "stole": (.86, .8, .66), "sashend": (.86, .8, .66), "bellsl": (.12, .42, .38), "wood": (.5, .28, .15), "hair": (.8, .8, .78), "boot_": (.15, .3, .3), "tass": (.8, .4, .2), "paper": (.9, .8, .6)})
    B = ((-250, -180, 0), (250, 260, 640)); look.sheet(parts, ["f", "l", "b"], "/root/w/tmp/ca1.png", box=B, px=560, ao=6); look.sheet(parts, ["fq", "bl", "g"], "/root/w/tmp/ca2.png", box=B, px=560, ao=6)
