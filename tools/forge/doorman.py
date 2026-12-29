"""The wax door bearer, sheet 08. Walks behind its door."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
import mats
SCALE = 1.8 / 752; FAR = 2000; TEX = 1024
DY, DH = -162, 38
ZA = 570; IN = 30          # where the arch starts, how wide its rim is
def arch(x, z): return np.where(z > ZA, np.hypot(x, z - ZA) - 183, np.abs(x) - 183)
SEAM = (-125, -46, 52, 122)
def door_sdf(P, d):
    x, y, z = P.T; e = arch(x, z); j = np.searchsorted(SEAM, x); foot = np.array([99, 106, 101, 105, 98.])[j]; r = 9; g = -e - IN * smooth(ZA - 6, ZA + 6, z); face = np.array([0, -2.5, 1.5, -1.5, 1.])[j]      # broad boards, each a little out of line with the next
    s = np.min([np.abs(x - q - 2 * np.sin(z / 70 + q)) for q in SEAM], 0); round_ = 9 * np.clip(1 - s / 11, 0, 1) ** 2 + 5 * (s < 2.2)
    a, b = np.maximum(-g, foot - z) + r, np.abs(y - DY) - DH + 5 - face + round_ + r; o = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    slot = np.maximum(np.abs(x - 1) - 98, np.abs(z - 470) - 42); return np.maximum(o, -np.maximum(slot, y - (DY - DH + 44)))
c = Clay(0).box((0, DY, 426), (186, DH + 4, 330), 1); c.also(door_sdf); door = clay(c, 400, 2.7, 0)
_q = [(-168, ZA - 14)] + [(168 * math.cos(a), ZA + 168 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)] + [(168, ZA - 14)]
rim = sweep([(x, DY, z) for x, z in _q], [(-DH - 5, -17), (DH + 5, -17), (DH + 5, 15), (-DH - 5, 15)], 6, lambda p: unit((p - [0, DY, ZA - 30]) * [1, 0, 1]), lo=13, arc=0)
def iband(z, arch): return sweep([(-203, DY, z), (-100, DY, z + arch * .72), (0, DY, z + arch), (100, DY, z + arch * .72), (203, DY, z)], [(-DH - 13, -31), (DH + 13, -31), (DH + 13, 31), (-DH - 13, 31)], 7, (0, 0, 1), lo=5 if arch else 2, arc=1)
bands = group([iband(570, 16), iband(206, 0)]); Fy = DY - DH - 13
bolts = group([rivet((x, Fy, z), (0, -1, 0), 21, 15, seg=6) for z in (588, 207) for x in (-132, 2, 131)] + [rivet((s * 203, DY, z), (s, 0, 0), 14, 13, seg=5) for z in (572, 206) for s in (1, -1)])
frame_ = sweep([(-107, Fy + 6, 420), (109, Fy + 6, 420), (109, Fy + 6, 520), (-107, Fy + 6, 520)], [(-13, -11), (13, -11), (13, 11), (-13, 11)], 4, (0, -1, 0), closed=True, smooth_=False, arc=0)
fb = group([rivet((x, Fy - 5, z), (0, -1, 0), 9, 7, seg=5) for x in (-104, 106) for z in (423, 517)])
EY = [(-46, 470), (48, 470)]
eyes = group([turned([(30, -3), (26, 4), (0, 7)], [0, 3, 0], (x, DY - 14, z), (0, -1, 0), (0, 0, 1), seg=11, squash=(1, .92), arc=0) for x, z in EY])
hand = group([sweep([(s * 190, DY + 30, 317), (s * 190, DY + 30, 467)], [(-7, -30), (7, -30), (7, 30), (-7, 30)], 6, (0, 1, 0), lo=2, arc=0) for s in (1, -1)])
def dwax(s):
    """Melt that lies over the top of the door and runs down both faces."""
    c = Clay(24); A = [(1.90, 11), (2.03, 19), (2.18, 23), (2.33, 20), (2.47, 12)] if s < 0 else [(1.18, 11), (1.04, 19), (.89, 22), (.74, 19), (.62, 11)]; w = DH + 6
    p = [np.array([184 * math.cos(a), DY, ZA + 181 * math.sin(a)]) for a, r in A]
    for (a, r), q, q2, r2 in zip(A, p, p[1:] + [p[-1]], [r for a, r in A[1:]] + [A[-1][1]]):
        
            for y, m, dz in ((-w + 10, .82, -8), (-w * .4, 1.02, -3), (w * .2, 1.10, -2), (w - 10, .84, -6)): c.cap(q + [0, y, dz], q2 + [0, y, dz], r * m, r2 * m, k=30)
    for y, D in ((DY - w - 3, ([(-88, 726, 664, 12), (-126, 694, 662, 10), (-60, 738, 708, 9)] if s < 0 else [(104, 714, 658, 12), (78, 732, 696, 10), (134, 688, 668, 9)])), (DY + w + 3, ([(-86, 726, 656, 12), (-122, 698, 672, 10), (-52, 740, 712, 9)] if s < 0 else [(98, 718, 658, 12), (72, 734, 700, 9), (128, 692, 670, 10)]))):
        for x, z0, z1, r in D: c.line([(x, y + (6 if y < DY else -6), z0), (x, y, (z0 + z1) / 2), (x, y, z1)], [r + 5, r * .8, r * .85], k=10); c.ball((x, y, z1 - 2), (r, r * .95, r * 1.25), k=6)
    q = p[2 if s < 0 else 2]; c.line([q + [s * 14, 0, 4], q + [s * 24, 0, -22], q + [s * 40, 0, -52]], [16, 10, 10], k=10); return clay(c, 240, 2.4, 1)
def skull():
    c = Clay(22).ball((0, -4, 530), (106, 102, 92)); rng = np.random.default_rng(3)
    for i in range(16): a = math.tau * i / 8 + (i // 8) * .4 + rng.uniform(-.15, .15); z = (478, 536)[i // 8] + rng.uniform(-8, 8); k = math.sqrt(max(.1, 1 - ((z - 530) / 92) ** 2)); c.ball((98 * k * math.cos(a), -4 + 94 * k * math.sin(a), z), rng.uniform(22, 32), k=16)
    return c
def head(): return clay(skull(), 330, 2.8, 1)
def melt(b, thick, edge, c0, rad, r=11, k=8):
    """A skin of wax over `b`: thin above, fat and round at its hem. edge(angle) -> height of the hem round the upright line c0."""
    from scipy.spatial import cKDTree
    aa = np.linspace(-math.pi * 1.2, math.pi * 1.2, 2600); tree = cKDTree(np.c_[aa * rad, edge(aa)])
    def f(P, d):
        a = np.arctan2(P[:, 1] - c0[1], P[:, 0] - c0[0]); z = P[:, 2]; g, _ = tree.query(np.c_[a * rad, z]); g = np.where(z < edge(a), g, -g); e = b.field(P) - thick * (.55 + .65 * smooth(44, 8, -g)); q0, q1 = e + r, g + r; o = np.hypot(np.maximum(q0, 0), np.maximum(q1, 0)) + np.minimum(np.maximum(q0, q1), 0) - r
        if d is None: return o
        h = np.maximum(k - np.abs(d - o), 0) / k; return np.minimum(d, o) - h * h * k * .25
    return f
def tongues(spec, blur=.05, w=1.0):
    def rough(x): return np.max([l * np.clip(1.12 - (np.abs((x - c + math.pi) % math.tau - math.pi) / (q * w)) ** 5, 0, 1) for c, q, l in spec], 0)
    return lambda a: table(rough, a, blur)
CD = tongues([(-2.75, .20, 30), (-2.1, .20, 58), (-1.5, .18, 24), (-.95, .20, 50), (-.35, .20, 62), (.22, .18, 22), (.78, .21, 56), (1.45, .22, 80), (2.0, .17, 26), (2.55, .21, 60)], .055)
def crown():
    s = skull(); s.cap((-10, -2, 598), (6, 0, 624), 56, 15, k=30); m = melt(s, 8, lambda a: 582 - CD(a), (0, -4), 100); c = Clay(0).box((0, -4, 590), (128, 126, 92), 1); c.also(lambda P, d: np.maximum(m(P, None), 500 - P[:, 2])); return clay(c, 420, 2.4, 1)
cap = crown()
CO = [(138, -186, 186, -126, 150), (200, -170, 170, -120, 138), (262, -152, 152, -112, 124), (290, -148, 148, -110, 120), (360, -146, 146, -106, 118), (420, -136, 136, -98, 112), (458, -112, 112, -84, 98), (476, -92, 92, -70, 84)]
coat = bodyform(CO, seg=16, lo_rows=7, n=2.4, hseg=420); hemring = turned([(162, 134), (191, 128), (192, 148), (172, 152)], [0, 5, 5, 0], (0, 12, 0), squash=(1, .74), seg=16, arc=0)
belt = turned([(140, 268), (156, 266), (157, 306), (140, 306)], [0, 5, 5, 0], (0, 8, 0), squash=(1, .78), seg=16, arc=0); collar = turned([(88, 446), (128, 452), (124, 470), (96, 480)], [0, 8, 6, 0], (0, 6, 0), squash=(1, .84), seg=14, arc=1)
bb = group([rivet((156 * math.cos(a), 8 + 122 * math.sin(a), 286), (math.cos(a), math.sin(a), 0), 12, 8, seg=6) for a in (.05, .65, 1.55, 2.5, 3.1)])
def arm():
    c = Clay(14).line([(168, 24, 384), (196, -20, 344), (204, -72, 338), (206, -112, 348)], [46, 52, 47, 40]); c.ball((210, 6, 318), 28, k=12).ball((216, -40, 306), 24, k=12).ball((176, 0, 388), 34)
    for i in range(4): c.line([(222, -128, 398 - i * 27), (216, -196, 396 - i * 27), (172, -212, 392 - i * 27)], [16, 17, 14], k=4)
    c.line([(196, -110, 398), (180, -124, 418)], [15, 12], k=6); return clay(c, 335, 2.5, 1)
sleeve = clay(Clay(12).line([(110, 14, 436), (150, 20, 420), (178, 8, 380)], [48, 58, 60]).cap((176, 6, 372), (206, -26, 330), 48, 60, k=4, cut=True), 200, 2.6, 1); cuff = sweep([(178 + 56 * (math.cos(a) * .80), 6 + 62 * math.sin(a), 380 + 40 * math.cos(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)], [(-9, -9), (9, -9), (9, 9), (-9, 9)], 6, (.6, -.3, -.7), closed=True, lo=12, arc=0)
def leg():
    """A foot that has half melted: round and fat, with the leg's wax run down over it."""
    c = Clay(24).cap((92, 24, 160), (93, 20, 84), 54, 56); c.ball((95, -16, 34), (79, 100, 44), k=30); c.ball((93, 32, 34), (70, 64, 42), k=26); c.ball((60, -66, 28), (34, 34, 30), k=22); c.ball((122, -72, 27), (38, 34, 29), k=22)
    b = Clay(24); b.o, b.lo, b.hi = list(c.o), list(c.lo), list(c.hi); T = tongues([(-2.7, .2, 14), (-1.95, .24, 40), (-1.2, .2, 16), (-.45, .26, 34), (.35, .22, 12), (1.1, .26, 44), (1.9, .22, 18), (2.65, .24, 36)], .09)
    c.also(melt(b, 11, lambda a: 116 - T(a), (92, 22), 62)); c.box((92, 0, -40), (130, 160, 40), 0, k=0, cut=True); return clay(c, 340, 2.6, 1)
