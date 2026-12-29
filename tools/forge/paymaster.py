"""The Paymaster, sheet 35. Boss of the Gilded Treasury: a walking vault with arms of stacked coins and a hoard behind the door."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay
from bake import Part
from paint import smooth, mix, ramp, noise, cells, line_dist
from crowdkit import *
SCALE = 6.2 / 556; FAR = 2500; TEX = 2048; GLOSS = 1024
HX, ZC, HZ, DZ = 168, 357.5, 196.5, 366.0
def stud(at, d, r, h, seg=8):
    """A round bolt head, cheap but round."""
    a = np.linspace(0, math.pi / 2, 12); return turned([(r, -4), (r, h * .30), (r * .72, h * .80), (0, h)], 0, at, d, seg=seg, arc=0, fine=np.concatenate([[(r, -4)], np.stack([r * np.cos(a) ** .8, h * .15 + h * .85 * np.sin(a)], 1)]).tolist())
# ---- the safe: rounded oblongs stacked from back to front, turning into a round hole
def rect(ins, r, hi):
    k = 10 if hi else 2; m = 150 if hi else 4; hx, hz = HX - ins, HZ - ins; r = max(r - ins, 3); P = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        c = np.array([sx * (hx - r), sz * (hz - r)]); arc = [c + r * np.array([math.cos(math.radians(a0 + 90 * i / k)), math.sin(math.radians(a0 + 90 * i / k))]) for i in range(k + 1)]; P += arc
        nx = {(1, 1): (-1, 1), (-1, 1): (-1, -1), (-1, -1): (1, -1), (1, -1): (1, 1)}[(sx, sz)]; d = np.array([nx[0] * (hx - r), nx[1] * (hz - r)]) + r * np.array([math.cos(math.radians(a0 + 90)), math.sin(math.radians(a0 + 90))]); P += [arc[-1] + (d - arc[-1]) * (i + 1) / (m + 1) for i in range(m)]
    P = np.array(P); return P
def safe(hi):
    rows = []; n = 6 if hi else 1; er = 11
    def add(ins, y): q = rect(ins, 24, hi); rows.append(np.c_[q[:, 0], np.full(len(q), y), q[:, 1] + ZC])
    base = rect(0, 24, hi); an = np.arctan2(base[:, 1] / HZ, base[:, 0] / HX)
    def circ(r, y): rows.append(np.c_[r * np.cos(an), np.full(len(an), y), DZ + r * np.sin(an)])
    add(46, 87); add(41, 88); add(37, 95)
    for i in range(n + 1): a = math.pi / 2 * i / n; add(er * (1 - math.sin(a)), 95 - er + er * math.cos(a))
    for i in range(n + 1): a = math.pi / 2 * i / n; add(er * (1 - math.cos(a)), -(97 - er) - er * math.sin(a))
    add(37, -97); add(41, -91); circ(118, -91); circ(114, -87); circ(114, -26)
    return outward(skin(np.array(rows), cap=(True, True)))
body = pair(safe)
def side_panel(s):      # the raised frame on its flanks
    return [block(sz, 2.5, (s * 167.5, y, z)) for sz, y, z in (((5, 182, 34), -1, 533), ((5, 182, 38), -1, 183), ((5, 26, 330), 77, 358), ((5, 26, 330), -79, 358))]
flank = group(side_panel(1) + side_panel(-1))
# ---- copper corners
def corner(sx, sy, sz):
    L = 72; ly = 62; o = 6; K = np.array([sx * (HX + o), sy * (96 + o) - 1, ZC + sz * (HZ + o)]); D = np.array([sx, sy, sz]); q = Clay(5).box(K - D * 56, (56, 56, 56), 19)
    for ax, l in ((0, L), (1, ly), (2, L)): h = np.full(3, 90.); h[ax] = 60; c = K - D * 56; c[ax] = K[ax] - D[ax] * (l + 60); q.box(c, h, 2, k=3, cut=True)
    e = np.array([sx * (HX - 66), sy * (96 - 58), ZC + sz * (HZ - 66)]); R_ = 25
    for ax, l in ((0, 60), (1, 60), (2, 60)):
        d = np.zeros(3); d[ax] = l; 
        if ax == 1: q.cap(e - d * 2, e + d * 2, R_, R_, k=3, cut=True)
    q.cap(e - [120, 0, 0], e + [120, 0, 0], 23, 23, k=3, cut=True)
    return clay(q, 230, 2.0, 0)
caps = group([corner(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)])
bolts = []
for sx in (1, -1):
    for sz in (1, -1):
        z = ZC + sz * 163
        for sy in (1, -1): bolts += [stud((sx * 138, sy * 100.5 - 1, z), (0, sy, 0), 11, 8), stud((sx * 173, sy * 68 - 1, z), (sx, 0, 0), 10, 8)]
bolts = group(bolts)
# ---- the round door
DY = -97; DA = (0, DY, DZ); DD = (0, -1, 0)
door = turned([(0, 0), (150, 0), (158, 4), (158, 17), (153, 21), (155, 25), (155, 40), (149, 46), (127, 46), (121, 40), (119, 29), (60, 35), (0, 36)], [0, 4, 4, 3, 2, 2, 5, 5, 4, 3, 5, 10, 0], DA, DD, (0, 0, 1), seg=36, arc=1)
drv = group([stud((137 * math.cos(a), DY - 45, DZ + 137 * math.sin(a)), DD, 12, 9) for a in np.radians([45, 135, 225, 315])])
hub = turned([(47, 24), (48, 74), (42, 84), (30, 87), (0, 88)], [0, 8, 6, 8, 0], DA, DD, (0, 0, 1), seg=22, arc=2)
def clamp(a):
    p = block((38, 66, 84), 6)
    def taper(m): m.V[:, 0] *= 1 + .16 * m.V[:, 2] / 42; m.V[:, 1] += np.where(m.V[:, 1] < 0, .07 * (m.V[:, 2] - 42) * -1, 0)
    both(p, taper); R_ = rot("y", 90 - a) ; t = math.radians(a); return moved(p, R_, (120 * math.cos(t), DY - 31, DZ + 120 * math.sin(t)))
clamps = group([clamp(a) for a in (0, 90, 180, 270)])
# ---- hinges behind
hg = []
for zc in (447, 285): hg += [turned([(15, -34), (15, 34)], 0, (-126, 100, zc), (0, 0, 1), seg=12, arc=0), *[turned([(12, -5), (18, -5), (18, 5), (0, 5)] if s > 0 else [(0, -5), (18, -5), (18, 5), (12, 5)], [0, 3, 3, 0], (-126, 100, zc + s * 38), (0, 0, 1), seg=12, arc=0) for s in (1, -1)], block((42, 12, 60), 4, (-90, 96, zc)), stud((-84, 101, zc + 15), (0, 1, 0), 7, 6), stud((-84, 101, zc - 15), (0, 1, 0), 7, 6)]
hinge = group(hg)
# ---- shoulders
SD = unit(np.array([1, 0, -.30])); SP = np.array([163, -2, 412.])
socket = turned([(74, -8), (72, 10), (66, 26), (60, 33), (46, 33), (41, 26), (40, 8), (0, 6)], [0, 4, 5, 4, 4, 3, 3, 0], SP, SD, seg=24, arc=1)
SR = frame(SD, (0, 1, 0)); srv = group([stud(SP + SR @ [56 * math.cos(a), 56 * math.sin(a), 32], SD, 6, 5) for a in np.arange(8) * math.tau / 8 + math.pi / 8])
# ---- an arm of coins
AP = curve(np.array([(176, -2, 416), (204, -3, 384), (223, -8, 336), (232, -18, 286), (234, -32, 238), (232, -46, 194)], float), 1.0); AS = np.r_[0, np.cumsum(np.linalg.norm(np.diff(AP, axis=0), axis=1))]; AL = AS[-1]
def along(s): return np.array([np.interp(s, AS, AP[:, i]) for i in range(3)])
def coin(c, d, r, h, seg=17, e=3.6):
    """A thick worn coin: soft edges and a rim on its face."""
    return pair(lambda hi: (turned([(0, -h * .5 + 2), (r - 11, -h * .5 + 2), (r - 9, -h * .5), (r, -h * .5), (r, h * .5), (r - 9, h * .5), (r - 11, h * .5 - 2), (0, h * .5 - 2)], [0, 1, 1, 3, 3, 1, 1, 0], c, d, (0, 1, 0), seg=seg)[0] if hi else turned([(0, -h * .5), (r * 1.01 - e * .5, -h * .5), (r * 1.01, -h * .5 + e * .5), (r * 1.01, h * .5 - e * .5), (r * 1.01 - e * .5, h * .5), (0, h * .5)], 0, c, d, (0, 1, 0), seg=seg, arc=0)[1]))
rng = np.random.default_rng(35); TH = np.array([22, 27, 22, 29, 25, 30, 24, 31, 26, 30.]); TH = TH * (AL + 6) / TH.sum(); CO, s0 = [], -2.0
for i, h in enumerate(TH):
    s = s0 + h / 2; s0 += h; k = np.clip(s / AL, 0, 1); c = along(s); d = unit(along(min(s + 6, AL)) - along(max(s - 6, 0)) + 1e-9); thin = i % 2 == 0
    r = np.interp(k, (0, .15, .5, .85, 1), (38, 43, 48, 50, 49)) - (3.5 if thin else 0); j = np.array([(-1) ** i * rng.uniform(.02, .075), rng.uniform(-.055, .055), 0]); c = c + np.array([(-1) ** (i // 1) * rng.uniform(2, 4.5), rng.uniform(-4, 4), 0]); r = r + rng.uniform(-2.5, 2.5); CO.append((c, unit(d + j), r, h - 1.2, s))
coins = [coin(c, d, r, h) for c, d, r, h, _ in CO]; spine = limb([along(q) for q in np.linspace(4, AL - 6, 6)], [35, 39, 43, 45, 45, 43], lo=9, seg=9)
NB = ["arm_", "ar2_", "ar3_", "hand_"]; BS = np.array([0, .31, .60, .86]) * AL; BM = np.array([.12, .45, .72, .95]) * AL; BP = [along(s) for s in BS]
def chain(sd):
    g = 1 if sd == "l" else -1
    def wt(s): return [(NB[i] + sd, np.interp(s, BM, np.eye(4)[i])) for i in range(4)]
    def fk(k): return lambda V: wt(np.full(len(V), CO[k][4]))
    def g_(V): q = V * [g, 1, 1]; i = np.argmin(np.linalg.norm(q[:, None] - AP[None, ::3], axis=2), 1); return wt(AS[::3][i])
    return fk, g_
def joint(a, b, r, tip=False, seg=10):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); return turned([(0, 0), (r * .86, 0), (r, 4), (r, L - 4), (r * .86, L), (0, L)] if not tip else [(0, 0), (r * .86, 0), (r, 4), (r, L * .45), (r * .78, L * .82), (r * .4, L), (0, L * 1.02)], [0, 3, 4, 4, 3, 0] if not tip else [0, 3, 6, 10, 10, 6, 0], a, b - a, (0, 1, 0), seg=seg, arc=0)
def finger(ps, r): return [joint(ps[i], ps[i + 1], r * (1 - .03 * i), i == len(ps) - 2) for i in range(len(ps) - 1)]
fing = group(finger([(238, -90, 206), (239, -99, 176), (230, -103, 146), (207, -102, 121)], 20.5) + finger([(254, -61, 200), (256, -68, 171), (246, -71, 141), (222, -70, 115)], 21) + finger([(262, -28, 198), (264, -34, 169), (254, -37, 142), (233, -37, 120)], 19.5) + finger([(200, -66, 226), (190, -76, 196), (190, -80, 158)], 19)); knuck = clay(Clay(10).cap((234, -44, 206), (240, -56, 186), 40, 34).cap((238, -88, 200), (250, -32, 196), 17, 17), 130, 3, 1)
# ---- legs and boots
def pant(): return bodyform([(26, 38, 170, -60, 60), (60, 38, 168, -62, 58), (86, 38, 162, -68, 56), (125, 36, 156, -66, 54), (172, 36, 150, -62, 52)], seg=18, lo_rows=4, n=2.4)
leg = pant(); band = hoop(leg, 84, 126, 9, 18, r=4); brv = group([stud(*on(leg, 105, a, 8), 10, 8) for a in np.arange(8) * math.tau / 8 + math.pi / 8 * 0])
sole = bodyform([(0, 27, 177, -137, 58), (3, 24, 180, -140, 61), (25, 24, 180, -140, 61), (29, 29, 175, -135, 57)], seg=20, n=2.9); _a = np.linspace(0, math.pi / 2, 40); toe = turned([(70, 0), (70, 12), (65, 31), (52, 47), (31, 57), (0, 61)], 0, (102, -66, 25), (0, 0, 1), (0, 1, 0), seg=24, squash=(1, .96), arc=0, fine=np.concatenate([[(70, 0)], np.stack([70 * np.cos(_a) ** .82, 8 + 53 * np.sin(_a) ** .95], 1)]).tolist())
# ---- the hoard
rng = np.random.default_rng(8); HC = []
for i, (x, z, y) in enumerate([(-86, 300, -52), (-52, 318, -48), (-18, 330, -44), (18, 338, -44), (52, 324, -48), (86, 304, -52), (-68, 286, -68), (-34, 300, -66), (2, 312, -64), (38, 304, -66), (70, 288, -68), (-48, 270, -78), (-14, 278, -80), (22, 280, -80), (52, 270, -78), (4, 256, -84), (-8, 358, -40), (30, 356, -38)]):
    HC.append((np.array([x, y, z]) + rng.uniform(-4, 4, 3), unit(np.array([rng.uniform(-.6, .6), -1, rng.uniform(.1, 1.3)]))))
heap = clay(Clay(14).line([(-84, -26, 280), (-40, -26, 304), (0, -26, 318), (42, -26, 306), (84, -26, 280)], [26, 28, 30, 28, 26]).line([(-60, -40, 262), (0, -44, 258), (60, -40, 262)], [24, 26, 24]), 180, 3, 1); hoard = group([coin(c, d, 25, 10, 9, 2.5) for c, d in HC]); hback = turned([(0, 0), (113, 0), (113, 3), (0, 3)], 0, (0, -26, DZ), DD, (0, 0, 1), seg=20, arc=0)
# ---- what comes out of him in the end: made far in front of him, kept tiny inside him until then
FAR_Y = -700.
def disc(c, d, r, h, seg=8): return pair(lambda hi: turned([(0, -h * .5), (r, -h * .5), (r, h * .5), (0, h * .5)], 0 if not hi else [0, 2, 2, 0], c, d, (0, 1, 0), seg=seg if not hi else 40, arc=0)[0 if hi else 1])
def dome(x, y): return float(np.interp(math.hypot(x / 200, (y + 205) / 146), [0, .18, .44, .72, 1], [116, 108, 72, 30, 0]))
PILE = moved(turned([(1.0, 0), (.72, 30), (.44, 72), (.18, 108), (0, 116)], [0, 4, 4, 4, 0], (0, 0, 0), (0, 0, 1), (0, 1, 0), seg=18, arc=1), np.diag([200., 146, 1]), (0, -205 + FAR_Y, 0))
rng = np.random.default_rng(12); PC = []
for a, q in [(-1.5, .30), (-.6, .45), (.5, .5), (1.6, .35), (2.6, .55), (3.6, .5), (4.5, .72), (5.4, .75), (.0, .8)]:
    x, y = 176 * q * math.cos(a), -205 + 134 * q * math.sin(a); PC.append(disc((x, y + FAR_Y, dome(x, y) + 4), unit(np.array([x / 176 * .7 + rng.uniform(-.3, .3), (y + 205) / 134 * .7 + rng.uniform(-.3, .3), 1])), 29, 10))
LOOSE = [[(-120, -330, 0), (-60, -395, 30), (-175, -390, 60), (-105, -440, 100)], [(110, -345, 10), (170, -410, 40), (60, -430, 80), (215, -330, 120)], [(0, -372, 15), (30, -480, 70), (-30, -520, 20), (-235, -440, 44)]]
def loose(l): return group([disc((x, y + FAR_Y, 7 + (18 if a > 90 else 0)), unit(np.array([math.cos(a) * (.1 if a <= 90 else .9), math.sin(a) * .1, 1])), 30, 10) for x, y, a in l])
LOOSE = [loose(l) for l in LOOSE]; dark = turned([(114, 3), (0, 3.2)], 0, (0, 60, DZ), DD, (0, 0, 1), seg=20, arc=0)
fc, fs = chain("l"); fcr, fsr = chain("r")
parts = [Part("body", body, "iron", "body", 1), Part("flank", flank, "iron", "body", .9), Part("caps", caps, "bronze", "body", 1), Part("bolts", bolts, "stud", "body", .8), Part("door", door, "bronze", "door", 1.15), Part("drv", drv, "stud", "door", .9), Part("hub", hub, "bronze", "dial", 1.1), Part("clamps", clamps, "bronze", "dial", 1.05), Part("hinge", hinge, "bronze", "body", .8),
         Part("heap", heap, "glow", "hoard", .8, noao=True), Part("hoard", hoard, "glow", "hoard", .8, noao=True), Part("hback", hback, "glow", "body", .5, noao=True), Part("dark", dark, "dark", "lid", .3, noao=True),
         Part("pile", PILE, "gold", "pile", .55, noao=True), Part("pcoins", group(PC), "gold", "pile", .6, noao=True), *[Part(f"loose{i}", q, "gold", f"sp{i}", .6, noao=True) for i, q in enumerate(LOOSE)]]
for sd, m, a, b in (("l", lambda q: q, fc, fs), ("r", mirrored, fcr, fsr)):
    parts += [Part("socket_" + sd, m(socket), "bronze", "body", .95), Part("srv_" + sd, m(srv), "stud", "body", .7), *[Part(f"coin{k}_" + sd, m(coins[k]), "gold", a(k), 1.0) for k in range(len(CO))], Part("spine_" + sd, m(spine), "dark", b, .4), Part("fing_" + sd, m(fing), "gold", "fing_" + sd, 1.0), Part("knuck_" + sd, m(knuck), "gold", "hand_" + sd, .7),
              Part("leg_" + sd, m(leg), "iron", "leg_" + sd, .9), Part("band_" + sd, m(band), "bronze", "leg_" + sd, .9), Part("brv_" + sd, m(brv), "stud", "leg_" + sd, .7), Part("sole_" + sd, m(sole), "bronze", "leg_" + sd, .95), Part("toe_" + sd, m(toe), "bronze", "leg_" + sd, 1)]
# ---- paint
def metal(t, tones, edge, dark, gloss=.8, big_=.20, vein=.35, vsize=52, hi=.30, dent=.5, k=1.0, pct=95, ek=.80, chip=.84):
    """The sheets' worked metal: broad soft light, thin bright worn edges, dark seams, faint pale veins."""
    n = t.n; big = noise(t.p, 70, t.seed + 1, 2); d1, d2, idn = cells(t.p, vsize, t.seed + 3, .95, .18); f = np.clip(rel(t.fine, pct), -1, 1); ao = smooth(.08, .92, t.ao); v = .03 + .66 * sun(n) ** 1.45 + big_ * (big - .5) + .07 * (idn - .5); v = v * (.22 + .78 * ao)
    c = ramp(v, *zip((0, .30, .56, .90), tones)).astype(float) * k; pt = smooth(.55, .85, noise(t.p, 55, t.seed + 7, 2)) * ao; c = c * (1 + hi * pt)[:, None]; on_ = smooth(.48, .66, noise(t.p, 58, t.seed + 8, 2)); L = (.42 + .62 * sun(n))[:, None]
    c = mix(c, np.asarray(edge, float) * L, smooth(.034, .008, d2) * on_ * vein); c = mix(c, np.asarray(dark, float), np.clip(smooth(.30, .95, -f) * .75 * smooth(-.92, -.7, n[:, 2]) + smooth(.40, .10, t.near) * .55, 0, 1)); br = noise(t.p, 15, t.seed + 9, 2); e = smooth(.34, .80, f + .40 * (br - .5)) * smooth(-.92, -.7, n[:, 2]) * smooth(.25, .6, t.ao); c = mix(c, np.asarray(edge, float) * (.62 + .45 * sun(n))[:, None], e * ek)
    c = mix(c, np.asarray(dark, float), smooth(chip, chip + .06, noise(t.p, 11, t.seed + 12, 1)) * smooth(.25, .6, f) * smooth(-.92, -.7, n[:, 2]) * .7); s = shine(n, 16) * ao * gloss; c = c + s[:, None] * np.array([92, 66, 40.]); sd = t.seed; gl = np.clip((.42 + .30 * e + .25 * (big - .5)) * min(1, .35 + gloss * .6) * smooth(.15, .55, t.ao), 0, 1)
    return c, (lambda p: dent * (6 * noise(p, 36, sd + 21, 1) + 1.6 * noise(p, 15, sd + 22, 1))), gl, 0 * v, 1 + 0 * v
