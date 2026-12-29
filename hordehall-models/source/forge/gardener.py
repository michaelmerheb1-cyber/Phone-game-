"""The big gardener, sheet 22. Third hall: a mossy coat on legs with a cracked pot for a hat and shears for hands."""
import numpy as np, math, time
_T = time.time()
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from shapes import *
import shapes as sh
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, line_dist
from crowdkit import *
SCALE = 6.0 / 728; FAR = 2150; TEX = 2048; GLOSS = 1024; F = -math.pi / 2; FEET = 855


class Srf:
    """An oval body as a function: place and direction for a height and an angle."""
    def __init__(s, rows, n=2.0): q = np.array(sorted(rows), float); s.f = [PchipInterpolator(q[:, 0], q[:, i], extrapolate=True) for i in range(1, 5)]; s.n = n
    def at(s, z, a):
        z, a = np.broadcast_arrays(np.asarray(z, float), np.asarray(a, float)); x0, x1, y0, y1 = (g(z) for g in s.f); c, q = np.cos(a), np.sin(a); k = (np.abs(c) ** s.n + np.abs(q) ** s.n) ** (-1 / s.n); return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * c * k, (y0 + y1) / 2 + (y1 - y0) / 2 * q * k, z], -1)
    def out(s, z, a, o): p = s.at(z, a); n = unit(np.cross(s.at(z, np.asarray(a) + .01) - p, s.at(np.asarray(z) + 1., a) - p)); return p + n * np.asarray(o)[..., None] if np.ndim(o) else p + n * o
    def ang(s, x, z, front=True):
        z, x = np.broadcast_arrays(np.asarray(z, float), np.asarray(x, float)); x0, x1, *_ = (g(z) for g in s.f); q = np.clip((x - (x0 + x1) / 2) / ((x1 - x0) / 2), -.9999, .9999); a = np.arctan2((1 - np.abs(q) ** s.n) ** (1 / s.n), q); a = -a if front else a; return float(a) if a.ndim == 0 else a
def plate(srf, fx, fz, nu, nv, thick, o, front=True, hi_n=(70, 70)):
    """A piece of cloth lying on a body: x = fx(u, v), z = fz(u, v), o = how far off the body, a number or fn(u, v)."""
    def fn(u, v): z = fz(u, v); a = srf.ang(fx(u, v), z, front); return srf.out(z, a, o(u, v) if callable(o) else o)
    return shell(fn, nu, nv, thick, hi_n)

# ---- coat
T0 = [(326, -117, 117, -137, 107), (345, -122, 122, -141, 112), (400, -130, 130, -142, 118), (450, -142, 142, -136, 122), (490, -146, 146, -124, 118), (520, -126, 126, -108, 108), (545, -92, 92, -84, 92), (560, -66, 66, -62, 72)]
TS = Srf(T0, 2.3); torso = bodyform(T0, seg=24, lo_rows=9, n=2.3, hseg=460)
K0 = [(118, -187, 187, -160, 174), (180, -168, 168, -155, 153), (250, -146, 146, -148, 131), (300, -128, 128, -143, 116), (336, -121, 121, -139, 111)]
KS = Srf(K0); hemf = lambda a: 5 * np.cos((a - F) * 2) + 3 * np.sin(a * 5 + 1); gap = lambda v: .001 + 0 * v      # closed: the front edge lies over the seam
folds = lambda a, z: smooth(320, 150, z) * (.016 * np.sin(a * 9 + .6) + .010 * np.sin(a * 5 + 2))
skirt = drape(K0, hemf, 34, 6, 12, lambda v: F + gap(v), lambda v: F + math.tau - gap(v), folds, hi_n=(620, 150))
under = bodyform([(124, -146, 146, -122, 126), (200, -138, 138, -122, 118), (330, -112, 112, -128, 100)], seg=14, lo_rows=3, n=2.2)
belt = hoop(torso, 316, 370, 9, 26, r=5); 
def loop(x, front): a = TS.ang(x, 343., front); return sweep([TS.out(z, a, o) for z, o in ((304, 6), (312, 14), (343, 15), (374, 14), (383, 6))], [(-15, -4), (15, -4), (15, 4), (-15, 4)], 3, TS.out(343., a, 1) - TS.at(343., a), lo=5, arc=0)
loops = group([loop(-90, True), loop(88, True), loop(-88, False), loop(88, False)])
BY = TS.at(343., F)[1] - 14; buckle = group([sweep([(sx * (39 - c1), BY, 343 + sz * (36 - c2)) for sx, sz, c1, c2 in ((-1, -1, 0, 11), (-1, -1, 4, 4), (-1, -1, 11, 0), (1, -1, 11, 0), (1, -1, 4, 4), (1, -1, 0, 11), (1, 1, 0, 11), (1, 1, 4, 4), (1, 1, 11, 0), (-1, 1, 11, 0), (-1, 1, 4, 4), (-1, 1, 0, 11))], [(-10, -8), (10, -8), (10, 8), (-10, 8)], 4, (0, -1, 0), closed=True, smooth_=False, arc=0), limb([(-36, BY - 5, 344), (-14, BY - 11, 344), (4, BY - 8, 343)], [6, 7, 5], lo=3, seg=6)])
fedge = sweep([KS.out(float(z), KS.ang(x, z), 13) for x, z in ((-2, 318), (-1, 270), (0, 220), (0, 170), (0, 124))], [(-13, -6), (13, -6), (13, 6), (-13, 6)], 4, (0, -1, 0), lo=6, arc=0)
# front: storm flaps, collar, the overlapping edge
def sflap(s):
    return plate(TS, lambda u, v: s * (40 + 98 * u - 0 * v), lambda u, v: 512 + (408 + 38 * np.clip(np.abs(2 * u - 1), 0, 1) ** 5 + 14 * u - 512) * v, 7, 6, 9, 11)
