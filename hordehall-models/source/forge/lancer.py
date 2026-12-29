"""The ice lancer, sheet 26. A knight of blue ice under dripping wax, hall 4."""
import numpy as np, math
from scipy.spatial import ConvexHull
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, line_dist
from crowdkit import *
SCALE = 2.0 / 857; FAR = 1900; TEX = 1024; F = -math.pi / 2


# ---- cut ice (from the Warden)
def planes(pts): e = ConvexHull(np.array(pts, float)).equations; return e[:, :3], e[:, 3]
def crystal(hulls, tris, step=2.0, k=2.0, soft=()):
    c = Clay(k); P = np.concatenate([np.array(h, float) for h in hulls]); c.ball(P.mean(0), 1); c.lo.append(P.min(0)); c.hi.append(P.max(0)); E = [planes(h) for h in hulls]
    for q in soft: c.ball(*q)
    def f(p, d):
        for n, o in E: e = (p @ n.T + o).max(1); h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
        return d
    c.also(f); return clay(c, tris, step, 1)
def ridge(hulls, w):
    """How close a point lies to an edge between two cut faces, 1 on the edge; and a number for each face."""
    E = [planes(h) for h in hulls]
    def f(p):
        D = np.array([(p @ n.T + o).max(1) for n, o in E]); i = np.argmin(D, 0); e = np.zeros(len(p)); k = np.zeros(len(p))
        for j, (n, o) in enumerate(E):
            q = i == j
            if not q.any(): continue
            d = p[q] @ n.T + o; a = np.argmax(d, 1); g = d[np.arange(len(a)), a][:, None] - d; cs = n[a] @ n.T; g = np.where(cs > .97, 1e9, g / np.sqrt(np.maximum(1 - cs ** 2, 1e-6))); e[q] = smooth(w, w * .25, g.min(1)); m = np.round(n[a] * 40) @ np.array([12.99, 78.23, 37.72]); k[q] = np.modf(np.abs(np.sin(m + j) * 4375.5))[0]
        return e, k
    return f
def sym(pts): return [p for q in pts for p in ([q] if q[0] == 0 else [q, (-q[0], q[1], q[2])])]
def flip(pts): return [(-x, y, z) for x, y, z in pts]
def slab(front, d):      # a plate: its front corners, and the same corners a little behind
    f = [np.array(p, float) for p in front]; return [tuple(p) for p in f] + [tuple(p + np.array(d, float)) for p in f]

def gh(hulls, c, s): c, s = np.array(c, float), np.array(s, float); return [[tuple(c + (np.array(p, float) - c) * s) for p in h] for h in hulls]      # bigger, before it is cut
def gp(p, c, s):
    c, s = np.array(c, float), np.array(s, float)
    for m in p: m.V = c + (m.V - c) * s
    return p
HC, HS = (0, 0, 688), (1.16, 1.16, 1.13); TC, TS = (0, 0, 560), (1.32, 1.22, 1.0); KC, KS_ = TC, (1.22, 1.20, 1.0); SC_, SS = (0, 8, 672), (1.22, 1.18, 1.10)
# ---- head
helm = gp(turned([(33, 688), (34, 712), (44, 717), (46, 728), (42, 734), (45, 744), (48, 768), (44, 790), (30, 806), (0, 812)], [0, 3, 4, 4, 3, 6, 16, 14, 12, 0], (0, 6, 0), seg=11, arc=0, fine=None), HC, HS)
VIS = [sym([(0, -93, 746), (0, -66, 784), (0, -62, 688), (54, -14, 768), (55, -12, 746), (44, 2, 772), (46, 2, 744), (20, -10, 700)])]; VIS = gh(VIS, HC, HS)
visor = crystal(VIS, 70, 1.8, 1.6); hinge = gp(group([turned([(12, -8), (12, 5), (8, 8), (0, 8)], [0, 3, 2, 0], (s * 50, -4, 759), (s, 0, 0), seg=8, arc=0) for s in (1, -1)]), HC, HS)
def plume():
    c = Clay(9); c.ball((0, 10, 800), (50, 48, 20)); rng = np.random.default_rng(3)
    for i, (a, l) in enumerate(((-2.5, 34), (-2.0, 14), (-1.35, 22), (-.75, 12), (-.25, 40), (.35, 16), (.9, 46), (1.5, 24), (2.0, 42), (2.7, 18), (3.2, 40))):
        u = np.array([math.cos(a), math.sin(a)]); r = lambda k, z: (u[0] * 49 * k, 7 + u[1] * 47 * k, z); c.line([r(.72, 808), r(.98, 796), r(1.03, 782), r(1.03, 786 - l * .85), r(1.0, 780 - l * 1.45)], [11, 11, 9, 8, 7], k=8)
    c.cap((0, 4, 812), (0, 4, 846), 30, 25, k=7); c.line([(-24, -10, 846), (-30, -14, 826), (-31, -15, 812)], [9, 9, 8], k=5); c.line([(22, 16, 846), (28, 20, 830)], [9, 8], k=5); return clay(c, 224, 1.9, 1)
