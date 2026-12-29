"""The Bellkeeper, from art sheet 02. Front view middle is x 290, side view middle is x 700, feet on row 766."""
import math, sys
import numpy as np
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
import paint as pt
CX, CS, FT = 290, 700, 766
X = lambda x: x - CX
Z = lambda r: FT - r
Y = lambda y: y - CS
def P(x, r, y): return (X(x), Y(y), Z(r))
parts = []
SKIP = {'cuff_r', 'glove_r', 'lining'}        # his right forearm is the gun
def add(name, pair_, mat, bone, **k): name in SKIP or parts.append(Part(name, pair_, mat, bone, **k)); return pair_
def two(name, pair_, mat, bone, **k):
    """The same on both sides. Bones ending in _l turn into _r."""
    r = mirrored(pair_); sw = lambda b: (b[:-2] + "_r" if b.endswith("_l") else b) if isinstance(b, str) else (lambda V: [(sw(n), w) for n, w in b(V * [-1, 1, 1])])
    add(name + "_l", pair_, mat, bone, **k); add(name + "_r", r, mat, sw(bone), **k)
def blend(a, b, at, d, soft):
    """Bone a turns into bone b past the point, along direction d."""
    at, d = np.asarray(at, float), unit(d); return lambda V: (lambda w: [(a, 1 - w), (b, w)])(smooth(-soft, soft, (V - at) @ d))
g3 = lambda P_, c, r: np.exp(-(((P_ - np.asarray(c, float)) / np.asarray(r, float)) ** 2).sum(1))

# places the skeleton turns about
J = dict(hips=(0, 0, 215), chest=(0, 5, 285), head=(0, 4, 470), sho_l=(98, 14, 400), elb_l=(156, 14, 338), wri_l=(194, 6, 286), fin_l=(208, -2, 236), hip_l=(72, 4, 190), kne_l=(88, 0, 112), ank_l=(98, 8, 44), toe_l=(98, -48, 14),
         bell=(0, 92, 430), clap=(0, 150, 330))

# ------------------------------------------------------------------ head
def dome(a=0): return [(0, 63 + a), (22, 62 + a), (42, 53.5 + a), (56, 36 + a), (63 + a, 12), (63, 0)]
q = [(63.0 * math.cos(t), 63 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)]
prof = lambda e=0, lowz=-60, k=9: [(0, lowz)] + [(61 + e, lowz)] + [((63 + e) * math.cos(t), (63 + e) * math.sin(t)) for t in np.linspace(0, math.pi / 2, k)]
HC = np.array(P(290, 253, 703)); HS = (1, 1.11)
h = turned(prof(), 0, HC, seg=28, squash=HS, fine=prof(k=70))
def helm(V, N):
    x, y, z = (V - HC).T; seam = np.exp(-((np.abs(x) - 39) / 1.7) ** 2) * (z > -30) * 2.2
    dents = 3.0 * g3(V, (44, 34, 545), (9, 9, 7)) + 2.6 * g3(V, (-48, -20, 548), (8, 10, 6)) + 2.2 * g3(V, (22, 58, 548), (7, 8, 9)) + 2.5 * g3(V, (-26, 62, 520), (9, 9, 10))
    return -seam - dents + .9 * (pt.noise(V, 26, 3) - .5)
h[0].push(helm); add("helmet", h, "bronze", "head", res=1.15)
band = [((66.5) * math.cos(t) * 1.11, 66.5 * math.sin(t)) for t in np.linspace(math.radians(32), math.radians(212), 24)]
bp = np.array([[0, -a, b] for a, b in band[:]]) + HC; bp = np.concatenate([bp[:-3], [[0, HC[1] + 66.5 * 1.11, HC[2] - 6], [0, HC[1] + 65.5 * 1.11, HC[2] - 30]]])
bdn = sweep(bp, [(-13.5, -4), (13.5, -4), (13.5, 3), (10, 4.6), (-10, 4.6), (-13.5, 3)], [1, 1, 1.6, 1.5, 1.5, 1.6], up=lambda p: unit((p - HC) * [0, .81, 1]), lo=15, arc=1)
add("helm_band", bdn, "trim", "head", res=1.1)
for x, y, r in ((24, 66, 247), (-24, 66, 247)): pass
def onhelm(x, r, back=True, e=0):
    z = Z(r) - HC[2]; R = math.sqrt(max(63 ** 2 - max(z, 0) ** 2, 1)); y = math.sqrt(max(R * R - x * x, 0)) * 1.11 * (1 if back else -1); p = np.array([x, y, z]); n = unit(p / np.array([1, 1.23, 1]) * [1, 1, 1 if z > 0 else 0]); return HC + p + n * e, n
riv = []
for x, r, b in ((25, 254, True), (-25, 254, True), (46, 247, True), (-46, 247, True), (0, 252, True), (29, 219, False), (-29, 219, False), (59, 261, False), (-59, 261, False), (0, 211, False)):
    p, n = onhelm(x, r, b, 4.0 if x == 0 else 0); riv.append(rivet(p, n, 5.2 if abs(x) < 50 else 6.5))