SF = [sflap(1), sflap(-1)]
bflap = plate(TS, lambda u, v: (2 * u - 1) * (120 + 4 * v), lambda u, v: 520 + (394 + 30 * np.abs(2 * u - 1) ** 9 - 520) * v, 14, 5, 9, 11, False, (150, 80))
def lapel(s):
    ins = [(62, 556), (52, 520), (30, 482), (2, 446)]; out_ = [(118, 536), (124, 508), (70, 500), (8, 440)]
    def c(p, u): q = np.array(p, float); t = np.linspace(0, 1, len(q)); return np.interp(u, t, q[:, 0]), np.interp(u, t, q[:, 1])
    def fn(u, v): a, b = c(ins, u), c(out_, u); x = a[0] * (1 - v) + b[0] * v; z = a[1] * (1 - v) + b[1] * v; z = np.minimum(z, 556); return TS.out(z, TS.ang(s * x, z), 20 - 5 * v + 6 * np.sin(v * math.pi))
    return shell(fn, 9, 4, 9, (110, 60))
LP = [lapel(1), lapel(-1)]
edge_ = sweep([TS.out(z, TS.ang(x, z), 4) for x, z in ((4, 450), (-2, 420), (-4, 390), (-4, 362))], [(-9, -5), (9, -5), (9, 5), (-9, 5)], 4, (0, -1, 0), lo=5, arc=0)
def btn(p, d, r=13): return turned([(r + 5, -4), (r + 5, 2), (r + 1, 4), (r, 8), (r * .6, 12), (0, 13)], [0, 2, 2, 3, 5, 0], p, d, seg=10, arc=0)
def on_(srf, x, z, o, front=True): a = srf.ang(x, z, front); p = srf.out(float(z), a, o); return p, unit(srf.out(float(z), a, o + 5) - p)
btns = group([btn(*on_(TS, s * 67, 434, 11)) for s in (1, -1)] + [btn(*on_(TS, s * 90, 422, 11, False)) for s in (1, -1)] + [btn(*on_(KS, s * 105, 243, 20), 11) for s in (1, -1)])
def pocket(s):
    p = plate(KS, lambda u, v: s * (52 + 96 * u + 8 * v * (2 * u - 1)), lambda u, v: 288 + (180 + 16 * np.abs(2 * u - 1) ** 7 - 288) * v, 6, 5, 10, lambda u, v: 10 + 5 * np.sin(u * math.pi) * smooth(0, .6, v)); q = plate(KS, lambda u, v: s * (46 + 107 * u), lambda u, v: 300 + (232 + 42 * np.abs(2 * u - 1) ** 1.25 - 300) * v, 8, 4, 8, 17); return group([p, q])
pockets = [pocket(1), pocket(-1)]
# ---- sleeves, cuffs, shears
sleeveL = limb([(112, 8, 498), (156, 6, 450), (180, 4, 396), (191, 3, 350)], [(54, 74), (58, 80), (54, 76), (48, 68)], lo=8, seg=16, round_=(True, False))
CD = unit(np.array([.30, 0, -1])); CC = np.array([192., 3, 358]); cuffL = turned([(60, -42), (80, -45), (86, -39), (86, -28), (81, -21), (81, 20), (86, 27), (87, 39), (81, 45), (60, 44)], [0, 4, 5, 5, 6, 6, 5, 5, 4, 0], CC, CD, seg=18, squash=(.80, 1), arc=0); plugL = turned([(80, 14), (76, 40), (66, 56), (44, 68), (0, 73)], [0, 8, 10, 12, 0], CC, CD, seg=14, squash=(.80, 1), arc=0)      # a stuffed glove fills the cuff
SD = unit(np.array([.18, -.02, -1])); SB = np.array([219., -8, 289]) + SD * 42; SN = np.array([.62, -.78, 0]); SN = unit(SN - SD * (SN @ SD)); SX = np.cross(SD, SN)
OUTR = [(-30, 22), (-24, 27), (-20, 31), (0, 36), (24, 52), (52, 71), (84, 78), (120, 70), (154, 50), (186, 24), (212, 3)]; INNR = [(-30, -12), (-24, -14), (-20, -14), (0, -14), (18, -13), (30, -9), (60, -3), (100, 0), (150, 0), (190, 0), (212, 0)]
def blade(sg, off):
    fo, fi = PchipInterpolator(*np.array(OUTR).T), PchipInterpolator(*np.array(INNR).T); H_ = [h for h, _ in OUTR]
    def one(hi):
        h = np.linspace(-30, 212, 170) if hi else np.array([-30, -14, 8, 30, 58, 90, 124, 158, 188, 212.]); rows = []
        for q in h:
            o, i = float(fo(q)), float(fi(q)); w = max(o - i, 1.); T = 7.5 * min(1, (216 - q) / 60) + .6; bev = min(15, w * .42) * smooth(-10, 40, q); sec = [(i, T), (i + min(5, w * .2), T * 1.05), (o - bev - 1, T * 1.1), (o, 1.4 + 6 * (1 - smooth(-10, 40, q))), (o, -1.4 - 6 * (1 - smooth(-10, 40, q))), (o - bev - 1, -T * 1.1), (i + min(5, w * .2), -T * 1.05), (i, -T)]
            if hi: s_ = np.array(sec + [sec[0]]); s_ = np.concatenate([a + (b - a) * np.linspace(0, 1, 16, endpoint=False)[:, None] for a, b in zip(s_[:-1], s_[1:])])
            else: s_ = np.array(sec)
            rows.append(SB + SD * q + SX * (sg * s_[:, :1]) + SN * (s_[:, 1:] + off))
        return outward(skin(np.array(rows), cap=(True, True)))
    return pair(one)