A, Lg = arm(), leg(); patch = turned([(0, 4), (36, 3), (40, -4)], [0, 4, 0], (170, -44, 200), (1, -.12, .12), seg=9, arc=0)
parts = [Part("door", door, "wood", "door", 1.05), Part("rim", rim, "wood", "door", 1), Part("bands", bands, "iron", "door", 1), Part("bolts", bolts, "bolt", "door", .9), Part("frame", frame_, "iron", "door", 1), Part("fb", fb, "bolt", "door", .8), Part("eyes", eyes, "eye", "door", 1.2), Part("hand", hand, "iron", "door", .7), Part("dwax_l", dwax(-1), "wax", "door", 1), Part("dwax_r", dwax(1), "wax", "door", 1),
         Part("head", head(), "pale", "head", .95), Part("cap", cap, "wax", "head", 1), Part("coat", coat, "coat", "body", .95), Part("hemring", hemring, "coat", "body", .7), Part("belt", belt, "strap", "body", .8), Part("collar", collar, "strap", "body", .8), Part("bb", bb, "bolt", "body", .8), Part("patch", patch, "patch", "body", .8),
         *[Part(n + s, p if s == "l" else mirrored(p), m, b + s, r) for s in "lr" for n, p, m, b, r in (("arm_", A, "pale", "arm_", .95), ("sleeve_", sleeve, "coat", "body_", .8), ("cuff_", cuff, "strap", "body_", .7), ("leg_", Lg, "pale", "leg_", .9))]]
