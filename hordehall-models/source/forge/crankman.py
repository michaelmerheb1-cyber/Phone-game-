"""The gear carrier: a grinning barrel of a man with goggles, one great brass arm, and the gear on his back like a shell."""
from carriers3 import *
KIND = "crankman"; FAR = 420; TEX = 1024
# the barrel he is made of: staves of orange enamel between brass hoops
BR = [(186, -128, 128, -108, 118), (232, -156, 156, -134, 142), (330, -178, 178, -154, 158), (430, -168, 168, -144, 150), (500, -136, 136, -114, 122), (528, -104, 104, -86, 94)]
def staves_():
    f = bodyform(BR, seg=18, n=2.05, hseg=720); m = f[0]; a = np.arctan2(m.V[:, 1] - 4, m.V[:, 0]); g = np.exp(-((((a / math.tau * 13 + .5) % 1) - .5) / .022) ** 2); n = m.normals(); side = np.abs(n[:, 2]) < .8; m.V = m.V - n * (g * side * 5)[:, None]; return f
BF = bodyform(BR, seg=18, n=2.05); barrel = staves_()
hoops = group([hoop(BF, z - 15, z + 15, 9, 18, r=5) for z in (246, 330, 424)])
def rv(z, a, o=9): p, n = on(BF, z, a, o); return rivet(p, n, 9, 7, seg=5)
rivs = group([rv(z, F + k * .72) for z in (246, 330, 424) for k in (-1.5, -.5, .5, 1.5)])
def at_front(z, o): p, n = on(BF, z, F, o); return p, n
gp, gn = at_front(462, 2); gauge = turned([(40, -8), (42, 8), (36, 15), (29, 13), (28, 5), (0, 5)], [0, 4, 4, 3, 2, 0], gp, gn, (0, 0, 1), seg=13, arc=0)
# head: skullcap, goggles, a grin from ear to ear
def head_():
    c = Clay(18).ball((0, -4, 596), (80, 78, 64)).ball((0, -24, 566), (72, 64, 42)); c.cap((0, 4, 540), (0, 6, 508), 58, 74)
    for g in (1, -1): c.ball((g * 52, -52, 576), (26, 24, 20), k=12).ball((g * 82, 0, 590), (13, 20, 24), k=6)
    c.ball((0, -92, 588), (19, 24, 18), k=8); c.ball((0, -84, 549), (62, 42, 25), k=5, cut=True); return clay(c, 340, 2.2, 1)
head = head_()
def grin():      # a row of big teeth
    def fn(u, v): a = (u - .5) * 1.75; return np.stack([66 * np.sin(a), -14 - 64 * np.cos(a), 531 + 31 * v + 15 * (np.sin(a) / .77) ** 2], -1)
    return shell(fn, 6, 2, 6, (160, 30))
