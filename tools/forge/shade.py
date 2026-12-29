"""The shade, sheet 30. Smoke wound into a body behind a broken bronze mask. Front center 300, side center 775, feet row 1000."""
import numpy as np, math
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator, CubicSpline
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
SCALE = 2.0 / 975; FAR = 1100; TEX = 1024
D = math.pi / 180
# the strands of smoke: turn, distance from the middle and thickness by height
def strand(ph, amp, rad, z0, z1, off, n=60, oy=None):
    z = np.linspace(z0, z1, n); P = PchipInterpolator(*zip(*ph)); A = PchipInterpolator(*zip(*amp)); W = PchipInterpolator(*zip(*rad)); a = (P(z) + off) * D; o = np.interp(z, [0, 480, 620, 720, 860], [0, 6, 40, 62, 60]); return np.stack([A(z) * np.cos(a), A(z) * .92 * np.sin(a) + o, z], 1), W(z)
PH = [(0, -90), (45, 0), (100, 180), (170, 360), (280, 540), (372, 720), (480, 900), (600, 1080), (715, 1230), (850, 1370)]
AM = [(0, 0), (30, 8), (100, 20), (170, 38), (280, 58), (372, 56), (480, 46), (560, 52), (640, 78), (715, 104), (800, 92), (850, 74)]
RA = [(0, 3), (30, 8), (60, 12), (100, 23), (170, 37), (280, 54), (372, 55), (480, 54), (600, 60), (715, 66), (800, 60), (850, 50)]
s1, r1 = strand(PH, AM, RA, 0, 850, 0, 90)
AM2 = [(0, 0), (400, 30), (480, 48), (600, 62), (715, 116), (800, 104), (860, 60)]; RA2 = [(0, 2), (400, 20), (480, 40), (600, 52), (715, 64), (800, 54), (860, 40)]
s2, r2 = strand(PH, AM2, RA2, 400, 860, 178, 70)
def cv(p, r, n=26):
    p = np.array(p, float); t = np.linspace(0, 1, len(p)); u = np.linspace(0, 1, n); return CubicSpline(t, p)(u), PchipInterpolator(t, r)(u)
crest_, crr = cv([(-110, 40, 830), (-86, 44, 872), (-20, 70, 890), (44, 108, 896), (70, 134, 924), (58, 118, 962), (22, 74, 976), (-6, 36, 966), (-8, 22, 948), (4, 24, 942)], [50, 50, 46, 38, 29, 19, 13, 9, 6, 3], 34)
curlR, clr = cv([(-90, 50, 640), (-146, 40, 680), (-172, 30, 736), (-166, 20, 786), (-140, 8, 812), (-116, -2, 808), (-112, -4, 790), (-122, -4, 784)], [38, 34, 28, 21, 13, 8, 5, 3])
curlL, cll = cv([(90, 60, 860), (128, 54, 826), (128, 40, 772), (120, 30, 742)], [38, 40, 38, 30], 14)
lobeL, lbl = cv([(120, 40, 748), (146, 20, 706), (128, 10, 664), (84, 10, 640)], [34, 36, 34, 28], 14)
wisp, wsr = cv([(-60, 30, 590), (-112, 16, 604), (-142, 4, 636), (-140, -4, 662), (-128, -8, 660)], [32, 22, 14, 7, 3], 16)
back, bkr = cv([(40, 130, 640), (0, 160, 700), (-40, 160, 770), (-60, 120, 830)], [46, 50, 48, 40], 18)
wv = [cv([(60, -10, 292), (92, -6, 320), (104, 4, 352), (92, 10, 374), (80, 8, 366)], [22, 15, 10, 6, 3], 14), cv([(-66, 20, 380), (-98, 34, 404), (-116, 40, 440), (-106, 36, 464), (-93, 32, 456)], [24, 17, 11, 6, 3], 14), cv([(20, 60, 200), (34, 84, 222), (30, 96, 252), (18, 92, 262)], [16, 11, 6, 3], 12), cv([(130, 60, 780), (166, 56, 800), (182, 50, 836), (170, 44, 862), (156, 40, 854)], [32, 22, 13, 7, 3], 14), cv([(-60, 140, 800), (-92, 172, 826), (-90, 190, 862), (-74, 188, 872)], [32, 22, 11, 4], 14)]
LINES = [(s1, r1), (s2, r2), (crest_, crr), (curlR, clr), (curlL, cll), (lobeL, lbl), (wisp, wsr), (back, bkr)] + wv
# the body is one thick lock of smoke: strands side by side that all swing the same way, so every view shows long S folds
TAU_ = 2 * math.pi
def pch(*v): return PchipInterpolator(*zip(*v))
WID = pch((0, 3), (40, 9), (100, 21), (170, 38), (260, 56), (360, 66), (460, 66), (520, 70), (600, 100), (680, 132), (760, 138), (840, 114), (900, 70), (940, 34))
AMP = pch((0, 0), (40, 8), (100, 28), (180, 44), (300, 50), (450, 44), (600, 34), (750, 28), (900, 30), (940, 28))
PHA = pch((0, 0), (100, .62), (200, 1.12), (320, 1.62), (450, 2.12), (600, 2.68), (760, 3.22), (940, 3.80))
MID = pch((0, 0), (300, 6), (480, 10), (620, 26), (740, 44), (860, 54), (940, 70))
def mid(z): a = PHA(z) * TAU_; return np.stack([AMP(z) * np.sin(a), MID(z) + AMP(z) * .85 * np.cos(a), z], -1)
NS = 8
def lock(j):
    z = np.linspace(0, 930 - 34 * (j % 3), 90); a = TAU_ * j / NS + .3 + 1.0 * z / 930 + .34 * np.sin(PHA(z) * TAU_ * 1.0 + j * 1.9) * smooth(300, 620, z); w = WID(z); o = .60 * w * (1 + .16 * np.sin(PHA(z) * TAU_ + j * 2.4) * smooth(400, 640, z))
    r = np.maximum(w * (.46 + .05 * math.sin(j * 2.1)), 2.5) * smooth(-60, 40, z[-1] - z) ** .5; return mid(z) + np.stack([o * np.cos(a), o * .92 * np.sin(a), 0 * z], 1), r