bladeA, bladeB = blade(1, 7.5), blade(-1, -7.5)
def handle(sg, off):      # worn wood, crossed over at the bolt and held deep in the glove
    P = [SB + SD * h + SX * (-sg * x) + SN * off for h, x in ((-104, 40), (-72, 33), (-40, 19), (-12, 3))]; return limb(P, [15, 17, 16, 13], lo=4, seg=8)
def ferrule(sg, off): return limb([SB + SD * h + SX * (-sg * x) + SN * off for h, x in ((-38, 18), (-22, 9))], [19, 18], lo=2, seg=8)
hdA, hdB = handle(1, 7.5), handle(-1, -7.5); feA, feB = ferrule(1, 7.5), ferrule(-1, -7.5)
bolt = group([turned([(28, 0), (28, 8), (24, 12), (17, 12)], [0, 3, 3, 0], SB + SN * 14, SN, (0, 0, 1), seg=16, arc=0), turned([(17, 6), (17, 16), (11, 21), (0, 23)], [0, 3, 6, 0], SB + SN * 14, SN, (0, 0, 1), seg=12, arc=0), turned([(26, 0), (26, 7), (16, 14), (0, 15)], [0, 3, 6, 0], SB - SN * 14, -SN, (0, 0, 1), seg=12, arc=0)])
# ---- legs
LX = 107.
def boot():
    c = Clay(9).ball((LX, -48, 54), (78, 80, 51)).cap((LX, 12, 52), (LX, 8, 96), 72, 66, k=16); c.box((LX, -100, 0), (200, 200, 30), 2, cut=True, k=0); return clay(c, 420, 2.4, 1)
sole = bodyform([(0, LX - 80, LX + 80, -130, 76), (3, LX - 84, LX + 84, -134, 80), (18, LX - 84, LX + 84, -134, 80), (33, LX - 84, LX + 84, -134, 80), (37, LX - 80, LX + 80, -130, 76)], seg=20, n=2.7)
trs = turned([(62, 90), (74, 92), (77, 100), (74, 108), (71, 112), (74, 122), (70, 132), (60, 190), (0, 192)], [0, 3, 4, 3, 3, 4, 4, 0, 0], (LX, 6, 0), seg=14, arc=0)
# ---- head: pot, dark face, scarf
HA = unit(np.array([0, .23, 1.])); HC = np.array([0, -24., 571]); pot = turned([(84, 30), (126, -6), (136, -8), (142, 0), (141, 12), (135, 22), (108, 46), (99, 56), (99, 62), (90, 66), (65, 141), (59, 146), (0, 147)], [0, 4, 4, 6, 6, 6, 7, 3, 3, 4, 5, 4, 0], HC, HA, seg=24, arc=0); potin = turned([(136, -7), (90, 28), (0, 44)], [0, 6, 0], HC, HA, seg=16, arc=0)
face = clay(Clay(10).ball((0, -20, 572), (80, 74, 50)).ball((0, -16, 540), (70, 66, 40)), 130, 3, 1); EY = [np.array([s * 25., -94.5, 574.]) for s in (1, -1)]; eyes = group([turned([(15, -5), (14.5, 1), (9, 4), (0, 5)], [0, 2, 3, 0], e, (0, -1, .04), seg=14, arc=0) for e in EY])
def brow_(s):      # heavy brows of moss that sink toward the nose and hang past the eyes
    c = Clay(3); r = np.random.default_rng(5)
    for x, z, q in ((5, 580, 8.5), (13, 582, 10.5), (23, 588, 12), (34, 594, 12), (45, 596, 11.5), (54, 590, 10), (61, 579, 8), (63, 568, 6)): c.ball((s * x, -108 + .008 * x * x + r.uniform(-2, 2), z), q)
    m = c.mesh(1.6, 2); return m, lighten(m, 90, lock=False)
