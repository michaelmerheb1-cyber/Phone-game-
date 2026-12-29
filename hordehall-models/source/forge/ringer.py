"""The bell carrier: a tall, thin, worn-out old ringer bent under a yoke, a big bell on two ropes before him. A body of its own."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
import porter as po
from porter import GOLD, LEA, BRZ, DARKI, HOSE
SCALE = 1.9 / 700; FAR = 800; TEX = 1024; KIND = "ringer"; F = -math.pi / 2
# ---- a long narrow habit, leaning forward from the hips
LEANY = lambda z: -70 * smooth(420, 760, z)
FOLD = lambda a, z: (.20 * (np.abs(np.sin(a * 4 + .4 * np.sin(z / 110) + .3)) ** .8 - .62)) * smooth(560, 220, z)
HEM = lambda a: 20 * np.sin(a * 3 + .8) + 9 * np.sin(a * 8) - 12 * np.cos(np.asarray(a) - F)
_r = lambda z, x, y0, y1: (z, -x, x, y0 + float(LEANY(z)), y1 + float(LEANY(z)))
RO = [_r(196, 146, -118, 138), _r(290, 124, -100, 112), _r(400, 102, -88, 90), _r(520, 98, -78, 84), _r(630, 112, -80, 92), _r(710, 100, -72, 84), _r(760, 62, -50, 64)]
def robe_at(a, z):
    from scipy.interpolate import PchipInterpolator
    q = np.array(sorted(RO), float); x0, x1, y0, y1 = (PchipInterpolator(q[:, 0], q[:, i])(z) for i in range(1, 5)); k = 1 + FOLD(a, z); return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(a) * k, (y0 + y1) / 2 + (y1 - y0) / 2 * np.sin(a) * k, z + 0 * a], -1)
robe = drape(RO, HEM, 24, 8, 9, folds=FOLD, hi_n=(330, 160)); inner = bodyform([(224, -118, 118, -96, 112), (330, -94, 94, -76, 84)], seg=9, lo_rows=2, n=2.0, hseg=260)
b_ = np.linspace(0, math.tau, 40, endpoint=False); w_ = robe_at(b_, 420.); w_[:, :2] *= 1.06; belt = sweep(w_, [(-4, -12), (10, -12), (10, 12), (-4, 12)], 4, (0, 0, 1), closed=True, lo=14, arc=0)
# ---- shoulder cape with a torn edge, and the head pushed forward under the yoke
CAP = [(604, -152, 152, -168, 96), (662, -150, 150, -168, 92), (718, -118, 118, -150, 66), (756, -78, 78, -128, 24)]; chem = lambda a: 20 * np.abs(np.sin(np.asarray(a) * 3.5)) ** .8 + 8 * np.sin(np.asarray(a) * 11)
cape = drape(CAP, chem, 18, 4, 10, folds=lambda a, z: .05 * np.sin(a * 7 + .6) * smooth(740, 620, z), hi_n=(300, 90))
HC = np.array([0, -150, 826.])
def hood():
    c = Clay(22).ball(HC + [0, 26, 14], (104, 112, 122)).ball((0, -100, 752), (96, 90, 50)).line([(0, -96, 912), (0, -30, 950), (0, 52, 930), (0, 112, 858), (0, 124, 780)], [70, 56, 40, 27, 15], k=30)
    LIP = [(80 * math.cos(q), -218 - 16 * math.sin(q) + 18 * math.cos(q) ** 2, 820 + (106 if math.sin(q) > 0 else 98) * math.sin(q)) for q in np.linspace(0, math.tau, 41)]; c.line(LIP, [16] * 41, k=9); c.ball((0, -282, 816), (77, 128, 100), k=7, cut=True); return clay(c, 500, 2.8, 2)
def face():      # long and hollow, heavy lids, a long nose, the mouth pulled down
    c = Clay(14).ball((0, -178, 836), (72, 60, 74)).ball((0, -186, 768), (44, 46, 56)); c.line([(0, -238, 850), (0, -262, 806), (0, -254, 786)], [12, 19, 17], k=12); [c.ball((s * 40, -214, 800), (22, 20, 18), k=14) for s in (1, -1)]; [c.line([(s * 14, -240, 868), (s * 38, -236, 864), (s * 66, -206, 838)], [9, 13, 8], k=8) for s in (1, -1)]
    c.line([(-26, -226, 742), (0, -236, 756), (26, -226, 742)], [5, 6, 5], k=4, cut=True); [c.ball((s * 36, -238, 836), (24, 18, 18), k=8, cut=True) for s in (1, -1)]; return clay(c, 380, 2.0, 1)
eyes = group([turned([(19, -6), (18, 4), (0, 10)], [0, 4, 0], (s * 36, -222, 834), (s * .22, -1, .05), seg=9, arc=0, squash=(1.12, .88)) for s in (1, -1)])
beard = group([limb([(s * 14, -238, 772), (s * 44, -232, 744), (s * 56, -222, 690), (s * 48, -214, 646)], [9, 15, 12, 4], lo=5, seg=6) for s in (1, -1)])
# ---- yoke: a bowed beam over the shoulders, its ends reaching forward
YC = np.array([0, -40, 752.]); YE = np.array([272, -224, 742.])
def yk(u): u = np.asarray(u, float); return np.stack([272 * u, -4 - 262 * np.abs(u) ** 1.7, 752 + 34 * np.cos(u * math.pi / 2) - 14 * np.abs(u) ** 3], -1)
beam = sweep(yk(np.linspace(-1.08, 1.08, 25)), [(-20, -21), (20, -21), (20, 21), (-20, 21)], 8, (0, 0, 1), lo=11, arc=0, size=lambda k: (1.18 - .42 * abs(2 * k - 1) ** 2, 1.18 - .42 * abs(2 * k - 1) ** 2))
irons = group([turned([(18, -13), (25, -9), (25, 9), (18, 13)], [0, 3, 3, 0], yk(s * u), yk(s * u + .02) - yk(s * u - .02), seg=8, arc=0) for s in (1, -1) for u in (.42, .92)])
# ---- the bell on two ropes
RINGP = np.array([0, -372, 584.]); BT = RINGP + [0, 0, -26]; BK = 1.40; BL = 281 * BK      # the bell: big, and hanging well in front of him
ropes_ = group([sweep([yk(s * .92) + (RINGP - yk(s * .92)) * k + np.array([0, 0, -16 * math.sin(k * math.pi)]) for k in np.linspace(0, 1, 7)], [(-9, -9), (9, -9), (9, 9), (-9, 9)], 6, (0, 1, .2), lo=6, arc=0) for s in (1, -1)])
bell = turned([(BK * a_, BK * h_) for a_, h_ in ((0, 0), (30, -2), (62, -20), (86, -64), (96, -134), (110, -190), (140, -234), (170, -258), (175, -272), (165, -281), (145, -274), (112, -226), (70, -100), (0, -78))], [0, 8, 18, 22, 22, 18, 16, 5, 5, 5, 8, 20, 20, 0], BT, seg=17, arc=0)
ribs = group([turned([(BK * k, -9), (BK * k + 11, -8), (BK * k + 11, 8), (BK * k, 9)], [0, 2, 2, 0], BT + [0, 0, BK * z], seg=17, arc=0) for k, z in ((89, -86), (112, -206))]); hang = torus(27, 11, RINGP + [0, 0, -4], (0, 1, 0), 9)
clap = group([limb([BT + [0, 0, -80 * BK], BT + [0, 0, -270 * BK]], [11, 14], lo=2, seg=5), turned([(0, -48), (36, -38), (50, 0), (36, 36), (0, 46)], [0, 12, 14, 12, 0], BT + [0, 0, -282 * BK], seg=9, arc=0)])
# ---- thin arms up to the yoke, bare bandaged wrists, long hands
SH = np.array([104, -58, 690.]); HND = yk(.70) + [0, -6, -2]; ELB = np.array([214, -76, 570.])
def arm():
    d = unit(HND - ELB); c = Clay(12).line([SH + [-14, 0, 4], ELB + [0, 0, 6], ELB + d * 50], [42, 46, 44]).cap(ELB + [2, 6, -12], ELB + d * 40 + np.array([6, 10, -36.]), 40, 26, k=14); return clay(c, 210, 2.8, 1)
def fore_():
    d = unit(HND - ELB); b = unit(yk(.72) - yk(.68)); n = unit(np.cross(b, d)); c = Clay(7).line([ELB + d * 30, HND - d * 40, HND - d * 16], [27, 22, 27])
    for i in range(4): o = b * (i - 1.5) * 15 + HND; c.line([o - d * 10 - n * 30, o + d * 16 - n * 28, o + d * 30 - n * 4, o + d * 16 + n * 24], [11, 11, 10.5, 9], k=3)
    c.line([HND - d * 14 + n * 24 - b * 14, HND + d * 10 + n * 32 - b * 18], [12, 10], k=5); return clay(c, 230, 2.2, 1)
# ---- long wrapped legs, worn boots
LX = 66
leg = limb([(61, 6, 216), (63, 8, 170), (66, 12, 96)], [23, 26, 24], lo=4, seg=7)
_c = Clay(12).cap((66, 16, 92), (66, 12, 52), 36, 38).cap((66, -20, 36), (66, -92, 26), 38, 32).ball((66, -108, 26), (34, 34, 26)); _c.box((66, -40, -40), (90, 160, 40), 0, k=0, cut=True); boot = clay(_c, 140, 2.6, 1); cuffb = turned([(34, -12), (45, -10), (47, 8), (34, 13)], [0, 4, 4, 0], (66, 14, 92), seg=9, arc=0)
# ---- paints
T, E, K = ([(122, 108, 100), (204, 192, 176), (250, 242, 222), (255, 255, 246)], (255, 255, 248), (52, 42, 48))
def pale(t, own=.34, tones=T):
    c, *q = heavy(t, tones, E, K, fuzz=.12); w = np.stack([noise(t.p, 90, 11 + i, 1) for i in range(3)], 1) * 50; r = noise((t.p + w) * [1, 1, .26], 28, 21, 2); k = smooth(.46, .22, r); c = mix(c, c * .70, k * .28); c = mix(c, np.array([150., 118, 96]) * (.5 + .6 * sun(t.n))[:, None], smooth(330, 200, t.p[:, 2] + 60 * (noise(t.p, 50, 7, 2) - .5)) * .20); q[2] = own * smooth(.2, .6, t.ao); return (c, *q)
NAVY = [(10, 16, 48), (20, 40, 96), (40, 78, 150), (112, 160, 224)]
BLU = lambda t: heavy(t, [(6, 10, 34), (14, 28, 72), (30, 60, 122), (92, 140, 206)], (130, 176, 236), (3, 5, 18))
def navy(t): c, *q = heavy(t, NAVY, (130, 176, 236), (4, 7, 26)); q[2] = .20 * smooth(.2, .6, t.ao); return (c, *q)      # dark, so that the golden bell is the loudest thing on him
def hoodp(t):
    c, *q = pale(t); p = t.p; e = np.hypot(p[:, 0] / 80, (p[:, 2] - 822) / 104); lip = smooth(.92, .97, e) * smooth(1.26, 1.18, e) * smooth(-186, -198, p[:, 1]); c = mix(c, np.array([30., 58, 122]) * (.45 + .74 * sun(t.n))[:, None], lip * .9); el = np.linalg.norm((p - [0, -282, 816]) / [77, 128, 100], axis=1); dk = smooth(1.05, .99, el) * (1 - lip) * (p[:, 1] < -150); q[2] = q[2] * (1 - dk); return (mix(c, np.array([16., 12, 20]), dk), *q)
def facep(t):
    n = t.n; p = t.p; v = .16 + .66 * sun(n) ** 1.1 + .14 * np.clip(rel(t.broad), -1, 1); v = v * (.42 + .58 * smooth(.10, .85, t.ao)); c = ramp(v, (0, (92, 60, 66)), (.3, (168, 124, 114)), (.6, (226, 188, 160)), (.95, (255, 236, 206))).astype(float); x = np.abs(p[:, 0]); fr = p[:, 1] < -190
    bag = smooth(1.5, .9, np.hypot((x - 38) / 26, (p[:, 2] - 822) / 26)) * fr; c = mix(c, np.array([86., 50, 84]), bag * .50); nz = smooth(1, .5, np.linalg.norm((p - [0, -266, 796]) / [28, 26, 28], axis=1)); c = mix(c, np.array([232., 128, 104]), nz * .55); mo = np.abs(p[:, 2] - (756 - 14 * (p[:, 0] / 26) ** 2)); c = mix(c, np.array([50., 18, 22]), smooth(8, 5, mo) * smooth(30, 25, x) * fr); return c, None, .1 + 0 * v, .24 * smooth(.2, .6, t.ao), 0 * v
def eyep(t):
    x = t.p[:, 0]; z = t.p[:, 2]; s = np.sign(x); a = np.abs(x) - 36; d = np.hypot(a / 20, (z - 834) / 17); c = ramp(d, (0, (255, 248, 196)), (.6, (255, 222, 112)), (1.0, (255, 168, 40))).astype(float); pu = smooth(1.1, .85, np.hypot((a + 2) / 7, (z - 829) / 8)); lid = smooth(-2, 1.5, z - (839 - .34 * a)); c = mix(c, np.array([60., 24, 14]), pu); c = mix(c, np.array([150., 108, 104]), lid); return c, None, 0 * d, .78 * (1 - pu) * (1 - lid) + .2 * lid, 0 * d
GREY = lambda t: heavy(t, [(110, 100, 104), (176, 168, 166), (224, 220, 214), (255, 253, 248)], (255, 255, 250), (60, 52, 56))
def wraps(t): c, *q = heavy(t, [(110, 88, 66), (178, 150, 114), (226, 202, 162), (250, 236, 206)], (255, 246, 222), (56, 40, 28)); s_ = (t.p[:, 2] + .5 * t.p[:, 0]) % 26; return (mix(c, c * .48, smooth(5, 1.5, np.minimum(s_, 26 - s_)) * .8), *q)
def handp(t):
    p = t.p * [np.sign(t.p[:, 0].mean()), 1, 1]; c, *q = heavy(t, [(92, 60, 60), (164, 120, 108), (222, 182, 154), (255, 232, 202)], (255, 240, 212), (44, 26, 28)); k = np.linalg.norm(p - HND, axis=1); s_ = k % 22; w = wraps(t)[0]; w = mix(c, np.array([226., 206, 170]) * (.45 + .7 * sun(t.n))[:, None], .85); w = mix(w, w * .5, smooth(4, 1.5, np.minimum(s_, 22 - s_)) * .7); return (mix(c, w, smooth(46, 50, k)), *q)
WOODY = lambda t: planks(t, [(54, 24, 12), (108, 56, 28), (156, 90, 46), (212, 138, 78)], (248, 180, 112), (26, 10, 6), axis=0, ring=10)
def ropep(t): c, *q = heavy(t, [(96, 62, 28), (160, 112, 56), (214, 166, 92), (250, 216, 144)], (255, 232, 172), (40, 24, 10)); s_ = (t.p[:, 2] * .8 + t.p[:, 0] * .6 * np.sign(t.p[:, 0]) + t.p[:, 1] * .5) % 17; return (mix(c, c * .45, smooth(4.5, 1.5, np.minimum(s_, 17 - s_))), *q)
def bellp(t):
    c, *q = GOLD(t); f = np.clip(t.n @ unit(np.array([-.5, -.75, .42])), 0, 1); c = c + (smooth(.90, .985, f) * 90)[:, None] * np.array([1., .92, .6]); q[2] = .42 * smooth(.2, .6, t.ao); rr = np.hypot(t.p[:, 0], t.p[:, 1] - BT[1]); inn = (((t.p - [0, BT[1], 0]) * [1, 1, 0] * t.n).sum(1) < 4) & (rr < 158 * BK) & (t.p[:, 2] < BT[2] - 70 * BK); c = np.where(inn[:, None], c * np.clip(.10 + .5 * (rr / 158 / BK) ** 3, 0, 1)[:, None], c); q[2] = np.where(inn, 0, q[2]); return (c, *q)
PAINT = {"robe": navy, "inner": lambda t: heavy(t, [(16, 12, 14), (34, 28, 32), (52, 44, 48), (74, 64, 66)]), "cape": BLU, "belt": LEA, "hood": hoodp, "face": facep, "eyes": eyep, "beard": GREY, "beam": WOODY, "irons": DARKI, "ropes": ropep, "thing": bellp, "clap": DARKI, "hang": BRZ,
         **{f"{n}_{s}": v for s in "lr" for n, v in (("boot", LEA), ("hose", wraps), ("cuff", LEA), ("sleeve", navy), ("hand", handp))}}
def rw(V): k = smooth(430, 260, V[:, 2]); return [("body", 1 - k), ("skirt", k)]
def ankle(sd): return lambda V: (lambda k: [("foot_" + sd, 1 - k), ("shin_" + sd, k)])(smooth(78, 118, V[:, 2]))
def elbow(sd): g = 1 if sd == "l" else -1; return bend_weights(unit(unit(HND - ELB) + unit(ELB - SH)) * [g, 1, 1], ELB * [g, 1, 1], 34, "arm_" + sd, "fore_" + sd)
def ropew(V):
    L = np.linalg.norm(RINGP - yk(.92)); k = np.clip(1 - np.linalg.norm(V - RINGP, axis=1) / L, 0, 1); return [("thing", 1 - k), ("spin", k)]
def tailw(V): k = smooth(0, 90, V[:, 1]) * smooth(960, 900, V[:, 2]); return [("head", 1 - k), ("tip", k)]
AR, FO = arm(), fore_()
parts = [Part("robe", robe, "robe", rw, .9, sheet=60), Part("inner", inner, "robe", rw, .4), Part("cape", cape, "robe", "body", 1.0, sheet=60), Part("belt", belt, "belt", rw, .7), Part("hood", hood(), "robe", tailw, 1.15), Part("face", face(), "face", "head", 1.6), Part("eyes", eyes, "eye", "head", 1.6, noao=True), Part("beard", beard, "beard", "head", 1.0),
         Part("beam", beam, "grip", "thing", 1.0), Part("irons", irons, "cage", "thing", .8), Part("ropes", ropes_, "rope", ropew, .8, noao=True), Part("thing", group([bell, ribs]), "thing", "spin", 1.1, noao=True), Part("hang", hang, "cage", "spin", .8, noao=True), Part("clap", clap, "wrap", "clap", .8, noao=True)]
for sd, g in (("l", 1), ("r", -1)):
    m = (lambda x: x) if g > 0 else mirrored
    parts += [Part("boot_" + sd, m(boot), "boot", ankle(sd), .7), Part("hose_" + sd, m(leg), "hose", "shin_" + sd, .6), Part("cuff_" + sd, m(cuffb), "boot", "shin_" + sd, .6), Part("sleeve_" + sd, m(AR), "robe", elbow(sd), .9), Part("hand_" + sd, m(FO), "glove", elbow(sd), .9)]
PIV = np.array([0, -236, 752.])      # the bell swings about the line between the two ends of the yoke
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 400)), ("head", 1, (0, -86, 770)), ("arm_l", 1, tuple(SH)), ("arm_r", 1, tuple(SH * [-1, 1, 1])), ("fore_l", 3, tuple(ELB)), ("fore_r", 4, tuple(ELB * [-1, 1, 1])), ("leg_l", 0, (LX - 6, 8, 400)), ("leg_r", 0, (6 - LX, 8, 400)), ("shin_l", 7, (LX - 3, -2, 236)), ("shin_r", 8, (3 - LX, -2, 236)), ("foot_l", 9, (LX, 8, 66)), ("foot_r", 10, (-LX, 8, 66)), ("skirt", 1, (0, 0, 420)), ("thing", 0, tuple(YC)), ("spin", 14, tuple(PIV)), ("clap", 15, tuple(BT + [0, 0, -80 * BK])), ("tip", 2, (0, 60, 920))]


def farfix(m):
    """Far down the hall the bell is so simple that its lining came out through it: the lining moves in a little."""
    i = [k for k, p in enumerate(parts) if p.name == "thing"][0]; s = m["pid"] == i; V = m["V"].copy(); v = V[s]; c = v.mean(0); r = v - c; r[:, 2] = 0; inn = (m["N"][s] * r).sum(1) < 0
    v[inn] -= r[inn] * .22; V[s] = v; m["V"] = V; return m
