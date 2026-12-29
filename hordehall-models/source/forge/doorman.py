"""The wax door bearer, after sheet 08: a melted brute who looks over the top of the door it carries. He carries a red front door with gold on it, and his face is twice what it was. (The version closest to the sheet, peering through a slot, is in closer/.)"""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
import mats
SCALE = 1.8 / 752; FAR = 2000; TEX = 1024
DY, DH = -168, 34; HW = 148.; SZ = 634.      # half the door's width, the middle of the head
ZA = 446; IN = 28          # where the arch starts, how wide its rim is
def arch(x, z): return np.where(z > ZA, np.hypot(x, z - ZA) - HW, np.abs(x) - HW)
SEAM = (-92, -32, 36, 95)
def door_sdf(P, d):
    x, y, z = P.T; e = arch(x, z); j = np.searchsorted(SEAM, x); foot = np.array([92, 99, 94, 98, 91.])[j]; r = 9; g = -e - IN * smooth(ZA - 6, ZA + 6, z); face = np.array([0, -2.5, 1.5, -1.5, 1.])[j]      # broad boards, each a little out of line with the next
    s = np.min([np.abs(x - q - 2 * np.sin(z / 70 + q)) for q in SEAM], 0); round_ = 9 * np.clip(1 - s / 11, 0, 1) ** 2 + 5 * (s < 2.2)
    a, b = np.maximum(-g, foot - z) + r, np.abs(y - DY) - DH + 5 - face + round_ + r; o = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    return o
c = Clay(0).box((0, DY, 342), (HW + 3, DH + 4, 262), 1); c.also(door_sdf); door = clay(c, 330, 2.7, 0)
_r = HW - 14; _q = [(-_r, ZA - 14)] + [(_r * math.cos(a), ZA + _r * math.sin(a)) for a in np.linspace(math.pi, 0, 11)] + [(_r, ZA - 14)]
rim = sweep([(x, DY, z) for x, z in _q], [(-DH - 5, -17), (DH + 5, -17), (DH + 5, 15), (-DH - 5, 15)], 6, lambda p: unit((p - [0, DY, ZA - 30]) * [1, 0, 1]), lo=13, arc=0)
Fy = DY - DH - 13
def hinge(z):
    """A long strap hinge: thick at the pin on one side, running to a leaf point on the other."""
    st = sweep([(-HW - 16, DY - DH - 4, z), (-60, DY - DH - 5, z), (30, DY - DH - 5, z), (74, DY - DH - 5, z)], [(-10, -24), (10, -24), (10, 24), (-10, 24)], 6, (0, 0, 1), lo=3, arc=1); lf = turned([(0, 8), (36, 7), (42, -4)], [0, 4, 0], (88, DY - DH - 7, z), (0, -1, 0), (0, 0, 1), seg=8, arc=0)
    return group([st, lf, turned([(0, 42), (21, 40), (24, 30), (24, -30), (21, -40), (0, -42)], [0, 3, 4, 4, 3, 0], (-HW - 22, DY - DH + 6, z), (0, 0, 1), (0, -1, 0), seg=9, arc=1)])
