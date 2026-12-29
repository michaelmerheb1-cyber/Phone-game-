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
def pch(*v): return PchipInterpolator(*zip(*v))
AMP = pch((0, 0), (40, 8), (100, 26), (180, 40), (300, 44), (450, 30), (600, 10), (940, 0))
PHA = pch((0, 0), (100, .62), (200, 1.12), (320, 1.62), (450, 2.12), (600, 2.5), (940, 2.9))
MID = pch((0, 0), (300, 6), (480, 14), (620, 30), (740, 44), (860, 54), (940, 60))
def mid(z): a = PHA(z) * 2 * math.pi; return np.stack([AMP(z) * np.sin(a), MID(z) + AMP(z) * .7 * np.cos(a), z], -1)
# one plume, heaped up in round puffs behind the mask, each lower one smaller, a few torn loose, nothing left at the floor
def at(z, r, dx=0, dy=0): m = mid(np.array([float(z)]))[0]; return (m[0] + dx, m[1] + dy, z, r)
PUFF = [(0, 66, 716, 128), (-104, 30, 676, 84), (120, 44, 742, 92), (-84, 74, 812, 92), (52, 90, 852, 86), (-10, 130, 640, 104), (112, 26, 634, 52), at(548, 96), at(478, 66, 40, 8), at(436, 80), at(352, 66), at(276, 52), at(206, 39), at(150, 29), at(104, 20), at(68, 13), at(40, 8), at(18, 4)]
LOOSE = [at(150, 13, -78, 0), (-196, 60, 846, 20), (150, 90, 936, 15)]
EC = np.array([0, -58, 496.])      # the ember: a hollow under the mask with the last heat in it
def cv(p, r, n=26):
    p = np.array(p, float); t = np.linspace(0, 1, len(p)); u = np.linspace(0, 1, n); return CubicSpline(t, p)(u), PchipInterpolator(t, r)(u)
crest_, crr = cv([(-6, 80, 880), (14, 84, 916), (52, 74, 940), (62, 56, 972), (36, 38, 990), (10, 36, 976), (14, 40, 956)], [58, 42, 29, 20, 14, 9, 4], 26)
def flick(p, r): return cv(p, r, 22)
FL = [flick([(-140, 30, 650), (-184, 22, 672), (-204, 16, 716), (-192, 10, 756), (-170, 8, 752)], [62, 46, 28, 13, 4]), flick([(150, 50, 770), (196, 46, 780), (214, 42, 820), (198, 40, 856), (180, 40, 850)], [66, 44, 27, 12, 4]), flick([(-100, 80, 850), (-124, 84, 890), (-108, 84, 928), (-86, 82, 926)], [58, 34, 16, 5]), flick([(50, -10, 430), (84, -16, 420), (104, -18, 444), (94, -18, 468)], [46, 28, 15, 5]), flick([(-36, 10, 330), (-74, 6, 326), (-92, 4, 350), (-82, 4, 374)], [42, 26, 14, 5]), flick([(24, 0, 236), (52, 0, 232), (64, 0, 250), (58, 0, 268)], [32, 19, 10, 4])]
def smoke():
    c = Clay(3.5); z = np.linspace(14, 560, 40); c.line(mid(z), np.interp(z, [14, 60, 150, 300, 440, 560], [4, 9, 20, 38, 52, 70]))
    for x, y, h, r in PUFF: c.ball((x, y, h), (r, r * .94, r * .92), k=max(4, r * .34))
    for q, r in FL: c.line(q, r, k=12)
    c.line(crest_, crr, k=12); c.ball((EC[0], EC[1] - 46, EC[2]), (50, 60, 56), k=16, cut=True)
    for x, y, h, r in LOOSE: c.ball((x, y, h), (r, r, r * .92), k=1)
    return clay(c, 3840, 2.4, 1)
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
W0_ = np.array([196., -100, 402])      # hands far too big for it
def arm():
    h = lambda *q: tuple(W0_ + np.array(q, float))
    c = Clay(9).line([(70, 14, 604), (112, 6, 566), (124, -6, 526), (166, -46, 482), (190, -84, 434), h(0, -4, 0)], [46, 38, 30, 27, 25, 34], k=14); c.ball(h(6, -10, -30), (52, 44, 52), k=10)
    for pts, r in (([h(34, -18, -40), h(72, -44, -88), h(74, -66, -150), h(46, -76, -206)], [25, 24, 19, 5]), ([h(8, -20, -56), h(24, -40, -120), h(16, -54, -186), h(-18, -60, -230)], [26, 25, 20, 5]), ([h(-20, 4, -48), h(-30, 4, -108), h(-48, -6, -164), h(-84, -18, -192)], [24, 22, 17, 5]), ([h(-34, -26, -14), h(-84, -48, -30), h(-108, -66, -78), h(-104, -74, -122)], [24, 23, 18, 5])): c.line(pts, r, k=6)
    return clay(c, 590, 2.0, 1)
