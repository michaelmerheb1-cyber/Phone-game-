"""The wax ogre with powder kegs grown into its back, sheet 07. Blows up."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 3.4 / 722; FAR = 2300; TEX = 1024
def surf(c, o, d, far=420):
    """Where a ray from outside meets the clay: starts at o + d * far and comes in."""
    o, d = np.asarray(o, float), unit(np.asarray(d, float)); t = np.linspace(far, 0, 600); f = c.field(o + d * t[:, None]); i = np.argmax(f < 0); return o + d * t[i] if (f < 0).any() else o
def drop(c, base, pts, r0, r1, k=9, sink=.35):
    """A run of wax: thin where it comes from, fat and round at the end. pts = [(origin, direction)] onto `base`."""
    p = [surf(base, o, d) - unit(np.asarray(d, float)) * r1 * sink for o, d in pts]; c.line(p, list(np.linspace(r0, r1 * .86, len(p))), k=k); e = p[-1]; c.ball(e + [0, 0, -r1 * .15], (r1, r1, r1 * 1.18), k=k * .6)
def tongues(spec, blur=.045, w=.62):      # finger-wide runs with round ends, soft arches between them
    def rough(x): return np.max([l * np.clip(1.12 - (np.abs((x - c + math.pi) % math.tau - math.pi) / (q * w)) ** 5, 0, 1) for c, q, l in spec], 0)
    return lambda a: table(rough, a, blur)
def melt(b, thick, edge, c0, rad, r=11, k=9, top=1e3):
    """A second skin of wax over `b`: thin above, fat and round where it stops. edge(angle) -> height of its hem, measured round the upright line c0; rad: about how far out that is."""
    from scipy.spatial import cKDTree
    aa = np.linspace(-math.pi * 1.2, math.pi * 1.2, 2600); ez = edge(aa); tree = cKDTree(np.c_[aa * rad, ez])
    def f(P, d):
        a = np.arctan2(P[:, 1] - c0[1], P[:, 0] - c0[0]); z = P[:, 2]; g, _ = tree.query(np.c_[a * rad, z]); g = np.where(z < edge(a), g, -g)
        th = thick * (.50 + .70 * smooth(46, 8, -g)) - (thick + 14) * smooth(top - 50, top, z); e = b.field(P) - th; q0, q1 = e + r, g + r; o = np.hypot(np.maximum(q0, 0), np.maximum(q1, 0)) + np.minimum(np.maximum(q0, q1), 0) - r
        h = np.maximum(k - np.abs(d - o), 0) / k; return np.minimum(d, o) - h * h * k * .25
    return f
def lumps(P, size, seed, amp): return amp * 2 * (noise(P, size, seed, 2) - .5)
def bib_(P):      # how far inside the edge of the apron: a bib that hangs from the chest strap and widens to the belt
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; w = np.interp(z, [250, 330, 392], [142, 112, 74]); return np.minimum(np.minimum(w - np.abs(x), 402 - z), -y - 40)
def bib(P): return smooth(-1, 4, bib_(P))
def body():
    b = Clay(34).ball((0, -52, 292), (154, 128, 118)).ball((0, 60, 300), (158, 122, 130)).ball((0, 14, 420), (142, 112, 88)); b.cap((0, -20, 470), (0, -60, 510), 82, 60)
    for s in (1, -1): b.cap((s * 92, 30, 450), (s * 118, 96, 486), 50, 46, k=30)
    b.cap((0, 60, 480), (0, 24, 560), 60, 58, k=30); c = Clay(12); c.o = list(b.o); c.lo, c.hi = list(b.lo), list(b.hi)
    c.ball((76, -166, 288), (33, 20, 33), k=12); c.ball((-86, -158, 300), (22, 18, 30), k=10); c.cap((-84, -160, 330), (-86, -166, 300), 11, 18, k=10); c.ball((36, 172, 296), (30, 20, 34), k=12); c.ball((-52, 168, 286), (26, 18, 26), k=12)
    F, Bk = (0, -1, 0), (0, 1, 0)
    for pts, r0, r1 in ([((-40, 0, 378), F), ((-41, 0, 362), F), ((-42, 0, 352), F)], 8, 14), : drop(c, b, pts, r0, r1)
    # the melt on its back: one skin between and under the kegs, its edge in fat tongues
    y = lambda x, z, o=0: surf(b, (x, 0, z), Bk) + [0, o, 0]
    for q, r in (([(0, 74, 562), (0, 104, 520), (0, 132, 474), y(0, 430, 4)], [36, 32, 30, 34]), ([(0, 100, 516), (44, 122, 544), (92, 118, 562)], [28, 18, 15]), ([(0, 100, 516), (-44, 122, 544), (-92, 118, 562)], [28, 18, 15])): c.line([np.asarray(v, float) for v in q], r, k=15)
    LB = [(1.57 + v, w, l) for v, w, l in ((-1.30, .12, 54), (-.90, .10, 22), (-.58, .12, 82), (-.24, .09, 40), (.10, .12, 58), (.47, .12, 96), (.86, .10, 26), (1.26, .13, 66), (-1.75, .14, 26), (1.7, .14, 40))]
    TB = tongues(LB, .035, 1.0); c.also(melt(b, 13, lambda a: 428 + 60 * smooth(.35, -.35, np.sin(a)) - TB(a), (0, 20), 150)); c.also(lambda P, d: d - lumps(P, 84, 4, 4.0) * smooth(236, 262, P[:, 2]) * (1 - bib(P))); c.also(lambda P, d: d - 8 * bib(P)); return clay(c, 1080, 3.0, 1)
def head():
    c = Clay(14).ball((0, -58, 552), (71, 64, 50)).ball((0, -84, 488), (80, 54, 40)).ball((0, -106, 484), (58, 38, 30), k=16).ball((0, -98, 524), (58, 36, 22), k=10)
    c.line([(-76, -70, 572), (-54, -112, 582), (-24, -132, 592), (0, -130, 594), (24, -132, 592), (54, -112, 582), (76, -70, 572)], [12, 16, 17, 15, 17, 16, 12], k=9); c.ball((0, -100, 594), (52, 34, 16), k=14)      # one heavy brow, low in the middle
    for s in (1, -1): c.ball((s * 28, -138, 554), (25, 17, 22), k=5, cut=True); c.ball((s * 54, -108, 530), (20, 18, 13), k=9); c.cap((s * 74, -52, 556), (s * 86, -44, 562), 13, 8, k=8); c.ball((s * 62, -84, 482), (24, 30, 26), k=10)
    c.ball((0, -138, 542), (14, 11, 10), k=6); c.line([(-64, -118, 490), (-34, -148, 497), (0, -156, 499), (34, -148, 497), (64, -118, 490)], [15, 17, 17, 17, 15], k=16)      # the under lip sticks out
    c.line([(-72, -112, 508), (-38, -150, 518), (0, -158, 519), (38, -150, 516), (72, -112, 504)], [4, 6, 7, 6, 4], k=4, cut=True); c.line([(58, -108, 500), (60, -112, 480), (59, -110, 466)], [7, 9, 12], k=7); c.line([(74, -40, 586), (80, -44, 560), (80, -46, 540)], [9, 9, 12], k=8); c.line([(-74, -30, 584), (-80, -34, 566), (-79, -34, 552)], [9, 9, 12], k=8)
    c.also(lambda P, d: d - lumps(P, 50, 5, 2.0) * smooth(-112, -86, P[:, 1])); return clay(c, 700, 2.4, 1)
tusks = group([limb([(s * 48, -134, 500), (s * 55, -152, 520), (s * (52 - 4 * s), -156, 540 + 12 * s)], [14, 12, 2], lo=4, seg=6) for s in (1, -1)])
EY = [(s * 28, -126, 554) for s in (1, -1)]; eyes = group([turned([(23, -6), (20, 3), (0, 8)], [0, 3, 0], e, (e[0] * .006, -1, .02), (0, 0, 1), seg=8, arc=0) for e in EY])
D3 = unit(np.array([.42, .52, .74])); D2 = D3 * [-1, 1, 1]; B = [((0, 26, 606), np.array([0, .10, .995]), 68, 104), ((118, 122, 520), D3, 60, 116), ((-118, 122, 520), D2, 60, 116)]
def kegwax(i, ang):
    """A soft cap of melt on a keg's lid, running down its staves. ang = [(angle, length)]."""
    a, d, r, h = B[i]; d = unit(np.asarray(d, float)); R = frame(d, (0, 1, 0)); c = Clay(13); top = np.array(a) + d * h * .5; c.ball(top + d * 1, (r * .95, r * .95, 11), R)
    for q, l in ang: u = R @ [math.cos(q), math.sin(q), 0]; c.line([top + u * r * .6 + d * 4, top + u * (r + 1) - d * 5, top + u * (r + 7) - d * (10 + l * .5), top + u * (r + 7) - d * (10 + l)], [13, 12, 9, 11], k=13)
    return clay(c, 170, 2.6, 1)
