"""The Warden, sheet 27. Boss of the Frost Vault: a jailer of ice with bronze cage doors on his arms and a ring of keys."""
import numpy as np, math
from scipy.spatial import ConvexHull
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, bump, line_dist
from crowdkit import *
SCALE = 6.9 / 815; FAR = 2500; TEX = 2048; GLOSS = 1024; F = -math.pi / 2


# ---- cut crystal: solids from corner points, melted together only a hair
def planes(pts, grow=0): e = ConvexHull(np.array(pts, float)).equations; return e[:, :3], e[:, 3] - grow
def crystal(hulls, tris, step=2.0, k=2.2, dents=None, soft=()):
    c = Clay(k); P = np.concatenate([np.array(h, float) for h in hulls]); c.ball(P.mean(0), 1); c.lo.append(P.min(0)); c.hi.append(P.max(0)); E = [planes(h) for h in hulls]
    for q in soft: c.ball(*q)
    def f(p, d):
        for n, o in E: e = (p @ n.T + o).max(1); h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
        return d + dents(p) if dents else d
    c.also(f); return clay(c, tris, step, 1)
def bx(size, r, at, Q=np.eye(3)):
    """A small box: rounded where it is baked from, plain in the game."""
    h = np.array(size, float) / 2; at = np.array(at, float); lo = sweep([at - Q[:, 2] * h[2], at + Q[:, 2] * h[2]], [(-h[0], -h[1]), (h[0], -h[1]), (h[0], h[1]), (-h[0], h[1])], 0, Q[:, 1], lo=2, arc=0)[1]; return block(size, r, at, Q)[0], lo
def ridge(hulls, w):
    """How close a point lies to an edge between two cut faces, 1 on the edge; and a number for each face."""
    E = [planes(h) for h in hulls]
    def f(p):
        D = np.array([(p @ n.T + o).max(1) for n, o in E]); i = np.argmin(D, 0); e = np.zeros(len(p)); k = np.zeros(len(p))
        for j, (n, o) in enumerate(E):
            q = i == j
            if not q.any(): continue
            d = p[q] @ n.T + o; a = np.argmax(d, 1); g = d[np.arange(len(a)), a][:, None] - d; cs = n[a] @ n.T; same = cs > .955; s_ = np.sqrt(np.maximum(1 - (n[a] @ n.T) ** 2, 1e-6)); g = np.where(same, 1e9, g / s_ + w * .55 * smooth(.62, .955, cs)); e[q] = smooth(w, w * .25, g.min(1)); m = np.round(n[a] * 40) @ np.array([12.99, 78.23, 37.72]); k[q] = np.modf(np.abs(np.sin(m + j) * 4375.5))[0]
        return e, k
    return f
def sym(pts): return [p for q in pts for p in ([q] if q[0] == 0 else [q, (-q[0], q[1], q[2])])]
def flip(pts): return [(-x, y, z) for x, y, z in pts]
skull = sym([(58, -88, 742), (78, -58, 742), (74, -78, 712), (86, -60, 660), (76, -76, 641), (50, -106, 634), (0, -115, 630), (46, -100, 672), (0, -106, 670), (0, -70, 622), (58, -30, 622), (76, 20, 740), (84, 30, 690), (72, 36, 636), (42, -92, 706), (0, 40, 630)])
top = sym([(0, 20, 832), (36, 12, 792), (33, -40, 786), (0, -70, 792), (30, -96, 734), (0, -108, 716), (24, 46, 668), (0, 56, 664), (0, 40, 780), (34, 34, 770)])
side = [(66, 72, 800), (98, 44, 772), (30, 40, 772), (28, -36, 768), (95, -44, 764), (84, -78, 734), (26, -90, 738), (70, -66, 770), (24, 58, 678), (86, 60, 694), (32, 62, 760)]
ear = [(92, 46, 722), (104, 60, 680), (106, 18, 690), (92, -4, 710), (96, -18, 668), (86, 56, 646), (82, -14, 648), (24, 62, 704), (14, 60, 640)]
nose = sym([(0, -108, 742), (10, -99, 740), (19, -96, 698), (18, -108, 694), (0, -126, 692), (0, -112, 681), (10, -92, 684)])
MOUTH = np.array([(-52, 0, 648), (-44, 0, 662), (-24, 0, 675), (0, 0, 679), (24, 0, 675), (44, 0, 662), (52, 0, 648)], float)
FOLD = np.array([(-20, 0, 696), (-42, 0, 682), (-60, 0, 662), (-66, 0, 640)], float)
def onface(p, ln): return line_dist(p * [1, 0, 1], ln)[0]
def dents(p):
    fr = smooth(-20, -55, p[:, 1]); d = 7.5 * smooth(7, 1.2, onface(p, MOUTH)); a = np.abs(p[:, 0]); q = np.stack([-a, p[:, 1], p[:, 2]], 1); d = d + 4.0 * smooth(6, 1, onface(q, FOLD)); d = np.maximum(d, 11 * smooth(1.0, .45, np.hypot((a - 38) / 27, (p[:, 2] - 714) / 15)))
    return d * fr
