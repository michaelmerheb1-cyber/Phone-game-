"""The hammer carrier: a broad smith with bare forearms and a leather apron, his small red hood pushed back, the glowing hammer over his shoulder."""
from carriers3 import *
KIND = "smith"; FAR = 570; TEX = 1024
def torso_():
    c = Clay(44).ball((0, 6, 330), (142, 112, 110)).ball((0, 14, 446), (172, 118, 94))
    for g in (1, -1): c.cap((g * 90, 12, 494), (g * 140, 10, 476), 58, 48, k=40)
    c.cap((0, 14, 500), (0, 6, 545), 74, 58, k=30); return c
TC = torso_(); torso = clay(TC, 420, 3, 1)
RT = [(196, -172, 172, -146, 156), (250, -154, 154, -128, 136), (320, -143, 143, -112, 118)]
fold = lambda a, z: (.13 * (np.abs(np.sin(a * 4 + .5 * np.sin(z / 70) + .6)) ** .8 - .6)) * smooth(330, 215, z)
them = lambda a: 8 * np.sin(a * 3 + .5)
tunic = drape(RT, them, 26, 4, 9, folds=fold, hi_n=(330, 80)); inner = bodyform([(206, -150, 150, -124, 134), (330, -110, 110, -88, 96)], seg=10, lo_rows=2, n=2.0, hseg=200)
# apron: over the belly, hanging free below the belt
AC = torso_(); AC.ball((0, 4, 250), (150, 124, 120), k=30)
def aw(v): z = 522 - 356 * v; return z, np.interp(z, [160, 200, 300, 390, 430, 470, 522], [88, 112, 114, 98, 70, 60, 54])
def ap(u, v):
    z, w = aw(v); x = (u * 2 - 1) * w; p = front(AC, x, np.maximum(z, 262), 9.); p[..., 2] = z; p[..., 1] = p[..., 1] - smooth(290, 170, z) * 60; return p
apron = shell(ap, 7, 7, 10, (130, 200))
def edge():
    q = [ap(np.array([u]), np.array([v]))[0] for u, v in [(0, v) for v in np.linspace(.0, 1, 12)] + [(u, 1) for u in np.linspace(.15, .85, 5)] + [(1, v) for v in np.linspace(1, 0, 12)] + [(u, 0) for u in (.8, .5, .2)]]; return sweep(np.array(q) + [0, -5, 0], [(-6, -5), (6, -5), (6, 5), (-6, 5)], 3, (0, -1, 0), closed=True, lo=15, arc=0)
hemA = edge()
def ring_at(z, k, h=15, o=9, lo=16):
    b = np.linspace(0, math.tau, 48, endpoint=False); f = [np.interp(z, [r[0] for r in RT], [r[i] for r in RT]) for i in range(1, 5)]; p = np.stack([(f[1] - f[0]) / 2 * np.cos(b) * k, (f[2] + f[3]) / 2 + (f[3] - f[2]) / 2 * np.sin(b) * k, z + 0 * b], 1); p[:, 1] = np.where(np.abs(p[:, 0]) < 130, np.minimum(p[:, 1], np.where(np.sin(b) < 0, -132 - 8 * np.cos(b * 1) ** 2 * 0, p[:, 1])), p[:, 1]); return sweep(p, [(-4, -h), (o, -h), (o, h), (-4, h)], 3, (0, 0, 1), closed=True, lo=lo, arc=0)
belt = ring_at(306, 1.05, 17, 11); buckle = sweep([np.array([x, -147, 306 + z]) for x, z in ((-30, -26), (30, -26), (30, 26), (-30, 26))], [(-7, -7), (7, -7), (7, 7), (-7, 7)], 2.5, (0, 1, 0), closed=True, smooth_=False, arc=0)
strapn = group([sweep([ap(np.array([.5 + g * .42]), np.array([.02]))[0] + [0, -5, 0], (g * 92, -62, 548), (g * 98, 10, 566), (g * 84, 84, 530)], [(-13, -5), (13, -5), (13, 6), (-13, 6)], 3, (0, -.3, 1), lo=5, arc=0) for g in (1, -1)])
# a square stubborn head, and the hood off it
def head_():
    c = Clay(16).ball((0, 0, 622), (76, 74, 66)).box((0, -14, 588), (56, 46, 34), 22, k=18); c.box((0, -62, 566), (40, 20, 18), 12, k=14); c.cap((0, 6, 560), (0, 8, 520), 52, 60)
    for g in (1, -1): c.ball((g * 44, -58, 602), (22, 16, 16), k=12).ball((g * 80, 4, 612), (14, 20, 24), k=6); c.ball((g * 31, -84, 625), (19, 16, 14), k=4, cut=True)
    c.cap((0, -76, 628), (0, -98, 606), 14, 21, k=8); return clay(c, 380, 2.2, 1)