KW = [[(.3, 10), (1.5, 30), (2.6, 8), (3.9, 34), (4.9, 14), (5.6, 26)], [(.2, 26), (1.7, 6), (2.8, 22), (4.1, 8), (5.2, 14)], [(.5, 6), (1.5, 24), (3.0, 12), (4.3, 22), (5.5, 8)]]
fuse = limb([(0, 28, 656), (-3, 26, 676), (4, 32, 690), (16, 40, 696)], [7, 6, 6, 5], lo=5, seg=6); FA = (17, 42, 694); fl = flame(FA, 44, 15)
def wick(i):      # the other two kegs burn as well
    a, d, r, h = B[i]; p = np.array(a) + np.asarray(d) * (h * .5 + 8); q = p + np.asarray(d) * 16 + [0, 0, 6]; return limb([p, q], [7, 6], lo=2, seg=5), tuple(q + [0, 0, 4])
W1, F1 = wick(1); W2_, F2 = wick(2)
SK = [(112, -200, 200, -156, 180), (160, -190, 190, -156, 176), (215, -160, 160, -150, 160)]
_rg = np.random.default_rng(21); _ta = np.linspace(-math.pi, math.pi, 13, endpoint=False) + _rg.uniform(-.12, .12, 13); _tl = np.where(np.arange(13) % 2, _rg.uniform(24, 42, 13), _rg.uniform(6, 18, 13))
def rag(a):      # torn cloth: points that hang, sharp nicks between
    d = np.abs((np.asarray(a)[..., None] - _ta + math.pi) % math.tau - math.pi) / (math.pi / 13); return np.max(_tl * np.clip(1 - d ** 1.25, -.25, 1), -1)