add("helm_rivets", group(riv), "trim", "head", res=1)
VC = np.array(P(290, 260, 640)); VD = unit((0, -1, .02))
add("visor_ring", turned([(25.5, -14), (39, -14), (40, 6), (37.5, 16), (31, 18.5), (27.5, 15), (25.5, 6)], [1, 1, 3, 2.5, 2, 2, 1], VC, VD, seg=32, ring=True, arc=2), "trim", "head", res=1.1)
add("visor_glass", turned([(28, 0), (26, 7), (20, 12.5), (10, 15.5), (0, 16.5)], [0, 3, 4, 4, 0], VC, VD, seg=16), "glass", "head", res=.9, noao=True)
rv = [rivet(VC + VD * 17 + np.array([math.cos(a) * 34, 0, math.sin(a) * 34]), VD, 3.2) for a in np.arange(4) * math.pi / 2]; add("visor_rivets", group(rv), "trim", "head", res=.8)
two("ear", group([turned([(19, -6), (19, 4), (15.5, 8.5), (11, 8.5), (9.5, 6.5), (9, 6.5), (6.5, 11.5), (0, 13)], [0, 2, 1.5, 1, .5, .5, 2.5, 0], P(352, 257, 704), (1, 0, 0), seg=22, arc=2)]), "trim", "head")
CO = np.array([0, 3, 469.5]); CR = rot("x", 12.5)
c = turned([(56, -14), (77, -15), (85, -9), (85, 4), (80, 10), (62, 11), (56, 5)], [2, 4, 4, 4, 4, 2, 2], (0, 0, 0), (0, 0, 1), seg=40, squash=(.97, 1.06), ring=True, arc=1)
c[0].push(lambda V, N: -1.0 * smooth(.70, .92, pt.noise(V, 24, 5)) * (np.hypot(V[:, 0], V[:, 1]) > 70)); add("collar", moved(c, CR, CO), "trim", "head", res=1.1)

# ------------------------------------------------------------------ coat
body = bodyform([(Z(284), -50, 50, -46, 58), (Z(300), -84, 84, -62, 80), (Z(325), -106, 106, -74, 98), (Z(360), -114, 114, -86, 108), (Z(410), -118, 118, -104, 112), (Z(470), -117, 117, -118, 108), (Z(520), -119, 119, -122, 102), (Z(552), -121, 121, -122, 100)], lo_rows=9, seg=20, n=2.35)
def folds(V, N):
    a = np.arctan2(V[:, 1], V[:, 0]); return 2.6 * np.sin(a * 7 + 1.2 * np.sin(V[:, 2] * .02)) * smooth(330, 400, V[:, 2]) * .7 + 1.2 * (pt.noise(V, 60, 9, 1) - .5)
body[0].push(folds); add("coat", body, "coat", lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(225, 300, V[:, 2])), res=.8)
# the skirt: four flaps with slits front and back, a ragged hem and heavy folds
wx = PchipInterpolator([Z(655), Z(640), Z(600), Z(545), Z(520)], [167, 168, 157, 130, 118]); wf = PchipInterpolator([Z(655), Z(640), Z(600), Z(545), Z(520)], [128, 130, 129, 124, 120]); wb = PchipInterpolator([Z(655), Z(640), Z(600), Z(545), Z(520)], [104, 103, 101, 97, 96])
def notch(a, spots):
    r = np.zeros_like(a)
    for c0, w, d in spots: r += d * np.maximum(0, 1 - np.abs(a - c0) / w) ** .8
    return r
CUTS = [(.20, .022, 15), (.43, .018, 10), (.68, .022, 15), (.87, .017, 11)]
def hemz(a): return Z(656) + 7 * np.sin(a * 3.1) ** 2 + 5 * smooth(.08, 0, a) * -1 + notch(a, CUTS) + 1.0 * np.sin(a * 23)
def flapat(V):
    """Where on the skirt a point is: round the body (0 front slit, 1 back slit), above the hem, down from the belt 0..1."""
    zz = np.clip(V[:, 2], Z(655), Z(520)); y = V[:, 1]; th = np.arctan2(y / np.where(y < 0, wf(zz), wb(zz)), np.abs(V[:, 0]) / wx(zz)); a = np.clip(th / math.pi + .5, 0, 1); return a, V[:, 2] - hemz(a), np.clip((Z(528) - V[:, 2]) / 128, 0, 1)
def flap(sgn):
    # a = 0 front slit, 1 back slit
    def fn(u, v):
        a = u; top = Z(528); hem = hemz(a)
        z = top + (hem - top) * v; ov = .06 if sgn > 0 else -.004; q = np.minimum(a, 1 - a); th = -math.pi / 2 + a * math.pi + ov * (smooth(.10, 0, 1 - a) - smooth(.10, 0, a)) + (.022 if sgn < 0 else .010) * v ** 2.2 * smooth(.22, 0, np.minimum(a, 1 - a)) * np.sign(.5 - a)
        c, s = np.cos(th), np.sin(th); k = (np.abs(c) ** 2.4 + np.abs(s) ** 2.4) ** (-1 / 2.4); zz = np.clip(z, Z(655), Z(520))
        fold = v ** 1.4 * (4.2 * np.sin(a * math.tau * 2.6 + 1.0) + 1.6 * np.sin(a * math.tau * 5.3 + .4)) + 3.5 * v * smooth(.05, 0, np.minimum(a, 1 - a))
        fold = fold - (7.5 * smooth(.05, .012, q) if sgn > 0 else 0); x = (wx(zz) + fold) * c * k; y = np.where(s < 0, wf(zz), wb(zz)); y = (y + fold) * s * k
        return np.stack([sgn * (x + (.5 if sgn < 0 else 0)), y, z], -1)
    return fn
def skirtbone(V):
    a = np.arctan2(V[:, 0], -V[:, 1]); t = smooth(Z(535), Z(590), V[:, 2]); w = np.array([np.maximum(0, np.cos(a - c)) ** 3 for c in np.radians([28, 90, 150, -150, -90, -28])]); w /= w.sum(0)
    return [("hips", 1 - t)] + [(n, t * w[i]) for i, n in enumerate(("sk_fl", "sk_l", "sk_bl", "sk_br", "sk_r", "sk_fr"))]
def skirtsculpt(V, N):
    a, h, v = flapat(V); o = np.zeros(len(V))
    for c_, w_, d_ in CUTS: o -= 2.6 * np.exp(-((a - c_ - .012 * np.sin(v * 5)) / (.009 + .012 * v)) ** 2) * smooth(.30, .95, v) - 1.3 * np.exp(-((np.abs(a - c_ - .012 * np.sin(v * 5)) - .035) / .016) ** 2) * smooth(.30, .95, v)
    out = (V[:, 0] * N[:, 0] + V[:, 1] * N[:, 1]) > 0; edge = np.minimum(h, np.minimum(a, 1 - a) * 400); return (o + 1.5 * smooth(14, 11.5, edge) - 1.2 * np.exp(-((edge - 13.5) / 1.6) ** 2)) * out + .8 * (pt.noise(V, 45, 11, 1) - .5)