for p in parts:
    if isinstance(p.bone, str) and p.bone.startswith("body_"): p.bone = "arm_" + p.bone[-1]
PALE = [(140, 80, 34), (204, 146, 84), (240, 198, 136), (255, 236, 190)]; pale = lambda t: wax(t, PALE, (226, 132, 54), (128, 70, 30), soft=.25); yel = lambda t: wax(t, [(150, 72, 14), (218, 134, 36), (250, 186, 70), (255, 224, 126)])
COATB = [(34, 16, 10), (68, 34, 22), (102, 54, 36), (142, 82, 56)]; ir = lambda t: iron(t, [(58, 52, 54), (120, 112, 112), (182, 174, 170), (236, 230, 222)], (255, 250, 244), (26, 20, 26), rust=.10); bol = lambda t: iron(t, [(112, 60, 14), (190, 120, 34), (244, 180, 70), (255, 226, 140)], (255, 244, 196), (48, 22, 8), rust=.0)
def coatp(t):
    c, *r = heavy(t, COATB, (186, 104, 62), (18, 8, 5)); e = smooth(152, 144, t.p[:, 2]); s = smooth(5, 2, np.abs(t.p[:, 0]) - 4 * smooth(260, 140, t.p[:, 2])) * (t.p[:, 1] > 0) * (t.p[:, 2] < 262); c = mix(c, np.array([176., 98, 58]), smooth(13, 6, np.abs(t.p[:, 0])) * (t.p[:, 1] > 0) * (t.p[:, 2] < 262) * .45); return (mix(c, np.array([16., 7, 5]), s * .9), *r)