bands = group([hinge(470), hinge(172)])
bolts = group([rivet((x, Fy, z), (0, -1, 0), 17, 13, seg=6) for z in (470, 172) for x in (-112, -28, 88)])
plate = turned([(0, 9), (40, 8), (47, -4)], [0, 5, 0], (70, DY - DH - 4, 330), (0, -1, 0), (0, 0, 1), seg=12, arc=0)
ring_ = sweep([(70 + 46 * math.sin(a), DY - DH - 22 - 8 * (1 - math.cos(a)), 290 + 46 * math.cos(a)) for a in np.linspace(0, math.tau, 12, endpoint=False)], [(-9, -9), (9, -9), (9, 9), (-9, 9)], 6, (0, -1, 0), closed=True, lo=10, arc=0)
fb = group([rivet((70, DY - DH - 10, 336), (0, -1, 0), 18, 20, seg=7)]); frame_ = group([plate, ring_])
EY = [(-46, SZ + 4), (46, SZ + 4)]
eyes = group([turned([(39, -14), (35, 6), (0, 16)], [0, 5, 0], (x, -97, z), (x * .0035, -1, .10), (0, 0, 1), seg=12, arc=0) for x, z in EY])
hand = group([sweep([(s * (HW + 7), DY + 30, 300), (s * (HW + 7), DY + 30, 440)], [(-7, -30), (7, -30), (7, 30), (-7, 30)], 6, (0, 1, 0), lo=2, arc=0) for s in (1, -1)])
def dwax(s):
    """Melt that lies over the top of the door and runs down both faces."""
    c = Clay(24); A = [(1.90, 11), (2.03, 19), (2.18, 23), (2.33, 20), (2.47, 12)] if s < 0 else [(.98, 7), (.86, 13), (.74, 16), (.62, 14), (.52, 8)]; w = DH + 6
    p = [np.array([(HW + 1) * math.cos(a), DY, ZA + (HW - 2) * math.sin(a)]) for a, r in A]
    for (a, r), q, q2, r2 in zip(A, p, p[1:] + [p[-1]], [r for a, r in A[1:]] + [A[-1][1]]):
        
            for y, m, dz in ((-w + 10, .82, -8), (-w * .4, 1.02, -3), (w * .2, 1.10, -2), (w - 10, .84, -6)): c.cap(q + [0, y, dz], q2 + [0, y, dz], r * m, r2 * m, k=30)
    for y, D in ((DY - w - 3, ([(-72, 570, 516, 12), (-104, 544, 520, 10), (-48, 580, 554, 9)] if s < 0 else [(112, 540, 500, 11), (90, 556, 530, 9)])), (DY + w + 3, ([(-70, 570, 516, 12)] if s < 0 else [(104, 548, 510, 11)]))):
        for x, z0, z1, r in D: c.line([(x, y + (6 if y < DY else -6), z0), (x, y, (z0 + z1) / 2), (x, y, z1)], [r + 5, r * .8, r * .85], k=10); c.ball((x, y, z1 - 2), (r, r * .95, r * 1.25), k=6)
    q = p[2 if s < 0 else 2]; c.line([q + [s * 14, 0, 4], q + [s * 24, 0, -22], q + [s * 40, 0, -52]], [16, 10, 10], k=10); return clay(c, 200, 2.4, 1)