for s_, n_ in ((1, "l"), (-1, "r")):
    f = shell(flap(s_), 27, 8, 6.5, hi_n=(420, 120)); f[0].push(skirtsculpt); add("skirt_" + n_, f, "coat", skirtbone, res=.8, sheet=50)
lin = bodyform([(Z(664), -146, 146, -108, 88), (Z(640), -148, 148, -112, 90), (Z(590), -138, 138, -108, 90), (Z(545), -120, 120, -100, 85)], lo_rows=4, seg=18, n=2.4, caps=(True, False)); add("lining", lin, "lining", skirtbone, res=.35)
# the patch with its stitches
def onskirt(ang, z, e=0):
    c, s = math.cos(ang), math.sin(ang); k = (abs(c) ** 2.4 + abs(s) ** 2.4) ** (-1 / 2.4); zz = min(max(z, Z(655)), Z(520)); r = np.array([float(wx(zz)) * c * k, (float(wf(zz)) if s < 0 else float(wb(zz))) * s * k, z]); n = unit(np.array([c, s, .12])); return r + n * e, n
pa = math.radians(-52); pc, pn = onskirt(pa, Z(600), 4.5)
def patchfn(u, v):
    t = u * math.tau; r = v; R_ = frame(pn, (0, 0, 1)); x, y = r * 41 * np.cos(t) * (1 + .03 * np.sin(5 * t)), r * 45 * np.sin(t) * (1 + .03 * np.cos(4 * t)); return pc + x[..., None] * R_[:, 0] + y[..., None] * R_[:, 1] + (2.5 - 4.0 * r ** 2 - 2.5 * smooth(.9, 1, r))[..., None] * R_[:, 2] - (np.abs(x / 34) ** 2 * 0)[..., None] * R_[:, 2]
def disc(hi):
    a, b = (120, 24) if hi else (12, 3); u, v = np.meshgrid(np.arange(a) / a, np.linspace(1, .02, b), indexing="ij"); return outward2(skin(patchfn(u, v).transpose(1, 0, 2), cap=(False, True)), pn)
def outward2(m, d):
    if (m.normals() @ np.asarray(d)).sum() < 0: m.F = m.F[:, ::-1]
    return m
from bake import Rays
CLOTH = Rays(join([p.hi for p in parts if p.name.startswith("skirt")]))
def onto(m, flat, lift=0):
    """Lays a flat piece on the cloth, keeping its own height."""
    h = (m.V - pc) @ pn; o = m.V + pn * (60 - h)[:, None]; i, t, _, _ = CLOTH.shoot(o, np.tile(-pn, (len(o), 1))); t = np.where(i >= 0, t, 60); m.V = o - pn * t[:, None] + pn * (h * flat + lift)[:, None]; return m
add("patch", (onto(disc(True), 1.2, .6), onto(disc(False), 1.2, .6)), "patch", skirtbone, res=1.0, reach=6)
st = []
for i in range(9):
    t = i / 9 * math.tau + .25; R_ = frame(pn, (0, 0, 1)); mid = pc + R_[:, 0] * 32 * math.cos(t) + R_[:, 1] * 36 * math.sin(t) - pn * (abs(math.cos(t)) ** 2 * 3 + 1.5); o = R_[:, 0] * math.cos(t + .25) + R_[:, 1] * math.sin(t + .25)
    st.append(limb([mid - o * 7 - pn * 1, mid - o * 4.5 + pn * 3.2, mid + o * 4.5 + pn * 3.2, mid + o * 7 - pn * 2], [3.0] * 4, lo=4, seg=5))
gs = group(st); [onto(m, 1, 4.5) for m in gs]; add("stitches", gs, "stitch", skirtbone, res=.8, reach=6)

# ------------------------------------------------------------------ breastplate and belt
bx = PchipInterpolator([Z(560), Z(520), Z(470), Z(420), Z(380), Z(345), Z(325)], [126, 126, 125, 119, 109, 95, 86]); by = PchipInterpolator([Z(560), Z(520), Z(470), Z(420), Z(380), Z(345), Z(325)], [134, 137, 137, 127, 110, 88, 74]); BY = 0.0
def chest(th, z, e=0):
    c, s = np.cos(th), np.sin(th); k = (np.abs(c) ** 2.3 + np.abs(s) ** 2.3) ** (-1 / 2.3); zz = np.clip(z, Z(560), Z(325)); return np.stack([(bx(zz) + e) * c * k, BY + (by(zz) + e) * s * k, np.broadcast_to(z, c.shape) * 1.0], -1)
side = PchipInterpolator([Z(545), Z(500), Z(470), Z(440), Z(400), Z(370), Z(348)], np.radians([14, 9, -2, -20, -39, -50, -56]))       # how far round the plate reaches
def plate(u, v):
    z = Z(545) + (Z(350) - Z(545)) * v; e = side(z); th = -math.pi / 2 + (2 * u - 1) * (math.pi / 2 + e); return chest(th, z, 3)
pl = shell(plate, 27, 12, 7, hi_n=(300, 130))
def dents(V, N):
    d = np.linalg.norm((V - np.array([X(332), -126, Z(446)])) * [1, .55, 1.05], axis=1); w = pt.noise(V, 18, 21) * 6; big = 11 * smooth(31, 6, d + w * .6 - 2) - .8 * np.exp(-((d + w * .6 - 2 - 32) / 6) ** 2)
    sm = 3.4 * g3(V, P(222, 443, 575), (10, 14, 6)) + 2.4 * g3(V, P(258, 487, 565), (5, 14, 8)) + 1.6 * g3(V, P(370, 500, 580), (12, 12, 5)); return -(big + sm) + 1.2 * (pt.noise(V, 34, 22) - .5)

