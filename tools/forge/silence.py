"""The Silence, sheet 31. Last boss: an empty robe with the tongue of a bell hanging in it."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator, CubicSpline
from shapes import *
from shapes import _ringout
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
SCALE = 7.6 / 760; FAR = 2500; TEX = 2048; GLOSS = 1024; F = -math.pi / 2
def table2(rows): q = np.array(sorted(rows), float); return [PchipInterpolator(q[:, 0], q[:, i], extrapolate=True) for i in range(1, 4)]
def oval(f, a, z, k=1.0, n=2.0):
    hx, y0, y1 = (g(z) for g in f); c, s = np.cos(a), np.sin(a); m = (np.abs(c) ** n + np.abs(s) ** n) ** (-1 / n); return np.stack([hx * c * k * m, (y0 + y1) / 2 + (y1 - y0) / 2 * s * k * m, z + 0 * a], -1)
def adist(a, c): return np.abs((a - c + math.pi) % math.tau - math.pi)
# ---- the robe
RB = table2([(0, 252, -186, 204), (30, 244, -183, 198), (120, 212, -172, 178), (200, 188, -163, 160), (300, 162, -152, 140), (400, 142, -140, 120), (520, 118, -120, 96), (610, 84, -96, 70)])
XO = PchipInterpolator([0, 120, 264, 440, 534, 610], [122, 108, 88, 60, 40, 30])
def gap(z): return np.arcsin(np.clip(XO(z) / RB[0](z), 0, .9))
def foldx(a, z): return 5.5 * (a - (.40 * np.sin(2 * a) + .85 * np.cos(a)) * (np.clip(z, 0, 700) / 560) ** .9) + .5 * np.sin(2 * a + 1)
def ripple(a, z):
    """Long folds that fan out to the floor, sharp in the valley and round on the ridge."""
    w = np.clip((560 - z) / 560, 0, 1); x = foldx(a, z); f = 1 - np.abs(np.sin(x)) ** .72; g = np.sin(2.9 * x + 1.3); edge = smooth(.04, .24, adist(a, F) - gap(z))
    bump = np.maximum(np.exp(-(adist(a, .04) / .40) ** 2), np.exp(-(adist(a, math.pi - .04) / .40) ** 2)); sw = bump * (.150 * np.exp(-((z - 184) / 46) ** 2) - .075 * np.exp(-((z - 112) / 34) ** 2) - .13 * np.exp(-((z - 345) / 62) ** 2))
    return 1 + edge * (.065 - .235 * f + .016 * g) * w ** .70 * (1 - .55 * smooth(110, 0, z)) + sw
def robe(a, z, off=0.0): return oval(RB, a, z, ripple(a, z) + off / 200)
ZT = 604
def robea(u, z):
    '''The mesh runs along the folds, so no ridge is cut into steps.'''
    g = gap(z); a = F + g + (math.tau - 2 * g) * u; e = np.minimum(smooth(0, .16, u), smooth(1, .84, u)); return a + (.40 * np.sin(2 * a) + .85 * np.cos(a)) * ((z / 560) ** .9 - .5) * e * .8
def robefn(u, v): z = ZT * (1 - v) + 13 * v; return robe(robea(u, z), z)
def robemesh(hi):
    a, b = (560, 260) if hi else (84, 12); u, v = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing="ij"); O = robefn(u, v); z = O[..., 2]; g = gap(z); an = robea(u, z); w = np.clip((560 - z) / 560, 0, 1); e = smooth(.0, .35, adist(an, F) - g); I = oval(RB, an, z, .965 - e * (.02 + .19 * w ** .7))
    f, i = skin(O, wv=False), skin(I, wv=False); c = np.array([0, 9, 300.]); d = lambda m: (((m.V - c) * [1, 1, 0]) * m.normals()).sum()
    if d(f) < 0: f.F = f.F[:, ::-1]
    if d(i) > 0: i.F = i.F[:, ::-1]
    rim = lambda X: np.concatenate([X[:, 0], X[-1, 1:], X[-2::-1, -1], X[0, -2:0:-1]]); k = skin(np.stack([rim(O), (rim(O) + rim(I)) / 2, rim(I)]), wv=True); m = join([f, i, k]); q = O.reshape(-1, 3).mean(0)
    if ((k.V - q) * k.normals()).sum() < 0: k.F = k.F[:, ::-1]; m = join([f, i, k])
    return weld(m)
rb = pair(robemesh)
# bronze round the hem, in worn sections that overlap
def hemseg(a0, a1, o, h, lo): a = np.linspace(a0, a1, 26); p = robe(a, np.full(26, 14.)); p[:, :2] += unit(p[:, :2] - [0, 9]) * o; p[:, 2] = h / 2; return sweep(p, [(-10, -h / 2), (10, -h / 2), (10, h / 2), (-10, h / 2)], 3.5, (0, 0, 1), lo=lo, arc=1)
G0 = float(gap(14.)); CUTS = [F + G0 - .02, F + .98, -.20, .42, 1.12, math.pi / 2 + .45, math.pi - .42, math.pi + .20, F + math.tau - .98, F + math.tau - G0 + .02]
hem = group([hemseg(a - .02, b + .02, 6 + 4 * (i % 2), 30 + 2.5 * (i % 2), max(3, int((b - a) * 11))) for i, (a, b) in enumerate(zip(CUTS[:-1], CUTS[1:]))])
def edgept(z, s, o=0.0): g = gap(z); p = robe(F + s * (g + 0 * z), z); return p + np.array([0, -o, 0])
def edge(s):
    z = np.linspace(2, 566, 14); p = np.array([edgept(np.float64(q), s, 5) for q in z]); return sweep(p, [(-19, -6), (19, -6), (19, 6), (-19, 6)], 3.5, lambda q: unit(np.stack([.18 * s + 0 * q[:, 0], -1 + 0 * q[:, 0], .10 + 0 * q[:, 0]], 1)), lo=8, arc=1, size=lambda t: (1.20 - .52 * t, 1))
eL, eR = edge(1), edge(-1)
def edgeriv(s): return group([rivet(edgept(np.float64(z), s, 10), (.18 * s, -1, .1), r, r * .8, seg=8) for z, r in ((84, 13.5), (201, 13), (320, 12), (437, 11))])
# dark cloth deep inside, down to the floor
def innerfn(u, v): x = (u - .5) * 2; z = 470 * (1 - v) + 3 * v; w = 126 + 62 * v; f = .55 + .45 * np.cos(x * math.pi * 2) ** 2 * 0 + .45 * smooth(0, .5, np.abs(x)); return np.stack([x * w, 66 - 116 * v ** 1.6 * (1 - .55 * x ** 2) + 22 * (1 - f) * v, z], -1)
inner = shell(innerfn, 15, 6, 5, (200, 200)); 
_k = [edgept(np.float64(14.), 1, -7), innerfn(np.float64(.90), np.float64(.97)) * [.80, 1, 0] + [0, -52, 0], innerfn(np.float64(.76), np.float64(.97)) * [1, 1, 0] + [0, -9, 0], innerfn(np.float64(.62), np.float64(.97)) * [1, 1, 0] + [0, -6, 0], innerfn(np.float64(.5), np.float64(.97)) * [1, 1, 0] + [0, -5, 0]]
_k = np.array(_k + [q * [-1, 1, 1] for q in _k[-2::-1]]); _k[:, 2] = 14; ih = CubicSpline(np.linspace(0, 1, 9), _k)(np.linspace(0, 1, 40)); ih[:, 2] = 14.
innerhem = sweep(ih, [(-6, -14), (6, -14), (6, 14), (-6, 14)], 3, (0, 0, 1), lo=16, arc=0)
def ihw(V): x = V[:, 0]; k = smooth(-60, -140, V[:, 1]); return [("p_b", 1 - k), ("p_fl", k * (x > 0)), ("p_fr", k * (x <= 0))]
# ---- two capes over the shoulders
def cape(rows, ztop, hemz, g0, nu, nv, fold, lipr=5.0):
    f = table2(rows)
    def fn(u, v):
        a = F + g0(v) + (math.tau - 2 * g0(v)) * u; hz = hemz(a); zt = ztop - 46 * smooth(.35, -.95, np.sin(a)); z = zt + (hz - zt) * v; lip = lipr * smooth(.80, 1, v) / 150; return oval(f, a, z, 1 + fold(a, v) + lip)
    s = shell(fn, nu, nv, 9, (420, 130)); a = np.linspace(0, 1, 200); return s, fn
hz1 = lambda a: 566 + 8 * np.cos(2 * a) - 50 * np.clip(np.sin(a), 0, 1) ** 1.7 - 10 * np.exp(-(adist(a, F) / .55) ** 2) * 0 - 10 * np.exp(-((adist(a, F) - .80) / .32) ** 2) + 26 * np.exp(-((adist(a, F) - .25) / .20) ** 2)
hz2 = lambda a: 509 - 106 * np.clip(np.sin(a), 0, 1) ** 1.6 + 46 * np.exp(-((adist(a, F) - .40) / .19) ** 2) + 4 * np.cos(2 * a)
sag = lambda a, v, n, q: np.abs(np.sin(n * v ** .9 * math.pi + q)) ** 1.5 * smooth(1, .7, v) * smooth(0, .2, v)
fo1 = lambda a, v: v * (.022 * np.sin(5 * a + .6) + .012 * np.sin(9 * a)) + .050 * sag(a, v, 1.6, .5); fo2 = lambda a, v: v * (.026 * np.sin(6 * a + 1.9) + .012 * np.sin(11 * a + .4)) + .045 * sag(a, v, 2.1, .2) * (.4 + .6 * np.clip(np.sin(a) + .4, 0, 1))
cap1, fn1 = cape([(652, 70, -92, 52), (625, 96, -108, 76), (592, 130, -118, 96), (565, 150, -122, 106), (530, 158, -124, 116), (500, 162, -124, 122)], 652, hz1, lambda v: .13 + .16 * v, 44, 7, fo1)
cap2, fn2 = cape([(628, 74, -92, 48), (580, 122, -112, 84), (550, 150, -118, 98), (530, 172, -120, 108), (505, 193, -124, 124), (440, 204, -124, 140), (390, 210, -124, 150)], 612, hz2, lambda v: .20 + .27 * v, 48, 9, fo2)
def roll(fn, r, lo): u = np.linspace(.002, .998, 60); p = fn(u, np.ones(60)); p = p - unit((p - [0, 9, 0]) * [1, 1, 0]) * 3; p[:, 2] += r * .1; return limb(p, [r * .7] + [r] * 58 + [r * .7], lo=lo, seg=7)
rol1, rol2 = roll(fn1, 7.5, 44), roll(fn2, 8, 48)
# ---- the hood: rings from deep inside, out over the lip and round to the back
def ringk(T, A, B, Cc, D): return np.array([T, A, B, Cc, D, [-Cc[0], *Cc[1:]], [-B[0], *B[1:]], [-A[0], *A[1:]]], float)
RG = [ringk((0, -76, 664), (4, -76, 660), (6, -76, 655), (4, -76, 650), (0, -76, 646)), ringk((0, -76, 698), (25, -76, 681), (42, -75, 650), (34, -75, 627), (0, -76, 618)), ringk((0, -80, 708), (28, -79, 688), (47, -77, 650), (39, -77, 624), (0, -79, 613)), ringk((0, -112, 720), (27, -106, 692), (50, -86, 650), (40, -84, 625), (0, -94, 612)), ringk((0, -139, 729), (32, -129, 699), (59, -101, 650), (52, -97, 618), (0, -112, 598)),
      ringk((0, -145, 738), (38, -132, 706), (69, -100, 650), (62, -96, 610), (0, -115, 589)), ringk((0, -130, 750), (45, -119, 712), (78, -82, 650), (72, -78, 609), (0, -102, 588)), ringk((0, -84, 762), (53, -78, 722), (92, -44, 646), (88, -38, 606), (0, -60, 582)), ringk((0, -36, 765), (57, -30, 724), (98, -6, 642), (94, 0, 606), (0, -10, 580)), ringk((0, 8, 752), (58, 8, 716), (95, 28, 640), (86, 32, 608), (0, 30, 582)), ringk((0, 38, 726), (44, 40, 700), (72, 53, 642), (62, 54, 614), (0, 58, 596)), ringk((0, 54, 694), (20, 56, 682), (32, 61, 650), (28, 62, 628), (0, 63, 616)), ringk((0, 58, 664), (4, 60, 660), (6, 62, 652), (4, 62, 646), (0, 62, 640))]
def hoodmesh(hi):
    n = 420 if hi else 26; th = np.arange(n) / n; K = np.array(RG); lo = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]; s = np.linspace(0, len(RG) - 1, 330) if hi else np.array([0, 1, 2, 3, 4, 5, 6, 7, 7.6, 8.3, 9, 9.7, 10.3, 11, 12.])
    k8 = np.r_[0, np.cumsum([1.0, 1.25, .9, 1.0, 1.0, .9, 1.25, 1.0])]; k8 = k8 / k8[-1]; Q = np.array([CubicSpline(k8, np.concatenate([r, r[:1]]), bc_type="periodic")(th) for r in K]); P = PchipInterpolator(np.arange(len(K)), Q, axis=0)(s)
    ph = th * math.tau; c = np.array([0, -20, 660.]); d = P - c; r = np.linalg.norm(d, axis=2); S_ = s[:, None]; out = smooth(5.2, 7, S_); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    # creases: from the peak of the lip back and down, a droop at the back, a roll round the neck
    q = -7 * np.exp(-((z - 662 - .10 * (y - 20) + .0012 * x * x) / 9) ** 2) * smooth(-10, 45, y) + 6 * np.exp(-((z - 684 + .0016 * x * x) / 14) ** 2) * smooth(0, 45, y) - 2.5 * np.exp(-((np.abs(x) - 58 - .22 * (y + 60) + .0 * z + (z - 690) * .75) / 7) ** 2) * smooth(-90, -40, y) + 5 * np.exp(-((z - 618) / 16) ** 2) * smooth(-80, -10, y) - 4 * np.exp(-((y - 8 + (z - 700) * .5) / 8) ** 2) * smooth(664, 690, z)
    P = P + d / np.maximum(r, 1)[..., None] * (q * out)[..., None]; return outward2(skin(P, cap=(True, True)))
def outward2(m):
    N = m.normals(); i = np.argmax(m.V[:, 2]); return m if N[i, 2] > 0 else Mesh(m.V, m.F[:, ::-1])
hood = pair(hoodmesh)
EX, EZ, ET = 23., 656., .44      # two slanted slits
eyes = group([turned([(20, -2), (16, 3), (0, 4.5)], [0, 2, 0], (s * EX, 26, EZ), (s * .10, -1, 0), (math.cos(ET), 0, s * math.sin(ET)), seg=10, arc=0, squash=(.36, 1)) for s in (1, -1)])
# ---- clasp, chain, the tongue of the bell
CY = -143; CZ = 576; clasp = sweep([(a * x, CY, CZ + z) for a, x, z in ((-1, 29, -17), (-1, 26.5, -23), (-1, 20, -26), (1, 20, -26), (1, 26.5, -23), (1, 29, -17), (1, 29, 16), (1, 26.5, 22), (1, 20, 25), (-1, 20, 25), (-1, 26.5, 22), (-1, 29, 16))], [(-9.5, -8.5), (9.5, -8.5), (9.5, 8.5), (-9.5, 8.5)], 3.5, (0, -1, 0), closed=True, smooth_=False, arc=2)
ears = group([turned([(13, -8), (13, 3), (10, 6), (0, 6)], [0, 2.5, 2.5, 0], (s * 50, CY + 5, CZ - 1), (s * .25, -1, 0), seg=10, arc=0) for s in (1, -1)] + [rivet((s * 50, CY, CZ - 1), (s * .25, -1, 0), 7, 5, seg=8) for s in (1, -1)])
PV = np.array([0., CY - 2, CZ - 26]); DD = unit(np.array([0, 46, -290.])); BALL = PV + DD * 296
RT = frame(-DD, (0, 1, 0)); at_ = lambda d: PV + DD * d
link = sweep([at_(17) + RT @ np.array([0, 13 * math.cos(a), 31 * math.sin(a)]) for a in np.linspace(0, math.tau, 26, endpoint=False)], [(-7, -7), (7, -7), (7, 7), (-7, 7)], 5, (1, 0, 0), closed=True, lo=12, arc=0)
tong = group([torus(16, 6, at_(52), RT @ np.array([0, 1., 0]), 12, tuple(-DD)), turned([(0, -66), (13, -66), (17, -72), (14.5, -78), (14.5, -104), (20, -107), (20, -120), (14.5, -123), (14, -162), (28, -166), (28, -186), (19, -190), (19, -200), (25, -203), (25, -215), (18, -219), (0, -219)], [0, 3, 4, 2, 2, 3, 3, 2, 2, 4, 4, 2, 2, 3, 3, 2, 0], PV, -DD, (0, 1, 0), seg=14, arc=1)])
ball = turned([(0, -78)] + [(78 * math.cos(b), 78 * math.sin(b)) for b in np.linspace(-1.35, 1.35, 11)] + [(0, 78)], 0, BALL, -DD, (0, 1, 0), seg=24, arc=0, fine=[(78 * math.cos(b), 78 * math.sin(b)) for b in np.linspace(-1.5707, 1.5707, 170)])
def lk(d, k): return sweep([at_(d) + RT @ (np.array([12.5 * math.cos(a), 0, 18 * math.sin(a)]) if k else np.array([0, 12.5 * math.cos(a), 18 * math.sin(a)])) for a in np.linspace(0, math.tau, 20, endpoint=False)], [(-4.5, -4.5), (4.5, -4.5), (4.5, 4.5), (-4.5, 4.5)], 3, (0, 1, 0) if k else (1, 0, 0), closed=True, lo=8, arc=0)
chain = group([lk(62 + 27 * i, i % 2) for i in range(8)])      # hides in the shaft until the tongue is flung out
# ---- sleeves
SA, SB = np.array([104., 2, 548]), np.array([214., -14, 352]); NA, NB = unit(np.array([.55, -.02, -.8])), unit(np.array([.44, -.44, -.78]))
def sring(t, k, m, off=0.0):
    c = SA + (SB - SA) * t + np.array([16, -2, 14.]) * 4 * t * (1 - t); n = unit(NA + (NB - NA) * t); e1 = unit(np.cross(n, [1, 0, 0])); e2 = np.cross(n, e1); a = np.arange(m) / m * math.tau
    tp = max(t, 0) ** 1.2; ra, rb_ = 52 + 32 * tp, 46 + 17 * tp; f = 1 + .035 * t * np.sin(3 * a + 1) + .03 * t * np.sin(5 * a + 4 * t); return c + n * off + np.cos(a)[:, None] * e1 * (ra * k * f)[:, None] + np.sin(a)[:, None] * e2 * (rb_ * k * f)[:, None]
SEQ = [(.42, .10), (.45, .80), (.7, .85), (.94, .885), (.945, .935), (.91, .985), (.82, 1.0), (.66, 1.02), (.45, 1.03), (.28, .97), (.12, .78), (-.02, .52), (-.08, .2)]
def sleeve(hi):
    m = 330 if hi else 22; q = np.array(SEQ); s = np.linspace(0, len(q) - 1, 260) if hi else np.arange(len(q)); f = PchipInterpolator(np.arange(len(q)), q, axis=0)(s); P = np.array([sring(t, k, m) for t, k in f])
    if hi:      # soft folds pulled down from the shoulder
        t = f[:, :1]; a = np.arange(m) / m * math.tau; o = smooth(5, 6.5, s)[:, None]; w = np.maximum(0, np.sin(2 * a + 5.5 * t + .6)) ** 3 * 5 + np.maximum(0, np.sin(3 * a - 6 * t + 2)) ** 4 * 4; c = P.mean(1, keepdims=True); d = P - c; P = P + d / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1) * (-(w * o * smooth(0, .2, t)))[..., None]
    M = skin(P, cap=(True, True)); N = M.normals(); i = np.argmax(M.V[:, 2]); return M if N[i, 2] > 0 else Mesh(M.V, M.F[:, ::-1])
slL = pair(sleeve)
def cuff(hi):
    m = 260 if hi else 22; pr = outline([(-2, .97), (9, .97 + .075), (32, .97 + .075), (36, 1.0), (34, .93), (0, .93)][::1], [0, 0, 0, 0, 0, 0], True, hi, edge=.4 if 0 else None, arc=0) if 0 else [(-34, .99), (-33, 1.08), (-29, 1.11), (-2, 1.125), (5, 1.11), (8, 1.05), (6, .97), (1, .92), (-7, .905), (-8.5, .955)]
    if hi: q = np.array(pr); s = np.linspace(0, len(q), 150, endpoint=False); q = np.concatenate([q, q[:1]]); pr = np.c_[np.interp(s, np.arange(len(q)), q[:, 0]), np.interp(s, np.arange(len(q)), q[:, 1])]
    P = np.array([sring(1.0, k, m, o) for o, k in pr]); return _ringout(skin(P, wu=True), sring(1.0, 1.0, 60, -12))
cfL = pair(cuff)
# ---- who moves what
PAN = [("fl", F + .52), ("l", -.05), ("bl", .80), ("b", math.pi / 2), ("br", math.pi - .80), ("r", math.pi + .05), ("fr", F + math.tau - .52)]
def panels(V):
    a = (np.arctan2(V[:, 1] - 9, V[:, 0]) - F) % math.tau; c = np.array([(x - F) for _, x in PAN]); W = {n: np.zeros(len(V)) for n, _ in PAN}; W["fl"] += a <= c[0]; W["fr"] += a > c[-1]
    for i in range(len(c) - 1): q = (a > c[i]) & (a <= c[i + 1]); k = smooth(c[i], c[i + 1], a); W[PAN[i][0]] += q * (1 - k); W[PAN[i + 1][0]] += q * k
    return [("p_" + n, w) for n, w in W.items()]
def capew(k0):
    def f(V): x = np.abs(V[:, 0]); k = smooth(70, 190, x) * k0; s = V[:, 0] > 0; return [("body", 1 - k), ("arm_l", k * s), ("arm_r", k * ~s)]
    return f
bdL = bend_weights((.43, 0, -.9), (152, -4, 450), 46, "arm_l", "fore_l"); bdR = bend_weights((-.43, 0, -.9), (-152, -4, 450), 46, "arm_r", "fore_r")
parts = [Part("robe", rb, "robe", panels, 1.0, sheet=70), Part("hem", hem, "bronze", panels, 1), Part("edge_l", eL, "bronze", "p_fl", 1.05), Part("edge_r", eR, "bronze", "p_fr", 1.05), Part("eriv_l", edgeriv(1), "stud", "p_fl", 1), Part("eriv_r", edgeriv(-1), "stud", "p_fr", 1), Part("inner", inner, "inner", "p_b", .6, sheet=70), Part("innerhem", innerhem, "ihem", ihw, .7),
         Part("cape1", cap1, "robe", capew(.5), 1.05, sheet=70), Part("cape2", cap2, "robe", capew(.72), 1.05, sheet=70), Part("roll1", rol1, "robe", capew(.5), .9), Part("roll2", rol2, "robe", capew(.72), .9), Part("hood", hood, "hood", "head", 1.25), Part("eyes", eyes, "eyes", "eyes", 1.2, noao=True),
         Part("clasp", clasp, "gold", "body", 1.4), Part("ears", ears, "gold", "body", 1.2), Part("link", link, "gold", "chain", 1.1), Part("chain", chain, "gold", "chain", .6, noao=True), Part("tong", tong, "gold", "clap", 1.2), Part("ball", ball, "ball", "clap", 1.45),
         *[Part(n + s, q if s == "l" else mirrored(q), m, w if s == "l" else w2, r) for s in "lr" for n, q, m, w, w2, r in (("sleeve_", slL, "sleeve", bdL, bdR, .95), ("cuff_", cfL, "bronze", "fore_l", "fore_r", 1.1))]]
# ---- paint
def CLOTH(t):
    """Calm dark plum, rubbed to bare orange thread along the ridges."""
    t.ao = .34 + .66 * t.ao; t.near = .35 + .65 * t.near
    c, *r = heavy(t, [(8, 6, 12), (21, 17, 30), (39, 33, 53), (72, 65, 94)], (150, 148, 192), (5, 3, 8), fuzz=.05); b = np.clip(rel(t.broad, 95.5), -1, 1); f = np.clip(rel(t.fine, 97), 0, 1)
    st = noise(t.p * [1, 1, .4], 22, t.seed + 11, 3); q = smooth(.54, .72, st) * smooth(.1, .8, b) * smooth(.35, .8, t.ao); c = mix(c, np.array([84., 76, 108]) * (.45 + .75 * sun(t.n))[:, None], q * .38 + .22 * smooth(.35, .95, b))
    c = c * (1 - .42 * smooth(.1, .9, -b))[:, None]; fl = smooth(130, 20, t.p[:, 2]) * smooth(.46, .66, noise(t.p * [1, 1, .5], 24, t.seed + 5, 3)) * smooth(.3, .7, t.ao) * smooth(-.2, .5, b); r[1] = r[1] * .4; return (mix(c, np.array([128., 100, 116]) * (.45 + .7 * sun(t.n))[:, None], fl * .42), *r)
def RIM(t): c, *r = CLOTH(t); return (mix(c, np.array([176., 182, 224]) * (.45 + .6 * sun(t.n))[:, None], .22 + .40 * smooth(.40, .70, noise(t.p, 24, t.seed, 3))), *r)
def dark(c, k, col=(8, 5, 7)): return mix(c, np.asarray(col, float), np.clip(k, 0, 1))
def ROBE(t):
    c, h, g, e, m = CLOTH(t); a = t.p[:, :2] - [0, 9]; ins = (t.n[:, :2] * unit(a)).sum(1) < -.12; z = t.p[:, 2]; cy = (RB[1](z) + RB[2](z)) / 2; an = np.arctan2((t.p[:, 1] - cy) / (RB[2](z) - RB[1](z)) * 2, t.p[:, 0] / RB[0](z)); s_ = np.abs(np.sin(foldx(an, z))); w = np.clip((560 - z) / 300, 0, 1) * smooth(.05, .22, adist(an, F) - gap(z)); c = c * (1 - w * (.62 - .66 * smooth(.0, .62, s_)))[:, None]; c = mix(c, np.array([134., 128, 176]) * (.5 + .6 * sun(t.n))[:, None], smooth(.90, 1, s_) * w * (.18 + .30 * smooth(.42, .62, noise(t.p * [1, 1, .3], 30, 77, 2)))); k = np.where(ins, .86 - .25 * smooth(120, 10, t.p[:, 2]), 0); q, own = lining(t, c); w = np.where(ins, 1., 0.); return mix(c, q * .10, w), h, g * (1 - w), e + 0 * own, m
def INNER(t): c, h, g, e, m = CLOTH(t); k, own = lining(t, c); return k, h, g * 0, own, m
def HOOD(t):
    c, h, g, e, m = CLOTH(t); x, y, z = t.p.T; k = smooth(.60, .98, np.maximum(0, -((t.n * unit(t.p - np.array([0, -20, 655.]))).sum(1))) + .75) * (y > -134); k = np.maximum(k, (np.abs(x) < 56) * (y > -98) * (y < -68) * (z > 600) * (z < 716) * (t.n[:, 1] < -.3)); ry = np.interp(z, [589, 610, 650, 706, 738], [-115, -96, -100, -132, -145]); rim = smooth(16, 3, np.abs(y - ry - 1)) * (1 - k) * (t.n[:, 1] < .2)
    c = mix(c, np.array([166., 166, 208]) * (.5 + .6 * sun(t.n))[:, None], smooth(.3, .9, np.clip(rel(t.fine, 95), 0, 1)) * .45 * (1 - k)); c = mix(c, np.array([190., 200, 240]) * (.55 + .5 * sun(t.n))[:, None], rim * .85); return dark(c, k * .985, (3, 2, 4)), h, g * (1 - k), e, m
def SLV(t):
    c, h, g, e, m = CLOTH(t); p = t.p * [np.sign(t.p[:, 0].mean()), 1, 1]; n = t.n * [np.sign(t.p[:, 0].mean()), 1, 1]; u = np.clip(((p - SA) @ (SB - SA)) / ((SB - SA) @ (SB - SA)), 0, 1.1); ax = SA + np.outer(u, SB - SA) + np.outer(4 * u * (1 - u), [16, -2, 14.]); ins = (n * unit(p - ax)).sum(1); k = smooth(.0, -.35, ins) * (u > .4) * .93; return dark(c, k), h, g * (1 - k), e, m
BRZ = lambda t: iron(t, [(58, 24, 7), (122, 62, 18), (186, 104, 36), (240, 158, 72)], (255, 200, 110), (26, 10, 4), plate=30, gloss=.9, rust=.17); GOLD = lambda t: iron(t, [(70, 30, 6), (142, 74, 18), (206, 120, 38), (252, 180, 84)], (255, 216, 128), (32, 12, 4), plate=50, gloss=1.1, rust=.14)
def IHEM(t): c, *r = BRZ(t); return (c * .80, *r)
CR = [[(262, 560), (268, 575), (282, 583), (292, 593), (299, 602), (316, 617)], [(292, 593), (311, 570), (318, 563)], [(290, 597), (276, 616), (270, 628), (256, 634)], [(276, 616), (292, 630), (292, 643)], [(299, 602), (306, 612), (309, 622)]]
CRK = [np.array([(x - 287, z_, 0) for x, z_ in ((a, 615 - b) for a, b in l)], float) for l in CR]
def BALLP(t):
    c, h, g, e, m = GOLD(t); q = (t.p - BALL) @ RT; fr = q[:, 1] < 0; s = np.stack([q[:, 0], q[:, 2], 0 * q[:, 0]], 1); s = s + (np.stack([noise(s, 9, 3, 2), noise(s, 9, 4, 2), .5 + 0 * s[:, 0]], 1) - .5) * 4; d = np.full(len(c), 99.)
    for l in CRK: d = np.minimum(d, line_dist(s, l)[0])
    d = np.where(fr, d, 99); d = np.minimum(d, np.where(fr, 99, np.minimum(d * 0 + 99, 99))); r = np.linalg.norm(s[:, :2], axis=1); sh = 1.14 - .58 * smooth(10, 80, r - 12 * unit(q)[:, 2]) ; c = c * sh[:, None]
    c = mix(c, np.array([255., 206, 112]), smooth(4.5, 2, d) * .30); return mix(c, np.array([34., 13, 4]), smooth(1.9, .8, d) * .92), h, g * (1 - smooth(2, 1, d)), e, m
def EYEP(t): sg = np.sign(t.p[:, 0]); x, z = t.p[:, 0] - sg * EX, t.p[:, 2] - EZ; a = x * math.cos(ET) + z * sg * math.sin(ET); b = -x * sg * math.sin(ET) + z * math.cos(ET); d = np.hypot(a / 20, b / 7.2); return ramp(d, (0, (214, 246, 255)), (.55, (150, 214, 255)), (1.05, (70, 120, 236))).astype(float), None, 0 * d, .78 + 0 * d, 0 * d
FACES = [(-52, 206, 60, -.16), (56, 132, 64, .14), (-46, 74, 50, .10), (44, 326, 42, .12), (-36, 376, 34, -.10)]
def lining(t, c):
    """What is in there: black, a cold light that rises from the floor, and long faces of the voices it swallowed, pressing through the cloth."""
    x, y, z = t.p.T; g = smooth(250, 0, z) ** 1.3; fd = .5 + .5 * np.cos(x * .115 + 1.6 * np.sin(z * .008) + y * .02); st = noise(t.p * [1, 1, .25], 16, 77, 2)
    k = ramp(np.clip(g * (.45 + .55 * fd) + .10 * (st - .5), 0, 1), (0, (1, 1, 4)), (.25, (8, 8, 34)), (.6, (24, 34, 104)), (1, (66, 112, 196))).astype(float); own = .62 * g * (.5 + .5 * fd)
    for fx, fz, r, tl in FACES:
        u, w = (x - fx) * math.cos(tl) - (z - fz) * math.sin(tl), (x - fx) * math.sin(tl) + (z - fz) * math.cos(tl); u, w = u / r, w / r; hw = .60 - .20 * smooth(.0, -1, w) + .04 * smooth(.2, .7, w); d = np.hypot(u / hw, (w + .05) / 1.18); on = smooth(1.15, .35, d)
        # brow, cheekbones, the ridge of the nose, lit from below; hollow slanted eyes and a long open mouth
        L = .30 * smooth(.62, .40, np.abs(w - .46 - .10 * np.cos(u * 4))) + .50 * np.exp(-(((np.abs(u) - .34) / .13) ** 2 + ((w + .04) / .20) ** 2)) + .45 * np.exp(-((u / .07) ** 2)) * smooth(-.22, -.05, w) * smooth(.42, .2, w) + .42 * np.exp(-((d - .72) / .16) ** 2) * smooth(.1, -.6, w) + .16
        eye = smooth(1.0, .55, np.hypot((np.abs(u) - .25) / .155, (w - .20 - .22 * (np.abs(u) - .25)) / .13)); mouth = smooth(1.0, .6, np.hypot(u / .17, (w + .56) / .34)); hole = np.maximum(eye, mouth); far = .30 + .70 * smooth(420, 90, z)
        k = mix(k, np.array([150., 205, 250]), np.clip(on * L * 1.6, 0, 1) * far); k = mix(k, np.array([1., 1, 4]), on ** .5 * hole * .97); own = np.maximum(own, np.clip(on * L * 1.4, 0, .76) * far) * (1 - on ** .5 * hole * .9)
    return k, np.clip(own, 0, .74)
PAINT = {"robe": ROBE, "hem": BRZ, "edge_l": BRZ, "edge_r": BRZ, "eriv_l": GOLD, "eriv_r": GOLD, "inner": INNER, "innerhem": IHEM, "cape1": CLOTH, "cape2": CLOTH, "roll1": RIM, "roll2": RIM, "hood": HOOD, "eyes": EYEP, "clasp": GOLD, "ears": GOLD, "link": GOLD, "chain": GOLD, "tong": GOLD, "ball": BALLP, "sleeve_l": SLV, "sleeve_r": SLV, "cuff_l": BRZ, "cuff_r": BRZ}
PZ = 566.
def ppt(a): p = oval(RB, np.array([a]), np.array([PZ]), .75)[0]; return tuple(p)
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 480)), ("head", 1, (0, -20, 604)), ("eyes", 2, (0, 26, 662)), ("chain", 1, tuple(PV)), ("clap", 1, tuple(PV)), ("arm_l", 1, (112, 2, 540)), ("fore_l", 6, (152, -4, 450)), ("arm_r", 1, (-112, 2, 540)), ("fore_r", 8, (-152, -4, 450))] + [("p_" + n, 1, ppt(a)) for n, a in PAN]