skirt = drape(SK, lambda a: rag(a) + 12 * np.cos(2 * a + math.pi) - 4, 35, 3, 7, folds=lambda a, z: (.030 + .055 * smooth(205, 130, z)) * np.sin(a * 9 + 1) * smooth(222, 200, z))
def one_side(p, nu, nv):      # the light one keeps only its outside and hem: seen from above that is all there is, and far away it no longer folds up to nothing
    m = p[1]; F = m.F[(m.F < (nv + 1) * nu).all(1)]; u, inv = np.unique(F, return_inverse=True); return p[0], Mesh(m.V[u], inv.reshape(-1, 3))
skirt = one_side(skirt, 35, 3)
WA = bodyform([(200, -166, 166, -172, 168), (230, -166, 166, -178, 172), (262, -164, 164, -178, 172)], seg=16, n=2.0)
belt = hoop(WA, 206, 250, 7, 18); buckle = sweep([(-40, -190, 196), (40, -190, 196), (40, -192, 262), (-40, -192, 262)], [(-9, -8), (9, -8), (9, 8), (-9, 8)], 5, (0, -1, 0), closed=True, smooth_=False, arc=0)
def lp(a): p, n = on(WA, 228, a, 10); t = np.cross(n, [0, 0, 1]); return sweep([p - [0, 0, 31], p + [0, 0, 31]], [(-10, -6), (10, -6), (10, 7), (-10, 7)], 4, n, lo=2, arc=0)
loops = group([lp(-math.pi / 2 + s * .95) for s in (1, -1)] + [lp(math.pi / 2 + s * .9) for s in (1, -1)])
def st(pts, w=20, th=6, lo=7, c=(0, 10, 300)): c = np.asarray(c, float); return sweep(pts, [(-w, -th), (w, -th), (w, th), (-w, th)], 4, lambda p: unit((p - c) * [1, 1, .8]), lo=lo, arc=0)
chest = st([(-156, -62, 330), (-132, -108, 372), (-70, -146, 402), (0, -156, 412), (70, -146, 402), (132, -108, 372), (156, -62, 330)], 19, 7, 9); bk2 = sweep([(-31, -166, 386), (31, -166, 386), (31, -162, 438), (-31, -162, 438)], [(-8, -7), (8, -7), (8, 7), (-8, 7)], 4, (0, -1, .1), closed=True, smooth_=False, arc=0)
over = group([st([(s * 82, -140, 420), (s * 100, -104, 478), (s * 122, -30, 512), (s * 132, 44, 480), (s * 128, 110, 410)], 17, 6, 7) for s in (1, -1)]); rings = group([torus(17, 5, (s * 84, -146, 424), (s * .2, -1, .3), 8) for s in (1, -1)])
def arm():
    b = Clay(20).line([(116, 14, 452), (178, 4, 398), (212, -8, 320), (212, -22, 262)], [56, 62, 60, 48]); b.ball((210, -32, 222), (44, 50, 44), k=16); c = Clay(10); c.o, c.lo, c.hi = list(b.o), list(b.lo), list(b.hi)
    for i, y in enumerate((-74, -49, -22, 5)): c.line([(222, y, 214), (229 - i * 2, y - 5, 190), (214, y - 5, 173 - (i in (1, 2)) * 5)], [17.5, 17.5, 15], k=5)
    c.line([(186, -62, 232), (170, -76, 206), (175, -74, 192)], [15, 15, 13], k=7); O = lambda x, y, z, a: ((x, y, z), (math.cos(a), math.sin(a), 0))
    # two skins of melt, one off the shoulder and one off the elbow, edges in fat tongues
    A1 = [(-1.9, .30, 34), (-1.25, .28, 78), (-.72, .24, 30), (-.22, .30, 98), (.30, .24, 40), (.80, .30, 106), (1.35, .26, 36), (1.9, .30, 84), (2.6, .4, 30)]; A2 = [(-1.5, .30, 20), (-.85, .28, 46), (-.2, .26, 16), (.35, .30, 58), (.95, .28, 22), (1.55, .30, 50), (2.3, .3, 20)]
    T1, T2 = tongues(A1, .06, .8), tongues(A2, .07, .8); c.also(melt(b, 12, lambda a: 440 - T1(a), (172, 4), 64, 10)); c.also(melt(b, 10, lambda a: 318 - T2(a), (208, -10), 60, 9, top=390))
    c.also(lambda P, d: d - lumps(P, 66, 6, 4.0) * smooth(214, 250, P[:, 2])); return clay(c, 580, 2.8, 1)