PL = lambda t: metal(t, [(9, 12, 20), (21, 27, 41), (36, 45, 64), (78, 94, 122)], (140, 158, 186), (5, 7, 13), gloss=.30, vein=.22, vsize=70, dent=.35, pct=97)
CU = lambda t: hammer(metal(t, [(62, 32, 8), (132, 80, 20), (196, 132, 42), (246, 194, 92)], (255, 228, 150), (34, 15, 4), gloss=.8, vein=.15, pct=93, chip=.90), t)
RD = lambda t: hammer(metal(t, [(58, 6, 10), (138, 18, 22), (204, 40, 34), (250, 104, 70)], (255, 200, 140), (34, 3, 6), gloss=.9, vein=.15, pct=93, chip=.90), t)
def hammer(r, t, size=17):
    """Small flat dents, each with one lighter side."""
    d1, d2, idn = cells(t.p, size, 31, .9, .25); big = smooth(.35, .65, noise(t.p, 46, 33, 2)); c = r[0] * (1 + (.26 * (idn - .5) + .10 * smooth(.10, .0, d2)) * (.4 + .6 * big))[:, None]; return (c, *r[1:])
CT = lambda t: metal(t, [(28, 14, 8), (62, 36, 19), (102, 64, 34), (166, 114, 66)], (232, 180, 116), (18, 8, 4), gloss=.8, vein=.14, vsize=34, chip=2, pct=93, hi=.4)
ST = lambda t: metal(t, [(96, 60, 22), (164, 114, 48), (216, 166, 82), (252, 218, 140)], (255, 238, 180), (40, 20, 6), gloss=1.0, vein=0, dent=.2, ek=.35, chip=2)
AU0 = lambda t: metal(t, [(128, 78, 14), (212, 152, 44), (248, 208, 96), (255, 244, 186)], (255, 252, 226), (92, 52, 8), gloss=1.1, vein=.34, vsize=26, dent=.4, ek=.5, chip=2)
AU = AU0
CA, CB, CR_, CH_ = (np.array([x[i] for x in CO]) for i in range(4))
def coinp(t, who):
    """Every coin of the stack: a bright worn lip along both rims, a dark gap between, nicks here and there."""
    c, h, g, e, m = AU0(t); q = t.p * np.where(t.p[:, :1] < 0, [-1, 1, 1], [1, 1, 1]); w = q[:, None] - CA[None]; ax = (w * CB[None]).sum(2); rd = np.linalg.norm(w - ax[..., None] * CB[None], axis=2); i = np.full(len(q), who); k = np.arange(len(q)); a = ax[k, i]; r = rd[k, i]; hh = CH_[i] * .5
    side = smooth(-4.5, -2.5, r - CR_[i]); L = (.50 + .60 * sun(t.n))[:, None]; br = noise(t.p, 16, 77, 2); up = -a / hh; c = c * (.98 + .22 * up)[:, None] * (1 + .13 * np.sin(i * 7.7))[:, None]      # lighter to its upper edge
    lip = smooth(3.0, 1.0, np.abs(a + hh - 1.8)) * side; c = mix(c, np.array([255., 246, 204]) * L, lip * smooth(.26, .5, br) * .9); low = smooth(hh * .55, hh - .5, a) * side; c = mix(c, np.array([168., 104, 22]) * (.7 + .4 * sun(t.n))[:, None], low * .5)
    face = smooth(hh - 2.6, hh - 1.2, np.abs(a)) * smooth(-3.5, -5.5, r - CR_[i]); c = mix(c, np.array([206., 146, 48]) * (.8 + .35 * noise(t.p, 14, 78, 2))[:, None], face * .95); gr = smooth(1.6, .5, np.abs(r - CR_[i] + 10)) * face; c = mix(c, np.array([110., 64, 8]), gr * .7)
    ang = np.arctan2(((q - CA[i]) * [0, 1, 0]).sum(1), ((q - CA[i]) * [1, 0, 0]).sum(1)); nt = smooth(.86, .97, np.cos(ang * 3 + i * 2.1)) * smooth(-hh * .2, -hh + 1, a) * smooth(.45, .6, noise(t.p, 26, 92, 1)) * side; c = mix(c, np.array([86., 38, 2]), nt * .75); return c, h, g, e, m