PLUME = gp(plume(), HC, HS)
FLZ = 688 + (846 - 688) * 1.13; FLM = bodyform([(FLZ - 4 + z, x - a, x + a, 4 - a, 4 + a) for z, a, x in ((0, 13, 0), (18, 27, -3), (40, 28, -3), (68, 18, 3), (92, 8, 8), (112, 1, 6))], seg=6, n=2.0, hseg=60)
_a = np.linspace(0, math.tau, 40, endpoint=False)
def gz(y): return 686 + .40 * y
gorget = gp(sweep(np.stack([64 * np.cos(_a), 1 + 62 * np.sin(_a) - 8 * smooth(.8, 1, -np.sin(_a)), gz(56 * np.sin(_a)) - 8 * smooth(.75, 1, -np.sin(_a))], 1), [(-15, -8), (15, -8), (15, 8), (-15, 8)], 5, lambda p: unit((p - [0, 2, 640]) * [1, 1, .4]), closed=True, lo=12, arc=0), HC, (1.14, 1.14, 1.05))

# ---- trunk
B0 = [(462, -56, 56, -46, 44), (500, -59, 59, -50, 46), (535, -53, 53, -48, 42), (590, -68, 68, -58, 50), (630, -78, 78, -56, 52), (665, -60, 60, -42, 44), (694, -34, 34, -24, 34)]; B0 = [(z, a * 1.30, b * 1.30, c * 1.20, d * 1.20) for z, a, b, c, d in B0]
body = bodyform(B0, seg=12, lo_rows=6, n=2.2, hseg=340)
CHF = [sym([(0, -60, 540), (0, -88, 602), (0, -66, 662), (72, -36, 612), (66, -30, 655), (50, -10, 600), (40, -10, 650), (0, -20, 560)])]; CHB = [sym([(0, 50, 530), (0, 72, 600), (0, 56, 655), (72, 34, 612), (66, 26, 655), (50, 10, 600), (0, 20, 560)])]; CHF, CHB = gh(CHF, TC, TS), gh(CHB, TC, TS)
chest = crystal(CHF, 60, 2, 1.8); back = crystal(CHB, 50, 2, 1.8)
belt = hoop(body, 484, 518, 11, 16, r=4); buckle = turned([(27, -8), (27, 3), (22, 8), (12, 12), (0, 13)], [0, 4, 3, 6, 0], (0, -77, 501), (0, -1, 0), seg=10, arc=0)
studs = group([rivet(*on(body, 501, F + a, 10), 8, 6, seg=5) for a in (.85, -.85, math.pi, math.pi + .75, math.pi - .75)])
# the skirt of plates: a long blade in front and behind, two layers at each side
TF = [slab([(0, -74, 492), (40, -60, 490), (-40, -60, 490), (0, -100, 366), (52, -84, 350), (-52, -84, 350), (0, -92, 262)], (0, 11, 2))]; TB = [slab([(0, 62, 490), (38, 50, 488), (-38, 50, 488), (0, 88, 366), (56, 68, 352), (-56, 68, 352), (0, 78, 272)], (0, -11, 2))]; TF, TB = gh(TF, KC, KS_), gh(TB, KC, KS_)
tf = crystal(TF, 44, 2, 1.6); tb = crystal(TB, 44, 2, 1.6)
def tass(z0, z1, r0, r1, a0, a1, drop, th=8, nu=4):
    def fn(u, v): a = a0 + (a1 - a0) * u; zb = z1 - drop * (1 - np.abs(2 * u - 1)) ** 1.0; k = v ** 1.15; q = r0 + (r1 - r0) * k; w = 1 + .05 * (1 - np.abs(2 * u - 1)); return np.stack([(q * np.cos(a)) * w, -2 + q * .86 * np.sin(a) * w, z0 + (zb - z0) * v], -1)
    return shell(fn, nu + 1, 3, th, (110, 90))
