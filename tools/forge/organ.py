"""The Organ, sheet 18. Second boss: an iron crab that carries a copper water organ."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, line_dist
from crowdkit import *
SCALE = 5.8 / 602; FAR = 2500; TEX = 2048; GLOSS = 1024; F = -math.pi / 2
# ---- the hull
TW = [(188, -196, 196, -62, 152), (240, -192, 192, -56, 148), (322, -186, 186, -48, 142)]
tower = bodyform(TW, seg=30, lo_rows=4, n=3.2, hseg=560)
deck = bodyform([(314, -192, 192, -50, 145), (318, -200, 200, -56, 151), (340, -200, 200, -56, 151), (346, -196, 196, -53, 148)], seg=30, n=3.2, hseg=560)
slab = bodyform([(146, -196, 196, -92, 152), (151, -207, 207, -100, 162), (188, -207, 207, -100, 162), (194, -202, 202, -96, 157)], seg=30, n=3.2, hseg=580)
chin = bodyform([(150, -140, 140, -128, -20), (166, -158, 158, -150, -20), (198, -158, 158, -152, -20)], seg=18, n=2.6, hseg=420)
steps = group([turned([(100, 344), (100, 356), (95, 360), (60, 360)], [0, 5, 5, 0], (0, 40, 0), seg=22, arc=0), turned([(72, 358), (72, 376), (68, 380), (50, 382)], [0, 5, 5, 0], (0, 40, 0), seg=20, arc=0)])
def pt(form, z, x=None, y=None, back=False):
    """The spot on a bodyform straight ahead of (x, z) or straight beside (y, z)."""
    q = form[0].at(np.full(1440, float(z)), np.arange(1440) / 1440 * math.tau)
    if x is not None: s = q[(q[:, 1] > 40) == back]; return s[np.argmin(np.abs(s[:, 0] - x))]
    s = q[q[:, 0] > 0]; return s[np.argmin(np.abs(s[:, 1] - y))]
def studs(z, xs, r): return [rivet(pt(slab, z, x=x, back=True) + [0, -1, 0], (0, 1, 0), r, r * .8, seg=10) for x in xs]
def sside(y, r): p = pt(slab, 169, y=y); return [rivet(p * [s, 1, 1] - [s, 0, 0], (s, 0, 0), r, r * .75, seg=10) for s in (1, -1)]
rv = group(studs(169, (0,), 14) + studs(169, (-98, 98), 11) + studs(169, (-150, 150), 9) + sside(75, 10) + sside(130, 10) + [rivet((0, 158, 360), (0, 1, .1), 10, 7, seg=7)])
# ---- pipes with a mouth cut into them
def pipe(x, y, r, z0, z1, mz, mr, tris):
    fr = y - r
    def f(P, d):
        rr = np.hypot(P[:, 0] - x, P[:, 1] - y); outer = np.maximum(rr - r, np.maximum(z0 - P[:, 2], P[:, 2] - z1)); m = np.hypot(P[:, 0] - x, P[:, 2] - mz); front = P[:, 1] - (y - 2)
        rim = np.maximum(np.maximum(m - mr - 8.5, rr - r - 5.5), front); rim = np.maximum(rim, -(rr - r + 12)); o = np.minimum(outer, rim); hole = np.maximum(m - mr, P[:, 1] - y + r * .25); inner = np.maximum(rr - r + 11, np.maximum(mz - mr - 16 - P[:, 2], P[:, 2] - mz - mr - 14)); return np.maximum(np.maximum(o, -hole), -inner)
    c = Clay(0).box((x, y, (z0 + z1) / 2), (r + 8, r + 8, (z1 - z0) / 2 + 2)); c.also(f); return clay(c, tris, 2.0, 1)
def crownring(x, y, r, z, h, seg): return turned([(0, z + h - 16), (r - 12, z + h - 16), (r - 12, z + h - 3), (r - 7, z + h), (r + 3, z + h), (r + 7, z + h - 5), (r + 7, z + 5), (r + 3, z), (r - 3, z)], [0, 0, 3, 2, 4, 5, 5, 3, 0], (x, y, 0), seg=seg, arc=0)
CX, CY, CR, SX, SY, SR = 0, 38, 55, 101, -20, 45
pc = pipe(CX, CY, CR, 350, 566, 424, 36, 640); ps = pipe(SX, SY, SR, 336, 502, 385, 27, 500)
rc = crownring(CX, CY, CR, 562, 40, 24); rs_ = crownring(SX, SY, SR, 499, 35, 20)
# ---- the basin in front
def plan(a, g=0.0):
    """a from 0 (its left end) to pi (its right end), out to the front."""
    c, s = np.cos(a), np.sin(a); e = .52; return np.stack([(121 + g) * np.sign(c) * np.abs(c) ** e, -56 - (106 + g) * np.abs(s) ** e], -1)
def arch(x, w=44, h=17): return h * np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1)) if np.ndim(x) else h * math.sqrt(max(0, 1 - (x / w) ** 2))
def wall_top(x): return 241 + h_arch(x)
def h_arch(x): return 18 * smooth(56, 26, np.abs(x)) ** .8
AA = np.linspace(.03, math.pi - .03, 400); PL = plan(AA); sL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PL, axis=0), axis=1))]
def along(k, g=0.0):
    a = np.interp(np.asarray(k, float) * sL[-1], sL, AA); return plan(a, g)
def basinf(u, v): q = along(u, -9); z = 196 + (wall_top(q[..., 0]) + 2 - 196) * v; return np.stack([q[..., 0], q[..., 1], z], -1)
basin = shell(basinf, 25, 2, 10, (420, 40))
def outw(p): return unit(np.stack([p[:, 0] / 1.2, (p[:, 1] + 60) - .01, 0 * p[:, 0]], 1) * 1.0)
lipk = np.r_[np.linspace(0, .36, 9), np.linspace(.40, .60, 11), np.linspace(.64, 1, 9)]; lq = along(lipk, 1); lipp = np.c_[lq, wall_top(lq[:, 0]) + 5]
lip = sweep(lipp, [(-8, -7), (8, -7), (8, 7), (-8, 7)], 3, (0, 0, 1), lo=31, arc=0)
ribs = []
for x in (-112, -92, -72, -52, 52, 72, 92, 112):
    i = np.argmin(np.abs(PL[:, 0] - x) + 50 * (PL[:, 1] > -110)); y = PL[i, 1]; ribs.append(sweep([(x, y - 3, 196), (x, y - 3, 222), (x, y - 3, 238)], [(-3.6, -4), (3.6, -4), (3.6, 4), (-3.6, 4)], 1.5, (0, -1, 0), lo=2, arc=0, size=lambda k: (1 + 1.5 * k ** 5, 1)))
for s in (1, -1):
    for y in (-82, -106, -130): x = 119 if y > -120 else 112; ribs.append(sweep([(s * (x + 3), y, 196), (s * (x + 3), y, 222), (s * (x + 3), y, 238)], [(-3.6, -4), (3.6, -4), (3.6, 4), (-3.6, 4)], 1.5, (s, 0, 0), lo=2, arc=0, size=lambda k: (1 + 1.5 * k ** 5, 1)))
ribs = group(ribs); basin = (join([basin[0], ribs[0]]), basin[1])
boss_ = group([turned([(38, -8), (38, 3), (34, 6), (24, 4), (0, 4)], [0, 3, 3, 0, 0], (0, -164, 216), (0, -1, 0), seg=16, arc=0), turned([(24, 0), (24, 5), (21, 13), (13, 19), (0, 22)], [0, 3, 8, 8, 0], (0, -167, 214), (0, -1, 0), seg=14, arc=1)])
# ---- the scrolls
def spiral(c, n, t, r0, turns, a0, k=26):
    """Points curling in from the bottom, in the plane of t (sideways) and up."""
    a = a0 + np.linspace(0, turns * math.tau, k); r = r0 * (1 - .86 * np.linspace(0, 1, k) ** 1.0); return np.asarray(c, float) + np.asarray(t, float) * (r * np.cos(a))[:, None] + np.array([0, 0, 1.]) * (r * np.sin(a))[:, None]
def ribbon(lead, n, t, c, r0, turns, k, w, th, narrow, lo, nfn, disc):
    """A band from the middle out to a curl on each side."""
    from scipy.spatial import cKDTree
    sp = spiral(c, n, t, r0, turns, -math.pi * .62, k); lead = np.asarray(lead, float); p = np.concatenate([lead, sp]); N = len(lead); nc = np.array([nfn(q) for q in lead] + [n] * len(sp)); nc[N - 2] = unit(nc[N - 3] * .6 + n * .4); nc[N - 1] = n; M_ = np.array([-1, 1, 1.]); P = np.concatenate([p[::-1] * M_, p[1:]]); Q = np.concatenate([nc[::-1] * M_, nc[1:]]); kd = cKDTree(P)
    def up(q): d, j = kd.query(q, k=3); v = 1 / (d + 2); return unit((Q[j] * v[..., None]).sum(1))
    g = lambda q: abs(2 * q - 1); a, b = narrow; m = sweep(P, [(-w, -th), (w, -th), (w, th), (-w, th)], 5, up, lo=lo, arc=0, size=lambda q: (1 - .30 * float(smooth(a, b, g(q))) - .16 * float(smooth(b, 1, g(q))), 1 + .35 * float(smooth(a, 1, g(q)))))
    d = turned([(disc, -9), (disc, 1), (0, 1)], [0, 0, 0], c, n, seg=12, arc=0); return group([m, d, mirrored(d)])
def scrolls():
    n = unit(np.array([.56, -.83, 0])); lead = [(0, -171, 190), (28, -171, 194), (58, -170, 193), (80, -165, 186), (91, -160, 180), (102, -155, 187), (122, -145, 201), (146, -120, 211), (168, -96, 206), (184, -62, 196)]; return ribbon(lead, n, np.array([.83, .56, 0]), np.array([210, -12, 229.]), 35, 1.62, 30, 13.5, 11, (.56, .72), 91, lambda q: unit(np.array([q[0] * .35, q[1] + 20, 0])), 29)
def backscrolls():
    n = unit(np.array([.42, .91, 0])); lead = [(0, 157, 360), (45, 157, 354), (88, 157, 334), (118, 157, 302), (138, 157, 262), (154, 157, 222)]; return ribbon(lead, n, np.array([.91, -.42, 0]), np.array([192, 128, 229.]), 32, 1.5, 24, 13, 9, (.52, .68), 63, lambda q: unit(np.array([.42 * float(smooth(100, 175, q[0])), 1, 0])), 26)
scr = scrolls(); bscr = backscrolls(); 
def archrib(xc, hw, z0, ztop, w, th, at, d, lo=9):
    """An arch frame: at(x, z) gives the place on the wall."""
    a = np.linspace(math.pi, 0, 11); zc = ztop - hw; q = [(xc - hw, z0), (xc - hw, (z0 + zc) / 2)] + [(xc + hw * math.cos(b), zc + hw * math.sin(b)) for b in a] + [(xc + hw, (z0 + zc) / 2), (xc + hw, z0)]; return sweep([at(x, z) for x, z in q], [(-w, -th), (w, -th), (w, th), (-w, th)], min(w, th) * .5, d, lo=lo, arc=0)
bk = lambda x, z: pt(tower, z, x=x, back=True) + [0, 1, 0]
arcs = group([archrib(0, 35, 192, 316, 5, 6, bk, (0, 1, 0), 11), archrib(72, 27, 192, 296, 5, 6, bk, (0, 1, 0), 9), archrib(-72, 27, 192, 296, 5, 6, bk, (0, 1, 0), 9)] + [archrib(yc, 18, 192, 300, 4.5, 5, (lambda s: lambda y, z: pt(tower, z, y=y) * [s, 1, 1] + [s, 0, 0])(s), (s, 0, 0), 8) for s in (1, -1) for yc in (88, 124)])
# ---- the lit bays at the front corners
BN = unit(np.array([.70, -.71, 0])); BT = np.array([.71, .70, 0]); BC_ = np.array([155, -42, 0.])
def bay_at(x, z, o=0.0): return BC_ + BT * x + BN * o + np.array([0, 0, z])
def bay(s):
    pan = sweep([bay_at(0, z, -4) for z in (198, 240, 262)], [(-46, -26), (46, -26), (46, 12), (-46, 12)], 4, BN, lo=3, arc=0); dome = turned([(46, -34), (46, 8), (0, 8)], [0, 0, 0], bay_at(0, 266), BN, seg=20, arc=0)
    fr = archrib(0, 43, 196, 316, 8, 15, lambda x, z: bay_at(x, z, 6), BN, 15); sill = sweep([bay_at(x, 235, 12) for x in (-42, 0, 42)], [(-5, -8), (5, -8), (5, 8), (-5, 8)], 2, BN, lo=3, arc=0)
    lt = []
    for i, x in enumerate((-26, -8.7, 8.7, 26)):
        zt = 296 if i in (1, 2) else 282; lt.append(archrib(x, 8.6, 238, zt + 2, 2.0, 3.5, lambda a, z: bay_at(a, z, 11), BN, 7))
    g = group([pan, dome, fr, sill]); g = (join([g[0]] + [q[0] for q in lt]), g[1]); return g if s > 0 else mirrored(g)
bays = group([bay(1), bay(-1)])
def pane(s):
    o = []
    for i, x in enumerate((-26, -8.7, 8.7, 26)):
        zt = 296 if i in (1, 2) else 280
        def fn(u, v, x=x, zt=zt): w = (u - .5) * 2 * 8.6; zc = zt - 8.6; h = zc + np.sqrt(np.maximum(8.6 ** 2 - w ** 2, 0)); z = 239 + (h - 239) * v; return BC_ + BT * (x + w)[..., None] + BN * 9.4 + np.array([0, 0, 1.]) * z[..., None]
        o.append(shell(fn, 5, 3, 2, (16, 34)))
    return [p if s > 0 else mirrored(p) for p in o]
tower = (join([tower[0], arcs[0]]), tower[1])
# ---- water
wsec = [(-24, -8), (24, -8), (24, 8), (-24, 8)]
def fall(x, pts, w, inw=0): return sweep([(x - inw * float(smooth(370, 290, z)), y, z) for y, z in pts], [(-w, -9), (w, -9), (w, 9), (-w, 9)], 6, (0, -1, .35), lo=11, arc=1, size=lambda k: (1.10 - .16 * float(smooth(0, .45, k)) + .08 * k, .9 + .9 * k))
wc = fall(0, [(8, 410), (-14, 412), (-34, 406), (-55, 384), (-70, 340), (-80, 290), (-86, 238)], 33); ws = fall(SX, [(-36, 375), (-54, 377), (-72, 371), (-90, 350), (-103, 315), (-111, 280), (-113, 238)], 24, 9)
def lipw(x, y, z, r): return turned([(0, -10), (r * .8, -9), (r * .94, -2), (r * .84, 8), (r * .50, 14), (0, 16.5)], [0, 3, 4, 5, 6, 0], (x, y, z), unit(np.array([0, -.28, 1])), seg=13, squash=(1, .95), arc=0)
wc = group([wc, lipw(0, -8, 412, 34)]); ws = group([ws, lipw(SX, -52, 376, 25.5)])
pool = shell(lambda u, v: np.concatenate([along(u, -6) * (1 - v)[..., None] + np.stack([along(u, -6)[..., 0] * .9, 0 * u - 58], -1) * v[..., None], (0 * u + 247 + 10 * smooth(60, 20, np.abs(along(u, -6)[..., 0])) * smooth(1, .3, v))[..., None]], -1), 11, 3, 4, (200, 60))
def foam():
    c = Clay(1.6); rng = np.random.default_rng(4)
    for x0, y0, sp, n, h in ((0, -106, 62, 22, 30), (SX, -124, 26, 8, 15), (-SX, -124, 26, 8, 15)):
        for i in range(n):
            x = x0 + ((i + .5) / n * 2 - 1) * sp; y = y0 + (-1) ** i * rng.uniform(3, 20) - (6 if x0 == 0 else 0); y = max(y, -142); x = np.clip(x, -106, 106); e = 1 - abs(x - x0) / sp; c.ball((x, y, 249 + h * max(e, 0) ** .7 * rng.uniform(.6, 1)), rng.uniform(9, 14) + 3 * e)
    for i, x in enumerate(np.linspace(-108, 108, 13)): c.ball((x, -138 + 8 * abs(x / 112) ** 4, 250 + h_arch(x) * .75 + (i % 2) * 2), 12.5 + (i % 3) * 1.6)
    return clay(c, 860, 1.8, 1)
foam_ = foam()
# ---- candles
CAN = [(170, 54, 18, 393), (180, 20, 13.5, 376)]
def wax_(s):
    c = Clay(9)
    for x, y, r, zt in CAN: c.cap((x, y, 350), (x, y, zt - r * .75), r * 1.06, r * .98, k=5).box((x, y, zt - 8), (r * .72, r * .72, 8), 6, k=5)
    for x, y, z, r in ((160, 28, 348, 13), (196, 40, 349, 14), (190, 66, 349, 13), (165, 78, 348, 12), (186, 0, 348, 12), (150, 50, 347, 12)): c.ball((x, y, z), (r * 1.25, r * 1.25, r * .8))
    c.line([(196, 30, 350), (206, 30, 344), (209, 30, 326), (209, 30, 308)], [10, 9.5, 8, 9.5], k=7); c.line([(190, 70, 350), (206, 72, 345), (208, 72, 330)], [9, 9, 8.5], k=7); c.line([(176, -4, 350), (192, -14, 345), (198, -16, 324), (198, -16, 316)], [9, 8.5, 6.5, 7.5], k=7)
    c.line([(170, 36, 388), (170, 34, 368), (171, 33, 356)], [5, 5, 6.5], k=5); c.line([(156, 47, 386), (153, 44, 372)], [4.5, 5.5], k=5); m = clay(c, 420, 1.8, 1); return m if s > 0 else mirrored(m)
candles = group([wax_(1), wax_(-1)]); FL = [(s * x, y, zt + 3, h) for s in (1, -1) for (x, y, r, zt), h in zip(CAN, (30, 25))]; flames = group([flame(q[:3], q[3], q[3] * .29, 7, .12) for q in FL]); wicks = group([limb([(q[0], q[1], q[2] - 7), (q[0], q[1], q[2] + 5)], [2, 1.7], lo=2, seg=4, round_=(False, False)) for q in FL])
# ---- the crab
def shell_():
    c = Clay(14).ball((0, 14, 118), (178, 146, 58)).ball((0, 0, 104), (120, 130, 44)).ball((0, 120, 128), (96, 50, 38)); return clay(c, 520, 3, 1)
def head_():
    c = Clay(16).ball((0, -122, 150), (92, 52, 36)).ball((0, -148, 150), (54, 32, 30)); c.ball((50, -150, 163), 25, k=10).ball((-50, -150, 163), 25, k=10); c.ball((30, -154, 132), (34, 26, 15), k=8).ball((-30, -154, 132), (34, 26, 15), k=8)
    c.cap((0, -186, 172), (0, -188, 140), 2.2, 2.2, k=4, cut=True); return clay(c, 520, 2, 1)
def jaw_():
    c = Clay(8)
    for s in (1, -1): c.ball((s * 30, -140, 106), (33, 34, 21)).ball((s * 26, -132, 82), (30, 32, 15)).ball((s * 60, -128, 100), (22, 28, 20))
    for a, b in (((0, -190, 128), (0, -170, 64)), ((-70, -160, 91), (70, -160, 91)), ((48, -178, 122), (52, -160, 92)), ((-48, -178, 122), (-52, -160, 92))): c.cap(a, b, 2.4, 2.4, k=4, cut=True)
    m = clay(c, 340, 2, 1)
    for q in m: q.V += (0, -20, 4)
    return m
def eye_(s):
    at, d = np.array([s * 57, -168, 164.]), unit(np.array([s * .16, -1, .10])); return turned([(22, -26), (27, -10), (28, 4), (26, 12), (21, 15), (18, 11), (17, 4)], [0, 6, 6, 4, 3, 2, 0], at, d, seg=16, arc=0), turned([(18, 4), (16.5, 9), (9, 14), (0, 15.5)], [0, 4, 6, 0], at, d, seg=12, arc=0)
E1, E2 = eye_(1), eye_(-1); sock = group([E1[0], E2[0]]); lens = group([E1[1], E2[1]]); EP = [np.array([s * 57, -168, 164.]) for s in (1, -1)]
def plate(a, b, ra, rb, seg=11, sq=1.0, up=(0, -1, 0), cap_=True):
    """One armour segment from a to b with a rolled lip at the far end."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); return turned([(0, -ra * .42), (ra * .62, -ra * .30), (ra * .97, L * .16), (rb * .99, L * .72), (rb * 1.07, L * .84), (rb * 1.06, L + 1), (rb * .90, L + 3), (rb * .55, L - 6), (0, L - 6)], [0, ra * .3, ra * .4, 3, 3, 3, 2, 0, 0], a, b - a, up, seg=seg, squash=(1, sq), arc=0)
