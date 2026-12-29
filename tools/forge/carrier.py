"""The carrier: a round little porter hugging a big glowing flask, a cushion on its head for the sign that floats there.
No sheet. Painted light and gray on purpose: the game dyes it green, blue, red, orange or yellow."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 2.4 / 800; FAR = 1100; TEX = 1024; F = -math.pi / 2
fold = lambda a, z: .085 * np.cos(a * 9 + .25 * np.sin(z / 70)) * smooth(400, 110, z)
RO = [(66, -196, 196, -176, 196), (130, -200, 200, -180, 204), (230, -192, 192, -176, 192), (330, -160, 160, -148, 156), (420, -122, 122, -108, 116), (490, -84, 84, -70, 80)]
hem = lambda a: 9 * np.cos(a * 9)
robe = drape(RO, hem, 18, 5, 10, folds=fold)
under = turned([(0, 84), (176, 84), (178, 96), (0, 100)], [0, 2, 2, 0], (0, 10, 0), seg=10, arc=0)
MA = [(332, -196, 196, -164, 176), (390, -168, 168, -138, 154), (450, -122, 122, -96, 118), (500, -88, 88, -66, 90)]
scal = lambda a: 20 * np.abs(np.sin(a * 4 + math.pi / 4 * 0)) ** .7
mantle = drape(MA, scal, 16, 4, 11)
OP = np.array([0, -100, 566.])
def hood():
    c = Clay(26).ball((0, 14, 566), (134, 128, 122)).cap((0, 40, 500), (0, 50, 470), 92, 84); c.line([(0, 90, 620), (0, 150, 610), (0, 186, 556), (0, 186, 510)], [70, 48, 32, 20], k=24)
    c.ball((0, -122, 560), (96, 92, 86), k=8, cut=True); return clay(c, 500, 2.8, 1)
a_ = np.linspace(0, math.tau, 40, endpoint=False)
def rimpt(a, o=0): x, z = (100 + o) * np.cos(a), 562 + (90 + o) * np.sin(a); y = 14 - 128 * np.sqrt(np.clip(1 - (x / 134) ** 2 - ((z - 566) / 122) ** 2, .02, 1)); return np.stack([x, y - 2, z], -1)
hrim = sweep(rimpt(a_), [(-15, -13), (15, -13), (15, 13), (-15, 13)], 11, lambda p: unit(p - [0, 14, 566]), closed=True, lo=18, arc=0)
def face():
    c = Clay(14).ball((0, -22, 548), (90, 72, 82)).ball((40, -76, 528), (26, 20, 20)).ball((-40, -76, 528), (26, 20, 20)).ball((0, -98, 546), (17, 19, 15), k=6); c.line([(-54, -74, 594), (-36, -84, 604), (-18, -88, 600)], [8, 9, 7], k=7).line([(54, -74, 594), (36, -84, 604), (18, -88, 600)], [8, 9, 7], k=7); c.line([(-26, -98, 512), (0, -103, 503), (26, -98, 512)], [4, 5, 4], k=3, cut=True); return clay(c, 300, 2.0, 1)
eyes = group([turned([(15, -3), (13, 6), (7, 10), (0, 11)], [0, 5, 4, 0], (s * 37, -88, 566), (s * .30, -1, .10), seg=9, arc=1, squash=(.95, 1.15)) for s in (1, -1)])
# the cushion on its head, in a shallow bronze dish
dish = turned([(0, 664), (60, 668), (112, 684), (130, 702), (134, 718), (124, 720), (112, 706), (0, 700)], [0, 8, 14, 6, 3, 3, 6, 0], (0, 18, 0), seg=18, arc=0)
def cushion():
    c = Clay(14).ball((0, 18, 736), (104, 104, 38)); 
    for i in range(4): t = math.pi / 4 + i * math.pi / 2; c.ball((84 * math.cos(t), 18 + 84 * math.sin(t), 734), (34, 34, 20), k=20)
    c.ball((0, 18, 782), (26, 26, 12), k=16, cut=True); return clay(c, 240, 2.4, 1)
ctuft = turned([(16, 762), (12, 772), (0, 776)], [0, 4, 0], (0, 18, 0), seg=8, arc=0)
# the flask
FC = np.array([0, -278, 286.]); FR = 138
orb = turned([(0, -FR)] + [(FR * math.cos(q), FR * math.sin(q)) for q in np.linspace(-1.25, 1.18, 9)] + [(36, 138), (34, 156), (0, 156)], [0] + [6] * 9 + [6, 2, 0], FC, (0, -.12, 1), seg=18, arc=0)
FD = unit(np.array([0, -.12, 1])); FM = frame(FD, (0, 1, 0))
def meridian(a, lo=8):
    q = np.linspace(-1.45, 1.16, 24); u = FM @ np.array([math.cos(a), math.sin(a), 0]); p = [FC + (u * math.cos(t) + FD * math.sin(t)) * (FR + 4) for t in q]; return sweep(p, [(-10, -6), (10, -6), (10, 7), (-10, 7)], 4, lambda P: unit(P - FC), lo=lo, arc=0)
bands = group([meridian(a) for a in (F - .95, F + .95, F + math.pi)] + [turned([(FR * .84, -84), (FR * .80 + 14, -80), (FR * .88 + 12, -60), (FR * .88, -58)], [0, 3, 3, 0], FC, FD, seg=18, arc=0), turned([(0, -FR - 8), (60, -FR + 6), (74, -FR + 26), (68, -FR + 32), (0, -FR + 10)], [0, 6, 4, 4, 0], FC, FD, seg=12, arc=0), turned([(54, 126), (60, 130), (56, 146), (38, 150)], [0, 3, 3, 0], FC, FD, seg=12, arc=0)])
bolts = group([rivet(FC + (FM @ np.array([math.cos(a), math.sin(a), 0]) * math.cos(-.52) + FD * math.sin(-.52)) * (FR + 10), FM @ np.array([math.cos(a), math.sin(a), 0]), 10, 8, seg=6) for a in (F - .95, F + .95)])
cork = turned([(34, 150), (39, 155), (41, 184), (34, 192), (0, 194)], [0, 3, 6, 5, 0], FC, FD, seg=10, arc=0)
def arm():
    c = Clay(16).line([(112, -10, 432), (196, -70, 360), (204, -176, 262)], [50, 58, 58]).cap((203, -180, 258), (190, -214, 232), 60, 66, k=10); c.cap((180, -238, 214), (140, -290, 196), 50, 60, k=4, cut=True); return clay(c, 300, 2.8, 1)
def hand():
    c = Clay(9).cap((194, -206, 236), (170, -258, 206), 32, 36)
    for i, (z, l) in enumerate(((222, 0), (195, 6), (169, 2))): c.line([(172, -270, z), (152, -330 - l, z - 2), (120 - i * 8, -362 - l, z - 4)], [18.5, 18, 15], k=5)
    c.line([(176, -256, 226), (168, -288, 262), (156, -300, 284)], [18, 16, 13], k=6); return clay(c, 260, 2.2, 1)
def boot():
    c = Clay(14).cap((82, 22, 110), (82, 18, 52), 50, 56).cap((82, -20, 44), (84, -78, 36), 58, 60).ball((82, -82, 26), (66, 52, 44)); c.box((82, -40, -42), (120, 160, 42), 0, k=0, cut=True); return clay(c, 200, 2.8, 1)
body_ = bodyform([(z, x0, x1, y0, y1) for z, x0, x1, y0, y1 in RO], seg=8)
def strap(s):
    p = [on(body_, z, a, 16)[0] for z, a in ((470, F + s * .75), (420, F + s * .95), (350, F + s * 1.3), (270, F + s * 1.62), (215, F + s * 1.95), (200, F + s * 2.5), (196, F + s * 3.10))]; return sweep(p, [(-14, -6), (14, -6), (14, 6), (-14, 6)], 4, lambda P: unit((P - [0, 10, 330]) * [1, 1, .3]), lo=10, arc=0)
belt = hoop(body_, 188, 224, 13, 20, r=4)
pack = group([block((150, 74, 120), 22, (0, 196, 330), rot("x", 12)), limb([(-104, 196, 414), (0, 206, 418), (104, 196, 414)], [36, 38, 36], lo=5, seg=9)])
pstr = group([sweep([np.array([s * 44, 150, 440]), np.array([s * 44, 214, 460]), np.array([s * 44, 248, 420]), np.array([s * 44, 240, 340]), np.array([s * 44, 222, 268])], [(-10, -5), (10, -5), (10, 6), (-10, 6)], 4, (1, 0, 0) if 0 else (lambda P: unit((P - [0, 170, 370]) * [0, 1, 1])), lo=6, arc=0) for s in (1, -1)])
AR, HN, BT = arm(), hand(), boot()
def rw(V): k = smooth(300, 90, V[:, 2]) * .9; return [("body", 1 - k), ("skirt", k)]
parts = [Part("robe", robe, "robe", rw, 1.0, sheet=60), Part("under", under, "dark", "skirt", .4), Part("mantle", mantle, "mantle", "body", 1.0, sheet=60), Part("hood", hood(), "hood", "head", 1.1, reach=16), Part("hrim", hrim, "trim", "head", 1), Part("face", face(), "face", "head", 1.25), Part("eyes", eyes, "eye", "head", 1.2),
         Part("dish", dish, "bronze", "tray", 1), Part("cushion", cushion(), "cushion", "tray", 1), Part("ctuft", ctuft, "bronze", "tray", .7), Part("orb", orb, "orb", "flask", 1.4, noao=True), Part("bands", bands, "bronze", "flask", 1), Part("bolts", bolts, "bronze", "flask", .8), Part("cork", cork, "cork", "flask", .9),
         Part("arm_l", AR, "robe", "arm_l", 1), Part("arm_r", mirrored(AR), "robe", "arm_r", 1), Part("hand_l", HN, "glove", "arm_l", 1), Part("hand_r", mirrored(HN), "glove", "arm_r", 1), Part("boot_l", BT, "boot", "leg_l", .8), Part("boot_r", mirrored(BT), "boot", "leg_r", .8),
         Part("belt", belt, "bronze", rw, .8), Part("pack", pack, "leather", "body", .8), Part("pstr", pstr, "bronze", "body", .7)]
COAT = lambda t: heavy(t, [(40, 34, 34), (84, 76, 74), (126, 116, 112), (172, 162, 156)], (232, 220, 206), (14, 10, 10), fuzz=.08)
CLOAK = lambda t: heavy(t, [(74, 68, 66), (138, 130, 126), (188, 180, 174), (226, 218, 210)], (255, 250, 240), (22, 16, 16), fuzz=.06)
PALE = lambda t: heavy(t, [(130, 122, 116), (208, 200, 192), (244, 238, 230), (255, 253, 248)], (255, 250, 240), (40, 32, 30), fuzz=.05)
DARKL = lambda t: heavy(t, [(6, 4, 4), (15, 11, 9), (28, 21, 17), (50, 38, 31)], (112, 90, 74), (4, 3, 3))
BRZ = lambda t: iron(t, [(8, 5, 4), (22, 15, 10), (46, 31, 20), (96, 70, 46)], (226, 186, 138), (6, 4, 3), plate=60, gloss=.8, rust=.10)
def band(fn, other, k):      # a light border sewn on, with a dark line beside it
    def f(t): c, *r = fn(t); d = other(t)[0]; e = k(t); c = mix(c, c * .42, smooth(-7, -1, e) * (e < 0)); return (mix(c, d, smooth(-.8, .8, e)), *r)
    return f
def ang(p): return np.arctan2(p[:, 1] - 10, p[:, 0])
robep = band(COAT, PALE, lambda t: 66 - hem(ang(t.p)) + 40 - t.p[:, 2])
mantlep = band(CLOAK, PALE, lambda t: 332 - scal(ang(t.p)) + 24 - t.p[:, 2])
def mant2(t): c, *r = mantlep(t); return (c * 1.0, *r)
def armp(t):      # the wide cuff is light
    p = t.p * [np.sign(t.p[:, 0].mean()), 1, 1]; e = (p - [194, -196, 240]) @ unit(np.array([-.33, -.80, -.50])) + 8; c, *r = COAT(t); d = PALE(t)[0]; c = mix(c, c * .42, smooth(-7, -1, e) * (e < 0)); return (mix(c, d, smooth(-.8, .8, e)), *r)
def hoodp(t):
    c, *r = CLOAK(t); q = np.sqrt((t.p[:, 0] / 100) ** 2 + ((t.p[:, 2] - 560) / 90) ** 2); inn = smooth(1.06, .96, q) * (t.p[:, 1] < -8); return (mix(c, np.array([6., 4, 4]), inn), *r)
def facep(t):
    n = t.n; v = .20 + .66 * sun(n) ** 1.1 + .12 * np.clip(rel(t.broad), -1, 1); v = v * (.40 + .60 * smooth(.10, .85, t.ao)); c = ramp(v, (0, (120, 102, 92)), (.3, (214, 196, 178)), (.6, (252, 242, 226)), (.95, (255, 250, 238))).astype(float)
    m = smooth(1, .3, np.abs(t.p[:, 2] - (504 + (t.p[:, 0] / 26) ** 2 * 8.5)) / 5.5) * smooth(33, 27, np.abs(t.p[:, 0])) * (t.p[:, 1] < -70); c = mix(c, np.array([26., 14, 12]), m); d = np.hypot(np.abs(t.p[:, 0]) - 37, (t.p[:, 2] - 566) * .85); c = mix(c, np.array([60., 44, 40]), smooth(24, 15, d) * .6 * (t.p[:, 1] < -40)); return c, None, .1 + 0 * v, 0 * v, 0 * v
def eyep(t):
    x = np.abs(t.p[:, 0]) - 37; sg = np.sign(t.p[:, 0]); h = np.hypot(t.p[:, 0] - sg * 37 + 5, t.p[:, 2] - 573); c = np.tile([10., 7, 8], (len(x), 1)); return mix(c, np.array([255., 255, 255]), smooth(6, 4.4, h)), None, 0 * x + .5, 0 * x, 0 * x
def orbp(t):
    q = (t.p - FC) @ FM; r = np.linalg.norm(q, axis=1); z = q[:, 2] / FR; up = q[:, 0]; lv = .42 + .03 * np.sin(up / 14); wet = smooth(lv + .02, lv - .02, z); f = np.clip((t.n @ unit(np.array([0, -1, .25]))), 0, 1)
    sw = noise(t.p, 60, 4, 2) - .5; c = ramp(.10 + .72 * f ** 1.3 + .30 * sw, (0, (150, 150, 150)), (.4, (206, 206, 206)), (.7, (240, 240, 240)), (1, (255, 255, 255))).astype(float); air = ramp(f, (0, (70, 70, 70)), (1, (120, 120, 120))).astype(float); c = mix(air, c, wet); c = mix(c, np.array([255., 255, 255]), smooth(.035, .0, np.abs(z - lv)) * .9)
    for x, y, s in ((-30, -.30, 8), (22, -.05, 6), (-8, .16, 5), (38, -.42, 7), (-44, .08, 4.5)): d = np.hypot(q[:, 0] - x, q[:, 2] - y * FR); c = mix(c, np.array([255., 255, 255]), smooth(s, s - 1.6, d) * (q[:, 1] < 0) * .8); 
    hl = np.linalg.norm((unit(t.p - FC) - unit(np.array([-.42, -.72, .56]))) * [1, 1, 1.0], axis=1); c = mix(c, np.array([255., 255, 255]), smooth(.24, .17, hl)); g = np.maximum(wet * .95, .35); return c, None, 0 * z + .6, g, 0 * z
def corkp(t): return heavy(t, [(60, 46, 34), (108, 86, 64), (150, 124, 96), (196, 168, 136)], (226, 200, 168), (30, 20, 14))
def cush(t): c, *r = PALE(t); a = np.arctan2(t.p[:, 1] - 18, t.p[:, 0]); return (mix(c, c * .5, smooth(5, 2, np.abs(t.p[:, 2] - 732)) * .8), *r)
def packp(t): c, *r = DARKL(t); return (c * 1.5, *r)
PAINT = {"robe": robep, "under": lambda t: (np.tile([14., 10, 10], (len(t.p), 1)), None, 0 * t.ao, 0 * t.ao, 0 * t.ao), "mantle": mant2, "hood": hoodp, "hrim": PALE, "face": facep, "eyes": eyep, "dish": BRZ, "ctuft": BRZ, "cushion": cush, "orb": orbp, "bands": BRZ, "bolts": BRZ, "cork": corkp, "arm_l": armp, "arm_r": armp, "hand_l": DARKL, "hand_r": DARKL, "boot_l": DARKL, "boot_r": DARKL, "belt": DARKL, "pack": packp, "pstr": BRZ}
def lit_(fn, k):      # its own soft light, so the color holds in a dark hall. The shaded folds get less
    def f(t): c, h, g, e, m = fn(t); q = np.clip(c @ np.array([.4, .4, .2]) / 200, 0, 1); return c, h, g, np.maximum(e, k * (.35 + .65 * q)), m
    return f
for n_, k_ in (("robe", .34), ("mantle", .36), ("hood", .36), ("hrim", .50), ("cushion", .50), ("arm_l", .34), ("arm_r", .34), ("face", .62), ("cork", .2)): PAINT[n_] = lit_(PAINT[n_], k_)
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 200)), ("head", 1, (0, 14, 480)), ("tray", 2, (0, 18, 684)), ("flask", 1, tuple(FC)), ("arm_l", 1, (112, -10, 432)), ("arm_r", 1, (-112, -10, 432)), ("leg_l", 0, (82, 10, 130)), ("leg_r", 0, (-82, 10, 130)), ("skirt", 1, (0, 0, 330))]
