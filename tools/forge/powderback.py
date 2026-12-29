"""The wax ogre with powder kegs grown into its back, sheet 07. Blows up."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 3.4 / 722; FAR = 1000; TEX = 1024
def body():
    c = Clay(34).ball((0, -52, 292), (154, 128, 118)).ball((0, 60, 300), (158, 122, 130)).ball((0, 14, 420), (142, 112, 88)); c.cap((0, -20, 470), (0, -60, 510), 82, 60)
    for s in (1, -1): c.cap((s * 92, 30, 450), (s * 118, 96, 486), 50, 46, k=30); c.ball((s * 70, -168, 286), (32, 22, 32), k=10) if s > 0 else c.ball((-84, -158, 300), (24, 18, 26), k=10)
    c.cap((0, 60, 480), (0, 24, 560), 60, 58, k=30)
    for x, y, z0, z1, r in ((-40, -170, 356, 336, 11), (-86, -156, 316, 296, 13), (70, 168, 400, 344, 15), (-42, 172, 406, 360, 15), (12, 178, 420, 372, 13), (-96, 158, 390, 350, 12), (110, 140, 420, 330, 14), (30, 178, 290, 268, 22), (-30, 176, 296, 276, 20)): c.cap((x * .97, y * .95, z0 + 14), (x, y, z1), r * .7, r, k=9)
    return clay(c, 900, 3.2, 1)
def head():
    c = Clay(16).ball((0, -72, 546), (70, 62, 60)).ball((0, -96, 497), (76, 52, 41)); c.cap((-30, -126, 580), (30, -126, 580), 17, k=12)
    for s in (1, -1): c.cap((s * 24, -130, 580), (s * 58, -108, 566), 16, 14, k=10); c.ball((s * 21, -136, 556), (15, 12, 13), k=5, cut=True); c.cap((s * 70, -60, 560), (s * 84, -52, 566), 15, 9, k=8); c.cap((s * 66, -76, 520), (s * 70, -72, 470), 10, 12, k=10)
    c.ball((0, -138, 536), (15, 12, 10), k=8); c.line([(-62, -118, 508), (-30, -146, 514), (0, -150, 516), (30, -146, 514), (62, -118, 508)], [5, 6, 6, 6, 5], k=6, cut=True); return clay(c, 520, 2.6, 1)
tusks = group([limb([(s * 48, -132, 506), (s * 52, -142, 524), (s * 47, -146, 548)], [11, 9, 2], lo=3, seg=6) for s in (1, -1)])
EY = [(s * 21, -127, 556) for s in (1, -1)]; eyes = group([turned([(13, -4), (11.5, 3), (0, 6)], [0, 3, 0], e, (e[0] * .006, -1, .02), (0, 0, 1), seg=8, arc=0) for e in EY])
D3 = unit(np.array([.42, .52, .74])); D2 = D3 * [-1, 1, 1]; B = [((0, 26, 606), np.array([0, .10, .995]), 68, 104), ((118, 122, 520), D3, 60, 116), ((-118, 122, 520), D2, 60, 116)]
kegs = group([staves(r, h, 8, a, d) for a, d, r, h in B]); hoops = group([ring(r + 5, 20, 5, np.array(a) + np.asarray(d) * h * .27, d) for a, d, r, h in B])
def kegwax(i):
    a, d, r, h = B[i]; d = unit(np.asarray(d, float)); R = frame(d, (0, 1, 0)); c = Clay(12); top = np.array(a) + d * h * .5; c.ball(top - d * 2, (r * .92, r * .92, 15), R); rng = np.random.default_rng(i + 2)
    for q in np.linspace(0, math.tau, 8, endpoint=False) + rng.uniform(-.2, .2, 8): u = R @ [math.cos(q), math.sin(q), 0]; l = rng.uniform(8, 48); c.line([top + u * r * .55, top + u * (r + 3) - d * 8, top + u * (r + 8) - d * (12 + l)], [13, 12, 9], k=10)
    return clay(c, 170, 2.6, 1)
fuse = limb([(0, 28, 656), (-3, 26, 676), (4, 32, 690), (16, 40, 696)], [7, 6, 6, 5], lo=5, seg=6); FA = (17, 42, 694); fl = flame(FA, 34, 11)
SK = [(118, -188, 188, -142, 168), (160, -178, 178, -146, 166), (215, -160, 160, -150, 160)]
rag = dipped(8, 15, -6, 30); skirt = drape(SK, lambda a: rag(a) * 1.0 - 6, 24, 4, 7, folds=lambda a, z: .05 * np.sin(a * 8 + 1) * smooth(215, 130, z))
WA = bodyform([(200, -166, 166, -172, 168), (230, -166, 166, -178, 172), (262, -164, 164, -178, 172)], seg=16, n=2.0)
belt = hoop(WA, 206, 250, 7, 18); buckle = sweep([(-40, -190, 196), (40, -190, 196), (40, -192, 262), (-40, -192, 262)], [(-9, -8), (9, -8), (9, 8), (-9, 8)], 5, (0, -1, 0), closed=True, smooth_=False, arc=0)
def lp(a): p, n = on(WA, 228, a, 10); t = np.cross(n, [0, 0, 1]); return moved(block((18, 12, 62), 4), np.stack([t, n, [0, 0, 1]], 1), p)
loops = group([lp(-math.pi / 2 + s * .95) for s in (1, -1)] + [lp(math.pi / 2 + s * .9) for s in (1, -1)])
def st(pts, w=20, th=6, lo=7, c=(0, 10, 300)): c = np.asarray(c, float); return sweep(pts, [(-w, -th), (w, -th), (w, th), (-w, th)], 4, lambda p: unit((p - c) * [1, 1, .8]), lo=lo, arc=0)
chest = st([(-156, -62, 330), (-132, -108, 372), (-70, -146, 402), (0, -156, 412), (70, -146, 402), (132, -108, 372), (156, -62, 330)], 19, 7, 9); bk2 = sweep([(-31, -166, 386), (31, -166, 386), (31, -162, 438), (-31, -162, 438)], [(-8, -7), (8, -7), (8, 7), (-8, 7)], 4, (0, -1, .1), closed=True, smooth_=False, arc=0)
over = group([st([(s * 82, -140, 420), (s * 100, -104, 478), (s * 122, -30, 512), (s * 132, 44, 480), (s * 128, 110, 410)], 17, 6, 7) for s in (1, -1)]); rings = group([torus(17, 5, (s * 84, -146, 424), (s * .2, -1, .3), 8) for s in (1, -1)])
def arm():
    c = Clay(20).line([(116, 14, 452), (178, 4, 398), (212, -8, 320), (212, -22, 262)], [56, 62, 60, 48]); c.ball((210, -32, 222), (44, 50, 44), k=16)
    for i, y in enumerate((-72, -48, -22, 4)): c.line([(222, y, 214), (228 - i * 2, y - 4, 190), (214, y - 4, 174 - (i in (1, 2)) * 5)], [17, 17, 15], k=6)
    c.line([(186, -62, 232), (172, -74, 206), (176, -72, 194)], [15, 14, 12], k=8)
    for x, y, z0, z1, r in ((236, -40, 420, 380, 14), (250, 6, 400, 340, 15), (240, 46, 390, 326, 15), (206, -66, 380, 344, 14), (262, -20, 330, 300, 13), (170, 66, 410, 352, 14), (220, -58, 330, 300, 11)): c.cap((x * .93, y * .85, z0 + 12), (x, y, z1), r * .75, r, k=12)
    return clay(c, 620, 2.8, 1)
def leg():
    c = Clay(20).cap((98, 10, 160), (100, 4, 84), 66, 66); c.box((108, -6, 36), (74, 92, 38), 32, k=22)
    for i, x in enumerate((60, 98, 138)): c.ball((x, -92 + abs(i - 1) * 8, 26), (24, 26, 25), k=7)
    c.cap((104, -58, 128), (106, -68, 92), 9, 12, k=8); c.box((100, 0, -40), (120, 140, 40), 0, k=0, cut=True); return clay(c, 330, 2.8, 1)
A, L = arm(), leg()
parts = [Part("body", body(), "wax", "body", .95, reach=24), Part("head", head(), "wax", "head", 1.2), Part("tusks", tusks, "bone", "head", 1), Part("eyes", eyes, "eye", "head", 1.2), Part("kegs", kegs, "wood", "body", .95), Part("hoops", hoops, "iron", "body", .9), Part("kw0", kegwax(0), "wax", "body", .9), Part("kw1", kegwax(1), "wax", "body", .9), Part("kw2", kegwax(2), "wax", "body", .9), Part("fuse", fuse, "rope", "body", .8), Part("flame", fl, "flame", "flame", 1, noao=True),
         Part("skirt", skirt, "cloth", lambda V: [("body", smooth(150, 230, V[:, 2])), ("skirt", 1 - smooth(150, 230, V[:, 2]))], .85, sheet=70), Part("belt", belt, "strap", "body", .8), Part("buckle", buckle, "iron", "body", .9), Part("loops", loops, "iron", "body", .8), Part("chest", chest, "strap", "body", .8), Part("bk2", bk2, "iron", "body", .9), Part("over", over, "strap", "body", .8), Part("rings", rings, "iron", "body", .8),
         *[Part(n + s, p if s == "l" else mirrored(p), "wax", w, .95) for s, g in (("l", 1), ("r", -1)) for n, p, w in (("arm_", A, bend_weights((.18 * g, -.05, -.98), (g * 206, -4, 340), 26, "arm_" + s, "fore_" + s)), ("leg_", L, "leg_" + s))]]
W2 = [(158, 74, 10), (224, 134, 28), (252, 188, 70), (255, 226, 130)]; wx = lambda t: wax(t, W2, (238, 122, 18), (134, 60, 10), soft=.25); STR = lambda t: heavy(t, [(42, 18, 10), (84, 40, 24), (118, 60, 38), (158, 90, 58)], (210, 118, 64), (20, 8, 5)); BR = lambda t: iron(t, [(76, 32, 10), (134, 66, 22), (184, 100, 38), (232, 148, 68)], (255, 188, 98), (42, 16, 6), rust=.16)
def kegp(t):
    c0 = np.zeros((len(t.p), 3)); d = np.array([np.linalg.norm(t.p - np.array(a), axis=1) for a, *_ in B]); i = d.argmin(0)
    for k in range(3):
        q = i == k
        if q.any(): R = frame(B[k][1], (0, 1, 0)); p = t.p[q]; u = mats_sub(t, q); u.p = (p - np.array(B[k][0])) @ R; c0[q] = planks(u, [(42, 18, 8), (84, 40, 18), (122, 62, 30), (162, 90, 48)], (204, 124, 66), (26, 9, 4))[0]
    return c0, None, 0 * d[0], 0 * d[0], 0 * d[0]
def mats_sub(t, q):
    import copy; u = copy.copy(t)
    for k in ("p", "n", "fine", "broad", "ao", "near"): setattr(u, k, getattr(t, k)[q])
    return u
def headp(t):
    c, *r = wx(t); 
    for e in EY: d = np.linalg.norm((t.p - e) * [1, .6, 1.1], axis=1); c = mix(c, np.array([120., 44, 6]), smooth(23, 14, d) * .9)
    return (c, *r)
def eyep(t): d = np.min([np.linalg.norm(t.p - e, axis=1) for e in EY], 0) / 12; return ramp(d, (0, (255, 246, 150)), (.5, (255, 214, 60)), (1, (240, 130, 8))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
PAINT = {"body": wx, "head": headp, "tusks": lambda t: wax(t, [(150, 96, 44), (214, 166, 104), (246, 218, 166), (255, 244, 214)]), "eyes": eyep, "kegs": kegp, "hoops": BR, "kw0": wx, "kw1": wx, "kw2": wx, "fuse": lambda t: heavy(t, [(50, 22, 8), (104, 50, 20), (150, 82, 36), (200, 124, 62)]), "flame": flame_paint(FA, 34), "skirt": lambda t: heavy(t, [(34, 18, 26), (70, 42, 52), (100, 64, 74), (136, 92, 98)], (166, 112, 108), (18, 8, 12)), "belt": STR, "chest": STR, "over": STR, "buckle": BR, "loops": BR, "bk2": BR, "rings": BR, **{n + s: wx for n in ("arm_", "leg_") for s in "lr"}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 10, 230)), ("head", 1, (0, -44, 505)), ("arm_l", 1, (130, 12, 445)), ("fore_l", 3, (206, -4, 340)), ("arm_r", 1, (-130, 12, 445)), ("fore_r", 5, (-206, -4, 340)), ("leg_l", 0, (99, 8, 150)), ("leg_r", 0, (-99, 8, 150)), ("flame", 1, (17, 42, 696)), ("skirt", 1, (0, 10, 225))]
