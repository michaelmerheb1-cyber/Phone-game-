"""The old candle miner who wakes the dead, sheet 09, fourth pass: a mustard coat, a big sad face, a white beard. Front center 262, side center 800, feet row 900."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 2.6 / 860; FAR = 1150; TEX = 1024; F = -math.pi / 2
CO = [(104, -180, 182, -152, 154), (180, -164, 166, -142, 146), (260, -148, 148, -128, 134), (318, -134, 134, -118, 118), (400, -134, 134, -110, 126), (470, -122, 122, -94, 124), (530, -96, 96, -70, 106), (572, -58, 58, -40, 78)]
NF = 9
def V_(a): return (np.sqrt(np.sin(np.asarray(a) * NF / 2 - F * NF / 2) ** 2 + .09) - .3) / .744
fold = lambda a, z: (.085 * V_(a) - .05) * smooth(300, 130, z) - .045 * np.exp(-((z - 317) / 26) ** 2)
coat = drape(CO, lambda a: 7 * np.sin(np.asarray(a) * 3 + 1) + 4 * np.cos(np.asarray(a) * NF - F * NF), 21, 5, 10, lambda v: F + .02 + .10 * smooth(.45, 1, v), lambda v: F + math.tau - .02 - .10 * smooth(.45, 1, v), fold, hi_n=(480, 260)); form = bodyform(CO, seg=16, n=2.0); under = bodyform([(92, -128, 128, -92, 100), (300, -120, 120, -100, 100)], seg=10, lo_rows=2, n=2.0)
CP = [(372, -166, 166, -112, 152), (430, -154, 154, -110, 148), (500, -128, 128, -92, 134), (550, -94, 94, -64, 112), (578, -66, 66, -42, 88)]
cfold = lambda a, z: (.07 * np.sin(np.asarray(a) * 7 + 1) + .03 * np.sin(np.asarray(a) * 13)) * smooth(540, 400, z)
cape = drape(CP, lambda a: 9 * np.sin(np.asarray(a) * 7 + 1) + 16 * smooth(.2, 1, -np.sin(a)) - 14, 20, 4, 13, lambda v: F + .50 + .10 * v, lambda v: F + math.tau - .50 - .10 * v, cfold, hi_n=(480, 200))
# the hood lying round his neck, two fat folds, and the lapels it runs into
def ringh(k, z, r, a0=.62, lo=8, dy=0):
    A = np.linspace(F + a0, F + math.tau - a0, 15); P = np.array([[84 * k * math.cos(a), 22 + dy + 76 * k * math.sin(a), z + 30 * float(smooth(-.8, 1, math.sin(a))) + 4 * math.sin(a * 5)] for a in A]); return limb(P, [(r * .5, r * .5)] + [(r, r * .8)] * 13 + [(r * .5, r * .5)], lo=lo, seg=6)
neck = turned([(84, 520), (78, 556), (0, 566)], [0, 14, 0], (0, 6, 0), seg=9, squash=(1, .92), arc=0)
hood = group([ringh(1.0, 548, 30, lo=7), ringh(1.24, 516, 27, .74, 7, 6)])
def lap(sg):
    C_ = np.array([[(30, -104, 508), (52, -136, 388)], [(104, -84, 516), (126, -116, 424)]], float) * [sg, 1, 1]
    def f(u, v): u, v = u[..., None], v[..., None]; return (C_[0, 0] * (1 - u) + C_[1, 0] * u) * (1 - v) + (C_[0, 1] * (1 - u) + C_[1, 1] * u) * v + np.concatenate([0 * u, -16 * np.sin(math.pi * u), 0 * u], -1)
    return shell(f, 4, 4, 12, (60, 70))
lapels = group([lap(1), lap(-1)])
def wave(p): return p
def head():
    """Old and sorry: long drooping nose, tired lids, bags under the eyes, cheeks sliding down."""
    c = Clay(12).ball((0, -110, 534), (58, 58, 58)).ball((0, -126, 500), (50, 44, 36)); c.cap((0, -166, 552), (0, -190, 526), 10, 15, k=9); c.ball((0, -199, 516), (19, 18, 17), k=8)
    for s in (1, -1):
        c.ball((s * 15, -188, 512), (10, 11, 9), k=5); c.ball((s * 63, -98, 526), (12, 18, 26), k=6); c.ball((s * 65, -106, 526), (6, 8, 14), k=4, cut=True)
        c.ball((s * 27, -174, 534), (17, 11, 11), k=6, cut=True); c.cap((s * 34, -160, 512), (s * 40, -152, 496), 17, 13, k=8)
        c.line([(s * 10, -172, 545), (s * 28, -172, 543), (s * 46, -154, 528)], [5, 7, 5], k=4); c.line([(s * 13, -171, 524), (s * 28, -172, 518), (s * 43, -156, 520)], [4.5, 6, 4], k=4); c.line([(s * 18, -178, 514), (s * 34, -172, 500), (s * 40, -160, 484)], [3, 4.5, 3], k=3, cut=True)
    return clay(c, 370, 1.7, 1)
eyes = group([turned([(23, -4), (18, 9), (0, 15)], [0, 6, 0], (s * 29, -165, 536), (s * .22, -1, .12), seg=10, arc=0) for s in (1, -1)])
def locks(L, k=4.0, n=3):
    c = Clay(k)
    for (x0, y0, z0), (x1, y1, z1), r, w in L:
        P = [np.array([x0, y0, z0]) * (1 - u) + np.array([x1, y1, z1]) * u + np.array([w * math.sin(u * 5.2), -7 * math.sin(u * math.pi), 0]) for u in np.linspace(0, 1, n + 2)]; c.line(P, [r * (1 - .86 * u ** 1.6) for u in np.linspace(0, 1, n + 2)])
    return c
def beard():
    L = []
    for i, x in enumerate(np.linspace(-1, 1, 8)): q = 1 - x * x; L.append(((x * 66, -122 - 46 * q ** .6, 506 + 10 * abs(x)), (x * 56 + 4 * (-1) ** i, -146 - 40 * q ** .6, 436 - 74 * q ** .7), 22, 5 * (-1) ** i))
    for i, x in enumerate(np.linspace(-.66, .66, 4)): q = 1 - x * x; L.append(((x * 52, -148 - 38 * q, 490), (x * 34, -172 - 26 * q, 414 - 44 * q + (i % 2) * 16), 18, -5 * (-1) ** i))
    for s in (1, -1): L += [((s * 60, -106, 556), (s * 74, -118, 462), 17, 3 * s)]
    c = locks(L, 5, 3); c.ball((0, -142, 470), (58, 40, 50), k=10)
    for s in (1, -1): c.line([(s * 6, -198, 502), (s * 30, -198, 496), (s * 54, -180, 472), (s * 68, -164, 438)], [12, 17, 13, 3], k=4)
    return clay(c, 410, 2.0, 0)
def brow_(): return clay(locks([((s * 5, -182, 558), (s * 42, -173, 556), 10, 2) for s in (1, -1)] + [((s * 22, -178, 563), (s * 70, -150, 540), 11, 2) for s in (1, -1)], 4), 110, 1.6, 0)
brow = brow_()
UP = unit(np.array([0, .10, 1.])); HZ = 570; hat = turned([(62, -6), (68, 2), (67, 30), (56, 58), (30, 78), (0, 83)], [0, 4, 22, 24, 24, 0], (0, -100, HZ), UP, seg=10, arc=1, squash=(1, 1.02)); hatband = group([ring(65, 15, 5, (0, -99, HZ + 14), UP, 15), limb([(0, -34, HZ + 16), (0, -48, HZ + 58), (0, -96, HZ + 84), (0, -128, HZ + 78)], [(9, 4)] * 4, lo=5, seg=5, up=(1, 0, 0))])
brim = shell(lambda u, v: np.stack([(62 + 30 * v) * np.sin((u - .5) * 2.9), -100 - (62 + 38 * v) * np.cos((u - .5) * 2.9), HZ - 2 - 4 * v - 11 * np.abs(np.sin((u - .5) * 2.9)) ** 2 * v], -1), 10, 2, 8, (200, 40))
LD = unit(np.array([0, -.92, .42])); LC = np.array([0, -166, 618.]); lampd = turned([(0, -10), (30, -10), (36, 0), (35, 12), (28, 14), (26, 7), (0, 10)], [0, 5, 4, 3, 2, 2, 0], LC, LD, seg=12, arc=0); ear = group([turned([(14, -2), (13, 6), (0, 9)], [0, 3, 0], (s * 69, -104, 584), (s, 0, 0), seg=7, arc=0) for s in (1, -1)])
def sleeve_l(): return clay(Clay(18).line([(104, 6, 496), (152, 0, 420), (186, -14, 326)], [56, 54, 50]), 180, 2.8, 1)
def hand_l():
    c = Clay(7).cap((190, -20, 310), (194, -26, 256), 26, 28)
    for i in range(4): c.line([(200, -52 + i * 17, 236), (206, -56 + i * 17, 210), (194, -54 + i * 16, 190 + (i == 3) * 10)], [11, 11, 9], k=4)
    c.line([(176, -48, 250), (164, -60, 226), (166, -60, 208)], [11, 10, 8], k=5); return clay(c, 150, 2, 1)
def cuff(at, d, r, h, seg=9): return turned([(r - 6, -h / 2), (r + 7, -h / 2), (r + 12, 0), (r + 8, h / 2), (r - 6, h / 2)], [0, 5, 14, 5, 0], at, d, (0, 1, 0), seg=seg, arc=0)
cuff_l = cuff((188, -17, 308), (.12, -.1, -1), 49, 52)
SX, SY = -155, -218
def sleeve_r(): return clay(Clay(18).line([(-104, 0, 500), (-160, -56, 420), (-172, -130, 400)], [54, 50, 46]).cap((-172, -140, 392), (-170, -120, 340), 34, 30, k=20), 190, 2.8, 1)
cuff_r = cuff((-171, -152, 404), (.05, -.9, .2), 50, 46)
def hand_r():
    c = Clay(7).cap((-170, -160, 408), (-164, -196, 428), 25, 26)
    for i in range(4): c.line([(SX - 24, SY + 12, 452 - i * 17), (SX - 8, SY - 20, 452 - i * 17), (SX + 20, SY - 12, 450 - i * 17)], [11, 11.5, 10], k=4)
    c.line([(SX + 6, SY + 26, 446), (SX + 22, SY + 12, 462)], [12, 10], k=5); return clay(c, 150, 2, 1)
st_ = lambda pr, r, seg=7: turned(pr, r, (SX, SY, 0), seg=seg, arc=0)
staff = group([st_([(0, 0), (38, 0), (38, 16), (24, 26), (26, 42), (18, 56), (20, 70), (20, 80), (12.5, 83), (12.5, 660), (21, 664), (21, 682), (15, 688), (23, 712), (21, 734), (15, 744), (22, 750), (22, 764), (16, 768), (42, 790), (48, 804), (40, 807), (0, 800)], [0, 3, 3, 4, 5, 3, 3, 2, 1, 1, 3, 3, 2, 8, 6, 3, 3, 3, 3, 8, 3, 1, 0], 7), limb([(SX + 20, SY, 752), (SX + 54, SY, 768), (SX + 64, SY, 798), (SX + 54, SY, 814), (SX + 44, SY, 806)], [9, 9, 8, 6, 4], lo=5, seg=4)])
GF = (SX, SY, 800); FH = 196; green = group([flame(GF, FH, 58, seg=8), flame((SX + 20, SY - 6, 800), FH * .52, 22, seg=6, lean=-.3)])
belt = hoop(form, 299, 335, 16, 16); bk = sweep([(-20, -140, 290), (24, -140, 290), (24, -140, 342), (-20, -140, 342)], [(-6, -5), (6, -5), (6, 5), (-6, 5)], 3, (0, -1, 0), closed=True, smooth_=False, arc=0)
tog = group([block((62, 12, 20), 4, (14, -126, 386)), rivet((-10, -132, 386), (0, -1, 0), 8, 6, seg=6), rivet((38, -132, 386), (0, -1, 0), 8, 6, seg=6), rivet((30, -121, 351), (0, -1, 0), 11, 8, seg=7)])
Pq, Pn = on(form, 278, -.98, 22); T = np.cross(Pn, [0, 0, 1]); T /= np.linalg.norm(T); PR = np.stack([T, -Pn, np.cross(T, -Pn)], 1); pouch = group([block((82, 40, 92), 12, Pq, PR), block((90, 46, 52), 14, Pq + np.array([0, 0, 24]) + Pn * 3, PR)]); pbtn = rivet(Pq + Pn * 26 + np.array([0, 0, 2]), Pn, 8, 6, seg=6)
Lq = np.array([-32, -152, 232.]); lantern = group([turned([(0, 40), (12, 40), (28, 30), (29, 22), (26, 18), (27, -30), (29, -38), (18, -42), (0, -42)], [0, 5, 3, 3, 2, 2, 3, 3, 0], Lq, seg=8, arc=0), torus(15, 4, Lq + [0, 2, 56], (0, 1, 0), 7, (0, 0, 1))])
def loop_(w, d, a0, o, dz=0): return [on(form, 312 + dz - d * math.sin(q) ** .8, a0 - w * math.cos(q), o + 8 * math.sin(q))[0] for q in np.linspace(.0, math.pi, 9)]
coil = group([rope(loop_(.36, 86, 1.06, 22), 10, 9, lo=8, seg=4, up=(.5, -.6, .2)), rope(loop_(.29, 66, 1.05, 30), 10, 7, lo=7, seg=4, up=(.5, -.6, .2)), rope(loop_(.21, 48, 1.08, 26), 10, 5, lo=6, seg=4, up=(.5, -.6, .2)), rope([on(form, z, 1.06 + .05 * k, 26 + 12 * math.sin(k * 1.5))[0] for k, z in enumerate((286, 300, 330, 344))], 10, 3, lo=4, seg=5, up=(1, 0, 0))])
CK = 1.85; cups, sticks, wicks, HC = [], [], [], ([], [], []); FL, HFL = [], []
def candle(o, d, L, fl, k=CK, seg=8):
    """A fat lit candle in a brass cup."""
    o = np.array(o, float); d = unit(np.array(d, float)); P = lambda q: [(a * k, b * k) for a, b in q]
    L[0].append(turned(P([(17, -4), (25, 5), (24, 17), (15, 17)]), [0, 6, 3, 0], o, d, seg=seg, arc=0)); L[1].append(turned(P([(17.5, 13), (18.5, 40), (15.5, 47), (0, 44)]), [0, 5, 4, 0], o, d, seg=seg, arc=0)); fl.append((*(o + d * 45 * k), 40 * k))
candle((112, -26, 532), (.10, -.05, 1), (cups, sticks), FL); candle((-108, -4, 536), (-.10, 0, 1), (cups, sticks), FL, 1.6); candle((22, 124, 526), (0, .12, 1), (cups, sticks), FL)
p_, n_ = on(form, 178, -.72, 14); candle(p_ + unit(n_ * [1, 1, 0]) * 14, unit(np.array([0, 0, 1.]) + n_ * .1), (cups, sticks), FL, 1.5)
candle((26, -78, 636), (.16, .12, 1), HC, HFL, 1.7)
cflames, hflames = [group([flame(f[:3], f[3], f[3] * .27, seg=6) for f in q]) for q in (FL, HFL)]
def boot():
    c = Clay(16).cap((92, 14, 110), (92, 10, 56), 44, 48).cap((94, -20, 50), (97, -78, 42), 48, 48).ball((98, -92, 40), (56, 46, 38), k=14); c.box((94, -38, -40), (130, 170, 54), 0, k=0, cut=True); return clay(c, 130, 2.6, 1)
def sole(): return bodyform([(0, 40, 152, -142, 62, 2.5), (5, 36, 156, -146, 66, 2.5), (18, 36, 156, -146, 66, 2.5), (23, 42, 150, -140, 58, 2.5)], seg=9, lo_rows=2, hseg=260)
trs = turned([(50, 62), (58, 70), (56, 84), (60, 96), (58, 120), (44, 124)], [0, 5, 5, 5, 5, 0], (92, 8, 0), seg=7, arc=0); Bt = boot()
parts = [Part("coat", coat, "coat", lambda V: [("body", smooth(150, 330, V[:, 2])), ("hem_l", (1 - smooth(150, 330, V[:, 2])) * smooth(-70, 70, V[:, 0])), ("hem_r", (1 - smooth(150, 330, V[:, 2])) * smooth(70, -70, V[:, 0]))], 1, sheet=70), Part("under", under, "coat", "body", .5), Part("cape", cape, "coat", "body", 1, sheet=70), Part("hood", hood, "coat", "body", .9), Part("head", head(), "skin", "head", 1.6), Part("beard", beard(), "hair", "head", 1.35), Part("brow", brow, "hair", "head", 1.1), Part("eyes", eyes, "eye", "head", 1.5), Part("neck", neck, "coat", "body", .5), Part("lapels", lapels, "coat", "body", .9), Part("hat", hat, "strap", "head", 1), Part("hatband", hatband, "strap", "head", .9), Part("brim", brim, "strap", "head", .9), Part("lampd", lampd, "brass", "head", 1.1), Part("ear", ear, "brass", "head", .8),
         Part("sleeve_l", sleeve_l(), "coat", bend_weights((.36, -.1, -.93), (150, 0, 416), 22, "arm_l", "fore_l"), .9), Part("hand_l", hand_l(), "skin", "fore_l", 1.1), Part("cuff_l", cuff_l, "cuff", "fore_l", .9), Part("sleeve_r", sleeve_r(), "coat", bend_weights((-.4, -.85, -.3), (-160, -56, 420), 22, "arm_r", "fore_r"), .9), Part("hand_r", hand_r(), "skin", "fore_r", 1.1), Part("cuff_r", cuff_r, "cuff", "fore_r", .9), Part("staff", staff, "brass", "staff", .95), Part("green", green, "flame", "flame", 1, noao=True),
         Part("belt", belt, "strap", "body", .8), Part("bk", bk, "brass", "body", .9), Part("tog", tog, "brass", "body", .9), Part("pouch", pouch, "strap", "body", .9), Part("pbtn", pbtn, "brass", "body", .8), Part("lantern", lantern, "brass", "lantern", .9), Part("coil", coil, "rope", "body", .8), Part("cups", group(cups), "brass", "body", .85), Part("sticks", group(sticks), "wax", "body", .85), Part("cflames", cflames, "flame", "body", .9, noao=True), Part("hcup", group(HC[0]), "brass", "head", .85), Part("hstick", group(HC[1]), "wax", "head", .85), Part("hflames", hflames, "flame", "head", .9, noao=True), Part("trs_l", trs, "coat", "leg_l", .7), Part("trs_r", mirrored(trs), "coat", "leg_r", .7), Part("boot_l", Bt, "boot", "leg_l", .9), Part("boot_r", mirrored(Bt), "boot", "leg_r", .9), Part("sole_l", sole(), "boot", "leg_l", .7), Part("sole_r", mirrored(sole()), "boot", "leg_r", .7)]
def cands(V):
    k = smooth(150, 330, V[:, 2]); return [("body", k), ("hem_l", (1 - k) * (V[:, 0] > 0)), ("hem_r", (1 - k) * (V[:, 0] <= 0))]
for p in parts:
    if p.bone == "cape": p.bone = cands
OL = [(128, 60, 6), (232, 142, 10), (255, 200, 34), (255, 240, 130)]
def olive(t):
    c, *r = heavy(t, OL, (255, 236, 150), (60, 24, 6), fuzz=.05); return (c, *r); m = smooth(.50, .66, noise(t.p, 9, t.seed + 71, 3)) * np.maximum(smooth(190, 112, t.p[:, 2]), smooth(.35, .8, t.n[:, 2]) * .75) * smooth(.42, .60, noise(t.p, 60, t.seed + 72, 2) + .35 * smooth(170, 110, t.p[:, 2])); return (mix(c, np.array([112., 128, 34]) * (.55 + .6 * sun(t.n))[:, None], m * .75), *r)
def rimmed(fn, hz):      # a worn pale lip along the hem, a dark seam above it
    def f(t):
        c, *r = fn(t); a = np.arctan2(t.p[:, 1] - 10, t.p[:, 0]); d = t.p[:, 2] - hz(a) + 3 * (noise(t.p, 14, 7, 1) - .5); L = (.45 + .75 * sun(t.n))[:, None]; c = mix(c, c * .45, smooth(5, 2, np.abs(d - 15)) * .7); c = mix(c, np.array([255., 240, 196]) * L, smooth(12, 8, d) * .85); return (c, *r)
    return f
def coatp(t):
    c, *r = olive(t)
    for z, a, R0 in ((175, -.80, 36), (165, 1.75, 38)):
        q, n = on(form, z, a); d = t.p - q; u = np.cross(n, [0, 0, 1.]); x, y = d @ u, d @ np.cross(u, n); e = np.hypot(x, y) / (R0 * (1 + .12 * np.cos(4 * np.arctan2(y, x)))); near = np.abs(d @ n) < 22; k = smooth(1.03, .97, e) * near; c = mix(c, np.array([196., 84, 30]) * (.5 + .7 * sun(t.n))[:, None], k); s = near * smooth(.035, .012, np.abs((np.arctan2(y, x) * 14 / math.tau) % 1 - .5) / 4) * (np.abs(e - 1) < .16); c = mix(c, np.array([190., 138, 72]), s * .85); c = mix(c, c * .5, near * smooth(.05, .0, np.abs(e - 1.02)) * .7 * (1 - s))
    return (c, *r)
SK = [(110, 44, 24), (188, 98, 60), (236, 150, 100), (255, 202, 148)]
def ln(p, a, b, w):      # a wrinkle from a to b on both sides of the face
    a, b = np.array(a, float), np.array(b, float); q = p * [1, 1, 1]; q = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); v = b - a; u = np.clip((q - a) @ v / (v @ v), 0, 1); m = a + u[:, None] * v; return smooth(w, w * .25, np.linalg.norm((q - m) * [1, .35, 1], axis=1)) * (1 - .6 * np.abs(2 * u - 1) ** 2)
def handp(t): c, *r = wax(t, SK, (200, 84, 56), (96, 40, 26), gloss=.35, soft=.3); return (c, *r)
def skinp(t):
    c, *r = handp(t); p = t.p; dark = np.array([92., 40, 26])
    for a, b, w in (((12, -178, 513), (38, -160, 478), 4.5), ((12, -172, 517), (42, -156, 513), 3.2), ((14, -170, 526), (42, -156, 522), 3), ((46, -152, 536), (58, -130, 528), 2.6), ((46, -152, 531), (58, -130, 518), 2.6), ((6, -178, 552), (5, -186, 540), 2.6), ((44, -146, 510), (50, -136, 486), 3)): c = mix(c, dark, ln(p, a, b, w) * .72)
    c = mix(c, np.array([224., 104, 76]), smooth(26, 8, np.linalg.norm(p - [0, -204, 514], axis=1)) * .50); ck = np.linalg.norm((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - [38, -160, 505]), axis=1); c = mix(c, np.array([220., 112, 84]), smooth(22, 6, ck) * .35)
    return (mix(c, np.array([150., 78, 62]), smooth(15, 6, np.linalg.norm((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - [28, -172, 522]) * [.55, .5, 1.2], axis=1)) * .45), *r)
def eyep(t):
    p = t.p; x = np.abs(p[:, 0]) - 27; z = p[:, 2] - 533; c = np.tile(np.array([255., 250, 236]), (len(p), 1)); d = np.hypot(x, z); c = mix(c, np.array([64., 120, 176]), smooth(12.5, 11, d)); c = mix(c, np.array([14., 9, 12]), smooth(8, 6.8, d)); c = mix(c, np.array([255., 255, 250]), smooth(3.6, 2.4, np.hypot(x + 3, z - 4))); lid = smooth(-1, 1, z - 9 + .42 * x); c = mix(c, np.array([206., 118, 78]), lid); return c, None, 0 * x, .34 * smooth(12, 14, d) * (1 - lid), 0 * x
def hair(t):
    ao = t.ao.copy(); c, *r = heavy(t, [(136, 126, 116), (212, 204, 190), (246, 240, 226), (255, 254, 244)], (255, 255, 250), (104, 98, 96)); s = noise(t.p * [1, 1, .10], 5, t.seed + 3, 2); s2 = noise(t.p * [1, 1, .07], 10, t.seed + 4, 1); f = np.clip(rel(t.broad, 95), -1, 1); c = c * (.86 + .14 * smooth(.30, .55, s) + .14 * f)[:, None]; return (mix(c, np.array([138., 132, 128]), np.maximum(smooth(.40, .10, ao) * .6, smooth(.25, .9, -f) * .5)), *r)
BS = lambda t: iron(t, [(56, 26, 8), (122, 68, 22), (182, 112, 40), (240, 170, 80)], (255, 210, 116), (28, 12, 4), rust=.12, plate=80, gloss=.9); STP = lambda t: heavy(t, [(38, 20, 10), (78, 44, 24), (114, 68, 40), (154, 98, 62)], (196, 128, 74), (18, 9, 5))
def staffp(t): c, *r = BS(t); k = smooth(740, 790, t.p[:, 2]) * smooth(.0, .6, t.n[:, 2]); return (mix(c, np.array([130., 220, 60]), k * .55), *r)
def lampp(t): c, *r = BS(t); d = np.linalg.norm(np.cross(t.p - LC, LD), axis=1); k = smooth(27, 24, d) * (((t.p - LC) @ LD) > 0); g = ramp(d / 27, (0, (236, 182, 92)), (.6, (190, 130, 56)), (1, (110, 66, 24))).astype(float) * (.7 + .5 * sun(t.n))[:, None]; return (mix(c, g, k), *r)
def lanp(t): c, *r = BS(t); a = np.arctan2(t.p[:, 1] - Lq[1], t.p[:, 0] - Lq[0]); z = t.p[:, 2] - Lq[2]; row = np.round((z + 6) / 15); u = ((a * 8 / math.tau + .5 * (row % 2)) % 1 - .5) * math.tau * 27 / 8; h = smooth(6, 4.6, np.hypot(u, z + 6 - row * 15)) * (np.abs(row) < 2) * (np.abs(z) < 26); return (mix(c, np.array([20., 9, 3]), h * .9), *r)
PAINT = {"coat": rimmed(coatp, lambda a: 104 - 7 * np.sin(a * 3 + 1) - 4 * np.cos(a * NF - F * NF)), "cape": rimmed(olive, lambda a: 372 - (9 * np.sin(a * 7 + 1) + 16 * smooth(.2, 1, -np.sin(a)) - 14)), **{k: olive for k in ("hood", "sleeve_l", "sleeve_r")}, "under": lambda t: heavy(t, [(14, 9, 6), (30, 20, 13), (48, 34, 22), (70, 50, 34)]), "trs_l": STP, "trs_r": STP, "head": skinp, "hand_l": handp, "hand_r": handp, "eyes": eyep, "lapels": olive, "neck": lambda t: heavy(t, [(14, 9, 6), (30, 20, 13), (48, 34, 22), (70, 50, 34)]), "beard": hair, "brow": hair, "hat": STP, "hatband": lambda t: heavy(t, [(50, 26, 12), (100, 56, 28), (142, 86, 46), (186, 124, 72)]), "brim": STP, "lampd": lampp, "ear": BS, "cuff_l": lambda t: heavy(t, [(74, 54, 20), (136, 106, 46), (186, 152, 76), (228, 198, 116)]), "staff": staffp, "bk": BS, "pbtn": BS, "lantern": lanp, "cups": BS, "tog": BS, "belt": STP, "pouch": lambda t: heavy(t, [(50, 22, 12), (98, 50, 28), (136, 76, 46), (176, 108, 70)], (210, 130, 80)),
         "green": flame_paint(GF, FH, ((226, 255, 176), (120, 255, 70), (40, 226, 50), (10, 150, 40))), "coil": lambda t: heavy(t, [(74, 48, 20), (132, 92, 44), (180, 134, 74), (222, 178, 112)], (240, 200, 140), (36, 20, 8)), "sticks": lambda t: wax(t, [(120, 78, 40), (192, 150, 94), (232, 200, 144), (252, 232, 188)], (206, 140, 64), (96, 60, 30)), "boot_l": STP, "boot_r": STP}; PAINT["cuff_r"] = PAINT["cuff_l"]
PAINT["cflames"], PAINT["hflames"] = many_flames(FL), many_flames(HFL); PAINT["hcup"], PAINT["hstick"] = PAINT["cups"], PAINT["sticks"]
SOL = lambda t: heavy(t, [(26, 12, 6), (56, 30, 15), (84, 48, 26), (124, 78, 46)], (176, 112, 66), (14, 7, 4)); PAINT["sole_l"] = PAINT["sole_r"] = SOL
BTP = lambda t: heavy(t, [(40, 20, 10), (86, 47, 25), (126, 74, 42), (174, 110, 68)], (214, 140, 84), (18, 9, 5)); PAINT["boot_l"] = PAINT["boot_r"] = BTP
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 290)), ("head", 1, (0, -60, 540)), ("arm_l", 1, (104, 4, 495)), ("fore_l", 3, (150, 0, 416)), ("arm_r", 1, (-104, -2, 495)), ("fore_r", 5, (-160, -56, 420)), ("leg_l", 0, (92, 12, 130)), ("leg_r", 0, (-92, 12, 130)), ("staff", 0, (SX, SY, 430)), ("flame", 9, GF), ("hem_l", 1, (50, 0, 320)), ("hem_r", 1, (-50, 0, 320)), ("lantern", 1, (-32, -146, 300))]
# what burns lights him: green from the staff on his right side, warm from each candle on the cloth around it
WARM = [(f, 118 * f[3] / 74) for f in FL + HFL]
def lit(fn, kg=1.0, kw=1.0):
    def f(t):
        c, *r = fn(t); d = np.asarray(GF, float) + [0, 0, 60] - t.p; L = np.linalg.norm(d, axis=1); k = np.clip(((t.n * d).sum(1) / L + .25) / 1.25, 0, 1) ** 1.1 * smooth(620, 170, L) * (.35 + .65 * t.ao) * kg; lum = (c.mean(1) / 255)[:, None]; k = np.clip(k * 1.35, 0, 1); c = mix(c, c * [.42, 1.02, .30] + np.array([16., 74, 0]), k * .85)
        for (x, y, z, h), R in WARM: d = np.array([x, y, z + h * .4]) - t.p; L = np.linalg.norm(d, axis=1) + 1e-6; w = np.clip(((t.n * d).sum(1) / L + .35) / 1.35, 0, 1) * smooth(R * 1.25, R * .25, L) * kw; c = c + w[:, None] * np.array([150., 82, 16])
        return (np.clip(c, 0, 255), *r)
    return f
KG = .42
for k_ in ("coat", "cape", "hood", "lapels", "sleeve_r", "sleeve_l", "cuff_r", "hand_r", "head", "beard", "brow", "hat", "hatband", "brim"): PAINT[k_] = lit(PAINT[k_], {"beard": .8, "brow": .6, "head": .45, "hat": .35, "hatband": .35, "brim": .35}.get(k_, .85) * KG, .55)
_lp = PAINT["lampd"]
def lamp_on(t): c, a, b, g, e = _lp(t); d = np.linalg.norm(np.cross(t.p - LC, LD), axis=1); k = smooth(27, 23, d) * (((t.p - LC) @ LD) > 0); return mix(c, ramp(d / 27, (0, (255, 246, 190)), (.55, (255, 208, 96)), (1, (236, 140, 34))).astype(float), k), a, b, np.maximum(g, .9 * k), e
PAINT["lampd"] = lamp_on
SM = PAINT["sticks"]; PAINT["sticks"] = PAINT["hstick"] = lambda t: (lambda c, *r: (mix(c, np.array([255., 214, 128]), smooth(.5, 1, t.n[:, 2]) * .6 + .15), *r))(*SM(t))

# the helmet sits far back on a head half as big again: his face is what you see from above
from l4kit import Xf, chain, rx
HATS = ("hat", "hatband", "brim", "lampd", "ear", "hcup", "hstick", "hflames"); X1 = Xf(1.0, (0, -60, 578), (0, 6, 8), rx(-20)); X2 = Xf(1.46, (0, -70, 505), (0, -8, 14))
BR_ = Xf((1, .78, 1), (0, -60, 568))
for p in parts:
    if p.name == "brim": p.hi, p.lo = BR_.geo((p.hi, p.lo)); PAINT["brim"] = BR_.paint(PAINT["brim"])
    if p.name in HATS: p.hi, p.lo = X1.geo((p.hi, p.lo)); PAINT[p.name] = X1.paint(PAINT[p.name])
    if p.name in HATS + ("head", "eyes", "beard", "brow"): p.hi, p.lo = X2.geo((p.hi, p.lo)); PAINT[p.name] = X2.paint(PAINT[p.name])

from l4kit import without
def farfix(m): return without(m, parts, ("tog", "bk", "pbtn", "pouch", "coil", "lantern", "ear", "cups", "hcup", "hatband", "trs_l", "trs_r", "sole_l", "sole_r", "under", "neck", "belt", "cuff_l", "lapels"))