up_l = tass(488, 436, 58, 92, F + .52, .80, 16, nu=3); lo_l = tass(470, 372, 56, 104, F + .40, 1.02, 22, nu=3); lob = tass(480, 386, 52, 84, .85, 1.36, 6, nu=2)
SKL = gp(group([up_l, lo_l, lob]), KC, KS_)
# ---- wax over the shoulders, and the frosted cape it sits on
OPEN = .62
def capefn(u, v): a = (F + OPEN - .10) + (math.tau - 2 * OPEN + .20) * u; sd = np.abs(np.cos(a)) ** 1.5; q = v ** .8; zb = 562 - 34 * sd + 20 * np.abs(((u * 13) % 1) - .5) * 2; rx, ry = 52 + (58 + 38 * sd) * q, 48 + 36 * q; return np.stack([rx * np.cos(a), 8 + ry * np.sin(a), 672 + (zb - 672) * v ** 1.3], -1)
cape = gp(shell(capefn, 14, 3, 6, (420, 90)), SC_, SS)
def mantle():
    c = Clay(20); A = np.linspace(F + OPEN + .02, F + math.tau - OPEN - .02, 17); L = [30, 84, 0, 40, 104, 0, 62, 26, 0, 58, 0, 40, 92, 0, 48, 98, 24]; Q = []
    for a, l in zip(A, L):
        sd = abs(math.cos(a)) ** 1.5; P = lambda rx, ry, z: np.array([rx * math.cos(a), 8 + ry * math.sin(a), z]); q = [P(42, 38, 660), P(66 + 12 * sd, 54, 650 - 3 * sd), P(88 + 20 * sd, 68, 630 - 5 * sd), P(102 + 21 * sd, 78, 608 - 6 * sd)]; Q.append(q)
        c.line(q, [12, 17, 18, 12])
        if l: c.line([q[3], P(107 + 23 * sd, 83, 600 - 8 * sd - l * .5), P(109 + 24 * sd, 85, 600 - 9 * sd - l)], [14, 11.5, 9.5], k=9)
    for q, r in zip(Q[:-1], Q[1:]):
        for i, w in enumerate((12, 17, 18, 12)): c.cap(q[i], r[i], w)
    return gp(clay(c, 606, 2.4, 2), SC_, SS)
MAN = mantle()

# ---- arms
ELB = np.array([116, 16, 515.]); ELR = np.array([-122, -12, 512.]); LX, LY, HZ = -155, -135, 532.
up_a = limb([(88, 10, 628), (104, 14, 575), ELB], [31, 27, 24], lo=4, seg=8); ring1 = torus(25, 7.5, (111, 14, 541), (.2, .02, -1), 8)
def bracer(E, W, seg=9): d = unit(W - E); L = np.linalg.norm(W - E); return turned([(24, -4), (32, 10), (28, L - 22), (24, L - 8)], [0, 6, 4, 0], E, d, seg=seg, arc=0)
def cuffs(E, W): d = unit(W - E); L = np.linalg.norm(W - E); return group([torus(33, 12, E + d * 16, unit(d + np.array([.25 * np.sign(E[0]), 0, .1])), 10), turned([(24, L - 28), (34, L - 24), (38, L - 8), (33, L), (20, L)], [0, 4, 5, 3, 0], E, d, seg=9, arc=0)])
WL = np.array([133, 2, 412.]); WR = np.array([LX + 14, LY + 50, HZ - 2.])
fo_l, cu_l, fo_r, cu_r = bracer(ELB, WL), cuffs(ELB, WL), bracer(ELR, WR), cuffs(ELR, WR)
def handl():
    c = Clay(6); c.cap((134, 0, 408), (136, -6, 380), 17, 20); c.ball((136, -6, 376), (15, 25, 20))
    for i in range(4): c.line([(140, -26 + i * 13, 366), (145, -28 + i * 13, 346), (138, -30 + i * 12, 328 + (i == 3) * 8), (126, -30 + i * 11, 322 + (i == 3) * 8)], [9, 8.5, 8, 6.5], k=2.5)
    c.line([(126, -24, 384), (116, -34, 366), (118, -36, 348)], [8.5, 8, 6.5], k=4); return clay(c, 190, 1.7, 1)
def handr():
    c = Clay(6); c.cap(WR + [0, 6, 0], (LX + 6, LY + 24, HZ), 18, 24)
    for i in range(4): c.line([(LX + 24, LY + 6, HZ + 27 - i * 17), (LX + 14, LY - 20, HZ + 27 - i * 17), (LX - 12, LY - 20, HZ + 27 - i * 17), (LX - 24, LY + 2, HZ + 26 - i * 17)], [9, 10, 10, 8.5], k=2.5)
    c.line([(LX - 6, LY + 26, HZ + 14), (LX - 24, LY + 12, HZ + 34)], [11, 9], k=5); return clay(c, 190, 1.8, 1)
HL, HR_ = gp(handl(), (133, -6, 402), (1.2, 1.2, 1.12)), gp(handr(), (LX, LY, HZ), (1.18, 1.18, 1.1))

# ---- the lance
def octo(r, z0, z1, r1=None, seg=8): return turned([(r, z0), (r1 or r, z1)], 0, (LX, LY, 0), seg=seg, arc=0, ring=False)
LTIP = []; _r = np.random.default_rng(6)
def bladehull():
    P = []
    for z, r in ((676, 42), (704, 38), (806, 27), (905, 12)):
        for i in range(6): a = i * math.tau / 6 + .3 + .25 * math.sin(z); q = r * (1 + .10 * math.sin(i * 3.7 + z)); P.append((LX + q * math.cos(a), LY + q * math.sin(a), z + 9 * math.sin(i * 2.3)))
    return P + [(LX, LY, 957)]