def wood(t, axis=2):
    """Broad clean boards: a calm warm face, long soft grain, bright worn edges."""
    q = np.ones(3); q[axis] = .045; w = noise(t.p * q, 17, t.seed, 2); l = noise(t.p * q, 8, t.seed + 1, 1); big = noise(t.p * [1, 1, .5], 80, t.seed + 2, 2); f = np.clip(rel(t.fine, 95), -1, 1); v = .10 + .58 * sun(t.n) ** 1.2 + .20 * (w - .5) + .16 * (big - .5); v = v * (.25 + .75 * smooth(.10, .95, t.ao))
    c = ramp(v, (0, (58, 16, 6)), (.32, (132, 46, 16)), (.60, (196, 82, 30)), (.95, (248, 136, 62))).astype(float); c = mix(c, np.array([74., 28, 10]), smooth(.70, .82, l) * .38); c = mix(c, np.array([232., 130, 64]), smooth(.62, .70, l) * smooth(.78, .70, l) * .22)
    c = mix(c, np.array([34., 11, 5]), np.clip(smooth(.2, .9, -f) * .55 + smooth(.42, .12, t.near) * .5, 0, 1)); e = smooth(.20, .7, f + .16 * (noise(t.p, 26, t.seed + 7, 1) - .5)) * smooth(.25, .6, t.ao); return mix(c, np.array([250., 150, 76]), e * .62)
