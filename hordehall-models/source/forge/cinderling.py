"""The coal imp, sheet 04. Hundreds of them walk down the hall."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import coal, cracks, bend_weights
SCALE = 1.24 / 716; FAR = 300; TEX = 512
HC, HR = np.array([0, 0, 382.]), np.array([161, 160, 141.])          # head
def fine2(pts): p = np.asarray(pts, float); return p if len(p) < 2 else np.concatenate([np.linspace(a, b, 8, endpoint=False) for a, b in zip(p[:-1], p[1:])] + [p[-1:]])
def on_head(view, pts):
    o = []; pts = fine2(pts)
    for u, r in pts:
        z = 818 - r - HC[2]
        if view == "f": x = u - 295; o.append([x, -HR[1] * math.sqrt(max(.02, 1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2)), z])
        elif view == "b": x = 1238 - u; o.append([x, HR[1] * math.sqrt(max(.02, 1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2)), z])
        else: y = u - 760; o.append([(1 if view == "l" else -1) * HR[0] * math.sqrt(max(.02, 1 - (y / HR[1]) ** 2 - (z / HR[2]) ** 2)), y, z])
    return np.array(o) + HC
BODY = [(52, -62, 62, -58, 58), (62, -92, 92, -86, 86), (82, -116, 116, -107, 107), (120, -127, 127, -118, 118), (160, -120, 120, -113, 113), (205, -100, 100, -93, 93), (245, -80, 80, -74, 74), (272, -62, 62, -58, 58)]
body = bodyform(BODY, seg=18, lo_rows=8, n=2.1, hseg=360)
def on_body(sign, pts, c):
    o = []; pts = fine2(pts)
    for u, r in pts:
        z = 818 - r; x = (u - c) * (1 if sign < 0 else -1); a = np.linspace(0, math.pi, 200) * (-1 if sign < 0 else 1); q = body[0].at(np.full(200, float(z)), a); o.append(q[np.argmin(np.abs(q[:, 0] - x))])
    return np.array(o)
def on_side(sg, pts):
    o = []; pts = fine2(pts)
    for u, r in pts: z = 818 - r; y = u - 760; a = np.linspace(-math.pi / 2, math.pi / 2, 200); a = a if sg > 0 else math.pi - a; q = body[0].at(np.full(200, float(z)), a); o.append(q[np.argmin(np.abs(q[:, 1] - y))])
    return np.array(o)
CR_HEAD = [(on_head("f", [(278, 292), (262, 306), (228, 345)]), 1.5, 1.0), (on_head("f", [(228, 345), (232, 372), (215, 395), (206, 418)]), 1.0, .25), (on_head("f", [(228, 345), (190, 341)]), .9, .2), (on_head("f", [(232, 372), (256, 374)]), .7, .1),
           (on_head("f", [(163, 487), (180, 497), (203, 540), (242, 557)]), .55, .3), (on_head("f", [(180, 497), (184, 484)]), .4, .1),
           (on_head("l", [(800, 300), (803, 345), (832, 400)]), 1.2, 1.05), (on_head("l", [(832, 400), (880, 417)]), .9, .15), (on_head("l", [(832, 400), (765, 432), (748, 470), (704, 508)]), 1.05, .25), (on_head("l", [(912, 462), (862, 512), (838, 540)]), .5, .3),
           (on_head("b", [(1268, 300), (1285, 345), (1335, 392)]), 1.2, 1.1), (on_head("b", [(1335, 392), (1360, 386), (1374, 360)]), .9, .4), (on_head("b", [(1335, 392), (1325, 440), (1283, 460), (1265, 500), (1225, 535)]), 1.1, .3), (on_head("b", [(1325, 440), (1346, 460)]), .7, .1),
           (on_head("r", [(690, 340), (712, 372), (700, 420), (735, 470)]), .8, .2)]
CR_BODY = [(on_body(-1, [(242, 574), (232, 610)], 295), 1.0, 1.1), (on_body(-1, [(207, 611), (232, 610), (262, 646), (302, 672)], 295), .5, 1.35), (on_body(-1, [(302, 672), (358, 652), (383, 608)], 295), 1.3, .6), (on_body(-1, [(302, 672), (296, 700), (282, 725), (287, 754)], 295), 1.4, .8), (on_body(-1, [(358, 652), (378, 664)], 295), .8, .1), (on_body(-1, [(282, 725), (262, 728)], 295), .6, .1),
           (on_body(1, [(1186, 574), (1172, 606)], 1238), 1.0, 1.1), (on_body(1, [(1148, 612), (1172, 606), (1205, 646), (1240, 675)], 1238), .5, 1.35), (on_body(1, [(1240, 675), (1290, 660), (1316, 612)], 1238), 1.3, .6), (on_body(1, [(1240, 675), (1235, 702), (1220, 726), (1230, 754)], 1238), 1.4, .8), (on_body(1, [(1290, 660), (1306, 678)], 1238), .8, .1)]
for sg in (1, -1): CR_BODY += [(on_side(sg, [(806, 700), (830, 722), (823, 752)]), .5, .8)]

# the head is turned, not carved, so its outline stays round; flat on top where the flame stands
_an = np.radians([-80, -62, -44, -26, -8, 10, 28, 45, 58, 67.4]); _k = lambda a: np.cos(a)
head = bodyform([(HC[2] + HR[2] * math.sin(a), -HR[0] * _k(a), HR[0] * _k(a), -HR[1] * _k(a), HR[1] * _k(a)) for a in _an], seg=20, n=2.0, hseg=420); head[0].push(lambda V, N: 2.2 * (noise(V, 40, 3, 2) - .5) * (V[:, 2] < 508)); ZT = HC[2] + HR[2] * math.sin(_an[-1])
def lens(x): return turned([(28, -9), (26, 2), (0, 6)], [0, 5, 0], EY[x], unit((EY[x] - HC) * [1, 1, .6]), (0, 0, 1), seg=12, squash=(1, 1.15), arc=1)
EY = {sg: on_head("f", [(295 + sg * 61, 441)])[0] for sg in (1, -1)}
SH = np.array([86, 0, 236.]); EL = np.array([152, -4, 190.]); HA = np.array([172, -8, 156.])
def arm():
    c = Clay(7).line([(74, 2, 232), (112, 0, 224), (148, -4, 194)], [30, 46, 46], k=16); c.ball((174, -8, 162), (45, 52, 50), rot("y", 24), k=5); return clay(c, 170, 2.4, 1)
def leg():
    c = Clay(12).cap((70, 4, 70), (75, 0, 38), 45, 50); c.box((77, -15, 25), (58, 66, 25), 21, k=16); c.box((77, -20, -60), (90, 90, 60), 0, k=0, cut=True); return clay(c, 140, 2.4, 1)
FL = [(504, -36, 46), (522, -57, 60), (541, -68, 67), (561, -72, 68), (581, -70, 62), (600, -62, 53), (618, -48, 50), (636, -30, 55), (654, -11, 61), (672, 1, 60), (689, 6, 48), (704, 5, 29), (717, -2, 4)]      # an S from the front and from the side
flame = bodyform([(z, a, b, a, b) for z, a, b in FL], seg=11, n=2.0, hseg=200); FP = [((a + b) / 2, (a + b) / 2, z) for z, a, b in FL]
A, G = arm(), leg()
parts = [Part("body", body, "coal", "body", 1.0), Part("head", head, "coal", "head", 1.05),
         Part("arm_l", A, "coal", bend_weights((.75, 0, -.66), (150, -4, 190), 12, "arm_l", "fore_l"), .9), Part("arm_r", mirrored(A), "coal", bend_weights((-.75, 0, -.66), (-150, -4, 190), 12, "arm_r", "fore_r"), .9),
         Part("leg_l", G, "coal", "leg_l", .9), Part("leg_r", mirrored(G), "coal", "leg_r", .9),
         Part("eye_l", lens(1), "eye", "head", 1.3), Part("eye_r", lens(-1), "eye", "head", 1.3),
         Part("flame", flame, "flame", lambda V: [("flame", smooth(640, 570, V[:, 2])), ("tip", smooth(570, 640, V[:, 2]))], .8, noao=True)]
def body_paint(lines):
    def f(t):
        if lines is None: t.ao = .45 + .55 * t.ao; t.near = .4 + .6 * t.near
        c, n = coal(t, ((32, 23, 26), (46, 34, 37), (59, 44, 46), (80, 58, 56)), chip=30, k=.24)
        if lines is CR_HEAD:
            for e in EY.values(): c = mix(c, np.array([250., 92, 10]), smooth(47, 27, np.linalg.norm((t.p - e) * [1, .6, .87], axis=1)) * .85)
            r = np.hypot(t.p[:, 0] - 3, t.p[:, 1]); up = smooth(478, 512, t.p[:, 2]); c = mix(c, np.array([232., 96, 24]), up * .75)
        c, g = cracks(t, c, lines, 6.0) if lines else (c, np.zeros(len(c)))
        if lines is CR_HEAD: g = np.maximum(g, smooth(62, 52, r) * (t.p[:, 2] > 502)); c = mix(c, np.array([255., 170, 40]), smooth(62, 50, r) * (t.p[:, 2] > 502))
        return c, None, 0 * g, g, 0 * g
    return f
def eye_paint(t): d = np.linalg.norm((t.p - EY[1 if t.p[0, 0] > 0 else -1]) * [1, 0, .87], axis=1) / 26; return ramp(d, (0, (255, 206, 44)), (.6, (255, 176, 18)), (.9, (255, 128, 6)), (1.05, (240, 84, 2))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
def flame_paint(t):
    z = (t.p[:, 2] - 508) / 210; ax = np.stack([np.interp(t.p[:, 2], [p[2] for p in FP], [p[0] for p in FP]), 0 * z], 1); a = np.arctan2(t.p[:, 1], t.p[:, 0] - ax[:, 0]); w = noise(np.c_[np.cos(a) * 60, np.sin(a) * 60, t.p[:, 2] * .22], 46, 4, 1) - .5
    c = ramp(z + .30 * w, (0, (255, 244, 140)), (.12, (255, 228, 84)), (.30, (255, 198, 32)), (.56, (255, 160, 12)), (.95, (255, 116, 2))).astype(float); return c, None, 0 * z, 1 + 0 * z, 0 * z
def fist_paint(t):
    """Coal to the wrist, and red hot fists: two lights beside the head when it throws its arms up."""
    c, _, _, g, _ = body_paint(None)(t); q = np.abs(t.p[:, 0]) - 150; d = (q * .62 - (t.p[:, 2] - 192) * .78) / 60 + .55 * (noise(t.p, 26, 7, 2) - .5)      # 0 at the wrist, 1 at the knuckles
    k = smooth(.02, .80, d); d1, d2, idn = __import__("paint").cells(t.p, 24, 5, .9, .2); gap = smooth(.14, .03, d2); hot = k * (.62 + .38 * gap)
    c = mix(c, ramp(hot, (0, (120, 34, 14)), (.3, (206, 62, 8)), (.6, (244, 104, 14)), (.85, (255, 146, 28)), (1, (255, 196, 78))).astype(float), smooth(.02, .30, k)); return c, None, 0 * g, .85 * smooth(.10, .6, k) * (.7 + .3 * gap), 0 * g
PAINT = {"body": body_paint(CR_BODY), "head": body_paint(CR_HEAD), "eye_l": eye_paint, "eye_r": eye_paint, "flame": flame_paint, **{k: body_paint(None) for k in ("leg_l", "leg_r")}, "arm_l": fist_paint, "arm_r": fist_paint}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 110)), ("head", 1, (0, 0, 262)), ("flame", 2, (3, 0, 508)), ("tip", 3, (4, 0, 605)),
         ("arm_l", 1, (84, 0, 234)), ("fore_l", 5, (150, -4, 192)), ("arm_r", 1, (-84, 0, 234)), ("fore_r", 7, (-150, -4, 192)), ("leg_l", 0, (72, 2, 92)), ("leg_r", 0, (-72, 2, 92))]
