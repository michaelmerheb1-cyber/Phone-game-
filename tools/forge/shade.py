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
def smoke():
    c = Clay(9)
    for p, r in LINES: c.line(p, r)
    c.ball((0, 56, 740), (112, 94, 128), k=10).cap((0, 14, 560), (0, 4, 440), 52, 30, k=8); c.box((0, 0, -30), (50, 50, 30), 0, k=1, cut=True); return clay(c, 3400, 2.6, 1)
# the mask: four pieces of a pointed bronze oval, one of them gone
def sx(q): return np.array([(x - 303, 1000 - r) for x, r in q], float)
PC = [sx([(212, 261), (221, 230), (243, 200), (272, 180), (304, 172), (336, 175), (332, 191), (311, 203), (319, 231), (300, 253), (280, 276), (252, 266), (232, 267)]),
      sx([(212, 273), (234, 273), (252, 273), (275, 284), (289, 305), (284, 322), (297, 341), (283, 385), (254, 364), (231, 335), (217, 303)]),
      sx([(290, 284), (307, 262), (324, 240), (348, 235), (357, 259), (374, 268), (394, 259), (394, 285), (384, 317), (365, 346), (339, 371), (326, 346), (305, 334), (296, 322), (299, 303)]),
      sx([(302, 344), (320, 351), (332, 377), (302, 398), (286, 387)])]
def dome(x, z): r = np.clip((x / 96) ** 2 + ((z - 716) / 116) ** 2, 0, 1.4); return -146 + 52 * r ** 1.05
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
TON = [(8, 6, 9), (26, 20, 24), (54, 41, 42), (108, 82, 72)]
def smk(t, flow=None):
    """Smoke: dark in the folds, long soft streaks along each strand, a warm light where it turns over."""
    n = len(t.p); best = np.full(n, 1e9); s = np.zeros(n); q = np.zeros((n, 3)); T = np.zeros((n, 3)); k_ = np.zeros(n)
    for j, (tr, P, r) in enumerate(TREE if flow is None else flow):
        d, i = tr.query(t.p); e = d - r[i]; w = e < best; best = np.where(w, e, best); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.where(w, L[i], s); k_ = np.where(w, j, k_); q[w] = (t.p - P[i])[w]; g = unit(np.gradient(P, axis=0)); T[w] = g[i][w]
    q = q - T * (q * T).sum(1)[:, None]; u = np.cross(T, np.broadcast_to([0, 0, 1.], T.shape)); u = unit(u + 1e-6); v = np.cross(u, T); a = np.arctan2((q * v).sum(1), (q * u).sum(1)); f = np.stack([np.cos(a) * 60, np.sin(a) * 60, s * .11 + k_ * 300], 1)
    st = noise(f, 30, t.seed, 1); s2_ = noise(f, 15, t.seed + 1, 1); b = np.clip(rel(t.broad, 94), -1, 1); vv = .06 + .60 * sun(t.n) ** 1.3 + .50 * (st - .5) + .14 * (s2_ - .5) + .16 * b; vv = vv * (.20 + .80 * smooth(.12, .92, t.ao)); c = ramp(vv, *zip((0, .28, .58, .95), TON)).astype(float)
    e = smooth(.06, .015, np.abs(st - .64)) * smooth(.3, .75, sun(t.n)) * smooth(.4, .8, t.ao); c = mix(c, np.array([176., 122, 92]), e * .34); c = mix(c, np.array([8., 6, 8]), smooth(.5, .1, t.near) * .7); r_ = smooth(.45, .95, t.n[:, 2]) * smooth(.5, .9, t.ao) * smooth(.35, .6, st); c = mix(c, np.array([176., 122, 92]), r_ * .26); return c, None, 0 * vv, 0 * vv, 0 * vv
AP = np.array([(70, 14, 600), (104, 6, 560), (112, -6, 526), (166, -46, 484), (192, -84, 432), (200, -108, 380), (204, -120, 320), (200, -124, 240)], float); AF = [(cKDTree(curve(AP, 4)), curve(AP, 4), np.full(len(curve(AP, 4)), 20.))]
AFR = [(cKDTree(AF[0][1] * [-1, 1, 1]), AF[0][1] * [-1, 1, 1], AF[0][2])]
def armp(fl):
    def f(t): c, *r = smk(t, fl); L = sun(t.n) ** 1.5 * smooth(.4, .8, t.ao); out = smooth(.1, .8, t.n[:, 2]) ; c = mix(c, np.array([176., 116, 80]), out * L * .42); k = smooth(640, 560, t.p[:, 2]); return (c * (.5 + .5 * k)[:, None], *r)
    return f
def maskp(t):
    c, *z = iron(t, [(56, 20, 6), (150, 74, 24), (212, 120, 46), (255, 182, 88)], (222, 136, 62), (30, 10, 3), plate=30, gloss=1.0, rust=.24, dent=.6); x, h = t.p[:, 0], t.p[:, 2]; L = (.5 + .6 * sun(t.n))[:, None]; d = np.full(len(x), 1e9)
    d1, d2, idn = __import__("paint").cells(t.p, 26, t.seed, .9, .2); c = c * (.90 + .24 * idn)[:, None]      # hammered facets
    for P in PC: q = np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1); q = np.concatenate([q, q[:1]]); d = np.minimum(d, line_dist(np.stack([x, 0 * x, h], 1), q)[0])
    fr = t.n[:, 1] < -.35; c = mix(c, np.array([246., 184, 106]) * L, smooth(2.8, 1.0, d) * fr * (.55 + .45 * smooth(.35, .6, noise(t.p, 18, 5, 1)))); c = mix(c, np.array([70., 26, 8]), smooth(3, 5, d) * smooth(10, 6.5, d) * fr * .40)
    c = mix(c, np.array([88., 36, 12]), (~fr) * .55); rr = np.sqrt((x / 96) ** 2 + ((h - 716) / 116) ** 2); c = mix(c, np.array([84., 32, 10]), smooth(.035, .015, np.abs(rr - .84)) * fr * .6); c = mix(c, np.array([255., 206, 130]) * L, smooth(.03, .012, np.abs(rr - .885)) * fr * .4); return c, z[0], z[1], .30 * fr * smooth(.2, .6, t.ao), z[3]
PAINT = {"smoke": smk, "mask": maskp, "arm_l": armp(AF), "arm_r": armp(AFR)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 6, 440)), ("head", 1, (0, 20, 600)), ("crest", 2, (20, 90, 900)), ("mask", 2, (0, -120, 716)), ("tail1", 1, (0, 4, 360)), ("tail2", 5, (0, 0, 170)), ("arm_l", 1, (74, 12, 596)), ("fore_l", 7, (116, -8, 522)), ("arm_r", 1, (-74, 12, 596)), ("fore_r", 9, (-116, -8, 522))]