def skull():
    c = Clay(22).ball((0, -4, SZ), (112, 100, 92)); rng = np.random.default_rng(3); c.ball((0, -70, SZ - 44), (70, 44, 40), k=26); c.line([(-92, -58, SZ + 30), (-46, -98, SZ + 46), (0, -100, SZ + 40), (46, -98, SZ + 46), (92, -58, SZ + 30)], [15, 20, 17, 20, 15], k=10); c.ball((0, -112, SZ - 16), (22, 20, 18), k=8)      # one heavy brow, highest in the middle of each side: he is not angry, it is just heavy
    for i in range(16): 
        a = math.tau * i / 8 + (i // 8) * .4 + rng.uniform(-.15, .15); dz = (-50, 8)[i // 8] + rng.uniform(-8, 8); k = math.sqrt(max(.1, 1 - (dz / 92) ** 2)); w = rng.uniform(22, 32)
        if math.sin(a) > -.55: c.ball((104 * k * math.cos(a), -4 + 92 * k * math.sin(a), SZ + dz), w, k=16)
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
CD = tongues([(-2.75, .20, 62), (-2.28, .16, 26), (-1.57, .15, 34), (-.95, .14, 10), (-.45, .20, 70), (.22, .18, 22), (.78, .21, 56), (1.45, .22, 80), (2.0, .17, 26), (2.55, .21, 60)], .055)
def crown():
    s = skull(); s.cap((-10, -2, SZ + 68), (6, 0, SZ + 90), 56, 15, k=30); m = melt(s, 8, lambda a: SZ + 62 - CD(a), (0, -4), 100); c = Clay(0).box((0, -4, SZ + 60), (134, 126, 92), 1); c.also(lambda P, d: np.maximum(m(P, None), SZ - 30 - P[:, 2])); return clay(c, 420, 2.4, 1)
cap = crown()
CO = [(138, -186, 186, -126, 150), (200, -170, 170, -120, 138), (262, -152, 152, -112, 124), (290, -148, 148, -110, 120), (380, -154, 154, -106, 122), (460, -160, 160, -100, 120), (520, -138, 138, -88, 108), (552, -98, 98, -70, 86)]
coat = bodyform(CO, seg=16, lo_rows=7, n=2.4, hseg=420); hemring = turned([(162, 134), (191, 128), (192, 148), (172, 152)], [0, 5, 5, 0], (0, 12, 0), squash=(1, .74), seg=16, arc=0)
belt = turned([(140, 268), (156, 266), (157, 306), (140, 306)], [0, 5, 5, 0], (0, 8, 0), squash=(1, .78), seg=16, arc=0); collar = turned([(94, 524), (136, 530), (132, 550), (100, 560)], [0, 8, 6, 0], (0, 6, 0), squash=(1, .84), seg=14, arc=1)
bb = group([rivet((156 * math.cos(a), 8 + 122 * math.sin(a), 286), (math.cos(a), math.sin(a), 0), 12, 8, seg=6) for a in (.05, .65, 1.55, 2.5, 3.1)])
def arm():
    """A forearm like a ham, wider out than the door, and four fat fingers round its edge."""
    c = Clay(16).line([(196, 24, 430), (244, -8, 366), (246, -70, 326), (206, -122, 340)], [54, 66, 64, 48]); c.ball((262, -20, 326), 38, k=14).ball((258, -72, 288), 32, k=14).ball((206, 6, 446), 40)
    for i in range(4): c.line([(200, -128, 404 - i * 31), (190, -204, 402 - i * 31), (134, -218, 398 - i * 31)], [19, 20, 17], k=4)
    c.line([(196, -110, 408), (172, -124, 436)], [18, 15], k=6); return clay(c, 320, 2.5, 1)
sleeve = clay(Clay(12).line([(118, 14, 492), (168, 20, 474), (204, 8, 428)], [58, 70, 70]).cap((200, 6, 420), (244, -26, 366), 58, 74, k=4, cut=True), 180, 2.6, 1); cuff = sweep([(204 + 66 * (math.cos(a) * .80), 6 + 72 * math.sin(a), 428 + 48 * math.cos(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)], [(-10, -10), (10, -10), (10, 10), (-10, 10)], 6, (.6, -.3, -.7), closed=True, lo=12, arc=0)
def leg():
    """A foot that has half melted: round and fat, with the leg's wax run down over it."""
    c = Clay(24).cap((92, 24, 160), (93, 20, 84), 54, 56); c.ball((95, -16, 34), (79, 100, 44), k=30); c.ball((93, 32, 34), (70, 64, 42), k=26); c.ball((60, -66, 28), (34, 34, 30), k=22); c.ball((122, -72, 27), (38, 34, 29), k=22)
    b = Clay(24); b.o, b.lo, b.hi = list(c.o), list(c.lo), list(c.hi); T = tongues([(-2.7, .2, 14), (-1.95, .24, 40), (-1.2, .2, 16), (-.45, .26, 34), (.35, .22, 12), (1.1, .26, 44), (1.9, .22, 18), (2.65, .24, 36)], .09)
    c.also(melt(b, 11, lambda a: 116 - T(a), (92, 22), 62)); c.box((92, 0, -40), (130, 160, 40), 0, k=0, cut=True); return clay(c, 340, 2.6, 1)
A, Lg = arm(), leg(); patch = turned([(0, 4), (36, 3), (40, -4)], [0, 4, 0], (170, -44, 200), (1, -.12, .12), seg=9, arc=0)
parts = [Part("door", door, "wood", "door", 1.05), Part("rim", rim, "wood", "door", 1), Part("bands", bands, "iron", "door", 1), Part("bolts", bolts, "bolt", "door", .9), Part("frame", frame_, "iron", "door", 1), Part("fb", fb, "bolt", "door", .8), Part("eyes", eyes, "eye", "head", 1.2), Part("hand", hand, "iron", "door", .7), Part("dwax_r", dwax(1), "wax", "door", 1),
         Part("head", head(), "pale", "head", .95), Part("cap", cap, "wax", "head", 1), Part("coat", coat, "coat", "body", .95), Part("hemring", hemring, "coat", "body", .7), Part("belt", belt, "strap", "body", .8), Part("collar", collar, "strap", "body", .8), Part("bb", bb, "bolt", "body", .8), Part("patch", patch, "patch", "body", .8),
         *[Part(n + s, p if s == "l" else mirrored(p), m, b + s, r) for s in "lr" for n, p, m, b, r in (("arm_", A, "pale", "arm_", .95), ("sleeve_", sleeve, "coat", "body_", .8), ("cuff_", cuff, "strap", "body_", .7), ("leg_", Lg, "pale", "leg_", .9))]]
for p in parts:
    if isinstance(p.bone, str) and p.bone.startswith("body_"): p.bone = "arm_" + p.bone[-1]
PALE = [(214, 152, 90), (232, 178, 112), (246, 206, 146), (255, 236, 190)]; pale = lambda t: wax(t, PALE, (236, 158, 86), (176, 108, 56), soft=.25); yel = lambda t: wax(t, [(150, 72, 14), (218, 134, 36), (250, 186, 70), (255, 224, 126)])
COATB = [(86, 4, 10), (176, 14, 20), (238, 38, 30), (255, 112, 78)]; ir = lambda t: iron(t, [(58, 52, 54), (120, 112, 112), (182, 174, 170), (236, 230, 222)], (255, 250, 244), (26, 20, 26), rust=.10); bol = lambda t: iron(t, [(112, 60, 14), (190, 120, 34), (244, 180, 70), (255, 226, 140)], (255, 244, 196), (48, 22, 8), rust=.0)
def coatp(t):
    c, *r = heavy(t, COATB, (255, 150, 104), (48, 2, 6)); e = smooth(152, 144, t.p[:, 2]); s = smooth(5, 2, np.abs(t.p[:, 0]) - 4 * smooth(260, 140, t.p[:, 2])) * (t.p[:, 1] > 0) * (t.p[:, 2] < 262); c = mix(c, np.array([255., 130, 80]), smooth(13, 6, np.abs(t.p[:, 0])) * (t.p[:, 1] > 0) * (t.p[:, 2] < 262) * .45); return (mix(c, np.array([60., 2, 6]), s * .9), *r)
def wood(t, axis=2):
    """Broad clean boards: a calm warm face, long soft grain, bright worn edges."""
    q = np.ones(3); q[axis] = .045; w = noise(t.p * q, 17, t.seed, 2); l = noise(t.p * q, 8, t.seed + 1, 1); big = noise(t.p * [1, 1, .5], 80, t.seed + 2, 2); f = np.clip(rel(t.fine, 95), -1, 1); v = .10 + .58 * sun(t.n) ** 1.2 + .20 * (w - .5) + .16 * (big - .5); v = v * (.25 + .75 * smooth(.10, .95, t.ao))
    c = ramp(v, (0, (62, 6, 10)), (.30, (150, 20, 22)), (.56, (222, 44, 36)), (.95, (255, 116, 84))).astype(float); c = mix(c, np.array([92., 10, 12]), smooth(.70, .82, l) * .22); c = mix(c, np.array([244., 84, 62]), smooth(.62, .70, l) * smooth(.78, .70, l) * .22)
    c = mix(c, np.array([34., 11, 5]), np.clip(smooth(.2, .9, -f) * .55 + smooth(.42, .12, t.near) * .5, 0, 1)); e = smooth(.20, .7, f + .16 * (noise(t.p, 26, t.seed + 7, 1) - .5)) * smooth(.25, .6, t.ao); return mix(c, np.array([255., 140, 104]), e * .55)
def doorp(t):
    c = wood(t); z0 = 0 * t.ao; s = np.min([np.abs(t.p[:, 0] - q - 2 * np.sin(t.p[:, 2] / 70 + q)) for q in SEAM], 0); side = np.abs(t.n[:, 1]) > .3; j = np.searchsorted(SEAM, t.p[:, 0]); c = c * np.array([.80, 1.08, .92, 1.10, .82])[j][:, None]      # every board its own shade
    c = mix(c, np.array([255., 160, 86]), smooth(4.5, 7, s) * smooth(13, 8, s) * side * .5); c = mix(c, np.array([26., 8, 4]), smooth(5.4, 3.2, s) * side * .95)
    return c, None, z0, z0, z0
def rimp(t):
    c = wood(t, 0); a = np.arctan2(t.p[:, 2] - ZA, t.p[:, 0]); d = np.min([np.abs(a - q) for q in (.62, 1.57, 2.5)], 0) * 170; c = mix(c, np.array([30., 10, 4]), smooth(3.4, 1.8, d) * .8); z0 = 0 * t.ao; return c, None, z0, z0, z0
def eyep(t):      # tired, round and warm, with a heavy lid that hangs lower on one side
    k = t.p[:, 0] > 0; u = np.where(k, t.p[:, 0] - EY[1][0], EY[0][0] - t.p[:, 0]); z = t.p[:, 2] - EY[0][1]; d = np.hypot(u, z) / 36; c = ramp(d, (0, (24, 10, 6)), (.36, (30, 12, 6)), (.42, (255, 190, 40)), (.62, (255, 214, 80)), (.70, (255, 250, 226)), (1.05, (250, 234, 200))).astype(float); lid = smooth(-1.5, 1.5, z - (np.where(k, 5, 13) - .16 * u)); return mix(c, np.array([176., 112, 56]), lid), None, 0 * d, .76 * (1 - lid) * smooth(.38, .46, d), 0 * d
def headp(t):
    c, *r = pale(t); f = smooth(-.2, -.5, t.n[:, 1]); x, z = t.p[:, 0], t.p[:, 2] - SZ; d = np.min([np.hypot(x - ex, z - 2) for ex, _ in EY], 0); c = mix(c, np.array([150., 84, 40]), smooth(46, 33, d) * f * .7)
    m = np.abs(z + 48 - 10 * (x / 60) ** 2 - 3 * np.sin(x / 9)) - 5 * np.sqrt(np.clip(1 - (x / 62) ** 2, 0, 1)); return (mix(c, np.array([70., 26, 10]), smooth(2, -1, m) * (np.abs(x) < 62) * f), *r)
strap_ = lambda t: heavy(t, [(44, 20, 12), (88, 44, 28), (124, 66, 44), (166, 98, 66)], (214, 124, 74), (20, 9, 5))
def patchp(t): c, *r = strap_(t); a = np.arctan2(t.p[:, 2] - 200, t.p[:, 1] + 44); d = np.hypot(t.p[:, 2] - 200, t.p[:, 1] + 44); k = smooth(.12, .05, np.abs((a * 8 / math.tau) % 1 - .5) / 1.6) * (d > 28); return (mix(c, np.array([214., 130, 60]), k * .8), *r)
GOLD = lambda t: iron(t, [(96, 48, 8), (190, 118, 22), (250, 190, 56), (255, 236, 140)], (255, 250, 200), (52, 22, 4), rust=.0)
PAINT = {"door": doorp, "rim": GOLD, "bands": GOLD, "bolts": bol, "frame": GOLD, "fb": bol, "eyes": eyep, "hand": GOLD, "dwax_r": yel, "head": headp, "cap": yel, "coat": coatp, "hemring": strap_, "belt": strap_, "collar": strap_, "bb": bol, "patch": patchp, **{n + s: f for s in "lr" for n, f in (("arm_", pale), ("sleeve_", lambda t: heavy(t, COATB, (255, 150, 104), (48, 2, 6))), ("cuff_", strap_), ("leg_", pale))}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 14, 230)), ("head", 1, (0, 4, 552)), ("arm_l", 1, (140, 18, 486)), ("arm_r", 1, (-140, 18, 486)), ("leg_l", 0, (92, 22, 150)), ("leg_r", 0, (-92, 22, 150)), ("door", 1, (0, DY, 360))]