LEGS = {"a": [(156, 4, 128), (202, 2, 104), (232, 0, 58), (243, -4, 0)], "b": [(136, 84, 128), (170, 98, 104), (194, 108, 58), (203, 112, 0)], "c": [(92, 118, 130), (108, 142, 106), (120, 158, 60), (126, 164, 0)]}
def leg(k, s):
    h, kn, an, f = [np.array(p, float) for p in LEGS[k]]; q = .94 if k != "b" else .90; e = unit(f - an); th = plate(h - unit(kn - h) * 10, kn + unit(kn - h) * 5, 33 * q, 32 * q); sh1 = plate(kn - unit(an - kn) * 8, an + unit(an - kn) * 2, 28 * q, 29 * q); L = np.linalg.norm(f - an)
    ft = turned([(0, -8), (22 * q, -6), (25 * q, 6), (23 * q, L * .36), (12.5 * q, L - 3), (9 * q, L), (0, L)], [0, 5, 5, 8, 4, 3, 0], an, e, (0, -1, 0), seg=11, arc=0); r = [th, group([sh1, ft])]; return r if s > 0 else [mirrored(x) for x in r]
SH, WR, HG = np.array([136, -72, 142.]), np.array([140, -118, 118.]), np.array([98, -166, 110.])
def arm(s):
    d = unit(np.array([-.06, -.86, -.42])); cup = lambda a, L, ra, rb: turned([(0, -20), (ra * .7, -14), (ra, L * .2), (rb, L * .75), (rb * 1.05, L * .88), (rb * 1.03, L + 2), (rb * .84, L + 12), (rb * .4, L + 22), (0, L + 24)], [0, 8, 12, 3, 3, 4, 8, 0, 0], a, d, (1, 0, 0), seg=18, arc=0); g = [turned([(0, -10), (52, -8), (56, 4), (54, 14), (44, 18), (0, 18)], [0, 6, 6, 5, 3, 0], (134, -62, 143), unit(np.array([.10, -.95, -.18])), seg=18, arc=0), cup(SH + [3, -8, 2], 44, 50, 52), turned([(17, -8), (17, 4), (14, 9), (0, 13)], [0, 4, 5, 0], (182, -98, 128), unit(np.array([.96, -.16, .14])), seg=12, arc=0)]; g = [x if s > 0 else mirrored(x) for x in g]; return group(g[:2]), g[2]