A = arm()
def low(V):
    z = V[:, 2]; a = smooth(420, 300, z); b = smooth(210, 120, z); h = smooth(560, 650, z); top = smooth(860, 925, z); return [("body", (1 - a) * (1 - h)), ("tail1", a * (1 - b)), ("tail2", a * b), ("head", h * (1 - top)), ("crest", top)]
parts = [Part("smoke", smoke(), "smoke", low, 1.0, reach=30), Part("mask", mask, "bronze", "mask", 1.5), Part("arm_l", A, "smoke", bend_weights((.62, -.40, -.67), (116, -8, 522), 22, "arm_l", "fore_l"), 1.0), Part("arm_r", mirrored(A), "smoke", bend_weights((-.62, -.40, -.67), (-116, -8, 522), 22, "arm_r", "fore_r"), 1.0)]
P_ = np.array(PUFF + LOOSE)
TON = [(8, 5, 14), (24, 16, 38), (52, 38, 74), (112, 90, 138)]
def smk(t, puffs=True):
    """Smoke: every puff light on top and dark where it rolls under the next, slow swirls in it, a cinder light in the seams near the hollow."""
    s_ = sun(t.n); ao = smooth(.10, .85, t.ao); f = t.p * [1, 1, 1.5]; q = noise(f, 95, 5, 2); sw = noise(t.p + 46 * np.stack([q, q, 0 * q], 1), 60, 9, 2); n = len(t.p)
    if puffs:
        d = np.stack([(np.linalg.norm(t.p - p[:3], axis=1) - p[3]) for p in P_], 1); o = np.sort(d, 1); i = d.argmin(1); seam = smooth(26, 2, o[:, 1] - o[:, 0]); up = np.clip((t.p[:, 2] - P_[i, 2]) / P_[i, 3], -1, 1)
    else: seam = np.zeros(n); up = t.n[:, 2]
    v = (.10 + .42 * s_ ** 1.15 + .24 * up + .30 * (sw - .5)) * (.35 + .65 * ao); c = ramp(v, *zip((0, .22, .50, .86), TON)).astype(float); c = mix(c, np.array([26., 18, 44]), seam * .60)
    c = mix(c, np.array([150., 128, 178]), np.clip(smooth(.30, .95, up) * smooth(.25, .8, s_) * .72 + smooth(.60, .95, np.abs(t.n[:, 0])) * smooth(-.4, .5, up) * .30, 0, 1) * ao); under = smooth(-.1, -.75, t.n[:, 2]) * smooth(560, 640, t.p[:, 2]); c = mix(c, np.array([16., 10, 30]), under * .5)
    g = .08 * smooth(.3, 1, up) * ao
    if puffs:
        lo = smooth(230, 30, t.p[:, 2]); c = mix(c, np.array([74., 58, 96]), lo * .55); e = np.linalg.norm((t.p - EC) * [1, .8, 1], axis=1); hot = smooth(80, 50, e) * smooth(0, -40, t.p[:, 1]); near = np.clip(seam * smooth(330, 90, e) * 1.1, 0, 1)
        c = mix(c, np.array([255., 96, 20]), near * .80); c = mix(c, ramp(e, (0, (255, 226, 130)), (46, (255, 178, 60)), (64, (246, 98, 20)), (80, (150, 40, 16))).astype(float), hot); g = np.maximum(np.maximum(g, .74 * hot), .72 * near)
    return c, None, 0 * v, g, 0 * v
