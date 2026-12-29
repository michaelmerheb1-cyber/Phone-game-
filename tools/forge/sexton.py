"""The Sexton, the keeper of the graves: the widest of them all, a slate greatcoat with a double cape, a battered wide hat,
an old headstone chained to his back over two crossed spades. He wears the Bellkeeper's bones, so every move fits.
x = his left, y = back, z = up, 288 to a meter. Boots, legs and hands start from the Grinder's."""
import math
import numpy as np
from shapes import *
from sdf import Clay, clay
from bake import Part
import paint as pt, mats, grinder as G
from crowdkit import drape
BONES, AT, SCALE, A = G.BONES, G.AT, G.SCALE, np.array
parts = []; F = -math.pi / 2; D2 = math.pi / 180
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
def two(name, pair_, mat, bone, **k):
    sw = lambda b: (b[:-2] + "_r" if b.endswith("_l") else b) if isinstance(b, str) else (lambda V: [(sw(n), w) for n, w in b(V * [-1, 1, 1])])
    r = mirrored(pair_); add(name + "_l", pair_, mat, bone, **k); add(name + "_r", r, mat, sw(bone), **k)
blend, g3, nick, sup, band, TR, frame_link = G.blend, G.g3, G.nick, G.sup, G.band, G.TR, G.frame_link

# ------------------------------------------------------------------ head: a long worn face, an iron gray beard, the hat
HC = A([0, -4, 519.])
c = Clay(9); c.ball(HC, (46, 48, 48)); c.ball(HC + [0, -14, -24], (38, 38, 30)); c.line([HC + [0, -46, 4], HC + [0, -57, -14]], [8, 11], k=7); c.ball(HC + [0, -40, 10], (34, 13, 8), k=6)
for s in (1, -1): c.ball(HC + [s * 46, 0, -4], (8, 12, 15), k=5); c.ball(HC + [s * 24, -38, -16], (12, 9, 11), k=9); c.ball(HC + [s * 19, -50, -1], (9, 7, 7), k=4, cut=True)
c.line([(0, 6, 440), (0, 0, 496)], [38, 37], k=10); add("face", clay(c, 460, 2.3), "skin", "head", res=.65)
add("eyes", group([turned([(6.5, -2), (5.5, 2), (0, 4)], [0, 2, 0], HC + [s * 19, -42.5, -2], unit((s * .2, -1, 0)), seg=8, arc=1) for s in (1, -1)]), "eyes", "head", res=.5, noao=True)
c = Clay(8)
for x in (-30, -15, 0, 15, 30): c.line([HC + [x * 1.05, -40 + abs(x) * .55, -26], HC + [x * 1.05, -50 + abs(x) * .5, -52], HC + [x * .75, -58 + abs(x) * .4, -92 + abs(x) * .7]], [14, 15, 6], k=8)
for s in (1, -1): c.line([HC + [s * 3, -57, -26], HC + [s * 20, -55, -32], HC + [s * 34, -46, -44]], [9, 10, 5], k=5); c.line([HC + [s * 42, -16, 0], HC + [s * 41, -22, -30]], [9, 13], k=8); c.line([HC + [s * 9, -48, 13], HC + [s * 30, -41, 10]], [7, 5], k=4)
bd_ = clay(c, 620, 2.1); bd_[0].push(lambda V, N: 1.1 * np.sin(V[:, 0] * .75 + 2.4 * pt.noise(V, 28, 5, 1)) * smooth(-20, -30, V[:, 2] - HC[2]) + .5 * (pt.noise(V, 8, 6, 2) - .5)); add("beard", bd_, "hair", "head", res=.85)
c = Clay(8)
for i, x in enumerate((-38, -20, 0, 20, 38)): c.line([HC + [x * .95, 36 - abs(x) * .45, 14], HC + [x * 1.15, 47 - abs(x) * .5, -16], HC + [x * 1.2, 50 - abs(x) * .45, -34 - 6 * (i % 2)]], [16, 15, 7], k=7)
hr = clay(c, 260, 2.3); hr[0].push(lambda V, N: .9 * np.sin(V[:, 0] * .9 + 2 * pt.noise(V, 26, 5, 1))); add("hair", hr, "hair", "head", res=.75)
HT = rot("y", 5) @ rot("x", -8); HO = A([0, 5, 553.])
def sag(V):
    x, y = V[:, 0], V[:, 1]; r = np.hypot(x, y); t = np.arctan2(y, x); e = np.clip((r - 58) / 62, 0, 1.2) ** 1.7
    return -15 * e * (.75 + .5 * np.sin(t * 2 + .9)) + 9 * e * np.sin(t * 3 + 2.2) - 11 * e * np.exp(-((np.angle(np.exp(1j * (t - 1.2)))) / .35) ** 2)
br = turned([(44, -4), (70, -5), (100, -6), (117, -4), (121, 0), (120, 5), (114, 6), (98, 3), (70, 4), (44, 6)], [0, 8, 8, 4, 3, 3, 4, 8, 6, 0], (0, 0, 0), (0, 0, 1), seg=34, ring=True, arc=1, squash=(1.0, 1.0))
for m in br:
    t = np.arctan2(m.V[:, 1], m.V[:, 0]); r = np.hypot(m.V[:, 0], m.V[:, 1]); notch = 13 * np.exp(-((np.angle(np.exp(1j * (t - 2.35)))) / .09) ** 2) + 6 * np.exp(-((np.angle(np.exp(1j * (t - .35)))) / .07) ** 2) + 7 * np.exp(-((np.angle(np.exp(1j * (t + 1.9)))) / .08) ** 2)
    k = 1 - notch * smooth(80, 118, r) / 118; m.V[:, :2] *= k[:, None]; m.V[:, 2] += sag(m.V)