SN = [lock(j) for j in range(NS)]
top = mid(np.array([900.]))[0]
crest_, crr = cv([top + (-10, 10, -40), top + (4, 30, 6), top + (34, 48, 34), top + (44, 34, 62), top + (20, 0, 76), top + (-10, -26, 66), top + (-14, -30, 48), top + (0, -24, 44)], [54, 42, 27, 18, 13, 9, 6, 3], 34)
curlR, clr = cv([(-84, 50, 660), (-136, 40, 690), (-160, 30, 740), (-156, 20, 786), (-134, 8, 808), (-114, -2, 802), (-112, -4, 786), (-120, -4, 782)], [40, 35, 29, 22, 13, 8, 5, 3])
curlB, clb = cv([(70, 120, 700), (112, 146, 734), (124, 150, 784), (106, 146, 822), (84, 142, 818), (86, 142, 802)], [40, 34, 25, 14, 7, 3], 20)
curlL, cll = cv([(84, 50, 850), (128, 46, 826), (140, 36, 780), (122, 26, 744), (102, 22, 752)], [44, 40, 32, 18, 6], 18)
lobeL, lbl = cv([(100, 50, 740), (142, 36, 712), (134, 24, 664), (96, 20, 632)], [40, 38, 32, 20], 14)
wisp, wsr = cv([(-60, 30, 590), (-108, 22, 604), (-136, 14, 636), (-134, 6, 662), (-122, 2, 660)], [34, 24, 15, 8, 3], 16)
LINES = SN + [(crest_, crr), (curlR, clr), (curlB, clb), (curlL, cll)]
def smoke():
    c = Clay(3.5); z = np.linspace(20, 900, 40); c.line(mid(z), WID(z) * (.62 + .17 * smooth(520, 640, z)))
    for p, r in LINES: c.line(p, r)
    c.box((0, 0, -30), (50, 50, 30), 0, k=1, cut=True); return clay(c, 3900, 2.4, 1)
# the mask: four pieces of a pointed bronze oval, one of them gone
def sx(q): return np.array([(x - 303, 1000 - r) for x, r in q], float)
MX, MZ = 1.20, 1.24
PC = [sx([(212, 261), (221, 230), (243, 200), (272, 180), (304, 172), (336, 175), (332, 191), (311, 203), (319, 231), (300, 253), (280, 276), (252, 266), (232, 267)]),
      sx([(212, 273), (234, 273), (252, 273), (275, 284), (289, 305), (284, 322), (297, 341), (283, 385), (254, 364), (231, 335), (217, 303)]),
      sx([(290, 284), (307, 262), (324, 240), (348, 235), (357, 259), (374, 268), (394, 259), (394, 285), (384, 317), (365, 346), (339, 371), (326, 346), (305, 334), (296, 322), (299, 303)]),
      sx([(302, 344), (320, 351), (332, 377), (302, 398), (286, 387)])]