brows = group([brow_(1), brow_(-1)])
def scarf_():
    c = Clay(2.5)
    for z0, dz, r, w, yb in ((560, 2, 11, 80, 70), (552, 20, 12.5, 86, 68), (542, 42, 13.5, 86, 62), (530, 66, 14, 80, 50), (520, 92, 13, 66, 40)):
        a = np.linspace(-math.pi - .5, .5, 60); q = np.abs(a - F) / (math.pi / 2); lo = np.clip(1 - np.sqrt(q * q + .004), 0, 1) ** 1.25; pts = [(w * math.cos(t), -26 + (yb if math.sin(t) > 0 else 70 + 20 * l) * math.sin(t), z0 - dz * l) for t, l in zip(a, lo)]; c.line(pts, [r * (.8 + .35 * l) for l in lo], k=0 if z0 == 560 else None)
    c.cap((10, -104, 490), (2, -124, 446), 20, 9, k=6); m = c.mesh(2, 5); return m, lighten(m, 620)
scarf = scarf_()
back_scarf = turned([(70, 536), (84, 540), (88, 552), (82, 564), (70, 566)], [0, 5, 6, 5, 0], (0, 0, 0), seg=14, arc=0)
# ---- moss: round lobes heaped on the cloth, laid out from the sheet
SR = mirrored(sleeveL); rng = np.random.default_rng(22)
def cloud(*ps): m = join([p[0] for p in ps]); return m.V, m.normals()
def spot(V, N, view, x, row):
    z = FEET - row; u, w, d = {"f": (V[:, 0] - (x - 300), -V[:, 1], N[:, 1] * -1), "l": (V[:, 1] - (x - 750), V[:, 0], N[:, 0]), "r": (V[:, 1] - (x - 750), -V[:, 0], -N[:, 0]), "b": (V[:, 0] - (1235 - x), V[:, 1], N[:, 1])}[view]
    r = np.hypot(u, V[:, 2] - z); q = np.where(r < 5 + r.min())[0]; return q[np.argmax(w[q])]
def tufts(P, R_, k, step, soften=0):
    """Hundreds of small balls melted together. Only the nearest few count at each place."""
    from skimage.measure import marching_cubes
    from sdf import relax
    lo, hi = P.min(0) - 34, P.max(0) + 34; n = np.ceil((hi - lo) / step).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + step * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3); T = cKDTree(P); f = np.full(len(g), 9., "f4"); near = cKDTree(g[::1]) if 0 else None
    d0, _ = T.query(g, 1, distance_upper_bound=30, workers=4); q = np.where(np.isfinite(d0))[0]; K = min(9, len(P)); D, I = T.query(g[q], K, workers=4); e = D - R_[I]; f[q] = -k * np.log(np.exp(-e / k).sum(1)); v, t, _, _ = marching_cubes(f.reshape(n), 0.0, spacing=(step,) * 3)
    m = Mesh(v + lo, t); a, b, c = (m.V[m.F[:, i]] for i in range(3))
    if (np.cross(a - lo, b - lo) * (c - lo)).sum() < 0: m.F = m.F[:, ::-1]
    for _ in range(soften + 1): relax(m, .4)
    return m
def moss(surf, seeds, tris, size=(8, 13), gapk=.86, top=None, step=2.2, sink=.15):
    V, N = surf; at = [(V[spot(V, N, v, x, y)], r) for v, x, y, r in seeds]; C = np.array([a for a, _ in at]); R_ = np.array([r for _, r in at]); nz = noise(V, 26, 7, 2) - .5
    d = np.min(np.linalg.norm(V[:, None] - C[None], axis=2) / R_[None], axis=1) + nz * .50 + .12 if len(V) * len(C) < 4e7 else np.min([np.linalg.norm(V - c, axis=1) / r for c, r in zip(C, R_)], 0) + nz * .50 + .12
    if top is not None: d = np.minimum(d, top(V, N))
    k = np.where(d < 1)[0]; k = rng.permutation(k); out_ = []; P = np.zeros((0, 3)); rr = []
    for i in k:
        r = rng.uniform(*size) * (1.08 - .42 * max(d[i], 0) ** 2); 
        if len(P) and (np.linalg.norm(P - V[i], axis=1) < gapk * .5 * (r + np.array(rr))).any(): continue
        P = np.vstack([P, V[i]]); rr.append(r); out_.append((V[i] + N[i] * (r * (.42 - sink) + (1 - min(1, max(d[i], 0))) * 6 * rng.uniform(0, 1)), r))
        if len(out_) > 1400: break
    import hashlib, pickle, os; hs = hashlib.md5(repr([(np.round(p, 2).tolist(), round(r, 2)) for p, r in out_] + [tris, step]).encode()).hexdigest()[:12]; cf = f"/root/w/forge/cache/gmoss_{hs}.pkl"
    if os.path.exists(cf): return pickle.load(open(cf, "rb")), len(out_)
    m = tufts(np.array([p for p, _ in out_]), np.array([r for _, r in out_]), 2.2, step), lighten(tufts(np.array([p for p, _ in out_]), np.array([r for _, r in out_]) * .88, 3.6, 3.4, 1), tris, 1.0); pickle.dump(m, open(cf, 'wb')); return m, len(out_)