def capp(t):
    """The steel toe cap: a bright worn ridge along its back edge and a few cracks."""
    c, h, g, e, m = CT(t); y, z = t.p[:, 1], t.p[:, 2]; k = np.exp(-(((t.p[:, 0] - np.sign(t.p[:, 0]) * 96) / 34) ** 2 + ((y + 96) / 26) ** 2)); c = c * (1 + .22 * k)[:, None]; b = smooth(3.4, 1.2, np.abs(z - 27)) ; c = mix(c, c * .4, b * .6); return c, h, g, e, m
def bodyp(t):
    hid = (t.p[:, 1] < -20) * (np.hypot(t.p[:, 0], t.p[:, 2] - DZ) < 178); t.ao = np.where(hid, np.maximum(t.ao, .80), t.ao); t.near = np.where(hid, np.maximum(t.near, .8), t.near); c, h, g, e, m = PL(t); x, y, z = t.p.T
    inside = smooth(-88, -80, y) * (np.hypot(x, z - DZ) < 116.5) * (y < -20); w = np.clip(noise(t.p, 30, 4, 2) * .5 + .8 * smooth(420, 260, z), 0, 1); c = mix(c, ramp(w, (0, (120, 44, 6)), (.6, (214, 110, 14)), (1, (255, 176, 40))).astype(float), inside); e = np.maximum(e, inside * .72)
    fr = np.abs(y + 1) > 84; qx, qz = HX - np.abs(x), HZ - np.abs(z - ZC); d = np.where(fr, np.minimum(qx, qz), np.minimum(96 - np.abs(y), qz)); out = np.where(fr, 1.0, 0.0); br = smooth(.40, .62, noise(t.p, 22, 61, 2)); LG = np.array([150., 172, 206]) * (.4 + .65 * sun(t.n))[:, None]
    c = mix(c, LG, smooth(2.2, .8, np.abs(d - 37)) * out * br * .75 * (1 - inside)); c = mix(c, c * .45, smooth(3.4, 1.2, np.abs(d - 41.5)) * out * .8 * (1 - inside)); c = mix(c, LG, smooth(3.4, 1.4, np.abs(d - 3.5)) * smooth(.45, .66, noise(t.p, 17, 62, 2)) * .6)
    ln = smooth(2.6, 1.2, np.abs(x + 126)) * (y > 80) * (np.abs(z - ZC) < 158); c = mix(c, c * .35, ln * .8)
    for pts, wd in (([(70, 88, 418), (34, 88, 446), (16, 88, 466)], 3.4), ([(74, 88, 404), (48, 88, 420), (22, 88, 434)], 2.4), ([(60, 88, 436), (40, 88, 452)], 2.0), ([(66, 88, 246), (46, 88, 266)], 2.0), ([(54, 88, 238), (40, 88, 248)], 1.6)):
        d, s = line_dist(t.p, pts); r = wd * np.sin(np.clip(s, .02, .98) * math.pi) ** .6; q = smooth(1.2, .5, d / np.maximum(r, .3)) * (y > 80); c = mix(c, np.array([168., 112, 92]), smooth(3.2, 1.2, d / np.maximum(r, .3)) * (y > 80) * .5); c = mix(c, np.array([18., 9, 12]), q)
    return c, h, g * (1 - inside), e, m
