"""The Candlemaker, sheet 11. First boss: a walking wax furnace with a ladle."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 6.71 / 682; FAR = 2500; TEX = 2048; GLOSS = 1024; F = -math.pi / 2
B0 = [(112, -150, 150, -128, 118), (150, -166, 166, -142, 132), (220, -182, 182, -158, 148), (300, -184, 184, -160, 150), (380, -170, 170, -146, 136), (440, -140, 140, -116, 106), (462, -120, 120, -98, 88)]
body = bodyform(B0, seg=26, lo_rows=9, n=2.1, hseg=520)
hoopA = hoop(body, 262, 298, 9, 26, r=4); hoopB = hoop(body, 128, 166, 10, 26, r=4)
def studs(z, angs, r=8, o=9): return [rivet(*on(body, z, a, o - 1), r, r * .6, seg=6) for a in angs]
rv = group(studs(280, np.linspace(-.35, math.pi + .35, 9)) + studs(147, np.linspace(-.45, math.pi + .45, 10), 8, 10))
NY = -14; collar = turned([(92, 440), (146, 446), (150, 456), (150, 474), (144, 486), (92, 492)], [0, 4, 4, 4, 6, 0], (0, NY, 0), seg=26, squash=(1, .84), arc=1); crv = group([rivet((150 * math.cos(a), NY + 126 * math.sin(a), 466), (math.cos(a), math.sin(a), 0), 7, 5, seg=6) for a in np.linspace(0, math.tau, 11, endpoint=False) + .24])
HY = -14; neck = turned([(60, 484), (86, 486), (86, 498), (76, 504), (76, 510), (73, 512), (75, 566), (80, 570), (80, 584), (72, 588), (0, 588)], [0, 4, 4, 3, 2, 2, 2, 3, 4, 4, 0], (0, HY, 0), seg=20, arc=1)
EP = np.array([0, HY - 74, 524.]); ED = unit(np.array([0, -1, .02])); port = turned([(27, -14), (27, 6), (31, 13), (38, 10), (40, 0), (40, -14)], [0, 3, 4, 5, 4, 0], EP, ED, seg=18, arc=1, ring=False); eye = turned([(29, -4), (27, 4), (18, 8), (0, 10)], [0, 3, 6, 0], EP, ED, seg=16, arc=1)
CN = [(-math.pi / 2, 0, 34, 26, 40), (-math.pi / 2 - .75, 0, 27, 21, 30), (-math.pi / 2 + .75, 0, 27, 21, 30), (-math.pi / 2 - 1.45, 0, 20, 16, 24), (-math.pi / 2 + 1.45, 0, 20, 16, 24), (math.pi / 2, 0, 34, 26, 40), (math.pi / 2 + .8, 0, 27, 21, 30), (math.pi / 2 - .8, 0, 27, 21, 30)]
sticks, wicks, FL = [], [], []
for a, _, h, r, fh in CN:
    x, y = 60 * math.cos(a), HY + 58 * math.sin(a); z = 584; d = unit(np.array([x * .12, (y - HY) * .12, 60])); o = np.array([x, y, z]); sticks.append(turned([(r * .95, -6), (r, h * .8), (r * .86, h), (r * .5, h - 2), (0, h - 5)], [0, 4, 4, 2, 0], o, d, seg=10, arc=0)); wicks.append(limb([o + d * (h - 6), o + d * (h + 9)], [2.4, 2], lo=2, seg=4, round_=(False, False))); q = o + d * (h + 5); FL.append((*q, fh))
crown = [flame((x, y, z), h, h * .33, 8, .2) for x, y, z, h in FL]; flames = group(crown)
rng = np.random.default_rng(12); DR = [(a, l, w) for a, l, w in zip(np.linspace(-math.pi, math.pi, 17, endpoint=False), rng.uniform(4, 44, 17), rng.uniform(8, 11, 17))]; DR = [(a, l if abs(a - F) > .5 else 6, w * .82) for a, l, w in DR]; waxtop = wax_cape((52, 52), (78, 77), DR, 8, 8, 500, 594, 580, HY, step=1.8)
# the furnace door: an arched window with molten wax behind it
WY = -150; ARC = [(88 * math.cos(a), 88 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
def front(x, z, o): q = body[0].at(np.full(240, float(z)), np.linspace(-math.pi, 0, 240)); i = np.argmin(np.abs(q[:, 0] - x)); return np.array([x, q[i, 1] - o, z])
wf = sweep([front(x, 336 + y * .98, 2) for x, y in ARC], [(-12, -10), (12, -10), (12, 10), (-12, 10)], 5, (0, -1, .12), lo=15, arc=1); sill = sweep([front(x, 329, 4) for x in (-108, -54, 0, 54, 108)], [(-12, -11), (12, -11), (12, 11), (-12, 11)], 5, (0, -1, 0), lo=5, arc=1)
wr = group([rivet(front(88 * math.cos(a), 336 + 86 * math.sin(a), 11), (0, -1, .1), 6, 5, seg=6) for a in np.linspace(.25, math.pi - .25, 7)])
def pane(u, v):
    x = (u - .5) * 2 * 82; h = np.sqrt(np.maximum(82 ** 2 - x ** 2, 0)) * .98; z = 334 + h * v; q = np.array([front(a, b, 0) for a, b in zip(x.ravel(), z.ravel())]).reshape(x.shape + (3,)); q[..., 1] -= .5; return q
glow = shell(pane, 13, 6, 3, (60, 40)); boil = group([turned([(r, -2), (r * .8, r * .55), (0, r * .8)], [0, r * .4, 0], front(x, z, 1), (0, -1, .5), seg=8, arc=0) for x, z, r in ((-52, 372, 14), (-20, 378, 17), (16, 374, 15), (48, 370, 13))])
tapY = front(0, 290, 0)[1]; tap = group([turned([(26, -6), (30, 2), (28, 12), (18, 16), (0, 16)], [0, 4, 4, 3, 0], (0, tapY + 2, 268), (0, -1, 0), seg=14, arc=1), limb([(0, tapY - 6, 270), (0, tapY - 34, 270), (0, tapY - 40, 250), (0, tapY - 40, 222)], [15, 17, 17, 15], lo=7, seg=10, round_=(False, False)), ring(16, 9, 4, (0, tapY - 40, 224), (0, 0, 1), 11), turned([(7, 280), (7, 300), (0, 300)], [0, 2, 0], (0, tapY - 34, 0), seg=8, arc=0), limb([(-34, tapY - 34, 304), (-14, tapY - 34, 304), (14, tapY - 34, 304), (34, tapY - 34, 304)], [11, 8, 8, 11], lo=5, seg=8)])
hem = lambda a: 10 * np.cos((a - F) * 2) + 3 * np.sin(a * 9); AR = [(104, -164, 164, -176, 150), (180, -176, 176, -176, 150), (262, -190, 190, -170, 158), (300, -190, 190, -164, 158)]
apron = drape(AR, hem, 18, 7, 9, lambda v: F - 1.02 - .0 * v, lambda v: F + 1.02 + .0 * v, lambda a, z: .02 * np.sin(a * 8) * smooth(280, 120, z) + 0 * a)
def strap(pts, w, th, lo): c = np.array([0, 0, 330.]); return sweep(pts, [(-w, -th), (w, -th), (w, th), (-w, th)], 4, lambda p: unit((p - c) * [.35, 1, .9]), lo=lo, arc=0)
bibs = group([strap([on(body, 292, F + s * .80, 14)[0], on(body, 350, F + s * .72, 9)[0], on(body, 410, F + s * .66, 8)[0], np.array([s * 82, -108, 452])], 20, 5, 6) for s in (1, -1)] + [strap([np.array([s * 84, 78, 456]), on(body, 420, -F - s * .60, 8)[0], on(body, 360, -F - s * .60, 9)[0], on(body, 300, -F - s * .58, 9)[0], on(body, 246, -F - s * .58, 16)[0]], 20, 5, 7) for s in (1, -1)])
bkl = []
for z, a in ((288, F - .80), (288, F + .80), (268, -F - .58), (268, -F + .58)):
    p, n = on(body, z, a, 24); t = np.cross(n, [0, 0, 1]); t /= np.linalg.norm(t); up = np.cross(t, n) * -1; bkl += [rivet(p, n, 14, 9, seg=8), sweep([p + t * 24 * i + np.array([0, 0, 1.]) * j for i, j in ((-1, -4), (1, -4), (1, 42), (-1, 42))], [(-5, -5), (5, -5), (5, 5), (-5, 5)], 3, n, closed=True, smooth_=False, arc=0)]
bkl = group(bkl); shl = group([torus(27, 8, (s * 176, 40, 414), (s * .55, .75, .2), 12, sq=(1.25, .8)) for s in (1, -1)] + [turned([(24, -8), (22, 5), (0, 9)], [0, 4, 0], (s * 146, 26, 432), (s * .8, .2, .6), seg=8, arc=0) for s in (1, -1)]); plug = group([turned([(36, -4), (36, 5), (30, 9), (24, 6), (0, 9)], [0, 3, 3, 3, 0], *on(body, 150, math.pi / 2, 10), seg=14, arc=0)] + [rivet(on(body, 150, math.pi / 2, 17)[0] + np.array([28 * math.cos(a), 0, 28 * math.sin(a)]), (0, 1, 0), 4.5, 4, seg=5) for a in np.arange(4) * math.pi / 2])
def armL(): return clay(Clay(16).line([(150, 6, 404), (198, 2, 372), (222, -6, 310)], [54, 52, 44]).cap((224, -10, 292), (226, -16, 252), 42, 40), 260, 2.8, 1)
def handL():
    c = Clay(8).cap((226, -18, 262), (228, -24, 214), 38, 40)
    for i in range(4): c.line([(236, -62 + i * 24, 196), (242, -68 + i * 24, 170), (226, -66 + i * 22, 150 + (i == 3) * 10)], [15.5, 15, 12], k=5)
    c.line([(206, -56, 222), (192, -66, 196), (194, -66, 176)], [14, 13, 10], k=6); return clay(c, 380, 2.2, 1)
def brace(at, d): return group([turned([(40, -24), (58, -24), (62, -16), (62, 16), (58, 24), (40, 24)], [0, 4, 5, 5, 4, 0], at, d, seg=18, arc=0)] + [rivet(np.array(at) + frame(d, (0, 1, 0)) @ [61 * math.cos(a), 61 * math.sin(a), 0], frame(d, (0, 1, 0)) @ [math.cos(a), math.sin(a), 0], 7, 5, seg=6) for a in np.arange(8) * math.tau / 8 + .2])
BL = brace((222, -8, 296), (.12, -.12, -1))
LX, LY = -210, -178
def armR(): return clay(Clay(16).line([(-150, 2, 404), (-210, -14, 370), (-224, -84, 344)], [54, 52, 44]).cap((-222, -100, 346), (-216, -138, 352), 40, 36), 260, 2.8, 1)
BR_ = brace((-223, -92, 346), (.06, -1, .12))
def handR():
    c = Clay(8).cap((-216, -128, 350), (LX - 2, LY + 26, 356), 35, 36)
    for i in range(4): c.line([(LX - 34, LY + 18, 394 - i * 25), (LX - 14, LY - 32, 394 - i * 25), (LX + 26, LY - 20, 391 - i * 25)], [16, 16.5, 14], k=5)
    c.line([(LX + 8, LY + 38, 384), (LX + 32, LY + 20, 404)], [17, 14], k=6); return clay(c, 380, 2.2, 1)
bd = unit(np.array([.20, -.42, .88])); BC = np.array([LX - 2, LY + 2, 616.])
ladle = group([turned([(0, 188), (14, 188), (20, 194), (20, 206), (14, 212), (13, 430), (21, 434), (21, 446), (13, 452), (13, 520), (18, 540), (24, 548), (24, 556), (0, 558)], [0, 4, 4, 4, 2, 2, 3, 3, 3, 2, 6, 3, 2, 0], (LX, LY, 0), seg=12, arc=0), torus(27, 9, (LX, LY, 162), (0, 1, 0), 14, (0, 0, 1)), turned([(0, -72), (36, -65), (62, -38), (73, 4), (74, 14), (66, 16), (62, 4), (48, -26), (0, -44)], [0, 14, 22, 12, 2, 3, 8, 16, 0], BC, bd, seg=20, arc=1)])
def pool():
    c = Clay(8); R = frame(bd, (0, 1, 0)); c.ball(BC - bd * 4, (64, 64, 9), R); e = R @ unit(np.array([.75, -.66, 0])); c.line([BC + e * 52 + bd * 6, BC + e * 72 + bd * 15, BC + e * 82 + bd * 4, BC + e * 82 + np.array([0, 0, -34]), BC + e * 80 + np.array([0, 0, -74])], [16, 15, 13, 9, 7], k=9); c.ball(BC + e * 80 + np.array([0, 0, -88]), (10, 10, 13), k=8); c.line([BC + e * 48 + R @ [20, 14, 8], BC + e * 70 + R @ [22, 16, 14], BC + e * 78 + R @ [24, 18, -20]], [12, 12, 7], k=8); return clay(c, 320, 2, 1)
LF = [(*(BC + frame(bd, (0, 1, 0)) @ [x, y, 4]), h) for x, y, h in ((-28, 10, 32), (0, 18, 40), (26, 2, 32))]; lfl = group([flame(q[:3], q[3], q[3] * .30, 7, .1) for q in LF])
leg = group([turned([(52, 66), (56, 74), (60, 110), (62, 150), (0, 156)], [0, 2, 6, 8, 0], (92, 0, 0), seg=16, arc=0)]); shoe = group([turned([(0, 0), (76, 0), (78, 6), (78, 20), (74, 26), (68, 28), (70, 32), (72, 56), (66, 63), (50, 66)], [0, 4, 4, 5, 3, 2, 3, 5, 5, 0], (92, -8, 0), seg=20, arc=1)] + [rivet((92 + 71 * math.cos(a), -8 + 71 * math.sin(a), 44), (math.cos(a), math.sin(a), 0), 6.5, 5, seg=6) for a in np.arange(9) * math.tau / 9 + .1])
# menace: a heavy iron lid that cuts down over the eye, and iron teeth in the furnace mouth
def lidp(x, z, o): return np.array([x, EP[1] - 9 - o + .0055 * x * x, z + 9])
lid = group([sweep([lidp(-50, 560, 0), lidp(-26, 549, 4), lidp(0, 538, 7), lidp(26, 549, 4), lidp(50, 560, 0)], [(-11, -9), (11, -9), (11, 9), (-11, 9)], 5, (0, -1, .25), lo=5, arc=1)] + [rivet(lidp(x, 560, 9), (0, -1, .2), 6, 5, seg=6) for x in (-38, 38)])
def tooth(x, z, h, w, d): p = front(x, z, 3); return turned([(w, 0), (w * .9, h * .25), (w * .45, h * .72), (0, h)], [0, 3, 4, 0], p, unit(np.array([0, -.05 if d > 0 else -.42, d])), seg=6, arc=0)
teeth = group([tooth(x, 337 + math.sqrt(max(0, 84 ** 2 - x * x)) * .98, h, 14, -1) for x, h in ((-54, 32), (-28, 38), (0, 42), (28, 38), (54, 32))] + [tooth(x, 334, h, 13, 1) for x, h in ((-64, 24), (-39, 33), (-13, 37), (13, 37), (39, 33), (64, 24))])
def aw(V): k = smooth(150, 290, V[:, 2]); return [("body", k), ("apron", 1 - k)]
def bw(V): k = smooth(255, 425, V[:, 2]); return [("body", 1 - k), ("chest", k)]      # the kettle gives in the middle: his shoulders come after his hips
DE = frame(bd, (0, 1, 0)) @ unit(np.array([.75, -.66, 0])); DP = BC + DE * 82 + bd * 2      # where the wax runs over the rim
def drw(V): k = smooth(8, 34, DP[2] - V[:, 2]) * (np.linalg.norm((V - DP)[:, :2], axis=1) < 34); return [("ladle", 1 - k), ("drip", k)]
AL, HL, AR_, HR, PL = armL(), handL(), armR(), handR(), pool()
parts = [Part("body", body, "iron", bw, 1), Part("hoops", group([hoopA, hoopB]), "bronze", bw, .95), Part("rv", rv, "stud", bw, .8), Part("collar", collar, "bronze", bw, 1), Part("crv", crv, "stud", bw, .8), Part("neck", neck, "iron", "head", 1.1), Part("port", port, "bronze", "head", 1.2), Part("eye", eye, "glow", "head", 1.2), Part("lid", lid, "iron", "head", 1.1), Part("teeth", teeth, "iron", bw, 1.1), Part("sticks", group(sticks), "wax", "head", 1), Part("wicks", group(wicks), "dark", "head", .5), Part("flames", flames, "flame", "crown", 1, noao=True), Part("waxtop", waxtop, "wax", "head", 1),
         Part("wf", wf, "bronze", bw, 1), Part("sill", sill, "bronze", bw, 1), Part("wr", wr, "stud", bw, .8), Part("glow", glow, "glow", bw, 1.1, noao=True, sheet=70), Part("boil", boil, "glow", bw, 1, noao=True), Part("tap", tap, "brass", bw, 1), Part("apron", apron, "leather", aw, 1, sheet=70), Part("bibs", bibs, "strap", bw, .9), Part("bkl", bkl, "brass", bw, .9), Part("shl", shl, "brass", bw, .9), Part("plug", plug, "bronze", bw, .9),
         Part("arm_l", AL, "iron", bend_weights((.35, -.1, -.93), (206, 0, 352), 26, "arm_l", "fore_l"), 1), Part("brace_l", BL, "bronze", "fore_l", .95), Part("hand_l", HL, "iron", "fore_l", 1.1), Part("arm_r", AR_, "iron", bend_weights((-.3, -.95, -.2), (-212, -20, 368), 26, "arm_r", "fore_r"), 1), Part("brace_r", BR_, "bronze", "fore_r", .95), Part("hand_r", HR, "iron", "fore_r", 1.1),
         Part("ladle", ladle, "copper", "ladle", 1), Part("pool", PL, "molten", drw, 1), Part("lfl", lfl, "flame", "ladle", 1, noao=True), *[Part(n + s, q if s == "l" else mirrored(q), m, "leg_" + s, .95) for s in "lr" for n, q, m in (("leg_", leg, "iron"), ("shoe_", shoe, "bronze"))]]
# painted against the red light of the fight: cool iron, pale brass, dark leather, cream wax. Only the eye and the furnace are hot
IRN = lambda t: iron(t, [(9, 11, 18), (27, 34, 48), (52, 65, 86), (112, 134, 160)], (186, 214, 240), (8, 9, 14), plate=60, gloss=.55, rust=.0)
BRZ = lambda t: iron(t, [(56, 38, 16), (124, 92, 42), (188, 152, 82), (242, 216, 148)], (255, 244, 204), (30, 18, 8), plate=60, gloss=.95, rust=.06)
BRS = lambda t: iron(t, [(78, 56, 20), (164, 130, 58), (226, 194, 112), (255, 240, 184)], (255, 252, 226), (38, 24, 8), plate=60, gloss=1.1, rust=.03)
STP = lambda t: heavy(t, [(20, 13, 14), (48, 34, 32), (78, 58, 52), (122, 96, 84)], (170, 140, 122), (8, 6, 7))
WX = lambda t: wax(t, [(142, 112, 84), (214, 188, 150), (250, 236, 206), (255, 252, 238)], (250, 190, 110), (110, 80, 60), soft=.3)
WXY = lambda t: wax(t, [(160, 70, 12), (222, 130, 36), (250, 186, 82), (255, 226, 142)], (250, 130, 20), (140, 60, 12), soft=.3)
def warm(fn, c0, r, col=(255, 140, 30), k=.6):      # firelight thrown on what stands near a glow
    c0 = np.asarray(c0, float)
    def f(t): c, a, g, e, m = fn(t); v = c0 - t.p; d = np.linalg.norm(v, axis=1); w = np.exp(-(d / r) ** 2) * np.clip(.45 + .55 * (t.n * v).sum(1) / np.maximum(d, 1e-6), 0, 1) * k; return c * (1 - w * .3)[:, None] + np.asarray(col, float) * w[:, None], a, g, e, m
    return f
def lit(fn, k):      # a little light of its own, so the red of the fight does not swallow the color
    def f(t): c, a, g, e, m = fn(t); return c, a, g, np.maximum(e, k * .9), m
    return f
def glowp(t):
    z = (t.p[:, 2] - 336) / 86; w = noise(t.p, 26, 5, 2) - .5; lvl = .40 + .05 * np.sin(t.p[:, 0] / 13) + .04 * np.sin(t.p[:, 0] / 6.1 + 1); wet = smooth(lvl + .02, lvl - .02, z); a = ramp(z + .3 * w, (.35, (214, 96, 12)), (.65, (170, 62, 8)), (1, (104, 32, 6))).astype(float); b = ramp(z + .25 * w, (0, (250, 146, 14)), (.25, (255, 178, 34)), (.42, (255, 210, 78))).astype(float); c = mix(a, b, wet); c = mix(c, np.array([255., 246, 170]), smooth(.035, .0, np.abs(z - lvl)) * .8)
    for x, zz, r in ((-34, .62, 3.2), (8, .72, 2.6), (30, .60, 3), (-6, .84, 2.2)): c = mix(c, np.array([255., 214, 90]), smooth(r + .8, r - .6, np.hypot(t.p[:, 0] - x, t.p[:, 2] - 336 - zz * 86)))
    return c, None, 0 * z, np.maximum(wet, .7), 0 * z
def eyep(t): d = np.linalg.norm(np.cross(t.p - EP, ED), axis=1) / 28; return ramp(d, (0, (255, 244, 150)), (.45, (255, 218, 74)), (.85, (255, 172, 22)), (1.05, (240, 112, 6))).astype(float), None, 0 * d, .78 + 0 * d, 0 * d
def apronp(t):
    c, *r = STP(t); a = np.arctan2(t.p[:, 1] + 10, t.p[:, 0]) - F; z = t.p[:, 2]; zb = 104 - hem(a + F); edge = np.minimum(z - zb, np.where(z < 268, (1.02 - np.abs(a)) * 175, 1e3)); ln = smooth(3.4, 2.2, np.abs(edge - 15)); s = np.where(z - zb < 18, a * 175, z); dash = smooth(.30, .36, np.abs((s / 30) % 1 - .5) * -1 + .66) ; c = mix(c, c * .55, smooth(5.5, 3, np.abs(edge - 15)) * .5); c = mix(c, np.array([252., 232, 190]) * (.6 + .5 * sun(t.n))[:, None], ln * dash)
    w = np.zeros(len(z))
    for x, zz, h, q in ((94, 200, 46, 9), (94, 182, 22, 16), (60, 166, 12, 7), (98, 160, 20, 8)): w = np.maximum(w, smooth(1.12, .92, np.hypot((t.p[:, 0] - x) / q, (z - zz) / h)))
    w = w * (t.p[:, 1] < -60); c = mix(c, c * .5, smooth(0, .3, w) * (1 - w)); r[2] = r[2] * (1 - w) + .6 * w; return (mix(c, WXY(t)[0], w), *r)
def molten(t): c, *r = WXY(t); z = noise(t.p, 24, 8, 2); g = ramp(z, (0, (255, 150, 16)), (.5, (255, 192, 50)), (1, (255, 234, 120))).astype(float); return mix(c, g, .72), r[0], r[1], .75 + 0 * z, r[3]
def ladlep(t):      # iron staff and bowl, brass rings
    a, b = IRN(t), BRS(t); z = t.p[:, 2]; k = np.maximum(np.maximum(smooth(196, 190, z), smooth(9, 6, np.abs(z - 200)) ), np.maximum(smooth(10, 7, np.abs(z - 440)), smooth(14, 10, np.abs(z - 551))))
    h = (t.p - BC) @ bd; k = np.maximum(k, smooth(4, 7, h) * (z > 565)); m = k[:, None]
    return tuple(x if x is None or callable(x) else (x * (1 - (m if np.ndim(x) == 2 else k)) + y * (m if np.ndim(x) == 2 else k)) for x, y in zip(a, b))
GL = np.array([0, -190, 370.]); body_ = warm(IRN, GL, 120, k=.5)
PAINT = {"body": body_, "hoops": BRZ, "rv": BRS, "collar": warm(BRZ, (0, -150, 440), 90, k=.25), "crv": BRS, "neck": warm(warm(IRN, EP + ED * 14, 62, k=.6), (0, HY, 640), 90, k=.5), "port": warm(BRZ, EP + ED * 6, 40, k=.55), "eye": eyep, "lid": warm(IRN, EP + ED * 14, 50, k=.35), "teeth": lambda t: iron(t, [(4, 4, 8), (11, 12, 18), (24, 27, 36), (62, 70, 84)], (96, 108, 126), (4, 4, 6), plate=60, gloss=.4, rust=.0), "sticks": lit(warm(WX, (0, HY, 660), 90, (255, 214, 130), .25), .42), "wicks": lambda t: heavy(t, [(30, 16, 8), (60, 34, 18), (90, 54, 30), (130, 84, 50)]), "flames": many_flames(FL), "waxtop": lit(WX, .42), "wf": warm(BRZ, GL + [0, 0, 0], 100, k=.55), "sill": warm(BRZ, GL, 90, k=.5), "wr": BRS, "glow": glowp, "boil": lambda t: (ramp(noise(t.p, 12, 3, 1), (0, (255, 176, 34)), (1, (255, 216, 92))).astype(float), None, 0 * t.ao, .76 + 0 * t.ao, 0 * t.ao), "tap": BRS, "apron": apronp, "bibs": STP, "bkl": BRS, "shl": BRS, "plug": BRZ,
         **{k: IRN for k in ("arm_l", "hand_l", "arm_r", "hand_r", "leg_l", "leg_r")}, **{k: BRZ for k in ("brace_l", "brace_r", "shoe_l", "shoe_r")}, "ladle": warm(ladlep, BC + bd * 26, 74, k=.6), "pool": molten, "lfl": many_flames(LF)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 190)), ("chest", 1, (0, 0, 330)), ("head", 2, (0, HY, 486)), ("crown", 3, (0, HY, 610)), ("arm_l", 2, (146, 4, 406)), ("fore_l", 5, (206, 0, 352)), ("arm_r", 2, (-146, 0, 406)), ("fore_r", 7, (-212, -20, 368)), ("leg_l", 0, (92, 0, 150)), ("leg_r", 0, (-92, 0, 150)), ("ladle", 0, (LX, LY, 356)), ("apron", 1, (0, -150, 285)), ("drip", 11, tuple(DP))]
for k_ in ("hoops", "collar", "port", "wf", "sill", "plug", "brace_l", "brace_r", "shoe_l", "shoe_r", "rv", "crv", "wr", "tap", "bkl", "shl"): PAINT[k_] = lit(PAINT[k_], .26)