fl = [("f", x, y, r) for x, y, r in ((230, 305, 18), (205, 325, 28), (180, 345, 32), (140, 350, 34), (110, 375, 26), (180, 380, 20), (175, 397, 11), (205, 365, 14), (92, 392, 13), (375, 302, 16), (400, 325, 28), (440, 345, 34), (475, 375, 28), (495, 400, 12), (410, 370, 26), (405, 400, 18), (410, 418, 9), (430, 385, 16))]
sd = [(v, x, y, r) for v in "lr" for x, y, r in ((750, 305, 45), (700, 320, 36), (800, 330, 45), (850, 360, 30), (865, 390, 20), (855, 420, 20), (862, 452, 13), (665, 350, 26), (652, 385, 14), (655, 400, 9), (725, 335, 26))]
bk_ = [("b", x, y, r) for x, y, r in ((1235, 310, 40), (1180, 320, 40), (1290, 320, 40), (1120, 340, 34), (1350, 340, 34), (1075, 365, 28), (1395, 365, 28), (1045, 392, 16), (1425, 395, 14), (1240, 350, 32), (1190, 360, 26), (1180, 385, 22), (1185, 415, 12), (1300, 365, 26), (1310, 390, 14), (1350, 365, 20))]
coat = cloud(torso, sleeveL, SR, *SF, bflap); keep = coat[0][:, 2] > 380; M1, n1 = moss((coat[0][keep], coat[1][keep]), fl + sd + bk_, 2200, (9.5, 14.5))
arms_ = [(105, 420, 15), (85, 440, 16), (118, 432, 9), (70, 465, 14), (95, 465, 10), (60, 480, 9)]; side_ = [(755, 415, 18), (720, 430, 17), (700, 450, 13), (690, 470, 9), (772, 418, 8)]
MA, n2 = moss(cloud(sleeveL, cuffL), [("f", 600 - x, y, r) for x, y, r in arms_] + [("l", x, y, r) for x, y, r in side_] + [("b", x, y, r) for x, y, r in ((1035, 425, 14), (1045, 445, 13), (1020, 450, 12), (1010, 470, 10), (1050, 440, 8))], 420, (7, 10.5))
hem_ = [("f", x, y, r) for x, y, r in ((180, 565, 16), (205, 565, 16), (235, 570, 13), (160, 575, 12), (170, 600, 10), (170, 625, 8), (252, 573, 7), (375, 570, 13), (405, 572, 16), (435, 575, 12), (440, 595, 9), (445, 615, 6), (130, 690, 18), (125, 715, 13), (160, 705, 20), (190, 710, 15), (215, 713, 8), (135, 665, 9), (400, 712, 13), (430, 700, 20), (460, 695, 18), (470, 715, 13), (445, 680, 10), (463, 665, 8))] \
     + [(v, x, y, r) for v in "lr" for x, y, r in ((660, 700, 17), (640, 712, 13), (692, 709, 10), (860, 690, 20), (850, 712, 13), (890, 705, 18), (833, 714, 8), (865, 675, 9), (868, 540, 13), (872, 570, 13), (880, 600, 11), (893, 630, 13), (900, 655, 11))] \
     + [("b", x, y, r * 1.25) for x, y, r in ((1110, 550, 17), (1140, 560, 21), (1175, 555, 19), (1205, 550, 11), (1120, 585, 17), (1110, 610, 11), (1103, 632, 7), (1310, 550, 17), (1345, 560, 21), (1375, 575, 17), (1365, 600, 13), (1372, 630, 8), (1115, 705, 15), (1150, 695, 21), (1185, 702, 18), (1155, 665, 11), (1207, 713, 8), (1325, 712, 12), (1350, 697, 15), (1375, 712, 12), (1352, 678, 7))]
M3, n3 = moss(cloud(skirt, *pockets), hem_, 1450, (7.5, 11.5))
hat_ = [("f", x, y, r) for x, y, r in ((225, 165, 17), (240, 152, 18), (222, 188, 9), (330, 150, 8), (185, 250, 16), (200, 240, 13), (227, 220, 8), (175, 262, 9), (400, 250, 13), (420, 262, 9), (385, 243, 8))] + [(v, x, y, r) for v in "lr" for x, y, r in ((800, 165, 18), (812, 195, 11), (795, 240, 13), (815, 255, 14), (835, 275, 11), (818, 235, 10))] + [("b", x, y, r) for x, y, r in ((1300, 165, 15), (1312, 187, 9), (1190, 232, 13), (1183, 245, 8), (1330, 250, 9), (1345, 255, 8), (1200, 150, 13))]
def htop(V, N): h = (V - HC) @ HA; return np.where(h > 142, .1 + .5 * (np.linalg.norm(np.cross(V - HC, HA), axis=1) / 60) ** 4, 9)
M4, n4 = moss(cloud(pot), hat_, 900, (7, 11), top=htop)
import time; print("moss lobes", n1, n2, n3, n4, round(time.time() - _T), "s")
# ---- cracks run through the pot, cut into it
def proj(m, view, pts): V, N = m.V, m.normals(); return np.array([V[spot(V, N, view, x + (10 if view == "f" else 0), y)] for x, y in pts])
CR = [(proj(pot[0], "f", [(322, 150), (338, 168), (328, 190), (342, 206), (330, 222), (340, 230), (352, 238), (366, 250), (372, 262), (368, 272)]), 1, .55), (proj(pot[0], "f", [(328, 190), (318, 196), (312, 206)]), .5, .2), (proj(pot[0], "f", [(342, 206), (356, 210), (362, 220)]), .5, .2),
      (proj(pot[0], "b", [(1194, 152), (1188, 170), (1200, 186), (1192, 200), (1204, 214), (1200, 232)]), 1, .4), (proj(pot[0], "b", [(1200, 186), (1212, 196)]), .5, .2)]