FD = unit(np.array([-.52, -.78, -.42]))
CO_, CN_, CP0 = unit(np.array([-.80, -.60, 0])), unit(np.array([.60, -.80, 0])), np.array([172, -108, 0.])      # the claw lies in a plane: out along CO_, thickness along CN_
_cl = [(1195, 690), (1120, 700), (1040, 738), (975, 800), (938, 872), (934, 922), (956, 906), (966, 884), (984, 872), (990, 856), (1012, 858), (1020, 838), (1040, 830), (1054, 852), (1046, 902), (1022, 920), (1014, 938), (994, 938), (986, 960), (966, 962), (944, 986), (966, 1010), (1030, 1022), (1105, 1014), (1185, 980), (1244, 925), (1286, 850), (1276, 785), (1236, 726)]
CLQ = np.array([((1290 - x) / 2.143 * 1.14, (212 - (y - 580) / 2.143) * .93 - 3) for x, y in _cl]); _sm = lambda i0, i1: curve(CLQ[i0:i1], .6)
CLO = np.concatenate([curve(np.concatenate([CLQ[21:], CLQ[:6]]), .6), _sm(5, 14)[1:], _sm(13, 22)[1:-1]])
def cl2d(p):
    """Where a point lies in the claw's own plane."""
    q = (np.asarray(p, float) - CP0) * [1, 1, 1]; return np.stack([q @ CO_, q[:, 2]], 1), q @ CN_