def doorp(t):
    q = t.p - np.array([0, 0, DZ]); r = np.hypot(q[:, 0], q[:, 2]); hid = (np.minimum(np.abs(q[:, 0]), np.abs(q[:, 2])) < 27) * (r > 72) | (t.p[:, 1] > DY - 4); t.ao = np.where(hid, np.maximum(t.ao, .72), t.ao); t.near = np.where(hid, np.maximum(t.near, .75), t.near); c, h, g, e, m = RD(t); q = t.p - np.array([0, 0, DZ]); r = np.hypot(q[:, 0], q[:, 2]); sp_ = np.exp(-((q[:, 0] - 50) ** 2 + (q[:, 2] - 66) ** 2) / 55 ** 2) + .6 * np.exp(-((q[:, 0] + 70) ** 2 + (q[:, 2] - 20) ** 2) / 40 ** 2); c = c * (1 + .42 * sp_ * (r < 118))[:, None]; c = mix(c, c * .5, smooth(66, 50, r) * (r > 46) * .6); c = mix(c, c * .45, smooth(108, 121, r) * smooth(127, 122, r) * .7)
    LG = np.array([255., 196, 118]) * (.45 + .6 * sun(t.n))[:, None]; br = smooth(.34, .56, noise(t.p, 24, 71, 2)); top_ = t.p[:, 1] < DY - 36
    for rr, wd, kk in ((152.5, 2.2, .8), (126.5, 1.8, .7)): c = mix(c, LG, smooth(wd, .6, np.abs(r - rr)) * br * kk * top_)
    for pts, wd in (([(46, 0, 312), (58, 0, 306), (64, 0, 292), (78, 0, 284)], 3.4), ([(58, 0, 306), (74, 0, 308)], 2.2), ([(64, 0, 292), (56, 0, 282)], 2.0)):
        d, s = line_dist(t.p * [1, 0, 1], pts); w = wd * (1.05 - .8 * s); fr = t.p[:, 1] < DY - 20; c = mix(c, np.array([255., 188, 108]), smooth(3.0, 1.4, d / w) * fr * .35); c = mix(c, np.array([52., 20, 7]), smooth(1.1, .55, d / w) * fr * .9)
    bk = (t.p[:, 1] > DY - 3); c = mix(c, PL(t)[0] * [1.2, 1.0, .9], bk * .8); u, w = np.abs(q[:, 0]) - 56, q[:, 2] - 54; ca, sa = math.cos(math.radians(24)), math.sin(math.radians(24)); x_, z_ = u * ca + w * sa, -u * sa + w * ca; fr = (t.p[:, 1] < DY - 20) * (r < 116)
    low = np.abs(x_) ** 2 / 52 - 13; din = np.minimum(np.minimum(7 - z_, z_ - low), 29 - np.abs(x_)); c = mix(c, np.array([24., 5, 4]), smooth(-9, -5, din) * fr); lit_ = smooth(-.8, 1.0, din) * fr; core = smooth(0, 7, din)[:, None]
    brow = smooth(3.5, 1.5, np.abs(z_ - 15.5)) * (np.abs(x_) < 34) * fr; c = mix(c, np.array([255., 176, 120]), brow * .75); c = mix(c, np.array([255., 178, 40]) * (1 - core) + np.array([255., 250, 190]) * core, lit_); e = np.maximum(e, lit_ * .72); g = g * (1 - lit_); return c, h, g, e, m