BLH = gh([bladehull()], (LX, LY, 676), (1.42, 1.42, 1.20)); blade = crystal(BLH, 70, 2, 1.4)
def shaft(z0, z1): return turned([(0, z0), (17.5, z0), (17.5, z1), (0, z1)], 0, (LX, LY, 0), seg=6, arc=0, hseg=96)
BREAK = 388
s_lo, s_hi = shaft(66, BREAK), shaft(BREAK, 680); pom = turned([(16, 42), (28, 47), (31, 58), (28, 69), (16, 75)], [0, 5, 6, 5, 0], (LX, LY, 0), seg=8, arc=0); PH = [[(LX + r * math.cos(i * math.tau / 6), LY + r * math.sin(i * math.tau / 6), z) for z, r in ((50, 19), (30, 28), (1, 10)) for i in range(6)]]; pomt = crystal(PH, 34, 1.8, 1.2)
def lwax():
    c = Clay(8); n = 10
    for i in range(n):
        a = i * math.tau / n; u = np.array([math.cos(a), math.sin(a), 0]); o = np.array([LX, LY, 0.]); l = (44, 8, 16, 34, 6, 12, 40, 10, 26, 6)[i]; c.ball(o + u * 32 + [0, 0, 678 + 4 * math.sin(i * 2)], (18, 18, 15)); c.line([o + u * 38 + [0, 0, 668], o + u * 34 + [0, 0, 656 - l * .45], o + u * 29 + [0, 0, 650 - l * 1.15]], [13, 11, 9])
    c.ball((LX - 32, LY + 8, 694), (10, 10, 13)); return clay(c, 190, 1.9, 1)
LWX = lwax()

# ---- legs: thigh, knee, shin, foot
KX = 55
thigh = limb([(44, -4, 482), (46, -10, 400), (48, -10, 300), (KX, -6, 246)], [(42, 44), (40, 42), (34, 37), (30, 32)], lo=4, seg=8)
KN = [[(KX, -54, 250), (KX, -36, 286), (KX, -28, 204), (KX + 31, -14, 254), (KX - 31, -14, 254), (KX + 27, 12, 262), (KX - 27, 12, 262), (KX + 27, 12, 238), (KX - 27, 12, 238), (KX + 18, -10, 276), (KX - 18, -10, 276)]]; KN = gh(KN, (KX, -6, 246), (1.38, 1.30, 1.18)); knee = crystal(KN, 60, 1.9, 1.6); kneeb = turned([(30, 230), (42, 235), (42, 265), (30, 270)], [0, 4, 4, 0], (KX, 0, 0), seg=9, arc=0)
shin = turned([(28, 52), (26, 80), (29, 110), (39, 165), (44, 196), (47, 207), (34, 218), (26, 236)], [0, 8, 10, 14, 4, 4, 4, 0], (KX, 4, 0), seg=8, squash=(1, 1.08), arc=0)
AN = [[(KX, -26, 78), (KX, -34, 58), (KX, -24, 36), (KX + 27, -4, 66), (KX - 27, -4, 66), (KX + 24, 24, 72), (KX - 24, 24, 72), (KX, 36, 66), (KX, 32, 44), (KX + 22, 4, 44), (KX - 22, 4, 44)]]; AN = gh(AN, (KX, 4, 56), (1.36, 1.2, 1.15)); ank = crystal(AN, 60, 1.8, 1.6)
def foot_():
    c = Clay(12); R_ = rot("z", -7); c.ball((KX + 7, -48, 18), (40, 58, 31), R_).ball((KX + 1, 8, 24), (27, 30, 36)).cap((KX, 4, 50), (KX + 3, -22, 40), 20, 19); c.also(lambda P, d: np.maximum(d, 1 - P[:, 2])); return clay(c, 130, 2.0, 1)
FT = gp(foot_(), (KX, 0, 0), (1.2, 1.12, 1.15))
def capr(): a = np.linspace(-.25, math.pi + .25, 24); p = np.stack([KX + 4 + 41 * np.cos(a), -34 + 8 * np.sin(a) + 0 * a, 10 + 38 * np.sin(a)], 1); return sweep(p, [(-6, -3.5), (6, -3.5), (6, 3.5), (-6, 3.5)], 2, lambda p: unit((p - [KX + 4, -26, 8]) * [1, .3, 1]), lo=6, arc=0)
CAPR = gp(capr(), (KX, 0, 0), (1.2, 1.12, 1.15))