br[0].push(lambda V, N: -1.6 * smooth(.80, .92, pt.noise(V, 16, 8)) * (np.hypot(V[:, 0], V[:, 1]) > 108) + 1.6 * (pt.noise(V, 34, 9, 1) - .5) - 1.4 * np.exp(-((np.hypot(V[:, 0], V[:, 1]) - 104) / 1.8) ** 2)); add("brim", moved(br, HT, HO), "hat", "head", res=1.2)
cr = turned([(56, -4), (58, 8), (57, 28), (52, 48), (44, 57), (24, 57), (0, 53)], [0, 10, 18, 14, 9, 12, 0], (0, 0, 0), (0, 0, 1), seg=26, squash=(.96, 1.06), arc=2)
def dent(V): return -13 * np.exp(-(V[:, 0] / 13) ** 2) * smooth(60, 10, np.abs(V[:, 1])) - 8 * g3(V, (30, 26, 48), (17, 20, 18)) - 6 * g3(V, (-36, -20, 44), (14, 20, 14))
for m in cr: m.V[:, 2] += dent(m.V) * smooth(24, 46, m.V[:, 2])
cr[0].push(lambda V, N: 1.6 * (pt.noise(V, 24, 12, 2) - .5)); add("crown", moved(cr, HT, HO), "hat", "head", res=1.2)
hb = turned([(50, 3), (61, 4), (62.5, 7), (62, 17), (60, 20), (50, 21)], [0, 2, 2, 2, 2, 0], (0, 0, 0), (0, 0, 1), seg=24, squash=(.96, 1.06), ring=True, arc=1); hb[0].push(nick(15, 1.2, 10)); add("hatband", moved(hb, HT, HO), "strap", "head", res=.9)
add("hatbk", group([moved(frame_link(11, 9, 3.6, frame(unit((math.cos(t), math.sin(t), .1)), (0, 0, 1)), (62 * math.cos(t), 68 * math.sin(t), 12)), HT, HO) for t in (1.95,)] + [moved(rivet((60 * math.cos(t), 66 * math.sin(t), 12), (math.cos(t), math.sin(t), 0), 4.5, 4, seg=6), HT, HO) for t in np.radians([20, 48, 76, 140, 165])]), "trim", "head", res=.8)

# ------------------------------------------------------------------ the coat
CB = lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(215, 290, V[:, 2]))
def skew(V, N):
    a = np.arctan2(V[:, 1], V[:, 0]); return 3.0 * np.sin(a * 6 + .02 * V[:, 2]) * smooth(330, 250, V[:, 2]) + 1.6 * (pt.noise(V, 50, 21, 1) - .5) - 2.0 * np.exp(-((V[:, 0] - 16) / 1.7) ** 2) * (V[:, 1] < 0)
body = bodyform([(214, -116, 116, -104, 98), (246, -108, 108, -99, 93), (290, -108, 108, -94, 90), (350, -116, 116, -92, 92), (404, -116, 116, -80, 90), (440, -100, 100, -64, 80), (466, -66, 66, -46, 60), (478, -44, 44, -36, 46)], lo_rows=8, seg=20, n=2.35); body[0].push(skew); add("coat", body, "coat", CB, res=.8)
add("buttons", group([rivet((s * 24 + 2, -99 + (4 if z > 320 else 0), z), (0, -1, 0), 7.5, 5, seg=8) for z in (346, 306, 266) for s in (1, -1)]), "trim", CB, res=.6)
def collar(u, v):
    t = math.radians(-58) + math.radians(296) * u; k = np.clip(np.sin(t), 0, 1); r = 53 + 20 * v + 3 * np.sin(t * 2) * v; return np.stack([r * np.cos(t) * 1.06, 6 + r * np.sin(t), 456 + (26 + 15 * k) * v - 12 * (1 - np.clip(np.sin(t) + .6, 0, 1))], -1)
