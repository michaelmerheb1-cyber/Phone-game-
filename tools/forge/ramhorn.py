"""The stone ram, sheet 06. Charges."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 1.8 / 460; FAR = 900; TEX = 1024
def body():
    c = Clay(40).ball((0, -66, 246), (146, 128, 146)).ball((0, 118, 208), (146, 118, 116)).ball((0, 30, 190), (138, 120, 104)); c.cap((0, -150, 236), (0, -205, 200), 84, 70); c.ball((0, 30, 246), (146, 130, 112), k=50)
    for s in (1, -1): c.ball((s * 118, -128, 205), (74, 84, 88), k=22); c.ball((s * 92, 128, 196), (72, 90, 92), k=22)
    return clay(c, 520, 3.2, 1)
def leg(y, x, top, lean):
    c = Clay(12).cap((x - 6, y - lean, top), (x, y, 92), 76, 58).cap((x, y, 100), (x, y - 6, 52), 58, 60); c.box((x, y - 8, 26), (76, 68, 28), 22, k=8)
    for dx in (-22, 24): c.cap((x + dx, y - 82, -6), (x + dx * .8, y - 70, 62), 5, k=2, cut=True)
    c.box((x, y, -40), (120, 120, 40), 0, k=0, cut=True); return clay(c, 230, 2.6, 1)
band = lambda y, x: group([turned([(54, 76), (70, 72), (73, 84), (72, 108), (67, 120), (52, 120)], [0, 5, 4, 5, 5, 0], (x, y, 0), seg=12, arc=0, ring=False), rivet((x + 21, y - 70, 96), (.3, -1, 0), 12, 9, seg=6), rivet((x + 71, y - 8, 98), (1, -.1, 0), 11, 9, seg=6)])
def head():
    c = Clay(20).ball((0, -238, 190), (84, 74, 84)).ball((0, -250, 158), (72, 70, 60)); c.box((0, -296, 132), (62, 38, 38), 26, k=9); c.cap((-22, -282, 98), (22, -282, 98), 26, k=9)
    for s in (1, -1): c.cap((s * 30, -330, 140), (s * 26, -312, 136), 14, 10, k=5, cut=True); c.line([(s * 78, -205, 236), (s * 104, -196, 252), (s * 122, -190, 256)], [15, 15, 5], k=8); c.cap((s * 20, -308, 222), (s * 74, -282, 236), 13, 12, k=8); c.ball((s * 60, -300, 200), (23, 20, 12), rot("y", -s * 22), k=4, cut=True)
    c.cap((-34, -332, 106), (34, -332, 106), 4, k=3, cut=True); return clay(c, 520, 2.4, 1)
eye = lambda s: turned([(19, -5), (17, 3), (0, 6)], [0, 4, 0], (s * 58, -288, 200), (s * .42, -1, .05), (0, 0, 1), seg=8, squash=(.62, 1), arc=1)
P2 = [(765, 352), (742, 318), (690, 296), (622, 291), (556, 314), (503, 366), (480, 432), (495, 490), (537, 504), (570, 474), (562, 434), (532, 420), (510, 438), (516, 460)]
path = [(0, u - 830, 720 - r + (18 if i > 5 else 6)) for i, (u, r) in enumerate(P2)]; HX = np.interp(np.linspace(0, 1, 40), [0, .15, .55, .78, 1], [60, 60, 50, 40, 30]); HT = np.interp(np.linspace(0, 1, 40), [0, .12, .30, .60, .74, .88, 1], [22, 29, 33, 34, 30, 25, 15])
def up_in(p): c = np.array([0, 535 - 830, 720 - 445.]); d = c - p; return unit(d - 0)
horn = sweep(path, [(-1, -1), (1, -1), (1, 1), (-1, 1)], .18, lambda p: np.cross(np.tile([1., 0, 0], (len(p), 1)), unit(np.gradient(p, axis=0))), lo=22, arc=1, size=lambda t: (np.interp(t, np.linspace(0, 1, 40), HX), np.interp(t, np.linspace(0, 1, 40), HT)))
def strap(pts, w, th, lo, c0=(0, -40, 230)):
    c0 = np.asarray(c0, float); out = lambda p: unit((p - c0) * [1, .25, 1]); return sweep(pts, [(-w, -th), (w, -th), (w, th), (-w, th)], th * .7, out, lo=lo, arc=1)
collar = strap([(172, -176, 128), (180, -156, 215), (160, -118, 305), (96, -76, 376), (0, -58, 400), (-96, -76, 376), (-160, -118, 305), (-180, -156, 215), (-172, -176, 128)], 37, 9, 15)
rim2 = group([strap([(s * 172, -222, 172), (s * 192, -180, 218), (s * 196, -126, 230), (s * 190, -72, 206), (s * 172, -40, 158)], 24, 8, 8, (0, -120, 60)) for s in (1, -1)])
def saddle_fn(u, v):
    a = (u - .5) * math.pi * 1.06; y = -34 + 166 * v; top = 400 - 34 * v; hw = 158 - 4 * v; return np.stack([hw * np.sin(a), y + 10 * np.sin(u * math.pi) * (v - .5), 246 + (top - 246) * np.cos(a)], -1)
saddle = shell(saddle_fn, 11, 4, 14, (260, 120))
edge_ = [saddle_fn(np.array(u), np.array(v)) for u, v in [(0, .03), (.12, .03), (.3, .03), (.5, .03), (.7, .03), (.88, .03), (1, .03)]]; e2 = [saddle_fn(np.array(u), np.array(v)) for u, v in [(0, .97), (.12, .97), (.3, .97), (.5, .97), (.7, .97), (.88, .97), (1, .97)]]
trim = group([strap([p + unit(p * [1, 0, 1] - [0, 0, 246 * .6]) * 5 for p in e], 12, 8, 9, (0, 40, 180)) for e in (edge_, e2)] + [strap([saddle_fn(np.array(u), np.array(v)) + [s * 5, 0, 0] for v in (.03, .5, .97)], 12, 8, 3, (0, 40, 240)) for u, s in ((.02, -1), (.98, 1))])
girth = group([strap([(s * 158, 36, 250), (s * 158, 36, 170), (s * 118, 36, 100), (s * 40, 36, 84)], 24, 7, 5, (0, 36, 220)) for s in (1, -1)] + [block((14, 62, 56), 6, (s * 163, 34, 150)) for s in (1, -1)])
bolts = group([rivet(p, d, 16, 12, seg=7) for p, d in [((0, -62, 410), (0, 0, 1)), ((108, -84, 374), (.6, -.2, .7)), ((-108, -84, 374), (-.6, -.2, .7)), ((184, -150, 262), (1, -.3, .3)), ((-184, -150, 262), (-1, -.3, .3)), ((168, 6, 272), (1, 0, .1)), ((-168, 6, 272), (-1, 0, .1)), ((164, 100, 268), (1, 0, .1)), ((-164, 100, 268), (-1, 0, .1))]])
tail = limb([(0, 170, 300), (0, 215, 282), (0, 240, 226), (0, 246, 146)], [30, 27, 19, 4], lo=5, seg=7)
LF, LB = leg(-160, 128, 200, -30), leg(168, 112, 190, 24)
parts = [Part("body", body(), "hide", "body", 1.0, reach=24), Part("head", head(), "hide", "head", 1.2), Part("horn", horn, "stone", "head", 1.1), Part("eye_l", eye(1), "eye", "head", 1.2), Part("eye_r", eye(-1), "eye", "head", 1.2),
         Part("leg_l", LF, "hide", "leg_l", 1), Part("leg_r", mirrored(LF), "hide", "leg_r", 1), Part("back_l", LB, "hide", "back_l", .9), Part("back_r", mirrored(LB), "hide", "back_r", .9),
         Part("band_l", band(-160, 128), "stone", "leg_l", .9), Part("band_r", mirrored(band(-160, 128)), "stone", "leg_r", .9), Part("band_bl", band(168, 112), "stone", "back_l", .8), Part("band_br", mirrored(band(168, 112)), "stone", "back_r", .8),
         Part("collar", collar, "stone", "body", 1), Part("rim2", rim2, "stone", "body", .9), Part("saddle", saddle, "stone", "body", 1, sheet=70), Part("trim", trim, "stone", "body", .9), Part("girth", girth, "stone", "body", .8), Part("bolts", bolts, "bolt", "body", .9), Part("tail", tail, "hide", "tail", .9)]
ST = dict(tones=[(28, 27, 31), (62, 61, 67), (96, 95, 102), (146, 145, 152)], edge=(196, 194, 200)); HI_ = dict(tones=[(26, 21, 22), (54, 46, 47), (82, 72, 73), (120, 108, 109)], edge=(150, 138, 138))
st = lambda t: stone(t, **ST); hide = lambda t: stone(t, **HI_, crack=.8, plate=90, chip=34)
def legp(y):
    def f(t): a, b = st(t), hide(t); k = smooth(58, 52, t.p[:, 2]); return (mix(b[0], a[0], k),) + b[1:]
    return f
def headp(t):
    c, *r = hide(t); 
    for s in (1, -1): d = np.linalg.norm((t.p - [s * 58, -288, 200]) * [.8, .5, 1], axis=1); c = mix(c, np.array([190., 84, 16]), smooth(34, 14, d) * .55)
    return (c, *r)
PAINT = {"body": hide, "head": headp, "tail": hide, "horn": lambda t: stone(t, **ST, plate=80), **{k: st for k in ("collar", "rim2", "saddle", "trim", "girth", "band_l", "band_r", "band_bl", "band_br")}, "bolts": lambda t: stone(t, [(34, 33, 36), (66, 65, 69), (104, 103, 107), (160, 159, 163)], (205, 203, 206), crack=0), **{k: legp(0) for k in ("leg_l", "leg_r", "back_l", "back_r")}, "eye_l": glow_eye((58, -294, 200), 19), "eye_r": glow_eye((-58, -294, 200), 19)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 20, 210)), ("head", 1, (0, -170, 270)), ("leg_l", 0, (122, -140, 200)), ("leg_r", 0, (-122, -140, 200)), ("back_l", 0, (106, 150, 190)), ("back_r", 0, (-106, 150, 190)), ("tail", 1, (0, 178, 298))]
