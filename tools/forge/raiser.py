"""The old candle miner who wakes the dead, sheet 09."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 2.6 / 860; FAR = 900; TEX = 1024; F = -math.pi / 2
CO = [(104, -178, 180, -152, 152), (180, -164, 166, -142, 146), (260, -150, 150, -130, 136), (318, -138, 138, -122, 118), (400, -132, 132, -108, 124), (470, -120, 120, -92, 122), (530, -96, 96, -70, 106), (572, -58, 58, -40, 78)]
fold = lambda a, z: .035 * np.sin(a * 7 + .8) * smooth(330, 120, z)
coat = drape(CO, lambda a: 8 * np.sin(a * 3 + 1), 22, 7, 9, lambda v: F + .02 + .05 * smooth(.5, 1, v), lambda v: F + math.tau - .02 - .05 * smooth(.5, 1, v), fold); form = bodyform(CO, seg=16, n=2.0); under = bodyform([(92, -128, 128, -92, 100), (300, -120, 120, -100, 100)], seg=10, lo_rows=2, n=2.0)
CP = [(384, -158, 158, -112, 146), (440, -146, 146, -108, 142), (500, -122, 122, -92, 128), (548, -92, 92, -66, 110), (574, -66, 66, -44, 88)]
cape = drape(CP, lambda a: 10 * np.sin(a * 3 + .5) + 22 * smooth(.2, 1, -np.sin(a)) - 12, 22, 5, 10, lambda v: F + .42 + .12 * v, lambda v: F + math.tau - .42 - .12 * v, lambda a, z: .03 * np.sin(a * 6))
AN = np.linspace(F + .55, F + math.tau - .55, 15); hoodp = np.array([[82 * math.cos(a), 22 + 74 * math.sin(a) - 14 * math.cos(a * 0), 548 + 24 * smooth(-.6, 1, math.sin(a))] for a in AN]); hood = limb(hoodp, [(24, 20)] + [(32, 26)] * 13 + [(24, 20)], lo=11, seg=8)
def head():
    c = Clay(14).ball((0, -112, 524), (54, 58, 58)).ball((0, -126, 494), (48, 44, 36)); c.ball((0, -190, 512), (16, 17, 16), k=9); c.cap((0, -168, 540), (0, -186, 520), 9, 12, k=9)
    for s in (1, -1): c.ball((s * 62, -96, 522), (13, 17, 24), k=6); c.ball((s * 28, -160, 510), (19, 16, 15), k=10); c.ball((s * 23, -168, 530), (12, 8, 6), k=5, cut=True); c.cap((s * 14, -170, 527), (s * 34, -160, 525), 5, 4, k=4)
    return clay(c, 420, 2.2, 1)
def beard():
    c = Clay(9)
    for x, y, z, l, r in ((0, -170, 484, 88, 23), (20, -166, 484, 80, 22), (-20, -166, 484, 80, 22), (40, -154, 488, 70, 21), (-40, -154, 488, 70, 21), (55, -136, 498, 58, 17), (-55, -136, 498, 58, 17), (62, -118, 514, 48, 12), (-62, -118, 514, 48, 12)): c.line([(x, y, z), (x * .92, y - 4, z - l * .55), (x * .74, y + 4, z - l)], [r, r * .82, 4], k=8)
    for s in (1, -1): c.line([(s * 4, -186, 494), (s * 26, -182, 488), (s * 50, -164, 474)], [10, 12, 5], k=6)
    c.ball((0, -140, 486), (46, 34, 24)); return clay(c, 420, 2.2, 1)
brow = group([limb([(s * 8, -176, 545), (s * 28, -174, 552), (s * 54, -152, 540)], [7, 10, 5], lo=4, seg=6) for s in (1, -1)])
UP = unit(np.array([0, -.16, 1.])); hat = turned([(66, 0), (69, 8), (66, 30), (52, 54), (26, 68), (0, 72)], [0, 4, 20, 20, 20, 0], (0, -100, 560), UP, seg=14, arc=1); hatband = ring(66, 16, 5, (0, -101, 572), UP, 14)
brim = shell(lambda u, v: np.stack([(64 + 34 * v) * np.sin((u - .5) * 2.5) * 1.0, -100 - (62 + 40 * v) * np.cos((u - .5) * 2.5), 566 - 10 * v - 8 * np.abs(np.sin((u - .5) * 2.5)) * v + 8], -1), 9, 2, 7, (200, 40))
LD = unit(np.array([0, -.92, .42])); LC = np.array([0, -158, 606.]); lampd = turned([(0, -10), (30, -10), (36, 0), (35, 12), (28, 14), (26, 7), (0, 10)], [0, 5, 4, 3, 2, 2, 0], LC, LD, seg=12, arc=0); ear = group([turned([(14, -2), (13, 6), (0, 9)], [0, 3, 0], (s * 68, -104, 574), (s, 0, 0), seg=7, arc=0) for s in (1, -1)])
def sleeve_l(): return clay(Clay(18).line([(104, 6, 500), (150, 0, 420), (184, -14, 326)], [54, 50, 46]), 170, 2.8, 1)
def hand_l():
    c = Clay(7).cap((190, -20, 310), (194, -26, 256), 26, 28)
    for i in range(4): c.line([(200, -52 + i * 17, 236), (206, -56 + i * 17, 210), (194, -54 + i * 16, 190 + (i == 3) * 10)], [11, 11, 9], k=4)
    c.line([(176, -48, 250), (164, -60, 226), (166, -60, 208)], [11, 10, 8], k=5); return clay(c, 300, 2, 1)
cuff_l = ring(48, 44, 8, (187, -17, 312), (.1, -.1, -1), 12)
SX, SY = -155, -218
def sleeve_r(): return clay(Clay(18).line([(-104, 0, 500), (-160, -56, 420), (-172, -130, 400)], [54, 50, 46]).cap((-172, -140, 392), (-170, -120, 340), 34, 30, k=20), 190, 2.8, 1)
cuff_r = ring(50, 40, 9, (-171, -152, 404), (.05, -.9, .2), 12)
def hand_r():
    c = Clay(7).cap((-170, -160, 408), (-164, -196, 428), 25, 26)
    for i in range(4): c.line([(SX - 24, SY + 12, 452 - i * 17), (SX - 8, SY - 20, 452 - i * 17), (SX + 20, SY - 12, 450 - i * 17)], [11, 11.5, 10], k=4)
    c.line([(SX + 6, SY + 26, 446), (SX + 22, SY + 12, 462)], [12, 10], k=5); return clay(c, 260, 2, 1)
st_ = lambda pr, r, seg=9: turned(pr, r, (SX, SY, 0), seg=seg, arc=0)
staff = group([st_([(0, 0), (27, 0), (27, 12), (16, 20), (18, 34), (12, 46), (14, 58), (14, 66), (7, 68), (7, 668), (13, 670), (13, 682), (9, 686), (14, 706), (13, 726), (9, 736), (13, 740), (14, 754), (9, 758), (12, 762), (30, 782), (33, 792), (28, 794), (0, 790)], [0, 3, 3, 4, 5, 3, 3, 2, 1, 1, 3, 3, 2, 8, 6, 3, 3, 3, 2, 3, 8, 3, 1, 0], 9), limb([(SX + 14, SY, 750), (SX + 38, SY, 762), (SX + 46, SY, 786), (SX + 38, SY, 798), (SX + 30, SY, 792)], [6, 6, 5, 4, 3], lo=6, seg=5)])
GF = (SX, SY, 794); green = flame(GF, 66, 17)
belt = hoop(form, 300, 334, 20, 20); bk = sweep([(-20, -140, 292), (22, -140, 292), (22, -140, 340), (-20, -140, 340)], [(-6, -5), (6, -5), (6, 5), (-6, 5)], 3, (0, -1, 0), closed=True, smooth_=False, arc=0)
Pq, Pn = on(form, 278, -.98, 22); T = np.cross(Pn, [0, 0, 1]); T /= np.linalg.norm(T); PR = np.stack([T, -Pn, np.cross(T, -Pn)], 1); pouch = group([block((82, 40, 92), 12, Pq, PR), block((90, 46, 52), 14, Pq + np.array([0, 0, 24]) + Pn * 3, PR)]); pbtn = rivet(Pq + Pn * 26 + np.array([0, 0, 2]), Pn, 8, 6, seg=6)
Lq = np.array([-32, -152, 232.]); lantern = group([turned([(0, 40), (12, 40), (28, 30), (29, 22), (26, 18), (27, -30), (29, -38), (18, -42), (0, -42)], [0, 5, 3, 3, 2, 2, 3, 3, 0], Lq, seg=10, arc=0), torus(15, 4, Lq + [0, 2, 56], (0, 1, 0), 7, (0, 0, 1))])
bqs = [on(form, z, a, 10 + 4 * k)[0] for k, (z, a) in enumerate([(306, 2.35), (270, 2.62), (222, 2.62), (190, 2.38), (212, 2.12), (262, 2.10), (306, 2.24)])]; coil = group([rope(bqs, 7.5, 7, lo=9, seg=5, up=(.5, -.6, .2)), rope([on(form, z, a, 24)[0] for z, a in [(304, 2.3), (262, 2.5), (232, 2.46), (214, 2.33), (232, 2.18), (268, 2.18), (304, 2.28)]], 7.5, 6, lo=9, seg=5, up=(.5, -.6, .2))])
CA = [(424, -2.45, 0), (425, -.62, 1), (365, -2.35, 0), (268, -2.75, 0), (160, -2.25, 0), (160, -.72, 1), (190, 2.98, 0), (432, .55, 1), (442, 1.22, 1), (430, 2.25, 1), (290, 1.42, 0), (170, .55, 0), (170, 1.18, 0), (166, 2.3, 0), (520, 1.52, 1), (524, .62, 1), (520, 2.6, 1), (420, 3.05, 1)]
capf = bodyform(CP, seg=16, n=2.0); cups, sticks, wicks = [], [], []
for z, a, c_ in CA:
    p, n = on(capf if c_ else form, z, a, 12); o = p + unit(n * [1, 1, 0]) * 6; d = unit(np.array([0, 0, 1.]) + n * .18); cups.append(turned([(17, -1), (22, 6), (21, 19), (0, 19)], [0, 3, 2, 0], o, d, seg=7, arc=0)); sticks.append(turned([(15, 16), (15, 48), (0, 47)], [0, 4, 0], o, d, seg=7, arc=0)); wicks.append(turned([(3, 44), (2.4, 60), (0, 60)], 0, o, d, seg=3, hseg=12))
def boot():
    c = Clay(14).cap((92, 14, 86), (92, 10, 40), 46, 48).cap((94, -20, 38), (96, -88, 34), 46, 42); c.box((94, -38, 11), (58, 92, 12), 7, k=3); c.box((94, 0, -40), (120, 150, 40), 0, k=0, cut=True); c.box((94, 4, 6), (80, 8, 7), 1, k=1, cut=True); return clay(c, 220, 2.6, 1)
trs = turned([(50, 62), (58, 70), (56, 84), (60, 96), (58, 120), (44, 124)], [0, 5, 5, 5, 5, 0], (92, 8, 0), seg=10, arc=0); Bt = boot()
parts = [Part("coat", coat, "coat", lambda V: [("body", smooth(150, 330, V[:, 2])), ("hem_l", (1 - smooth(150, 330, V[:, 2])) * smooth(-70, 70, V[:, 0])), ("hem_r", (1 - smooth(150, 330, V[:, 2])) * smooth(70, -70, V[:, 0]))], 1, sheet=70), Part("under", under, "coat", "body", .5), Part("cape", cape, "coat", "body", 1, sheet=70), Part("hood", hood, "coat", "body", .9), Part("head", head(), "skin", "head", 1.35), Part("beard", beard(), "hair", "head", 1.2), Part("brow", brow, "hair", "head", 1), Part("hat", hat, "strap", "head", 1), Part("hatband", hatband, "strap", "head", .9), Part("brim", brim, "strap", "head", .9), Part("lampd", lampd, "brass", "head", 1.1), Part("ear", ear, "brass", "head", .8),
         Part("sleeve_l", sleeve_l(), "coat", bend_weights((.36, -.1, -.93), (150, 0, 416), 22, "arm_l", "fore_l"), .9), Part("hand_l", hand_l(), "skin", "fore_l", 1.1), Part("cuff_l", cuff_l, "cuff", "fore_l", .9), Part("sleeve_r", sleeve_r(), "coat", bend_weights((-.4, -.85, -.3), (-160, -56, 420), 22, "arm_r", "fore_r"), .9), Part("hand_r", hand_r(), "skin", "fore_r", 1.1), Part("cuff_r", cuff_r, "cuff", "fore_r", .9), Part("staff", staff, "brass", "staff", .95), Part("green", green, "flame", "flame", 1, noao=True),
         Part("belt", belt, "strap", "body", .8), Part("bk", bk, "brass", "body", .9), Part("pouch", pouch, "strap", "body", .9), Part("pbtn", pbtn, "brass", "body", .8), Part("lantern", lantern, "brass", "lantern", .9), Part("coil", coil, "rope", "body", .8), Part("cups", group(cups), "brass", "cape", .85), Part("sticks", group(sticks), "wax", "cape", .85), Part("wicks", group(wicks), "dark", "cape", .5), Part("trs_l", trs, "coat", "leg_l", .7), Part("trs_r", mirrored(trs), "coat", "leg_r", .7), Part("boot_l", Bt, "boot", "leg_l", .9), Part("boot_r", mirrored(Bt), "boot", "leg_r", .9)]
def cands(V):
    k = smooth(150, 330, V[:, 2]); return [("body", k), ("hem_l", (1 - k) * (V[:, 0] > 0)), ("hem_r", (1 - k) * (V[:, 0] <= 0))]
for p in parts:
    if p.bone == "cape": p.bone = cands
OL = [(28, 19, 9), (62, 45, 23), (98, 74, 40), (140, 108, 62)]
def olive(t):
    c, *r = heavy(t, OL, (140, 104, 58), (14, 9, 4)); m = smooth(.52, .72, noise(t.p, 9, t.seed + 71, 3)) * (.25 + .75 * smooth(190, 108, t.p[:, 2])) * smooth(.45, .62, noise(t.p, 60, t.seed + 72, 2) + .35 * smooth(170, 110, t.p[:, 2])); return (mix(c, np.array([96., 98, 26]) * (.55 + .6 * sun(t.n))[:, None], m * .75), *r)
def coatp(t):
    c, *r = olive(t)
    for z, a, R0 in ((160, -.95, 34), (165, 1.75, 38)):
        q, n = on(form, z, a); d = t.p - q; u = np.cross(n, [0, 0, 1.]); x, y = d @ u, d @ np.cross(u, n); e = np.hypot(x, y) / (R0 * (1 + .12 * np.cos(4 * np.arctan2(y, x)))); near = np.abs(d @ n) < 22; k = smooth(1.03, .97, e) * near; c = mix(c, np.array([112., 66, 40]) * (.5 + .7 * sun(t.n))[:, None], k); s = near * smooth(.035, .012, np.abs((np.arctan2(y, x) * 14 / math.tau) % 1 - .5) / 4) * (np.abs(e - 1) < .16); c = mix(c, np.array([190., 138, 72]), s * .85); c = mix(c, c * .5, near * smooth(.05, .0, np.abs(e - 1.02)) * .7 * (1 - s))
    return (c, *r)
SK = [(104, 48, 30), (164, 94, 66), (212, 140, 106), (244, 188, 150)]
def skinp(t):
    c, *r = wax(t, SK, (200, 84, 56), (96, 40, 26), gloss=.35, soft=.3)
    for s in (1, -1): d = np.linalg.norm((t.p - [s * 24, -166, 528]) * [.8, .5, 1.6], axis=1); c = mix(c, np.array([58., 24, 16]), smooth(9, 3, d) * .8)
    return (mix(c, np.array([214., 104, 78]), smooth(26, 8, np.linalg.norm(t.p - [0, -192, 511], axis=1)) * .35), *r)
def hair(t): c, *r = heavy(t, [(112, 90, 66), (176, 156, 126), (220, 206, 178), (250, 242, 222)], (255, 250, 234), (88, 64, 44)); s = noise(t.p * [1, 1, .12], 6, t.seed + 3, 2); return (c * (.82 + .32 * s)[:, None], *r)
BS = lambda t: iron(t, [(58, 32, 10), (112, 68, 24), (164, 106, 42), (222, 158, 76)], (252, 200, 110), (28, 14, 5), rust=.2); STP = lambda t: heavy(t, [(38, 20, 10), (78, 44, 24), (114, 68, 40), (154, 98, 62)], (196, 128, 74), (18, 9, 5))
def staffp(t): c, *r = BS(t); k = smooth(740, 790, t.p[:, 2]) * smooth(.0, .6, t.n[:, 2]); return (mix(c, np.array([130., 220, 60]), k * .55), *r)
def lampp(t): c, *r = BS(t); d = np.linalg.norm(np.cross(t.p - LC, LD), axis=1); k = smooth(27, 24, d) * (((t.p - LC) @ LD) > 0); g = ramp(d / 27, (0, (236, 182, 92)), (.6, (190, 130, 56)), (1, (110, 66, 24))).astype(float) * (.7 + .5 * sun(t.n))[:, None]; return (mix(c, g, k), *r)
def lanp(t): c, *r = BS(t); a = np.arctan2(t.p[:, 1] - Lq[1], t.p[:, 0] - Lq[0]); z = t.p[:, 2] - Lq[2]; row = np.round((z + 6) / 15); u = ((a * 8 / math.tau + .5 * (row % 2)) % 1 - .5) * math.tau * 27 / 8; h = smooth(6, 4.6, np.hypot(u, z + 6 - row * 15)) * (np.abs(row) < 2) * (np.abs(z) < 26); return (mix(c, np.array([20., 9, 3]), h * .9), *r)
PAINT = {"coat": coatp, **{k: olive for k in ("cape", "hood", "sleeve_l", "sleeve_r")}, "under": lambda t: heavy(t, [(14, 9, 6), (30, 20, 13), (48, 34, 22), (70, 50, 34)]), "trs_l": STP, "trs_r": STP, "head": skinp, "hand_l": skinp, "hand_r": skinp, "beard": hair, "brow": hair, "hat": STP, "hatband": lambda t: heavy(t, [(50, 26, 12), (100, 56, 28), (142, 86, 46), (186, 124, 72)]), "brim": STP, "lampd": lampp, "ear": BS, "cuff_l": lambda t: heavy(t, [(60, 40, 16), (108, 78, 36), (150, 114, 60), (196, 156, 92)]), "staff": staffp, "bk": BS, "pbtn": BS, "lantern": lanp, "cups": BS, "belt": STP, "pouch": lambda t: heavy(t, [(50, 22, 12), (98, 50, 28), (136, 76, 46), (176, 108, 70)], (210, 130, 80)),
         "green": flame_paint(GF, 66, ((246, 255, 190), (196, 255, 80), (120, 236, 30), (60, 170, 16))), "coil": lambda t: heavy(t, [(74, 48, 20), (132, 92, 44), (180, 134, 74), (222, 178, 112)], (240, 200, 140), (36, 20, 8)), "sticks": lambda t: wax(t, [(140, 104, 66), (204, 176, 130), (240, 222, 182), (255, 248, 226)], (214, 160, 90), (110, 76, 44)), "wicks": lambda t: heavy(t, [(20, 16, 14), (40, 34, 32), (62, 54, 50), (90, 80, 74)]), "boot_l": STP, "boot_r": STP}; PAINT["cuff_r"] = PAINT["cuff_l"]
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 290)), ("head", 1, (0, -60, 540)), ("arm_l", 1, (104, 4, 495)), ("fore_l", 3, (150, 0, 416)), ("arm_r", 1, (-104, -2, 495)), ("fore_r", 5, (-160, -56, 420)), ("leg_l", 0, (92, 12, 130)), ("leg_r", 0, (-92, 12, 130)), ("staff", 0, (SX, SY, 430)), ("flame", 9, GF), ("hem_l", 1, (50, 0, 320)), ("hem_r", 1, (-50, 0, 320)), ("lantern", 1, (-32, -146, 300))]