def two(n, q, m, b, **k): return [Part(n + "_" + s, q if s == "l" else mirrored(q), m, (b + "_" + s) if isinstance(b, str) else b(s), **k) for s in "lr"]
armw = lambda E, a, f: bend_weights((np.sign(E[0]) * .1, 0, -1), E + [0, 0, 8], 10, a, f)
up_r = limb([(-88, 10, 628), (-106, 4, 575), ELR], [31, 27, 24], lo=4, seg=8); ring1r = torus(25, 7.5, (-114, -2, 541), (-.2, -.2, -1), 8)
thw = lambda s: bend_weights((0, 0, -1), (0, 0, 179), 12, "leg_" + s, "shin_" + s)
# ---- a stocky guard: every piece is moved and widened from the sheet's slim knight, the height stays
KX2 = 78; HIP = 340.
AF = {"trunk": ((0, 0, 478), (0, 0, HIP), (1.20, 1.16, 1.12)), "gorget": ((0, 0, 690), (0, 0, 577), (1.40, 1.35, 1.20)), "mantle": ((0, 8, 672), (0, 8, 560), (1.28, 1.20, 1.10)), "skirt": ((0, 0, 484), (0, 0, 347), (1.24, 1.22, .82)),
      "head": ((0, 0, 688), (0, 0, 575), (1.35, 1.35, 1.35)), "arm": ((88, 10, 628), (124, 10, 512), (1.20, 1.20, .95)), "thigh": ((44, -4, 478), (66, -4, HIP), (1.40, 1.35, .71)), "shin": ((KX, 0, 0), (KX2, 0, 0), (1.42, 1.36, .71)), "foot": ((KX, 0, 0), (KX2, 0, 0), (1.34, 1.30, 1.10))}
def af(k, p, m=1): c, d, q = (np.array(x, float) for x in AF[k]); f = np.array([m, 1, 1.]); return d * f + (np.asarray(p, float) - c * f) * q
LX2, LY2, HZ2 = af("arm", (LX, LY, HZ), -1); AF["lance"] = ((LX, LY, 0), (LX2, LY2, 0), (1.12, 1.12, .94))
def hh(k, hulls): return [[tuple(af(k, p)) for p in h] for h in hulls]
VIS0 = VIS; VIS, CHF, CHB, TF, TB, KN, AN, BLH, PH = hh("head", VIS), hh("trunk", CHF), hh("trunk", CHB), hh("skirt", TF), hh("skirt", TB), hh("shin", KN), hh("foot", AN), hh("lance", BLH), hh("lance", PH)
KIND = dict(helm="head", visor="head", hinge="head", plume="head", flame="head", gorget="gorget", body="trunk", chest="trunk", back="trunk", belt="trunk", buckle="trunk", studs="trunk", tf="skirt", tb="skirt", sk="skirt", cape="mantle", mantle="mantle", up="arm", rg="arm", fo="arm", cu="arm", hand="arm", shlo="lance", shhi="lance", blade="lance", lwax="lance", pom="lance", pomt="lance", thigh="thigh", knee="shin", kneeb="shin", shin="shin", ank="foot", foot="foot", capr="foot")
parts = [Part("helm", helm, "deep", "head", 1.0), Part("visor", visor, "cut", "head", 1.9), Part("hinge", hinge, "trim", "head", 1), Part("plume", PLUME, "wax", "head", 1.1), Part("flame", FLM, "flame", "head", 1.0, noao=True), Part("gorget", gorget, "trim", "body", 1), Part("body", body, "deep", "body", .8), Part("chest", chest, "cut", "body", 1.1), Part("back", back, "cut", "body", .9), Part("belt", belt, "trim", "body", .9), Part("buckle", buckle, "trim", "body", 1), Part("studs", studs, "trim", "body", .7),
         Part("tf", tf, "cut", "tass_f", 1.1), Part("tb", tb, "cut", "tass_b", 1), *two("sk", SKL, "plate", "tass", res=.9), Part("cape", cape, "cape", "body", .8), Part("mantle", MAN, "wax", "body", 1.0),
         Part("up_l", up_a, "deep", "arm_l", .7), Part("up_r", up_r, "deep", "arm_r", .7), Part("rg_l", ring1, "trim", "arm_l", .6), Part("rg_r", ring1r, "trim", "arm_r", .6), Part("fo_l", fo_l, "deep", "fore_l", .8), Part("fo_r", fo_r, "deep", "fore_r", .8), Part("cu_l", cu_l, "trim", "fore_l", .9), Part("cu_r", cu_r, "trim", "fore_r", .9), Part("hand_l", HL, "deep", "fore_l", 1), Part("hand_r", HR_, "deep", "fore_r", 1),
         Part("shlo", s_lo, "lance", "lance", .8), Part("shhi", s_hi, "lance", "tip", .8), Part("blade", blade, "bladep", "tip", 1.1), Part("lwax", LWX, "wax", "tip", 1), Part("pom", pom, "trim", "lance", .8), Part("pomt", pomt, "cut", "lance", .8),
         *two("thigh", thigh, "deep", thw, res=.7), *two("knee", knee, "cut", "shin", res=1), *two("kneeb", kneeb, "trim", "shin", res=.6), *two("shin", shin, "deep", "shin", res=.8), *two("ank", ank, "cut", "shin", res=.9), *two("foot", FT, "footp", "foot", res=.9), *two("capr", CAPR, "trim", "foot", res=.7)]