for m_ in pl: dv = dents(m_.V, None); m_.V = m_.V - np.stack([m_.V[:, 0] / 134, m_.V[:, 1] / 137, 0 * dv], 1) * -dv[:, None]
add("breast", pl, "bronze", lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(215, 290, V[:, 2])), res=.95, sheet=50)
CH = lambda V: (lambda w: [("hips", 1 - w), ("chest", w)])(smooth(215, 290, V[:, 2]))
trim = [(-11, -5), (11, -5), (11, 4), (8, 7), (-8, 7), (-11, 4)]; tr = [1, 1, 3.2, 3.2, 3.2, 3.2]
def nick(seed, amt=1.6, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .4 * (pt.noise(V, 44, seed + 1, 1) - .5)
def outn(p): return unit((p - [0, BY, 0]) * [1 / 130 ** 2, 1 / 135 ** 2, 0] + [0, 0, 1e-6])
for s_ in (1, -1):
    zz = np.linspace(Z(512), Z(350), 12); pth = np.array([chest(np.array(side(z) - .06), z, 7) for z in zz]); pth[0] *= [.84, .84, 1]; pth[1] *= [.95, .95, 1]
    r = sweep(pth, trim, tr, up=outn, lo=9, arc=1); r[0].push(nick(31))
    if s_ > 0: add("rim_l", r, "trim", CH)
    else: add("rim_r", mirrored(r), "trim", CH)
    # strap from the buckle to under the shoulder
strap = [(-10.5, -4), (10.5, -4), (10.5, 3), (8, 5), (-8, 5), (-10.5, 3)]
two("strap", both(sweep([P(330, 361, 604), P(352, 356, 616), P(368, 348, 636), P(374, 346, 660)], strap, tr, up=lambda p: unit(p * [.8, 1, 0] + [0, 0, 22]), lo=5, arc=1), lambda m: m), "trim", "chest")
# belt: a band with two raised peaks in front, as on the sheet
def edge(th, hi):      # th from the front middle
    a = np.abs(th); pk = np.exp(-((a - .72) / .17) ** 2)
    return (Z(526) + 17 * pk + 22 * smooth(.85, 1.35, a) * 1.0 - 2 * smooth(1.6, 2.6, a)) if hi else (Z(556) + 14 * smooth(.35, 1.4, a) + 4 * smooth(1.4, 2.4, a))
wb2 = lambda z: np.where(1, 104, 0)
def belt(hi):
    n = 720 if hi else 40; a = np.arange(n) / n * math.tau - math.pi; t0, t1 = edge(a, True), edge(a, False); q = outline([(0, 0), (1, 0), (1, 1), (0, 1)], 0, True, False)
    H = (t0 - t1).mean(); sec = outline([(-3, -H / 2), (5, -H / 2), (8.5, -H / 2 + 4), (8.5, H / 2 - 4), (5, H / 2), (-3, H / 2)], [0, 3, 4, 4, 3, 0], True, hi, arc=None if hi else 1); rows = []
    for e, v in sec:
        z = t1 + (v / H + .5) * (t0 - t1); th = a - math.pi / 2; c, s = np.cos(th), np.sin(th); k = (np.abs(c) ** 2.3 + np.abs(s) ** 2.3) ** (-1 / 2.3); r = 137 + e; rb = 106 + e; rows.append(np.stack([(125 + e) * c * k, np.where(s < 0, r, rb) * s * k, z], -1))
    return outward(skin(np.array(rows), wu=True))
b = pair(belt); b[0].push(nick(41, 1.8)); add("belt", b, "trim", "hips", res=1.0)
def onbelt(a, z, e=9):
    th = a - math.pi / 2; c, s = math.cos(th), math.sin(th); k = (abs(c) ** 2.3 + abs(s) ** 2.3) ** (-1 / 2.3); return np.array([(125 + e) * c * k, ((137 if s < 0 else 106) + e) * s * k, z]), unit((c, s, 0))
add("belt_rivets", group([rivet(*onbelt(a, Z(r)), 8.5) for a, r in ((0, 540), (.72, 520), (-.72, 520), (1.32, 511), (-1.32, 511))]), "trim", "hips")
def link(w, hh, bar, R, at, round_=.35):
    """A big square chain link."""
    pth = outline([(-w, -hh), (w, -hh), (w, hh), (-w, hh)], min(w, hh) * round_ * 2, True, True, arc=6); pth = np.c_[pth, np.zeros(len(pth))]; low = outline([(-w, -hh), (w, -hh), (w, hh), (-w, hh)], min(w, hh) * round_ * 2, True, False, arc=5); low = np.c_[low, np.zeros(len(low))]
    s = [(-bar, -bar * .8), (bar, -bar * .8), (bar, bar * .8), (-bar, bar * .8)]
    a = sweep(pth, s, bar * .38, up=(0, 0, 1), closed=True, smooth_=False)[0]; b = sweep(low, s, bar * .38, up=(0, 0, 1), closed=True, smooth_=False, arc=1)[1]; a.push(nick(51, 1.4, 10)); return moved((a, b), R, at)
def clasp(at, R, w=13, hh=33, d=9):
    """Two bent straps that hold the link."""
    o = []
    for sg in (1, -1): o.append(moved(sweep([(0, sg * (hh - 17), -6), (0, sg * (hh - 16), 8), (0, sg * (hh - 8), 13), (0, sg * (hh + 5), 11), (0, sg * (hh + 9), -4)], [(-w, -2.5), (w, -2.5), (w, 2.5), (-w, 2.5)], 1.6, up=lambda p: unit(np.cross(unit(np.gradient(p, axis=0)), [1., 0, 0])), lo=12, arc=1), R, at))
    return group(o)
f = unit((0, -.86, .52)); RF = frame(f, (0, 0, 1)); FB = np.array(P(290, 361, 590)); add("buckle_f", link(36, 25, 9.5, RF, FB, .26), "trim", "chest", res=1.15); add("clasp_f", clasp(FB, RF, 13.5, 21 + 6), "trim", "chest"); add("buckle_f_pad", moved(block((60, 44, 8), 3), RF, FB - f * 9), "dark", "chest", res=.4)
f = unit((0, .80, .60)); RB = frame(f, (0, 0, 1)); BB = np.array(P(290, 336, 838)); add("buckle_b", link(37, 31, 10, RB, BB, .26), "trim", "chest", res=1.25); add("clasp_b", clasp(BB, RB, 13.5, 33), "trim", "chest", res=1.2); add("buckle_b_pad", moved(block((64, 58, 10), 3), RB, BB - f * 10), "dark", "chest", res=.5)
two("side_loop", link(15, 23, 5.5, frame(unit((.75, .65, 0)), (0, 0, 1)), P(398, 510, 796)), "trim", "hips")

# ------------------------------------------------------------------ shoulders
def pad(u, v):
    """u: front to back, v: from the neck out and down."""
    f_ = (u - .5) * 2; ph = f_ * math.radians(88) * (1 - .20 * smooth(.55, 1, v) * np.abs(f_) ** 2); x0 = 70 + 22 * np.abs(f_) ** 2.2; x1 = 163 - 32 * np.abs(f_) ** 2.4; t = v; x = x0 + (x1 - x0) * np.sin(t * math.pi / 2) ** .92
    k = np.clip((x - 58) / 113, 0, 1); rho = 82 * np.sqrt(np.maximum(1 - k ** 2.3, .0)) * .95 + 6; rho = rho * (1 + .05 * np.cos(ph) ** 2)
    return np.stack([x, Y(716) + rho * np.sin(ph) * .92, 384 + rho * np.cos(ph)], -1)
pd = shell(pad, 11, 8, 6, hi_n=(170, 110))
pd[0].push(lambda V, N: -(2.6 * g3(V, (112, -30, 455), (7, 9, 9)) + 2.4 * g3(V, (128, 38, 448), (10, 8, 8)) + 2 * g3(V, (96, 58, 446), (9, 6, 7))) - 2.0 * g3(V, (134, -12, 430), (8, 8, 7)) + .7 * (pt.noise(V, 40, 61, 1) - .5)); two("pad", pd, "bronze", "pad_l", res=1.15, sheet=50)
rm = [pad(np.array(u), np.array(v)) + 3.2 * unit((pad(np.array(u), np.array(v)) - [70, Y(716), 384]) * [.75, 1, 1]) for u, v in [(t, 0) for t in np.linspace(0, 1, 13)] + [(1, t) for t in (.35, .7)] + [(t, 1) for t in np.linspace(1, 0, 15)] + [(0, t) for t in (.7, .35)]]
rmn = lambda p: unit((p - [70, Y(716), 384]) * [.75, 1, 1])
rr = sweep(rm, [(-10.5, -8), (10.5, -8), (10.5, 4.5), (7.5, 8), (-7.5, 8), (-10.5, 4.5)], [1, 1, 2, 2.2, 2.2, 2], up=rmn, closed=True, lo=30, arc=1); rr[0].push(nick(62, 1.5, 11)); two("pad_rim", rr, "trim", "pad_l", res=1.1)

# ------------------------------------------------------------------ arms
S_, E_, W_ = np.array(J["sho_l"], float), np.array(J["elb_l"], float), np.array(J["wri_l"], float)
arm = limb([S_ - [14, 0, -10], S_ + (E_ - S_) * .35 + [6, 0, 5], E_ + [2, 0, 3], E_ + (W_ - E_) * .45], [(52, 48), (53, 52), (47, 47), (40, 40)], lo=9, seg=12, sect_n=2.15)
ad = unit(W_ - S_)
def rolls(V, N):
    t = (V - S_) @ ad; w = pt.noise(V, 70, 71, 1) * 10; q = t + w - 5 + .20 * V[:, 1]; k = lambda c, s: np.exp(-((q - c) / s) ** 2)
    return 4.6 * k(70, 9) + 4.0 * k(47, 9) + 2.6 * k(23, 9) - 2.6 * k(58.5, 3.0) - 2.2 * k(35, 3.0) - 1.4 * k(10, 3.4)
arm[0].push(rolls); two("sleeve", arm, "coat", blend("uarm_l", "farm_l", E_, W_ - S_, 26), res=.85)
CU = E_ + (W_ - E_) * .55; cd = unit(W_ - E_ + [2, 0, 0])
cu = turned([(34, -15), (45, -16), (49, -13), (49, -7), (46.5, -5), (46.5, 7), (49.5, 9), (49.5, 15), (45, 18), (34, 17)], [1, 2.5, 2, 2, 1, 1, 2, 2, 2.5, 1], CU, cd, seg=20, ring=True, arc=1); cu[0].push(nick(75, 1.7, 12)); two("cuff", cu, "trim", "farm_l", res=1.05)
# the glove: a big leather hand, fingers half curled
H0 = W_ + unit(W_ - E_) * 6; hd = unit((.16, -.05, -1.0)); hs = unit(np.cross(hd, (0, 1, 0))); fr = np.array([0., -1, 0])          # hs points at the body or away; front = -y
c = Clay(9); HS_ = 1.17; c.line([CU + cd * 8, H0 - [2, 0, 4]], [32, 29]); c.ball(H0 + hd * 33 + [2, 0, 0], (28, 38, 38), k=14)
kn = [H0 + hd * 50 + fr * d + [6, 0, 0] for d in (28, 9.5, -10, -28.5)]
hand_split = H0 + hd * 47
for i, k0 in enumerate(kn):
    L = (28, 32, 31, 25)[i]; p1 = k0 + hd * L * .75 + [3, 0, 0]; p2 = p1 + hd * L * .62 + [-10, 0, 0]; p3 = p2 + hd * L * .10 + [-17, 0, 0]; c.line([k0, p1], [14.2, 13.2], k=6); c.line([p1, p2, p3], [13.2, 12.4, 11], k=4)
th0 = H0 + hd * 18 + fr * 28 + [-6, 0, 0]; c.line([th0, th0 + hd * 20 + fr * 13 + [-6, 0, 0], th0 + hd * 40 + fr * 13 + [-10, 0, 0]], [15, 14, 12], k=10)
gl = clay(c, 760, 2.2)
gl[0].push(lambda V, N: -1.6 * np.exp(-(((V - H0) @ hd - 2) / 2.2) ** 2) - .6 * np.exp(-(((V - H0) @ hd + 8) / 3.0) ** 2) + 2.0 * np.exp(-(((V - H0) @ hd - 47) / 5) ** 2) * ((V - H0) @ hs * 0 + 1) - 1.6 * np.exp(-(((V - H0) @ hd - 39) / 2.0) ** 2) + .5 * (pt.noise(V, 24, 76, 1) - .5))
two("glove", gl, "glove", lambda V: (lambda w, u: [("farm_l", (1 - w)), ("hand_l", w * (1 - u)), ("fing_l", w * u)])(smooth(-6, 8, (V - W_) @ hd), smooth(-5, 9, (V - hand_split) @ hd)), res=1.0)

# ------------------------------------------------------------------ legs
two("leg", limb([(74, 4, 215), (80, 4, 160), (88, 4, 108), (89, 6, 92)], [(52, 52), (52, 54), (42, 44), (37, 38)], lo=7, seg=11), "coat", blend("thigh_l", "shin_l", (88, 0, 122), (0, 0, -1), 22), res=.45)
bt = turned([(0, -9), (52, -9), (56, -6), (56, 6), (52.5, 9), (46, 9), (43, 4), (0, 3)], [0, 2, 2, 2.5, 2, 2, 1, 0], (91, 19, 101), (0, 0, 1), seg=20, squash=(1.0, 1.22), arc=1); bt[0].push(nick(82, 1.0, 14)); two("boot_top", bt, "trim2", "shin_l", res=.95)
# one smooth boot: a shaft, a round toe cap, an instep plate and a heel plate, cut apart by clean seams
c = Clay(16); c.box((91, 19, 90), (47, 57, 76), 45); c.ball((98, -46, 28), (56, 52, 43)); c.box((97, 26, 40), (50, 60, 30), 28); c.also(lambda V, d: np.maximum(d, np.maximum(16 - V[:, 2], V[:, 2] - 98)))
ft = clay(c, 760, 2.0, 1)
PLATES = [[(-46, 72), (-31, 63), (-21, 54), (-13, 40), (-9, 22)], [(-44, 73), (-12, 66), (11, 57), (24, 42), (29, 22)], [(4, 61), (40, 61), (92, 62)], [(50, 60), (43, 44), (37, 22)], [(32, 104), (32, 61)]]
def bootplates(V):
    """Distance to the nearest seam between the plates, drawn on the side view of the sheet."""
    q = np.c_[V[:, 1:], np.zeros(len(V))]; return np.min([pt.line_dist(q, [(*p, 0) for p in (curve(l, 3) if len(l) > 2 else l)])[0] for l in PLATES], 0)
def seams(V, N):
    d = bootplates(V); return -3.2 * np.exp(-(d / 2.1) ** 2) + .8 * smooth(2, 7, d) - 2.4 * g3(V, (62, -70, 52), (8, 9, 6)) - 1.8 * g3(V, (138, 30, 46), (8, 9, 9)) + .7 * (pt.noise(V, 34, 83, 1) - .5)
ft[0].push(seams)
def bootbone(V):
    w = smooth(52, 74, V[:, 2]); u = smooth(-14, 14, (V - [98, -40, 20]) @ np.array([0, -1., 0])); return [("shin_l", w), ("foot_l", (1 - w) * (1 - u)), ("toe_l", (1 - w) * u)]
two("foot", ft, "boot", bootbone, res=1.05)
def sole(hi):
    n = 260 if hi else 22; a = np.arange(n) / n * math.tau; c_, s_ = np.cos(a), np.sin(a); k = (np.abs(c_) ** 2.7 + np.abs(s_) ** 2.7) ** (-1 / 2.7); rows = []
    for e, z in outline([(-60, 0), (-2.5, 0), (0, 3), (0, 20), (-1, 23), (-4, 26), (-60, 26)], [0, 2, 2, 1.5, 1.5, 2, 0], False, hi, arc=None if hi else 1): rows.append(np.stack([98 + (66 + e) * c_ * k * (1 + .04 * s_ * -1), -5 + (95 + e) * s_ * k, np.full(n, z)], -1))
    return outward(skin(np.array(rows), cap=(True, True)))
so = pair(sole); so[0].push(lambda V, N: -3.4 * smooth(.80, .90, pt.noise(V * [1, 1, .4], 20, 84, 1)) * smooth(16, 26, np.abs(V[:, 2] - 13) + 13) + .5 * (pt.noise(V, 30, 85, 1) - .5)); two("sole", so, "boot", blend("foot_l", "toe_l", (98, -40, 20), (0, -1, 0), 14), res=.8)

# ------------------------------------------------------------------ the bell
BA = math.radians(29); AX = unit((0, math.sin(BA), -math.cos(BA))); MO = np.array(P(290, 553, 886)); L_ = 192; CRN = MO - AX * L_; UPB = np.array([0, math.cos(BA), math.sin(BA)])
bpf = [(a * .955, b) for a, b in [(0, 0), (34, 1), (62, 11), (80, 30), (90, 58), (98, 90), (105, 118), (109, 121), (109, 129), (107, 132), (116, 152), (130, 174), (140, 186), (140, 196), (134, 199), (126, 194), (112, 172), (98, 140), (84, 80), (60, 30), (0, 22)]]
bl = turned(bpf, [0, 14, 14, 16, 30, 30, 1, 2, 2, 2, 20, 20, 4, 4, 3, 4, 20, 40, 40, 20, 0], CRN, AX, UPB, seg=46, squash=(1, .74), arc=3)
def bellpt(x, r):
    """The place on the bell's back you see at sheet place x, r in the back view."""
    return np.array([-(x - 1207), 0, Z(r)])
crack = [(1207, 368), (1203, 392), (1214, 417), (1207, 432), (1203, 450), (1181, 453), (1167, 474), (1163, 497), (1150, 512), (1148, 530)]; branch = [(1214, 417), (1228, 418), (1242, 412)]; branch2 = [(1203, 450), (1212, 452)]
def crackdist(V):
    Q = np.stack([-(V[:, 0]) + 1207, 766 - V[:, 2], np.zeros(len(V))], 1); w = np.stack([pt.noise(V, 9, 91, 2), pt.noise(V, 9, 95, 2)], 1) - .5; Q[:, :2] += w * 7
    f3 = lambda c_: np.array([(a, b, 0) for a, b in c_], float); d, s = pt.line_dist(Q, f3(crack)); w1 = 1.7 * (1 - .35 * s) + .8 * np.sin(s * 40); d2, s2 = pt.line_dist(Q, f3(branch)); d3, s3 = pt.line_dist(Q, f3(branch2)); e = np.minimum(d - w1, np.minimum(d2 - 1.6 * (1 - s2), d3 - 1.4 * (1 - s3))); return np.where(V[:, 1] > 60, e, 99)
def bellsculpt(V, N):
    out = (N @ -AX > -.6) & ((((V - CRN) - np.outer((V - CRN) @ AX, AX)) * N).sum(1) > 0); d = crackdist(V)
    lip = smooth(178, 196, (V - CRN) @ AX) * 1.6 * smooth(.68, .9, pt.noise(V, 22, 93)); hollow = 2.4 * g3(V, bellpt(1290, 440) + [0, 150, 0], (12, 60, 14)) + 2.2 * g3(V, bellpt(1130, 420) + [0, 150, 0], (10, 60, 12))
    return np.where(out, -3.0 * smooth(1.2, -1.2, d) + .3 * smooth(5, 1.5, d) * smooth(-.5, 1.5, d) - hollow + .9 * (pt.noise(V, 55, 92, 1) - .5), 0) - lip
bl[0].push(bellsculpt); # the inside is unwrapped by itself, so its paint never lands on the lip
_c = bl[1].V[bl[1].F].mean(1) - CRN; _n = unit(np.cross(bl[1].V[bl[1].F[:, 1]] - bl[1].V[bl[1].F[:, 0]], bl[1].V[bl[1].F[:, 2]] - bl[1].V[bl[1].F[:, 0]])); _in = (_n * unit(_c - np.outer(_c @ AX, AX))).sum(1) < -.35; _in |= (_c @ AX < 60) & (_n @ AX > .3)
def _take(m, q): u, i = np.unique(m.F[q], return_inverse=True); return Mesh(m.V[u], i.reshape(-1, 3))
add("bell", (bl[0], _take(bl[1], ~_in)), "bell", "bell", res=1.35, reach=5); add("bell_in", (bl[0], _take(bl[1], _in)), "bell", "bell", res=.8, reach=5, noao=True)
KC = MO + AX * 4 + UPB * 6; ck = turned([(0, -40), (36 * .72, -30), (40, -8), (40, 8), (26, 34), (0, 40)], [0, 22, 20, 20, 22, 0], KC, AX, UPB, seg=20, arc=3); ck[0].push(lambda V, N: 1.4 * (pt.noise(V, 26, 97) - .5) - 1.8 * g3(V, KC + UPB * 38, (9, 14, 9))); add("clapper", ck, "bell", "clap", res=1.0); add("clap_rod", turned([(0, -150), (11, -150), (11, -30), (0, -30)], [0, 3, 3, 0], KC, AX, UPB, seg=8, arc=1), "dark", "clap", res=.5)

# ------------------------------------------------------------------ ropes
two("strap_b", sweep([P(330, 338, 838), P(350, 332, 822), P(360, 328, 806), P(366, 330, 784)], strap, tr, up=lambda p: unit(p * [.5, 1, 0] + [0, 0, 60]), lo=5, arc=1), "trim", "chest")
if 0: two("rope_top", rope([P(326, 352, 604), P(345, 322, 634), P(357, 296, 668), P(360, 286, 704), P(357, 293, 748), P(346, 315, 790), P(330, 345, 826)], 12.5, 4.2, lo_edge=17), "rope", "chest", res=.9)
two("rope_bell", rope([P(330, 352, 836), P(350, 362, 856), P(374, 384, 862), P(396, 418, 850), P(408, 455, 832), P(410, 488, 816)], 12.5, 3.6, lo_edge=17), "rope", "chest", res=1.0)
two("knot", group([rope([P(424, 470, 822), P(408, 462, 834), P(396, 474, 840), P(406, 488, 836), P(422, 486, 826)], 10.5, 1.6, closed=True, lo_edge=16), rope([P(414, 484, 832), P(416, 500, 834), P(410, 516, 832)], 10, .8, lo_edge=16)]), "rope", "chest", res=.8)

# ------------------------------------------------------------------ skeleton and own paints
SCALE = 2.0 / 576
_b = [("root", None, (0, 0, 0)), ("hips", "root", J["hips"]), ("chest", "hips", J["chest"]), ("head", "chest", J["head"])]
for s_, m_ in (("l", 1), ("r", -1)):
    k = lambda n: tuple(np.array(J[n + "_l"], float) * [m_, 1, 1])
    _b += [("pad_" + s_, "chest", (m_ * 72, 14, 420)), ("uarm_" + s_, "chest", k("sho")), ("farm_" + s_, "uarm_" + s_, k("elb")), ("hand_" + s_, "farm_" + s_, k("wri")), ("fing_" + s_, "hand_" + s_, tuple(hand_split * [m_, 1, 1]))]
    _b += [("thigh_" + s_, "hips", k("hip")), ("shin_" + s_, "thigh_" + s_, k("kne")), ("foot_" + s_, "shin_" + s_, k("ank")), ("toe_" + s_, "foot_" + s_, k("toe"))]
_b += [("bell", "chest", tuple(BB + [0, 0, -20])), ("clap", "bell", tuple(KC - AX * 150))]
for n, a in zip(("sk_fl", "sk_l", "sk_bl", "sk_br", "sk_r", "sk_fr"), (28, 90, 150, -150, -90, -28)): _b.append((n, "hips", (118 * math.sin(math.radians(a)), -100 * math.cos(math.radians(a)), Z(535))))
_b.append(("gun", "farm_r", tuple((E_ + (W_ - E_) * .25) * [-1, 1, 1])))
_i = {b[0]: i for i, b in enumerate(_b)}; BONES = [(n, _i[p] if p else -1, at) for n, p, at in _b]
import mats
def bellpaint(t):
    c, h, g, e, m = mats.MATS["bell"](t); d = crackdist(t.p); inside = (((t.p - CRN) - np.outer((t.p - CRN) @ AX, AX)) * t.n).sum(1) < 0
    ax = (t.p - CRN) @ AX; c = c * (.86 + .22 * mats.smooth(20, 190, ax))[:, None]; lp = mats.smooth(182, 189, ax) * mats.smooth(.25, .6, t.ao); c = mats.mix(c, np.array([246., 158, 80]), lp * .60); c = mats.mix(c, np.array([240., 150, 76]), np.exp(-((ax - 118) / 3.2) ** 2) * .55); c = mats.mix(c, c * .45, np.exp(-((ax - 125.5) / 2.6) ** 2) * .8); base = np.array([168., 94, 48]); c = mats.mix(c, base * (.9 + .15 * t.n[:, 2:]), mats.smooth(7, 3, d)); c = mats.mix(c, np.array([255., 186, 108]), mats.smooth(3.4, 2.0, d) * mats.smooth(1.1, 1.8, d) * (d < 50) * .45); c = mats.mix(c, np.array([30., 12, 7]), mats.smooth(1.9, .8, d)); c = mats.mix(c, c * .24, inside * 1.0); return c, h, g * np.where(inside, .3, 1) * mats.smooth(-1, 2, d), e, m
def breastpaint(t):
    c, h, g, e, m = mats.MATS["bronze"](t); v = (t.p - np.array([X(332), -126, Z(446)])) * [1, .4, 1.05]; d = np.linalg.norm(v, axis=1) + 5 * (pt.noise(t.p, 16, 21) - .5); f = t.n[:, 1] < 0
    inn = mats.smooth(30, 16, d) * f; up = v[:, 2] * .8 + v[:, 0] * -.6; c = mats.mix(c, c * .34, inn * mats.smooth(-10, 14, up)); c = mats.mix(c, np.array([232., 142, 72]), inn * mats.smooth(-4, -22, up) * .55); c = mats.mix(c, np.array([255., 176, 98]), np.exp(-((d - 31) / 2.6) ** 2) * mats.smooth(4, -14, up) * f * .75); return c, h, g, e, m
def skirtpaint(t):
    c, h, g, e, m = mats.MATS["coat"](t); a, z, v = flapat(t.p); edge = np.minimum(z, np.minimum(a, 1 - a) * 400); out = mats.smooth(-.1, .3, (t.p[:, 0] * t.n[:, 0] + t.p[:, 1] * t.n[:, 1]) / np.hypot(t.p[:, 0], t.p[:, 1]))
    for c_, w_, d_ in CUTS: q = (a - c_ - .012 * np.sin(v * 5)); c = mats.mix(c, c * .52, np.exp(-(q / (.008 + .014 * v)) ** 2) * mats.smooth(.25, .95, v) * .85); c = mats.mix(c, np.array([88., 80, 106]), np.exp(-((np.abs(q) - .036) / .017) ** 2) * mats.smooth(.30, 1, v) * .28)
    c = mats.mix(c, c * .45, np.exp(-((edge - 13.5) / 1.7) ** 2) * out * .8); c = mats.mix(c, np.array([98., 87, 106]), mats.smooth(3.2, .8, edge) * out * .40); s = np.where(z < np.minimum(a, 1 - a) * 400, a * 480, t.p[:, 2]); dash = mats.smooth(.30, .20, np.abs((s / 13) % 1 - .5)); c = mats.mix(c, np.array([128., 112, 124]), dash * np.exp(-((edge - 8.5) / 1.2) ** 2) * out * .35); return c, h, g, e, m
def solepaint(t):
    c, h, g, e, m = mats.MATS["boot"](t); z = t.p[:, 2]; w = pt.noise(t.p, 12, 5, 2) * 3; c = mats.mix(c, np.array([240., 150, 76]), mats.smooth(17, 21, z + w * .6) * mats.smooth(.2, .5, t.ao) * .42); c = mats.mix(c, c * .5, mats.smooth(9, 2, z + w)); return c, h, g, e, m
PAINT = {"sole_l": solepaint, "sole_r": solepaint, "skirt_l": skirtpaint, "skirt_r": skirtpaint, "breast": breastpaint, "bell": bellpaint, "bell_in": bellpaint, "visor_glass": lambda t: mats.glass(t, VC, VD, 26)}

def CLIPS():
    import bellkeeper_moves as m; return m.clips(BONES)

if __name__ == "__main__":
    import look
    B = ((-250, -180, 0), (250, 260, 580)); look.sheet(parts, ["f", "l", "b"], "/root/w/tmp/hk1.png", box=B, px=640); look.sheet(parts, ["fq", "g", "bl"], "/root/w/tmp/hk2.png", box=B, px=640)