def clsd(uv):
    from skimage.measure import points_in_poly
    from scipy.spatial import cKDTree
    d, _ = cKDTree(CLO).query(uv); return np.where(points_in_poly(uv, CLO), -d, d)
def claw():
    """Two hard shells in one piece: thick in the middle, thinning to a firm edge, with teeth inside the bite."""
    T, R_ = 41.0, 40.0; c = Clay(0); ps = np.concatenate([CP0 + CO_ * u + [0, 0, v] + CN_ * w for u, v in ((-4, 0), (186, 0), (-4, 160), (186, 160)) for w in (-52, 52)]).reshape(-1, 3); c.ball((110, -150, 80), 1); c.lo.append(ps.min(0)); c.hi.append(ps.max(0))
    def f(p, d):
        uv, w = cl2d(p); s_ = clsd(uv); t = T * (1 - .34 * smooth(70, 182, uv[:, 0])); rr = R_ * (1 - .45 * smooth(90, 170, uv[:, 0])); a = np.maximum(s_ + rr, 0); b = np.abs(w) * rr / t; return (np.hypot(a, b) - rr) * .85 + .8 * smooth(3.0, .6, np.abs(s_ + 9.5)) * (a > 0)
    c.also(f); return clay(c, 1150, 1.8, 1)
CW = claw()
# ---- joints and skin weights
def jawish(s):
    def f(V):
        q = V * [s, 1, 1]; d = (q - HG) @ unit(np.array([-.5, -.85, 0])); uv = cl2d(q)[0]; above = uv[:, 1] - 63; k = smooth(92, 128, uv[:, 0]) * smooth(-10, 10, above); return [("claw_" + "lr"[s < 0], 1 - k), ("jaw_" + "lr"[s < 0], k)]
    return f