teeth_ = grin()
cap_c = Clay(20).ball((0, 10, 614), (90, 90, 72)).line([(0, 60, 656), (0, 104, 650), (0, 132, 612)], [34, 24, 12], k=20); cap_c.box((0, -20, 540), (140, 140, 70), 0, k=5, cut=True); cap_c.box((0, -110, 600), (140, 52, 44), 8, k=5, cut=True); cap = clay(cap_c, 220, 2.8, 1)
gstrap = sweep([(88 * math.cos(q), 6 + 92 * math.sin(q), 624) for q in np.linspace(0, math.tau, 40, endpoint=False)], [(-4, -12), (7, -12), (7, 12), (-4, 12)], 3, (0, 0, 1), closed=True, lo=12, arc=0)
gog = group([turned([(24, -16), (39, -14), (42, 4), (38, 16), (31, 18), (28, 9), (0, 9)], [0, 4, 6, 3, 2, 2, 0], (s * 40, -84, 620), (s * .22, -1, .10), seg=11, arc=0) for s in (1, -1)] + [limb([(-16, -96, 622), (16, -96, 622)], [8, 8], lo=2, seg=5)])
lens = group([turned([(29, 9), (18, 15), (0, 18)], [0, 6, 0], (s * 40, -84, 620), (s * .22, -1, .10), seg=10, arc=0) for s in (1, -1)])
# the small arm (his right) and the great one (his left)
SR, ER, WR = np.array([-158, 2, 468.]), np.array([-232, 6, 384.]), np.array([-240, -62, 296.]); SL, EL, WL = np.array([176, 4, 474.]), np.array([286, 6, 382.]), np.array([298, -66, 262.])
dr = unit(WR - ER); sl_r = clay(Clay(14).cap(SR + [16, 0, 6], SR, 52, 56).cap(SR, ER, 54, 44).cap(ER, WR - dr * 26, 44, 40), 200, 3, 1); cf_r = turned([(36, -12), (50, -12), (54, 0), (50, 13), (34, 13)], [0, 4, 5, 4, 0], WR - dr * 14, dr, seg=9, arc=0); hd_r = fist(WR + dr * 26, dr, (0, 1, .2), 32, tris=150)
u1, u2 = unit(EL - SL), unit(WL - EL)
def plates(ps): return group(ps)
bigU = group([turned([(0, 58), (44, 50), (74, 22), (82, -8), (76, -30), (62, -36), (0, -36)], [0, 14, 18, 12, 6, 4, 0], SL + [6, 0, 4], (.62, 0, .78), seg=14, arc=1), turned([(40, -62), (52, -58), (52, 40), (40, 46)], [0, 5, 5, 0], (SL + EL) / 2 + u1 * 8, u1, seg=10, arc=0)])
bigE = group([turned([(0, -56), (40, -46), (58, -20), (58, 20), (40, 46), (0, 56)], [0, 14, 12, 12, 14, 0], EL, (0, 1, 0), seg=11, arc=0)])
bigF = turned([(44, -84), (64, -78), (82, -30), (106, 18), (110, 44), (100, 58), (52, 58)], [0, 5, 14, 16, 8, 5, 0], (EL + WL) / 2 + u2 * 22, u2, seg=14, arc=1)
bandF = group([turned([(k, -9), (k + 11, -7), (k + 11, 7), (k, 9)], [0, 3, 3, 0], (EL + WL) / 2 + u2 * z, u2, seg=14, arc=0) for k, z in ((84, -4), (106, 60))])
def bigfist():
    P0 = WL + u2 * 70; b = unit(np.array([.15, 1, .1]) - u2 * (np.array([.15, 1, .1]) @ u2)); q = np.cross(b, u2); c = Clay(8).ball(P0, (72, 72, 66)).cap(WL - u2 * 40, P0, 50, 56, k=14)
    for i in (-1, 0, 1): o = P0 + b * i * 48; c.line([o + u2 * 34 + q * 56, o + u2 * 72 + q * 6, o + u2 * 48 - q * 52], [29, 31, 26], k=5)
    c.line([P0 - q * 66 + b * 34, P0 + u2 * 34 - q * 78 - b * 6], [26, 22], k=6); return clay(c, 300, 2.6, 1)