def crackd(p):
    j = p + (np.stack([noise(p, 14, 70 + i, 2) for i in range(3)], 1) - .5) * 7; e = np.full(len(p), 1e9)
    for q, a, b in CR: d, s = line_dist(j, q); e = np.minimum(e, d - (a + (b - a) * s) * 3.9)
    return e
pot[0].push(lambda V, N: -5.0 * smooth(1.5, -1.5, crackd(V)) + 1.0 * smooth(6, 2, crackd(V)) * (crackd(V) > 1.5)); 

def wsleeve(V): k = smooth(96, 158, np.abs(V[:, 0]) - .10 * (V[:, 2] - 450)); e = smooth(412, 372, V[:, 2] + .2 * (np.abs(V[:, 0]) - 180)); return [("body", (1 - k)), ("arm_l", k * (1 - e)), ("fore_l", k * e)]
def wshl(V): k = smooth(110, 196, np.abs(V[:, 0])) * .75; L = V[:, 0] > 0; return [("body", 1 - k), ("arm_l", k * L), ("arm_r", k * ~L)]
def wsk(V): k = smooth(300, 170, V[:, 2]); return [("body", 1 - k), ("skirt", k)]
def wmarm(V): e = smooth(405, 375, V[:, 2]); return [("arm_l", 1 - e), ("fore_l", e)]
def swap(f): return lambda V: [(n.replace("_l", "_r"), w) for n, w in f(V * [-1, 1, 1])]
BO = boot()
parts = [Part("torso", torso, "leather", "body", .9), Part("skirt", skirt, "leather", wsk, 1.0, sheet=60), Part("under", under, "dark", "body", .3), Part("belt", belt, "strap", "body", 1), Part("loops", loops, "strap", "body", .8), Part("buckle", buckle, "gold", "body", 1.1), Part("sflap", group(SF), "leather", "body", .9, sheet=50), Part("bflap", bflap, "leather", "body", .9, sheet=50), Part("lapel", group(LP), "leather", "body", 1, sheet=50), Part("edge", edge_, "leather", "body", .8), Part("fedge", fedge, "leather", wsk, .8), Part("btns", btns, "gold", wsk, 1), Part("pockets", group(pockets), "leather", wsk, 1, sheet=50),
         Part("pot", pot, "clay", "head", 1.15), Part("potin", potin, "dark", "head", .5), Part("face", face, "dark", "head", .5), Part("eyes", eyes, "eye", "head", 1.4, noao=True), Part("brows", brows, "moss", "head", 1.2), Part("scarf", scarf, "cloth", "body", 1.1), Part("scarfb", back_scarf, "cloth", "body", .7),
         Part("moss", M1, "moss", wshl, 1), Part("mossk", M3, "moss", wsk, 1), Part("mossh", M4, "moss", "head", 1),
         *[Part(n + "_" + s, q if s == "l" else mirrored(q), m, (b if s == "l" else (swap(b) if callable(b) else b.replace("_l", "_r"))), w) for s in "lr" for n, q, m, b, w in (("sleeve", sleeveL, "leather", wsleeve, .9), ("cuff", cuffL, "strap", "fore_l", 1), ("plug", plugL, "strap", "fore_l", .6), ("mossa", MA, "moss", wmarm, 1), ("hda", hdA, "wood", "ba_l", .8), ("hdb", hdB, "wood", "bb_l", .8), ("fea", feA, "gold", "ba_l", .8), ("feb", feB, "gold", "bb_l", .8), ("ba", bladeA, "steel", "ba_l", 1.1), ("bb", bladeB, "steel", "bb_l", 1.1), ("bolt", bolt, "steel", "fore_l", 1.1), ("boot", BO, "boot", "leg_l", 1), ("sole", sole, "boot", "leg_l", 1), ("trs", trs, "strap", "leg_l", .7))]]
LEA = [(10, 17, 22), (26, 42, 50), (46, 70, 80), (92, 126, 134)]; LE = (150, 184, 184); LD = (5, 8, 10)      # cool and dark: hall 3's fight light is magenta
TRM = [(74, 52, 30), (146, 112, 72), (196, 164, 116), (240, 216, 170)]
def EDGE(t, lo=.50, hi=.92):
    """Every rim and hem, however thick: the sharpest twentieth of a part, a little broken up."""
    a = np.clip(t.broad / max(np.percentile(t.broad, 95), .13), 0, 1.4); b = np.clip(t.fine / max(min(np.percentile(t.fine, 98), .50), .13), 0, 1.4); return smooth(lo, hi, np.maximum(a, b) + .42 * (noise(t.p, 15, t.seed + 7, 2) - .5)) * smooth(.16, .45, t.ao)
def scuffs(t, c, k=.5, e=None):
    """Old leather: soft pale rubs, thin dark scratches."""
    a = smooth(.62, .80, noise(t.p, 22, t.seed + 31, 3)); c = mix(c, c * 1.22 + 4, a * k * .6); c = mix(c, np.asarray(LE if e is None else e, float) * (.62 + .50 * sun(t.n))[:, None], EDGE(t, .30, .74) * .85); d1, d2, i = cells(t.p, 74, t.seed + 33, .95, .3); on = smooth(.66, .74, noise(t.p, 40, t.seed + 35, 2)); return mix(c, c * .5, smooth(.018, .006, d2) * on * .55)