def grow_(p):      # a bigger mask that runs to a point at the chin
    x, z = p[:, 0], p[:, 1] - 716; k = np.clip(-z / 116, 0, 1); return np.stack([x * MX * (1 - .30 * k ** 1.4), 722 + z * MZ * (1 + .14 * k)], 1)
PC = [grow_(p) for p in PC]
def dome(x, z): r = np.clip((x / (96 * MX)) ** 2 + ((z - 716) / (116 * MZ)) ** 2, 0, 1.5); return -156 + 54 * r ** 1.05
def piece(pts, tilt=0):
    c = pts.mean(0)
    def one(hi):
        q = cut(pts, 2.0, True) if hi else pts; e = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0)); nrm = np.stack([e[:, 1], -e[:, 0]], 1); nrm *= np.sign(((q - c) * nrm).sum()); rows = []
        ks = [(1, 24), (1, 13), (1, 4), (-4, 0)] if hi else [(1, 24), (1, 3)]
        for o, d in ks: g = q + nrm * (1.2 + min(o, 0) * .7); rows.append(np.stack([g[:, 0], dome(g[:, 0], g[:, 1]) + d, g[:, 1]], 1))
        for t in (np.linspace(.94, .0, 26) if hi else ()): g = c + (q - nrm * 1.6 - c) * t; rows.append(np.stack([g[:, 0], dome(g[:, 0], g[:, 1]), g[:, 1]], 1))
        P = np.array(rows); m = skin(P, cap=(False, True)) if not hi else skin(P[:-1], cap=(False, True)); N = m.normals(); return m if (N[:, 1] * (m.V[:, 1] < m.V[:, 1].mean())).sum() < 0 else Mesh(m.V, m.F[:, ::-1])
    return pair(one)
mask = group([piece(p) for p in PC])
def arm():
    c = Clay(9).line([(70, 14, 600), (104, 6, 560), (112, -6, 526), (166, -46, 484), (192, -84, 432), (196, -104, 398)], [34, 26, 23, 21, 17, 23], k=14); c.ball((197, -110, 388), (31, 34, 31), k=8)
    for pts, r in (([(214, -124, 382), (236, -146, 350), (242, -160, 300), (228, -166, 246)], [14, 14, 11, 3.5]), ([(206, -112, 372), (220, -124, 332), (216, -134, 276), (188, -140, 226)], [15, 14, 11, 3.5]), ([(194, -92, 372), (198, -84, 332), (190, -84, 284), (160, -90, 240)], [15, 13, 10, 3.5]), ([(180, -82, 380), (176, -56, 344), (168, -50, 306), (146, -54, 270)], [13, 12, 9, 3.5]), ([(178, -118, 400), (142, -128, 384), (126, -136, 344), (122, -138, 304)], [14, 14, 11, 4])): c.line(pts, r, k=5)
    return clay(c, 560, 2.0, 1)
A = arm()
def low(V):
    z = V[:, 2]; a = smooth(420, 300, z); b = smooth(210, 120, z); h = smooth(560, 650, z); top = smooth(860, 925, z); return [("body", (1 - a) * (1 - h)), ("tail1", a * (1 - b)), ("tail2", a * b), ("head", h * (1 - top)), ("crest", top)]
parts = [Part("smoke", smoke(), "smoke", low, 1.0, reach=26), Part("mask", mask, "bronze", "mask", 1.5), Part("arm_l", A, "smoke", bend_weights((.62, -.40, -.67), (116, -8, 522), 22, "arm_l", "fore_l"), 1.0), Part("arm_r", mirrored(A), "smoke", bend_weights((-.62, -.40, -.67), (-116, -8, 522), 22, "arm_r", "fore_r"), 1.0)]
def fine(p, r, n=1600):
    from scipy.ndimage import gaussian_filter1d; u = np.linspace(0, 1, n); o = np.linspace(0, 1, len(p)); q = gaussian_filter1d(CubicSpline(o, p)(u), 14, axis=0, mode="nearest"); return cKDTree(q), q, np.interp(u, o, r)