co = shell(collar, 20, 4, 8, (260, 50)); add("collar", co, "coat2", "chest", res=1.0, sheet=60)
def capebone(k): return lambda V: (lambda o, s: [("chest", 1 - o * (.75 + .15 * k)), ("pad_l", o * s * (.42 if k else .7)), ("pad_r", o * (1 - s) * (.42 if k else .7)), ("uarm_l", o * s * .48 * k), ("uarm_r", o * (1 - s) * .48 * k)])(smooth(62, 128, np.abs(V[:, 0])), (V[:, 0] > 0) * 1.0)
fold = lambda n, ph, q: lambda a, z: q * np.sin(a * n + ph) * smooth(448, 392, z) + q * .4 * np.sin(a * (n * 2 + 1) + 1) * smooth(430, 390, z)
hem1 = lambda a: 26 * np.abs(np.sin(a)) ** 1.3 * (1 + .25 * (np.sin(a) > 0)) + 2.5 * np.sin(a * 11); hem2 = lambda a: 10 * np.abs(np.sin(a)) ** 1.3 + 2 * np.sin(a * 9 + 1)
cape1 = drape([(374, -186, 186, -118, 114), (398, -173, 173, -110, 110), (426, -146, 146, -96, 99), (450, -98, 98, -76, 82), (468, -60, 60, -50, 58)], hem1, 36, 8, 7, F + .13, F + math.tau - .13, folds=fold(10, .4, .022), hi_n=(620, 130))
cape2 = drape([(414, -164, 164, -108, 110), (436, -137, 137, -96, 101), (456, -90, 90, -72, 80), (472, -58, 58, -48, 57)], hem2, 32, 6, 7, F + .20, F + math.tau - .20, folds=fold(9, 1.4, .020), hi_n=(560, 100))
def hemline(rows, hem, z0): return lambda V: V[:, 2] - (z0 - hem(np.arctan2((V[:, 1]) / 1.08, V[:, 0] / 1.5)))
H1, H2 = hemline(0, hem1, 374), hemline(0, hem2, 414)
for q, h in ((cape1, H1), (cape2, H2)): q[0].push(lambda V, N, h=h: -1.5 * np.exp(-((h(V) - 13) / 1.6) ** 2) + 1.4 * smooth(13, 9, h(V)) + 1.0 * (pt.noise(V, 40, 24, 1) - .5))
add("cape1", cape1, "coat", capebone(1), res=1.0, sheet=50); add("cape2", cape2, "coat2", capebone(0), res=1.0, sheet=50)
CL = A([0, -76, 440.]); add("clasp", group([frame_link(17, 14, 5.5, frame(unit((0, -1, .35)), (0, 0, 1)), CL)] + [rivet(CL + [s * 28, 8, 4], unit((s * .3, -1, .3)), 9, 7, seg=8) for s in (1, -1)]), "trim", "chest", res=.8)
# skirts of the coat: open in front, split behind, low and heavy
wx = PchipInterpolator([44, 100, 160, 214, 236], [172, 170, 156, 126, 112]); wf = PchipInterpolator([44, 100, 160, 214, 236], [128, 126, 118, 105, 101]); wb = PchipInterpolator([44, 100, 160, 214, 236], [134, 130, 118, 102, 95])
def hemz(a): return 122 - 58 * smooth(.30, .78, a) + 6 * smooth(.10, 0, a) + 2.4 * np.sin(a * 23) + 13 * np.maximum(0, 1 - np.abs(a - .56) / .018) + 10 * np.maximum(0, 1 - np.abs(a - .85) / .014) + 8 * np.maximum(0, 1 - np.abs(a - .24) / .014)
def tailat(V): zz = np.clip(V[:, 2], 44, 236); y = V[:, 1]; th = np.arctan2(y / np.where(y < 0, wf(zz), wb(zz)), np.abs(V[:, 0]) / wx(zz)); a = np.clip(th / math.pi + .5, 0, 1); return a, V[:, 2] - hemz(a), np.clip((232 - V[:, 2]) / 160, 0, 1)
def tail(sg):
    def fn(u, v):
        a = .05 + (1 - .05 - .004) * u; z = 238 + (hemz(a) - 238) * v; th = -math.pi / 2 + a * math.pi - .05 * v ** 1.5 * smooth(.80, 1, a); c, s = np.cos(th), np.sin(th); k = sup(c, s, 2.35); zz = np.clip(z, 44, 236)
        f = v ** 1.2 * (7.5 * np.sin(a * math.tau * 3.6 + .6) + 2.4 * np.sin(a * math.tau * 7.3)) + 9 * v ** 2 * smooth(.6, .95, a); return np.stack([sg * (wx(zz) + f) * c * k, (np.where(s < 0, wf(zz), wb(zz)) + f) * s * k, z], -1)
    return fn
def tailsculpt(V, N):
    a, h, v = tailat(V); out = (V[:, 0] * N[:, 0] + V[:, 1] * N[:, 1]) > 0; e = np.minimum(h, np.minimum(a - .05, 1 - a) * 460); o = -1.5 * np.exp(-((e - 14) / 1.7) ** 2) + 1.7 * smooth(14, 10, e)
    for c_ in (.22, .40, .58, .74, .90): o -= 3.2 * np.exp(-((a - c_ - .012 * np.sin(v * 5)) / (.011 + .014 * v)) ** 2) * smooth(.1, .8, v)
    return o * out + 1.0 * (pt.noise(V, 40, 24, 1) - .5)