from l4kit import Xf
XD = Xf((1.36, 1.08, 1.04), (0, DY, 92), (0, -10, -24)); AX = lambda s: Xf((.88, 1, 1), (s * 134, 0, 0), (s * 46, -10, 0)); SL = lambda s: Xf(1, (0, 0, 0), (s * 32, -4, 0)); XH = Xf(1.36, (0, 10, 560), (0, -10, 0))
for p in parts:
    if p.name in ("door", "rim", "bands", "bolts", "frame", "fb", "hand", "dwax_r"): p.hi, p.lo = XD.geo((p.hi, p.lo)); PAINT[p.name] = XD.paint(PAINT[p.name])
    if p.name[:4] == "arm_": p.hi, p.lo = AX(1 if p.name[-1] == "l" else -1).geo((p.hi, p.lo))
    if p.name[:5] in ("sleev", "cuff_"): p.hi, p.lo = SL(1 if p.name[-1] == "l" else -1).geo((p.hi, p.lo))
    if p.name in ("head", "cap", "eyes"): p.hi, p.lo = XH.geo((p.hi, p.lo)); PAINT[p.name] = XH.paint(PAINT[p.name])

from l4kit import without
def farfix(m): return without(m, parts, ("fb", "patch", "bb", "bolts", "hand", "hemring", "collar", "frame"))