_seen = set()
for p in parts:
    b_, _, sd = p.name.partition("_"); m_ = -1 if sd == "r" and AF[KIND[b_]][0][0] else 1
    for q in (p.hi, p.lo):
        if id(q) not in _seen: _seen.add(id(q)); q.V = af(KIND[b_], q.V, m_)
# ---- a great red cloak, wide enough to frame him from the front: it is what parts him from the ice imps at the back of the hall
def cloakfn(u, v):
    a = math.radians(-38) + math.radians(256) * u; q = v ** .85; fo = np.cos(a * 9 + .5) * smooth(.12, .8, v); rx, ry = 140 + 172 * q + 14 * fo, 92 + 84 * q + 13 * fo; zb = 82 + 14 * np.sin(a * 5 + .6) + 40 * np.exp(-((np.abs(u - .5) - .5) / .07) ** 2)
    return np.stack([rx * np.cos(a), 16 + ry * np.sin(a), 520 + (zb - 520) * v], -1)
def cloakw(V): k = smooth(430, 230, V[:, 2]) * .92; return [("body", 1 - k), ("tass_b", k)]
parts = [p for p in parts if p.name != "tb"] + [Part("cloak", shell(cloakfn, 13, 4, 8, (380, 150)), "cape", cloakw, 1.15)]
# ---- paint
DEEP = [(4, 4, 10), (14, 15, 28), (34, 36, 58), (104, 110, 146)]; TRIM = [(74, 34, 6), (164, 94, 22), (232, 168, 58), (255, 234, 158)]; STEEL = [(58, 58, 76), (158, 160, 176), (230, 230, 234), (255, 255, 250)]; RED = [(58, 0, 8), (138, 8, 18), (212, 26, 30), (255, 92, 66)]; LANCE = [(0, 90, 170), (20, 170, 236), (110, 224, 255), (236, 254, 255)]
def ice(t, tones, size=50, vein=.4, edge=(206, 230, 250), ek=.75, k0=0.0, dust=0.0):
    """Blue ice of the sheet: calm deep faces, soft streaks, every edge rubbed pale, frost dust where it gathers."""
    big = noise(t.p, 60, t.seed, 2); st = noise(t.p * [1, 1, .35], 12, t.seed + 3, 2); f = np.clip(rel(t.fine, 95), -1, 1); b = np.clip(rel(t.broad, 92), -1, 1); d1, d2, idn = cells(t.p, size, t.seed + 5, .95, .22)
    v = .12 + k0 + .60 * sun(t.n) ** 1.2 + .20 * (big - .5) + .12 * (st - .5) + .10 * b; v = v * (.32 + .68 * smooth(.10, .95, t.ao)); c = ramp(v, *zip((0, .32, .62, 1.0), tones)).astype(float); L = .5 + .5 * sun(t.n)
    c = mix(c, np.array(tones[3], float), smooth(.05, .01, d2) * smooth(.45, .65, noise(t.p, 34, 9, 2)) * vein * L); c = mix(c, np.array(tones[0], float) * .7, np.clip(smooth(.25, .95, -f) * .5 + smooth(.42, .10, t.near) * .6, 0, 1))
    e = smooth(.12, .60, np.maximum(f, b * .7) + .20 * (noise(t.p, 12, 5, 2) - .5)) * smooth(.25, .6, t.ao); c = mix(c, np.array(edge, float) * (.72 + .32 * sun(t.n))[:, None], e * ek)
    if dust: c = mix(c, np.array([200, 222, 246.]) * (.7 + .34 * sun(t.n))[:, None], smooth(.50, .68, noise(t.p, 10, 17, 3) * .6 + noise(t.p, 34, 18, 2) * .5) * dust * smooth(.3, .7, t.ao))
    side = smooth(.62, 1.0, np.abs(t.n[:, 0])) * smooth(.35, .8, t.ao); c = mix(c, np.array([150, 158, 184.]) * (.75 + .3 * sun(t.n))[:, None], side * .16)
    c = c + (shine(t.n, 22) * smooth(.4, .8, t.ao))[:, None] * np.array([18, 30, 50.]); lit_ = .12 * smooth(.2, .8, t.ao) + .22 * np.clip(e * ek, 0, 1); return c, None, .5 + 0 * v, lit_, 0 * v