TREE = [fine(p, r) for p, r in LINES]
TON = [(6, 5, 9), (17, 13, 19), (34, 27, 34), (62, 50, 56)]
def smk(t, flow=None):
    """Smoke: dark in the folds, long soft streaks along each strand, a warm light where it turns over."""
    n = len(t.p); best = np.full(n, 1e9); s = np.zeros(n); q = np.zeros((n, 3)); T = np.zeros((n, 3)); k_ = np.zeros(n)
    for j, (tr, P, r) in enumerate(TREE if flow is None else flow):
        d, i = tr.query(t.p); e = d - r[i]; w = e < best; best = np.where(w, e, best); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.where(w, L[i], s); k_ = np.where(w, j, k_); q[w] = (t.p - P[i])[w]; g = unit(np.gradient(P, axis=0)); T[w] = g[i][w]
    q = q - T * (q * T).sum(1)[:, None]; u = np.cross(T, np.broadcast_to([0, 0, 1.], T.shape)); u = unit(u + 1e-6); v = np.cross(u, T); a = np.arctan2((q * v).sum(1), (q * u).sum(1)); f = np.stack([np.cos(a) * 60, np.sin(a) * 60, s * .11 + k_ * 300], 1)
    st = noise(f, 30, t.seed, 1); s2_ = noise(f, 15, t.seed + 1, 1); b = np.clip(rel(t.broad, 94), -1, 1); vv = .06 + .60 * sun(t.n) ** 1.3 + .50 * (st - .5) + .14 * (s2_ - .5) + .16 * b; vv = vv * (.20 + .80 * smooth(.12, .92, t.ao)); c = ramp(vv, *zip((0, .28, .58, .95), TON)).astype(float)
    e = smooth(.06, .015, np.abs(st - .64)) * smooth(.3, .75, sun(t.n)) * smooth(.4, .8, t.ao); c = mix(c, np.array([92., 74, 76]), e * .30); c = mix(c, np.array([8., 6, 8]), smooth(.5, .1, t.near) * .7); r_ = smooth(.45, .95, t.n[:, 2]) * smooth(.5, .9, t.ao) * smooth(.35, .6, st); c = mix(c, np.array([92., 74, 76]), r_ * .20)
    # the light it carries: a pale hot edge along the outside of every fold, so it shows on a dark floor
    out = t.p - mid(np.clip(t.p[:, 2], 0, 930)) if flow is None else np.broadcast_to([0, -.5, .8], t.p.shape); lead = unit(unit(out * [1, 1, .2]) + np.array([0, 0, .55])); lead = unit(lead - T * (lead * T).sum(1)[:, None]); ang = np.arccos(np.clip((unit(q) * lead).sum(1), -1, 1)); wd = ang * np.linalg.norm(q, axis=1)
    tip = smooth(.10, .35, t.ao); r0 = np.linalg.norm(q, axis=1); g2 = np.stack([np.cos(a) * 90, np.sin(a) * 90, s * .10 + k_ * 170], 1); f2 = noise(g2, 34, 21, 2); f3 = noise(g2, 20, 33, 1); on = smooth(.42, .62, noise(np.stack([s * .7, k_ * 90, 40 * np.cos(a)], 1), 60, 5, 1))
    side = smooth(.15, .75, (unit(q) * lead).sum(1))      # thin wisps that run with the smoke, more of them where it faces up and out. No single line down the middle, that reads as shine
    fine_ = smooth(.075, .0, np.abs(f2 - .5)) ** 1.3 * on; hair = smooth(.09, .0, np.abs(f3 - .52)) * .5; edge = np.clip(fine_ * .9 + hair * .45, 0, 1) * (.25 + .75 * side) * tip * (flow is None); low_ = smooth(190, 20, t.p[:, 2])
    up_ = smooth(.15, .85, t.n[:, 2]) * smooth(560, 700, t.p[:, 2]) * (.35 + .65 * st) * tip; rim_ = smooth(.55, .95, np.abs(t.n[:, 0])) * smooth(560, 420, t.p[:, 2]) * (.3 + .7 * st) * tip; c = mix(c, np.array([66., 58, 72]), side * tip * .34); c = mix(c, np.array([150., 140, 176]), np.clip(up_ * .62 + rim_ * .55, 0, 1) * (flow is None)); c = mix(c, np.array([118., 110, 126]), low_ * .55); c = mix(c, np.array([196., 184, 196]), edge * .62); return c, None, 0 * vv, .45 * edge + .10 * low_ + .10 * (up_ + rim_) * (flow is None), 0 * vv