for s, n in ((1, "l"), (-1, "r")): f = shell(tail(s), 27, 9, 7, hi_n=(440, 160)); f[0].push(tailsculpt); add("tail_" + n, f, "coat", G.tailbone, res=1.0, sheet=50)
add("lining", bodyform([(132, -150, 150, -106, 100), (170, -142, 142, -106, 98), (222, -110, 110, -94, 88)], lo_rows=3, seg=16, n=2.4, caps=(True, False)), "lining", G.tailbone, res=.3)
# half belt and buckle, lantern, rope
def onbelt(a, z, e=0): th = a - math.pi / 2; c, s = math.cos(th), math.sin(th); k = sup(c, s, 2.35); return A([(float(wx(z)) + e) * c * k, (float(wf(z) if s < 0 else wb(z)) + e) * s * k, z]), unit((c, s, 0))
bt = sweep([onbelt(a, 230 - 4 * math.cos(a), 2)[0] for a in np.linspace(-math.pi, math.pi, 28, endpoint=False)], band(18, -3, 7), TR, up=lambda p: unit(p * [1, 1, 0]), closed=True, lo=26, arc=1); bt[0].push(nick(31, 1.2, 14)); add("belt", bt, "strap", "hips", res=1.0)
bp, bn = onbelt(0, 226, 14); add("buckle", frame_link(30, 23, 7.5, frame(bn, (0, 0, 1)), bp), "trim", "hips", res=.8); add("beltrv", group([rivet(*[f(onbelt(math.radians(a), 230 - 4 * math.cos(math.radians(a)), 9)) for f in (lambda q: q[0], lambda q: q[1])], 5.5, 4, seg=7) for a in (60, 90, 152, 168, -168, -152, -90, -60)]), "trim", "hips", res=.7)
LP, LN = onbelt(math.radians(121), 160, 24); LS = 1.42; LPs = lambda p: LP + A(p, float) * LS
lamp = [turned([(0, 36 * LS), (8 * LS, 35 * LS), (10 * LS, 27 * LS), (21 * LS, 20 * LS), (22 * LS, 15 * LS), (15 * LS, 14 * LS), (0, 14 * LS)], [0, 2, 3, 3, 2, 0, 0], LP, (0, 0, 1), seg=12, arc=1), turned([(0, -27 * LS), (19 * LS, -27 * LS), (21 * LS, -22 * LS), (18 * LS, -17 * LS), (0, -17 * LS)], [0, 2, 2, 1, 0], LP, (0, 0, 1), seg=12, arc=1)] + [limb([LPs((17 * math.cos(t), 17 * math.sin(t), 16)), LPs((19 * math.cos(t), 19 * math.sin(t), -2)), LPs((17 * math.cos(t), 17 * math.sin(t), -19))], [3.4] * 3, lo=3, seg=5, round_=(False, False)) for t in np.arange(5) / 5 * math.tau + .3] + [frame_link(10, 10, 3.4, frame(LN, (0, 0, 1)), LPs((0, 0, 41))), limb([LPs((0, 0, 47)), LPs((0, 0, 50)) - LN * 16, LPs((0, 0, 52)) - LN * 60], [4, 4, 4], lo=3, seg=5)]
add("lamp", group(lamp), "iron", "sk_bl", res=.9); add("lampglass", turned([(0, -17 * LS), (13 * LS, -17 * LS), (15.5 * LS, -2 * LS), (13 * LS, 14 * LS), (0, 14 * LS)], [0, 2, 8, 2, 0], LP, (0, 0, 1), seg=12, arc=1), "glass", "sk_bl", res=.9, noao=True)
RC, RN = onbelt(math.radians(-122), 186, 13); RR = frame(RN, (0, 0, 1)); rp = [rope([RC + RR @ A([(30 - i * 3) * math.cos(t) * .8, (38 - i * 2) * math.sin(t), i * 6 - 4 + 3 * math.sin(3 * t + i)]) for t in np.linspace(0, math.tau, 18, endpoint=False)], 6.2, 12, up=RN, closed=True, lo=14, seg=5) for i in range(3)]; add("rope", group(rp), "rope", "sk_br", res=.9)

# ------------------------------------------------------------------ arms: wide sleeves, deep turned cuffs, leather gauntlets
S_, E_, W_ = AT["uarm_l"], AT["farm_l"], AT["hand_l"]; ad = unit(W_ - S_); cd = unit(W_ - E_)
def rolls(V, N): q = (V - S_) @ ad + pt.noise(V, 60, 51, 1) * 10 - 5 + .22 * V[:, 1]; k = lambda c_, s: np.exp(-((q - c_) / s) ** 2); return 3.8 * k(66, 9) + 3.4 * k(42, 9) - 2.8 * k(54, 2.8) - 2.2 * k(30, 2.8)
arm = limb([S_ - [22, 0, -8], S_ + (E_ - S_) * .35 + [3, 0, 3], E_ + [1, 0, 2], E_ + (W_ - E_) * .55], [(41, 42), (45, 46), (44, 44), (42, 42)], lo=7, seg=12, sect_n=2.15); arm[0].push(rolls); two("sleeve", arm, "coat", blend("uarm_l", "farm_l", E_, W_ - S_, 24), res=.85)
cuf = turned([(30, -20), (48, -21), (53, -16), (54, 12), (51, 17), (44, 19), (32, 17)], [1, 4, 4, 4, 3, 2, 1], E_ + (W_ - E_) * .42, cd, seg=18, ring=True, arc=1); cuf[0].push(lambda V, N: 1.4 * (pt.noise(V, 24, 53, 2) - .5)); two("cuff", cuf, "coat2", "farm_l", res=.9)
two("cuffrv", group([rivet(E_ + (W_ - E_) * .42 + frame(cd, (0, 1, 0)) @ A([53 * math.cos(t), 53 * math.sin(t), -2]), frame(cd, (0, 1, 0)) @ A([math.cos(t), math.sin(t), 0]), 6, 5, seg=7) for t in np.radians([-20, 90, 200])]), "trim", "farm_l", res=.7)
def take(n): return next(p for p in G.parts if p.name == n)
hp = take("hand_l"); piv = W_
def fat(m, k): m = m.copy(); m.V = (m.V - piv) * k + piv; return m
add("hand_l", (fat(hp.hi, 1.16), fat(hp.lo, 1.16)), "glove", hp.bone, res=.95)