def ridge2(hulls, w):
    """Like ridge, but a shallow fold between two faces counts for less than a sharp outer edge."""
    E = [planes(h) for h in hulls]
    def f(p):
        D = np.array([(p @ n.T + o).max(1) for n, o in E]); i = np.argmin(D, 0); e = np.zeros(len(p)); k = np.zeros(len(p))
        for j, (n, o) in enumerate(E):
            q = i == j
            if not q.any(): continue
            d = p[q] @ n.T + o; a = np.argmax(d, 1); g = d[np.arange(len(a)), a][:, None] - d; cs = n[a] @ n.T; g = np.where(cs > .97, 1e9, g / np.sqrt(np.maximum(1 - cs ** 2, 1e-6))); e[q] = (smooth(w, w * .2, g) * (.22 + .78 * smooth(.92, .35, cs))).max(1); m = np.round(n[a] * 40) @ np.array([12.99, 78.23, 37.72]); k[q] = np.modf(np.abs(np.sin(m + j) * 4375.5))[0]
        return e, k
    return f
def cut(hulls, tones=((2, 26, 140), (8, 62, 210), (40, 120, 250), (190, 226, 255)), w=6.0, tip=None, mid=(150, 160, 190), hot=(255, 255, 250), **k):
    Rg = ridge2(hulls, w); Rm = ridge2([flip(h) for h in hulls], w)
    def f(t):
        c, h, g, e, m = ice(t, tones, ek=.3, **k); q, i = (Rm if t.p[:, 0].mean() < -20 and np.mean([p[0] for p in hulls[0]]) > 5 else Rg)(t.p); c = c * (.84 + .30 * i)[:, None]; L = (.66 + .38 * sun(t.n)) * smooth(.15, .6, t.ao); c = c * (.80 + .20 * smooth(0, .3, q))[:, None]; c = mix(c, np.array(mid, float) * L[:, None], smooth(.10, 1, q) * .60 * (.6 + .4 * smooth(.3, .6, noise(t.p, 22, 6, 2)))); c = mix(c, np.array(hot, float) * np.clip(L * 1.2, 0, 1.02)[:, None], smooth(.55, .95, q) * .85); e = e + (.12 + .34 * smooth(.35, .95, q)) * smooth(.2, .7, t.ao)      # the plates keep a little cold light of their own, or a blue man is lost in a blue hall
        if tip: a, b = tip; k_ = smooth(a, b, t.p[:, 2] + 26 * (noise(t.p, 16, 4, 3) - .5)); c = mix(c, np.array([190, 218, 246.]) * L[:, None], k_ * .75)
        return c, h, g, e, m
    return f
def WXC(t):      # the one warm thing on him: it keeps a little light of its own, so he stands out from a blue hall
    c, h, g, e, m = wax(t, [(150, 142, 152), (228, 224, 222), (252, 251, 247), (255, 255, 253)], (250, 246, 236), (146, 138, 150), gloss=.7, soft=.34, blotch=.03, curve=.07); return c, h, g, e + .32 * smooth(.3, .8, t.ao), m
def capep(t): z = t.p[:, 2]; c, *r = ice(t, [(20, 0, 6), (72, 6, 16), (140, 20, 28), (214, 70, 60)], ek=.5, vein=.1); return (mix(c, np.array([214, 206, 206.]) * (.6 + .42 * sun(t.n))[:, None], smooth(.55, .8, noise(t.p, 26, 3, 2)) * .3), *r)
def footp(t): c, *r = ice(t, DEEP, k0=.14); k = smooth(-22, -30, t.p[:, 1]); d = ice(t, STEEL, dust=.3)[0]; c = mix(c, d * .82, k * .55); q = smooth(22, 6, t.p[:, 2] + 20 * (noise(t.p, 12, 6, 2) - .5)); return (mix(c, np.array([196, 222, 248.]) * (.62 + .42 * sun(t.n))[:, None], q * .55), *r)
deep = lambda t: ice(t, DEEP, ek=.80, dust=.12); trim = lambda t: ice(t, TRIM, dust=.22, ek=.95); BL0 = cut(BLH, LANCE, 8, mid=(96, 168, 252))
def BL(t): c, h, g, e, m = BL0(t); return c, h, g, np.clip(e + .55, 0, .9), m      # the blade is lit from inside
FROST = STEEL; FR3 = tuple(FROST)
VS0 = cut(VIS, FR3, w=9)
def fr_(f, b): return lambda t: (lambda c, h, g, e, m: (c, h, g, np.clip(e + b * smooth(.2, .7, t.ao), 0, .6), m))(*f(t))      # the pale plates keep a little more light of their own
def visp(t):
    """One bright slit, two eyes that meet at the ridge."""
    c, h, g, e, m = VS0(t); x = np.abs(t.p[:, 0]) / 1.35; d = np.abs((t.p[:, 2] - 575) / 1.35 + 688 - (758 + .24 * x)); k = smooth(15, 13, d) * smooth(55, 51, x); hal = smooth(29, 23, d) * smooth(66, 59, x)
    c = mix(c, np.array([6, 7, 16.]), hal * .95); c = mix(c, ramp(d, (0, (240, 255, 255)), (8, (196, 252, 255)), (15, (60, 220, 255))).astype(float), k); return c, h, g, np.maximum(e * (1 - hal * .6), .76 * k), m