def leg():
    c = Clay(20).cap((97, 8, 158), (100, 4, 84), 55, 64); c.box((108, -6, 36), (74, 92, 38), 32, k=22)
    for i, x in enumerate((58, 98, 140)): c.ball((x, -94 + abs(i - 1) * 9, 27), (25, 26, 27), k=5)
    b = Clay(20); b.o, b.lo, b.hi = list(c.o), list(c.lo), list(c.hi)
    for x, y, z0, z1, r, d in ((150, 0, 120, 78, 13, (1, .1, 0)), (100, 0, 118, 96, 11, (.2, -1, 0)), (100, 0, 120, 74, 13, (.3, 1, 0))): drop(c, b, [((x * .7, y, z), d) for z in np.linspace(z0, z1, 3)], r * .5, r, 9, .3)
    c.also(lambda P, d: d - lumps(P, 46, 8, 2.6) * smooth(20, 50, P[:, 2])); c.box((100, 0, -40), (130, 150, 40), 0, k=0, cut=True); return clay(c, 380, 2.8, 1)
def skirtw(V):      # high up it hangs from the belt, low down each side goes with its leg, so no thigh comes through
    z, x = V[:, 2], V[:, 0]; hi = smooth(196, 232, z); q = (z < 196) * smooth(200, 120, z) * smooth(8, 90, np.abs(x)) * .62
    return [("body", hi), ("skirt", (1 - hi) * (1 - q)), ("leg_l", q * (x > 0)), ("leg_r", q * (x <= 0))]