def armp(t):
    c, a, r, g, m = smk(t, False); claw = smooth(372, 200, t.p[:, 2] + 26 * (noise(t.p, 30, 3, 2) - .5)); c = mix(c, ramp(claw, (0, (60, 30, 50)), (.35, (196, 50, 16)), (.7, (255, 130, 24)), (1, (255, 214, 96))).astype(float), smooth(.05, .4, claw)); return c, a, r, np.maximum(g, .76 * smooth(.15, .7, claw)), m
def eyes_(x, h):
    """How far outside the two slanted eye holes, in units: negative inside."""
    ax = np.abs(x) - 53; z = h - 730; c_, s_ = math.cos(.42), math.sin(.42); u = ax * c_ + z * s_; v = -ax * s_ + z * c_; half = np.where(v > 0, 13.0, 25.0) * np.clip(1 - (u / 47) ** 2, 0, 1) ** .7; return np.maximum(np.abs(v) - half, np.abs(u) - 47)
def maskp(t):
    c, *z = iron(t, [(84, 30, 6), (196, 98, 22), (250, 156, 44), (255, 214, 110)], (222, 136, 62), (30, 10, 3), plate=30, gloss=1.0, rust=.24, dent=.6); x, h = t.p[:, 0], t.p[:, 2]; L = (.5 + .6 * sun(t.n))[:, None]; d = np.full(len(x), 1e9)
    d1, d2, idn = __import__("paint").cells(t.p, 26, t.seed, .9, .2); c = c * (.90 + .24 * idn)[:, None]      # hammered facets
    for P in PC: q = np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1); q = np.concatenate([q, q[:1]]); d = np.minimum(d, line_dist(np.stack([x, 0 * x, h], 1), q)[0])
    fr = t.n[:, 1] < -.35; c = mix(c, np.array([246., 184, 106]) * L, smooth(2.8, 1.0, d) * fr * (.55 + .45 * smooth(.35, .6, noise(t.p, 18, 5, 1)))); c = mix(c, np.array([70., 26, 8]), smooth(3, 5, d) * smooth(10, 6.5, d) * fr * .40)
    c = mix(c, np.array([88., 36, 12]), (~fr) * .55); rr = np.sqrt((x / (96 * MX)) ** 2 + ((h - 716) / (116 * MZ)) ** 2); c = mix(c, np.array([84., 32, 10]), smooth(.035, .015, np.abs(rr - .84)) * fr * .6); c = mix(c, np.array([255., 206, 130]) * L, smooth(.03, .012, np.abs(rr - .885)) * fr * .4); g = .42 * fr * smooth(.2, .6, t.ao); e = eyes_(x, h); bro = smooth(24, 10, e) * smooth(-4, 14, h - 730 + (np.abs(x) - 53) * -.44); c = mix(c, c * .38, smooth(20, 7, e) * fr * .75); c = mix(c, np.array([255., 206, 130]) * L, bro * smooth(9, 12, e) * fr * .5)
    c = mix(c, np.array([10., 7, 14]), smooth(11, 7, e) * fr); lit_ = smooth(1.5, -2.5, e) * fr; c = mix(c, np.array([206., 230, 255]), lit_); c = mix(c, np.array([250., 253, 255]), smooth(-4, -9, e) * fr); g = g * (1 - smooth(9, 4, e)) + .77 * lit_; return c, z[0], z[1], g, z[3]
PAINT = {"smoke": smk, "mask": maskp, "arm_l": armp, "arm_r": armp}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 6, 440)), ("head", 1, (0, 20, 600)), ("crest", 2, (20, 90, 900)), ("mask", 2, (0, -120, 716)), ("tail1", 1, (0, 4, 360)), ("tail2", 5, (0, 0, 170)), ("arm_l", 1, (74, 12, 596)), ("fore_l", 7, (116, -8, 522)), ("arm_r", 1, (-74, 12, 596)), ("fore_r", 9, (-116, -8, 522))]

from l4kit import Xf
XM = Xf((1.42, 1.2, 1.40), (0, -130, 716), (0, -26, 14))      # the mask is the face: it covers the whole head
for p in parts:
    if p.name == "mask": p.hi, p.lo = XM.geo((p.hi, p.lo)); PAINT["mask"] = XM.paint(PAINT["mask"])