HB = bigfist()
harn = group([sweep([on(BF, z, F + s * a, 7)[0] for z, a in ((420, .62), (470, .52), (512, .60))] + [(s * 84, 0, 540), (s * 78, 84, 516)], [(-15, -5), (15, -5), (15, 6), (-15, 6)], 3, lambda P: unit(P - [0, 0, 440]), lo=6, arc=0) for s in (1, -1)])
# the gear, half as wide again as he is
G1 = np.array([0, 190, 690.]); R1, N = 190, 7      # as many spokes as teeth, so a seventh of a turn looks like the start again
AX = lambda q, k: G1 + np.array([math.sin(q), 0, math.cos(q)]) * k
rim = turned([(128, -46), (R1 - 4, -46), (R1 + 6, -34), (R1 + 6, 34), (R1 - 4, 46), (128, 46), (120, 34), (120, -34)], [3] * 8, G1, (0, 1, 0), (0, 0, 1), seg=21, ring=True, arc=0)
teeth = group([sweep([AX(q, k) for k in (R1 - 8, R1 + 72)], [(-54, -40), (54, -40), (54, 40), (-54, 40)], 7, (0, 1, 0), size=lambda k: (1.10 - .34 * k, 1), lo=2, arc=0, smooth_=False) for q in np.arange(N) * math.tau / N])
spokes = group([sweep([AX(q, k) for k in (30, 130)], [(-20, -20), (20, -20), (20, 20), (-20, 20)], 4, (0, 1, 0), lo=2, arc=0, smooth_=False) for q in (np.arange(N) + .5) * math.tau / N]); hub = turned([(66, -30), (72, -20), (72, 30), (64, 42), (30, 48), (30, 62), (0, 64)], [0, 5, 5, 5, 4, 5, 0], G1, (0, 1, 0), (0, 0, 1), seg=14, arc=0); gp_ = {"thing": group([rim, teeth, spokes]), "wrap": hub}
mount = group([block((150, 40, 170), 10, (0, 138, 420)), limb([(0, 116, 520), (0, 150, 604)], [34, 28], lo=2, seg=8)])
ORG = wool("crankman", .22, ([(92, 30, 2), (190, 76, 4), (250, 128, 14), (255, 190, 74)], (255, 226, 140), (46, 15, 2)))
EN = lambda t: iron(t, [(88, 26, 2), (186, 70, 4), (246, 124, 16), (255, 186, 74)], (255, 224, 140), (40, 12, 2), plate=420, gloss=.8, rust=.16)
def barrelp(t):
    c, *q = EN(t); a = np.arctan2(t.p[:, 1] - 4, t.p[:, 0]); g = np.abs(((a / math.tau * 13 + .5) % 1) - .5); i = np.floor(a / math.tau * 13 + .5); c = c * (.90 + .16 * ((np.sin(i * 41.7) * 43.7) % 1))[:, None]; c = mix(c, np.array([58., 18, 4]), smooth(.035, .012, g) * .8); n = noise(t.p, 22, 8, 3); c = mix(c, np.array([98., 52, 30]), smooth(.66, .74, n) * .55); q[2] = .18 * smooth(.2, .6, t.ao); return (c, *q)
def facep(t):
    c, *r = skin_(t); p = t.p; c = mix(c, np.array([232., 104, 74]), smooth(28, 8, np.linalg.norm(p - [0, -110, 588], axis=1)) * .5); c = mix(c, np.array([232., 120, 84]), smooth(28, 6, np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - [54, -70, 576], axis=1)) * .4)
    m = smooth(1.10, .95, np.hypot(p[:, 0] / 65, (p[:, 2] - 549) / 27)) * (p[:, 1] < -30); c = mix(c, np.array([60., 14, 12]), m); r[2] = r[2] * (1 - m); return (c, *r)
def teethp(t):
    p = t.p; a = np.arctan2(p[:, 0], -(p[:, 1] + 14)); g = np.abs(((a / .29 + .5) % 1) - .5); L = (.62 + .42 * sun(t.n)) * (.6 + .4 * t.ao); c = np.array([255., 244, 210]) * L[:, None]; c = mix(c, np.array([84., 40, 24]), smooth(.09, .03, g) * .9); return c, None, .4 + 0 * a, .34 + 0 * a, 0 * a
def lensp(t):
    s = np.sign(t.p[:, 0]); x = t.p[:, 0] - s * 44; z = t.p[:, 2] - 622; d_ = np.hypot(x, z) / 29; c = ramp(d_ - .010 * z, (0, (255, 250, 176)), (.5, (255, 206, 66)), (.85, (255, 130, 18)), (1.1, (196, 60, 6))).astype(float); c = mix(c, np.array([255., 255, 246]), smooth(1.1, .8, np.hypot((x + 10) / 9, (z - 11) / 6))); return c, None, 0 * x + .5, .80 + 0 * x, 0 * x
def gaugep(t):
    c, *q = GOLD(t); p = t.p - gp; d_ = np.hypot(p[:, 0], p[:, 2]); f = smooth(30, 27, d_) * (t.n[:, 1] < -.6); a = np.arctan2(p[:, 2], p[:, 0]); w = np.array([250., 240, 210]) * (.7 + .3 * t.ao)[:, None]; w = mix(w, np.array([200., 30, 14]), smooth(.12, .05, np.abs(a - .8)) * (d_ < 23)); w = mix(w, np.array([50., 26, 16]), ((d_ > 20) & (np.abs((a / .52) % 1 - .5) > .38)) * 1.); w = mix(w, np.array([30., 16, 12]), smooth(6, 4, d_)); q[2] = f * .4; return (mix(c, w, f), *q)
