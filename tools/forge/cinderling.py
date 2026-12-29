"""The coal imp, sheet 04. Hundreds of them walk down the hall."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import coal, cracks, bend_weights
SCALE = 1.24 / 716; FAR = 300; TEX = 512
HC, HR = np.array([0, 0, 384.]), np.array([160, 158, 134.])          # head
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

def crater(P, d):      # the flat burnt rim the flame stands in
    r = np.hypot(P[:, 0] - 3, P[:, 1]); return np.maximum(d, -(np.maximum(r - 58, (512.0 - P[:, 2]))))
head = Clay(10).ball(HC, HR).also(lambda P, d: d - 1.6 * (noise(P, 46, 3, 2) - .5) * 4); head.also(crater); H, L = clay(head, 430, 3.0, 1)
def lens(x): return turned([(28, -9), (26, 2), (0, 6)], [0, 5, 0], EY[x], unit((EY[x] - HC) * [1, 1, .6]), (0, 0, 1), seg=12, squash=(1, 1.15), arc=1)
EY = {sg: on_head("f", [(295 + sg * 61, 441)])[0] for sg in (1, -1)}
SH = np.array([86, 0, 236.]); EL = np.array([152, -4, 190.]); HA = np.array([172, -8, 156.])
def arm():
    c = Clay(7).line([(74, 2, 232), (112, 0, 224), (148, -4, 194)], [30, 46, 46], k=16); c.ball((174, -8, 162), (45, 52, 50), rot("y", 24), k=5); return clay(c, 170, 2.4, 1)
def leg():
    c = Clay(12).cap((70, 4, 70), (75, 0, 38), 45, 50); c.box((77, -15, 25), (58, 66, 25), 21, k=16); c.box((77, -20, -60), (90, 90, 60), 0, k=0, cut=True); return clay(c, 140, 2.4, 1)
FL = [(506, -34, 46), (530, -58, 62), (556, -70, 68), (580, -69, 66), (604, -60, 50), (628, -40, 50), (652, -10, 65), (678, 4, 60), (700, 6, 38), (717, -1, 5)]      # an S from the front and from the side
flame = bodyform([(z, a, b, a, b) for z, a, b in FL], seg=9, n=2.0, hseg=200); FP = [((a + b) / 2, (a + b) / 2, z) for z, a, b in FL]
A, G = arm(), leg()
parts = [Part("body", body, "coal", "body", 1.0), Part("head", (H, L), "coal", "head", 1.05),
         Part("arm_l", A, "coal", bend_weights((.75, 0, -.66), (150, -4, 190), 12, "arm_l", "fore_l"), .9), Part("arm_r", mirrored(A), "coal", bend_weights((-.75, 0, -.66), (-150, -4, 190), 12, "arm_r", "fore_r"), .9),
         Part("leg_l", G, "coal", "leg_l", .9), Part("leg_r", mirrored(G), "coal", "leg_r", .9),
         Part("eye_l", lens(1), "eye", "head", 1.3), Part("eye_r", lens(-1), "eye", "head", 1.3),
         Part("flame", flame, "flame", lambda V: [("flame", smooth(640, 570, V[:, 2])), ("tip", smooth(570, 640, V[:, 2]))], .8, noao=True)]
def body_paint(lines):
    def f(t):
        if lines is None: t.ao = .45 + .55 * t.ao; t.near = .4 + .6 * t.near
        c, n = coal(t)
        if lines is CR_HEAD:
            for e in EY.values(): c = mix(c, np.array([250., 92, 10]), smooth(47, 27, np.linalg.norm((t.p - e) * [1, .6, .87], axis=1)) * .85)
            r = np.hypot(t.p[:, 0] - 3, t.p[:, 1]); up = smooth(485, 512, t.p[:, 2]); c = mix(c, np.array([232., 96, 24]), up * .75)
        c, g = cracks(t, c, lines, 6.0) if lines else (c, np.zeros(len(c)))
        if lines is CR_HEAD: g = np.maximum(g, smooth(62, 52, r) * (t.p[:, 2] > 490)); c = mix(c, np.array([255., 170, 40]), smooth(62, 50, r) * (t.p[:, 2] > 490))
        return c, None, 0 * g, g, 0 * g
    return f
def eye_paint(t): d = np.linalg.norm((t.p - EY[1 if t.p[0, 0] > 0 else -1]) * [1, 0, .87], axis=1) / 26; return ramp(d, (0, (255, 206, 44)), (.6, (255, 176, 18)), (.9, (255, 128, 6)), (1.05, (240, 84, 2))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
def flame_paint(t):
    z = (t.p[:, 2] - 508) / 210; ax = np.stack([np.interp(t.p[:, 2], [p[2] for p in FP], [p[0] for p in FP]), 0 * z], 1); a = np.arctan2(t.p[:, 1], t.p[:, 0] - ax[:, 0]); w = noise(np.c_[np.cos(a) * 60, np.sin(a) * 60, t.p[:, 2] * .35], 30, 4, 2) - .5
    c = ramp(z + .55 * w, (0, (255, 246, 130)), (.18, (255, 232, 78)), (.40, (255, 196, 32)), (.62, (255, 158, 12)), (1, (255, 122, 2))).astype(float); return c, None, 0 * z, 1 + 0 * z, 0 * z
PAINT = {"body": body_paint(CR_BODY), "head": body_paint(CR_HEAD), "eye_l": eye_paint, "eye_r": eye_paint, "flame": flame_paint, **{k: body_paint(None) for k in ("arm_l", "arm_r", "leg_l", "leg_r")}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 110)), ("head", 1, (0, 0, 262)), ("flame", 2, (3, 0, 508)), ("tip", 3, (4, 0, 605)),
         ("arm_l", 1, (84, 0, 234)), ("fore_l", 5, (150, -4, 192)), ("arm_r", 1, (-84, 0, 234)), ("fore_r", 7, (-150, -4, 192)), ("leg_l", 0, (72, 2, 92)), ("leg_r", 0, (-72, 2, 92))]