def fallw(b, top): return lambda V: (lambda k: [(b, 1 - k), ("foam", k)])(smooth(top, 262, V[:, 2]))
parts = [Part("tower", tower, "copper", "body", .95), Part("deck", deck, "bronze", "body", .9), Part("slab", slab, "bronze", "body", .95), Part("chin", chin, "copper", "body", .6), Part("steps", steps, "copper", "body", .7), Part("rv", rv, "stud", "body", .9),
         Part("pc", pc, "pipe", "pipe_c", 1.05), Part("rc", rc, "rim", "pipe_c", 1), *[Part("ps" + s, ps if s == "l" else mirrored(ps), "pipe", "pipe_" + s, 1.05) for s in "lr"], *[Part("rs" + s, rs_ if s == "l" else mirrored(rs_), "rim", "pipe_" + s, 1) for s in "lr"],
         Part("basin", basin, "copper", "body", 1, sheet=70), Part("lip", lip, "bronze", "body", 1), Part("boss", boss_, "bronze", "body", 1.1), Part("scr", scr, "bronze", "body", 1.15), Part("bscr", bscr, "bronze", "body", .8), Part("bays", bays, "bronze", "body", 1.35),
         Part("fall_c", wc, "water", fallw("pipe_c", 395), 1.15), Part("fall_l", ws, "water", fallw("pipe_l", 360), 1.15), Part("fall_r", mirrored(ws), "water", fallw("pipe_r", 360), 1.15), Part("pool", pool, "water", "foam", .5), Part("foam", foam_, "foam", "foam", 1.1), Part("candles", candles, "wax", "body", 1), Part("wicks", wicks, "dark", "body", .5), Part("flames", flames, "flame", "flames", 1, noao=True),
         Part("under", shell_(), "crab", "body", .7), Part("head", head_(), "crab", "head", 1.15), Part("jaw", jaw_(), "bone", "head", 1), Part("sock", sock, "crab", "head", 1.2), Part("lens", lens, "glow", "eyes", 1.2, noao=True)]
