"""The thin gardener, sheet 23. Stilt legs, a watering can for a head and a mane of roots."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
SCALE = 7.6 / 982; FAR = 1500; TEX = 2048; GLOSS = 1024; F = -math.pi / 2; D2R = math.pi / 180
# ---- the can
CZ = [(0, 981), (17, 978), (21, 970), (18, 961), (12, 957), (12, 947), (22, 943), (46, 938), (62, 930)]
lid = turned(CZ, [0, 7, 6, 5, 3, 3, 4, 8, 0], seg=14, arc=0); rimT = turned([(58, 912), (67, 913), (71, 922), (67, 932), (58, 933)], [0, 4, 6, 4, 0], seg=20, arc=0)
can = turned([(61, 916), (62, 900), (65, 850), (67, 812)], [0, 6, 6, 0], seg=20, arc=0); rimB = turned([(40, 797), (70, 796), (75, 804), (72, 815), (62, 817)], [0, 4, 6, 4, 0], seg=20, arc=0)
SP0, SP1 = np.array([0, -54, 846.]), np.array([0, -146, 903.]); RD = unit(np.array([0, -.93, .37])); RC = np.array([0, -178, 910.])
spout = limb([SP0, SP0 * .55 + SP1 * .45, SP1], [31, 22, 13.5], lo=5, seg=12, round_=(False, False)); rose = turned([(11, -42), (15, -40), (16, -32), (25, -14), (37, -5), (39, 1), (36, 6), (0, 9)], [0, 3, 6, 8, 3, 4, 3, 0], RC, RD, up=(1, 0, 0), seg=18, arc=0); collar = turned([(26, -5), (33, -5), (35, 0), (33, 5), (24, 6)], [0, 3, 3, 3, 0], (0, -63, 853), unit(np.array([0, -.80, .55])), up=(1, 0, 0), seg=12, arc=0)
handle = sweep([(0, 52, 930), (0, 78, 938), (0, 104, 922), (0, 112, 888), (0, 100, 850), (0, 62, 824)], [(-17, -7), (17, -7), (17, 7), (-17, 7)], 5, lambda p: unit((p - [0, 60, 880]) * [0, 1, 1]), lo=10, arc=0)
neck = turned([(46, 760), (48, 800), (0, 800)], 0, seg=12, arc=0)
# ---- scarf
def V_(a): return np.clip(1 - np.abs((np.asarray(a) - F + math.pi) % math.tau - math.pi) / 1.05, 0, 1)
def sfold(a, z): q = z + 46 * V_(a) + 7 * np.sin(a * 2 + 1); return .11 * np.abs(np.sin((q - 742) * math.pi / 33)) ** .8 - .05 + .03 * V_(a) * smooth(770, 720, z)
scarf = drape([(752, -65, 65, -64, 62), (775, -63, 63, -62, 60), (802, -55, 55, -55, 54)], lambda a: 52 * V_(a) ** 1.15 + 3 * np.sin(3 * a), nu=18, nv=5, thick=9, folds=sfold, hi_n=(420, 160))
# ---- the coat
C0 = [(268, 77, 68), (285, 77, 68), (420, 68, 60), (560, 59, 54), (690, 62, 53), (735, 54, 48), (772, 34, 34)]; f_hx, f_hy = (PchipInterpolator([r[0] for r in C0], [r[i] for r in C0]) for i in (1, 2))
E0 = [(150, 122, 100), (210, 134, 112), (280, 134, 112), (350, 122, 104), (450, 100, 90), (600, 84, 72), (710, 70, 60), (760, 48, 46)]; e_hx, e_hy = (PchipInterpolator([r[0] for r in E0], [r[i] for r in E0]) for i in (1, 2))
coatU = bodyform([(z, -a, a, -b, b) for z, a, b in C0 if z >= 560] + [(540, -60, 60, -55, 55)], seg=18, lo_rows=7, n=2.2, hseg=380)
CR = [(z, -a, a, -b, b) for z, a, b in C0 if z <= 690]
coatL = drape(CR[:5], lambda a: 3 * np.sin(a * 5), nu=16, nv=5, thick=7, a0=lambda v: F + .02 + .15 * smooth(.42, 1, v), a1=lambda v: F + math.tau - .0 - .16 * smooth(.42, 1, v), folds=lambda a, z: .025 * np.sin(a * 7 + 1) * smooth(520, 300, z))
under = turned([(50, 300), (48, 500), (0, 500)], 0, seg=8, arc=0)
def cf(x, z, o=0): h = float(f_hx(max(z, 268))); return np.array([x, -float(f_hy(max(z, 268))) * math.sqrt(max(0, 1 - (x / h) ** 2)) - o, z])
btn = group([rivet(cf(3, z, 1), (0, -1, .05), 12.5, 9, seg=9) for z in (672, 622, 505)])
flap = sweep([cf(9, 640, 3), cf(9, 560, 3), cf(10, 470, 4), cf(14, 380, 4), cf(20, 290, 4)], [(-9, -4), (7, -4), (7, 4), (-9, 4)], 3, (0, -1, 0), lo=6, arc=0)
BA = np.linspace(0, math.tau, 40, endpoint=False); belt = sweep([(66 * math.cos(a), 62 * math.sin(a), 568) for a in BA], [(-5, -17), (4, -17), (5, 0), (4, 17), (-5, 17)], 2, lambda p: np.tile([0, 0, 1.], (len(p), 1)), closed=True, lo=20, arc=0)
BY = -70; bk = group([sweep([(2 + 31 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .38, BY, 569 + 27 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .38) for a in np.linspace(0, math.tau, 24, endpoint=False) + .13], [(-8, -7), (8, -7), (8, 7), (-8, 7)], 4, (0, -1, 0), closed=True, lo=16, arc=0), limb([(-26, BY - 5, 569), (8, BY - 9, 569)], [5, 4.5], lo=2, seg=6)])
# ---- arms
SH, EL, WR = np.array([76, 2, 716.]), np.array([116, 4, 604.]), np.array([146, -2, 512.]); FD = unit(WR - EL)
armL = limb([SH - [6, 0, -14], SH * .5 + EL * .5, EL, WR + FD * 6], [15, 16.5, 17, 19], lo=8, seg=10); cuffL = turned([(18, -28), (31, -29), (35, -24), (34, 22), (31, 28), (22, 28), (20, 20)], [0, 4, 5, 5, 4, 3, 0], WR - FD * 2, FD, up=(0, 1, 0), seg=14, arc=0)
CB = unit(np.array([.80, -.55, .2])); cbtn = rivet(WR + CB * 33 + [0, 0, 4], CB, 11, 8, seg=7)
def handL():
    c = Clay(7); w = WR + FD * 24; c.line([w, w + [4, -2, -22]], [18, 19], k=6); c.box(w + [6, -8, -52], (13, 31, 24), 11, R(0, 0, 0) if False else None, k=9)
    for i, (y, l) in enumerate(((-36, 50), (-19, 62), (-1, 60), (16, 48))): b = w + [8, y, -66]; c.line([b, b + [3, -2, -l * .5], b + [-7, -3, -l]], [11, 10.6, 8], k=2)
    c.line([w + [-2, -30, -34], w + [-20, -38, -56], w + [-22, -38, -84]], [11, 10, 7.5], k=5); h = c.mesh(1.8, 1); h.V = w + (h.V - w) * 1.12; return h, lighten(h, 440)
from rig import R
# ---- legs
LX = 34; legL = turned([(20, 60), (20.5, 110), (21, 200), (23, 300), (24, 400), (0, 405)], 0, (LX, 2, 0), seg=10, arc=0); lcuff = turned([(24, 94), (33, 94), (36, 99), (34, 116), (36, 134), (33, 139), (22, 139)], [0, 4, 4, 6, 4, 4, 0], (LX, 4, 0), seg=14, squash=(.95, 1.03), arc=0)
def boot():
    c = Clay(12).cap((LX, 8, 100), (LX + 3, 10, 58), 25, 30); c.cap((LX + 5, 14, 46), (LX + 14, -20, 40), 34, 36); c.ball((LX + 24, -56, 38), (45, 44, 34)); c.box((LX + 20, -20, -26), (200, 200, 44), 0, k=0, cut=True); return clay(c, 340, 2.2, 1)
def sole(hi):
    a = np.linspace(0, math.tau, 220 if hi else 22, endpoint=False); y = np.sin(a); w = 50 + 5 * np.clip(-y, 0, 1) - 12 * np.clip(y, 0, 1); P = lambda k, z: np.stack([LX + 22 - 6 * y * 1.4 + w * k * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8, -27 + 78 * k * np.sign(y) * np.abs(y) ** .85, np.full(len(a), float(z))], 1)
    r = [(.96, 0), (1, 3), (1, 20), (.95, 24)] if not hi else [(.93, 0), (.97, .5), (1, 3)] + [(1, z) for z in np.linspace(4, 19, 10)] + [(.985, 22), (.95, 24), (.9, 24.5)]
    return outward(skin(np.array([P(k, z) for k, z in r]), cap=(True, True)))
# ---- roots.  Every one is a line of (angle, height, how far out 0..1)
rng = np.random.default_rng(23)
def place(a, z, k, r): z_ = max(z, 268); hx = float(f_hx(min(z_, 772))) + r * .62; hy = float(f_hy(min(z_, 772))) + r * .55; ex = max(float(e_hx(np.clip(z, 150, 760))), hx); ey = max(float(e_hy(np.clip(z, 150, 760))), hy); return np.array([(hx + (ex - hx) * k) * math.cos(a), (hy + (ey - hy) * k) * math.sin(a), z])
def fr(pts, ks, back=False):      # traced on the sheet: front x or back x, row
    o = []; q = np.array(pts, float); xs = q[:, 0].copy()
    for _ in range(2): xs[1:-1] = (xs[:-2] + 2 * xs[1:-1] + xs[2:]) / 4
    q[:, 0] = xs + 1.4 * (q[:, 0] - xs); pts = q
    for (x, row), k in zip(pts, np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(ks)), ks)):
        z = 1000. - row; x = (x - 303) if not back else -(x - 1222); w = place(0, z, k, 11)[0]; c = float(np.clip(x / w, -.98, .98)); a = math.acos(c); o.append((a if back else -a, z, k))
    return o
FRONT = [([(262, 262), (268, 310), (246, 360), (238, 405), (250, 450), (258, 500), (236, 550), (218, 600), (205, 660), (196, 710), (176, 757)], (.1, .3, .6, 1), 12, 9), ([(258, 452), (270, 505), (264, 560), (240, 610), (232, 670), (222, 730), (197, 775), (214, 825)], (.3, .6, .9, 1), 15, 6), ([(268, 462), (276, 520), (290, 580), (270, 635), (262, 690), (272, 752)], (.1, .4, .6, .6), 10, 5), ([(276, 268), (290, 308), (276, 348), (289, 386)], (.05, .1), 7, 4), ([(250, 270), (238, 320), (250, 352), (236, 398)], (.1, .4), 8, 5),
         ([(345, 262), (357, 310), (349, 360), (346, 405), (358, 450), (350, 505), (366, 560), (376, 610), (352, 660), (366, 710), (392, 757), (377, 824)], (.1, .3, .5, .9, 1), 12, 7), ([(338, 462), (354, 520), (388, 572), (404, 630), (400, 690), (428, 735), (418, 788)], (.2, .6, 1, 1), 12, 6), ([(329, 268), (331, 310), (344, 346), (338, 384)], (.05, .1), 7, 4), ([(346, 520), (330, 560), (336, 610)], (.1, .2), 7, 4), ([(362, 610), (336, 655), (352, 700), (340, 757)], (.5, .5, .7), 9, 5), ([(366, 275), (384, 320), (374, 372), (392, 410)], (.4, .8), 8, 5)]
BACK = [([(1216, 231), (1200, 310), (1164, 350), (1162, 400), (1146, 460), (1126, 530), (1112, 600), (1132, 660), (1122, 710), (1100, 785)], (.1, .4, .8, 1), 12, 6), ([(1218, 231), (1212, 350), (1182, 425), (1186, 480), (1222, 545), (1230, 590), (1190, 640), (1168, 690), (1190, 745), (1170, 800)], (.2, .5, .8, 1), 16, 6), ([(1228, 231), (1234, 318), (1274, 360), (1290, 410), (1266, 455), (1270, 510), (1296, 570), (1302, 625)], (.1, .5, .7, .9), 15, 8), ([(1242, 390), (1240, 450), (1266, 535), (1294, 600), (1300, 650), (1288, 700), (1326, 752), (1304, 825)], (.3, .6, .9, 1), 13, 6), ([(1276, 231), (1302, 320), (1318, 395), (1306, 465), (1322, 550), (1342, 630), (1332, 700), (1346, 765)], (.2, .7, 1, 1), 11, 5), ([(1248, 540), (1262, 630), (1246, 690), (1282, 740), (1268, 800)], (.3, .6, .9), 12, 6), ([(1160, 470), (1150, 560), (1166, 640), (1140, 730), (1148, 822)], (.4, .8, 1), 12, 6), ([(1210, 560), (1206, 640), (1222, 700), (1212, 725)], (.2, .4), 8, 4), ([(1186, 231), (1170, 300), (1150, 330), (1146, 390)], (.2, .7), 9, 5)]
RT = [(fr(p, k), a * 1.25, b * 1.35) for p, k, a, b in FRONT] + [(fr(p, k, True), a * 1.2, b * 1.35) for p, k, a, b in BACK]
for s in (1, -1):      # down both sides
    for j, (a0, z0, z1, r0, r1, am, ph) in enumerate(((-20, 768, 192, 14, 8, 17, .3), (12, 768, 178, 15, 8, 18, .8), (42, 768, 215, 13, 7, 16, 1.4), (-12, 540, 186, 14, 8, 10, 6.4), (27, 505, 228, 12, 7, 10, 7.6))):
        n = 11; o = []
        for i in range(n): u = i / (n - 1); o.append(((a0 + am * (.45 + .75 * u) * math.sin(ph + u * (15.0 if z0 > 600 else 10.0) + s * .3) - (4 if s > 0 else -4)) * D2R, z0 + (z1 - z0) * u, min(1, .25 + 1.3 * u + .12 * j / 6)))
        RT.append(([(a if s > 0 else math.pi - a, z, k) for a, z, k in o], r0, r1))
for i in range(7):      # thin ones in the gaps
    a = (-1.05 + math.tau * i / 7 + rng.uniform(-.1, .1)); z0 = rng.uniform(430, 700); L = rng.uniform(190, 300)
    if abs((a - F + math.pi) % math.tau - math.pi) < .95: continue
    ph = rng.uniform(0, 6); RT.append(([(a + .17 * math.sin(ph + u * 9), z0 - L * u, .15 + .75 * u) for u in np.linspace(0, 1, 7)], 10, 5))
def a0_(l): return l[0][0] * 7 + l[-1][1]
def root(line, r0, r1):
    P = np.array([place(a, z, k, r0) for a, z, k in line]); n = len(P); u = np.linspace(0, 1, n); m = .35 if r0 > 9 else .3
    rad = [max((r0 * (1 - .06 * i) if x < .55 else r0 + (r1 - r0) * ((x - .55) / .45) ** 1.3) * ((.72 + .28 * min(1, x / .2)) if line[0][1] > 690 else (.30 + .70 * smooth(0, .16, x))), 2) for i, x in zip([0] * n, u)]; rad[-1] = 2.2
    for i in range(1, n): o = unit(P[i] * [1, 1, 0]); P[i] = P[i] + o * 7 * u[i] * math.sin(i * 1.9 + a0_(line))
    o = unit(P[-1] * [1, 1, 0]); w = np.cross([0, 0, 1.], o) * (1 if math.sin(3 * a0_(line)) > 0 else -1); P = np.concatenate([P, [P[-1] + o * r0 * .15 + w * r0 * .55 - np.array([0, 0, r0 * 1.7])]]); rad.append(2.6); rad[-2] = max(r1 * .95, 4)
    return tube(P, rad, 6 if r0 >= 13 else 5, 27 if r0 >= 13 else 31)
def tube(P, rad, seg, step):
    """A soft tapering tube. The light one gets its rings where the line bends."""
    P = np.asarray(P, float); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = PchipInterpolator(s0 / s0[-1], rad); L = s0[-1]; c = curve(P, 1.6); from scipy.ndimage import gaussian_filter1d; e0, e1 = c[0].copy(), c[-1].copy(); c = gaussian_filter1d(c, 9 if L > 150 else 4, axis=0, mode='nearest'); c[0], c[-1] = e0, e1; d = unit(np.gradient(c, axis=0)); bend = np.linalg.norm(np.gradient(d, axis=0), axis=1); from scipy.ndimage import gaussian_filter1d; bend = gaussian_filter1d(bend, 6); w = .30 + 1.0 * bend / max(bend.mean(), 1e-6); w = np.cumsum(w); w = (w - w[0]) / (w[-1] - w[0]); u = np.linspace(0, 1, len(c)); mid = P.mean(0) * [1, 1, 0]; UP = unit(mid + 1e-6)
    def one(hi):
        if hi: q, t = c, u
        else: t = np.interp(np.linspace(0, 1, max(5, int(L / step) + 1)), w, u); q = np.stack([np.interp(t, u, c[:, k]) for k in range(3)], 1)
        T = np.stack([np.interp(t, u, d[:, k]) for k in range(3)], 1); T = unit(T); X = unit(np.cross(np.broadcast_to(UP, T.shape), T)); Y = np.cross(T, X); n = 48 if hi else seg; a = np.arange(n) / n * math.tau + (0 if hi else math.pi / 2); g = f(t)[:, None] * (1 if hi else 1.05); return outward(skin(q[:, None] + X[:, None] * (np.cos(a) * g)[..., None] + Y[:, None] * (np.sin(a) * g)[..., None], cap=(True, True)))
    return pair(one)
ROOTS = [root(*q) for q in RT]; NR = [(len(q[0].V), len(q[1].V)) for q in ROOTS]
def quad(l): a = np.mean([math.cos(q[0]) for q in l]), np.mean([math.sin(q[0]) for q in l]); return ("f" if a[1] < 0 else "b") + ("l" if a[0] > 0 else "r")
GR = {q: [i for i, r in enumerate(RT) if quad(r[0]) == q] for q in ("fl", "fr", "bl", "br")}
def rootw(q):
    def f(V):
        z = V[:, 2]; c = smooth(560, 690, z); m = smooth(545, 420, z); t = smooth(345, 235, z); return [("chest", c), ("body", (1 - c) * (1 - m)), ("m_" + q, m * (1 - t)), ("t_" + q, t)]
    return f
# short ones over the shoulders and round the arms
def shroot(): return group([tube([(58, -14, 744), (90, -18, 738), (106, -22, 716), (100, -26, 690), (108, -28, 664), (103, -30, 640)], [11, 13, 11, 8, 6, 2.5], 6, 26), tube([(62, 30, 744), (94, 30, 734), (109, 26, 708), (103, 30, 680), (112, 32, 652)], [10, 12, 10, 7, 2.5], 6, 26)])
def armroot(): return limb([(88, -18, 700), (104, -20, 676), (122, -10, 652), (130, 8, 634), (124, 20, 612)], [8, 8.5, 7.5, 6, 2], lo=8, seg=6)
# ---- moss
def moss(pts, tris, r=9, jit=3, seed=1, step=2.0):
    g = np.random.default_rng(seed); c = Clay(2.6)
    for p in pts: c.ball(np.asarray(p, float) + g.uniform(-jit, jit, 3), r * g.uniform(.85, 1.35))
    return clay(c, tris, step, 1)
def dome(c, r, n, seed, low=-.35):
    g = np.random.default_rng(seed); o = []
    for i in range(n): z = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996; q = math.sqrt(max(0, 1 - z * z)); o.append(np.asarray(c, float) + np.asarray(r, float) * [q * math.cos(a), q * math.sin(a), z])
    return o
mossS = moss(dome((73, 8, 732), (34, 44, 22), 40, 3) + [(80, -30, 716), (86, -34, 706), (72, 46, 712), (80, 52, 700), (74, 52, 690), (98, 10, 712)], 420, 9, 3, 5)
def ona(a, z, r=66): return (r * math.cos(a), r * math.sin(a), z)
cm = [ona(a, 934 + 5 * math.sin(3 * a), 57) for a in np.linspace(0, math.tau, 22, endpoint=False)] + [ona(a, 940, 42) for a in np.linspace(0, math.tau, 13, endpoint=False) + .2] + [ona(a, 918, 70) for a in (-.1, .1, .3, .55, 2.6, 2.9, 1.2, 1.9, 3.6, 3.9)] + [ona(a, z, 69) for a, z in ((-.5, 926), (-.42, 912), (-.38, 899), (-.33, 886), (-.55, 911), (-.2, 912), (-.24, 900), (-.42, 888), (2.75, 903), (2.95, 902), (2.85, 890), (.2, 904), (.35, 905))]
cb = [ona(a, z, 69) for a, z in ((.0, 845), (.12, 838), (.28, 842), (.42, 836), (.55, 846), (.1, 824), (.25, 826), (.4, 820), (.55, 826), (.68, 834), (.3, 856), (.42, 808), (.55, 812), (.72, 820), (-.12, 830), (.18, 852))] + [ona(math.pi - a, z, 69) for a, z in ((.0, 845), (.14, 836), (.28, 840), (.1, 824), (.25, 822), (.42, 828), (-.12, 830), (.16, 854), (-.2, 818), (.05, 812))]
mossC = moss(cm, 480, 8.5, 2.5, 7); mossB = moss(cb, 320, 8.5, 2.5, 8)
def rootmoss(i, u, n=9, r=8, seed=0):
    l = RT[i][0]; j = u * (len(l) - 1); k = int(j); a = [l[k][q] + (l[min(k + 1, len(l) - 1)][q] - l[k][q]) * (j - k) for q in range(3)]; g = np.random.default_rng(seed + i); p = place(*a, RT[i][1]); o = unit(p * [1, 1, 0]); t = np.cross([0, 0, 1], o); return [p + o * (6 + 3 * g.uniform()) + t * 17 * math.sin(q * 2.4) * math.sqrt((q + .5) / n) + np.array([0, 0, 22.]) * math.cos(q * 2.4) * math.sqrt((q + .5) / n) for q in range(n)]
MS = {"fl": [], "fr": [], "bl": [], "br": []}
nF = len(FRONT)
for i, u, n in ((0, .72, 10), (5, .28, 10), (6, .82, 9), (nF + 0, .28, 9), (nF + 2, .62, 11), (nF + 0, .82, 9), (nF + 4, .72, 9), (nF + 5, .75, 7), (nF + 9, .75, 9), (nF + 9 + 2, .55, 10), (nF + 9 + 5 + 1, .55, 9), (nF + 9 + 3, .72, 9), (1, .15, 6)): MS[quad(RT[i][0])] += rootmoss(i, u, n)
mossR = {q: moss(v, 95 * max(1, len(v) // 9), 7.8, 2, 11) for q, v in MS.items()}
HL = handL(); BT = boot(); SO = pair(sole); SR = shroot(); AR = armroot()
def coatw(V): z = V[:, 2]; c = smooth(560, 690, z); k = smooth(470, 330, z); return [("chest", c), ("body", (1 - c) * (1 - k)), ("skirt", k)]
def legw(sd):
    def f(V): z = V[:, 2]; k = smooth(262, 208, z); q = smooth(100, 78, z); return [("leg_" + sd, 1 - k), ("shin_" + sd, k * (1 - q)), ("foot_" + sd, q)]
    return f
def bootw(sd):
    def f(V): q = smooth(98, 74, V[:, 2]); return [("shin_" + sd, 1 - q), ("foot_" + sd, q)]
    return f
sw = lambda sd: bend_weights((.32, 0, -.95) if sd == "l" else (-.32, 0, -.95), EL if sd == "l" else EL * [-1, 1, 1], 24, "arm_" + sd, "fore_" + sd)
parts = [Part("lid", lid, "cu", "head", 1), Part("rimT", rimT, "cu", "head", 1), Part("can", can, "green", "head", 1.15), Part("rimB", rimB, "cu", "head", 1), Part("spout", spout, "green", "head", 1), Part("rose", rose, "cu", "head", 1.3), Part("collar", collar, "green", "head", .8), Part("handle", handle, "green", "head", 1), Part("neck", neck, "dark", "chest", .4), Part("scarf", scarf, "cloth", "chest", 1.1, sheet=70),
         Part("coatU", coatU, "coat", coatw, .9), Part("coatL", coatL, "coat", coatw, .8, sheet=70), Part("under", under, "dark", "body", .3), Part("btn", btn, "gold", coatw, 1), Part("flap", flap, "coat", coatw, .8), Part("belt", belt, "strap", "body", .8), Part("bk", bk, "gold", "body", 1.2),
         *[Part("roots_" + q, group([ROOTS[i] for i in GR[q]]), "root", rootw(q), .85) for q in GR], *[Part("mossr_" + q, mossR[q], "moss", rootw(q), .8) for q in MS], Part("mossC", mossC, "moss", "head", .9), Part("mossB", mossB, "moss", "head", .9)]
for sd in "lr":
    m = (lambda p: p) if sd == "l" else mirrored
    parts += [Part("arm_" + sd, m(armL), "coat", sw(sd), .9), Part("cuff_" + sd, m(cuffL), "cuff", "fore_" + sd, 1), Part("cbtn_" + sd, m(cbtn), "gold", "fore_" + sd, 1), Part("hand_" + sd, m(HL), "glove", "fore_" + sd, 1.05), Part("shr_" + sd, m(SR), "root", "chest", .9), Part("armr_" + sd, m(AR), "root", sw(sd), .8), Part("mossS_" + sd, m(mossS), "moss", "chest", .9), Part("leg_" + sd, m(legL), "leg", legw(sd), .6), Part("lcuff_" + sd, m(lcuff), "cuff", "shin_" + sd, .9), Part("boot_" + sd, m(BT), "boot", bootw(sd), .95), Part("sole_" + sd, m(SO), "sole", "foot_" + sd, .85)]
# ---- paint
CU = lambda t: iron(t, [(64, 26, 11), (142, 70, 30), (210, 116, 54), (255, 172, 96)], (255, 192, 118), (34, 13, 6), plate=40, gloss=.85, rust=.18)
GD = lambda t: iron(t, [(70, 30, 8), (142, 74, 22), (206, 120, 44), (252, 176, 86)], (255, 212, 128), (40, 16, 5), plate=60, gloss=1.1, rust=.08, dent=.5)
def green(t):
    c, h, gl, e, m = iron(t, [(96, 8, 34), (182, 18, 56), (240, 44, 82), (255, 128, 136)], (255, 196, 170), (24, 3, 9), plate=44, gloss=.72, rust=.08); cu = CU(t)[0]
    k = smooth(.80, .86, noise(t.p, 26, t.seed + 5, 3) + .08 * smooth(.1, .5, rel(t.fine, 95))); from paint import cells
    d1, d2, idn = cells(t.p + 5 * (noise(t.p, 14, t.seed + 9, 2)[:, None] - .5), 40, t.seed + 3, .95, .2); ln = smooth(.030, .010, d2) * smooth(.50, .62, noise(t.p, 40, t.seed + 4, 2)); c = mix(c, cu * .85, np.maximum(k * .75, ln * .9)); c = mix(c, c * .5, 0 * k); return c, h, gl, e, m
def canp(t):
    c, *r = green(t); a = np.arctan2(t.p[:, 1], t.p[:, 0])
    for sg in (0, 1):      # a deep crack down each side
        a0 = -.42 if sg == 0 else math.pi + .42; q = np.stack([(a - a0 + math.pi) % math.tau - math.pi, t.p[:, 2]], 1); q[:, 0] *= 66; q = np.c_[q, 0 * a]; d, s = line_dist(q, np.array([(-2, 878, 0), (3, 868, 0), (-3, 858, 0), (3, 846, 0), (0, 836, 0)], float)); w = 2.2 * np.sin(np.clip(s, .05, .95) * math.pi) + .6; c = mix(c, CU(t)[0], smooth(w + 4, w + 1.5, d) * .8); c = mix(c, np.array([26., 11, 5]), smooth(w + .8, w - .8, d))
    # two slanted eyes burn through the tin, one on each side of the spout: this is a face, not a can
    h, gl, e, m = r; e = np.zeros(len(a)) + (e if e is not None else 0); gl = np.zeros(len(a)) + gl
    for sg in (-1, 1):
        u = ((a + math.pi / 2 - sg * .66 + math.pi) % math.tau - math.pi) * 66 * sg; v = t.p[:, 2] - 884; x = u * C_(.42) + v * S_(.42); y = -u * S_(.42) + v * C_(.42); d = np.hypot(x / 25, (y + 3) / 18.5); cut = smooth(7.5, 5.0, y); k = smooth(1.04, .94, d) * cut; rim = smooth(1.42, 1.28, d) * smooth(12.5, 9.5, y); c = mix(c, np.array([24., 4, 10]), rim); c = mix(c, mix(np.array([255., 176, 40]), np.array([255., 246, 170]), smooth(.95, .35, d)), k); e = np.maximum(e, .85 * k); gl = gl * (1 - .6 * rim)
    return c, h, gl, e, m
C_, S_ = math.cos, math.sin
def rosep(t):
    c, h, gl, e, m = CU(t); d = t.p - RC; X, Y = d[:, 0], d @ np.cross([1., 0, 0], RD); up = (d @ RD) > 2
    for i in range(7): x0, y0 = (0, 0) if i == 6 else (21.5 * math.cos(i * math.pi / 3 + math.pi / 6), 21.5 * math.sin(i * math.pi / 3 + math.pi / 6)); q = np.hypot(X - x0, Y - y0); k = up * 1.; c = mix(c, np.array([255., 196, 122]), smooth(8.2, 7.2, q) * k * .6); c = mix(c, np.array([26., 10, 5]), smooth(6.6, 5.6, q) * k); gl = gl * (1 - smooth(8, 6, q) * k)
    return c, h, gl, e, m
CT = [(32, 13, 62), (72, 32, 130), (122, 64, 202), (184, 128, 252)]
COAT = lambda t: heavy(t, CT, (170, 120, 230), (9, 4, 16), fuzz=.12)
def veined(base, col, k=.4, size=26):      # pale creases as on the sheet
    from paint import cells
    def f(t): c, *r = base(t); d1, d2, idn = cells(t.p + 8 * (noise(t.p, 18, t.seed + 9, 2)[:, None] - .5), size, t.seed + 3, .95, .2); ln = smooth(.05, .012, d2) * smooth(.48, .62, noise(t.p, size * 1.4, t.seed + 4, 2)); return (mix(c, np.asarray(col, float) * (.55 + .6 * sun(t.n))[:, None], ln * k), *r)
    return f
CUFF = veined(lambda t: iron(t, [(92, 58, 10), (176, 120, 20), (236, 176, 44), (255, 220, 104)], (255, 232, 150), (44, 26, 5), plate=50, gloss=.22, rust=.14, dent=.35), (226, 146, 90), .45)
GLOVE = veined(lambda t: heavy(t, [(70, 6, 26), (140, 16, 46), (200, 36, 70), (244, 96, 112)], (255, 150, 150), (24, 3, 9), k=1.12), (250, 130, 140), .35, 34)
BOOT0 = veined(lambda t: heavy(t, [(28, 12, 5), (70, 35, 16), (122, 67, 32), (212, 130, 66)], (240, 156, 82), (15, 6, 2), fuzz=.05), (236, 150, 80), .5, 34)
def BOOT(t):      # a polished toe
    c, h, gl, e, m = BOOT0(t); f = np.clip(t.n[:, 2] * .80 - t.n[:, 1] * .55, 0, 1) ** 3 * smooth(.35, .8, t.ao) * smooth(150, 20, t.p[:, 2]); return mix(c, np.array([246., 162, 88]), f * .75), h, .3 + .3 * f, e, m
def rootp(t):
    big = noise(t.p, 70, t.seed, 2); s = noise(t.p * [1, 1, .15], 6.5, t.seed + 3, 3); o = unit(t.p * [1, 1, 0]); lit_ = unit(o + np.array([-.28, 0, .42])); f = np.clip((t.n * lit_).sum(1), -1, 1); v = .10 + .74 * smooth(-.15, 1.0, f) ** 1.25 + .14 * (big - .5) + .42 * (s - .5) * smooth(-.1, .6, f); v = v * (.34 + .66 * smooth(.08, .80, t.ao)) * (.62 + .38 * smooth(.10, .60, t.near))
    c = ramp(v, (0, (52, 32, 22)), (.26, (134, 98, 62)), (.52, (200, 162, 108)), (.80, (240, 212, 156)), (1, (255, 238, 196))).astype(float); g = smooth(.77, .84, noise(t.p, 34, t.seed + 8, 2)) * .4; c = mix(c, np.array([150., 136, 24]) * (.4 + .8 * v)[:, None], g); return c, None, .16 + 0 * v, 0 * v, 0 * v
def mossp0(t):
    n = t.n; v = .10 + .62 * sun(n) ** 1.1 + .20 * np.clip(rel(t.broad), -1, 1) + .10 * (noise(t.p, 30, t.seed, 2) - .5); v = v * (.30 + .70 * smooth(.12, .95, t.ao)); c = ramp(v, (0, (46, 44, 2)), (.32, (112, 102, 5)), (.60, (176, 160, 12)), (.95, (236, 214, 58))).astype(float); c = mix(c, np.array([52., 50, 2]), smooth(.5, .15, t.near) * .6); return c, None, .12 + 0 * v, 0 * v, 0 * v
CLOTH0 = lambda t: heavy(t, [(92, 58, 10), (176, 120, 20), (236, 176, 44), (255, 220, 104)], (255, 232, 150), (44, 26, 5), fuzz=.14)
def CLOTH(t):      # every fold gets a light back and a dark throat
    c, *r = CLOTH0(t); a = np.arctan2(t.p[:, 1], t.p[:, 0]); z = t.p[:, 2]; q = z + 46 * V_(a) + 7 * np.sin(a * 2 + 1); k = np.abs(np.sin((q - 742) * math.pi / 33)); return (mix(c * (.56 + .54 * smooth(.0, .7, k))[:, None], np.array([250., 190, 130]), smooth(.85, .98, k) * .18 * sun(t.n)), *r)
DK = lambda t: heavy(t, [(8, 4, 3), (18, 10, 7), (30, 18, 12), (44, 28, 20)])
def coatl(t):
    c, *r = COAT(t); z = t.p[:, 2]; c = mix(c, np.array([170., 116, 224]) * (.6 + .5 * sun(t.n))[:, None], smooth(276, 271, z) * .5); return (c, *r)
def lidp(t):
    c, h, gl, e, m = CU(t); g = green(t)[0]; r_ = np.hypot(t.p[:, 0], t.p[:, 1]); return mix(c, g, smooth(24, 28, r_)), h, gl, e, m
def handlep(t): c, *r = green(t); q = t.p - np.array([0, 60, 880.]); k = np.maximum(smooth(.25, .6, rel(t.fine, 95)), smooth(.58, .66, noise(t.p, 22, 3, 2))); return (mix(c, CU(t)[0], k * .85), *r)
def mossp(t): c, *r = mossp0(t); return (c * np.array([.74, 1.02, .9]), *r)
PAINT = {"lid": lidp, "rimT": CU, "rimB": CU, "can": canp, "spout": green, "collar": green, "rose": rosep, "handle": handlep, "neck": DK, "under": DK, "scarf": CLOTH, "coatU": COAT, "coatL": coatl, "flap": veined(COAT, (156, 104, 214), .5), "btn": GD, "bk": GD, "belt": veined(lambda t: heavy(t, [(34, 16, 9), (72, 38, 22), (106, 62, 38), (150, 92, 58)], (190, 120, 74), (12, 6, 4)), (180, 110, 66), .4), "mossC": mossp, "mossB": mossp}
for q in GR: PAINT["roots_" + q] = rootp; PAINT["mossr_" + q] = mossp
for s in "lr": PAINT.update({"arm_" + s: veined(COAT, (150, 98, 206), .35), "cuff_" + s: CUFF, "cbtn_" + s: GD, "hand_" + s: GLOVE, "shr_" + s: rootp, "armr_" + s: rootp, "mossS_" + s: mossp, "leg_" + s: COAT, "lcuff_" + s: CUFF, "boot_" + s: BOOT, "sole_" + s: BOOT})
MB = {"fl": (56, -50), "fr": (-56, -50), "bl": (56, 50), "br": (-56, 50)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 420)), ("chest", 1, (0, 0, 620)), ("head", 2, (0, 0, 792)), ("arm_l", 2, tuple(SH)), ("fore_l", 4, tuple(EL)), ("arm_r", 2, (-SH[0], SH[1], SH[2])), ("fore_r", 6, (-EL[0], EL[1], EL[2])), ("leg_l", 0, (LX, 2, 400)), ("shin_l", 8, (LX, 2, 235)), ("foot_l", 9, (LX, 4, 88)), ("leg_r", 0, (-LX, 2, 400)), ("shin_r", 11, (-LX, 2, 235)), ("foot_r", 12, (-LX, 4, 88)), ("skirt", 1, (0, 0, 480))]
for q in MB: BONES += [("m_" + q, 1, (*MB[q], 530)), ("t_" + q, len(BONES), (MB[q][0] * 1.4, MB[q][1] * 1.3, 320))]