# ------------------------------------------------------------------ legs: heavier boots, iron toes, iron soles
def wide(p, k=1.09, c0=(98, -6, 0)): return tuple((lambda q: (setattr(q, "V", (q.V - A(c0, float)) * [k, k * .99, 1.02 if k > 1 else 1] + A(c0, float)), q)[1])(m.copy()) for m in (p.hi, p.lo))
for n, mat, res in (("leg_", "trouser", .5), ("boot_", "boot_", 1.0), ("boot_top_", "strap", .8), ("sole_", "iron", .8)):
    for s in "lr":
        if n == "leg_": p = take(n + s); add(n + s, (p.hi.copy(), p.lo.copy()), mat, p.bone, res=res)
        else: p = take(n + s); add(n + s, wide(p, c0=((98 if s == "l" else -98), -6, 0)), mat, p.bone, res=res)
c = Clay(5); c.ball((99, -56, 25), (54, 48, 41)); c.box((99, 28, 30), (90, 76, 90), 2, k=3, cut=True); c.also(lambda V, d: np.maximum(d, 15 - V[:, 2])); tc = clay(c, 190, 2.2, 1); tc[0].push(lambda V, N: nick(66, 1.8, 14)(V, N) + 2.0 * smooth(-55, -49.5, V[:, 1]) - 1.6 * np.exp(-((V[:, 1] + 57) / 1.6) ** 2)); two("toe", tc, "iron", blend("foot_l", "toe_l", (98, -40, 20), (0, -1, 0), 14), res=1.0)

# ------------------------------------------------------------------ his back: crossed spades, the headstone, the chains, the keys
SD = unit((0, .972, .235)); SX = A([1., 0, 0]); SU = np.cross(SD, SX); SU = SU if SU[2] > 0 else -SU; SC = A([0, 162., 350]); TH = 18.; W2, HB, HT_ = 90., 104., 42.
def arch(n):
    """the outline: straight sides, a rounded top with small shoulders"""
    p = [(-W2, -HB), (W2, -HB), (W2, HT_), (W2 - 9, HT_ + 1)] + [((W2 - 9) * math.cos(t), HT_ + 1 + 72 * math.sin(t)) for t in np.linspace(0, math.pi, 25)[1:-1]] + [(-W2 + 9, HT_ + 1), (-W2, HT_)]; q = cut(A(p, float), .5, True); s = np.linspace(0, len(q), n, endpoint=False).astype(int); return q[s]
def slab(hi):
    if hi: O = arch(420); ro = [(k, -TH) for k in np.linspace(.03, .95, 30)] + [(1 - .05 * (1 - math.sin(t)), -TH + 5 - 5 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)][1:] + [(1, z) for z in np.linspace(-TH + 6, TH - 7, 16)] + [(1 - .06 * (1 - math.cos(t)), TH - 6 + 6 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)] + [(k, TH) for k in np.linspace(.935, .015, 75)]
    else:
        P = arch(420); idx = [i for i in range(420)]; from_pts = [(-W2, -HB), (0, -HB), (W2, -HB), (W2, -30), (W2, HT_), (W2 - 9, HT_ + 1)] + [((W2 - 9) * math.cos(t), HT_ + 1 + 72 * math.sin(t)) for t in np.linspace(0, math.pi, 13)[1:-1]] + [(-W2 + 9, HT_ + 1), (-W2, HT_), (-W2, -30)]; O = A(from_pts, float); ro = [(.95, -TH), (1, -TH + 5), (1, TH - 6), (.94, TH), (.45, TH)]
    R = A([[k * o[0], k * (o[1] + 0) , z] for k, z in ro for o in O], float).reshape(len(ro), len(O), 3); return outward(skin(SC + R[..., :1] * SX + R[..., 1:2] * SU + R[..., 2:] * SD, cap=(True, True)))
def loc(V): q = V - SC; return q @ SX, q @ SU, q @ SD
def rimd(x, y):      # how far in from the outline, roughly
    side = W2 - np.abs(x); bot = y + HB; top = 72 - np.hypot(np.clip(np.abs(x), 0, None) * 72 / (W2 - 9), np.maximum(y - HT_, 0)); return np.where(y > HT_, np.minimum(top, side), np.minimum(side, bot))
FL = lambda x, y: np.minimum(np.hypot(x / 9.5, (y - 58) / 12.5), np.hypot((x + 1.5) / 5, (y - 73) / 13))      # a carved candle: flame, stub, dish
def carving(x, y, V):
    w = pt.noise(V, 12, 171, 2) - .5; fl = smooth(1.12, .88, FL(x, y) + .12 * w); st = smooth(1.3, -.3, np.maximum(np.abs(x) - 9, np.abs(y - 26) - 16)); di = smooth(1.3, -.3, np.maximum(np.abs(x) - 24 + .25 * np.abs(y - 6), np.abs(y - 5) - 4)); ln = 0 * x
    for i, (yy, L) in enumerate(((-16, 50), (-31, 42), (-46, 52), (-61, 30))): br_ = (np.sin(x * .37 + i * 2.1) + np.sin(x * .83 + i)) > -1.05; ln = np.maximum(ln, smooth(1.2, .2, np.maximum(np.abs(y - yy - 1.2 * np.sin(x * .21 + i)) - 2.3, np.abs(x + 3 * (i % 2)) - L)) * br_)
    return np.maximum(np.maximum(fl, st), di), ln