for s, g in (("l", 1), ("r", -1)):
    A = arm(g); parts += [Part("arm_" + s, A[0], "crab", "arm_" + s, 1), Part("bolt_" + s, A[1], "stud", "arm_" + s, 1), Part("claw_" + s, CW if g > 0 else mirrored(CW), "claw", jawish(g), 1.2)]
    for k in "abc": L_ = leg(k, g); parts += [Part(f"th_{k}{s}", L_[0], "crab", f"th_{k}{s}", .85), Part(f"sh_{k}{s}", L_[1], "crab", f"sh_{k}{s}", .95)]
# ---- paint
GR = dict(tones=[(12, 21, 20), (38, 58, 54), (70, 99, 90), (128, 164, 148)], edge=(190, 160, 112), dark=(6, 11, 12), plate=46, gloss=.42, rust=.20); TN = dict(tones=[(46, 26, 12), (108, 64, 32), (168, 108, 56), (222, 160, 94)], edge=(250, 200, 134), dark=(26, 14, 6), plate=40, gloss=.45, rust=.26); CP = dict(tones=[(36, 18, 11), (86, 43, 24), (134, 72, 39), (200, 122, 70)], edge=(255, 182, 110), dark=(20, 9, 6), plate=44, gloss=.8, rust=.30)
def patches(p, seed, at, size=46, soft=.012):
    """Torn-edged patches of another metal. at = how much is covered."""
    q = p + (np.stack([noise(p, 13, seed + i, 2) for i in range(3)], 1) - .5) * 16; return smooth(at + soft, at - soft, 1 - noise(q, size, seed + 5, 2))
def metal(t, tones, edge, dark, gloss=.8, big_=.22, vein=.35, vsize=30, hi=.28, dent=.6, pct=94, ek=.62):
    n = t.n; big = noise(t.p, 60, t.seed + 1, 2); d1, d2, idn = cells(t.p, vsize, t.seed + 3, .95, .22); f = np.clip(rel(t.fine, pct), -1, 1); ao = smooth(.08, .92, t.ao); v = .05 + .66 * sun(n) ** 1.35 + big_ * (big - .5) + .05 * (idn - .5) + .08 * (noise(t.p, 9, t.seed + 2, 2) - .5); v = v * (.24 + .76 * ao)
    c = ramp(v, *zip((0, .30, .56, .90), tones)).astype(float); c = c * (1 + hi * smooth(.55, .85, noise(t.p, 42, t.seed + 7, 2)) * ao)[:, None]; L = (.42 + .62 * sun(n))[:, None]; on_ = smooth(.50, .68, noise(t.p, 40, t.seed + 8, 2)); c = mix(c, np.asarray(edge, float) * L, smooth(.05, .012, d2) * on_ * vein)
    c = mix(c, np.asarray(dark, float), np.clip(smooth(.30, .95, -f) * .7 + smooth(.40, .10, t.near) * .55, 0, 1)); e = smooth(.30, .74, f + .40 * (noise(t.p, 15, t.seed + 9, 2) - .5)) * smooth(.25, .6, t.ao); c = mix(c, np.asarray(edge, float) * (.62 + .45 * sun(n))[:, None], e * ek); s = shine(n, 16) * ao * gloss; c = c + s[:, None] * np.array([92, 66, 40.]); sd = t.seed
    return c, (lambda p: dent * (5 * noise(p, 30, sd + 21, 1) + 1.8 * noise(p, 12, sd + 22, 1))), np.clip((.40 + .30 * e + .25 * (big - .5)) * min(1, .35 + gloss * .6) * smooth(.15, .55, t.ao), 0, 1), 0 * v, 1 + 0 * v
def copper(green=.30, k=1.0, **o):
    d = {"tones": [(38, 18, 10), (98, 48, 24), (156, 82, 40), (226, 138, 76)], "edge": (250, 172, 98), "dark": (24, 10, 5), "gloss": .8, "vein": .15}; d.update({a: b for a, b in o.items() if a in ("tones", "edge", "gloss", "vein", "vsize")})
    def f(t):
        c, h, g, e, m = metal(t, **d); s = 7
        if green: v = (.35 + .75 * sun(t.n))[:, None]; w = patches(t.p, s + 3, green, 44, .02) * (.6 + .4 * smooth(.35, .65, noise(t.p, 9, s + 9, 2))) * (1 - .6 * smooth(.2, .8, np.clip(rel(t.fine, 95), -1, 1))); c = mix(c, np.array([255., 176, 104]) * v, smooth(.0, .5, w) * smooth(.95, .45, w) * .30); c = mix(c, np.array([104, 124, 96.]) * v * (.8 + .4 * noise(t.p, 10, 3, 2))[:, None] * (.3 + .7 * t.ao)[:, None], w * .82); g = g * (1 - .6 * w)
        return c * k, h, g, e, m
    return f