head = crystal([skull, nose], 700, 2.0, 3.0, dents, soft=[((0, -92, 652), (54, 27, 25), None, 9)])
shards = crystal([top, side, flip(side), ear, flip(ear)], 380, 2.0, 1.4)
eyes = group([turned([(7, -4), (6, 1.5), (3.5, 3.5), (0, 4)], [0, 2, 1, 0], (s * 37, -91.5, 714), (s * .22, -1, .0), seg=14, arc=0) for s in (1, -1)])
rng = np.random.default_rng(4)
def icicle(c, p, l, r, k=3): p = np.array(p, float); c.cap(p, p - [0, 0, l], r, .7, k=k)
def brow(s):
    c = Clay(6); L = [(s * 11, -112, 725), (s * 30, -110, 731), (s * 52, -103, 738), (s * 74, -88, 745), (s * 88, -64, 748), (s * 92, -42, 744)]; c.line(L, [7.5, 9, 9, 8.5, 7, 5])
    for i, (x, y, z) in enumerate(L[1:]): c.ball((x + s * 3, y - 2, z + 2), rng.uniform(6, 7.5))
    for x, y, z, l in ((60, -100, 742, 22), (70, -92, 744, 30), (81, -78, 744, 20), (92, -52, 742, 26), (94, -40, 742, 18), (46, -106, 738, 13)): icicle(c, (s * x, y, z), l, 4)
    return clay(c, 260, 1.8, 1)
brows = group([brow(1), brow(-1)])

# ---- the trunk
B0 = [(340, -112, 112, -92, 92), (380, -122, 122, -106, 98), (430, -126, 126, -118, 102), (475, -130, 130, -124, 104), (520, -132, 132, -118, 106), (565, -136, 136, -98, 104), (605, -122, 122, -74, 96), (635, -92, 92, -62, 78), (656, -66, 66, -48, 62)]
body = bodyform(B0, seg=26, lo_rows=10, n=2.15, hseg=520)
belt = hoop(body, 368, 426, 10, 28, r=5); rimb = group([hoop(body, 366, 375, 13, 26, r=3), hoop(body, 419, 428, 13, 26, r=3)])
studs = group([rivet(*on(body, 397, F + a, 9), 13, 10, seg=7) for a in (.82, -.82, 1.55, -1.55, 2.3, -2.3, math.pi)])
clY = on(body, 397, F, 0)[0][1]
def loop2(cx, cz, w, h, r, sec, y, rr, tilt=0, lo=None):      # a rounded square link standing against the body
    q = outline([(-w, -h), (w, -h), (w, h), (-w, h)], r, True, False, arc=4); p = np.stack([cx + q[:, 0], y + q[:, 1] * tilt, cz + q[:, 1]], 1)
    return sweep(p, [(-sec[0], -sec[1]), (sec[0], -sec[1]), (sec[0], sec[1]), (-sec[0], sec[1])], rr, (0, -1, 0), closed=True, smooth_=False, arc=0)
clasp = sweep([(0, clY - 8, 440), (0, clY - 26, 434), (0, clY - 34, 412), (0, clY - 36, 388), (0, clY - 28, 362), (0, clY - 6, 352)], [(-22, -7), (22, -7), (22, 7), (-22, 7)], 4, (0, -1, .2), lo=7, arc=1)
LY = on(body, 586, F, 0)[0][1]
def linkset(yy, s): return group([loop2(0, 586, 42, 32, 16, (12, 11), yy, 4, -.30 * s), sweep([(0, yy + s * (-2 + .3 * -40), 632), (0, yy + s * -15, 622), (0, yy + s * -18, 604), (0, yy + s * -4, 598)], [(-14, -6), (14, -6), (14, 6), (-14, 6)], 3.5, (0, -s, 0), lo=4, arc=1), sweep([(0, yy + s * 8, 540), (0, yy + s * -10, 547), (0, yy + s * -14, 566), (0, yy + s * -2, 574)], [(-14, -6), (14, -6), (14, 6), (-14, 6)], 3.5, (0, -s, 0), lo=4, arc=1)])
BY = on(body, 586, -F, 0)[0][1]; link = group([linkset(LY - 18, 1), linkset(BY + 16, -1)])
def strap(pts, w, th, lo): c = np.array([0, 0, 470.]); return sweep(pts, [(-w, -th), (w, -th), (w, th), (-w, th)], 4, lambda p: unit((p - c) * [1, 1, .5]), lo=lo, arc=1)
straps = group([strap([on(body, z, b + s * g * a, 7)[0] for z, a in ((584, .24), (562, .44), (536, .67), (506, .88), (470, 1.05), (424, 1.13))], 15, 8, 9) for s in (1, -1) for b, g in ((F, 1), (-F, 1))])

# ---- shoulders and arms (the left one; the right is its mirror)
GC = np.array([136, 14, 562.]); GR = np.array([80, 106, 100.]); GA = frame((.40, 0, 1), (0, 1, 0))
def gp(th, ph, out=0): d = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th) * np.ones_like(ph)], -1) @ GA.T; p = d * GR; n = unit(d / GR); return GC + p + n * out
def gm(ph): c = np.cos(ph); return 1.17 - .20 * smooth(-.2, 1, c) + .34 * np.exp(-((np.abs((np.asarray(ph) + math.pi) % math.tau - math.pi) - 1.95) / .42) ** 2) - .06 * smooth(.6, 1, -c)
def dome(u, v): a, b = 2 * u - 1, 2 * v - 1; ph = np.arctan2(b, a); return gp(gm(ph) * np.maximum(np.maximum(np.abs(a), np.abs(b)), 1e-3), ph)
guard = shell(dome, 9, 9, 7, (180, 180)); _ph = np.linspace(0, math.tau, 36, endpoint=False)
rim = sweep(gp(gm(_ph) * .95, _ph, 3), [(-18, -11), (18, -11), (18, 11), (-18, 11)], 7, lambda p: unit((p - GC) / GR ** 2), closed=True, lo=26, arc=1)