def hubp(t):
    c, *r = RD(t); q = t.p - np.array([0, 0, DZ]); rr = np.hypot(q[:, 0], q[:, 2]); fr = t.p[:, 1] < DY - 78; c = c * (1 + .45 * np.exp(-((q[:, 0] + 6) ** 2 + (q[:, 2] - 10) ** 2) / 24 ** 2) * fr - .18 * smooth(34, 42, rr) * fr)[:, None]
    c = mix(c, np.array([255., 200, 122]) * (.5 + .55 * sun(t.n))[:, None], smooth(2.6, .8, np.abs(rr - 42.5)) * fr * .75 * smooth(.3, .5, noise(t.p, 22, 5, 2)))
    dk = np.maximum(13 - np.hypot(q[:, 0], q[:, 2] - 9), np.minimum(6 - q[:, 2] * .28 - np.abs(q[:, 0]) , np.minimum(q[:, 2] + 24, 9 - q[:, 2]))); c = mix(c, np.array([24., 5, 4]), smooth(-5, -2.5, dk) * fr); k = smooth(-.6, .8, dk) * fr; c = mix(c, np.array([255., 226, 120]), k); r[2] = np.maximum(r[2], k * .72); r[1] = r[1] * (1 - k); return (c, *r)
def legp(t):
    c, h, g, e, m = PL(t); d, s = line_dist(t.p * [0, 0, 1] + np.c_[t.p[:, 1], 0 * t.ao, 0 * t.ao], [(8, 0, 80), (13, 0, 66), (8, 0, 52), (12, 0, 36)]); c = mix(c, np.array([16., 8, 10]), smooth(1.3, .7, d / (2.2 * (1.1 - .8 * s))) * (np.abs(t.p[:, 0]) > 120)); return c, h, g, e, m