def LEAT(t, tones=LEA, k=1.0): c, *r = heavy(t, tones, LE, LD, fuzz=.05, k=k); return (scuffs(t, c), *r)
def STR(t): c, *r = heavy(t, [(28, 13, 9), (62, 33, 23), (94, 54, 37), (140, 88, 58)], (196, 122, 78), LD, fuzz=.08); return (scuffs(t, c, .5, (204, 134, 88)), *r)
def TRIM(t): c, *r = heavy(t, TRM, (255, 238, 200), (40, 24, 12), fuzz=.05); return (scuffs(t, c, .4, (255, 242, 210)), *r)      # pale facing on lapels, cuffs and hem
def WOOD(t):
    c, *r = heavy(t, [(70, 32, 12), (146, 80, 34), (200, 124, 60), (246, 184, 112)], (255, 212, 146), (34, 14, 5), fuzz=.03); g_ = noise(t.p * [1, 1, .16], 6, t.seed, 2); return (mix(c, c * .55, smooth(.60, .72, g_) * .6), *r)
def BOOT(t): c, *r = heavy(t, [(36, 15, 7), (84, 44, 21), (132, 77, 40), (196, 128, 74)], (232, 158, 96), (20, 8, 4), fuzz=.06); return (scuffs(t, c, .7, (232, 164, 104)), *r)
def skirtp(t):
    c, *r = LEAT(t); a = np.abs(((np.arctan2(t.p[:, 1], t.p[:, 0]) - F + math.pi) % math.tau) - math.pi); z = t.p[:, 2]; fr = t.p[:, 1] < 0; d = np.abs(t.p[:, 0]); c = mix(c, c * .55, smooth(2.6, 1.2, np.abs(d - 21)) * fr * (a < .5) * .7); c = mix(c, c * .55, smooth(2.4, 1.2, np.abs(z - 142 + hemf(a))) * .45); c = mix(c, TRIM(t)[0], smooth(139, 137, z + hemf(a)))
    for pts, w in (([(-28, 0, 268), (-24, 0, 235), (-14, 0, 205), (-8, 0, 170), (0, 0, 140), (-2, 0, 108)], 6.5),):
        q = t.p * [1, 0, 1]; j = q + (np.stack([noise(t.p, 12, 91 + i, 1) for i in range(3)], 1) - .5) * [6, 0, 6]; e, s = line_dist(j, np.array(pts, float)); w_ = w * (.25 + .9 * s) * ~fr; c = mix(c, np.array(LD, float), smooth(w_ + 1, w_ - 1, e) * ~fr); c = mix(c, np.array(LE, float), smooth(w_ + 6, w_ + 3, e) * smooth(w_ + 1, w_ + 2, e) * ~fr * .7)
    return (c, *r)
def POT(t):
    c, *r = stone(t, [(82, 28, 10), (156, 66, 28), (204, 98, 46), (238, 138, 76)], (255, 178, 112), (60, 18, 8), plate=60, crack=.55, chip=44); e = crackd(t.p); c = mix(c, np.array([250., 160, 100]), smooth(4.2, 2.2, e) * smooth(.8, 1.8, e) * .35); c = mix(c, np.array([255., 184, 120]) * (.72 + .36 * sun(t.n))[:, None], EDGE(t, .6, 1) * .7 * smooth(3, 8, np.abs(e))); return (mix(c, np.array([30., 9, 5]), smooth(1.6, -.6, e)), *r)
def MOSS0(t):
    """Soft round tufts: sun on every lobe, deep green where they meet."""
    b = np.clip(rel(t.broad, 92), -1, 1); f = np.clip(rel(t.fine, 93), -1, 1); big = noise(t.p, 70, t.seed + 1, 2); fz = noise(t.p, 4.5, t.seed + 2, 1); ao = smooth(.15, .95, t.ao); v = .10 + .56 * sun(t.n) ** 1.1 + .22 * b + .10 * f + .14 * (big - .5) + .08 * (fz - .5); v = v * (.22 + .78 * ao) * 1.06
    c = ramp(v, (0, (6, 32, 20)), (.24, (18, 76, 36)), (.48, (48, 132, 48)), (.72, (104, 182, 66)), (.98, (190, 232, 120))).astype(float); c = mix(c, np.array([6., 32, 22]), smooth(.05, .8, -b) * .7); return c, None, .06 + 0 * v, 0 * v, 0 * v
def STL(t): c, *r = STL0(t); return (mix(c, np.array([246., 252, 252]) * (.72 + .4 * sun(t.n))[:, None], EDGE(t) * .8), *r)
STL0 = lambda t: iron(t, [(22, 28, 36), (58, 68, 80), (98, 110, 122), (164, 176, 186)], (250, 252, 250), (14, 16, 20), plate=46, gloss=1.0, rust=.08, dent=.5)
def BLD(t):
    c, *r = STL(t); L = t.p[:, 0].mean() > 0; f = np.array([1. if L else -1, 1, 1]); q = t.p * f - SB; h = q @ SD; x = np.abs(q @ SX); o = PchipInterpolator(*np.array(OUTR).T)(np.clip(h, -30, 212)); w = o - x      # ground edge: a broad pale bevel with a dark line behind it
    k = smooth(17, 14, w) * smooth(8, 26, h); c = mix(c, np.array([226., 238, 242]) * (.72 + .4 * sun(t.n))[:, None], k * .85); c = mix(c, c * .45, smooth(3.4, 1.4, np.abs(w - 18)) * smooth(8, 26, h) * .8); c = mix(c, np.array([96., 118, 84]), smooth(.58, .72, noise(t.p, 26, t.seed + 41, 3)) * (1 - k) * .35); return (mix(c, c * .5, smooth(18, -14, h) * .6), *r)