CRK = [(92, 22), (58, 6), (50, -14), (30, -26), (24, -48), (6, -62), (2, -102)]; CRK2 = [(50, -14), (62, -34), (58, -52)]
def crack(V): x, y, z = loc(V); Q = np.c_[x, y, 0 * x]; Q[:, :2] += (np.stack([pt.noise(V, 9, 76, 2), pt.noise(V, 9, 77, 2)], 1) - .5) * 8; f3 = lambda l: [(a, b, 0) for a, b in l]; d, s = pt.line_dist(Q, f3(CRK)); e, _ = pt.line_dist(Q, f3(CRK2)); return np.minimum(d - 1.7 * (1 - s * .35), e - .6)
def stonecut(V, N):
    x, y, z = loc(V); f = z > TH - 4; r = rimd(x, y); o = 1.5 * (pt.noise(V, 40, 73, 2) - .5) + .45 * (pt.noise(V, 7, 74, 1) - .5) - 4.0 * smooth(12, 14.5, r) * f; ca, ln = carving(x, y, V); o += (3.8 * ca - 2.6 * ln) * f * (r > 16)
    for px, py, rr, dd in ((-90, 42, 15, 9), (92, -104, 21, 13), (-92, -102, 12, 8), (42, 111, 15, 8), (-90, -40, 9, 5), (92, 22, 11, 7)): o -= dd * smooth(1, .35, np.hypot(x - px, y - py) / rr + .3 * (pt.noise(V, 9, 80, 2) - .5))
    return o - 3.0 * smooth(1.6, .2, crack(V)) * (z > -TH + 3)
st = pair(slab); st[0].push(stonecut); add("stone", st, "stone", "bell", res=1.45)
def spade(s):
    d = unit((s * .475, .012, .88)); C = A([0, 111 - 5 * s, 372.]); up = A([0, 1., 0]); pt_ = lambda k: C + d * k; X = unit(np.cross(up, d)); sh = limb([pt_(-150), pt_(-40), pt_(70), pt_(140)], [7.5, 7.5, 7.5, 7], lo=4, seg=7)
    tip = 238; b0 = 128; bl = lambda u, v: (lambda k, w: pt_(0)[None, None] + d * (b0 + (tip - b0) * u)[..., None] + X * ((v - .5) * 2 * w)[..., None] + up * (9 * ((v - .5) * 2) ** 2 * w / 33 - 5 * u)[..., None])(u, 33 * np.sqrt(np.clip(1 - np.clip((u - .45) / .555, 0, 1) ** 2.2, .01, 1)) * (.94 + .06 * np.sin(u * 3)))
    B = shell(bl, 9, 5, 4.5, (110, 70)); B[0].push(lambda V, N: .7 * (pt.noise(V, 26, 91, 2) - .5)); sock = limb([pt_(112), pt_(134), pt_(172)], [11.5, 11, 4], lo=4, seg=8); gr = sweep([pt_(-150) + X * 0, pt_(-162) + X * 20, pt_(-184) + X * 20, pt_(-190), pt_(-184) - X * 20, pt_(-162) - X * 20], [(-5.5, -5.5), (5.5, -5.5), (5.5, 5.5), (-5.5, 5.5)], 4, up=up, closed=True, lo=9, arc=0); return sh, B, sock, gr
