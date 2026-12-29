"""The drowned singer, sheet 17. Green wax that sings, in a soaked choir robe. Front center 315, side center 750, feet row 990."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 2.0 / 958; FAR = 600; TEX = 1024
F = -math.pi / 2; NF = 9
def V_(a): return (np.sqrt(np.sin(np.asarray(a) * NF / 2 - F * NF / 2 + math.pi / 2) ** 2 + .04) - .2) / .82      # 1 on a ridge (one of them in front), 0 in the valley
fold = lambda a, z: (.20 * V_(a) - .12 + .03 * np.sin(a * 2 + 1)) * smooth(560, 220, z) + (.05 * V_(a) - .03) * smooth(640, 500, z)
RO = [(150, -156, 156, -124, 140), (300, -134, 134, -108, 122), (490, -104, 104, -80, 98), (620, -74, 74, -48, 66)]
hem = lambda a: 14 * np.cos(np.asarray(a) * NF - F * NF) + 10 * np.sin(np.asarray(a) * 2 - .6)
robe = drape(RO, hem, 46, 5, 9, lambda v: math.pi / 2 - math.tau, lambda v: math.pi / 2, fold, hi_n=(560, 260))
inner = bodyform([(96, -116, 116, -90, 106), (300, -100, 100, -80, 92), (480, -70, 70, -56, 66)], seg=10, lo_rows=3, n=2.0, hseg=240)
# the mantle: a point in front and behind, lifted over the arms
CA = [(570, -164, 164, -92, 112), (606, -138, 138, -76, 96), (650, -92, 92, -52, 68), (672, -52, 52, -36, 48)]
cahem = lambda a: 74 * np.abs(np.sin(a)) ** 2.2 - 6 + 8 * np.sin(np.asarray(a) * 6 + .5) * (1 - np.abs(np.sin(a)) ** 6)
cafold = lambda a, z: .035 * np.sin(np.asarray(a) * 11 + 1) * smooth(660, 580, z)
mantle = drape(CA, cahem, 25, 4, 9, lambda v: math.pi / 2 - math.tau, lambda v: math.pi / 2, cafold, hi_n=(460, 160))
# drops running down the cloth: [angle, top, bottom, half width]
O_ = math.tau / NF
RD = [(F + O_ * k, a, b, w) for k, a, b, w in ((-1, 470, 210, 21), (1, 470, 250, 20), (2, 330, 190, 15), (-2, 430, 210, 15), (3, 440, 300, 14), (-3, 380, 200, 15), (4, 450, 330, 14), (-4, 420, 250, 15), (0, 470, 330, 16))]
MD = [(F, 560, 462, 13), (F - .95, 610, 552, 12), (F + 2.3, 600, 540, 12), (F - 2.3, 610, 536, 12), (F + 1.3, 620, 570, 11), (F + .55, 610, 566, 10)]
def runs(p, L, cy=8):
    """How much of a wet drop is on each spot, 0..1, thin tail above and a full bulb at the end."""
    a = np.arctan2(p[:, 1] - cy, p[:, 0]); r = np.hypot(p[:, 0], p[:, 1] - cy); o = np.zeros(len(p))
    for c, z0, z1, w in L:
        k = np.clip((z0 - p[:, 2]) / (z0 - z1), 0, 1.25); s = np.abs((a - c + math.pi) % math.tau - math.pi) * r; q = w * (.35 + .65 * smooth(.45, .92, k)); below = np.maximum(z1 + w - p[:, 2], 0); d = np.hypot(s / q, below / w); o = np.maximum(o, np.sqrt(np.clip(1 - d ** 2, 0, 1)) * smooth(0, .12, k))
    return o
GOO = [(F, .17, 98), (F - .52, .17, 40), (F + .50, .19, 48), (F - 1.0, .2, 30), (F + .98, .22, 26), (-F, .18, 118), (-F - .56, .18, 66), (-F + .58, .19, 54), (-F + 1.05, .2, 34), (-F - 1.05, .2, 40), (0, .22, 22), (math.pi, .22, 26)]
def goo_(p): return p[:, 2] - (636 - table(lambda a: lobes(a, GOO), np.arctan2(p[:, 1] - 8, p[:, 0]), .035))      # wax over the top of the mantle: how far inside its edge
outside = lambda V, N: smooth(.0, .3, (N * unit((V - [0, 8, 0]) * [1, 1, 0])).sum(1))
robe[0].push(lambda V, N: 7 * runs(V, RD) * outside(V, N)); mantle[0].push(lambda V, N: np.maximum(7 * runs(V, MD), 8 * np.sqrt(smooth(-1, 22, goo_(V)))) * outside(V, N))
def hang(p, l, w, lo=4): p = np.asarray(p, float); return turned([(w * .5, 16), (w * .62, -l * .30), (w * .98, -l * .75), (w * .75, -l * 1.0), (0, -l - w * .35)], [0, 9, 8, 5, 0], p, seg=5, arc=0)
def at_hem(a, dz=0): q = RO[0]; z = 150 - float(hem(a)); k = 1 + float(fold(a, z)); return np.array([(q[2]) * math.cos(a) * k, 8 + 132 * math.sin(a) * k, z + dz])
hdrips = group([hang(at_hem(F + O_ * d, 14), l, w) for d, l, w in ((0, 58, 17), (-1.6, 40, 15), (1.4, 42, 15), (2.6, 50, 16), (4, 50, 16), (-3, 44, 16), (-4.2, 44, 15))])
mdrips = group([hang((0, -97, 514), 56, 17), hang((-124, -34, 566), 26, 13), hang((118, 60, 566), 30, 13)])
def onm(a, z, o=0): q = [np.interp(z, [k[0] for k in CA], [k[i] for k in CA]) for i in range(1, 5)]; return np.array([(q[1] + o) * math.cos(a), (q[2] + q[3]) / 2 + ((q[3] - q[2]) / 2 + o) * math.sin(a), z])
def neckgoo():      # and one thick run of wax down the back, over the place where the mantle closes
    c = Clay(16).cap((0, 6, 740), (0, 8, 690), 33, 42).ball((0, 8, 668), (74, 58, 22)); c.line([(0, 50, 676), (0, 78, 640), (2, 97, 600), (4, 110, 562), (4, 114, 520)], [32, 35, 34, 31, 24], k=12); c.ball((4, 114, 508), (26, 20, 30), k=8); return clay(c, 210, 2.4, 1)
def shell_(s):
    """A scallop: ribs fanning from the hinge below, thick, so it reads from every side."""
    n = unit(np.array([.52 * s, -.82, .22])); R = frame(n, (0, 0, 1)); o = np.array([107 * s, -10, 638.])
    def one(hi):
        a_n, r_n = (160, 60) if hi else (13, 4); th = np.linspace(-1.12, 1.12, a_n); r = np.linspace(.0, 1, r_n); T, Q = np.meshgrid(th, r); rib = np.abs(np.cos(T / 1.12 * math.pi * 4)) ** .7; ed = 1 - .05 * (1 - rib) - .10 * np.abs(T / 1.12) ** 3; x = np.sin(T) * Q * 56 * ed; y = np.cos(T) * Q * 80 * ed - 4
        d = 21 * np.sqrt(np.clip(np.sin(np.clip(Q, 0, 1) * math.pi * .94) + .06, 0, 1)) * (.72 + .28 * rib) * np.cos(T * .9) ** .5 * np.sqrt(np.clip(1 - (T / 1.12) ** 8, 0, 1)); f = np.stack([x, y, d], -1); b = np.stack([x, y, -d], -1); g = np.concatenate([f, b[::-1]]); return outward(skin(np.concatenate([g, g[:0]]), wv=False).move(R, o))
    m = pair(one)
    return group([m, moved(block((40, 15, 20), 5), frame(n, (0, 0, 1)), o + R @ [0, 2, 0])])
HC = np.array([0, -8, 780.]); MO = np.array([0, -74, 737.]); MD_ = unit(np.array([0, -1, .0]))
def head():
    c = Clay(12).ball(HC, (66, 70, 76)).cap((0, 4, 740), (0, 6, 690), 32, 34); c.cap(MO + [0, 40, 0], MO + [0, 60, 0], 34, 40, k=12); return clay(c, 170, 2.6, 1)
mouth = turned([(23, -4), (26, 24), (32, 30), (38, 24), (39, 14), (32, 0)], [0, 5, 5, 6, 6, 0], MO, MD_, (0, 0, 1), seg=12, squash=(1, 1.32), arc=0)
throat = turned([(28, 12), (18, 13), (0, 14)], 0, MO, MD_, (0, 0, 1), seg=11, squash=(1, 1.32), arc=0)
EY = {s: np.array([s * 31., -8 - 70 * math.sqrt(1 - (31 / 66) ** 2 - (27 / 76) ** 2) - 3, 807]) for s in (1, -1)}
def eyeball(s): return turned([(17, -8), (16, 3), (0, 8)], [0, 4, 0], EY[s], unit(np.array([.42 * s, -1, .16])), (0, 0, 1), seg=10, squash=(1, 1.12), arc=0)
def cap():
    c = Clay(16).cap((0, 2, 962), (0, 2, 890), 34, 38).ball((0, 0, 862), (84, 84, 38)).ball((0, 0, 852), (87, 85, 17))
    L = [(-90, -8, 800, 17), (-66, -48, 812, 14), (-79, -14, 726, 14), (-2, -80, 832, 13), (28, -76, 846, 9), (56, -58, 826, 13), (67, -24, 724, 14), (90, 0, 792, 17), (66, 44, 776, 16), (-68, 40, 780, 16), (14, 88, 764, 18), (-28, 84, 800, 15)]
    for x, y, z, w in L: u = np.array([x, y]) / math.hypot(x, y); c.line([[u[0] * 62, u[1] * 62, 862], [x * .97, y * .97, 850], [x, y, (846 + z) / 2 + 4], [x, y, z + w]], [24, 17, w * .84, w * 1.05], k=13)
    for x, y, z, w in ((-50, -4, 684, 17), (48, 6, 680, 17), (0, 80, 668, 22), (40, 58, 700, 16), (-40, 58, 700, 16)): c.line([[x * .9, y * .9, 810], [x, y, 750], [x * 1.05, y * 1.05, z]], [24, 20, w], k=14)
    for a, z in ((F + .3, 926), (F - 1.2, 940), (.4, 922), (1.9, 930), (3.2, 936)): c.line([[36 * math.cos(a), 2 + 36 * math.sin(a), 958], [38 * math.cos(a), 2 + 38 * math.sin(a), z]], [7, 9], k=7)
    c.cap((0, 2, 975), (0, 2, 958), 24, 20, k=3, cut=True); c.box((0, 0, 976), (70, 70, 30), 3, rot("y", -7) @ rot("x", 4), k=4, cut=True); return clay(c, 690, 2.2, 1)
K_, KO = 1.36, np.array([0, 6, 694.])
def big(p):
    for m in p: m.V = KO + (m.V - KO) * K_
    return p
SP, EP = np.array([66, 4, 612.]), np.array([172, 14, 392.])
def slv(u, v):
    a = u * math.tau; c, s = np.cos(a), np.sin(a); e = smooth(0, 1, v) * .35 + .65 * v; cc = SP[None, None] + (EP - SP)[None, None] * v[..., None]; w = 1 + (.10 * np.sin(a * 5 + 1) * v ** 2); out = 34 + 26 * e; dep = 36 + 32 * e ** 1.2; return cc + np.stack([out * c * (.75 + .25 * v) * w, dep * s * w, (22 * (1 - v) + 62 * v ** 1.2) * c - 40 * s * v ** 1.5], -1)
def sleeve():
    def one(hi):
        n, m = (220, 150) if hi else (16, 4); u = np.arange(n) / n; v = np.linspace(0, 1, m); Vv, U = np.meshgrid(v, u, indexing="ij"); P = slv(U, Vv); N = unit(np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0))); c = P.mean(1, keepdims=True); N = N * np.sign(((P - c) * N).sum()); I = P - N * 8; st = int(m * .35) if hi else 2; rim = (P[-1] + I[-1]) / 2 + (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2], axis=1)[:, None] * 5; return outward(skin(np.concatenate([P, rim[None], I[st:][::-1]]), wv=True, cap=(False, True)))
    return pair(one)
def hand():
    c = Clay(9).line([(150, 6, 480), (184, -4, 436), (200, -16, 396)], [24, 21, 22]).box((205, -20, 376), (15, 30, 26), 13, rot("y", 10), k=9)
    for i, (y, l, x) in enumerate(((-44, 52, 0), (-28, 66, 2), (-12, 66, 2), (3, 50, 0))): c.line([(208 + x, y, 362), (221 + x, y - 6, 362 - l * .5), (212 + x, y - 9, 358 - l)], [11, 10.5, 8.5], k=4)
    c.line([(190, -34, 388), (172, -46, 362), (170, -46, 344)], [12, 11, 9], k=6); return clay(c, 210, 2.0, 1)
def foot():
    c = Clay(11).cap((66, 22, 170), (70, 22, 52), 32, 28).cap((70, 26, 30), (72, -30, 30), 29, 33).cap((72, -20, 26), (76, -62, 22), 34, 34)
    for i, (x, r) in enumerate(((46, 18), (70, 16), (90, 14.5), (107, 13))): c.ball((x, -82 + i * 5, 18), (r * .95, r * 1.35, r * 1.1), k=6)
    c.box((70, -20, -30), (100, 140, 32), 0, k=2, cut=True); return clay(c, 230, 2.2, 1)
def robe_w(V):
    k = smooth(520, 170, V[:, 2]) * .95; l = smooth(-70, 70, V[:, 0]); return [("body", 1 - k), ("hem_l", k * l), ("hem_r", k * (1 - l))]
SL, HA, FO = sleeve(), hand(), foot(); BW = bend_weights((.43, 0, -.9), (112, 4, 516), 34, "arm_l", "fore_l"); BWR = bend_weights((-.43, 0, -.9), (-112, 4, 516), 34, "arm_r", "fore_r")
parts = [Part("robe", robe, "robe", robe_w, 1.0, sheet=60), Part("inner", inner, "robe", robe_w, .5), Part("hdrips", hdrips, "wax", robe_w, .8), Part("mantle", mantle, "robe", "body", 1.15, sheet=60, reach=42), Part("mdrips", mdrips, "wax", "body", .8), Part("goo", neckgoo(), "wax", "body", 1.0), Part("shell_l", shell_(1), "shell", "body", 1.1), Part("shell_r", shell_(-1), "shell", "body", 1.1),
         Part("head", big(head()), "wax", "head", 1.0), Part("mouth", big(mouth), "wax", "maw", 1.1), Part("throat", big(throat), "dark", "maw", .7, noao=True), Part("eye_l", big(eyeball(1)), "dark", "head", .8, noao=True), Part("eye_r", big(eyeball(-1)), "dark", "head", .8, noao=True), Part("cap", big(cap()), "wax", "head", 1.0, reach=20),
         Part("sleeve_l", SL, "robe", BW, 1, sheet=50), Part("sleeve_r", mirrored(SL), "robe", BWR, 1, sheet=50), Part("hand_l", HA, "wax", "fore_l", 1.05), Part("hand_r", mirrored(HA), "wax", "fore_r", 1.05), Part("foot_l", FO, "wax", "leg_l", .9), Part("foot_r", mirrored(FO), "wax", "leg_r", .9)]
GRN = [(112, 108, 92), (180, 182, 154), (228, 228, 204), (255, 252, 236)]; YEL = [(140, 100, 34), (208, 172, 84), (240, 216, 138), (255, 242, 192)]
green = lambda t: wax(t, GRN, (206, 190, 130), (66, 58, 64), soft=.24)
def cloth(t):
    c, *r = heavy(t, [(40, 10, 40), (98, 24, 74), (156, 50, 104), (214, 104, 142)], (214, 146, 156), (14, 2, 12), k=1.0); big = noise(t.p * [1, 1, .5], 46, t.seed + 9, 2); wet = smooth(.55, .60, big); c = mix(c, c * 1.16 + [8, 3, 6], wet * .45); s = shine(t.n, 12) * smooth(.4, .8, t.ao) * .5; return (c + s[:, None] * np.array([96, 62, 84.]), *r)
GOLD = np.array([232., 176, 120]); PALE = np.array([255., 236, 206])
def edged(base, edge_fn, L=None, w=14, spread=70):
    """Cloth with a pale worn lip and yellow soaking up from it, and green drops running down."""
    def f(t):
        c, *r = base(t); k = edge_fn(t.p) + 14 * (noise(t.p, 34, t.seed + 3, 2) - .5) * 2; L_ = (.34 + .76 * sun(t.n))[:, None]
        c = mix(c, GOLD * L_, smooth(spread * .62, 4, k) * (.62 + .3 * noise(t.p * [1, 1, .4], 22, t.seed + 4, 2))); c = mix(c, PALE * (L_ * .9 + .1), smooth(w * 1.9, w * 1.5, k) * .92)
        if L is not None: q = runs(t.p, L); inn = outside(t.p, t.n); g = green(t)[0] * .55 + c * .55; c = mix(c, c * .5, smooth(.0, .25, runs(t.p + [0, 0, 5], [(a, z0, z1, w_ * 1.5) for a, z0, z1, w_ in L])) * (1 - smooth(0, .3, q)) * .6 * inn); c = mix(c, g + (smooth(.75, .95, q) * 60)[:, None], smooth(.05, .4, q) * .9 * inn)
        return (c, *r)
    return f
ang = lambda p: np.arctan2(p[:, 1] - 8, p[:, 0])
def robep(t):
    c, *r = edged(cloth, lambda p: p[:, 2] - (150 - hem(ang(p))), RD, 16, 74)(t); v = V_(ang(t.p)); lo = smooth(600, 420, t.p[:, 2]); inn = 1 - outside(t.p, t.n); return (c * (1 - .55 * smooth(.42, .06, v) * lo * (1 - inn))[:, None] * (1 - .55 * inn)[:, None], *r)
mantle0 = edged(cloth, lambda p: p[:, 2] - (570 - cahem(ang(p))), MD, 14, 34)
def mantlep(t):
    q = unit((t.p - [0, 8, 0]) * [1, 1, 0]); m = np.abs(ang(t.p) - math.pi / 2) < .30      # the closing seam behind
    t.n = np.where(m[:, None], unit(q + [0, 0, .45]), t.n); t.ao = np.where(m, np.maximum(t.ao, .85), t.ao); t.near = np.where(m, np.maximum(t.near, .85), t.near)
    c, *r = mantle0(t); k = np.maximum(goo_(t.p), (t.p[:, 2] - 640) * .6); o = np.maximum(outside(t.p, t.n), smooth(640, 650, t.p[:, 2])); g = green(t); c = mix(c, c * .45, smooth(-12, -1, k) * .75 * o); c = mix(c, g[0], smooth(-1.5, 1.5, k) * o); c = mix(c, np.array([255., 250, 232]), smooth(1, 4, k) * smooth(11, 6, k) * .28 * o); return (c, *r)
def slvp(sg):
    ax = unit(np.array([-.78 * 1, 0, .62]))
    def edge(p): q = p * [sg, 1, 1]; c = (q - EP) @ unit(np.array([.70, 0, -.72])); v = ((q - SP) @ unit(EP - SP)) / np.linalg.norm(EP - SP); return (1 - v) * 244 + (q[:, 0] - (SP + (EP - SP) * v[:, None])[:, 0]) * -.0 - 6 + 0 * c
    def edge2(p):      # how far up the sleeve from its lip
        q = p * [sg, 1, 1]; g = np.linspace(0, math.tau, 40, endpoint=False); E = slv(g[None] / math.tau, np.ones((1, 40)))[0]; from scipy.spatial import cKDTree; return cKDTree(np.concatenate([E + (np.roll(E, -1, 0) - E) * k for k in (0, .25, .5, .75)])).query(q)[0]
    f = edged(cloth, edge2, None, 15, 46)
    def g(t): c, *r = f(t); q = t.p * [sg, 1, 1]; cc = SP + (EP - SP) * np.clip(((q - SP) @ (EP - SP)) / ((EP - SP) @ (EP - SP)), 0, 1)[:, None]; inn = smooth(.1, -.3, (t.n * [sg, 1, 1] * unit(q - cc)).sum(1)) * smooth(6, 16, edge2(t.p)); return (mix(c, np.array([60., 16, 42]) * (.5 + .6 * t.ao)[:, None], inn * .8), *r)
    return g
def capp(t): a = green(t); b = wax(t, YEL, (226, 170, 70), (120, 84, 26), soft=.3); k = smooth(805, 885, t.p[:, 2] + 40 * (noise(t.p, 50, 5, 2) - .5)); c = mix(a[0], b[0], k); hole = smooth(28, 22, np.hypot(t.p[:, 0], t.p[:, 1] - 2)) * smooth(970, 962, t.p[:, 2]) * (t.p[:, 2] > 935); return (mix(c, np.array([150., 104, 40]), hole * .8), *a[1:])
def unbig(f):
    def g(t):
        p = t.p; t.p = KO + (p - KO) / K_
        try: return f(t)
        finally: t.p = p
    return g
DEEP = np.array([44., 6, 34])
def headp(t):
    c, *r = green(t); c = c * (.84 + .16 * smooth(860, 780, t.p[:, 2]))[:, None]; f = smooth(-20, -40, t.p[:, 1])
    for s in (1, -1):
        d = np.hypot(t.p[:, 0] - EY[s][0], (t.p[:, 2] - EY[s][2]) / 1.12); c = mix(c, DEEP, smooth(26, 20, d) * f)      # dark round the eyes
        x = t.p[:, 0] * s; tr = smooth(7, 4.5, np.abs(x - 34 - 2 * np.sin(t.p[:, 2] / 9))) * smooth(724, 742, t.p[:, 2]) * smooth(796, 784, t.p[:, 2]) * f; c = mix(c, np.array([92., 40, 96]), tr * .85)      # it has wept
    d = np.hypot(t.p[:, 0], (t.p[:, 2] - MO[2]) / 1.3); c = mix(c, DEEP, smooth(47, 38, d) * f * .7); return (c, *r)
def eyep(t):
    s = 1 if t.p[:, 0].mean() > 0 else -1; q = t.p - EY[s]; x, z = q[:, 0] * s, q[:, 2]; lid = z - (9 - .62 * (x + 3)); c = ramp(np.hypot(x, z) / 18, (0, (255, 252, 220)), (.6, (255, 226, 130)), (1.1, (250, 160, 60))).astype(float); k = smooth(-1.5, 1.5, lid); pu = smooth(7.5, 5.5, np.hypot(x + 2, z + 3)); c = mix(c, np.array([70., 14, 44]), pu)
    return mix(c, np.array([196., 176, 150]) * (.5 + .5 * sun(t.n))[:, None], k), None, 0 * x, .78 * (1 - k) * (1 - pu), 0 * x      # heavy lids that slope down to the outside
def throatp(t): d = np.hypot(t.p[:, 0], (t.p[:, 2] - MO[2]) / 1.32) / 27; low = smooth(8, -30, t.p[:, 2] - MO[2]); c = ramp(d - .25 * low, (0, (255, 250, 214)), (.42, (255, 206, 96)), (.78, (236, 116, 40)), (1.1, (120, 24, 40))).astype(float); return c, None, 0 * d, .78 * smooth(1.05, .6, d - .25 * low), 0 * d
def mouthp(t):      # the song lights the inside of the ring
    c, *r = green(t); d = np.hypot(t.p[:, 0], (t.p[:, 2] - MO[2]) / 1.32); k = smooth(33, 26, d); return (mix(c, np.array([255., 180, 84]), k * .85), r[0], r[1], .5 * k, r[3])
def shellp(t):
    s = 1 if t.p[:, 0].mean() > 0 else -1; n = unit(np.array([.52 * s, -.82, .22])); R = frame(n, (0, 0, 1)); q = (t.p - [107 * s, -10, 638.]) @ R; th = np.arctan2(q[:, 0], q[:, 1] + 2); r = np.hypot(q[:, 0], q[:, 1] + 2) / 70; rib = np.abs(np.cos(th / 1.12 * math.pi * 4))
    c, *z = wax(t, [(168, 108, 66), (226, 176, 126), (250, 220, 176), (255, 242, 214)], (226, 150, 90), (140, 80, 46), soft=.35, gloss=.6); c = c * (.60 + .42 * smooth(.02, .5, rib))[:, None]; c = mix(c, np.array([226., 156, 100]), smooth(.03, .0, np.abs((r * 3.2) % 1 - .5) - .42) * .25); return (c, *z)
PAINT = {"robe": robep, "inner": lambda t: heavy(t, [(12, 3, 10), (34, 8, 24), (58, 16, 38), (86, 32, 56)]), "mantle": mantlep, "goo": green, "hdrips": green, "mdrips": green, "shell_l": shellp, "shell_r": shellp, "head": unbig(headp), "mouth": unbig(mouthp), "throat": unbig(throatp), "eye_l": unbig(eyep), "eye_r": unbig(eyep), "cap": unbig(capp), "sleeve_l": slvp(1), "sleeve_r": slvp(-1), **{k: green for k in ("hand_l", "hand_r", "foot_l", "foot_r")}}
def rich(f):      # the hall's strong teal light washes color out, so it goes in richer than on the sheet
    def g(t): c, *r = f(t); l = c @ np.array([.35, .5, .15]); return (np.clip(l[:, None] + (c - l[:, None]) * 1.28, 0, 255), *r)
    return g
PAINT = {k: rich(v) for k, v in PAINT.items()}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 4, 330)), ("head", 1, (0, 6, 690)), ("arm_l", 1, (70, 4, 612)), ("fore_l", 3, (112, 4, 516)), ("arm_r", 1, (-70, 4, 612)), ("fore_r", 5, (-112, 4, 516)), ("leg_l", 0, (68, 20, 190)), ("leg_r", 0, (-68, 20, 190)), ("hem_l", 1, (40, 4, 470)), ("hem_r", 1, (-40, 4, 470)), ("maw", 2, tuple(KO + (MO + [0, 0, 30] - KO) * K_))]      # the mouth opens on its own