A0 = [(486, 124, 208, -42, 78), (505, 112, 216, -54, 88), (545, 98, 214, -58, 94), (590, 90, 206, -52, 88), (625, 96, 184, -34, 70), (645, 112, 164, -8, 46)]; upper = bodyform(A0, seg=16, lo_rows=7, hseg=300)
A1 = [(330, 146, 212, -36, 62), (352, 138, 218, -46, 70), (400, 126, 222, -56, 82), (450, 118, 222, -60, 88), (490, 118, 218, -56, 88), (515, 132, 206, -36, 70)]; fore = bodyform(A1, seg=16, lo_rows=7, hseg=300)
def shear(p, k=.42):
    for m in p: m.V[:, 2] += (m.V[:, 0] - 170) * k
    return p
cuff = shear(hoop(fore, 462, 490, 10, 20, r=5)); wrist = hoop(fore, 336, 364, 9, 18, r=6)
def snow(c, pts, r0, r1, flat=.6, closed=False):
    """A soft, uneven strip of snow along a line."""
    q = curve(pts, 9, closed); n = len(q); w = r0 + (r1 - r0) * noise(q, 22, 5, 2)
    for i in range(n if closed else n - 1): c.cap(q[i], q[(i + 1) % n], w[i], w[(i + 1) % n], k=6)
    return c
def cufffrost():
    P = [on(fore, 488, a, 3)[0] for a in np.linspace(-math.pi, math.pi, 28, endpoint=False)]
    for p in P: p[2] += (p[0] - 170) * .42
    return clay(snow(Clay(6), P, 6, 13, closed=True), 260, 2.2, 1)
def wristfrost():
    c = Clay(6)
    A = np.linspace(-math.pi, math.pi, 16, endpoint=False); snow(c, [on(fore, 337, a, 4)[0] for a in A], 5, 9, closed=True)
    for i, a in enumerate(A):
        p = on(fore, 336, a, 5)[0]
        if a > -1.0 and a < 2.2: icicle(c, p, (30, 14, 38, 20)[i % 4], 5, 4)
    return clay(c, 260, 2.2, 1)
def hand():
    c = Clay(12); c.cap((178, 14, 338), (190, 8, 290), 38, 34); c.ball((192, 4, 288), (30, 56, 40))
    for i, (y, l) in enumerate(((-42, 0), (-13, 5), (16, 4), (43, -6))): c.line([(206, y, 276), (218, y - 3, 246 - l), (212, y - 5, 216 - l), (190, y - 5, 200 - l)], [20, 18, 16.5, 14], k=4.5)
    c.line([(170, -40, 306), (152, -58, 280), (148, -62, 254), (158, -60, 236)], [20, 18, 16, 13], k=6); return clay(c, 640, 2.0, 1)
# the cage door
CX, CY, CZ = 230, 15, 409; FR = [(CX, CY - 52, CZ - 74), (CX, CY + 52, CZ - 74), (CX, CY + 52, CZ + 74), (CX, CY - 52, CZ + 74)]
cage = group([sweep(FR, [(-12, -17), (12, -17), (12, 17), (-12, 17)], 4, (1, 0, 0), closed=True, smooth_=False, arc=1), bx((22, 60, 28), 4, (CX + 13, CY - 46, CZ + 4)), *[bx((20, 22, 30), 4, (CX + 8, CY + 64, CZ + z)) for z in (44, -34)], *[limb([(CX + 14, CY + 66, CZ + z - 19), (CX + 14, CY + 66, CZ + z + 19)], [8, 8], lo=2, seg=8, round_=(False, False)) for z in (44, -34)]])
cstud = group([rivet((CX + 23, CY + y, CZ + 4), (1, 0, 0), r, r * .75, seg=6) for y, r in ((-62, 7), (-34, 9))] + [rivet((CX + 16, CY + y, CZ + z), (1, 0, 0), 6, 5, seg=6) for y in (-52, 52) for z in (-74, 74)])
pane = bx((8, 100, 146), 2, (CX - 12, CY, CZ)); bars = group([limb([(CX, CY + y, CZ - 70), (CX, CY + y, CZ + 70)], [6.5, 6.5], lo=2, seg=8, round_=(False, False)) for y in (-24, 0 + 2, 27)])
def cagefrost():
    c = Clay(6)
    for y in np.linspace(-44, 44, 9):
        c.ball((CX + 8, CY + y, CZ + 64 + rng.uniform(-2, 3)), (13, 9, rng.uniform(8, 12))); c.ball((CX + 9, CY + y, CZ - 62 - rng.uniform(0, 3)), (12, 9, rng.uniform(7, 11)))
        icicle(c, (CX + 13, CY + y, CZ + 58), rng.uniform(8, 34), 5); icicle(c, (CX + 16, CY + y + 4, CZ - 66), rng.uniform(8, 26), 4.5)
    for s in (-1, 1): c.line([(CX + 8, CY + s * 42, CZ + 60), (CX + 7, CY + s * 42, CZ + 10), (CX + 8, CY + s * 42, CZ - 60)], [7, 3.5, 7])
    for y in np.linspace(-56, 56, 9): c.ball((CX + rng.uniform(-4, 4), CY + y, CZ + 87), (17, 10, rng.uniform(5, 8)))
    return clay(c, 640, 1.9, 1)