sp = [spade(1), spade(-1)]; add("shafts", group([q for s in sp for q in (s[0], s[3])]), "wood", "chest", res=.8); add("spades", group([q for s in sp for q in (s[1], s[2])]), "blade", "chest", res=1.1, sheet=40)
def chain(pts, r, w, nrm, lo=7):
    q = curve(pts, 1.0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; step = r * 2.15; n = max(2, int(L[-1] / step)); o = []
    for i in range(n):
        s = L[-1] * (i + .5) / n; p = A([np.interp(s, L, q[:, j]) for j in range(3)]); e = A([np.interp(min(s + 2, L[-1]), L, q[:, j]) for j in range(3)]) - A([np.interp(max(s - 2, 0), L, q[:, j]) for j in range(3)]); d = unit(e); N_ = nrm(p) if callable(nrm) else A(nrm, float); N_ = unit(N_ - d * (N_ @ d)); S__ = np.cross(d, N_); a = np.linspace(0, math.tau, 16, endpoint=False); side = S__ if i % 2 == 0 else unit(N_ * .75 + S__ * .66); up = np.cross(d, side)
        o.append(sweep(p + np.outer(np.cos(a) * r * 1.55, d) + np.outer(np.sin(a) * r, side), [(-w, -w), (w, -w), (w, w), (-w, w)], w * .9, up, closed=True, lo=lo, arc=0))
    return o
on = lambda x, y, z=0: SC + SX * x + SU * y + SD * (TH + z); CX = A([0, -6.])
ch = []
for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
    ex, ey = (W2 + 1) * sx, (HT_ - 2 if sy > 0 else -HB + 26); ch += chain([on(CX[0] + 12 * sx, CX[1] + 8 * sy, 7), on(ex * .55, CX[1] + (ey - CX[1]) * .55, 7), on(ex * .93, CX[1] + (ey - CX[1]) * .93, 6), on(ex + 9 * sx, ey + 4 * sy, -8), on(ex + 5 * sx, ey + 6 * sy, -34)], 7.6, 3.4, lambda p: SD + SX * .8 * np.sign(p[0]) * smooth(W2 - 6, W2 + 6, np.abs(p[0])))
add("chain", group(ch), "iron", "bell", res=.85)
add("lock", group([turned([(17, -5), (25, -5), (26, 0), (25, 5), (17, 5)], [1, 2, 2, 2, 1], on(*CX, 9), SD, SU, seg=18, ring=True, arc=1), ]), "trim", "bell", res=1.0)
def key(d, L, w, off): d = unit(SU * -1 * math.cos(d) + SX * math.sin(d)); X = np.cross(SD, d); P = on(*CX, 12 + off) + d * 21; return [turned([(6.5, -3.2), (13, -3.2), (13, 3.2), (6.5, 3.2)], [1, 1.5, 1.5, 1], P + d * 9, SD, SU, seg=10, ring=True, arc=0), sweep([P + d * 21, P + d * L], [(-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)], 1, up=SD, lo=2, arc=0), block((w, 6, 5.5), 1.5, P + d * (L - 5) + X * w * .5, np.stack([X, d, np.cross(X, d)], 1)), block((w * .8, 5, 5.5), 1.5, P + d * (L - 16) + X * w * .4, np.stack([X, d, np.cross(X, d)], 1))]
add("keys", group(key(-.34, 70, 17, 3) + key(.05, 82, 19, 0) + key(.42, 62, 15, 4)), "trim", "clap", res=1.0)
two("harness", sweep([(56, -102, 298), (70, -127, 350), (82, -128, 398), (90, -108, 436), (88, -50, 466), (82, 30, 472), (77, 90, 446), (72, 120, 420)], band(12, -3, 6), TR, up=lambda p: unit((p - [0, 4, 350]) * [.4, 1, .9]), lo=12, arc=1), "strap", "chest", res=.9)
two("harness_bk", frame_link(16, 14, 5, frame(unit((.2, -1, .1)), (0, 0, 1)), (77, -134, 376)), "trim", "chest", res=.8)

# ------------------------------------------------------------------ paints
SL = dict(tones=[(27, 27, 33), (47, 49, 60), (68, 71, 86), (102, 105, 121)], edge=(172, 174, 186), dark=(15, 14, 18)); SL2 = dict(tones=[(39, 39, 47), (65, 66, 78), (93, 95, 108), (132, 134, 147)], edge=(196, 197, 206), dark=(18, 17, 22))
IRON = dict(tones=[(32, 32, 38), (62, 63, 71), (96, 98, 108), (146, 148, 156)], edge=(216, 214, 212), dark=(16, 15, 18))
BIND = A([198., 118, 52])
def wool(t, tones, edge, dark):
    """Heavy greatcoat wool: calm, long soft folds, rubbed pale on every ridge."""
    big = pt.noise(t.p, 80, t.seed, 2); b = np.clip(t.broad, -1.3, 1.3); v = .44 + .14 * (big - .5) + .19 * t.n[:, 2] + .30 * b; c = pt.ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); st = pt.noise(t.p * [1, 1, .30], 7, t.seed + 5, 2); c = c * (1 + .09 * (st[:, None] - .5))
    c = mats.shade(t, c, dark, .30); c = pt.mix(c, A(dark, float) * .55, np.clip(t.groove(.05, .30) * .8 + pt.smooth(.15, 1.0, -b) * .45, 0, 1)); e = np.clip(t.edge(.06, .26) * .62 + pt.smooth(.35, 1.1, b) * .22, 0, 1) * pt.smooth(.2, .6, t.ao); c = pt.mix(c, A(edge, float), e)
    return c, lambda p: .5 * pt.noise(p, 15, t.seed + 1, 2), .10 + .10 * e, 0 * v, 0 * v
def woolp(q): return lambda t: wool(t, **q)
def bound(q, h):      # a bronze-brown binding along the edge, stitched
    def f(t):
        c, hh, g, e, m = wool(t, **q); d = h(t); c = pt.mix(c, c * .42, np.exp(-((d - 14) / 1.7) ** 2) * .7); c = pt.mix(c, BIND * (.80 + .32 * t.n[:, 2:]), pt.smooth(9.2, 8, d) * .92); c = pt.mix(c, c * .5, np.exp(-((d - 9.4) / .9) ** 2) * .7); return c, hh, g, e, m
    return f
def tailp(t):
    a, z, v = tailat(t.p); ed = np.minimum(z, np.minimum(a - .05, 1 - a) * 460); out = pt.smooth(-.1, .3, (t.p[:, 0] * t.n[:, 0] + t.p[:, 1] * t.n[:, 1]) / np.hypot(t.p[:, 0], t.p[:, 1])); c, h, g, e, m = bound(SL, lambda t: np.where(out > .5, ed, 99.))(t); c = pt.mix(c, A([30., 27, 32]), (1 - out) * .8); mud = pt.smooth(34, 4, z + 18 * (pt.noise(t.p, 16, 97, 2) - .5)) * out * .30; return pt.mix(c, A([96., 74, 58]), mud), h, g, e, m
