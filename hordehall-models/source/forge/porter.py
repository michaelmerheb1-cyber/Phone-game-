"""The five carriers, one family: a stocky hooded pilgrim in a strong color, each with one huge thing that says what he brings.
make(kind) fills a module: parts, paints, bones. The moves are in porter_moves.py."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
SCALE = 1.9 / 700; F = -math.pi / 2; D2R = math.pi / 180
FOLD = lambda a, z: (.17 * (np.abs(np.sin(a * 5 + .5 * np.sin(z / 90) + .4)) ** .8 - .62) + .03 * np.sin(a * 17 + 1.2)) * smooth(440, 170, z)
HZ = 160.          # the hem hangs well above the boots, and a little higher in front, so the steps show
HEM = lambda a: 7 * np.sin(a * 4 + .5) - 20 * np.cos(np.asarray(a) - F)
RO = [(160, -180, 180, -164, 170), (222, -156, 156, -136, 144), (280, -134, 134, -110, 120), (380, -128, 128, -100, 112), (470, -118, 118, -84, 100), (530, -70, 70, -54, 66)]
def robe_at(a, z):
    from scipy.interpolate import PchipInterpolator
    q = np.array(sorted(RO), float); x0, x1, y0, y1 = (PchipInterpolator(q[:, 0], q[:, i])(z) for i in range(1, 5)); k = 1 + FOLD(a, z); return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(a) * k, (y0 + y1) / 2 + (y1 - y0) / 2 * np.sin(a) * k, z + 0 * a], -1)
MAN = [(372, -186, 186, -132, 150), (430, -178, 178, -122, 142), (490, -146, 146, -98, 122), (532, -92, 92, -70, 84), (556, -70, 70, -58, 64)]
mhem = lambda a: 26 * np.cos((np.asarray(a) - F) * 1) + 5 * np.sin(np.asarray(a) * 6)
def body_parts():
    robe = drape(RO, HEM, 28, 5, 9, folds=FOLD, hi_n=(330, 130)); inner = bodyform([(188, -158, 158, -130, 140), (240, -130, 130, -104, 114), (330, -100, 100, -80, 90)], seg=10, lo_rows=3, n=2.0, hseg=260)
    a = np.linspace(0, math.tau, 72, endpoint=False); p = robe_at(a, HZ); p[:, 2] = HZ + 6 - HEM(a); o = p - [0, 8, 0]; o[:, 2] = 0; p = p + unit(o) * 2
    band = sweep(p, [(-5, -17), (6, -17), (6, 17), (-5, 17)], 3, (0, 0, 1), closed=True, lo=30, arc=0)
    mantle = drape(MAN, mhem, 20, 4, 9, folds=lambda a, z: .045 * np.sin(a * 8 + .6) * smooth(500, 380, z), hi_n=(300, 90))
    b = np.linspace(0, math.tau, 40, endpoint=False); w = robe_at(b, 296.); w[:, :2] *= 1.05; belt = sweep(w, [(-4, -15), (9, -15), (9, 15), (-4, 15)], 3, (0, 0, 1), closed=True, lo=16, arc=0)
    y = robe_at(np.array([F]), 296.)[0, 1]; buckle = group([sweep([np.array([x, y - 12, 296 + z]) for x, z in ((-27, -24), (27, -24), (27, 24), (-27, 24))], [(-6, -6), (6, -6), (6, 6), (-6, 6)], 2.5, (0, 1, 0), closed=True, smooth_=False, arc=0)])
    c = Clay(20).ball((0, 14, 606), (120, 118, 112)).ball((0, 20, 548), (112, 96, 50)).line([(0, 60, 668), (0, 118, 712), (0, 172, 690), (0, 196, 636)], [70, 48, 30, 14], k=26)
    LIP = [(82 * math.cos(q), -84 - 12 * math.sin(q) + 10 * math.cos(q) ** 2, 602 + 84 * math.sin(q)) for q in np.linspace(0, math.tau, 41)]; c.line(LIP, [14] * 41, k=9); c.ball((0, -150, 600), (83, 122, 86), k=6, cut=True); hood = clay(c, 590, 2.8, 2)
    eyes = group([turned([(18, -4), (16, 4), (0, 8)], [0, 3, 0], (s * 32, -50, 600), (s * .1, -1, .12), seg=8, arc=0) for s in (1, -1)])
    leg = limb([(79, 26, 156), (81, 16, 130), (82, 12, 96)], [22, 31, 31], lo=3, seg=7)      # only the part below the knee, the rest is never seen
    b_ = Clay(12).cap((82, 14, 82), (82, 12, 56), 44, 46).cap((82, -26, 40), (82, -84, 34), 46, 42); b_.box((82, -40, -40), (90, 140, 40), 0, k=0, cut=True); boot = clay(b_, 146, 2.6, 1); sole = turned([(0, 0), (52, 0), (54, 5), (54, 16), (48, 20), (0, 20)], [0, 3, 3, 3, 3, 0], (82, -36, 0), seg=12, squash=(1, 1.62), arc=0)
    clasp = group([turned([(30, -6), (31, 2), (24, 8), (18, 8), (12, 14), (0, 16)], [0, 3, 3, 2, 4, 0], (0, -112, 466), (0, -1, .45), seg=9, arc=0)])
    return dict(clasp=clasp, robe=robe, inner=inner, band=band, mantle=mantle, belt=belt, buckle=buckle, hood=hood, eyes=eyes, boot=boot, sole=sole, leg=leg)
SH = np.array([124, 0, 474.])
def arm(hand, elbow, bar, sd):
    """A wide sleeve from the shoulder to the wrist, a bronze cuff, a leather glove closed round a bar."""
    g = 1 if sd == "l" else -1; S0 = SH * [g, 1, 1]; h = np.asarray(hand, float); e = np.asarray(elbow, float); d = unit(h - e); wr = h - d * 40; c = Clay(14).line([S0, e, wr - d * 6], [56, 56, 50]); lo = np.array([0, 0, -1.]) if d[2] > -.5 else unit(e - S0) * .5; c.cap(e + lo * 14, (e + wr) / 2 + lo * 22, 50, 44, k=16); sl = clay(c, 220, 3, 1)
    cuff = turned([(40, -11), (55, -11), (58, -6), (58, 8), (53, 12), (36, 12)], [0, 3, 3, 3, 3, 0], wr, d, seg=11, arc=0); b = unit(np.asarray(bar, float)); n = unit(np.cross(b, d)); c = Clay(7).cap(wr, h - d * 14, 30, 33)
    for i in range(4): o = b * (i - 1.5) * 16.5 + h; c.line([o - d * 12 + n * 22, o + d * 17 + n * 17, o + d * 21 - n * 8, o + d * 2 - n * 24], [12.5, 12.5, 12, 11], k=4)
    c.line([h - d * 20 - n * 20 + b * 18, h + d * 2 - n * 28 + b * 20], [14, 12], k=6); return sl, cuff, clay(c, 250, 2.4, 1)

# ---- paints
BRZ = lambda t: iron(t, [(46, 18, 7), (104, 48, 18), (164, 86, 36), (238, 146, 72)], (255, 206, 120), (26, 10, 4), plate=46, gloss=1.0, rust=.14); GOLD = lambda t: iron(t, [(92, 44, 5), (170, 96, 12), (232, 154, 32), (255, 214, 92)], (255, 238, 156), (52, 22, 3), plate=420, gloss=1.3, rust=.10)
STEEL = lambda t: iron(t, [(34, 42, 58), (76, 92, 118), (132, 152, 182), (206, 222, 240)], (246, 250, 255), (14, 18, 30), plate=420, gloss=1.2, rust=.16); DARKI = lambda t: iron(t, [(22, 18, 22), (50, 42, 48), (84, 72, 78), (134, 118, 118)], (212, 176, 150), (10, 7, 9), plate=44, gloss=.8, rust=.16)
LEA = lambda t: heavy(t, [(34, 16, 9), (72, 38, 20), (108, 62, 34), (156, 96, 56)], (204, 136, 84), (16, 7, 4)); HOSE = lambda t: heavy(t, [(104, 84, 66), (168, 142, 112), (218, 194, 160), (246, 230, 204)], (255, 246, 226), (52, 36, 26)); GEAR = lambda t: iron(t, [(38, 44, 54), (88, 100, 116), (150, 164, 180), (222, 232, 240)], (255, 222, 150), (8, 9, 13), plate=420, gloss=1.1, rust=.20); SHAFT = lambda t: heavy(t, [(40, 18, 8), (88, 46, 22), (134, 78, 40), (190, 124, 70)], (236, 168, 104), (18, 8, 4), fuzz=.35); WOOD = lambda t: planks(t, [(44, 20, 9), (92, 48, 22), (136, 78, 38), (188, 118, 64)], (232, 162, 96), (22, 9, 4), axis=0, ring=9)
BRASS = lambda t: iron(t, [(98, 62, 8), (206, 152, 34), (255, 222, 92), (255, 252, 190)], (255, 252, 206), (48, 22, 2), plate=420, gloss=1.2, rust=.06)
TONES = {"mender": ([(3, 50, 20), (8, 118, 42), (26, 184, 66), (112, 246, 118)], (170, 255, 150), (3, 22, 13)), "plater": ([(6, 32, 54), (16, 72, 112), (40, 124, 168), (118, 204, 236)], (196, 240, 255), (3, 16, 30)), "smith": ([(52, 5, 8), (122, 14, 16), (186, 30, 26), (244, 96, 66)], (255, 160, 116), (28, 3, 6)),
         "crankman": ([(82, 28, 2), (166, 66, 4), (232, 112, 12), (255, 176, 66)], (255, 218, 130), (44, 14, 2)), "ringer": ([(98, 88, 92), (176, 166, 162), (232, 226, 214), (255, 253, 244)], (255, 255, 250), (52, 42, 48))}
TRIM = {"mender": (250, 206, 84), "plater": (236, 240, 248), "smith": (92, 78, 80), "crankman": (92, 34, 14), "ringer": (236, 168, 30)}
def spill(fn, at, r, col, k, up=.2):
    """Light of a glowing thing on what is near."""
    at = np.asarray(at, float)
    def f(t): c, *q = fn(t); v = at - t.p; d = np.linalg.norm(v, axis=1); w = np.exp(-(d / r) ** 2) * np.clip(up + (1 - up) * (t.n * v).sum(1) / np.maximum(d, 1e-6), 0, 1) * k; return (c * (1 - .35 * w)[:, None] + np.asarray(col, float) * w[:, None], *q)
    return f
def cloth(kind):
    T, E, K = TONES[kind]; base = lambda t: heavy(t, T, E, K, fuzz=.10); E = np.asarray(E, float)
    own = .26 if kind == "mender" else .20      # a little light of their own, so the color carries down a dark hall
    def f(t):      # brushed creases, a worn light edge beside each, darker and duller toward the floor
        c, *q = base(t); w = np.stack([noise(t.p, 90, 11 + i, 1) for i in range(3)], 1) * 50; r = noise((t.p + w) * [1, 1, .30], 30, 21, 2); k = smooth(.46, .22, r); big = noise(t.p, 120, 31, 2); L = (.89 + .20 * smooth(.25, .75, big)) * (.80 + .22 * smooth(110, 420, t.p[:, 2]))
        c = c * L[:, None]; c = mix(c, c * .60, k * .30); c = mix(c, E, smooth(.58, .82, r) * np.clip(sun(t.n), 0, 1) * smooth(.4, .9, t.ao) * .12); el = np.linalg.norm((t.p - [0, -150, 600]) / [83, 122, 86], axis=1); dk = smooth(1.04, .98, el); q[2] = own * (1 - dk) * smooth(.2, .6, t.ao); return (mix(c, np.array([14., 8, 10]), dk), *q)
    return f
def trimmed(kind, dist, w0=9, w1=25):
    """A woven stripe along the hem."""
    base = cloth(kind); col = np.array(TRIM[kind], float)
    def f(t): c, *q = base(t); d = dist(t.p); on = smooth(w0 - 2, w0 + 1, d) * smooth(w1 + 2, w1 - 1, d); L = (.34 + .74 * sun(t.n)) * (.45 + .55 * t.ao); c = mix(c, c * .5, smooth(w0 - 6, w0 - 1, d) * smooth(w1 + 6, w1 + 1, d) * (1 - on) * .8); return (mix(c, col * L[:, None], on), *q)
    return f
def hoodp(kind):
    base = cloth(kind); col = np.array(TRIM[kind], float)
    def f(t):
        c, *q = base(t); p = t.p; e = np.hypot(p[:, 0] / 84, (p[:, 2] - 602) / 86); ce = np.array([0, -150, 600.]); el = np.linalg.norm((p - ce) / [83, 122, 86], axis=1); deep = smooth(1.10, 1.03, el) * smooth(.15, -.05, (t.n * unit(p - ce)).sum(1)) * smooth(1.08, .98, e); lip = smooth(.92, .98, e) * smooth(1.22, 1.14, e) * smooth(-50, -64, p[:, 1]); L = (.40 + .74 * sun(t.n)) * (.5 + .5 * t.ao)
        c = mix(c, col * L[:, None], lip * .95); q[2] = q[2] * (1 - deep) * (1 - lip); return (mix(c, np.array([14., 8, 10]), deep), *q)
    return f
def lift(fn, k):
    def f(t): c, *q = fn(t); q[2] = np.maximum(q[2], k * smooth(.2, .6, t.ao)); return (c, *q)
    return f
def eyep(t): d = np.hypot(np.abs(t.p[:, 0]) - 32, t.p[:, 2] - 600) / 18; return ramp(d, (0, (255, 246, 170)), (.6, (255, 206, 70)), (1.1, (255, 140, 20))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d

# ---- the things they carry. Each gives: parts [(name, shape, bone, density)], paints, hands {side: (hand, elbow, bar)}, pivot, bones, extra data
def heart_curve(t): return np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], -1)
def heart(at, s, depth):
    def one(hi):
        n, m = (420, 90) if hi else (26, 7); t = np.linspace(0, math.tau, n, endpoint=False) + (0 if hi else 0); ph = np.linspace(-math.pi / 2, math.pi / 2, m); q = heart_curve(t) * s; c0 = np.array([0, 0.]); r = np.cos(ph) ** .72; P = np.stack([(c0 + (q - c0) * k) for k in np.maximum(r, .004)]); y = depth * np.sin(ph)[:, None] * np.ones(n); return outward(skin(np.stack([P[..., 0] + at[0], y + at[1], P[..., 1] + at[2]], -1), cap=(True, True)))
    return pair(one)
def bar2(a, b, w, h=None, up=(0, 0, 1), r=2): h = h or w; return sweep([a, b], [(-w, -h), (w, -h), (w, h), (-w, h)], r, up, lo=2, arc=0, smooth_=False)
def thing(kind):
    if kind == "mender":
        C0 = np.array([0, -30, 940.]); s = 11.0; h = heart(C0, s, 88); t = np.linspace(0, math.tau, 60, endpoint=False) + .0; q = heart_curve(t) * (s + .55); path = np.stack([q[:, 0], 0 * t - 30, q[:, 1] + C0[2]], 1); band_ = sweep(path, [(-6, -15), (7, -15), (7, 15), (-6, 15)], 3, (0, 1, 0), closed=True, lo=26, arc=0)
        hz = 742; cup = turned([(0, -34), (14, -30), (20, -18), (15, -8), (34, 6), (52, 30), (50, 36), (0, 30)], [0, 6, 5, 4, 8, 4, 2, 0], (0, -30, hz), seg=11, arc=0); handle = limb([(-124, -30, hz - 14), (-60, -30, hz - 10), (0, -30, hz - 14), (60, -30, hz - 10), (124, -30, hz - 14)], [13, 11, 13, 11, 13], lo=5, seg=6)
        side = group([sweep([(g * x, -30 + yy, z + C0[2]) for x, yy, z in ((174, 0, 48), (141, -62, 31), (86, -93, 10), (36, -90, -36), (0, -55, -115))], [(-5, -4), (5, -4), (5, 5), (-5, 5)], 2, (g * .4, -1, .2), lo=6, arc=0) for g in (1, -1)] + [sweep([(g * x, -30 + yy, z + C0[2]) for x, yy, z in ((174, 0, 48), (141, 62, 31), (86, 93, 10), (36, 90, -36), (0, 55, -115))], [(-5, -4), (5, -4), (5, 5), (-5, 5)], 2, (g * .4, 1, .2), lo=6, arc=0) for g in (1, -1)])
        knob = turned([(0, 40), (12, 34), (15, 22), (9, 14), (20, 4), (20, -6), (0, -6)], [0, 5, 5, 3, 3, 2, 0], (0, -30, C0[2] + 5 * s + 14), seg=8, arc=0)
        def hp(t):
            p = t.p - C0; r = np.hypot(p[:, 0], p[:, 2]) / (13 * s); hl = np.clip((t.n @ unit(np.array([-.45, -.62, .62]))), 0, 1); v = .30 + .30 * smooth(-150, 80, p[:, 2]) + .34 * hl - .26 * r ** 2 + .16 * (noise(t.p, 46, 3, 2) - .5); c = ramp(v, (0, (104, 0, 22)), (.28, (184, 2, 36)), (.55, (232, 12, 50)), (.80, (255, 48, 74)), (1, (255, 138, 136))).astype(float)
            g1 = smooth(1, .7, np.hypot((p[:, 0] + 92) / 24, (p[:, 2] - 78) / 34)) * (np.abs(p[:, 1]) > 20); c = mix(c, np.array([255., 214, 206]), g1 * .85); return c, None, .5 + 0 * r, .96 + 0 * r, 0 * r
        sp = lambda f: spill(f, C0, 190, (255, 70, 80), .55)
        return dict(parts=[("thing", h, "thing", 1.1, True), ("cage", group([band_, side, knob]), "thing", .9), ("grip", group([cup, handle]), "thing", .9)], paint={"thing": hp, "cage": sp(GOLD), "grip": sp(GOLD)}, hands={"l": ((100, -30, 730), (196, -8, 600), (1, 0, 0)), "r": ((-100, -30, 730), (-196, -8, 600), (1, 0, 0))}, pivot=(0, -30, 730), bones=[], light=(C0, 300, (255, 70, 90), .34), top=1040)
    if kind == "plater":
        Y = -214; W0, ZB, ZT = 180, 84, 604
        def half(v): z = v; return W0 * np.where(z > .66, np.sqrt(np.clip(1 - ((z - .66) / .34) ** 2, 0, 1)), np.where(z < .42, np.sin(np.clip((z + .06) / .48, 0, 1) * math.pi / 2) ** .85, 1))
        def pt(x, z): return np.stack([x, Y + 52 * (x / W0) ** 2 + 18 * ((z - 380) / 270) ** 2, z], -1)
        def fn(u, v): w = half(v) + .5; return pt((u * 2 - 1) * w, ZB + (ZT - ZB) * v)
        plate = shell(fn, 9, 11, 12, (240, 340)); v = np.r_[np.linspace(0, 1, 60)]; w = half(v); L = np.concatenate([np.stack([w, ZB + (ZT - ZB) * v], 1), np.stack([-w, ZB + (ZT - ZB) * v], 1)[::-1]]); k = np.r_[True, np.linalg.norm(np.diff(L, axis=0), axis=1) > 1]; L = L[k]; path = pt(L[:, 0] * 1.0, L[:, 1])
        rim = sweep(path, [(-13, -13), (13, -13), (13, 13), (-13, 13)], 5, lambda p: np.tile([0, 1., 0], (len(p), 1)), closed=True, lo=26, arc=0); yb = Y - 6; boss = turned([(62, -8), (64, 4), (52, 12), (44, 14), (40, 30), (22, 46), (0, 52)], [0, 3, 3, 4, 10, 12, 0], (0, yb, 420), (0, -1, 0), seg=14, arc=1)
        def vee(z0, d): return sweep([pt(x, z) + np.array([0, -5, 0]) for x, z in ((-158, z0 + d), (-80, z0 + d * .42), (0, z0), (80, z0 + d * .42), (158, z0 + d))], [(-17, -5), (17, -5), (17, 5), (-17, 5)], 3, (0, -1, 0), lo=5, arc=0)
        ves = group([vee(236, 84)] + [rivet(pt(x * W0 * .80, z) + np.array([0, -6, 0]), (0, -1, 0), 11, 8, seg=6) for x, z in ((-.62, 560), (.62, 560), (0, 590), (0, 170))]); strap = group([sweep([(-112, Y + 26, 396), (-96, Y + 72, 396), (0, Y + 78, 396), (96, Y + 72, 396), (112, Y + 26, 396)], [(-9, -9), (9, -9), (9, 9), (-9, 9)], 3, (0, 0, 1), lo=6, arc=0)]); pads = group([both(turned([(74, -20), (80, -8), (70, 22), (40, 44), (0, 52)], [0, 5, 14, 14, 0], (g * 150, 8, 476), (g * .62, 0, .78), seg=12, arc=1, squash=(1, 1.15)), lambda m: m) for g in (1, -1)])
        def sp(t):
            c, *q = STEEL(t); x = t.p[:, 0]; z = t.p[:, 2]; sh = np.exp(-((x + .55 * (z - 420) + 70) / 26) ** 2) + .6 * np.exp(-((x + .55 * (z - 420) + 10) / 10) ** 2); c = c + (sh * (t.n[:, 1] < -.3) * 46)[:, None] * np.array([1., 1.02, 1.05]); return (c, *q)
        return dict(parts=[("thing", plate, "thing", 1.0), ("cage", group([rim, boss, ves]), "thing", 1.0), ("grip", strap, "thing", .6), ("pads", pads, "body", .9)], paint={"thing": lift(sp, .15), "cage": lift(GOLD, .2), "grip": LEA, "pads": STEEL}, hands={"l": ((66, Y + 76, 396), (190, -60, 400), (1, 0, 0)), "r": ((-66, Y + 76, 396), (-190, -60, 400), (1, 0, 0))}, pivot=(0, Y + 76, 396), bones=[], top=700)
    if kind == "smith":
        A, B = np.array([18, -206, 262.]), np.array([-196, -70, 806.]); d = unit(B - A); X = unit(np.cross([0, 1, 0], d)); X = X if X[0] > 0 else -X; Yv = np.cross(d, X); HC = B + d * 46; shaft = limb([A - d * 30, A, A + d * 235, A + d * 330, B], [15, 13, 14, 21, 23], lo=4, seg=7); pom = turned([(0, -20), (18, -14), (22, 0), (16, 12), (0, 14)], [0, 6, 6, 4, 0], A - d * 34, d, seg=8, arc=0)
        def sz(k): e = np.abs(np.asarray(k, float) - .5) * 2; return 1.0 + .16 * smooth(.40, .50, e) - .13 * smooth(.90, 1.0, e)      # a square block, the same at both ends: anything that flares to one side reads as an axe
        head = sweep([HC + X * x for x in (-152, -138, -74, -60, 60, 74, 138, 152)], [(-90, -84), (90, -84), (90, 84), (-90, 84)], 12, Yv * -1, size=sz, lo=9, arc=1); bands = group([sweep([HC + X * x + a_ for a_ in (d * 90 + Yv * 84, d * 90 - Yv * 84, -d * 90 - Yv * 84, -d * 90 + Yv * 84)], [(-24, -6), (24, -6), (24, 9), (-24, 9)], 3, X, closed=True, smooth_=False, arc=0) for x in (0,)] + [turned([(24, -26), (30, -10), (24, 8), (0, 10)], [0, 4, 3, 0], B - d * 26, d, seg=9, arc=0)])
        wrap = group([turned([(14, -34), (19, -30), (19, 30), (14, 34)], [0, 3, 3, 0], A + d * k, d, seg=8, arc=0) for k in (40, 210)])
        def hp(t):
            c, *q = DARKI(t); p = (t.p - HC) @ X; q0 = 152 + p; n = noise(t.p, 30, 5, 2); c = np.clip(c * 1.5 + [16, 20, 32], 0, 255); c = mix(c, np.array([206., 212, 226]) * (.5 + .6 * sun(t.n))[:, None], smooth(.35, .8, np.clip(rel(t.broad, 94), 0, 1)) * .8); k = smooth(84, 10, q0 + 34 * (n - .5)); c = mix(c, np.array([150., 20, 6]), smooth(112, 50, q0) * .75); c = mix(c, ramp(k, (0, (190, 30, 6)), (.4, (255, 96, 12)), (.75, (255, 176, 40)), (1, (255, 240, 150))).astype(float), smooth(.05, .4, k)); e = np.clip(k * 1.15, 0, 1) * .78; q[2] = e; return (c, *q)
        gA, gB = A + d * 210, A + d * 40
        return dict(parts=[("thing", head, "thing", 1.1), ("cage", bands, "thing", .9), ("grip", group([shaft]), "thing", .8), ("wrap", group([pom, wrap]), "thing", .8)], paint={"thing": hp, "cage": spill(BRZ, HC - X * 150, 150, (255, 120, 30), .5), "grip": SHAFT, "wrap": BRZ}, hands={"l": (gB, (150, -150, 330), d), "r": (gA, (-196, -100, 410), d)}, pivot=(gA + gB) / 2, bones=[], light=(HC - X * 150, 260, (255, 110, 30), .5), top=960, head=HC)
    if kind == "crankman":
        G0 = np.array([0, -30, 906.]); a = np.arange(7) * math.tau / 7; R1 = 136; rim = turned([(92, -34), (R1 - 4, -34), (R1 + 4, -25), (R1 + 4, 25), (R1 - 4, 34), (92, 34), (86, 25), (86, -25)], [2] * 8, G0, (0, 1, 0), (0, 0, 1), seg=18, ring=True, arc=0)
        teeth = group([sweep([G0 + np.array([math.cos(q), 0, math.sin(q)]) * k for k in (R1 - 6, R1 + 50)], [(-40, -30), (40, -30), (40, 30), (-40, 30)], 5, (0, 1, 0), size=lambda k: (1.10 - .34 * k, 1), lo=2, arc=0, smooth_=False) for q in a]); spokes = group([sweep([G0 + np.array([math.cos(q), 0, math.sin(q)]) * k for k in (20, 94)], [(-21, -17), (21, -17), (21, 17), (-21, 17)], 3, (0, 1, 0), lo=2, arc=0, smooth_=False) for q in np.arange(4) * math.pi / 2 + .4])
        hub = turned([(50, -30), (55, -22), (55, 24), (50, 33), (22, 37), (22, 49), (0, 51)], [0, 4, 4, 4, 3, 4, 0], G0, (0, -1, 0), (0, 0, 1), seg=12, arc=0); hubb = turned([(50, -2), (46, 34), (0, 36)], [0, 4, 0], G0, (0, 1, 0), (0, 0, 1), seg=10, arc=0); cr = G0 + np.array([66 * math.cos(1.0), -52, 66 * math.sin(1.0)])
        crank = group([sweep([G0 + np.array([0, -50, 0]), cr], [(-13, -8), (13, -8), (13, 8), (-13, 8)], 3, (0, 1, 0), lo=2, arc=0, smooth_=False), limb([cr, cr + np.array([0, -52, 0])], [11, 13], lo=2, seg=7)]); hz = 738; fork = group([limb([(-122, -30, hz - 14), (-60, -30, hz - 10), (0, -30, hz - 12), (60, -30, hz - 10), (122, -30, hz - 14)], [13, 12, 14, 12, 13], lo=5, seg=6)] + [sweep([(0, -30 + g * 8, hz - 12), (0, -30 + g * 56, hz + 26), (0, -30 + g * 56, G0[2] - 40), (0, -30 + g * 50, G0[2] + 26)], [(-15, -7), (15, -7), (15, 7), (-15, 7)], 3, (1, 0, 0) if 0 else (0, g * 1., .01), lo=6, arc=0) for g in (1,)])
        return dict(parts=[("thing", group([rim, teeth, spokes]), "spin", 1.0), ("wrap", group([hub, hubb]), "spin", .8), ("cage", crank, "spin", .9), ("grip", fork, "thing", .9)], paint={"thing": lift(BRASS, .34), "wrap": DARKI, "cage": BRZ, "grip": BRZ}, hands={"l": ((98, -30, 726), (196, -8, 598), (1, 0, 0)), "r": ((-98, -30, 726), (-196, -8, 598), (1, 0, 0))}, pivot=(0, -30, 726), bones=[("spin", "thing", tuple(G0))], top=1062)
    if kind == "ringer":
        B0 = np.array([0, -20, 992.]); post = group([sweep([(g * 176, -20, 470), (g * 176, -20, 700), (g * 172, -20, 940), (g * 160, -20, 1006)], [(-15, -15), (15, -15), (15, 15), (-15, 15)], 4, (0, 1, 0), lo=4, arc=0) for g in (1, -1)]); beam = sweep([(-212, -20, 1000), (-110, -20, 1024), (0, -20, 1034), (110, -20, 1024), (212, -20, 1000)], [(-19, -20), (19, -20), (19, 20), (-19, 20)], 5, (0, 0, 1), lo=7, arc=0)
        caps_ = group([turned([(26, -14), (27, 10), (0, 14)], [0, 4, 0], (g * 212, -20, 1000), (g, 0, -.2), seg=8, arc=0) for g in (1, -1)] + [turned([(18, -16), (23, -12), (23, 12), (18, 16)], [0, 3, 3, 0], (g * 176, -20, z), seg=8, arc=0) for g in (1, -1) for z in (500, 720)])
        bell = turned([(0, 0), (26, -2), (52, -18), (72, -56), (82, -120), (94, -168), (120, -206), (146, -226), (150, -238), (142, -246), (124, -240), (96, -200), (60, -90), (0, -70)], [0, 8, 16, 20, 20, 16, 14, 5, 5, 5, 8, 20, 20, 0], B0 + [0, 0, -10], seg=16, arc=0); hang = torus(20, 8, B0 + [0, 0, 0], (0, 1, 0), 8); ribs = group([turned([(k, -5), (k + 7, -4), (k + 7, 4), (k, 5)], [0, 2, 2, 0], B0 + [0, 0, z], seg=16, arc=0) for k, z in ((74, -76), (96, -180))]); clap = group([limb([B0 + [0, 0, -70], B0 + [0, 0, -224]], [8, 9], lo=2, seg=5), turned([(0, -34), (24, -26), (34, 0), (24, 24), (0, 32)], [0, 12, 14, 12, 0], B0 + [0, 0, -244], seg=9, arc=0)])
        return dict(parts=[("thing", group([bell, hang, ribs]), "spin", 1.1), ("cage", group([caps_]), "thing", .8), ("grip", group([post, beam]), "thing", .8), ("wrap", clap, "clap", .8)], paint={"thing": lift(GOLD, .30), "cage": BRZ, "grip": lambda t: planks(t, [(48, 20, 10), (98, 48, 24), (142, 78, 40), (196, 120, 66)], (240, 168, 100), (24, 9, 5), axis=2, ring=9), "wrap": DARKI}, hands={"l": ((176, -20, 606), (206, 20, 500), (0, 0, 1)), "r": ((-176, -20, 606), (-206, 20, 500), (0, 0, 1))}, pivot=(0, -20, 560), bones=[("spin", "thing", tuple(B0)), ("clap", "spin", tuple(B0 + [0, 0, -70]))], top=1060)

def make(kind):
    b = body_parts(); q = thing(kind); arms = {sd: arm(*q["hands"][sd], sd) for sd in "lr"}
    def rw(V): k = smooth(306, 200, V[:, 2]); return [("body", 1 - k), ("skirt", k)]
    def ankle(sd): return lambda V: (lambda k: [("foot_" + sd, 1 - k), ("shin_" + sd, k)])(smooth(78, 118, V[:, 2]))
    P = [Part("robe", b["robe"], "robe", rw, .9, sheet=60), Part("inner", b["inner"], "robe", rw, .4), Part("band", b["band"], "band", rw, .9), Part("mantle", b["mantle"], "robe", "body", 1.0, sheet=60), Part("belt", b["belt"], "belt", "body", .8), Part("buckle", b["buckle"], "belt", "body", .8), Part("clasp", b["clasp"], "belt", "body", .9), Part("hood", b["hood"], "robe", "head", 1.15), Part("eyes", b["eyes"], "eye", "head", 1.3, noao=True)]
    for sd, g in (("l", 1), ("r", -1)): P += [Part("boot_" + sd, b["boot"] if g > 0 else mirrored(b["boot"]), "boot", ankle(sd), .7), Part("hose_" + sd, b["leg"] if g > 0 else mirrored(b["leg"]), "hose", "shin_" + sd, .5), Part("sole_" + sd, b["sole"] if g > 0 else mirrored(b["sole"]), "boot", "foot_" + sd, .7), Part("sleeve_" + sd, arms[sd][0], "robe", "arm_" + sd, .9), Part("cuff_" + sd, arms[sd][1], "band", "arm_" + sd, .8), Part("glove_" + sd, arms[sd][2], "glove", "arm_" + sd, .9)]
    for x in q["parts"]: P.append(Part(x[0], x[1], x[0], x[2], x[3], **({"noao": True} if len(x) > 4 else {})))
    cl = cloth(kind); L = q.get("light"); lt = (lambda f: spill(f, L[0], L[1], L[2], L[3])) if L else (lambda f: f)
    def mdist(p): a = np.arctan2(p[:, 1] - 9, p[:, 0]); return p[:, 2] - (372 - mhem(a))
    paint = {"robe": lt(cl), "inner": lambda t: heavy(t, [(20, 10, 10), (40, 22, 20), (60, 34, 30), (84, 50, 42)]), "band": GOLD, "mantle": lt(trimmed(kind, mdist)), "belt": LEA, "buckle": GOLD, "clasp": GOLD, "hood": lt(hoodp(kind)), "eyes": eyep, **{f"{n}_{s}": v for s in "lr" for n, v in (("boot", LEA), ("hose", HOSE), ("sole", BRZ), ("sleeve", lt(cl)), ("cuff", GOLD), ("glove", LEA))}, **q["paint"]}
    B = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 280)), ("head", 1, (0, 14, 540)), ("arm_l", 1, tuple(SH)), ("arm_r", 1, tuple(SH * [-1, 1, 1])), ("leg_l", 0, (80, 8, 290)), ("leg_r", 0, (-80, 8, 290)), ("shin_l", 5, (81, 4, 174)), ("shin_r", 6, (-81, 4, 174)), ("foot_l", 7, (82, 8, 66)), ("foot_r", 8, (-82, 8, 66)), ("skirt", 1, (0, 0, 300)), ("thing", 0, tuple(map(float, q["pivot"])))]
    for n, par, at in q["bones"]: B.append((n, [x[0] for x in B].index(par), at))
    return dict(parts=P, PAINT=paint, BONES=B, SCALE=SCALE, FAR=1500, TEX=1024, KIND=kind, DATA=q)
