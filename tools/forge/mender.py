"""The healer: a short, round herb gnome in a drooping green hood, hugging a big glowing heart. A body of its own, no longer the shared porter."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
import porter as po
from porter import GOLD, LEA, BRZ, HOSE, spill, heart, heart_curve
SCALE = 1.9 / 700; FAR = 1500; TEX = 1024; KIND = "mender"; F = -math.pi / 2
# ---- the coat: a ball on two short legs
FOLD = lambda a, z: (.085 * (np.abs(np.sin(a * 5 + .5 * np.sin(z / 90) + .4)) ** .8 - .62)) * smooth(330, 150, z)
HEM = lambda a: 6 * np.sin(a * 5 + .5) - 16 * np.cos(np.asarray(a) - F)
RO = [(142, -196, 196, -176, 180), (200, -222, 222, -196, 204), (290, -230, 230, -200, 212), (380, -208, 208, -176, 192), (460, -160, 160, -130, 150), (520, -100, 100, -80, 96)]
def robe_at(a, z, rows=RO, fold=FOLD):
    from scipy.interpolate import PchipInterpolator
    q = np.array(sorted(rows), float); x0, x1, y0, y1 = (PchipInterpolator(q[:, 0], q[:, i])(z) for i in range(1, 5)); k = 1 + fold(a, z); return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(a) * k, (y0 + y1) / 2 + (y1 - y0) / 2 * np.sin(a) * k, z + 0 * a], -1)
robe = drape(RO, HEM, 28, 6, 9, folds=FOLD, hi_n=(330, 130)); inner = bodyform([(160, -178, 178, -156, 160), (230, -170, 170, -140, 150)], seg=10, lo_rows=2, n=2.0, hseg=260)
a_ = np.linspace(0, math.tau, 72, endpoint=False); p_ = robe_at(a_, 142.); p_[:, 2] = 148 - HEM(a_); o_ = p_ - [0, 4, 0]; o_[:, 2] = 0; p_ = p_ + unit(o_) * 2
band = sweep(p_, [(-5, -15), (6, -15), (6, 15), (-5, 15)], 3, (0, 0, 1), closed=True, lo=28, arc=0)
SH = np.array([158, -4, 456.])
# a shawl of rough linen round the neck, knotted
SHA = [(418, -196, 196, -164, 176), (462, -172, 172, -140, 156), (505, -120, 120, -100, 114), (530, -96, 96, -80, 92)]; shem = lambda a: 10 * np.sin(np.asarray(a) * 7) + 16 * np.cos(np.asarray(a) - F)
shawl = drape(SHA, shem, 20, 4, 10, folds=lambda a, z: .04 * np.sin(a * 9 + .6) * smooth(520, 420, z), hi_n=(300, 90))
# ---- head
HC = np.array([0, -14, 612.])      # everything above the neck is built here
def hood():
    c = Clay(22).ball(HC + [0, 20, 8], (158, 132, 122)).ball((0, 26, 540), (142, 112, 60)).ball((116, -8, 556), (58, 72, 74)).ball((-116, -8, 556), (58, 72, 74)).line([(10, 40, 706), (70, 56, 772), (160, 44, 790), (232, 14, 742), (252, -4, 672)], [84, 60, 42, 28, 17], k=30)
    LIP = [(128 * math.cos(q), -96 - 20 * math.sin(q) + 34 * math.cos(q) ** 2, 606 + (100 if math.sin(q) > 0 else 92) * math.sin(q)) for q in np.linspace(0, math.tau, 41)]; c.line(LIP, [19] * 41, k=10); c.ball((0, -168, 604), (124, 132, 96), k=8, cut=True); return clay(c, 560, 2.8, 2)
def face():
    c = Clay(16).ball((0, -34, 598), (118, 86, 92)); [c.ball((s * 62, -96, 566), (40, 30, 32), k=18) for s in (1, -1)]; c.ball((0, -128, 584), (30, 28, 25), k=8); c.ball((0, -98, 536), (40, 26, 22), k=16)
    M = [(56 * u, -124 + 22 * u * u, 546 + 20 * u * u) for u in np.linspace(-1, 1, 13)]; c.line(M, [5] + [7.5] * 11 + [5], k=4, cut=True); return clay(c, 380, 2.2, 1)
EY = [(s * 50, -112, 622) for s in (1, -1)]
eyes = group([turned([(25, -6), (24, 4), (15, 12), (0, 15)], [0, 4, 6, 0], EY[i], (s * .30, -1, .12), seg=10, arc=0, squash=(.92, 1.18)) for i, s in enumerate((1, -1))])
brows = group([limb([(s * 22, -122, 690), (s * 54, -120, 686), (s * 88, -98, 656)], [8, 12, 7], lo=3, seg=6) for s in (1, -1)])
bob = group([both(turned([(0, -30), (20, -22), (30, 0), (20, 20), (0, 27)], [0, 8, 10, 8, 0], (254, -6, 640), seg=9, arc=0), lambda m: m)])
# ---- arms: big round sleeves, elbows out, hugging the heart from below
ELB, HND = np.array([262, -112, 378.]), np.array([146, -270, 358.])
def arm():
    c = Clay(18).line([SH + [-26, 6, 6], SH + [20, -10, -4], ELB, ELB + (HND - ELB) * .60], [66, 70, 68, 62]).ball(ELB + (HND - ELB) * .58 + [0, 0, -12], (58, 56, 58)); return clay(c, 260, 3, 1)
d_ = unit(HND - ELB); wr = ELB + (HND - ELB) * .84
cuff = turned([(44, -14), (68, -14), (72, -8), (72, 10), (66, 15), (36, 15)], [0, 3, 4, 4, 3, 0], wr, d_, seg=11, arc=0)
def hand():
    c = Clay(10).cap(wr + d_ * 6, HND + d_ * 8, 38, 46); t = np.array([-.62, -.30, .0])
    for i in range(4): o = HND + np.array([-4, -16, 34 - i * 24.]); c.line([o, o + unit(np.array([-.75, -.62, -.05])) * 44, o + np.array([-66, -28, -4.])], [19, 18, 14], k=5)
    c.line([HND + [10, 6, 34], HND + [-8, -4, 74], HND + [-30, -6, 92]], [18, 16, 13], k=7); return clay(c, 230, 2.4, 1)
# ---- satchel with herbs on its left hip, the strap across
def strap():
    q = [robe_at(np.array([an]), float(z))[0] + unit(np.array([math.cos(an), math.sin(an), .1])) * 9 for an, z in ((.28, 330), (-.35, 372), (-.9, 420), (-1.45, 456))]; return sweep(q, [(-15, -5), (15, -5), (15, 6), (-15, 6)], 3, lambda P: unit((P - [0, 0, 300]) * [1, 1, .4]), lo=6, arc=0)
bag = group([block((74, 132, 116), 18, (236, -34, 262), rot("z", 8)), block((86, 142, 52), 14, (240, -36, 304), rot("z", 8))])
bclasp = turned([(20, -4), (20, 6), (10, 12), (0, 13)], [0, 3, 4, 0], (286, -42, 284), (1, -.2, 0), seg=8, arc=0)
def leaf(at, d, l, w):
    d = unit(np.array(d, float)); s = unit(np.cross(d, [0, -1, .2])); pts = [np.array(at) + d * l * k + np.array([0, -10, 0]) * math.sin(k * 3) for k in (0, .3, .65, 1)]; return sweep(pts, [(-1, -5), (1, -5), (1, 5), (-1, 5)], 1, np.array([0, -1, .3]), size=lambda k: (w * (np.sin(np.clip(k, .06, .98) * math.pi) ** .7) + 1, 1), lo=5, arc=0)
herbs = group([leaf((232, -64, 316), (.35, -.1, 1), 104, 24), leaf((240, -26, 316), (.05, .1, 1), 124, 26), leaf((246, 4, 316), (.7, .2, 1), 96, 22)])
bandage = sweep([(-150, 70, 668), (-120, -30, 694), (-60, -84, 716), (10, -86, 724), (70, -60, 722), (120, 0, 704)], [(-20, -6), (20, -6), (20, 6), (-20, 6)], 3, lambda P: unit(P - HC), lo=9, arc=0)
# ---- the heart
C0 = np.array([0, -290, 432.]); HS = 12.2; thing = heart(C0, HS, 90)
q_ = heart_curve(np.linspace(0, math.tau, 60, endpoint=False)) * (HS + .55); rim = sweep(np.stack([q_[:, 0], 0 * q_[:, 0] + C0[1], q_[:, 1] + C0[2]], 1), [(-6, -15), (7, -15), (7, 15), (-6, 15)], 3, (0, 1, 0), closed=True, lo=26, arc=0)
_b = po.body_parts(); BX = 14.0
def wide(m): return both((m[0], m[1]), lambda q: q.move(None, (BX, 0, 0), 1.0) if hasattr(q, "move") else q)
boot, sole, leg = wide(_b["boot"]), wide(_b["sole"]), wide(_b["leg"])
# ---- paints
T, E, K = ([(4, 58, 24), (10, 126, 46), (34, 192, 70), (124, 248, 124)], (184, 255, 160), (3, 24, 14))
def coat(t, tones=T, edge=E, dark=K, own=.27):
    c, *q = heavy(t, tones, edge, dark, fuzz=.10); w = np.stack([noise(t.p, 90, 11 + i, 1) for i in range(3)], 1) * 50; r = noise((t.p + w) * [1, 1, .30], 30, 21, 2); k = smooth(.46, .22, r); big = noise(t.p, 120, 31, 2); L = (.89 + .20 * smooth(.25, .75, big)) * (.80 + .22 * smooth(110, 420, t.p[:, 2]))
    c = c * L[:, None]; c = mix(c, c * .60, k * .28); c = mix(c, np.asarray(edge, float), smooth(.58, .82, r) * np.clip(sun(t.n), 0, 1) * smooth(.4, .9, t.ao) * .12); q[2] = own * smooth(.2, .6, t.ao); return (c, *q)
LIN = ([(120, 96, 60), (196, 168, 118), (240, 218, 170), (255, 246, 216)], (255, 250, 228), (60, 42, 24))
def linen(t):
    c, *q = heavy(t, *LIN, fuzz=.10); c = c * (.90 + .14 * np.cos(t.p[:, 2] * .55 + 2.5 * noise(t.p, 90, 4, 1)))[:, None]; q[2] = .24 * smooth(.2, .6, t.ao); return (c, *q)
def hoodp(t):
    c, *q = coat(t); p = t.p; lx = p[:, 0] / 128; lz = (p[:, 2] - 606) / 98; e = np.hypot(lx, lz); lip = smooth(.90, .95, e) * smooth(1.24, 1.16, e) * smooth(-66, -78, p[:, 1]); L = (.40 + .74 * sun(t.n)) * (.5 + .5 * t.ao); c = mix(c, np.array([255., 232, 150]) * (.25 + 1.0 * L)[:, None], lip * .95)
    el = np.linalg.norm((p - [0, -168, 604]) / [124, 132, 96], axis=1); dk = smooth(1.05, .99, el) * (p[:, 1] < -20) * (1 - lip); q[2] = q[2] * (1 - dk); return (mix(c, np.array([10., 30, 16]), dk), *q)
def facep(t):
    n = t.n; p = t.p; v = .18 + .66 * sun(n) ** 1.1 + .12 * np.clip(rel(t.broad), -1, 1); v = v * (.45 + .55 * smooth(.10, .85, t.ao)); c = ramp(v, (0, (150, 86, 56)), (.3, (226, 156, 110)), (.6, (255, 208, 160)), (.95, (255, 240, 208))).astype(float); x = np.abs(p[:, 0]); fr = p[:, 1] < -50
    ck = smooth(1, .3, np.hypot((x - 74) / 36, (p[:, 2] - 566) / 28)) * fr; c = mix(c, np.array([255., 112, 84]), ck * .62); ns = smooth(1, .5, np.linalg.norm((p - [0, -132, 584]) / [34, 34, 28], axis=1)); c = mix(c, np.array([255., 138, 100]), ns * .5)
    m = np.abs(p[:, 2] - (546 + 20 * (p[:, 0] / 56) ** 2)); c = mix(c, np.array([84., 16, 14]), smooth(9, 5.5, m) * smooth(60, 54, x) * fr); so = smooth(1.36, 1.02, np.hypot((x - 50) / 26, (p[:, 2] - 622) / 30)) * fr; c = mix(c, np.array([110., 50, 30]), so * .75); return c, None, .1 + 0 * v, (.36 + 0 * v), 0 * v
def eyep(t):
    x = t.p[:, 0]; s = np.sign(x); d = np.hypot((np.abs(x) - 50) / 23, (t.p[:, 2] - 622) / 27); c = ramp(d, (0, (255, 250, 200)), (.6, (255, 232, 130)), (1.0, (255, 190, 60))).astype(float); pu = np.hypot((np.abs(x) - 46) / 11, (t.p[:, 2] - 619) / 14); k = smooth(1.08, .92, pu); c = mix(c, np.array([54., 24, 8]), k); h = smooth(1.1, .8, np.hypot(x - s * 46 + 5, t.p[:, 2] - 626) / 5); c = mix(c, np.array([255., 255, 255]), h); return c, None, 0 * d, .78 * (1 - k * (1 - h)), 0 * d
WHITE = lambda t: heavy(t, [(150, 140, 124), (216, 208, 192), (250, 246, 234), (255, 255, 250)], (255, 255, 250), (80, 66, 50))
LEAFP = lambda t: heavy(t, [(30, 74, 8), (84, 150, 16), (150, 214, 40), (222, 255, 120)], (240, 255, 170), (16, 40, 6))
def hp(t):
    p = t.p - C0; s = HS; r = np.hypot(p[:, 0], p[:, 2]) / (13 * s); hl = np.clip((t.n @ unit(np.array([-.45, -.62, .62]))), 0, 1); v = .30 + .30 * smooth(-160, 90, p[:, 2]) + .34 * hl - .26 * r ** 2 + .16 * (noise(t.p, 46, 3, 2) - .5); c = ramp(v, (0, (104, 0, 22)), (.28, (190, 2, 36)), (.55, (238, 12, 50)), (.80, (255, 50, 76)), (1, (255, 142, 140))).astype(float)
    g1 = smooth(1, .7, np.hypot((p[:, 0] + 100) / 27, (p[:, 2] - 86) / 38)) * (np.abs(p[:, 1]) > 20); c = mix(c, np.array([255., 220, 212]), g1 * .9); return c, None, .5 + 0 * r, .78 + 0 * r, 0 * r
sp = lambda f, k=.5: spill(f, C0, 210, (255, 70, 80), k)
def bandp(t): c, *q = linen(t); return (mix(c, c * .6, smooth(3, 0, np.abs(((t.p[:, 0] + 200) % 74) - 37)) * .6), *q)
PAINT = {"robe": sp(coat, .30), "inner": lambda t: heavy(t, [(20, 10, 10), (40, 22, 20), (60, 34, 30), (84, 50, 42)]), "band": GOLD, "shawl": sp(linen, .25), "hood": hoodp, "face": facep, "eyes": eyep, "brows": lambda t: (np.array([255., 250, 236]) * (.55 + .5 * sun(t.n))[:, None], None, 0 * t.ao, .30 + 0 * t.ao, 0 * t.ao), "bob": GOLD, "strap": LEA, "bag": LEA, "bclasp": GOLD, "herbs": LEAFP, "bandage": bandp, "thing": hp, "cage": sp(GOLD),
         **{f"{n}_{s}": v for s in "lr" for n, v in (("boot", LEA), ("hose", HOSE), ("sole", BRZ), ("sleeve", sp(coat, .30)), ("cuff", GOLD), ("glove", LEA))}}
def rw(V): k = smooth(270, 170, V[:, 2]); return [("body", 1 - k), ("skirt", k)]
def ankle(sd): return lambda V: (lambda k: [("foot_" + sd, 1 - k), ("shin_" + sd, k)])(smooth(78, 118, V[:, 2]))
def elbow(sd):
    g = 1 if sd == "l" else -1; at = ELB * [g, 1, 1]; ax = unit(unit(HND - ELB) + unit(ELB - SH)) * [g, 1, 1]; return bend_weights(ax, at, 46, "arm_" + sd, "fore_" + sd)
def tipw(V): k = smooth(110, 220, V[:, 0]) * smooth(560, 660, V[:, 2]); return [("head", 1 - k), ("tip", k)]
AR, HN = arm(), hand()
parts = [Part("robe", robe, "robe", rw, .9, sheet=60), Part("inner", inner, "robe", rw, .4), Part("band", band, "band", rw, .9), Part("shawl", shawl, "robe", "body", .9, sheet=60), Part("hood", hood(), "robe", tipw, 1.15), Part("face", face(), "face", "head", 1.5), Part("eyes", eyes, "eye", "head", 1.5, noao=True), Part("brows", brows, "brow", "head", .9, noao=True), Part("bob", bob, "belt", "tip", .8), Part("bandage", bandage, "wrap", "head", .9),
         Part("strap", strap(), "belt", "body", .8), Part("bag", bag, "belt", "body", .9), Part("bclasp", bclasp, "belt", "body", .7), Part("herbs", herbs, "belt", "body", .9), Part("thing", thing, "thing", "thing", 1.15, noao=True), Part("cage", rim, "cage", "thing", .9)]
for sd, g in (("l", 1), ("r", -1)):
    m = (lambda x: x) if g > 0 else mirrored
    parts += [Part("boot_" + sd, m(boot), "boot", ankle(sd), .7), Part("hose_" + sd, m(leg), "hose", "shin_" + sd, .5), Part("sole_" + sd, m(sole), "boot", "foot_" + sd, .7), Part("sleeve_" + sd, m(AR), "robe", elbow(sd), .95), Part("cuff_" + sd, m(cuff), "band", "fore_" + sd, .8), Part("glove_" + sd, m(HN), "glove", "fore_" + sd, .9)]
LX = 82 + BX
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 250)), ("head", 1, (0, 10, 510)), ("arm_l", 1, tuple(SH)), ("arm_r", 1, tuple(SH * [-1, 1, 1])), ("fore_l", 3, tuple(ELB)), ("fore_r", 4, tuple(ELB * [-1, 1, 1])), ("leg_l", 0, (LX - 2, 8, 290)), ("leg_r", 0, (2 - LX, 8, 290)), ("shin_l", 7, (LX - 1, 4, 174)), ("shin_r", 8, (1 - LX, 4, 174)), ("foot_l", 9, (LX, 8, 66)), ("foot_r", 10, (-LX, 8, 66)), ("skirt", 1, (0, 0, 280)), ("thing", 0, tuple(C0)), ("tip", 2, (110, 50, 780))]
