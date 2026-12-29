"""The wax monk with the hanging lamp, sheet 05."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
import mats
SCALE = 2.4 / 857; FAR = 760; TEX = 1024
fold = lambda a, z: .12 * (np.abs(np.sin(a * 4.5 + .6 + .3 * np.sin(z / 90))) ** .8 - .6) * smooth(500, 230, z)
RO = [(92, -146, 146, -100, 142), (180, -126, 126, -92, 124), (260, -108, 108, -84, 104), (350, -84, 84, -74, 78), (450, -64, 64, -64, 58), (520, -64, 64, -62, 56), (600, -56, 56, -48, 50)]
F = -math.pi / 2
hem = lambda a: 12 * np.sin(a * 5 + .4) + 14 * np.sin(a - .4)
robe = drape(RO, hem, 22, 7, 9, lambda v: F + .02 + .27 * smooth(.35, .8, v), lambda v: F + math.tau + .02 - .25 * smooth(.35, .8, v), fold)
inner = bodyform([(70, -122, 122, -84, 118), (120, -118, 118, -82, 112), (260, -98, 98, -76, 94), (450, -58, 58, -58, 52), (590, -50, 50, -44, 44)], seg=12, lo_rows=5, n=2.0, hseg=300)
DR = [(F - .95, 30, 17), (F - .58, 58, 13), (F - .15, 28, 12), (F + .28, 78, 14), (F + .75, 62, 13), (F + 1.15, 18, 15), (.05, 42, 14), (.5, 52, 13), (.95, 20, 15), (1.35, 34, 13), (1.7, 88, 15), (2.15, 40, 13), (2.6, 74, 14), (3.05, 26, 14), (-2.72, 40, 14)]
cape = wax_cape((46, 42), (90, 66), DR, 15, 15, 620, 652, 588, 6)
def hood():
    c = Clay(16).cap((0, 14, 770), (0, 22, 690), 48, 66).cap((0, -14, 762), (0, -66, 752), 50, 38).cap((0, 40, 700), (0, 58, 640), 40, 14)
    for s in (1, -1): c.line([(s * 44, -50, 740), (s * 62, -34, 690), (s * 66, -20, 676)], [22, 20, 14], k=14); c.line([(s * 40, -86, 726), (s * 46, -76, 680), (s * 30, -66, 640), (s * 21, -62, 612)], [15, 16, 14, 11], k=10)
    c.cap((-20, 0, 800), (-19, 0, 836), 26, 17, k=12); c.cap((12, 6, 800), (13, 6, 842), 26, 15, k=10); c.cap((-4, 2, 790), (-4, 2, 832), 30, 22, k=10)
    for x, y, z0, z1, r in ((-46, -4, 800, 750, 9), (46, 2, 790, 744, 9), (2, -74, 800, 760, 9), (52, 40, 770, 700, 9), (-30, 66, 780, 742, 10), (18, 74, 775, 716, 10), (-58, 20, 760, 712, 9)): c.cap((x * .72, y * .72, z0 + 6), (x * .9, y * .9, z1), r * .9, r * 1.35, k=7)
    c.line([(0, -150, 716), (0, -66, 706), (0, -20, 690)], [38, 40, 38], k=5, cut=True); c.cap((0, -140, 748), (0, -46, 742), 25, 24, k=8, cut=True); c.cap((0, -120, 670), (0, -34, 650), 25, 22, k=6, cut=True)
    return clay(c, 700, 2.6, 1)
def boot():
    c = Clay(12).cap((65, 18, 70), (65, 12, 40), 40, 44).cap((65, -20, 36), (65, -78, 28), 44, 40); c.box((65, -42, 10), (57, 88, 11), 7, k=3); c.box((65, -40, -40), (90, 120, 40), 0, k=0, cut=True); c.box((65, 6, 6), (70, 7, 7), 1, k=1, cut=True); return clay(c, 190, 2.4, 1)
def sleeve_l():
    c = Clay(12).line([(62, 4, 592), (84, 0, 520), (112, -8, 452)], [32, 34, 45]); c.cap((112, -9, 452), (122, -14, 404), 45, 40, k=10); c.cap((92, 14, 420), (90, 18, 372), 26, 9, k=12); c.cap((122, -14, 440), (136, -20, 350), 32, 34, k=4, cut=True); return clay(c, 280, 2.4, 1)
def sleeve_r():
    c = Clay(12).line([(-62, 2, 588), (-98, -44, 560), (-134, -96, 552)], [32, 32, 33]); c.line([(-122, -84, 536), (-124, -82, 470), (-120, -76, 392)], [32, 26, 9], k=18); c.cap((-140, -112, 552), (-165, -150, 552), 25, 27, k=4, cut=True); return clay(c, 280, 2.4, 1)
def hand_l():
    c = Clay(6).cap((116, -10, 440), (122, -14, 392), 18, 20).box((126, -16, 372), (15, 22, 24), 11, rot("y", -12), k=8)
    for i, (y, l) in enumerate(((-34, 60), (-22, 74), (-9, 70), (3, 54))): c.line([(128, y, 360), (140, y - 2, 360 - l * .5), (136 - i, y - 3, 360 - l)], [8.5, 8, 6.5], k=3)
    c.line([(120, -34, 380), (108, -44, 352), (110, -46, 330)], [8, 7.5, 6], k=5); return clay(c, 300, 1.8, 1)
def hand_r():
    c = Clay(6).cap((-140, -106, 552), (-160, -132, 552), 19, 21).ball((-172, -146, 552), (30, 30, 25), k=10)
    for i in range(4): a = -.5 + i * .33; x, y = -178 - 16 * math.cos(a * 2) + i * 5, -166 + i * 9; c.line([(x + 8, y + 4, 566), (x - 4, y - 8, 546), (x + 6, y - 2, 528)], [8.5, 8.5, 7.5], k=3)
    return clay(c, 220, 1.8, 1)
LX, LY = -187, -170
cap_ = turned([(0, 442), (18, 440), (24, 420), (20, 404), (44, 392), (58, 366), (62, 352), (62, 344), (0, 344)], [0, 6, 6, 3, 6, 4, 2, 2, 0], (LX, LY, 0), seg=11, arc=0)
bowl = turned([(0, 200), (14, 206), (16, 222), (10, 232), (42, 242), (56, 262), (64, 268), (64, 282), (46, 284), (0, 284)], [0, 6, 6, 2, 6, 3, 3, 3, 2, 0], (LX, LY, 0), seg=11, arc=0)
bars = group([limb([(LX + 46 * math.cos(a), LY + 46 * math.sin(a), 282), (LX + 54 * math.cos(a), LY + 54 * math.sin(a), 316), (LX + 48 * math.cos(a), LY + 48 * math.sin(a), 348)], [4.5, 4.5, 4.5], lo=3, seg=4, round_=(False, False)) for a in np.arange(4) * math.pi / 2 + .5])
gem = turned([(0, 280), (28, 312), (0, 344)], 0, (LX, LY, 0), seg=6, hseg=6)
studs = group([turned([(10, -3), (8, 5), (0, 8)], [0, 3, 0], (LX + 57 * math.cos(a), LY + 57 * math.sin(a), 374), (math.cos(a), math.sin(a), .3), seg=6, arc=0) for a in np.arange(5) * math.tau / 5 - .9])
chain = links((LX + 3, LY + 4, 524), 4, 10, 3.0, 25)
A = np.linspace(0, math.tau, 28, endpoint=False); ring = lambda z, k: np.stack([66 * k * np.cos(A), -3 + 64 * k * np.sin(A), z + 3 * np.sin(A * 2)], 1)
belt = group([rope(ring(498, 1.02), 10, 9, closed=True, lo=14, seg=5), rope(ring(481, 1.05)[10:26], 9, 5, lo=7, seg=5)])
knot = group([turned([(0, -19), (19, 0), (0, 19)], [0, 15, 0], (18, -80, z), seg=8, arc=2) for z in (492, 440, 403)]); tassel = turned([(0, 386), (12, 384), (18, 370), (23, 306), (19, 300), (0, 302)], [0, 4, 6, 3, 2, 0], (20, -84, 0), seg=9, arc=1)
def robe_w(V):
    k = smooth(440, 130, V[:, 2]) * .95; l = smooth(-60, 60, V[:, 0]); return [("body", 1 - k), ("hem_l", k * l), ("hem_r", k * (1 - l))]
parts = [Part("robe", robe, "robe", robe_w, 1.0, sheet=60), Part("inner", inner, "robe", robe_w, .7), Part("cape", cape, "wax", "body", 1.0), Part("hood", hood(), "wax", "head", 1.1, reach=20),
         Part("boot_l", boot(), "boot", "leg_l", .8), Part("boot_r", mirrored(boot()), "boot", "leg_r", .8), Part("sleeve_l", sleeve_l(), "robe", bend_weights((.3, 0, -.95), (86, 0, 512), 22, "arm_l", "fore_l"), .9), Part("sleeve_r", sleeve_r(), "robe", bend_weights((-.6, -.7, 0), (-100, -46, 560), 18, "arm_r", "fore_r"), .9),
         Part("hand_l", hand_l(), "wax", "fore_l", 1.1), Part("hand_r", hand_r(), "wax", "fore_r", 1.1), Part("chain", chain, "iron", "lamp", .8), Part("cap", cap_, "iron", "lamp", 1), Part("bowl", bowl, "iron", "lamp", 1), Part("bars", bars, "iron", "lamp", .8), Part("gem", gem, "gem", "lamp", 1.2, noao=True), Part("studs", studs, "iron", "lamp", .8),
         Part("belt", belt, "ropeb", "body", .9), Part("knot", knot, "bead", "body", .9), Part("tassel", tassel, "bead", "tassel", .9)]
PLUM = dict(tones=[(36, 24, 32), (58, 42, 52), (78, 58, 68), (104, 78, 86)], edge=(150, 104, 96), dark=(22, 12, 18)); IRON = dict(tones=[(66, 28, 12), (112, 52, 24), (152, 78, 38), (204, 118, 58)], edge=(246, 164, 86), dark=(40, 14, 8)); BOOTC = dict(tones=[(54, 24, 12), (92, 44, 22), (124, 64, 34), (166, 92, 50)], edge=(214, 128, 70), dark=(34, 13, 8)); BEAD = dict(tones=[(118, 54, 12), (178, 96, 28), (214, 132, 50), (244, 174, 88)], edge=(252, 196, 112), dark=(70, 28, 8))
plum = lambda t: heavy(t, [(30, 18, 26), (62, 44, 54), (92, 70, 80), (128, 98, 102)]); iron_ = lambda t: iron(t, IRON['tones'], IRON['edge'], IRON['dark'])
hemwax = dipped(4, 17, 24, 92)
def robe_edge(p): a = np.arctan2(p[:, 1], p[:, 0]); return 92 - hem(a) + 14 + hemwax(a) - p[:, 2]
def cuff_edge(axis, at, wob): ax = unit(np.asarray(axis, float)); return lambda p: (p - np.asarray(at, float)) @ ax + wob * (noise(p, 26, 7, 1) - .5) * 2
def hood_paint(t):
    c, _, g, e, m = wax(t); d = np.linalg.norm((t.p - [0, -30, 700]) * [1, 0, .55], axis=1); inn = smooth(43, 36, d) * smooth(-84, -52, t.p[:, 1]) * smooth(.12, .0, (t.n * unit(t.p - [0, 0, 700])).sum(1)); 
    k = np.clip(smooth(.62, .30, t.ao) * smooth(48, 40, np.hypot(t.p[:, 0], 0)) * (t.p[:, 1] < 30) * smooth(-88, -62, t.p[:, 1]), 0, 1); k = np.maximum(k, inn); c = mix(c, np.array([44., 18, 8]), k); return c, None, g, e, m
def gem_paint(t): d = (t.n @ unit(np.array([-.3, -.7, .6]))) ; z = np.abs(t.p[:, 2] - 312) / 32; c = ramp(.5 + .4 * d - .25 * z, (0, (255, 118, 4)), (.45, (255, 170, 16)), (.75, (255, 208, 48)), (1, (255, 240, 130))).astype(float); return c, None, 0 * d, 1 + 0 * d, 0 * d
def lampglow(fn, z0, r):      # the light of the gem on the iron round it
    def f(t): c, a, g, e, m = fn(t); k = np.exp(-((t.p[:, 2] - z0) / r) ** 2) * smooth(.3, -.5, (t.n * unit(t.p - [LX, LY, z0])).sum(1)); return mix(c, np.array([255., 150, 34]), k * .8), a, g, np.maximum(e, k * .7), m
    return f
PAINT = {"robe": with_wax(plum, robe_edge), "inner": lambda t: heavy(t, [(26, 16, 23), (54, 38, 47), (80, 60, 69), (110, 84, 88)]), "cape": lambda t: wax(t), "hood": hood_paint, "hand_l": lambda t: wax(t, soft=.45), "hand_r": lambda t: wax(t, soft=.45), "sleeve_l": with_wax(plum, cuff_edge((.3, -.05, -.95), (108, 0, 440), 14)), "sleeve_r": with_wax(plum, cuff_edge((-.35, -.45, -.62), (-122, -88, 520), 12)),
         **{k: iron_ for k in ("chain", "studs")}, "cap": lampglow(iron_, 330, 26), "bowl": lampglow(iron_, 296, 26), "bars": lampglow(iron_, 312, 30), "gem": gem_paint, "belt": lit(lambda t: mats.ropes(t, **{**mats.ROPE, "tones": BEAD["tones"]}), 1.1), "knot": lit(lambda t: mats.woods(t, **BEAD), 1.1), "tassel": lit(lambda t: mats.woods(t, **BEAD, ring=9), 1.1), **{k: lit(lambda t: mats.leather(t, **BOOTC, grain=20, gloss=.5), 1.15) for k in ("boot_l", "boot_r")}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 440)), ("head", 1, (0, 6, 662)), ("arm_l", 1, (62, 4, 588)), ("fore_l", 3, (86, 0, 512)), ("arm_r", 1, (-62, 2, 585)), ("fore_r", 5, (-100, -46, 560)), ("leg_l", 0, (62, 10, 150)), ("leg_r", 0, (-62, 10, 150)), ("lamp", 6, (-184, -166, 536)), ("hem_l", 1, (40, 0, 420)), ("hem_r", 1, (-40, 0, 420)), ("tassel", 1, (20, -82, 388))]
