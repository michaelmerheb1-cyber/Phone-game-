"""The briar, sheet 21: a thorn flower that walks about in its cracked pot. Hall 3."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
SCALE = 2.0 / 784; FAR = 650; TEX = 1024; D2 = math.pi / 180
def potr(z): return np.interp(z, [118, 122, 145, 200, 250, 299, 301, 357], [60, 76, 108, 129, 131, 126, 139, 139])
pot = turned([(0, 117), (62, 118), (104, 142), (128, 196), (131, 250), (126, 300), (139, 302), (139, 357), (121, 357), (116, 342), (0, 340)], [0, 26, 34, 40, 40, 3, 6, 6, 5, 4, 0], seg=16, arc=1)
def wind(a0, a1, zs, r, n=11):      # a vine laid round the pot
    a = np.linspace(a0, a1, n) * D2; z = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(zs)), zs); k = potr(np.clip(z, 118, 357)) + r * .55; o = np.stack([k * np.cos(a), k * np.sin(a), z], 1); o[0] = [k[0] * .80 * math.cos(a[0]), k[0] * .80 * math.sin(a[0]), z[0] + 6]; return o
V1 = wind(-50, -255, [366, 318, 272, 232, 196, 150, 120], 23); V2 = wind(128, -84, [366, 318, 272, 232, 196, 150, 120], 23)
va = limb(V1, [24] + [27] * 7 + [25, 21, 14], lo=12, seg=7); vb = limb(V2, [24] + [27] * 7 + [25, 21, 14], lo=12, seg=7)
N1 = np.array([(-30, 60, 335), (-84, 22, 366), (-46, -36, 386), (46, -22, 402), (72, 40, 424), (30, 104, 452), (4, 128, 512), (0, 116, 560), (0, 78, 578)], float)
N2 = np.array([(64, -10, 335), (42, -58, 364), (-52, -34, 390), (-66, 34, 420), (-8, 84, 446), (40, 112, 486), (14, 104, 540), (0, 84, 560)], float)
na = limb(N1, [28, 30, 30, 30, 30, 29, 28, 29, 30], lo=11, seg=7); nb = limb(N2, [27, 29, 29, 29, 28, 27, 25, 22], lo=9, seg=6)
loop3 = limb([(96, 60, 336), (112, 10, 360), (80, -58, 358), (20, -84, 352), (-40, -90, 334)], [18, 21, 22, 20, 16], lo=6, seg=6)
# the flower: five cupped petals round a throat, tilted a little up
CF = np.array([0, -12, 560.]); NF = unit(np.array([0, -math.cos(17 * D2), math.sin(17 * D2)])); XF = np.array([1., 0, 0]); ZF = np.cross(NF, XF) * -1; ZF = ZF if ZF[2] > 0 else -ZF
PET = [(90, 230, 104, .55), (171, 246, 97, 1.0), (9, 246, 97, 1.0), (234, 240, 90, 2.6), (306, 240, 90, 2.6)]
def pw(v): return np.sin(math.pi * np.clip(v, 0, 1) ** 1.04) ** .60 + .15 * (1 - v) + .035
def petal(i, back=0.0):
    a, L, W, fw = PET[i]; d = XF * math.cos(a * D2) + ZF * math.sin(a * D2); s = np.cross(NF, d)
    def fn(u, v):
        q = 2 * u - 1; r = 16 + (L - 16) * v; w = W * pw(v); cup = 46 * np.abs(q) ** 2.0 * np.sin(math.pi * np.clip(v, 0, 1) ** .8) ** .9
        h = -34 * (1 - smooth(0, .45, v)) + cup - 26 * np.sin(math.pi * v) * (1 - q * q) + 26 * smooth(.62, 1, v) * (fw - .55) * 1.6 + 5 * np.sin(v * 9 + i * 2) * np.abs(q) ** 3 - 4 * np.exp(-(q / .22) ** 2) * smooth(.05, .3, v) * smooth(1, .6, v)
        P = CF + d * r[..., None] + s * (w * q)[..., None] + NF * h[..., None]; return P - NF * back
    return shell(fn, 7, 7, 10, (130, 130))
petals = [petal(i) for i in range(5)]
def leafshape(base, tip, side, w, bend, nu=4, nv=5, thick=7, hi=(60, 90)):
    base, tip, side = (np.asarray(x, float) for x in (base, tip, side)); d = tip - base; side = unit(side - unit(d) * (side @ unit(d))); n = np.cross(side, unit(d))
    def fn(u, v): q = 2 * u - 1; k = np.sin(math.pi * np.clip(v, 0, 1) ** .72) ** .8 * (1 - v * .15) + .10 * (1 - v); return base + d * v[..., None] + side * (w * k * q)[..., None] + n * (bend * np.sin(math.pi * v) + 10 * q * q * k - 4 * np.exp(-(q / .12) ** 2))[..., None]
    return shell(fn, nu, nv, thick, hi)
BC = np.array([0, 86, 566.])
SEP = []
for a, L, w in ((90, 128, 47), (168, 126, 34), (12, 126, 34), (236, 118, 34), (304, 118, 34)): d = XF * math.cos(a * D2) + np.array([0, 0, 1.]) * math.sin(a * D2); SEP.append(leafshape(BC + d * 8, BC + d * L + np.array([0, -26 if a != 90 else -6, 0]), np.cross([0, 1, 0], d), w, 20 if a != 90 else 14))
sepals = group(SEP); knob = turned([(0, 26), (30, 18), (38, 0), (34, -18), (20, -34), (0, -40)], [0, 8, 10, 10, 6, 0], BC + [0, 4, 0], (0, 1, 0), seg=8, arc=0)
cone = limb([BC, CF + NF * -26], [36, 30], lo=2, seg=7)      # what holds the petals together
ST = [(0, 544, 17, 52), (-30, 556, 16, 40), (30, 556, 16, 40), (-33, 583, 15, 34), (33, 583, 15, 34), (0, 602, 14, 40)]
stam = []
for x, z, r, f in ST: b = CF + XF * x * .25 + ZF * (z - 566) * .25 - NF * 10; e = np.array([x, CF[1], z]) + NF * (f + 18); m = b * .45 + e * .55; stam.append(limb([b, m, e], [r * .45, r * .85, r], lo=3, seg=7))
stam = group(stam)
A0 = [(112, 26, 322), (146, 14, 322), (186, 4, 296), (222, -4, 262), (238, -12, 214), (222, -22, 172), (184, -28, 162), (164, -26, 188), (180, -20, 210)]
arm = limb(A0, [28, 32, 32, 31, 30, 27, 24, 19, 11], lo=15, seg=7)
def leg():
    c = Clay(3); X, Y = 88, -8
    a = np.linspace(-.5 * math.pi, 1.1 * math.pi, 30); c.line([(X + 38 * math.cos(t), Y + 48 * math.sin(t), 21) for t in a], [23] * 30, k=4); a = np.linspace(.9 * math.pi, 2.2 * math.pi, 26); c.line([(X + 34 * math.cos(t), Y + 40 * math.sin(t), 22 + 34 * i / 25) for i, t in enumerate(a)], [21] * 26, k=4); c.ball((X, Y, 14), (40, 50, 22), k=3)
    for ph, r in ((0, 25), (math.pi, 25)):
        t = np.linspace(0, 1, 26); w = ph + t * 4.4; c.line([(X - 14 * u + 26 * math.cos(q), Y + 8 * u + 26 * math.sin(q), 34 + 108 * u) for u, q in zip(t, w)], [r] * 26, k=4)
    c.box((X, Y, -50), (120, 120, 50), 0, k=0, cut=True); return clay(c, 260, 2.4, 1)
LEG = leg()
def thorn(p, d, h=30, r=15): d = unit(np.asarray(d, float)); return turned([(r, -7), (r * .92, 0), (0, h)], [0, 3, 0], p, d, seg=5, arc=0)
def tpot(V, i, out=16, up=.2, **k): p = V[i]; d = unit(p * [1, 1, 0]); return thorn(p + d * out, d + [0, 0, up], **k)
TB = group([tpot(V1, 2, h=22, r=11), tpot(V1, 4, h=30, r=14), tpot(V1, 7), tpot(V1, 9, h=22), tpot(V2, 2), tpot(V2, 4, h=28, r=13), tpot(V2, 6), tpot(V2, 8, h=24), thorn((-92, 30, 384), (-1, .3, .5)), thorn((66, 62, 400), (.8, .4, .5)), thorn((70, -88, 350), (.5, -1, .3), 20, 10)])
TH = group([thorn((-78, -40, 388), (-.9, -.7, .1), 24), thorn((2, 148, 530), (0, 1, .25), 24), thorn((78, 58, 436), (.9, .4, .3), 24)])
TA = [thorn((146, 14, 348), (-.1, .1, 1), 24), thorn((216, 0, 292), (.7, .1, .8), 26, 13), thorn((262, -10, 232), (1, 0, .1), 24)]
TL = group([thorn((112, -26, 100), (1, -.5, .3), 24), thorn((130, 14, 40), (1, .4, .4), 20, 10), thorn((66, 34, 72), (-.5, 1, .3), 20, 10)])
def bodyneck(V): k = smooth(395, 470, V[:, 2]); return [("body", 1 - k), ("head", k)]
aw_ = bend_weights((.75, -.1, -.66), (206, 0, 280), 22, "arm_l", "fore_l")
def mw(f):
    def g(V): return [(n[:-1] + "r" if n.endswith("_l") else n, w) for n, w in f(V * [-1, 1, 1])]
    return g
def tw(V): return aw_(V)
parts = [Part("pot", pot, "pot", "body", 1), Part("va", va, "vine", "body", 1), Part("vb", vb, "vine", "body", 1), Part("na", na, "vine", bodyneck, .9), Part("nb", nb, "vine", bodyneck, .8), Part("loop", loop3, "vine", "body", .8),
         *[Part(f"petal{i}", petals[i], "petal", f"pet{i}", 1.15, sheet=60) for i in range(5)], Part("sepals", sepals, "leaf", "head", .8, sheet=40), Part("knob", knob, "leaf", "head", .7), Part("cone", cone, "throat", "head", .4), Part("stam", stam, "stam", "head", 1),
         Part("arm_l", arm, "vine", aw_, .95), Part("arm_r", mirrored(arm), "vine", mw(aw_), .95), Part("leg_l", LEG, "vine", "leg_l", .85), Part("leg_r", mirrored(LEG), "vine", "leg_r", .85),
         Part("tb", TB, "thorn", "body", .7), Part("th", TH, "thorn", "head", .7), Part("ta_l", group(TA), "thorn", tw, .7), Part("ta_r", mirrored(group(TA)), "thorn", mw(tw), .7), Part("tl_l", TL, "thorn", "leg_l", .7), Part("tl_r", mirrored(TL), "thorn", "leg_r", .7)]
GREEN = [(24, 26, 5), (76, 80, 14), (130, 132, 28), (182, 178, 62)]
def vine(t, tones=GREEN, k=1.0):
    """Smooth young wood: a wet light along the top, dark where vines meet, a few long grains."""
    big = noise(t.p, 60, t.seed, 2); st = noise(t.p, 14, t.seed + 3, 1); b = np.clip(rel(t.broad, 92), -1, 1); f = np.clip(rel(t.fine, 95), -1, 1); v = .04 + .78 * sun(t.n) ** 1.25 + .12 * (big - .5) + .07 * (st - .5) + .06 * b; v = v * (.16 + .84 * smooth(.15, .95, t.ao)); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    s = shine(t.n, 9); c = mix(c, np.array([214., 206, 108]), smooth(.45, .85, s + .25 * (st - .5)) * smooth(.4, .8, t.ao) * .55); c = mix(c, np.array([10., 13, 4]), np.clip(smooth(.50, .12, t.near) * .75 + smooth(.3, .9, -f) * .4, 0, 1)); return c * k, None, .3 + 0 * v, 0 * v, 0 * v
LEAFT = [(26, 32, 6), (72, 80, 15), (116, 124, 30), (166, 170, 64)]
CRK = [[(68, 250), (62, 218), (74, 200), (44, 162), (18, 146)], [(44, 162), (62, 172), (76, 162)], [(62, 218), (80, 226)], [(74, 200), (92, 196)]]
def potp(t):
    big = noise(t.p, 60, t.seed, 3); n, d2, idn = facets(t, 34, .10); f = np.clip(rel(t.fine, 94), -1, 1); v = .06 + .72 * sun(n) ** 1.2 + .22 * (big - .5) + .07 * (idn - .5); v = v * (.24 + .76 * smooth(.10, .95, t.ao)); c = ramp(v, (0, (58, 18, 8)), (.32, (124, 46, 20)), (.60, (182, 78, 36)), (.95, (232, 126, 72))).astype(float)
    z = t.p[:, 2]; e = smooth(.25, .75, f + .5 * (noise(t.p, 12, t.seed + 7, 2) - .5)) * smooth(.3, .7, t.ao); c = mix(c, np.array([255., 170, 108]), e * .75); r = np.hypot(t.p[:, 0], t.p[:, 1]); c = mix(c, np.array([24., 14, 9]) + 0 * c, smooth(119, 113, r) * smooth(336, 341, z))
    if True:
        q = np.stack([t.p[:, 0] + 5 * (noise(t.p, 9, 5, 1) - .5), 0 * z, z], 1); d = np.full(len(z), 1e9)
        for L in CRK:
            L3 = [(x, 0, y) for x, y in L]; dd, s = line_dist(q, np.array(L3, float)); d = np.minimum(d, dd - 3.6 * (1 - .7 * s))
        on = t.p[:, 1] < -20; c = mix(c, np.array([255., 160, 100]), smooth(5.5, 2.5, d) * on * .55); c = mix(c, np.array([34., 10, 6]), smooth(1.6, -.4, d) * on)
    return c, None, .15 + 0 * v, 0 * v, 0 * v
def petalp(i):
    a, L, W, fw = PET[i]; dr = XF * math.cos(a * D2) + ZF * math.sin(a * D2); sd = np.cross(NF, dr)
    def f(t):
        q0 = t.p - CF; r = q0 @ dr; s = q0 @ sd; v = np.clip((r - 16) / (L - 16), 0, 1); q = np.abs(s) / np.maximum(W * pw(v), 6); front = smooth(-.15, .15, t.n @ NF)
        streak = noise(np.stack([s / np.maximum(pw(v), .25), 0 * s, r * .10], 1), 9, t.seed, 3) - .5; big = noise(t.p, 60, t.seed + 1, 2) - .5
        lt = .16 + .42 * sun(t.n) + .30 * smooth(.08, .62, v) * front + .34 * streak + .18 * big; lt = lt * (.55 + .45 * smooth(.12, .9, t.ao)); lt = lt * (.66 + .34 * front)
        c = ramp(lt, (0, (38, 8, 40)), (.28, (92, 28, 92)), (.52, (152, 56, 146)), (.78, (206, 104, 192)), (1, (240, 160, 222))).astype(float)
        c = mix(c, np.array([52., 12, 44]), smooth(4.5, .8, np.abs(s)) * smooth(.85, .3, v) * .55 * front); c = mix(c, np.array([46., 10, 34]), smooth(.26, .04, v) * .85 * front)
        ed = np.minimum((1 - q) * W * .62 * pw(v), (1 - v) * L * .8) + 6 * (noise(t.p, 22, t.seed + 4, 2) - .5); e = smooth(9.0, 5.0, ed) * smooth(.22, .42, v); c = mix(c, np.array([246., 158, 116]) * (.62 + .45 * sun(t.n))[:, None], e * .92); c = mix(c, np.array([88., 22, 62]), smooth(16, 11, ed) * (1 - e) * .30); return c, None, .2 + 0 * v, 0 * v, 0 * v
    return f
def leafp(t):
    d = np.linalg.norm(t.p - BC, axis=1); c, *r = vine(t, LEAFT); q = t.p - BC; an = np.arctan2(q[:, 2], q[:, 0]) / D2; m = np.min([np.abs((an - a + 180) % 360 - 180) for a in (90, 168, 12, 236, 304)], 0) * D2 * d; c = mix(c, c * .5, smooth(4, 1, m) * smooth(20, 50, d) * .7); f = np.clip(rel(t.fine, 94), 0, 1); c = mix(c, np.array([206., 204, 104]), f * .5); return (c, *r)
def thornp(t): v = .10 + .85 * sun(t.n) + .2 * (noise(t.p, 9, t.seed, 2) - .5); c = ramp(v * (.45 + .55 * t.ao), (0, (96, 46, 22)), (.35, (176, 104, 52)), (.65, (236, 170, 100)), (1, (255, 218, 156))).astype(float); return c, None, .2 + 0 * v, 0 * v, 0 * v
def stamp(t):
    k = np.clip(((t.p - CF) @ NF + 8) / 62, 0, 1); v = .16 + .42 * k + .42 * (sun(t.n) - .4); c = ramp(v, (.1, (170, 66, 4)), (.40, (244, 138, 8)), (.65, (255, 186, 24)), (.95, (255, 226, 96))).astype(float); return c, None, .4 + 0 * v, .45 * smooth(.15, .6, k), 0 * v
PAINT = {"pot": potp, **{k: vine for k in ("va", "vb", "na", "nb", "loop", "arm_l", "arm_r", "leg_l", "leg_r")}, **{f"petal{i}": petalp(i) for i in range(5)}, "sepals": leafp, "knob": lambda t: vine(t, LEAFT), "cone": lambda t: (np.tile([48., 12, 40], (len(t.p), 1)), None, 0 * t.ao, 0 * t.ao, 0 * t.ao), "stam": stamp, **{k: thornp for k in ("tb", "th", "ta_l", "ta_r", "tl_l", "tl_r")}}
def lifted(f, g):      # brighter than the sheet: the hall's lamps are orange and swallow purple and green
    def q(t): c, *r = f(t); return (np.clip(c * np.asarray(g), 0, 255), *r)
    return q
LIFT = {"petal": (1.36, 1.22, 1.24), "v": (1.12, 1.2, 1.1), "pot": (1.22, 1.24, 1.2)}
for k_ in list(PAINT): PAINT[k_] = lifted(PAINT[k_], LIFT["petal"] if k_.startswith("petal") else LIFT["pot"] if k_ == "pot" else (1.1, 1.1, 1.1) if k_ in ("stam",) else LIFT["v"])
HB = (0, 92, 440)
PB = [CF + (XF * math.cos(a * D2) + ZF * math.sin(a * D2)) * 22 - NF * 14 for a, *_ in PET]
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 130)), ("head", 1, HB), *[(f"pet{i}", 2, tuple(PB[i])) for i in range(5)], ("arm_l", 1, (118, 24, 322)), ("fore_l", 8, (206, 0, 280)), ("arm_r", 1, (-118, 24, 322)), ("fore_r", 10, (-206, 0, 280)), ("leg_l", 0, (84, 0, 140)), ("leg_r", 0, (-84, 0, 140))]
