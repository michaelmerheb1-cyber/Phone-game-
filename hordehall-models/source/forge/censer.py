"""The wax monk with the hanging lamp, sheet 05, second pass. Front center 317, side center 790, feet row 932."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
import mats
SCALE = 2.4 / 857; FAR = 1300; TEX = 1024
F = -math.pi / 2; NF = 9
def V_(a): return (.5 + .5 * np.cos((np.asarray(a) - F) * NF)) ** .8      # 1 on a ridge, 0 in the valley
fold = lambda a, z: (.17 * V_(a) - .10 + .03 * np.sin(np.asarray(a) * 2 + 1)) * smooth(480, 200, z) + (.06 * V_(a) - .03) * smooth(560, 420, z)
BW = 1.13; fat = lambda T: [(r[0], *[v * (1 + (BW - 1) * min(1, max(0, (600 - r[0]) / 160))) for v in r[1:]]) for r in T]      # fuller below the shoulders
RO = fat([(92, -146, 146, -104, 140), (180, -128, 128, -94, 124), (270, -106, 106, -84, 104), (360, -84, 84, -74, 80), (450, -64, 64, -62, 60), (520, -62, 62, -58, 56), (600, -54, 54, -46, 50)])
def off(a): return np.abs((np.asarray(a) - F + math.pi) % math.tau - math.pi)      # how far from the opening in front
hem = lambda a: 9 * np.sin(np.asarray(a) * 5 + .4) + 15 * np.sin(np.asarray(a)) - 24 * smooth(.62, .30, off(a)) + 5 * np.cos(np.asarray(a) * NF - F * NF)
robe = drape(RO, hem, 45, 4, 13, lambda v: F + .02 + .34 * smooth(.30, .85, v), lambda v: F + math.tau - .02 - .34 * smooth(.30, .85, v), fold, lip=.0, hi_n=(560, 300))
infold = lambda a, z: .05 * np.sin(np.asarray(a) * 9 + 1)
inner = drape(fat([(62, -122, 122, -90, 118), (260, -92, 92, -72, 90), (450, -56, 56, -54, 50)]), lambda a: 6 * np.sin(np.asarray(a) * 6), 18, 2, 8, lambda v: math.pi / 2 - math.tau, lambda v: math.pi / 2, infold)
# wax on the hem: tongues of it climb the cloth, most of all along the two front edges
TNG = [(F - 1.02, .10, 46), (F - .72, .09, 30), (F + .74, .10, 62), (F + 1.10, .09, 40), (.02, .10, 76), (.36, .08, 34), (.72, .10, 58), (1.10, .09, 92), (1.42, .10, 60), (1.80, .11, 104), (2.16, .09, 44), (2.50, .10, 80), (2.86, .09, 38), (3.14 + .08, .10, 66), (-2.74, .09, 44)]
hemwax = lambda a: 40 + 9 * np.sin(np.asarray(a) * 7) + table(lambda x: lobes(x, TNG), a, .022)
ang = lambda p: np.arctan2(p[:, 1] - 8, p[:, 0])
def robe_edge(p): a = ang(p); return 92 - hem(a) + 6 + hemwax(a) + 92 * np.exp(-((off(a) - .42) / .085) ** 2) - p[:, 2]
def outside(V, N): return smooth(.0, .3, (N * unit((V - [0, 8, 0]) * [1, 1, 0])).sum(1))
robe[0].push(lambda V, N: 6 * np.sqrt(smooth(-1, 18, robe_edge(V))) * outside(V, N) * (.4 + .6 * V_(ang(V))))
# the wax over his shoulders
def cape():
    c = Clay(18).ball((0, 8, 622), (86, 64, 62)).ball((0, 8, 594), (107, 79, 44)); c.cap((0, 22, 652), (0, 14, 630), 34, 52, k=18)
    for a, l, w in ((F - 1.05, 34, 20), (F - .55, 62, 18), (F - .08, 22, 16), (F + .40, 88, 20), (F + .95, 54, 19), (F + 1.40, 26, 17), (.30, 60, 20), (.82, 78, 18), (1.30, 36, 17), (1.72, 102, 22), (2.20, 44, 18), (2.62, 84, 20), (3.10, 46, 19), (-2.72, 26, 17)):
        u = np.array([math.cos(a), math.sin(a)]); q = lambda r, z: [107 * r * u[0], 8 + 79 * r * u[1], z]; c.line([q(.80, 586), q(.93, 558), q(.965, 558 - (l - 20) * .55), q(.955, 578 - l)], [17, 15, w * .66, w * .94], k=13)
    return clay(c, 700, 2.2, 1)
CRW = [(F, .42, 26), (F - .55, .24, 40), (F + .62, .26, 44), (F + 1.18, .26, 84), (.10, .28, 46), (.62, .27, 78), (1.12, .22, 34), (1.62, .26, 96), (2.12, .24, 48), (2.62, .27, 72), (3.12, .26, 36), (-2.62, .27, 82), (-2.12, .24, 44)]
def crown_(p): return p[:, 2] - (800 - table(lambda a: lobes(a, CRW), np.arctan2(p[:, 1] - 2, p[:, 0]), .03)) - 14 * smooth(-30, -100, p[:, 1])      # the melted candle over the hood: how far inside its edge
def hood():
    """Cloth soaked in wax: a deep brim, sides that hang to the shoulders, two long tails, a melted candle on top."""
    c = Clay(22).ball((0, 2, 750), (60, 70, 60)).cap((0, -10, 760), (0, -76, 754), 52, 36).cap((0, 14, 744), (0, 20, 690), 60, 66); c.ball((0, 26, 676), (84, 58, 22), k=24)
    for s in (1, -1):
        c.line([(s * 42, -72, 744), (s * 54, -44, 706), (s * 68, -14, 676)], [20, 22, 18], k=22)
        c.line([(s * 34, -92, 742), (s * 45, -84, 706), (s * 37, -77, 664), (s * 25, -73, 630), (s * 23, -71, 610)], [14, 15, 13, 10, 13], k=12)
    c.line([(0, 74, 684), (0, 88, 644), (0, 86, 600)], [30, 20, 14], k=18)
    c.cap((-22, 0, 800), (-21, 0, 838), 16, 11, k=8); c.cap((10, 4, 800), (9, 4, 847), 16, 11, k=8); c.cap((-6, 2, 790), (-6, 2, 826), 27, 21, k=9); c.cap((-6, -30, 854), (-6, 30, 854), 9, 9, k=7, cut=True)
    c.ball((0, -84, 704), (37, 66, 60), k=7, cut=True); c.ball((0, -110, 690), (36, 60, 60), k=7, cut=True); c.cap((0, -130, 640), (0, -52, 650), 20, 20, k=6, cut=True)
    h = c.mesh(2.0, 1); out = lambda V, N: smooth(-.1, .3, (N * unit(V - [0, 0, 720])).sum(1)); h.push(lambda V, N: 8 * np.sqrt(smooth(-1, 13, crown_(V))) * out(V, N)); return h, lighten(h, 880)
def boot():
    c = Clay(16).cap((64, 16, 92), (64, 10, 56), 40, 44).cap((64, -20, 48), (66, -70, 40), 42, 44).ball((66, -86, 38), (50, 42, 34), k=14); c.box((66, -40, -40), (90, 140, 54), 0, k=0, cut=True)
    return clay(c, 170, 2.4, 1)
def sole(): return (bodyform([(0, 12, 118, -130, 50, 2.5), (5, 8, 122, -134, 54, 2.5), (18, 8, 122, -134, 54, 2.5), (22, 14, 116, -128, 48, 2.5)], seg=13, lo_rows=4, hseg=260))
def loft(P, A, B, thick=8, seg=14, rows=5, wob=0, seed=0):
    """A wide sleeve: P = points of its middle, A = one half axis at each (a vector), B = the other. Open at the end, with an inside."""
    from scipy.interpolate import PchipInterpolator as I
    t = np.linspace(0, 1, len(P)); f, g, h = I(t, np.array(P, float)), I(t, np.array(A, float)), I(t, np.array(B, float))
    def one(hi):
        n, m = (240, 150) if hi else (seg, rows); a = np.arange(n) / n * math.tau; v = np.linspace(0, 1, m); c, s = np.cos(a), np.sin(a); k = 1 + wob * np.sin(a * 5 + seed)[None] * v[:, None] ** 2
        X = f(v)[:, None] + g(v)[:, None] * (c * k)[..., None] + h(v)[:, None] * (s * k)[..., None]; N = unit(np.cross(np.roll(X, -1, 1) - np.roll(X, 1, 1), np.gradient(X, axis=0))); m0 = X.mean(1, keepdims=True); N = N * np.sign(((X - m0) * N).sum()); Y = X - N * thick; st = int(m * .45) if hi else rows // 2; rim = (X[-1] + Y[-1]) / 2 + unit(X[-1] - X[-2]) * thick * .6
        return outward(skin(np.concatenate([X, rim[None], Y[st:][::-1]]), wv=True, cap=(False, True)))
    r = pair(one); r[0].end = f(1.0) + np.array([g(1.0) * math.cos(q) * (1 + wob * math.sin(q * 5 + seed)) + h(1.0) * math.sin(q) * (1 + wob * math.sin(q * 5 + seed)) for q in np.linspace(0, math.tau, 160)]); return r
SLL = loft([(62, 4, 596), (86, 4, 516), (120, 4, 398)], [(33, 0, 14), (35, 0, 18), (46, 0, 36)], [(0, 33, 0), (0, 36, 0), (0, 48, -16)], wob=.06, seed=1)
SLR = loft([(-54, 4, 590), (-88, -36, 556), (-116, -78, 510), (-128, -96, 484)], [(-8, -8, 34), (-6, -8, 44), (-3, -4, 78), (2, 2, 98)], [(-20, 28, 0), (-25, 24, 0), (-28, 22, 0), (-30, 22, 4)], wob=.05, seed=2, seg=16)
def hand_l():
    c = Clay(7).cap((112, 0, 440), (124, -12, 392), 19, 20).box((128, -16, 368), (15, 25, 26), 12, rot("y", -12), k=9)
    for i, (y, l) in enumerate(((-38, 62), (-24, 80), (-9, 78), (6, 60))): c.line([(131, y, 362), (145, y - 3, 362 - l * .5), (137 - i, y - 5, 360 - l)], [10, 9.5, 7.5], k=3.5)
    c.line([(120, -38, 384), (106, -50, 352), (108, -52, 326)], [10, 9, 7], k=5); return clay(c, 290, 1.8, 1)
def hand_r():
    c = Clay(7).cap((-122, -86, 548), (-160, -132, 556), 20, 22).ball((-172, -146, 552), (31, 31, 27), k=11)
    for i in range(4): a = -.5 + i * .33; x, y = -180 - 16 * math.cos(a * 2) + i * 5, -168 + i * 9; c.line([(x + 8, y + 4, 568), (x - 5, y - 9, 546), (x + 6, y - 2, 526)], [10, 10, 8.5], k=3)
    return clay(c, 230, 1.8, 1)
LX, LY = -187, -170
import copy
HK, HP = 1.20, np.array([0, 6, 676.]); LK, LP = np.array([2.0, 2.0, 1.72]), np.array([LX, LY, 440.]); LU = np.array([0, 0, 40.])      # a bigger hood and a much bigger lamp than the sheet: they have to be read from 20 m away
def big(pr, k, at, u=0):
    out = []
    for m in pr: q = m.copy(); q.V = at + (m.V - at) * k + u; out.append(q)
    return tuple(out)
def back(fn, k, at, u=0):      # the paint is told where the spot was before it grew
    def f(t): q = copy.copy(t); q.p = at + (t.p - u - at) / k; return fn(q)
    return f
def eye(s):      # hollow, with one small candle flame deep in the hood instead of a face; the second piece is its glow below
    c = Clay(3)
    if s > 0: c.line([(0, -66, 694), (0, -66, 706), (1, -66, 722), (-1, -66, 742)], [7, 12, 8, 1.5])
    else: c.ball((0, -60, 690), (13, 9, 5))
    return clay(c, 60 if s > 0 else 30, 1.0, 1)
cap_ = turned([(0, 434), (16, 432), (23, 418), (22, 404), (16, 398), (40, 392), (58, 372), (63, 354), (63, 344), (0, 344)], [0, 6, 8, 6, 2, 8, 6, 2, 2, 0], (LX, LY, 0), seg=14, arc=0)
bowl = turned([(0, 200), (13, 205), (16, 218), (9, 230), (40, 240), (58, 260), (66, 266), (66, 281), (46, 284), (0, 284)], [0, 6, 6, 2, 8, 3, 3, 3, 2, 0], (LX, LY, 0), seg=14, arc=0)
bars = group([limb([(LX + 46 * math.cos(a), LY + 46 * math.sin(a), 280), (LX + 57 * math.cos(a), LY + 57 * math.sin(a), 314), (LX + 48 * math.cos(a), LY + 48 * math.sin(a), 350)], [5, 5, 5], lo=3, seg=5, round_=(False, False)) for a in np.arange(5) * math.tau / 5 + .63])
gem = turned([(0, 268), (47, 310), (0, 356)], 0, (LX, LY, 0), seg=7, hseg=7)
studs = group([turned([(12, -3), (10, 5), (0, 9)], [0, 3, 0], (LX + 57 * math.cos(a), LY + 57 * math.sin(a), 371), (math.cos(a), math.sin(a), .4), seg=6, arc=0) for a in np.arange(5) * math.tau / 5 - 1.57])
chain = links((LX + 3, LY + 4, 528), 2, 13, 5, 28)
A = np.linspace(0, math.tau, 28, endpoint=False); ringp = lambda z, k: np.stack([67 * 1.09 * k * np.cos(A), -1 + 65 * 1.09 * k * np.sin(A), z + 3 * np.sin(A * 2)], 1)
belt = group([rope(ringp(500, 1.03), 11, 9, closed=True, lo=16, seg=5), rope(ringp(480, 1.06)[10:26], 10, 5, lo=8, seg=5)])
knot = group([turned([(0, -20), (12, -16.5), (20, 0), (12, 16.5), (0, 20)], [0, 8, 12, 8, 0], (18, -91, z), seg=8, arc=0) for z in (494, 442, 404)])
tassel = turned([(0, 390), (13, 387), (19, 372), (24, 306), (20, 299), (0, 302)], [0, 4, 6, 3, 2, 0], (20, -96, 0), seg=10, arc=1)
def robe_w(V):
    k = smooth(440, 130, V[:, 2]) * .95; l = smooth(-60, 60, V[:, 0]); return [("body", 1 - k), ("hem_l", k * l), ("hem_r", k * (1 - l))]
parts = [Part("robe", robe, "robe", robe_w, 1.0, sheet=60, reach=22), Part("inner", inner, "robe", robe_w, .6), Part("cape", cape(), "wax", "body", 1.05), Part("hood", big(hood(), HK, HP), "wax", "head", 1.2, reach=20),
         Part("eye_l", big(eye(1), HK, HP), "glow", "head", 1.4, noao=True), Part("eye_r", big(eye(-1), HK, HP), "glow", "head", 1.4, noao=True), Part("boot_l", boot(), "boot", "leg_l", .8), Part("boot_r", mirrored(boot()), "boot", "leg_r", .8), Part("sole_l", sole(), "boot", "leg_l", .7), Part("sole_r", mirrored(sole()), "boot", "leg_r", .7), Part("sleeve_l", SLL, "robe", bend_weights((.3, 0, -.95), (86, 4, 524), 24, "arm_l", "fore_l"), 1, sheet=50), Part("sleeve_r", SLR, "robe", bend_weights((-.6, -.7, 0), (-92, -40, 556), 22, "arm_r", "fore_r"), 1, sheet=50),
         Part("hand_l", hand_l(), "wax", "fore_l", 1.1), Part("hand_r", hand_r(), "wax", "fore_r", 1.1), Part("chain", chain, "iron", "lamp", .8), Part("cap", big(cap_, LK, LP, LU), "iron", "lamp", 1.1), Part("bowl", big(bowl, LK, LP, LU), "iron", "lamp", 1.1), Part("bars", big(bars, LK, LP, LU), "iron", "lamp", .8), Part("gem", big(gem, LK, LP, LU), "gem", "lamp", 1.2, noao=True), Part("studs", big(studs, LK, LP, LU), "iron", "lamp", .8),
         Part("belt", belt, "ropeb", "body", .9), Part("knot", knot, "bead", "body", .9), Part("tassel", tassel, "bead", "tassel", .9)]
IRON = dict(tones=[(66, 26, 10), (128, 60, 24), (184, 98, 42), (246, 152, 72)], edge=(255, 200, 112), dark=(34, 11, 6)); BOOTC = dict(tones=[(50, 21, 10), (98, 46, 22), (138, 72, 38), (186, 106, 58)], edge=(230, 142, 80), dark=(30, 11, 7)); BEAD = dict(tones=[(118, 54, 12), (184, 100, 28), (224, 140, 52), (250, 184, 96)], edge=(255, 206, 122), dark=(70, 28, 8))
WX = lambda t, soft=.16: wax(t, [(116, 72, 32), (208, 166, 102), (248, 222, 164), (255, 248, 210)], (246, 206, 132), (70, 42, 22), soft=soft, curve=.22)
def plum(t):
    c, *r = heavy(t, [(38, 10, 96), (84, 34, 178), (132, 66, 232), (184, 126, 255)], (222, 184, 255), (18, 4, 46)); return (c, *r)
iron_ = lambda t: iron(t, IRON['tones'], IRON['edge'], IRON['dark'], plate=140, rust=.12, gloss=.9)
def robep(t):
    c, *r = with_wax(plum, robe_edge, None)(t) if False else plum(t); v = V_(ang(t.p)); o = outside(t.p, t.n); c = c * (1 - .50 * smooth(.42, .06, v) * smooth(500, 330, t.p[:, 2]) * o)[:, None] * (1 - .45 * (1 - o))[:, None]
    k = robe_edge(t.p) + 5 * (noise(t.p, 20, 9, 1) - .5); w = WX(t, .45)[0] * (1 - .30 * smooth(.42, .06, v))[:, None]; c = mix(c, c * .42, smooth(-12, -1, k) * .75); c = mix(c, w, smooth(-1, 1, k)); return (mix(c, np.array([255, 250, 224.]), smooth(.5, 2.5, k) * smooth(8, 4, k) * .5 * o), *r)
def inside(P0, P1, sl, up):
    """Paint for a sleeve: wax at its mouth with tongues up the cloth, dark inside."""
    from scipy.spatial import cKDTree
    E = cKDTree(np.concatenate([sl[0].end + (np.roll(sl[0].end, -1, 0) - sl[0].end) * k for k in (0, .5)])); P0, P1 = np.array(P0, float), np.array(P1, float)
    def f(t):
        c, *r = plum(t); d = E.query(t.p)[0]; ax = P1 - P0; q = np.clip((t.p - P0) @ ax / (ax @ ax), 0, 1.1); rad = t.p - P0 - q[:, None] * ax; a = np.arctan2(rad @ unit(np.cross(ax, up)), rad @ np.asarray(up, float)); k = 40 + 26 * np.sin(a * 4 + 1) * np.abs(np.sin(a * 1.5 + .4)) + 8 * (noise(t.p, 24, 3, 1) - .5) - d
        c = mix(c, c * .42, smooth(-10, -1, k) * .75); c = mix(c, WX(t)[0], smooth(-1, 1, k)); c = mix(c, np.array([255, 216, 142.]), smooth(.5, 2, k) * smooth(7, 3.5, k) * .3); inn = smooth(.1, -.3, (t.n * unit(rad)).sum(1)) * smooth(5, 16, d); return (mix(c, np.array([36, 18, 18.]) * (.4 + .8 * t.ao)[:, None], inn * .85), *r)
    return f
def hoodp(t):
    c, *r = WX(t); q = t.p; k = crown_(q); o = smooth(-.1, .3, (t.n * unit(q - [0, 0, 720])).sum(1)); c = mix(c, c * [.50, .40, .34], smooth(-13, -1, k) * smooth(1, -1, k) * .85 * o); c = mix(c, np.array([255, 226, 156.]), smooth(1, 4, k) * smooth(13, 7, k) * .40 * o); d = np.sqrt((q[:, 0] / 37) ** 2 + ((q[:, 2] - 700) / 64) ** 2); face = (t.n * unit(q - [0, -40, 700])).sum(1); inn = smooth(.12, -.12, face) * smooth(1.18, 1.0, d) * (q[:, 1] < 20); dk = np.array([46, 19, 9.]) * (.35 + .9 * smooth(-40, -100, q[:, 1]))[:, None]; glo = np.exp(-np.min([((q[:, 0] - s * 17) / 17) ** 2 + ((q[:, 2] - 716) / 14) ** 2 for s in (1, -1)], 0)) * smooth(-10, -50, q[:, 1]); dk = dk * .5 + np.array([120., 62, 12]) * glo[:, None]; return (mix(c, dk, inn), *r)
def eyep(t): d = np.abs(t.p[:, 2] - t.p[:, 2].mean()) / 14; return ramp(d, (0, (255, 252, 214)), (.6, (255, 232, 120)), (1.1, (255, 170, 40))).astype(float), None, 0 * d, .78 + 0 * d, 0 * d
BD = lambda t: wax(t, [(96, 40, 8), (176, 92, 24), (222, 142, 54), (254, 196, 104)], (220, 110, 24), (70, 28, 8), gloss=1.0)
def tasp(t): c, *r = BD(t); a = np.arctan2(t.p[:, 1] + 96, t.p[:, 0] - 20); return (c * (1 - .5 * smooth(.35, .05, np.abs((a * 9 / math.tau) % 1 - .5) * 2) * (t.p[:, 2] < 368))[:, None], *r)
def gem_paint(t): d = (t.n @ unit(np.array([-.3, -.7, .6]))); z = np.abs(t.p[:, 2] - 313) / 33; c = ramp(.5 + .4 * d - .25 * z, (0, (255, 150, 10)), (.35, (255, 200, 36)), (.65, (255, 234, 96)), (1, (255, 252, 200))).astype(float); return c, None, 0 * d, 1 + 0 * d, 0 * d
def lampglow(fn, z0, r):      # the light of the gem on the iron round it
    def f(t): c, a, g, e, m = fn(t); k = np.exp(-((t.p[:, 2] - z0) / r) ** 2) * smooth(.3, -.5, (t.n * unit(t.p - [LX, LY, z0])).sum(1)); return mix(c, np.array([255., 150, 34]), k * .85), a, g, np.maximum(e, k * .75), m
    return f
PAINT = {"robe": robep, "inner": lambda t: heavy(t, [(18, 10, 15), (46, 31, 40), (74, 54, 63), (108, 82, 88)], dark=(8, 4, 6)), "cape": lambda t: (lambda c, *r: (mix(c, np.array([30, 12, 7.]), smooth(612, 650, t.p[:, 2]) * smooth(46, 34, np.abs(t.p[:, 0])) * smooth(0, -30, t.p[:, 1])), *r))(*WX(t)), "hood": back(hoodp, HK, HP), "eye_l": eyep, "eye_r": eyep, "hand_l": lambda t: WX(t, .35), "hand_r": lambda t: WX(t, .35), "sleeve_l": inside((62, 4, 596), (120, 4, 398), SLL, (1, 0, .2)), "sleeve_r": inside((-54, 4, 590), (-128, -96, 484), SLR, (0, 0, 1)),
         **{k: iron_ for k in ("chain", "studs")}, "cap": back(lampglow(iron_, 334, 34), LK, LP, LU), "bowl": back(lampglow(iron_, 294, 34), LK, LP, LU), "bars": back(lampglow(iron_, 313, 38), LK, LP, LU), "gem": back(gem_paint, LK, LP, LU), "belt": lit(lambda t: mats.ropes(t, **{**mats.ROPE, "tones": BEAD["tones"]}), 1.1), "knot": BD, "tassel": tasp, **{k: lambda t: heavy(t, BOOTC["tones"], BOOTC["edge"], BOOTC["dark"]) for k in ("boot_l", "boot_r")}, **{k: lambda t: heavy(t, [(30, 12, 7), (66, 30, 15), (98, 48, 25), (140, 76, 42)], (190, 112, 62), (18, 7, 4)) for k in ("sole_l", "sole_r")}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 440)), ("head", 1, (0, 6, 662)), ("arm_l", 1, (62, 4, 592)), ("fore_l", 3, (86, 4, 524)), ("arm_r", 1, (-54, 4, 588)), ("fore_r", 5, (-92, -40, 556)), ("leg_l", 0, (62, 10, 150)), ("leg_r", 0, (-62, 10, 150)), ("lamp", 6, (-184, -166, 536)), ("hem_l", 1, (40, 0, 420)), ("hem_r", 1, (-40, 0, 420)), ("tassel", 1, (20, -86, 392))]