def crab(worn=lambda p: 0 * p[:, 0], spots=.24, bone=lambda p: 0 * p[:, 0]):
    def f(t):
        c, h, g, e, m = iron(t, **GR); b = iron(t, **TN)[0]; n1 = noise(t.p, 9, 71, 2); chips = patches(t.p, 21, spots, 24, .02) * .75 * smooth(.35, .9, np.clip(rel(t.fine, 95), 0, 1) + .55 * smooth(.62, .8, noise(t.p, 40, 33, 1))); c = c * (.88 + .24 * n1)[:, None]
        w = np.maximum(chips * smooth(.35, .7, noise(t.p, 60, 55, 1)), smooth(.42, .56, worn(t.p) + .55 * (noise(t.p * [1, 1, .6], 15, 91, 2) - .5))); w = np.maximum(w, bone(t.p)); c = mix(c, b, w); return c, h, g, e, m
    return f
def under(fn, a=.42):
    """For what gets lifted overhead: its underside is not painted black."""
    def f(t): t.n = unit(t.n * [1, 1, .62] + [0, 0, .24]); t.ao = a + (1 - a) * t.ao; t.near = a + (1 - a) * t.near; return fn(t)
    return f
def legw(p): return smooth(44, 4, p[:, 2]) * .84
def clawp(p): uv = cl2d(p * np.where(p[:, :1] < 0, [[-1., 1, 1]], [[1., 1, 1]]))[0]; sd = clsd(uv); u = uv[:, 0]; return np.maximum(smooth(92, 150, u + 22 * smooth(60, 20, uv[:, 1])), .26 * smooth(-6, -1, sd) + .30 * smooth(60, 110, u) * smooth(-16, -3, sd)) * .98
def bonep(t):
    t.ao = .35 + .65 * t.ao; t.near = .45 + .55 * t.near
    c, h, g, e, m = iron(t, [(34, 22, 12), (82, 58, 34), (132, 98, 62), (196, 156, 106)], (232, 190, 132), (18, 11, 6), plate=40, gloss=.2, rust=.2); return c * 1.15, h, g * .6, e, m
def waterp(t):
    p = t.p; big = np.abs(p[:, 0]) < 50; top = np.where(big, 408, 374); dn = np.clip((top - p[:, 2]) / (top - 250), 0, 1); u = p[:, 0] + 3 * np.sin(p[:, 2] / 31); a = noise(np.stack([u, 0 * u, p[:, 2] * .035], 1), 6.5, 3, 2); b = noise(np.stack([u, 0 * u, p[:, 2] * .05], 1), 3.2, 9, 1); v = .46 + .46 * (a - .5) + .20 * (b - .5) + .20 * (sun(t.n) - .5) - .10 * dn; v = v * (.55 + .45 * smooth(.1, .7, t.ao))
    c = ramp(v, (0, (26, 72, 74)), (.32, (56, 122, 120)), (.62, (98, 170, 164)), (.95, (184, 230, 222))).astype(float); st = smooth(.66, .82, b) * smooth(.45, .7, noise(p, 40, 4, 1)) * smooth(.55, .08, dn) * smooth(-.02, .10, dn); c = mix(c, np.array([224., 250, 246]), st * .75)
    c = mix(c, np.array([20., 66, 74]), smooth(.09, .0, dn) * .75 * smooth(.6, .2, t.ao)); c = mix(c, np.array([188., 234, 228]), smooth(.90, 1.0, dn + .10 * (a - .5)) * .7); wd = np.where(big, 33, 24.5); ed = smooth(.72, 1.0, np.abs(np.where(big, p[:, 0], np.abs(p[:, 0]) - SX)) / wd); c = mix(c, c * .62, ed * .6); return c, None, .75 + 0 * v, 0 * v, 0 * v
def foamp(t):
    b = np.clip(rel(t.broad, 92), -1, 1); v = .16 + .62 * sun(t.n) + .20 * b; v = v * (.35 + .65 * smooth(.1, .85, t.ao)); return ramp(v, (0, (30, 92, 92)), (.30, (66, 146, 142)), (.58, (122, 200, 190)), (.90, (204, 244, 232))).astype(float), None, .5 + 0 * v, 0 * v, 0 * v
def bayp(t):
    c, h, g, e, m = lamp(BRZ, BAYL, 34, k=.42)(t); q = t.p * np.where(t.p[:, :1] < 0, [[-1., 1, 1]], [[1., 1, 1]]) - BC_; x = q @ BT; o = q @ BN; z = q[:, 2]; w = np.zeros(len(z)); r = np.full(len(z), 9.)
    for i, x0 in enumerate((-26, -8.7, 8.7, 26)): zc = (296 if i in (1, 2) else 282) - 7.4; d = np.where(z > zc, np.hypot(x - x0, z - zc), np.abs(x - x0)); w = np.maximum(w, smooth(7.2, 6.1, d) * (z > 240)); r = np.minimum(r, d / 8)
    w = w * (o < 14.5) * (o > 4); zz = (z - 240) / 56; n = noise(t.p, 18, 2, 2) - .5; k = ramp(zz + .45 * n, (0, (255, 180, 34)), (.35, (255, 218, 92)), (.7, (255, 190, 48)), (1.05, (244, 130, 14))).astype(float); k = mix(k, np.array([238., 112, 10]), smooth(.55, .95, r) * .75); rec = smooth(12.4, 10.6, o) * (np.abs(x) < 40) * (z > 238) * (1 - w); c = mix(c, c * .5, rec * .7); c = mix(c, k, w); return c, h, g * (1 - w), np.maximum(e, w), m