def GOLD(t): c, *r = iron(t, [(96, 62, 8), (180, 130, 26), (236, 188, 62), (255, 230, 130)], (255, 246, 184), (44, 18, 4), plate=60, gloss=1.1, rust=.10); return (mix(c, np.array([255., 224, 156]) * (.7 + .36 * sun(t.n))[:, None], EDGE(t) * .8), *r)
def BOLT(t):
    s, n = (SB, SN) if t.p[:, 0].mean() > 0 else (SB * [-1, 1, 1], SN * [-1, 1, 1]); q = t.p - s; h = np.abs(q @ n); r = np.linalg.norm(np.cross(q, n), axis=1); k = smooth(18.4, 17.4, r)[:, None]; a, b = STL(t), GOLD(t); return a[0] * .82 * (1 - k) + b[0] * k, None, a[2], a[3], a[4]
def CLO(t): c, *r = heavy(t, [(84, 60, 30), (170, 134, 84), (222, 188, 130), (252, 230, 178)], (255, 214, 150), (56, 28, 12), fuzz=.04); b = np.clip(rel(t.broad, 90), -1, 1); c = mix(c, np.array([84., 44, 16]), smooth(.1, .8, -b) * .7); return (mix(c, np.array([255., 218, 152]), smooth(.3, .9, b) * smooth(.4, .8, t.ao) * .4), *r)
DRK = lambda t: (np.array([20., 11, 9]) * (.5 + .9 * sun(t.n))[:, None], None, 0 * t.ao, 0 * t.ao, 0 * t.ao)
def FACE(t): c = np.array([22., 11, 7]) * (.4 + .9 * sun(t.n))[:, None]; d = np.min([np.linalg.norm(t.p - e, axis=1) for e in EY], 0); return c + np.array([70., 130, 100]) * (np.exp(-(d / 20) ** 2) * .5)[:, None], None, 0 * d, 0 * d, 0 * d
def EYE(t):
    """Old, pale and tired of you: greenish white, a small dark pupil, a heavy lid."""
    e = min(EY, key=lambda e: 0) if 0 else np.where(t.p[:, :1] > 0, EY[0], EY[1]); q = t.p - e; d = np.hypot(q[:, 0], q[:, 2]) / 15; c = ramp(d, (0, (244, 255, 236)), (.6, (214, 252, 206)), (1.05, (120, 200, 140))).astype(float); in_ = -np.sign(t.p[:, 0]) * q[:, 0]; lid = smooth(-1, 1, q[:, 2] - 4.5 + .50 * in_); pu = smooth(5.0, 3.6, np.hypot(q[:, 0], q[:, 2] + 4)); c = mix(c, np.array([10., 26, 16]), np.maximum(lid, pu)); return c, None, 0 * d, .76 * (1 - np.maximum(lid, pu)), 0 * d
def MOSS(t): c, *r = MOSS0(t); return (c, *r)
PAINT = {"torso": LEAT, "skirt": skirtp, "under": DRK, "belt": STR, "loops": STR, "buckle": GOLD, "sflap": LEAT, "bflap": LEAT, "lapel": TRIM, "edge": TRIM, "fedge": TRIM, "brows": lambda t: (lambda c, *q: (np.clip(c * [1.05, 1.0, 1.1] + [70, 74, 60], 0, 255), *q))(*MOSS(t)),      # gone gray
         "btns": GOLD, "pockets": LEAT, "pot": POT, "potin": DRK, "face": FACE, "eyes": EYE, "scarf": CLO, "scarfb": CLO, "moss": MOSS, "mossk": MOSS, "mossh": MOSS,
         **{k + "_" + s: v for s in "lr" for k, v in (("sleeve", LEAT), ("cuff", TRIM), ("plug", CLO), ("mossa", MOSS), ("hda", WOOD), ("hdb", WOOD), ("fea", GOLD), ("feb", GOLD), ("ba", BLD), ("bb", BLD), ("bolt", BOLT), ("boot", BOOT), ("sole", BOOT), ("trs", STR))}}
mr = lambda p: (-p[0], p[1], p[2]); AP, FP = (128, 6, 492), (180, 4, 392)
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 220)), ("head", 1, (0, -6, 545)), ("arm_l", 1, AP), ("fore_l", 3, FP), ("arm_r", 1, mr(AP)), ("fore_r", 5, mr(FP)), ("leg_l", 0, (LX, 0, 190)), ("leg_r", 0, (-LX, 0, 190)), ("skirt", 1, (0, 0, 320)), ("ba_l", 4, tuple(SB)), ("bb_l", 4, tuple(SB)), ("ba_r", 6, mr(SB)), ("bb_r", 6, mr(SB))]
