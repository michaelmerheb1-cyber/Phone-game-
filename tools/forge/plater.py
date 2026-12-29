"""The shield carrier: a low, wide turtle of a man. A plated shell on his back, a tall round-topped shield before him, and two worried eyes over the rim."""
import copy
from carriers3 import *
KIND = "plater"; FAR = 1500; TEX = 1024
HZ = 104.; HEM = lambda a: 8 * np.sin(a * 4 + .5) - 12 * np.cos(np.asarray(a) - F)
RO = [(104, -206, 206, -168, 186), (180, -202, 202, -156, 178), (300, -196, 196, -140, 170), (420, -168, 168, -112, 146), (500, -118, 118, -78, 104), (536, -80, 80, -56, 74)]
FOLD = lambda a, z: (.13 * (np.abs(np.sin(a * 5 + .5 * np.sin(z / 90) + .4)) ** .8 - .62)) * smooth(400, 150, z)
robe = drape(RO, HEM, 26, 5, 9, folds=FOLD, hi_n=(330, 130)); inner = bodyform([(128, -180, 180, -146, 160), (240, -160, 160, -120, 140), (330, -120, 120, -90, 110)], seg=10, lo_rows=2, n=2.0, hseg=200)
def ring_(z, k, h, o, lo=20):
    b = np.linspace(0, math.tau, 60, endpoint=False); q = np.array(RO); f = [np.interp(z, q[:, 0], q[:, i]) for i in range(1, 5)]; w = 1 + FOLD(b, z); p = np.stack([f[1] * np.cos(b) * k * w, (f[2] + f[3]) / 2 + (f[3] - f[2]) / 2 * np.sin(b) * k * w, z + 0 * b - (HEM(b) if z < 130 else 0)], 1); return sweep(p, [(-4, -h), (o, -h), (o, h), (-4, h)], 3, (0, 0, 1), closed=True, lo=lo, arc=0)
band = ring_(118., 1.01, 15, 6, 24); belt = ring_(286., 1.02, 18, 9, 16); buckle = sweep([np.array([x, -152, 286 + z]) for x, z in ((-34, -28), (34, -28), (34, 28), (-34, 28))], [(-7, -8), (7, -8), (7, 8), (-7, 8)], 2.5, (0, 1, 0), closed=True, smooth_=False, arc=0)
# the shell: a dome of plates on his back
SC, SD = np.array([0, 118, 330.]), unit(np.array([0, 1, .26]))
def shell_():
    m = turned([(214, -12), (222, 0), (206, 40), (160, 92), (90, 124), (0, 134)], [0, 6, 40, 40, 40, 0], SC, SD, seg=15, arc=1, squash=(1, 1.06)); return m