def stonep(t):
    x, y, z = loc(t.p); w = pt.noise(t.p, 46, 93, 3); sp_ = pt.noise(t.p, 5, 94, 2); r = rimd(x, y); f = z > TH - 9; ca, ln = carving(x, y, t.p); v = .52 + .36 * (w - .5) + .24 * (sp_ - .5) + .14 * t.n[:, 2] + .18 * np.clip(t.broad, -1, 1) - .10 * smooth(11, 15, r) * f * (1 - ca)
    c = pt.ramp(v, (0, (86, 86, 92)), (.35, (132, 132, 136)), (.65, (174, 173, 172)), (1, (216, 214, 206))).astype(float); c = mats.shade(t, c, (50, 48, 58), .24); c = pt.mix(c, A([244., 240, 226]), t.edge(.08, .3) * .65); c = pt.mix(c, A([40., 38, 46]), np.clip(t.groove(.06, .35) * .7 + ln * f * .45, 0, 1)); c = pt.mix(c, c * [1.10, 1.02, .88], ca * f * .8)
    ms = pt.smooth(.50, .66, pt.noise(t.p, 17, 98, 3) * .55 + .50 * np.maximum(pt.smooth(-40, -100, y), pt.smooth(56, 108, y) * .85) + .16 * (x < -30)) ; mv = pt.noise(t.p, 6, 99, 2); c = pt.mix(c, pt.ramp(mv, (0, (44, 58, 24)), (.5, (88, 108, 40)), (1, (146, 160, 70))).astype(float) * (.55 + .5 * np.clip(t.ao, 0, 1))[:, None], ms * .85 * (1 - ca * .8))
    d = crack(t.p); c = pt.mix(c, A([238., 232, 216]), pt.smooth(4.2, 2.4, d) * f * .4); c = pt.mix(c, A([26., 24, 30]), pt.smooth(1.7, .5, d) * (z > -TH + 3)); return c, lambda p: .5 * pt.noise(p, 6, 94, 1), .12 + .1 * sp_, 0 * v, 0 * v
def skinp(t): c, h, g, e, m = mats.leather(t, [(88, 60, 52), (138, 100, 84), (178, 138, 114), (212, 176, 148)], (232, 196, 166), (52, 32, 32), grain=60, gloss=.2); return c, None, g, e, m
def lampp(t): z = (t.p[:, 2] - LP[2]) / (16 * LS); c = pt.ramp(np.abs(z + .2), (0, (255, 236, 130)), (.5, (255, 190, 40)), (1.1, (240, 104, 10))).astype(float); return c, None, .9 + 0 * z, .97 + 0 * z, 0 * z
IRN = lambda t: mats.metal(t, **IRON, plate=22, gloss=.62, hammer=.45, patch=.6, vein=.15, trim=1.0); BLD = lambda t: mats.metal(t, [(52, 50, 54), (92, 92, 98), (136, 138, 144), (188, 190, 192)], (244, 240, 232), (26, 22, 24), plate=24, gloss=.8, hammer=.4, patch=.5, vein=.25, trim=1.0)
HAT = lambda t: mats.cloth(t, [(44, 35, 30), (76, 61, 51), (108, 88, 73), (150, 126, 104)], (216, 186, 152), (20, 14, 12))
GLV = lambda t: G.hide(t, [(44, 26, 19), (78, 48, 34), (110, 70, 50), (150, 102, 74)], (206, 146, 106), (24, 13, 10), gloss=.36, sc=.8); BOT = lambda t: G.hide(t, [(30, 24, 24), (54, 44, 42), (80, 66, 61), (118, 98, 88)], (176, 148, 128), (16, 11, 11), gloss=.42, sc=.8)
_M = {"coat": woolp(SL), "coat2": woolp(SL2), "stone": stonep, "skin": skinp, "hair": lambda t: (lambda q: (q[0] * [.92, .96, 1.04],) + q[1:])(G.hairp(t)), "hat": HAT, "strap": G.LTH, "iron": IRN, "blade": BLD, "glove": GLV, "boot_": BOT, "trouser": G.TRO, "lining": lambda t: G.hide(t, [(12, 12, 18), (22, 22, 32), (32, 32, 46), (46, 46, 62)], (64, 64, 84), (8, 8, 12), gloss=.1), "glass": lampp, "eyes": lambda t: (np.tile([255., 206, 110], (len(t.p), 1)), None, np.full(len(t.p), .8), np.full(len(t.p), .8), np.zeros(len(t.p)))}
PAINT = {p.name: _M[p.mat] for p in parts if p.mat in _M}; PAINT.update(tail_l=tailp, tail_r=tailp, cape1=bound(SL, lambda t: H1(t.p)), cape2=bound(SL2, lambda t: H2(t.p)))
def CLIPS():
    import sexton_moves as m; return m.clips(BONES)
if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), sorted(((len(p.lo.F), p.name) for p in parts), reverse=True)[:18])
    look.GRAY.update({"iron": (.45, .46, .5), "blade": (.65, .66, .7), "stone": (.72, .72, .7), "strap": (.4, .26, .18), "coat": (.27, .29, .4), "coat2": (.36, .39, .52), "hat": (.32, .28, .28), "wood": (.6, .35, .18)})
    B = ((-250, -180, 0), (250, 260, 610)); look.sheet(parts, ["f", "l", "b"], "/root/w/tmp/se1.png", box=B, px=560, ao=8); look.sheet(parts, ["fq", "bl", (195, 38)], "/root/w/tmp/se2.png", box=B, px=560, ao=8)