AP = np.array([(70, 14, 600), (104, 6, 560), (112, -6, 526), (166, -46, 484), (192, -84, 432), (200, -108, 380), (204, -120, 320), (200, -124, 240)], float); AF = [(cKDTree(curve(AP, 4)), curve(AP, 4), np.full(len(curve(AP, 4)), 20.))]
AFR = [(cKDTree(AF[0][1] * [-1, 1, 1]), AF[0][1] * [-1, 1, 1], AF[0][2])]
def armp(fl):
    def f(t): c, *r = smk(t, fl); L = sun(t.n) ** 1.5 * smooth(.4, .8, t.ao); out = smooth(.1, .8, t.n[:, 2]) ; claw = smooth(330, 240, t.p[:, 2]); c = mix(c, np.array([112., 102, 134]), np.clip(.06 + .50 * L + .20 * claw, 0, .8) * smooth(.15, .6, t.ao)); c = mix(c, np.array([196., 188, 216]), np.clip(out * L * .7 + claw * .35, 0, 1) * smooth(.3, .7, t.ao)); k = smooth(640, 560, t.p[:, 2]); return c * (.5 + .5 * k)[:, None], r[0], r[1], .14 * smooth(.3, .7, t.ao) * np.clip(L + claw, 0, 1), r[3]
    return f
def eyes_(x, h):
    """How far outside the two slanted eye holes, in units: negative inside."""
    ax = np.abs(x) - 53; z = h - 730; c_, s_ = math.cos(.42), math.sin(.42); u = ax * c_ + z * s_; v = -ax * s_ + z * c_; half = np.where(v > 0, 13.0, 25.0) * np.clip(1 - (u / 47) ** 2, 0, 1) ** .7; return np.maximum(np.abs(v) - half, np.abs(u) - 47)
def maskp(t):
    c, *z = iron(t, [(56, 20, 6), (150, 74, 24), (212, 120, 46), (255, 182, 88)], (222, 136, 62), (30, 10, 3), plate=30, gloss=1.0, rust=.24, dent=.6); x, h = t.p[:, 0], t.p[:, 2]; L = (.5 + .6 * sun(t.n))[:, None]; d = np.full(len(x), 1e9)
    d1, d2, idn = __import__("paint").cells(t.p, 26, t.seed, .9, .2); c = c * (.90 + .24 * idn)[:, None]      # hammered facets
    for P in PC: q = np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1); q = np.concatenate([q, q[:1]]); d = np.minimum(d, line_dist(np.stack([x, 0 * x, h], 1), q)[0])
    fr = t.n[:, 1] < -.35; c = mix(c, np.array([246., 184, 106]) * L, smooth(2.8, 1.0, d) * fr * (.55 + .45 * smooth(.35, .6, noise(t.p, 18, 5, 1)))); c = mix(c, np.array([70., 26, 8]), smooth(3, 5, d) * smooth(10, 6.5, d) * fr * .40)
    c = mix(c, np.array([88., 36, 12]), (~fr) * .55); rr = np.sqrt((x / (96 * MX)) ** 2 + ((h - 716) / (116 * MZ)) ** 2); c = mix(c, np.array([84., 32, 10]), smooth(.035, .015, np.abs(rr - .84)) * fr * .6); c = mix(c, np.array([255., 206, 130]) * L, smooth(.03, .012, np.abs(rr - .885)) * fr * .4); g = .42 * fr * smooth(.2, .6, t.ao); e = eyes_(x, h); bro = smooth(24, 10, e) * smooth(-4, 14, h - 730 + (np.abs(x) - 53) * -.44); c = mix(c, c * .38, smooth(20, 7, e) * fr * .75); c = mix(c, np.array([255., 206, 130]) * L, bro * smooth(9, 12, e) * fr * .5)
    c = mix(c, np.array([10., 7, 14]), smooth(11, 7, e) * fr); lit_ = smooth(1.5, -2.5, e) * fr; c = mix(c, np.array([206., 230, 255]), lit_); c = mix(c, np.array([250., 253, 255]), smooth(-4, -9, e) * fr); g = g * (1 - smooth(9, 4, e)) + .77 * lit_; return c, z[0], z[1], g, z[3]
PAINT = {"smoke": smk, "mask": maskp, "arm_l": armp(AF), "arm_r": armp(AFR)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 6, 440)), ("head", 1, (0, 20, 600)), ("crest", 2, (20, 90, 900)), ("mask", 2, (0, -120, 716)), ("tail1", 1, (0, 4, 360)), ("tail2", 5, (0, 0, 170)), ("arm_l", 1, (74, 12, 596)), ("fore_l", 7, (116, -8, 522)), ("arm_r", 1, (-74, 12, 596)), ("fore_r", 9, (-116, -8, 522))]