def lensp(t): d = np.min([np.linalg.norm((t.p - e - [0, -14, 3]), axis=1) for e in EP], 0) / 19; return ramp(d, (0, (255, 236, 120)), (.45, (255, 204, 44)), (.85, (255, 150, 14)), (1.1, (232, 92, 4))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
def lamp(fn, ps_, r, col=(255, 140, 34), k=.55):
    ps_ = [np.asarray(q, float) for q in ps_]
    def f(t):
        c, *o = fn(t); w = 0
        for q in ps_: v = q - t.p; d = np.linalg.norm(v, axis=1); w = np.maximum(w, np.exp(-(d / r) ** 2) * np.clip(.35 + .65 * (t.n * v).sum(1) / np.maximum(d, 1e-6), 0, 1) * k)
        return (c * (1 - w * .2)[:, None] + np.asarray(col, float) * w[:, None], *o)
    return f
BAYL = [bay_at(0, 262, 26) * [s, 1, 1] for s in (1, -1)]
def inside(fn, cs):
    """The throat of a pipe is nearly black."""
    def f(t):
        c, h, g, e, m = fn(t); w = 0
        for x, y, r, z, mr in cs: rr = np.hypot(t.p[:, 0] - x, t.p[:, 1] - y); w = np.maximum(w, smooth(r - 5, r - 9.5, rr) * (np.abs(t.p[:, 2] - z) < mr + 20))
        c = mix(c, np.array([20., 11, 9]), w * .93); return c, h, g * (1 - w), e, m
    return f
def basinp(t):
    c, h, g, e, m = copper(0, .9)(t); q = t.near; c = mix(c, c * .45, smooth(.75, .45, q) * .8); return c, h, g, e, m
COP = copper(.25); BRZ = copper(.13, 1.06, tones=[(44, 20, 10), (110, 54, 26), (170, 92, 46), (238, 152, 86)], edge=(255, 186, 108), plate=34, rust=.24); STD = copper(0, 1.1, tones=[(62, 30, 11), (134, 72, 31), (198, 118, 56), (255, 186, 102)], edge=(255, 206, 122), gloss=1.0, rust=.12)
PIP = copper(.30, 1.08, tones=[(40, 19, 10), (102, 50, 25), (160, 84, 41), (228, 142, 80)], rust=.36, plate=30, gloss=.75); WX = lambda t: wax(t, [(150, 92, 40), (214, 160, 90), (246, 210, 146), (255, 236, 188)], (246, 170, 74), (156, 92, 36), soft=.3)
th = [(CX, CY, CR, 424, 36), (SX, SY, SR, 385, 27), (-SX, SY, SR, 385, 27)]
PAINT = {"tower": copper(.24, .80), "deck": BRZ, "slab": copper(.24), "chin": copper(0, .62), "steps": COP, "rv": STD, "pc": inside(PIP, th), "psl": inside(PIP, th), "psr": inside(PIP, th), "rc": BRZ, "rsl": BRZ, "rsr": BRZ, "basin": basinp, "lip": BRZ, "boss": STD, "scr": lamp(BRZ, BAYL, 40, k=.25), "bscr": BRZ, "bays": bayp, "fall_c": waterp, "fall_l": waterp, "fall_r": waterp, "pool": foamp, "foam": foamp, "candles": lamp(WX, [np.array(q[:3]) + [0, 0, 8] for q in FL], 34, (255, 200, 90), .45), "wicks": lambda t: heavy(t, [(30, 16, 8), (60, 34, 18), (90, 54, 30), (130, 84, 50)]), "flames": many_flames(FL),
         "under": crab(bone=lambda p: smooth(98, 78, p[:, 2] + 14 * (noise(p, 30, 8, 1) - .5)) * .9), "head": lamp(crab(), [e + [0, -24, 0] for e in EP], 24, k=.35), "jaw": bonep, "sock": lamp(crab(spots=.36), [e + [0, -18, 0] for e in EP], 22, k=.6), "lens": lensp}
for s in "lr": PAINT.update({"arm_" + s: under(crab(spots=.30), .3), "bolt_" + s: STD, "claw_" + s: under(crab(clawp, .30))}); PAINT.update({f"th_{k}{s}": crab(spots=.26) for k in "abc"}); PAINT.update({f"sh_{k}{s}": crab(legw, .26) for k in "abc"})
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 20, 150)), ("head", 1, (0, -90, 145)), ("pipe_c", 1, (CX, CY, 352)), ("pipe_l", 1, (SX, SY, 338)), ("pipe_r", 1, (-SX, SY, 338)), ("foam", 1, (0, -100, 246)), ("flames", 1, (0, 40, 380)), ("eyes", 2, (0, -168, 164))]
for s, g in (("l", 1), ("r", -1)): i = len(BONES); BONES += [("arm_" + s, 1, tuple(SH * [g, 1, 1])), ("claw_" + s, i, tuple(WR * [g, 1, 1])), ("jaw_" + s, i + 1, tuple(HG * [g, 1, 1]))]
for k in "abc":
    for s, g in (("l", 1), ("r", -1)): i = len(BONES); h, kn, an, f = [np.array(p, float) * [g, 1, 1] for p in LEGS[k]]; BONES += [(f"th_{k}{s}", 1, tuple(h)), (f"sh_{k}{s}", i, tuple(kn))]