def hot(t):
    """The hoard, lit by itself: every coin bright on its face, deep orange down between them."""
    q = t.p; w = q[:, None] - np.array([c for c, _ in HC])[None]; D = np.array([d for _, d in HC]); ax = (w * D[None]).sum(2); rd = np.linalg.norm(w - ax[..., None] * D[None], axis=2); i = np.argmin(np.maximum(np.abs(ax) / 5, rd / 25), 1); k = np.arange(len(q)); r = rd[k, i]; a = ax[k, i]; dep = smooth(-34, -86, q[:, 1]); face = smooth(3, 4.4, a)
    other = np.where(np.arange(len(HC))[None] == i[:, None], 99, np.linalg.norm(w, axis=2) + 30 * (np.array([c[1] for c, _ in HC])[None] > np.array([c[1] for c, _ in HC])[i][:, None])).min(1); sh = smooth(12, 34, other)
    v = (.12 + .34 * dep + .34 * face + .20 * sun(t.n)) * (.45 + .55 * sh); c = ramp(v, (0, (96, 34, 2)), (.28, (190, 88, 6)), (.52, (244, 156, 18)), (.80, (255, 214, 72)), (1, (255, 246, 168))).astype(float); c = mix(c, np.array([150., 66, 4]), smooth(1.8, .6, np.abs(r - 17.5)) * face * .7); c = mix(c, np.array([255., 244, 160]), smooth(2.4, .8, np.abs(r - 23.5)) * face * .6); return c, None, 0 * v, .34 + .22 * v, 0 * v