A, L = arm(), leg()
parts = [Part("body", body(), "wax", "body", .95, reach=24), Part("head", head(), "wax", "head", 1.2), Part("tusks", tusks, "bone", "head", 1), Part("eyes", eyes, "eye", "head", 1.2), *[Part("keg%d" % i, staves(r, h, 8, a, d), "wood", "keg%d" % i, .95) for i, (a, d, r, h) in enumerate(B)], *[Part("hoop%d" % i, ring(r + 5, 20, 5, np.array(a) + np.asarray(d) * h * .27, d), "iron", "keg%d" % i, .9) for i, (a, d, r, h) in enumerate(B)], *[Part("kw%d" % i, kegwax(i, KW[i]), "wax", "keg%d" % i, .9) for i in range(3)], Part("fuse", fuse, "rope", "keg0", .8), Part("flame", fl, "flame", "flame", 1, noao=True), Part("wick1", W1, "rope", "keg1", .8), Part("wick2", W2_, "rope", "keg2", .8), Part("flame1", flame(F1, 38, 13), "flame", "keg1", 1, noao=True), Part("flame2", flame(F2, 38, 13), "flame", "keg2", 1, noao=True),
         Part("skirt", skirt, "cloth", skirtw, .85, sheet=70), Part("belt", belt, "strap", "body", .8), Part("buckle", buckle, "iron", "body", .9), Part("loops", loops, "iron", "body", .8), Part("chest", chest, "strap", "body", .8), Part("bk2", bk2, "iron", "body", .9), Part("over", over, "strap", "body", .8), Part("rings", rings, "iron", "body", .8),
         *[Part(n + s, p if s == "l" else mirrored(p), "wax", w, .95) for s, g in (("l", 1), ("r", -1)) for n, p, w in (("arm_", A, bend_weights((.18 * g, -.05, -.98), (g * 206, -4, 340), 26, "arm_" + s, "fore_" + s)), ("leg_", L, "leg_" + s))]]
W2 = [(160, 80, 18), (230, 150, 50), (255, 206, 112), (255, 240, 186)]; wx = lambda t: wax(t, W2, (236, 150, 52), (132, 66, 18), soft=.25); STR = lambda t: heavy(t, [(22, 14, 22), (46, 32, 44), (74, 54, 66), (112, 88, 98)], (170, 138, 140), (10, 6, 12)); CL = [(8, 40, 44), (16, 84, 84), (36, 134, 124), (106, 200, 174)]; cl = lambda t: heavy(t, CL, (170, 232, 206), (4, 18, 22)); BR = lambda t: iron(t, [(70, 74, 86), (128, 134, 150), (184, 190, 204), (236, 240, 248)], (255, 255, 255), (28, 28, 38), rust=.05)
def kegp(t):
    c0 = np.zeros((len(t.p), 3)); d = np.array([np.linalg.norm(t.p - np.array(a), axis=1) for a, *_ in B]); i = d.argmin(0)
    for k in range(3):
        q = i == k
        if q.any(): R = frame(B[k][1], (0, 1, 0)); p = t.p[q]; u = mats_sub(t, q); u.p = (p - np.array(B[k][0])) @ R; c0[q] = planks(u, [(24, 28, 42), (46, 54, 76), (72, 84, 112), (112, 128, 160)], (158, 176, 206), (12, 12, 22), ring=13)[0]
    return c0, None, 0 * d[0], 0 * d[0], 0 * d[0]
def mats_sub(t, q):
    import copy; u = copy.copy(t)
    for k in ("p", "n", "fine", "broad", "ao", "near"): setattr(u, k, getattr(t, k)[q])
    return u
def headp(t):
    c, *r = wx(t); 
    for e in EY: d = np.linalg.norm((t.p - e) * [1, .6, 1.1], axis=1); c = mix(c, np.array([120., 44, 6]), smooth(23, 14, d) * .9)
    return (c, *r)
def eyep(t):
    """Heavy lids half down, small pupils that don't quite look the same way."""
    x, z = t.p[:, 0], t.p[:, 2]; sg = np.sign(x); u = x - sg * 28; w = z - 554; lid = 5 - .16 * sg * u + 2 * (sg > 0); ball = np.hypot(u, w); L = (.55 + .5 * sun(t.n))[:, None]
    c = np.tile([255., 246, 214], (len(x), 1)); c = mix(c, np.array([214., 150, 90]), smooth(14, 22, ball) * .6); pu = np.hypot(u - 4 * sg - 1, w + 5); c = mix(c, np.array([28., 18, 40]), smooth(8, 6, pu)); up = smooth(lid - 1, lid + 1, w); c = mix(c, np.array([244., 192, 118]) * L, up); c = mix(c, np.array([84., 38, 14]), smooth(3.4, 1.6, np.abs(w - lid)))
    return c, None, 0 * x, .74 * (1 - up) * smooth(6, 8, pu) * smooth(2, 4, np.abs(w - lid)), 0 * x