dome = shell_(); srim = turned([(204, -26), (226, -22), (236, -6), (230, 14), (212, 16)], [0, 6, 10, 6, 0], SC, SD, seg=20, arc=0, squash=(1, 1.06)); SF = frame(SD, (0, 1, 0))
spikes = group([turned([(0, -12), (24, -10), (15, 14), (0, 36)], [0, 3, 6, 0], SC + SD * h + SF @ np.array([math.cos(q) * r, math.sin(q) * r, 0]), SD, seg=6, arc=0) for h, r, q in ((132, 0, 0),) + tuple((104, 118, math.pi / 3 * k) for k in range(6))])
# the hood, a size larger, and what looks out of it
HS, HO = 1.12, np.array([0, 20, 606.]); bp = porter.body_parts(); _h = bp["hood"][0]; _h.V[:, 2] = np.where(_h.V[:, 2] > 662, 662 + (_h.V[:, 2] - 662) * .55, _h.V[:, 2]); hood = moved((_h, lighten(_h.copy(), 380)), None, HO * (1 - HS) + np.array([0, 0, 10.]), HS)
eyes = group([turned([(27, -14), (24, 4), (14, 13), (0, 16)], [0, 9, 6, 0], (s * 38, -70, 616), (s * .10, -1, .10), seg=10, arc=0, squash=(1, 1.12)) for s in (1, -1)])
brow = group([limb([(s * 12, -96, 662), (s * 40, -92, 656), (s * 68, -72, 640)], [6, 8, 5], lo=3, seg=5) for s in (1, -1)])
# the shield
Y, W0, ZB, ZT = -258., 212, 40, 566
def half(v): return W0 * np.where(v > .60, np.sqrt(np.clip(1 - ((v - .60) / .40) ** 2, 0, 1)), np.where(v < .30, .74 + .26 * np.sin(np.clip(v / .30, 0, 1) * math.pi / 2), 1))
def pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, Y + 58 * (x / W0) ** 2 + 16 * ((z - 300) / 260) ** 2 * (z > 300) - 22 * smooth(220, 40, z), z], -1)
def fn(u, v): return pt((u * 2 - 1) * (half(v) + .5), ZB + (ZT - ZB) * v)
plate = shell(fn, 8, 11, 13, (260, 360)); v = np.linspace(0, 1, 70); w = half(v); L = np.concatenate([np.stack([w, ZB + (ZT - ZB) * v], 1), np.stack([-w, ZB + (ZT - ZB) * v], 1)[::-1], np.stack([np.linspace(-w[0], w[0], 12)[1:-1], np.full(10, ZB)], 1)]); L = L[np.r_[True, np.linalg.norm(np.diff(L, axis=0), axis=1) > 1]]
rim = sweep(pt(L[:, 0], L[:, 1]), [(-15, -15), (15, -15), (15, 15), (-15, 15)], 6, lambda p: np.tile([0, 1., 0], (len(p), 1)), closed=True, lo=30, arc=0)
BZ = 352; boss = turned([(78, -8), (80, 4), (66, 14), (56, 16), (50, 34), (28, 54), (0, 62)], [0, 3, 3, 4, 14, 14, 0], pt(0, BZ) + [0, -6, 0], (0, -1, 0), seg=16, arc=1)
rv_ = group([rivet(pt(x, z) + np.array([0, -6, 0]), (0, -1, 0), 13, 9, seg=5) for x, z in ((-168, 380), (168, 380), (-164, 200), (164, 200), (-108, 506), (108, 506), (-120, 76), (120, 76))])
strap = sweep([(-112, Y + 30, 330), (-96, Y + 64, 330), (0, Y + 68, 330), (96, Y + 64, 330), (112, Y + 30, 330)], [(-10, -10), (10, -10), (10, 10), (-10, 10)], 3, (0, 0, 1), lo=5, arc=0)
# hands over the rim, short thick sleeves, steel on the shoulders
HX = 126; HZ_ = ZB + (ZT - ZB) * (.60 + .40 * math.sqrt(1 - (HX / W0) ** 2)); HD = {sd: pt(g * HX, HZ_)[...] + np.array([0, 18, 16]) for sd, g in (("l", 1), ("r", -1))}; SH = np.array([172, 4, 452.])
def hand_(g):
    a = pt(g * HX, HZ_); t_ = unit(np.array([1, 0, -g * .75])); c = Clay(6).cap(a + [g * 14, 46, 6], a + [0, 24, 22], 34, 36)
    for i in range(4): o = a + t_ * (i - 1.5) * 21; c.line([o + [0, 18, 26], o + [0, -14, 24], o + [0, -26, -8]], [14, 14.5, 12.5], k=4)
    return clay(c, 170, 2.4, 1)
def sleeve_(g): a = pt(g * HX, HZ_) + np.array([g * 16, 52, 2]); return clay(Clay(18).line([SH * [g, 1, 1], (g * 206, -84, 470), a], [64, 58, 42]), 170, 3, 1), turned([(38, -12), (52, -12), (55, 0), (51, 12), (34, 12)], [0, 4, 5, 4, 0], a + unit(np.array([g * 206, -84, 470]) - a) * 10, unit(a - np.array([g * 206, -84, 470.])), seg=10, arc=0)
pads = group([turned([(84, -26), (92, -12), (84, 22), (50, 54), (0, 66)], [0, 6, 20, 20, 0], (g * 184, 6, 460), (g * .70, -.10, .72), seg=13, arc=1, squash=(1, 1.12)) for g in (1, -1)]); prim = group([turned([(80, -34), (96, -30), (100, -18), (92, -8), (82, -8)], [0, 5, 5, 5, 0], (g * 184, 6, 460), (g * .70, -.10, .72), seg=13, arc=0, squash=(1, 1.12)) for g in (1, -1)])
TEAL = wool("plater", .22, ([(6, 34, 54), (14, 82, 118), (36, 142, 178), (118, 218, 240)], (200, 244, 255), (3, 17, 30)))
hc = porter.hoodp("plater")
def hoodp(t): q = copy.copy(t); q.p = (t.p - HO - [0, 0, 10 - HO[2] * 0]) / HS + HO + np.array([0, 0, 0]); return hc(q)
def platep(t):
    s, *q = STEEL(t); x, z = t.p[:, 0], t.p[:, 2]; u = (z - ZB) / (ZT - ZB); e = (half(np.clip(u, 0, 1)) - np.abs(x)); e = np.minimum(e, (z - ZB)); e = np.where(z > ZB + (ZT - ZB) * .6, (1 - np.hypot(x / W0, (u - .6) / .4)) * W0 * .97, e); f = t.n[:, 1] < -.3
    L = (.52 + .58 * sun(t.n)) * (.55 + .45 * t.ao); sh = np.exp(-((x + .55 * (z - 330) + 70) / 30) ** 2) + .6 * np.exp(-((x + .55 * (z - 330) - 6) / 12) ** 2); en = ramp(u, (0, (8, 66, 104)), (.5, (18, 112, 152)), (1, (44, 168, 200))).astype(float) * (.7 + .5 * L)[:, None]; n = noise(t.p, 24, 4, 3); k = smooth(44, 48, e) * f * (1 - .8 * smooth(.66, .73, n)); d_ = np.hypot(x, z - BZ); star = 0 * x
    for i in range(6): a = i * math.pi / 3 + math.pi / 6; along = x * math.cos(a) + (z - BZ) * math.sin(a); off = np.abs(-x * math.sin(a) + (z - BZ) * math.cos(a)); star = np.maximum(star, (along > 0) * smooth(1.5, -1.5, off - np.interp(along, [60, 100, 150], [30, 22, 0])) * (along < 150))
    c = mix(s, en, k); c = mix(c, s * .45, smooth(5, 1, np.abs(e - 46)) * f * .7); c = mix(c, np.array([236., 244, 250]) * L[:, None], star * f * smooth(44, 48, e)); c = c + (sh * f * 40)[:, None] * np.array([1., 1.05, 1.1]); q[2] = .15 * f; return (c, *q)