head = head_()
brow = group([limb([(g * 6, -92, 640), (g * 30, -92, 650), (g * 62, -66, 662)], [11, 14, 9], lo=3, seg=5) for g in (1, -1)])
eyes = group([turned([(17, -8), (15, 2), (9, 7), (0, 9)], [0, 5, 3, 0], (s * 31, -72, 626), (s * .12, -1, 0), seg=8, arc=0) for s in (1, -1)])
def beard_():      # a square block of a beard, cut straight
    c = Clay(12).box((0, -52, 548), (56, 34, 34), 16, k=0).cap((-70, -20, 600), (-56, -40, 560), 15, 24).cap((70, -20, 600), (56, -40, 560), 15, 24); c.line([(-46, -80, 584), (0, -96, 592), (46, -80, 584)], [13, 17, 13], k=8); c.ball((0, -104, 570), (24, 14, 7), k=4, cut=True)
    for x in (-32, 0, 32): c.cap((x, -90, 520), (x * 1.1, -84, 500), 15, 9, k=8)
    return clay(c, 240, 2.4, 1)
beard = beard_()
def hood_():
    c = Clay(22).ball((0, 26, 628), (96, 88, 84)).line([(0, 60, 676), (0, 118, 686), (0, 160, 640)], [48, 34, 14], k=24); c.ball((0, -66, 612), (84, 92, 88), k=8, cut=True); c.ball((0, 0, 560), (72, 74, 66), k=6, cut=True); L = [(84 * math.cos(q), -2 - 18 * math.sin(q), 612 + 86 * math.sin(q)) for q in np.linspace(-.5, math.pi + .5, 26)]; c.line(L, [13] * 26, k=8)
    return clay(c, 330, 2.8, 1)
hood = hood_()
cowl = sweep([(132 * math.cos(q), 14 + 100 * math.sin(q), 532 + 14 * math.sin(q)) for q in np.linspace(0, math.tau, 40, endpoint=False)], [(-26, -16), (8, -22), (24, 0), (6, 20), (-22, 14)], 9, (0, 0, 1), closed=True, lo=16, arc=0)
# arms: rolled sleeve, then a forearm thicker than the arm above it
SHL, ELL, WRL = np.array([184, 10, 470.]), np.array([260, 14, 372.]), np.array([274, -58, 268.]); SHR, ELR, WRR = np.array([-184, 10, 470.]), np.array([-280, -30, 378.]), np.array([-250, -146, 412.])
def arm_(S, E, W, side, tris=330):
    d = unit(W - E); sl = clay(Clay(16).cap(S - [np.sign(S[0]) * 22, 0, -8], S + (E - S) * .2, 66, 70).cap(S, S + (E - S) * .72, 68, 57), 150, 3, 1); u = unit(E - S); roll = turned([(44, -20), (62, -18), (68, 0), (62, 17), (44, 18)], [0, 6, 14, 6, 0], S + (E - S) * .78, u, seg=11, arc=0)
    c = Clay(16).cap(S + (E - S) * .6, E, 44, 46).cap(E + d * 10, E + (W - E) * .52, 54, 58, k=18).cap(E + (W - E) * .52, W - d * 6, 58, 40, k=12); fo = clay(c, 170, 2.6, 1); br = turned([(36, -16), (50, -16), (54, -9), (54, 9), (50, 16), (34, 16)], [0, 3, 3, 3, 3, 0], W - d * 4, d, seg=11, arc=0); return sl, roll, fo, br, fist(W + d * 40, d, side, 40, tris=tris - 100)