def heapp(t): v = smooth(250, 330, t.p[:, 2]); return ramp(v, (0, (150, 62, 4)), (1, (232, 132, 16))).astype(float), None, 0 * v, .55 + 0 * v, 0 * v
def backp(t): r = np.hypot(t.p[:, 0], t.p[:, 2] - 330) / 130; z = 0 * r; return ramp(r, (0, (255, 214, 84)), (.45, (250, 150, 22)), (1, (130, 48, 6))).astype(float), None, z, z + .80, z
def spilt(t):
    """Gold that lies in the dark of the arena: bright by itself, a little."""
    c, h, g, e, m = AU(t); return c * 1.05, h, g, .34 + 0 * e, m
def pilep(t):
    q = t.p.copy(); d1, d2, idn = cells(q * [1, 1, .7], 21, 5, .95, .2); v = np.clip(.36 + .60 * (idn - .4) + .34 * sun(t.n) + .26 * smooth(.34, .10, d1) - .45 * smooth(.12, .02, d2), 0, 1) * (.5 + .5 * smooth(0, 60, q[:, 2])); c = ramp(v, (0, (92, 40, 4)), (.35, (196, 116, 20)), (.65, (246, 190, 62)), (1, (255, 240, 160))).astype(float); return c, None, .5 + 0 * v, .30 + 0 * v, 1 + 0 * v