def doorp(t):
    c = wood(t); z0 = 0 * t.ao; s = np.min([np.abs(t.p[:, 0] - q - 2 * np.sin(t.p[:, 2] / 70 + q)) for q in SEAM], 0); side = np.abs(t.n[:, 1]) > .3; j = np.searchsorted(SEAM, t.p[:, 0]); c = c * np.array([.80, 1.08, .92, 1.10, .82])[j][:, None]      # every board its own shade
    c = mix(c, np.array([255., 160, 86]), smooth(4.5, 7, s) * smooth(13, 8, s) * side * .5); c = mix(c, np.array([26., 8, 4]), smooth(5.4, 3.2, s) * side * .95)
    # the boards have split in a long ragged grin under the slot
    x, z = t.p[:, 0], t.p[:, 2]; fr = t.n[:, 1] < -.3; saw = np.abs(((x + 400) / 40) % 1 - .5) * 2; mid = 316 + 46 * (x / 130) ** 2 + 24 * (saw - .5); th = 18 * np.sqrt(np.clip(1 - (x / 138) ** 2, 0, 1)) + 3 * (noise(t.p, 16, 8, 1) - .5); g = np.abs(z - mid) - th; on = fr * (np.abs(x) < 138)
    c = mix(c, np.array([255., 170, 96]), smooth(8, 2, g) * smooth(-1, 1, g) * on * .85); hot = smooth(1, -1.5, g) * on; c = mix(c, np.array([30., 8, 4]), hot); core = smooth(-3, -10, g) * on; c = mix(c, np.array([250., 112, 14]), core * .9)
    q = (np.abs(x - 1) < 100) & (np.abs(z - 470) < 44) & (t.p[:, 1] < DY + 8); d = np.min([np.hypot(x - ex, z - ez) for ex, ez in EY], 0); c = np.where(q[:, None], mix(np.tile([12., 5, 3], (len(c), 1)), np.array([190., 74, 6]), smooth(56, 24, d) * .85), c); return c, None, z0, .60 * core * ~q, z0
def rimp(t):
    c = wood(t, 0); a = np.arctan2(t.p[:, 2] - ZA, t.p[:, 0]); d = np.min([np.abs(a - q) for q in (.62, 1.57, 2.5)], 0) * 170; c = mix(c, np.array([30., 10, 4]), smooth(3.4, 1.8, d) * .8); z0 = 0 * t.ao; return c, None, z0, z0, z0
def eyep(t):      # hot, with a heavy slanted lid, so the door scowls
    k = t.p[:, 0] > 0; u = np.where(k, t.p[:, 0] - EY[1][0], EY[0][0] - t.p[:, 0]); z = t.p[:, 2] - 470; d = np.hypot(u, z) / 28; c = ramp(d, (0, (255, 244, 170)), (.45, (255, 206, 50)), (.8, (255, 146, 10)), (1.05, (226, 84, 2))).astype(float); lid = smooth(-1.5, 1.5, z - (6 + .55 * u)); return mix(c, np.array([24., 8, 4]), lid), None, 0 * d, .78 * (1 - lid), 0 * d
strap_ = lambda t: heavy(t, [(44, 20, 12), (88, 44, 28), (124, 66, 44), (166, 98, 66)], (214, 124, 74), (20, 9, 5))
def patchp(t): c, *r = strap_(t); a = np.arctan2(t.p[:, 2] - 200, t.p[:, 1] + 44); d = np.hypot(t.p[:, 2] - 200, t.p[:, 1] + 44); k = smooth(.12, .05, np.abs((a * 8 / math.tau) % 1 - .5) / 1.6) * (d > 28); return (mix(c, np.array([214., 130, 60]), k * .8), *r)
PAINT = {"door": doorp, "rim": rimp, "bands": ir, "bolts": bol, "frame": ir, "fb": bol, "eyes": eyep, "hand": ir, "dwax_l": yel, "dwax_r": yel, "head": pale, "cap": yel, "coat": coatp, "hemring": strap_, "belt": strap_, "collar": strap_, "bb": bol, "patch": patchp, **{n + s: f for s in "lr" for n, f in (("arm_", pale), ("sleeve_", lambda t: heavy(t, COATB, (186, 104, 62), (18, 8, 5))), ("cuff_", strap_), ("leg_", pale))}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 14, 230)), ("head", 1, (0, 4, 470)), ("arm_l", 1, (128, 18, 430)), ("arm_r", 1, (-128, 18, 430)), ("leg_l", 0, (92, 22, 150)), ("leg_r", 0, (-92, 22, 150)), ("door", 1, (0, DY, 400))]