def under(fn): return lambda t: fn(t)
def shaft(sd): return None
elb = bend_weights(unit(unit(ER - SR) + unit(WR - ER)), ER, 22, "arm_r", "fore_r")
parts = [Part("barrel", barrel, "barrel", "body", 1.0, sheet=60), Part("hoops", hoops, "brass", "body", .8), Part("rivs", rivs, "brass", "body", .7), Part("gauge", gauge, "gauge", "body", 1.2), Part("harn", harn, "lea", "body", .7), Part("mount", mount, "iron", "body", .5),
         Part("head", head, "skin", "head", 1.5), Part("teeth", teeth_, "teeth", "head", 1.6), Part("cap", cap, "cloth", "head", .9), Part("gstrap", gstrap, "lea", "head", .7), Part("gog", gog, "brass", "head", 1.1), Part("lens", lens, "lens", "head", 1.3, noao=True),
         Part("sleeve_r", sl_r, "cloth", elb, .9), Part("cuff_r", cf_r, "brass", "fore_r", .8), Part("hand_r", hd_r, "glove", "hand_r", .8), Part("bigu", bigU, "brass", "arm_l", .9), Part("bige", bigE, "iron", "fore_l", .8), Part("bigf", bigF, "enam", "fore_l", 1.0), Part("bandf", bandF, "brass", "fore_l", .8), Part("bigh", HB, "brass", "hand_l", 1.0),
         Part("thing", gp_["thing"], "gear", "spin", 1.0), Part("wrap", gp_["wrap"], "iron", "spin", .8)] + leg_parts(80, 34, 1.04)
GR_ = lift(lambda t: iron(t, [(4, 44, 66), (8, 96, 124), (26, 160, 178), (150, 240, 240)], (210, 255, 250), (2, 16, 28), plate=420, gloss=1.1, rust=.0), .26)
def gearp(t):
    """Teal steel, every edge rubbed bright: hall 5 is orange from wall to wall."""
    c, *q = GR_(t); p = t.p - G1; r = np.hypot(p[:, 0], p[:, 2]); y = np.abs(p[:, 1]); a = np.arctan2(p[:, 0], p[:, 2]); f = np.abs(t.n[:, 1]) > .6; L = (.45 + .65 * sun(t.n)) * (.5 + .5 * t.ao); k = np.maximum(smooth(R1 + 50, R1 + 56, r), smooth(15, 9, np.abs(r - 134)) * f); d_ = np.abs((a * N / math.tau + .5) % 1 - .5) * math.tau / N * r; k = np.maximum(k, (r > R1 - 2) * smooth(36, 42, d_ + (r - R1) * .20) * f)
    q[2] = np.asarray(q[2]) + .30 * k; return (mix(c, np.array([190., 255, 246]) * L[:, None], k * .92), *q)
PAINT = {"barrel": barrelp, "hoops": BRASS, "rivs": BRASS, "gauge": gaugep, "harn": LEA, "mount": DARKI, "head": facep, "teeth": teethp, "cap": ORG, "gstrap": LEA, "gog": BRASS, "lens": lensp, "sleeve_r": ORG, "cuff_r": BRASS, "hand_r": LEA, "bigu": lift(BRASS, .16), "bige": DARKI, "bigf": lift(EN, .16), "bandf": BRASS, "bigh": lift(BRASS, .2), "thing": gearp, "wrap": DARKI,
         **{f"{n}_{s}": v for s in "lr" for n, v in (("hose", lambda t: heavy(t, [(44, 26, 20), (92, 58, 42), (138, 92, 66), (188, 138, 100)], (226, 178, 130), (20, 10, 8))), ("boot", LEA), ("sole", BRZ))}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 280)), ("head", 1, (0, 6, 524)), ("arm_l", 1, tuple(SL)), ("arm_r", 1, tuple(SR))]; BONES += leg_bones([b[0] for b in BONES], 80)
BONES += [("thing", 0, tuple(G1)), ("spin", 11, tuple(G1)), ("fore_l", 3, tuple(EL)), ("fore_r", 4, tuple(ER)), ("hand_l", 13, tuple(WL)), ("hand_r", 14, tuple(WR))]