GR = WRR + unit(WRR - ELR) * 44; A0 = np.array([-196, -214, 330.]); d = unit(np.array([-10, 232, 400.])); GR0 = GR
SL, RL, FL_, BL, HL = arm_(SHL, ELL, WRL, (0, 1, .2), 290); SR, RR, FR_, BR_, HR = arm_(SHR, ELR, WRR, d, 290)
# the hammer: shaft through the right fist, the head behind his ear
B = GR + d * 330; A = GR - d * 120; X = unit(np.cross([0, 1, 0], d)); X = X if X[0] > 0 else -X; Yv = np.cross(d, X); HC = B + d * 46; X0, X1 = -178, 150
shaft = limb([A - d * 30, A, GR + d * 90, B - d * 40, B], [21, 20, 21, 25, 26], lo=4, seg=7); pom = turned([(0, -20), (20, -14), (25, 0), (18, 12), (0, 14)], [0, 6, 6, 4, 0], A - d * 34, d, seg=8, arc=0)
def sz(k): e = np.abs(np.asarray(k, float) - .5) * 2; return 1.0 + .16 * smooth(.40, .50, e) - .13 * smooth(.90, 1.0, e)
hh = sweep([HC + X * x for x in (-190, -176, -94, -78, 34, 50, 116, 130)], [(-98, -90), (98, -90), (98, 90), (-98, 90)], 12, Yv * -1, size=sz, lo=9, arc=1); hb = group([sweep([HC - X * 26 + a_ for a_ in (d * 98 + Yv * 90, d * 98 - Yv * 90, -d * 98 - Yv * 90, -d * 98 + Yv * 90)], [(-26, -6), (26, -6), (26, 9), (-26, 9)], 3, X, closed=True, smooth_=False, arc=0), turned([(24, -26), (32, -10), (26, 8), (0, 10)], [0, 4, 3, 0], B - d * 30, d, seg=9, arc=0)])
def hp(t):
    c, *q = DARKI(t); p = (t.p - HC) @ X; q0 = 190 + p; n = noise(t.p, 30, 5, 2); c = np.clip(c * 1.5 + [16, 20, 32], 0, 255); c = mix(c, np.array([206., 212, 226]) * (.5 + .6 * sun(t.n))[:, None], smooth(.35, .8, np.clip(rel(t.broad, 94), 0, 1)) * .8); k = smooth(92, 12, q0 + 34 * (n - .5)); c = mix(c, np.array([150., 20, 6]), smooth(122, 56, q0) * .75); c = mix(c, ramp(k, (0, (190, 30, 6)), (.4, (255, 96, 12)), (.75, (255, 176, 40)), (1, (255, 240, 150))).astype(float), smooth(.05, .4, k)); q[2] = np.clip(k * 1.15, 0, 1) * .78; return (c, *q)
HOT = HC - X * 186; lt = lambda f: spill(f, HOT, 230, (255, 110, 30), .45)
RED = wool("smith", .34, ([(84, 5, 8), (178, 16, 16), (238, 34, 26), (255, 112, 74)], (255, 170, 120), (30, 3, 6)))
SOOT = lambda t: heavy(t, [(14, 9, 11), (34, 24, 26), (62, 46, 46), (110, 86, 80)], (190, 150, 130), (6, 4, 5), fuzz=.35)
def facep(t):
    c, *r = skin_(t); p = t.p; c = mix(c, np.array([226., 96, 66]), smooth(26, 8, np.linalg.norm(p - [0, -112, 604], axis=1)) * .45); s = noise(p, 26, 9, 2); c = mix(c, np.array([70., 34, 26]), smooth(.60, .74, s) * .35); d_ = np.hypot(np.abs(p[:, 0]) - 31, p[:, 2] - 627); c = mix(c, np.array([84., 34, 24]), smooth(27, 17, d_) * (p[:, 1] < -40) * .75); return (c, *r)
APR = lambda t: heavy(t, [(34, 18, 12), (76, 44, 28), (120, 74, 46), (176, 120, 78)], (246, 194, 132), (20, 9, 5), fuzz=.12)
def apronp(t):
    c, *q = APR(t); n = noise(t.p, 34, 4, 3); c = mix(c, c * .5, smooth(.62, .74, n) * .6); q[2] = .12 * smooth(.2, .6, t.ao); return (c, *q)