FLZ2 = 575 + (FLZ - 688) * 1.35
def flamep(t): z = (t.p[:, 2] - FLZ2) / 146; return ramp(z + .5 * (noise(t.p, 16, 3, 1) - .5), (0, (255, 246, 190)), (.35, (255, 214, 80)), (.7, (255, 150, 20)), (1, (255, 90, 4))).astype(float), None, 0 * z, .76 + 0 * z, 0 * z
def shaftp(t): c, h, g, e, m = ice(t, [(20, 110, 190), (80, 196, 244), (176, 240, 255), (246, 255, 255)], 40, vein=.9, dust=.5, ek=.9); return c, h, g, np.clip(e + .30, 0, .8), m
def tabard(h):      # crimson, with a gold edge
    q = cut(h, RED, w=15, mid=(232, 168, 58), hot=(255, 214, 110))
    return fr_(q, .16)
PAINT = {"helm": lambda t: ice(t, FROST, k0=.04, dust=.3, vein=.2), "visor": visp, "flame": flamep, "hinge": trim, "plume": WXC, "gorget": trim, "body": deep, "chest": fr_(cut(CHF, FR3, w=9), .16), "back": cut(CHB, FR3, w=9), "belt": lambda t: ice(t, DEEP, ek=1.0), "buckle": trim, "studs": trim, "tf": tabard(TF), "tb": tabard(TB), "cape": capep, "mantle": WXC, "lwax": WXC, "shlo": shaftp, "shhi": shaftp, "blade": BL, "pom": trim, "pomt": cut(PH, LANCE)}
for s in "lr": PAINT.update({"sk_" + s: lambda t: ice(t, DEEP, ek=1.0), "up_" + s: deep, "rg_" + s: trim, "fo_" + s: lambda t: ice(t, DEEP, k0=.06, dust=.12), "cu_" + s: trim, "hand_" + s: lambda t: ice(t, DEEP, k0=.08), "thigh_" + s: lambda t: ice(t, DEEP, ek=.5), "knee_" + s: cut(KN, STEEL), "kneeb_" + s: trim, "shin_" + s: lambda t: ice(t, DEEP, ek=.7), "ank_" + s: cut(AN, STEEL), "foot_" + s: footp, "capr_" + s: trim})
_A = lambda p, m=1: tuple(af("arm", p, m)); T2 = lambda p: tuple(af("skirt", p))
def cloakp(t):
    a = np.arctan2(t.p[:, 1] - 16, t.p[:, 0]); f = .5 + .5 * np.cos(a * 9 + .5); w = smooth(520, 330, t.p[:, 2]); n = noise(t.p * [1, 1, .3], 26, t.seed, 2) - .5; v = .34 + .30 * sun(t.n) + .26 * (f - .5) * w + .14 * n + .12 * smooth(420, 120, t.p[:, 2]); v = v * (.45 + .55 * smooth(.1, .8, t.ao))
    c = ramp(v, (0, (74, 0, 10)), (.26, (168, 8, 20)), (.52, (236, 28, 32)), (.95, (255, 122, 92))).astype(float); u = np.mod(a - math.radians(-38), math.tau) / math.radians(256); zb = 82 + 14 * np.sin(a * 5 + .6) + 40 * np.exp(-((np.abs(u - .5) - .5) / .07) ** 2); h = t.p[:, 2] - zb
    c = mix(c, np.array([92., 0, 10]), smooth(44, 36, h) * .8); g = np.array([248., 184, 62]) * (.62 + .45 * sun(t.n))[:, None]; c = mix(c, g, smooth(36, 32, h)); z0 = 0 * v; return c, None, .3 + z0, .10 + z0, z0
PAINT["cloak"] = cloakp
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 342)), ("head", 1, (0, 8, 583)), ("arm_l", 1, _A((88, 10, 628))), ("fore_l", 3, _A(ELB)), ("arm_r", 1, _A((-88, 10, 628), -1)), ("fore_r", 5, _A(ELR, -1)), ("leg_l", 0, (66, -4, HIP)), ("shin_l", 7, (KX2, -7, 178)), ("foot_l", 8, (KX2, 5, 50)), ("leg_r", 0, (-66, -4, HIP)), ("shin_r", 10, (-KX2, -7, 178)), ("foot_r", 11, (-KX2, 5, 50)), ("lance", 0, (LX2, LY2, HZ2)), ("tip", 13, (LX2, LY2, BREAK * .94)), ("tass_f", 1, T2((0, -56, 484))), ("tass_b", 1, T2((0, 48, 484))), ("tass_l", 1, T2((52, 0, 484))), ("tass_r", 1, T2((-52, 0, 484)))]