TW = rot("z", -20); TC = np.array([170, 18, 0.])
def tw(p): return moved(moved(p, None, -TC), TW, TC + [0, -4, 0])
cage, cstud, pane, bars = tw(cage), tw(cstud), tw(pane), tw(bars); UP, FO, CU, CF, WR, WF, HA, CG = guard, fore, cuff, cufffrost(), wrist, wristfrost(), hand(), tw(cagefrost())

# ---- keys
RY = clY - 44; RZ = 347
ringp = torus(56, 9.5, (0, RY, RZ), (0, 1, 0), 28, (0, 0, 1)); KP = [(-47, 0), (1, 1), (49, 2)]; KD = [unit(np.array([-.36, -.05, -1])), np.array([.0, -.04, -1.]), unit(np.array([.32, -.05, -1]))]; KA = [np.array([-41, RY, 311.]), np.array([0, RY, 293.]), np.array([41, RY, 311.])]
def keyp(a, d, y=0):
    d = unit(d); z = -d; x = unit(np.cross([0, 1, 0], z)); f = np.cross(z, x); Q = np.stack([x, f, z], 1); o = np.array(a) + [0, y, 0]; w = lambda *p: o + Q @ np.array(p, float)
    lnk = torus(10, 5, w(0, -2, -2), x, 8, z, (1.35, 1)); bow = torus(20.5, 10, w(0, -7, -31), f, 13, z)
    sh_ = turned([(0, 0), (15.5, 0), (15.5, 18), (12.5, 22), (12.5, 94), (15, 97), (15, 111), (10, 117)], [0, 4, 3, 1, 1, 2, 2, 0], w(0, -7, -170), z, (0, 1, 0), seg=9, arc=0)
    T = [bx(s, 3, w(*p), Q) for s, p in (((13, 14, 50), (15, -7, -130)), ((28, 15, 15), (28, -7, -112)), ((28, 15, 16), (28, -7, -147)), ((11, 12, 24), (37, -7, -116)))]
    return group([lnk, bow, sh_, *T])
keys = [keyp(a, d, y) for a, d, y in zip(KA, KD, (3, -7, 1))]

# ---- skirt and legs
NU = 48; NT = np.array([0, 3, 7, 10, 14, 17, 21, 24, 27, 31, 34, 38, 41, 45, 48]); NL = rng.uniform(34, 56, len(NT) - 1)
def hemf(a):
    a = np.asarray(a, float); f = 16 * np.exp(-(np.abs((a - F + math.pi) % math.tau - math.pi) / .50) ** 2); u = ((a + math.pi * 1.5) / math.tau * NU) % NU; k = np.clip(np.searchsorted(NT, u, side="right") - 1, 0, len(NL) - 1); q = (u - NT[k]) / (NT[k + 1] - NT[k]); return f + NL[k] * np.clip(np.minimum(q, 1 - q) / .22, 0, 1) ** .7 * (1 + .12 * np.sin(q * 7 + k))
FD = lambda a, z: (.026 * np.sin(a * 7 + .6) + .008 * np.sin(a * 13)) * smooth(372, 240, z)
SR = [(266, -170, 170, -111, 126), (306, -164, 164, -110, 122), (340, -130, 130, -102, 106), (376, -124, 124, -102, 102)]
skirt = drape(SR, hemf, NU, 5, 9, folds=FD, hi_n=(900, 240)); under = turned([(118, 340), (128, 230), (0, 226)], 0, (0, 8, 0), seg=16, squash=(1, .72), arc=0)
G0 = [(58, 34, 194, -72, 110), (90, 30, 186, -70, 110), (118, 27, 180, -68, 110), (136, 27, 178, -67, 109), (150, 37, 165, -56, 98), (200, 38, 160, -55, 96), (230, 40, 150, -48, 88), (262, 52, 146, -30, 74)]; leg = bodyform(G0, seg=18, lo_rows=7, hseg=320, n=2.4)
toe = clay(Clay(10).ball((116, -52, 46), (80, 74, 46)).ball((116, 20, 40), (80, 86, 34)), 280, 2.6, 1)
sole = bodyform([(0, 24, 206, -130, 114, 3.0), (5, 19, 211, -136, 120, 3.0), (20, 19, 211, -136, 120, 3.0), (36, 20, 210, -135, 119, 3.0), (43, 26, 204, -129, 113, 3.0)], seg=26, n=3.0, hseg=560)
heel = bodyform([(40, 28, 202, -14, 114, 3.0), (46, 24, 206, -18, 118, 3.0), (72, 25, 202, -16, 116, 3.0), (80, 32, 194, -8, 108, 3.0)], seg=20, n=3.0, hseg=460)
def anklestrap():
    a = np.linspace(0, math.tau, 40, endpoint=False); P = []
    for q in a:
        fr = .5 - .5 * math.sin(q); z = 62 + 50 * smooth(.30, .95, fr) + 8 * math.cos(q); p, n = on(leg, max(z, 60), q, 3); p[1] -= 14 * smooth(.5, 1, fr) * (1 - (z - 62) / 90); P.append(p)
    c = np.array([106, 20, 40.]); return sweep(np.array(P), [(-13, -7), (13, -7), (13, 7), (-13, 7)], 4, lambda p: unit((p - c) * [1, 1, .6]), closed=True, lo=24, arc=1)