def tw(V): k = smooth(306, 214, V[:, 2]); return [("body", 1 - k), ("skirt", k)]
def aw_(V): k = smooth(300, 200, V[:, 2]) * .9; return [("body", 1 - k), ("skirt", k)]
arms = lambda S, E, W, a, b: bend_weights(unit(unit(E - S) + unit(W - E)), E, 24, a, b)
parts = [Part("torso", torso, "red", "body", 1.0, sheet=60), Part("tunic", tunic, "red", tw, .9, sheet=60), Part("inner", inner, "dark", tw, .4), Part("apron", apron, "apron", aw_, 1.1), Part("hemA", hemA, "lea", aw_, .7), Part("strapn", strapn, "lea", "body", .7), Part("belt", belt, "lea", "body", .8), Part("buckle", buckle, "gold", "body", .8), Part("cowl", cowl, "red", "body", .9),
         Part("head", head, "skin", "head", 1.5), Part("beard", beard, "hair", "head", 1.2), Part("brow", brow, "hair", "head", 1.1), Part("eyes", eyes, "eye", "head", 1.3, noao=True), Part("hood", hood, "red", "head", 1.0),
         Part("sleeve_l", SL, "red", "arm_l", .8), Part("roll_l", RL, "red", "arm_l", .8), Part("fore_l", FL_, "skin", arms(SHL, ELL, WRL, "arm_l", "fore_l"), 1.0), Part("brace_l", BL, "lea", "fore_l", .8), Part("hand_l", HL, "skin", "hand_l", .9),
         Part("sleeve_r", SR, "red", "arm_r", .8), Part("roll_r", RR, "red", "arm_r", .8), Part("fore_r", FR_, "skin", arms(SHR, ELR, WRR, "arm_r", "fore_r"), 1.0), Part("brace_r", BR_, "lea", "fore_r", .8), Part("hand_r", HR, "skin", "hand_r", .9),
         Part("thing", hh, "thing", "thing", 1.1), Part("cage", hb, "cage", "thing", .9), Part("grip", shaft, "grip", "thing", .8), Part("pom", pom, "cage", "thing", .7)] + leg_parts(86, 33, 1.06)
TROU = lambda t: heavy(t, [(40, 34, 40), (78, 68, 76), (120, 106, 112), (170, 156, 156)], (214, 200, 190), (18, 14, 18))
PAINT = {"torso": lt(RED), "tunic": striped(RED, lambda p: p[:, 2] - (196 - them(np.arctan2(p[:, 1] - 5, p[:, 0]))), (92, 78, 80), 4, 18), "inner": lambda t: heavy(t, [(16, 6, 7), (34, 14, 14), (52, 24, 22), (76, 40, 34)]), "apron": lt(apronp), "hemA": LEA, "strapn": LEA, "belt": LEA, "buckle": GOLD, "cowl": lt(RED), "head": lt(facep), "beard": SOOT, "brow": SOOT, "eyes": eyeballs(31, 625, 17, 7.5, (0, -1), lid=lambda x, z: z - 7 - .30 * x), "hood": lt(RED),
         **{f"{n}_{s}": v for s in "lr" for n, v in (("sleeve", lt(RED)), ("roll", lt(RED)), ("fore", lt(skin_)), ("brace", LEA), ("hand", skin_), ("hose", TROU), ("boot", LEA), ("sole", DARKI))}, "thing": hp, "cage": spill(BRZ, HOT, 150, (255, 120, 30), .5), "grip": lift(lambda t: heavy(t, [(84, 44, 16), (156, 92, 40), (214, 144, 74), (250, 204, 130)], (255, 226, 160), (36, 16, 6), fuzz=.3), .22), "pom": BRZ}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 290)), ("head", 1, (0, 8, 552)), ("arm_l", 1, tuple(SHL)), ("arm_r", 1, tuple(SHR))]; BONES += leg_bones([b[0] for b in BONES], 86)
BONES += [("skirt", 1, (0, 0, 306)), ("thing", 0, tuple(GR)), ("fore_l", 3, tuple(ELL)), ("fore_r", 4, tuple(ELR)), ("hand_l", 13, tuple(WRL)), ("hand_r", 14, tuple(WRR))]
HAMMER = dict(grip=GR, d=d, head=HC)