def HO(t):
    t.ao = np.maximum(t.ao, .55); t.near = np.maximum(t.near, .6); return tuple(x * .62 if i == 0 else x for i, x in enumerate(AU(t)))
PAINT = {"body": bodyp, "flank": PL, "caps": CU, "bolts": ST, "door": doorp, "drv": ST, "hub": hubp, "clamps": CU, "hinge": CU, "heap": heapp, "hoard": hot, "hback": backp, "dark": lambda t: (np.tile(np.array([14., 8, 12]), (len(t.p), 1)), None, 0 * t.ao, 0 * t.ao, 0 * t.ao), "pile": pilep, "pcoins": spilt, "loose0": spilt, "loose1": spilt, "loose2": spilt}
for s in "lr": PAINT.update({"socket_" + s: CU, "srv_" + s: ST, **{f"coin{k}_" + s: (lambda t, k=k: coinp(t, k)) for k in range(len(CO))}, "spine_" + s: HO, "fing_" + s: AU, "knuck_" + s: HO, "leg_" + s: legp, "band_" + s: CU, "brv_" + s: ST, "sole_" + s: CU, "toe_" + s: lambda t: hammer(capp(t), t)})
m_ = lambda p: (-p[0], p[1], p[2])
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 172)), ("door", 1, (-152, DY, DZ)), ("dial", 2, (0, DY, DZ))]
for g, sd in ((1, "l"), (-1, "r")):
    k = len(BONES); pt = lambda p: tuple(np.asarray(p) * [g, 1, 1]); BONES += [("arm_" + sd, 1, pt(BP[0])), ("ar2_" + sd, k, pt(BP[1])), ("ar3_" + sd, k + 1, pt(BP[2])), ("hand_" + sd, k + 2, pt(BP[3])), ("fing_" + sd, k + 3, (g * 238, -56, 200))]
BONES += [("leg_l", 0, (95, -4, 160)), ("leg_r", 0, (-95, -4, 160))]
BONES += [("hoard", 1, (0, -60, 262)), ("lid", 1, (0, 60, DZ)), ("pile", 1, (0, -205 + FAR_Y, 0)), ("sp0", 1, (-115, -390 + FAR_Y, 0)), ("sp1", 1, (140, -380 + FAR_Y, 0)), ("sp2", 1, (-40, -450 + FAR_Y, 0))]