def bootfrost():      # the frozen cuff of the boot
    c = Clay(7); A = np.linspace(-math.pi, math.pi, 22, endpoint=False); snow(c, [on(leg, 134 + 5 * math.sin(3 * a), a, 5)[0] for a in A], 13, 20, closed=True)
    for i, a in enumerate(A):
        if i % 2: icicle(c, on(leg, 128, a, 13)[0], (26, 44, 20, 36, 30)[i // 2 % 5], 7, 5)
    return clay(c, 230, 2.4, 1)
AS, BF = anklestrap(), bootfrost()


def two(n, q, m, b, **k): return [Part(n + "_" + s, q if s == "l" else mirrored(q), m, (b + "_" + s) if isinstance(b, str) else b(s), **k) for s in "lr"]
def skw(V): f = smooth(45, -45, V[:, 1]); k = smooth(376, 330, V[:, 2]); return [("body", 1 - k), ("skirt", k * f), ("skirt_b", k * (1 - f))]
def handw(s):      # the four fingers close into a fist, the thumb stays
    def f(V): q = V * [1 if s == "l" else -1, 1, 1]; k = smooth(272, 244, q[:, 2]) * smooth(171, 178, q[:, 0] + .12 * (q[:, 2] - 200)); return [("fore_" + s, 1 - k), ("fing_" + s, k)]
    return f
def armw(s): g = 1 if s == "l" else -1; return bend_weights((g * .05, 0, -1), (g * 168, 14, 500), 16, "arm_" + s, "fore_" + s)
# ---- where he will break: the trunk is three lumps with faces of their own, whole as long as he stands
def halve(m, o, n, deep):
    """One side of a closed mesh, its open cut filled by a dented face."""
    n = unit(np.array(n, float)); d = (m.V - np.array(o, float)) @ n; V = [v for v in m.V]; F = []; E = {}; rim = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: q = d[a] / (d[a] - d[b]); V.append(m.V[a] + (m.V[b] - m.V[a]) * q); E[k] = len(V) - 1
        return E[k]
    for f in m.F:
        s_ = [d[i] > 0 for i in f]; k = sum(s_)
        if k == 3: F.append(list(f)); continue
        if k == 0: continue
        if k == 1: a = s_.index(True); a, b, c = f[a], f[(a + 1) % 3], f[(a + 2) % 3]; x, y = mid(a, b), mid(a, c); F.append([a, x, y]); rim.append((x, y))
        else: a = s_.index(False); a, b, c = f[a], f[(a + 1) % 3], f[(a + 2) % 3]; x, y = mid(a, b), mid(a, c); F += [[x, b, c], [x, c, y]]; rim.append((y, x))
    c = np.mean([V[i] for e in rim for i in e], 0) + n * deep; V.append(c); z = len(V) - 1; V = np.array(V); W = list(V); nv = len(W); re = {}
    for a, b in rim:
        for i in (a, b):
            if i not in re: re[i] = len(W); W.append(V[i])
        F.append([re[b], re[a], z])
    W = np.array(W); F = np.array(F); u, inv = np.unique(F, return_inverse=True); return Mesh(W[u], inv.reshape(-1, 3))
def lump(cuts): return tuple(__import__("functools").reduce(lambda q, c: halve(q, *c), cuts, m) for m in body)
K1, K2 = ((0, 0, 494), np.array([.22, .12, 1.])), ((-8, 0, 560), np.array([1., .25, .30])); belly = lump([(K1[0], -K1[1], -16)]); chl = lump([(*K1, 12), (*K2, 16)]); chr_ = lump([(*K1, 12), (K2[0], -K2[1], -14)])


parts = [Part("head", head, "ice", "head", 1.55), Part("shards", shards, "ice", "crown", 1.2), Part("eyes", eyes, "eye", "head", 1.3, noao=True), Part("brows", brows, "frost", "head", 1.2), Part("body", belly, "ice", "chest", 1.0), Part("chl", chl, "ice", "sh_l", 1.0), Part("chr", chr_, "ice", "sh_r", 1.0), Part("belt", belt, "bronze", "body", 1), Part("rimb", rimb, "bronze", "body", .8), Part("studs", studs, "brass", "body", .9), Part("clasp", clasp, "brass", "body", 1), Part("link", link, "brass", "harn", 1), Part("straps", straps, "bronze", "harn", .9),
         *two("guard", guard, "bronze", "pad", res=1), *two("rim", rim, "brass", "pad", res=.9), *two("upper", upper, "ice", armw, res=.95), *two("fore", fore, "ice", armw, res=.85), *two("cuff", cuff, "bronze", "fore", res=.85), *two("cf", CF, "frost", "fore", res=.7), *two("wrist", wrist, "pale", "fore", res=.7), *two("wf", WF, "frost", "fore", res=.7), *two("hand", HA, "ice", handw, res=1), *two("cage", cage, "bronze", "fore", res=1), *two("cstud", cstud, "brass", "fore", res=.8), *two("pane", pane, "deepice", "fore", res=.7), *two("bars", bars, "pale", "fore", res=.7), *two("cg", CG, "frost", "fore", res=.85),
         Part("ring", ringp, "brass", "ring", .9), *[Part("key" + n, q, "brass", "key_" + n, .95) for n, q in zip("abc", keys)], Part("skirt", skirt, "cloth", skw, .9), Part("under", under, "dark", "body", .2),
         *two("leg", leg, "ice", "leg", res=.9), *two("toe", toe, "ice", "leg", res=.9), *two("sole", sole, "bronze", "leg", res=.85), *two("heel", heel, "bronze", "leg", res=.75), *two("as", AS, "bronze", "leg", res=.8), *two("bf", BF, "frost", "leg", res=.7)]


# ---- paint
ICE = [(10, 38, 96), (24, 84, 164), (52, 134, 206), (156, 220, 250)]
def ice(t, size=62, tones=ICE, vein=1.0, facet=0.0, k0=0.0):
    """Deep glassy ice: dark in the hollows, soft light round every crack, pale worn edges."""
    d1, d2, idn = cells(t.p, size, 11, .90, .12); e2, e3, id2 = cells(t.p, size * .55, 23, .95, .16); big = noise(t.p, 70, 3, 2); wob = noise(t.p, 30, 7, 2); f = np.clip(rel(t.fine, 95), -1, 1); b = np.clip(rel(t.broad, 92), -1, 1)
    n = t.n; h = 0
    if facet: q = np.round(n * 6) @ np.array([12.99, 78.23, 37.72]); h = np.modf(np.sin(q) * 4375.5)[0]
    v = .10 + k0 + .56 * sun(n) ** 1.2 + .34 * (big - .5) + .16 * (idn - .5) + .07 * (id2 - .5) + facet * h; v = v * (.36 + .64 * smooth(.10, .95, t.ao)); c = ramp(v, *zip((0, .30, .58, 1.0), tones)).astype(float)
    on1 = (.35 + .65 * smooth(.36, .62, wob)) * vein; halo = smooth(.34, .0, d2) ** 1.5 * on1; line = smooth(.075, .012, d2) * on1; thin = smooth(.06, .008, e3) * smooth(.56, .76, noise(t.p, 44, 9, 2)) * vein
    lit_ = (.55 + .45 * sun(n)) * (.35 + .65 * smooth(.15, .8, t.ao)); c = mix(c, np.array([104, 200, 246.]), halo * .50 * lit_); c = mix(c, np.array([196, 241, 255.]), line * .72 * lit_); c = mix(c, np.array([160, 226, 252.]), thin * .38 * lit_)
    c = mix(c, np.array([10, 44, 104.]), np.clip(smooth(.25, .95, -f) * .60 + smooth(.40, .10, t.near) * .55, 0, 1)); e = smooth(.30, .85, np.maximum(f, b * .55) + .16 * (noise(t.p, 14, 5, 2) - .5)) * smooth(.25, .65, t.ao); c = mix(c, np.array([220, 248, 255.]), e * .80)
    s = shine(n, 26) * smooth(.4, .8, t.ao); c = c + s[:, None] * np.array([70, 74, 70.]); return c, (lambda p: 2.4 * noise(p, 40, 31, 1)), np.clip((.72 + .2 * (big - .5)) * smooth(.15, .6, t.ao), 0, 1), np.clip(.20 * line + .05 * halo, 0, 1) * lit_, 0 * v
def frost(t):
    g = noise(t.p, 7, 3, 2); big = noise(t.p, 24, 4, 2); v = .16 + .66 * sun(t.n) ** 1.1 + .22 * (g - .5) + .16 * (big - .5); v = v * (.45 + .55 * smooth(.10, .9, t.ao)); c = ramp(v, (0, (70, 128, 186)), (.30, (138, 194, 230)), (.58, (206, 234, 248)), (.90, (250, 254, 255))).astype(float); return c, (lambda p: 1.6 * noise(p, 8, 3, 1)), .25 + 0 * v, 0 * v, 0 * v
def frosted(fn, mask, soft=.12):      # frost lying on another material: mask(t) 0..1
    def f(t):
        c, h, g, e, m = fn(t); w = mask(t) + .55 * (noise(t.p, 12, 41, 3) - .5); k = smooth(.5 - soft, .5 + soft, w); fr = frost(t)[0]; c = mix(c, c * .8 + np.array([20, 34, 48.]), smooth(.2, .5, w) * .5); c = mix(c, fr, k); return c, h, g * (1 - .6 * k), e * (1 - k), m
    return f
def cast(fn, size=52, crack=1.0):
    """Old cast bronze: hammer planes, a few hairline cracks with a bright lip, nicks along the edges."""
    def f(t):
        c, h, g, e, m = fn(t); d1, d2, idn = cells(t.p, size * .5, 51, .9, .2); a1, a2, i2 = cells(t.p, size * 1.5, 52, .95, .35); on_ = smooth(.60, .74, noise(t.p, 50, 53, 2)) * crack; c = c * (.90 + .20 * idn)[:, None]; c = mix(c, c * 1.22 + 12, smooth(.12, .03, d2) * .35)
        c = mix(c, np.array([250, 176, 84.]), smooth(.055, .035, a2) * on_ * .55); c = mix(c, c * .28, smooth(.026, .010, a2) * on_ * .9); k = smooth(.70, .78, noise(t.p, 9, 54, 2)) * smooth(.15, .6, np.clip(rel(t.fine, 95), -1, 1)); c = mix(c, c * .45, k * .6); r_ = smooth(.30, .80, np.clip(rel(t.fine, 93), -1, 1) + .25 * (noise(t.p, 16, 55, 2) - .5)) * smooth(.35, .75, t.ao); return mix(c, np.array([255, 196, 104.]) * (.55 + .5 * sun(t.n))[:, None], r_ * .78), h, g, e, m
    return f
BRZ = lambda t: iron(t, [(38, 15, 6), (102, 48, 18), (168, 88, 32), (234, 146, 66)], (255, 206, 112), (24, 9, 4), plate=60, gloss=.95, rust=.20); BRS = lambda t: iron(t, [(84, 34, 5), (186, 96, 18), (240, 150, 40), (255, 208, 96)], (255, 206, 106), (36, 13, 4), plate=60, gloss=1.15, rust=.12)
BRZ, BRS = cast(BRZ), cast(BRS, 40, .25)
CL = lambda t: heavy(t, [(17, 14, 30), (40, 35, 62), (64, 58, 92), (92, 86, 124)], (116, 112, 152), (9, 7, 18), fuzz=.03)
def up(z0, z1, a=.45, b=.95): return lambda t: smooth(a, b, t.n[:, 2]) * smooth(z0, z1, t.p[:, 2]) * .95
def bodyp(t):
    c = ice(t, 66); d = CL(t); x, y, z = np.abs(t.p[:, 0]), t.p[:, 1], t.p[:, 2]; k = smooth(-3, 3, z - (594 - .10 * x + 10 * (noise(t.p, 40, 2, 1) - .5))); r = [mix(c[0], d[0], k), c[1], c[2] * (1 - k) + d[2] * k, c[3] * (1 - k), c[4]]; r[0] = r[0] * (1 - .45 * smooth(14, 0, np.abs(z - 594 + .10 * x - 4)) * (1 - k))[:, None]; return tuple(r)
def lumpp(t):
    """The trunk; where it will break, fresh bright ice with a cold glow."""
    c, h, g, e, m = bodyp(t); k = 0
    for o, n in (K1, K2): n = unit(n); k = np.maximum(k, smooth(.80, .95, np.abs(t.n @ n)) * smooth(26, 18, np.abs((t.p - np.array(o, float)) @ n)))
    k = k * smooth(.97, .90, np.abs(t.p[:, 0]) / 136) * smooth(630, 615, t.p[:, 2]); d1, d2, idn = cells(t.p, 34, 71, .9, .2); q = ramp(.30 + .55 * idn + .25 * (noise(t.p, 18, 72, 2) - .5), (0, (44, 128, 206)), (.45, (120, 200, 244)), (1, (226, 248, 255))).astype(float); q = mix(q, np.array([240, 253, 255.]), smooth(.12, .02, d2) * .8)
    return mix(c, q, k), h, g * (1 - .3 * k), np.maximum(e, .22 * k), m
def skirtp(t):
    """Heavy near-black cloth, stiff with white ice along the torn hem."""
    c, h, g, e, m = heavy(t, [(6, 6, 16), (15, 15, 34), (27, 27, 54), (54, 56, 92)], (92, 98, 140), (3, 3, 9), fuzz=.03); a = np.arctan2(t.p[:, 1] - 8, t.p[:, 0]); zb = SR[0][0] - hemf(a); q = t.p[:, 2] - zb; w = smooth(40, 10, q) + smooth(74, 26, q) * .75 * (noise(t.p * [1, 1, .4], 13, 8, 3) - .35); k = smooth(.40, .60, w); c = mix(c, np.array([70, 96, 160.]), smooth(.12, .42, w) * .55); return mix(c, frost(t)[0], k), h, g * (1 - k), e, m
def eyep(t): d = np.hypot(np.abs(t.p[:, 0]) - 37, t.p[:, 2] - 714) / 7; return ramp(d, (0, (240, 255, 255)), (.6, (190, 248, 255)), (1, (90, 200, 250))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
RH, RS = ridge([skull, nose], 3.6), ridge([top, side, flip(side), ear, flip(ear)], 3.6)
def cut_(t, R_, vein, k0):
    c, h, g, e, m = ice(t, 60, vein=vein, k0=k0); q, f = R_(t.p); c = c * (.86 + .28 * f)[:, None]; c = mix(c, np.array([150, 222, 252.]), smooth(.2, 1, q) * .45 * smooth(.2, .6, t.ao)); c = mix(c, np.array([232, 251, 255.]), smooth(.70, 1, q) * (.30 + .5 * smooth(.35, .65, noise(t.p, 22, 77, 2))) * smooth(.25, .7, t.ao)); return c, h, g, e, m
def shardp(t):
    c, h, g, e, m = cut_(t, RS, .35, .16); k = smooth(735, 815, t.p[:, 2]); return mix(c, np.array([186, 232, 252.]), k * .34), h, g, e, m
def headp(t):
    c, h, g, e, m = cut_(t, RH, .45, .13); x, z = np.abs(t.p[:, 0]), t.p[:, 2]; fr = smooth(-40, -70, t.p[:, 1]); k = smooth(1, .45, np.hypot((x - 38) / 25, (z - 714) / 13)) * fr; c = mix(c, np.array([18, 72, 142.]), k * .62); k = smooth(4.5, 1, onface(t.p, MOUTH)) * fr; c = mix(c, np.array([10, 46, 108.]), k * .85); c = mix(c, np.array([176, 232, 254.]), smooth(4, 1, np.abs(onface(t.p, MOUTH) - 7.5)) * fr * .45); return c, h, g, e * (1 - k), m
def LAMP(t):
    """A small stolen flame burns behind the bars of each arm."""
    q = t.p * [np.sign(t.p[:, 0].mean()), 1, 1]; o = TW @ (np.array([CX - 12., CY, CZ]) - TC) + TC + [0, -4, 0]; d = np.hypot(np.linalg.norm(q[:, :2] - o[:2], axis=1) / 44, (q[:, 2] - o[2]) / 74); d = d + .22 * (noise(t.p, 22, 5, 2) - .5); c = ramp(np.clip(d, 0, 1.1), (0, (255, 240, 170)), (.35, (255, 188, 66)), (.7, (232, 104, 22)), (1.05, (120, 40, 12))).astype(float); return c, None, 0 * d, .78 - .30 * smooth(.4, 1.0, d), 0 * d
PALE = lambda t: ice(t, 40, [(60, 128, 186), (112, 184, 226), (170, 222, 246), (232, 250, 255)], .4)
def bootp(t):
    """Black hide, frozen: white where snow lies on it, pale scuffed edges."""
    c, h, g, e, m = heavy(t, [(10, 10, 24), (24, 26, 52), (42, 48, 86), (84, 98, 146)], (120, 140, 184), (4, 4, 10), fuzz=.03); f = np.clip(rel(t.fine, 95), 0, 1); c = mix(c, np.array([150, 186, 224.]), smooth(.3, .9, f) * .55); w = smooth(.50, .95, t.n[:, 2]) * .95 + .55 * (noise(t.p, 20, 41, 3) - .5); return mix(c, frost(t)[0], smooth(.44, .62, w)), h, g, e, m
def legp(t): a, b = ice(t, 64), bootp(t); k = smooth(130, 138, t.p[:, 2]); return (*(b[0] + (a[0] - b[0]) * k[:, None],), a[1], b[2] + (a[2] - b[2]) * k, a[3] * k, a[4])
DARK = lambda t: heavy(t, [(8, 7, 14), (14, 12, 24), (20, 18, 34), (28, 26, 46)])
GF = frosted(BRZ, lambda t: smooth(.55, 1.0, t.n[:, 2]) * smooth(60, 160, np.abs(t.p[:, 0])) * .92); RF = frosted(BRS, lambda t: smooth(.55, 1.0, t.n[:, 2]) * .74)
PAINT = {"chl": lumpp, "chr": lumpp, "head": headp, "shards": shardp, "eyes": eyep, "brows": frost, "body": lumpp, "belt": frosted(BRZ, lambda t: smooth(.3, .9, t.n[:, 2]) * .5), "rimb": BRZ, "studs": BRS, "clasp": BRS, "link": BRS, "straps": BRZ, "ring": BRS, "keya": BRS, "keyb": BRS, "keyc": BRS, "skirt": skirtp, "under": DARK}
for s in "lr": PAINT.update({"guard_" + s: GF, "rim_" + s: RF, "upper_" + s: lambda t: ice(t, 60), "fore_" + s: lambda t: ice(t, 60), "cuff_" + s: frosted(BRZ, lambda t: smooth(.4, .95, t.n[:, 2]) * .9), "cf_" + s: frost, "wrist_" + s: PALE, "wf_" + s: frost, "hand_" + s: lambda t: ice(t, 48, k0=.04), "cage_" + s: frosted(BRZ, lambda t: smooth(.4, .95, t.n[:, 2]) * .8), "cstud_" + s: BRS, "pane_" + s: LAMP, "bars_" + s: BRS, "cg_" + s: frost, "leg_" + s: legp, "toe_" + s: bootp, "sole_" + s: frosted(BRZ, lambda t: np.maximum(smooth(.35, .9, t.n[:, 2]), smooth(36, 44, t.p[:, 2]) * .62)), "heel_" + s: frosted(BRZ, lambda t: smooth(.5, 1, t.n[:, 2]) * .8), "as_" + s: frosted(BRZ, lambda t: smooth(.3, .95, t.n[:, 2]) * .8), "bf_" + s: frost})
_B = [("root", None, (0, 0, 0)), ("body", "root", (0, 0, 300)), ("chest", "body", (0, 4, 398)), ("head", "chest", (0, 0, 632)), ("arm_l", "chest", (138, 14, 600)), ("fore_l", "arm_l", (168, 14, 500)), ("arm_r", "chest", (-138, 14, 600)), ("fore_r", "arm_r", (-168, 14, 500)), ("leg_l", "root", (102, 16, 226)), ("leg_r", "root", (-102, 16, 226)), ("skirt", "body", (0, -90, 372)), ("skirt_b", "body", (0, 96, 372)), ("ring", "body", (0, RY + 10, 402)), ("key_a", "ring", tuple(KA[0])), ("key_b", "ring", tuple(KA[1])), ("key_c", "ring", tuple(KA[2])), ("fing_l", "fore_l", (196, 0, 258)), ("fing_r", "fore_r", (-196, 0, 258)),
      ("crown", "head", (0, 0, 735)), ("sh_l", "chest", (60, 4, 570)), ("sh_r", "chest", (-66, 4, 570)), ("harn", "chest", (0, 0, 500)), ("pad_l", "chest", (128, 14, 575)), ("pad_r", "chest", (-128, 14, 575))]
_N = [b[0] for b in _B]; BONES = [(n, -1 if q is None else _N.index(q), at) for n, q, at in _B]
