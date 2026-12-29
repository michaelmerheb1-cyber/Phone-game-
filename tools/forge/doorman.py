"""The wax door bearer, sheet 08. Walks behind its door."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
import mats
SCALE = 1.8 / 752; FAR = 760; TEX = 1024
DY, DH = -162, 38
def door_sdf(P, d):
    x, y, z = P.T; q = np.maximum(np.abs(x) - 183, np.where(z > 570, np.hypot(x, z - 570) - 183, -1e3)); q = np.where(z > 570, np.hypot(x, z - 570) - 183, np.abs(x) - 183); e = np.maximum(q, 102 - z); g = -e; r = 10
    a, b = e + r, np.abs(y - DY) - DH + r; o = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    frame = (g < 26) & (z > 585); face = np.where(frame, 7.0, 0.0); o = np.maximum(o, np.abs(y - DY) - DH + 7 - face)
    for s in (-126, -46, 50, 122): o = np.maximum(o, -(np.hypot(x - s - 1.5 * np.sin(z / 60 + s), np.minimum(np.abs(y - (DY - DH + 5)), np.abs(y - (DY + DH - 5))) * .7) - 4.5) if True else o)
    slot = np.maximum(np.abs(x - 1) - 71, np.abs(z - 502) - 25); return np.maximum(o, -np.maximum(slot, y - (DY - DH + 44)))
c = Clay(0).box((0, DY, 426), (186, DH + 4, 330), 1); c.also(door_sdf); door = clay(c, 420, 2.7, 0)
def iband(z, arch): return sweep([(-203, DY, z), (-100, DY, z + arch * .72), (0, DY, z + arch), (100, DY, z + arch * .72), (203, DY, z)], [(-DH - 10, -28), (DH + 10, -28), (DH + 10, 28), (-DH - 10, 28)], 7, (0, 0, 1), lo=5 if arch else 2, arc=1)
bands = group([iband(570, 16), iband(206, 0)]); Fy = DY - DH - 10
bolts = group([rivet((x, Fy, z), (0, -1, 0), 17, 13, seg=7) for z in (588, 207) for x in (-132, 2, 131)] + [rivet((s * 203, DY, z), (s, 0, 0), 14, 13, seg=6) for z in (572, 206) for s in (1, -1)])
frame_ = sweep([(-80, Fy + 6, 456), (88, Fy + 6, 456), (88, Fy + 6, 540), (-80, Fy + 6, 540)], [(-9, -7), (9, -7), (9, 7), (-9, 7)], 4, (0, -1, 0), closed=True, smooth_=False, arc=0)
fb = group([rivet((x, Fy, z), (0, -1, 0), 6, 5, seg=5) for x in (-76, 84) for z in (460, 536)])
eyes = group([turned([(15, -3), (13, 3), (0, 5)], [0, 3, 0], (x, DY - 12, 500), (0, -1, 0), (0, 0, 1), seg=8, squash=(1, .86), arc=0) for x in (-34, 36)])
hand = group([both(block((14, 60, 150), 8, (s * 190, DY + 30, 392)), lambda m: None) for s in (1, -1)])
def dwax(s):
    c = Clay(10); A = [(1.98, 26), (2.16, 28), (2.36, 27), (2.52, 18)] if s < 0 else [(.98, 27), (.78, 27), (.62, 20), (1.13, 22)]
    p = [(183 * math.cos(a) , DY, 570 + 178 * math.sin(a)) for a, r in A]
    for q, (a, r) in zip(p, A): c.box(q, (r * 1.1, DH + 7, 15), 13, rot("y", 90 - math.degrees(a)), k=16)
    for x, z0, z1, r in ([(-88, 725, 668, 10), (-122, 700, 672, 8), (-60, 742, 706, 8)] if s < 0 else [(102, 710, 660, 10), (78, 730, 694, 8), (124, 690, 672, 8)]):
        for sy, l in ((-1, 0), (1, 8)): c.cap((x, DY + sy * (DH + 1), z0), (x + 2, DY + sy * (DH + 1), z1 - l), r * .8, r, k=7)
    return clay(c, 170, 2.4, 1)
def head():
    c = Clay(16).ball((0, -4, 532), (108, 104, 92)); rng = np.random.default_rng(3)
    for i in range(20): a = rng.uniform(0, math.tau); z = rng.uniform(462, 555); k = math.sqrt(max(.1, 1 - ((z - 532) / 92) ** 2)); c.ball((104 * k * math.cos(a), -4 + 100 * k * math.sin(a), z), rng.uniform(16, 27), k=10)
    return clay(c, 330, 2.8, 1)
CD = [(a, l, w) for a, l, w in [(-2.7, 36, 15), (-2.2, 62, 14), (-1.75, 30, 15), (-1.2, 48, 14), (-.7, 26, 15), (-.2, 66, 15), (.3, 34, 14), (.75, 60, 14), (1.2, 28, 15), (1.6, 76, 15), (2.05, 36, 14), (2.5, 62, 14), (3.0, 40, 15)]]
cap = wax_cape((40, 40), (98, 94), CD, 15, 15, 330, 612, 586, -4, extra=lambda c: c.cap((0, -4, 610), (0, 0, 622), 40, 16, k=20))
CO = [(138, -186, 186, -126, 150), (200, -170, 170, -120, 138), (262, -152, 152, -112, 124), (290, -148, 148, -110, 120), (360, -146, 146, -106, 118), (420, -136, 136, -98, 112), (458, -112, 112, -84, 98), (476, -92, 92, -70, 84)]
coat = bodyform(CO, seg=16, lo_rows=7, n=2.4, hseg=420); hemring = turned([(162, 134), (187, 130), (188, 148), (172, 152)], [0, 5, 5, 0], (0, 12, 0), squash=(1, .74), seg=16, arc=0)
belt = turned([(140, 268), (156, 266), (157, 306), (140, 306)], [0, 5, 5, 0], (0, 8, 0), squash=(1, .78), seg=16, arc=0); collar = turned([(88, 446), (128, 452), (124, 470), (96, 480)], [0, 8, 6, 0], (0, 6, 0), squash=(1, .84), seg=14, arc=1)
bb = group([rivet((156 * math.cos(a), 8 + 122 * math.sin(a), 286), (math.cos(a), math.sin(a), 0), 12, 8, seg=6) for a in (.05, .65, 1.55, 2.5, 3.1)])
def arm():
    c = Clay(14).line([(168, 24, 384), (196, -20, 344), (204, -72, 338), (206, -112, 348)], [46, 52, 47, 40]); c.ball((210, 6, 318), 28, k=12).ball((216, -40, 306), 24, k=12).ball((176, 0, 388), 34)
    for i in range(4): c.line([(222, -128, 398 - i * 27), (208, -164, 396 - i * 27), (186, -172, 394 - i * 27)], [16, 16, 13], k=5)
    c.line([(196, -110, 398), (180, -124, 418)], [15, 12], k=6); return clay(c, 380, 2.5, 1)
sleeve = clay(Clay(12).line([(110, 14, 436), (150, 20, 420), (178, 8, 380)], [48, 58, 60]).cap((176, 6, 372), (206, -26, 330), 48, 60, k=4, cut=True), 200, 2.6, 1); cuff = sweep([(178 + 56 * (math.cos(a) * .80), 6 + 62 * math.sin(a), 380 + 40 * math.cos(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)], [(-9, -9), (9, -9), (9, 9), (-9, 9)], 6, (.6, -.3, -.7), closed=True, lo=12, arc=0)
def leg():
    c = Clay(14).cap((92, 24, 160), (92, 22, 90), 54, 58); c.box((94, -14, 34), (76, 94, 36), 30, k=20); c.line([(60, -34, 104), (58, -42, 70)], [15, 13], k=8); c.line([(110, -36, 106), (112, -44, 78)], [15, 12], k=8); c.line([(146, 20, 106), (150, 18, 72)], [15, 14], k=8)
    for a in np.linspace(0, math.tau, 9, endpoint=False): c.ball((92 + 50 * math.cos(a), 22 + 48 * math.sin(a), 104), 17, k=10)
    c.box((92, 0, -40), (120, 140, 40), 0, k=0, cut=True); return clay(c, 260, 2.6, 1)
A, Lg = arm(), leg(); patch = turned([(0, 4), (36, 3), (40, -4)], [0, 4, 0], (170, -44, 200), (1, -.12, .12), seg=9, arc=0)
parts = [Part("door", door, "wood", "door", 1.05), Part("bands", bands, "iron", "door", 1), Part("bolts", bolts, "bolt", "door", .9), Part("frame", frame_, "iron", "door", 1), Part("fb", fb, "bolt", "door", .8), Part("eyes", eyes, "eye", "door", 1.2), Part("hand", hand, "iron", "door", .7), Part("dwax_l", dwax(-1), "wax", "door", 1), Part("dwax_r", dwax(1), "wax", "door", 1),
         Part("head", head(), "pale", "head", .95), Part("cap", cap, "wax", "head", 1), Part("coat", coat, "coat", "body", .95), Part("hemring", hemring, "coat", "body", .7), Part("belt", belt, "strap", "body", .8), Part("collar", collar, "strap", "body", .8), Part("bb", bb, "bolt", "body", .8), Part("patch", patch, "patch", "body", .8),
         *[Part(n + s, p if s == "l" else mirrored(p), m, b + s, r) for s in "lr" for n, p, m, b, r in (("arm_", A, "pale", "arm_", .95), ("sleeve_", sleeve, "coat", "body_", .8), ("cuff_", cuff, "strap", "body_", .7), ("leg_", Lg, "pale", "leg_", .9))]]
for p in parts:
    if isinstance(p.bone, str) and p.bone.startswith("body_"): p.bone = "arm_" + p.bone[-1]
PALE = [(140, 80, 34), (204, 146, 84), (240, 198, 136), (255, 236, 190)]; pale = lambda t: wax(t, PALE, (226, 132, 54), (128, 70, 30), soft=.25); yel = lambda t: wax(t, [(150, 72, 14), (218, 134, 36), (250, 186, 70), (255, 224, 126)])
COATB = [(34, 16, 10), (68, 34, 22), (102, 54, 36), (142, 82, 56)]; ir = lambda t: iron(t, [(38, 24, 20), (72, 52, 46), (108, 82, 74), (150, 118, 106)], (206, 160, 134), (24, 12, 8), rust=.22); bol = lambda t: iron(t, [(70, 36, 22), (120, 74, 52), (166, 112, 82), (214, 156, 118)], (246, 190, 148), (36, 16, 10), rust=.1)
def coatp(t):
    c, *r = heavy(t, COATB, (186, 104, 62), (18, 8, 5)); e = smooth(152, 144, t.p[:, 2]); s = smooth(5, 2, np.abs(t.p[:, 0]) - 4 * smooth(260, 140, t.p[:, 2])) * (t.p[:, 1] > 0) * (t.p[:, 2] < 262); c = mix(c, np.array([176., 98, 58]), smooth(13, 6, np.abs(t.p[:, 0])) * (t.p[:, 1] > 0) * (t.p[:, 2] < 262) * .45); return (mix(c, np.array([16., 7, 5]), s * .9), *r)
def doorp(t):
    c, *r = planks(t, [(48, 18, 8), (104, 44, 20), (156, 74, 34), (206, 110, 56)], (244, 150, 78), (32, 10, 5)); q = (np.abs(t.p[:, 0] - 1) < 72.5) & (np.abs(t.p[:, 2] - 502) < 26.5) & (t.p[:, 1] < DY + 8); d = np.minimum(np.linalg.norm(t.p[:, [0, 2]] - [-34, 500], axis=1), np.linalg.norm(t.p[:, [0, 2]] - [36, 500], axis=1)); c = np.where(q[:, None], mix(np.tile([12., 5, 3], (len(c), 1)), np.array([170., 66, 6]), smooth(34, 12, d) * .8), c); return (c, *r)
def eyep(t): s = np.where(t.p[:, :1] > 0, 36, -34); d = np.hypot(t.p[:, 0] - s[:, 0], t.p[:, 2] - 500) / 14; return ramp(d, (0, (255, 214, 70)), (.6, (255, 176, 20)), (1, (248, 118, 4))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
strap_ = lambda t: heavy(t, [(44, 20, 12), (88, 44, 28), (124, 66, 44), (166, 98, 66)], (214, 124, 74), (20, 9, 5))
def patchp(t): c, *r = strap_(t); a = np.arctan2(t.p[:, 2] - 200, t.p[:, 1] + 44); d = np.hypot(t.p[:, 2] - 200, t.p[:, 1] + 44); k = smooth(.12, .05, np.abs((a * 8 / math.tau) % 1 - .5) / 1.6) * (d > 28); return (mix(c, np.array([214., 130, 60]), k * .8), *r)
PAINT = {"door": doorp, "bands": ir, "bolts": bol, "frame": ir, "fb": bol, "eyes": eyep, "hand": ir, "dwax_l": yel, "dwax_r": yel, "head": pale, "cap": yel, "coat": coatp, "hemring": strap_, "belt": strap_, "collar": strap_, "bb": bol, "patch": patchp, **{n + s: f for s in "lr" for n, f in (("arm_", pale), ("sleeve_", lambda t: heavy(t, COATB, (186, 104, 62), (18, 8, 5))), ("cuff_", strap_), ("leg_", pale))}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 14, 230)), ("head", 1, (0, 4, 470)), ("arm_l", 1, (128, 18, 430)), ("arm_r", 1, (-128, 18, 430)), ("leg_l", 0, (92, 22, 150)), ("leg_r", 0, (-92, 22, 150)), ("door", 1, (0, DY, 400))]