def domep(t):
    p = (t.p - SC) @ SF; r = np.hypot(p[:, 0], p[:, 1] / 1.06); a = np.arctan2(p[:, 1], p[:, 0]); s, *q = iron(t, [(8, 38, 58), (22, 84, 112), (52, 138, 166), (130, 206, 224)], (216, 244, 250), (4, 16, 26), plate=420, gloss=.9, rust=.16); inner_ = r < 72 * (1 / np.maximum(np.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6), .5)); g1 = np.abs(r * np.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6) - 72); g2 = np.abs(((a + math.pi / 6) / (math.pi / 3) + .5) % 1 - .5) * math.pi / 3 * r; seam = np.minimum(g1, np.where(inner_, 99, g2)); c = mix(s, s * .30, smooth(8, 4, seam)); c = mix(c, np.array([190., 236, 246]) * (.5 + .5 * sun(t.n))[:, None], smooth(8, 10, seam) * smooth(16, 12, seam) * .55); return (c, *q)
def tw(V): k = smooth(290, 170, V[:, 2]); return [("body", 1 - k), ("skirt", k)]
parts = [Part("robe", robe, "robe", tw, .8, sheet=60), Part("inner", inner, "dark", tw, .4), Part("band", band, "gold", tw, .8), Part("belt", belt, "lea", "body", .7), Part("buckle", buckle, "gold", "body", .8), Part("dome", dome, "dome", "body", .8), Part("srim", srim, "gold", "body", .7), Part("spikes", spikes, "steel", "body", .7),
         Part("hood", hood, "hood", "head", 1.2), Part("eyes", eyes, "eye", "head", 1.5, noao=True), Part("brow", brow, "brow", "head", .9, noao=True), Part("thing", plate, "thing", "thing", 1.1), Part("cage", group([rim, boss]), "gold", "thing", 1.0), Part("rvs", rv_, "gold", "thing", .7), Part("grip", strap, "lea", "thing", .5), Part("pads", pads, "steel", "body", .9), Part("prim", prim, "gold", "body", .7)] + leg_parts(104, 36, 1.12)
for sd, g in (("l", 1), ("r", -1)): a, b = sleeve_(g); parts += [Part("sleeve_" + sd, a, "robe", "arm_" + sd, .8), Part("cuff_" + sd, b, "gold", "arm_" + sd, .7), Part("glove_" + sd, hand_(g), "glove", "arm_" + sd, 1.0)]
PAINT = {"robe": TEAL, "inner": lambda t: heavy(t, [(4, 14, 22), (8, 28, 42), (14, 44, 62), (24, 66, 88)]), "band": GOLD, "belt": LEA, "buckle": GOLD, "dome": lift(domep, .10), "srim": GOLD, "spikes": STEEL, "hood": hoodp, "eyes": eyeballs(38, 615, 27, 9.5, (0, -3)), "brow": lambda t: (np.tile([150., 224, 240], (len(t.p), 1)) * (.6 + .4 * sun(t.n))[:, None], None, 0 * t.ao, .5 + 0 * t.ao, 0 * t.ao), "thing": platep, "cage": lift(GOLD, .2), "rvs": GOLD, "grip": LEA, "pads": STEEL, "prim": GOLD,
         **{f"{n}_{s}": v for s in "lr" for n, v in (("sleeve", TEAL), ("cuff", GOLD), ("glove", lambda t: heavy(t, [(60, 30, 16), (122, 70, 38), (178, 112, 64), (228, 162, 104)], (250, 200, 140), (26, 12, 7))), ("hose", LEA), ("boot", lift(STEEL, .06)), ("sole", DARKI))}}
PIV = np.array([0, Y + 60, 330.])
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 230)), ("head", 1, (0, 20, 540)), ("arm_l", 1, tuple(SH)), ("arm_r", 1, tuple(SH * [-1, 1, 1]))]; BONES += leg_bones([b[0] for b in BONES], 104); BONES += [("skirt", 1, (0, 0, 290)), ("thing", 0, tuple(PIV))]