def bodyp(t):
    """Wax, with a blue apron over the belly: a stitched hem, burn holes and wax spilled on it."""
    c, *r = wx(t); e = bib_(t.p) + 4 * (noise(t.p, 24, 31, 1) - .5); k, *_ = cl(t); x, z = t.p[:, 0], t.p[:, 2]; L = (.5 + .6 * sun(t.n))[:, None]; k = mix(k, np.array([150., 226, 200]) * L, smooth(0, 2, e) * smooth(9, 7, e) * .8); st_ = smooth(.30, .22, np.abs(((x * .5 + z) / 15) % 1 - .5)) * smooth(2.6, 1.4, np.abs(e - 14)); k = mix(k, np.array([238., 206, 130]), st_)
    h = noise(t.p, 40, 77, 2); k = mix(k, np.array([14., 10, 26]), smooth(.79, .84, h) * smooth(16, 24, e) * .7); on_ = smooth(-1, 1.5, e); c = mix(c, c * .45, smooth(-12, -1, e) * (1 - on_)); c = mix(c, k, on_); return (c, *r)
def legp(t):      # dark wraps on foot and shin, the toes stick out
    c, *r = wx(t); k, *_ = heavy(t, [(26, 18, 34), (54, 40, 66), (86, 68, 98), (126, 106, 138)], (186, 160, 190), (10, 6, 16)); z = t.p[:, 2] + .22 * t.p[:, 0] * np.sign(t.p[:, 0]); k = k * (1 - .55 * smooth(.40, .47, np.abs((z / 24) % 1 - .5)))[:, None]; m = smooth(-80, -72, t.p[:, 1]) * smooth(126, 122, t.p[:, 2] + 6 * np.sin(t.p[:, 0] * .1)); c = mix(c, c * .5, smooth(-92, -80, t.p[:, 1]) * (1 - m) * (t.p[:, 2] < 60)); return (mix(c, k, m), *r)
PAINT = {"body": bodyp, "head": headp, "tusks": lambda t: wax(t, [(168, 98, 26), (226, 160, 72), (250, 210, 128), (255, 238, 184)], (236, 150, 50), gloss=.35), "eyes": eyep, **{"keg%d" % i: kegp for i in range(3)}, **{"hoop%d" % i: BR for i in range(3)}, "kw0": wx, "kw1": wx, "kw2": wx, "fuse": lambda t: heavy(t, [(50, 22, 8), (104, 50, 20), (150, 82, 36), (200, 124, 62)]), "flame": flame_paint(FA, 44), "skirt": cl, "wick1": lambda t: heavy(t, [(50, 22, 8), (104, 50, 20), (150, 82, 36), (200, 124, 62)]), "wick2": lambda t: heavy(t, [(50, 22, 8), (104, 50, 20), (150, 82, 36), (200, 124, 62)]), "flame1": flame_paint(F1, 38), "flame2": flame_paint(F2, 38), "belt": STR, "chest": STR, "over": STR, "buckle": BR, "loops": BR, "bk2": BR, "rings": BR, "arm_l": wx, "arm_r": wx, "leg_l": legp, "leg_r": legp}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 10, 230)), ("head", 1, (0, -44, 505)), ("arm_l", 1, (130, 12, 445)), ("fore_l", 3, (206, -4, 340)), ("arm_r", 1, (-130, 12, 445)), ("fore_r", 5, (-206, -4, 340)), ("leg_l", 0, (99, 8, 150)), ("leg_r", 0, (-99, 8, 150)), ("skirt", 1, (0, 10, 225)), ("keg0", 1, (0, 26, 556)), ("keg1", 1, (96, 94, 477)), ("keg2", 1, (-96, 94, 477)), ("flame", 10, (17, 42, 696))]
