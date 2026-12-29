"""The rime imp: hall 4's small one. A splinter of vault ice in a prisoner's rag, with an iron collar still on. Hundreds of them."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
from lancer import crystal, ridge, flip, sym
SCALE = 1.24 / 716; FAR = 300; TEX = 512; F = -math.pi / 2

# the head: one block of ice, split down the middle
ZIG = [(6, -152, 300), (-8, -150, 372), (10, -148, 430), (-6, -120, 520)]
def half(s):      # the left half is s = 1
    q = [(0, -78, 268), (0, 64, 270), (84, -64, 274), (88, 52, 282), (0, -148, 322), (118, -124, 330), (166, -14, 352), (118, 104, 350), (0, 138, 352), (0, -150, 452), (120, -118, 468), (156, 6, 480), (100, 104, 486), (0, 126, 490), (0, -84, 540), (72, -58, 546), (84, 40, 552), (0, 66, 556)]
    return [(s * x * (1.0 if s > 0 else .97) + (0 if x else 0), y, z + (6 if s > 0 and x > 90 else 0)) for x, y, z in q]
H1, H2 = [half(1)], [half(-1)]
def hollow(P, d):      # the dark slot it looks out of
    x, z = np.abs(P[:, 0]), P[:, 2] - 394 - .16 * np.abs(P[:, 0]); e = np.maximum(((x / 112) ** 4 + (z / 44) ** 4) ** .25 - 1, -1) * 40; return np.maximum(d, -np.maximum(e, P[:, 1] + 108))
def headhalf(h, tris):
    from scipy.spatial import ConvexHull
    c = Clay(2.0); p = np.array(h[0]); eq = ConvexHull(p).equations; c.ball(p.mean(0), 1); c.lo.append(p.min(0)); c.hi.append(p.max(0)); c.also(lambda P, d: np.minimum(d, (P @ eq[:, :3].T + eq[:, 3]).max(1))); c.also(hollow); return clay(c, tris, 3.0, 1)
HL, HR = headhalf(H1, 170), headhalf(H2, 170)
def shard(b, t, r, tw, n=5, neck=.62):
    b, t = np.array(b, float), np.array(t, float); d = unit(t - b); Q = frame(d, (0, 1, 0)); o = []
    for k, q in ((0, .92), (neck, 1.0)):
        for i in range(n): a = tw + i * math.tau / n; o.append(tuple(b + (t - b) * (k + .05 * math.sin(i * 2.3 + tw)) + Q @ np.array([math.cos(a), math.sin(a), 0]) * r * q))
    return o + [tuple(t)]
CR = [shard((4, 6, 510), (-14, 56, 716), 40, .3), shard((78, 6, 500), (158, 34, 664), 33, .9), shard((-80, 0, 496), (-140, 20, 612), 31, 1.6), shard((50, 84, 470), (98, 176, 606), 30, .4), shard((-46, 88, 466), (-78, 190, 640), 32, 1.1), shard((42, -58, 520), (62, -70, 600), 18, .2), shard((-140, 20, 420), (-206, 40, 470), 21, .5), shard((142, 20, 430), (200, 50, 500), 22, .8)]
crown = crystal(CR[:6], 130, 2.4, 1.5); earl = crystal([CR[7]], 16, 2.4, 1.2); earr = crystal([CR[6]], 16, 2.4, 1.2)
def snowcap(s):      # frost lying along the brow, with short icicles
    c = Clay(8); X = [(6, -138, 462), (52, -132, 474), (100, -110, 482), (134, -60, 484), (148, 0, 486)]; c.line([(s * x, y, z) for x, y, z in X], [11, 14, 15, 13, 8])
    for x, y, z, l in ((24, -142, 460, 20), (66, -132, 470, 34), (112, -104, 474, 24), (140, -48, 476, 30)): c.cap((s * x, y, z), (s * x, y - 2, z - l), 9, 2, k=6)
    return clay(c, 84, 2.4, 1)
S1, S2 = snowcap(1), snowcap(-1)
EY = {1: np.array([52, -112, 400.]), -1: np.array([-52, -112, 400.])}
def eye(s): return turned([(30, -4), (28, 3), (0, 6)], [0, 2, 0], EY[s], (s * .10, -1, .10), (0, 0, 1), seg=8, squash=(1.12, .84), arc=0)

# ---- the rag, the collar and what is left of the chain
B0 = [(74, -106, 106, -96, 96), (96, -108, 108, -98, 98), (150, -92, 92, -84, 84), (210, -74, 74, -66, 66), (250, -58, 58, -52, 52), (276, -44, 44, -40, 40)]
def ragz(a): a = np.asarray(a, float); return 20 * np.abs(((a * 7 / math.tau) % 1) - .5) * 2 + 7 * np.sin(a * 3 + 1)
def rag_():
    p = bodyform(B0, seg=14, lo_rows=5, n=2.0, hseg=420)
    for m in p: a = np.arctan2(m.V[:, 1], m.V[:, 0]); k = smooth(120, 74, m.V[:, 2]); m.V[:, 2] -= k * ragz(a); r = 1 + .035 * np.sin(a * 7 + .8) * smooth(230, 90, m.V[:, 2]); m.V[:, :2] *= r[:, None]
    return p
rag = rag_(); collar = sweep([(66 * math.cos(a), 60 * math.sin(a) - 2, 252 - 8 * -math.sin(a)) for a in np.linspace(0, math.tau, 24, endpoint=False)], [(-17, -8), (17, -8), (17, 9), (-17, 9)], 4, lambda p: unit((p - [0, 0, 252]) * [1, 1, 0]), closed=True, lo=11, arc=0)
CY = -84; bolt = group([rivet((46, -54, 246), (.62, -.78, 0), 9, 7, seg=5), rivet((-46, -54, 246), (-.62, -.78, 0), 9, 7, seg=5)]); chain = group([torus(17, 6, (0, CY + 2, 222), (1, 0, .05), 7, (0, 0, 1), (1, 1.25)), torus(17, 6, (0, CY - 10, 186), (.1, 1, .05), 7, (0, 0, 1), (1, 1.25))])

# ---- arms and legs
def arm():
    P = [[(66, -16, 236), (66, 22, 236), (84, -20, 204), (82, 22, 200), (122, -26, 196), (124, 18, 200), (112, -18, 160), (110, 18, 164)], [(98, -34, 196), (102, 26, 200), (142, -34, 176), (146, 22, 178), (150, -40, 134), (146, 24, 136), (108, -42, 142), (110, 20, 146), (128, -4, 120)]]
    c = [[(x - 9, y, 142), (x + 9, y, 144), (x, y - 10, 142), (x, y + 10, 142), (x + dx, y - 12, z)] for x, y, dx, z in ((112, -30, -4, 92), (130, -30, 4, 86), (146, -14, 12, 96))]
    return P, c
AP, AC = arm(); _g = lambda h: [tuple(np.array([70, 0, 218]) + (np.array(p) - [70, 0, 218]) * 1.28) for p in h]; AP, AC = [_g(h) for h in AP], [_g(h) for h in AC]; arml = crystal(AP + AC, 88, 2.2, 2.0)
LP = [[(24, -26, 104), (24, 34, 104), (88, -26, 104), (88, 34, 104), (20, -34, 40), (22, 40, 40), (96, -34, 40), (94, 40, 40)], [(12, -72, 0), (16, 46, 0), (104, -72, 0), (100, 46, 0), (18, -84, 16), (98, -84, 16), (22, -58, 46), (92, -58, 46), (20, 46, 40), (96, 46, 40)]]; legl = crystal(LP, 52, 2.4, 2.0)

parts = [Part("hl", HL, "ice", "head", 1.15), Part("hr", HR, "ice", "headr", 1.15), Part("crown", crown, "ice", "crown", 1), Part("earl", earl, "ice", "head", .9), Part("earr", earr, "ice", "headr", .9), Part("sl", S1, "frost", "head", .9), Part("sr", S2, "frost", "headr", .9), Part("eye_l", eye(1), "eye", "head", 1.3, noao=True), Part("eye_r", eye(-1), "eye", "headr", 1.3, noao=True),
         Part("rag", rag, "robe", "body", 1), Part("collar", collar, "bronze", "body", .9), Part("bolt", bolt, "bronze", "body", .7), Part("chain", chain, "bronze", "chain", .7), Part("arm_l", arml, "ice", "arm_l", .9), Part("arm_r", mirrored(arml), "ice", "arm_r", .9), Part("leg_l", legl, "ice", "leg_l", .8), Part("leg_r", mirrored(legl), "ice", "leg_r", .8)]

WHITE = [(70, 124, 178), (150, 206, 236), (222, 243, 252), (255, 255, 255)]
def ice(hulls, w=9.0, tones=WHITE, face=False, tip=None, k0=0.0):
    R1 = ridge(hulls, w); R2 = ridge([flip(h) for h in hulls], w); cx = np.mean([p[0] for p in hulls[0]])
    def f(t):
        q, i = (R2 if abs(cx) > 30 and np.sign(t.p[:, 0].mean()) != np.sign(cx) else R1)(t.p); big = noise(t.p, 70, 4, 2); v = .20 + k0 + .56 * sun(t.n) ** 1.1 + .16 * (big - .5) + .22 * (i - .5); v = v * (.42 + .58 * smooth(.08, .9, t.ao)); c = ramp(v, *zip((0, .30, .60, .95), tones)).astype(float)
        L = np.clip(.62 + .42 * sun(t.n), 0, 1); c = mix(c, np.array([246., 253, 255]) * (.80 + .22 * L)[:, None], smooth(.2, 1, q) * .85 * smooth(.2, .6, t.ao)); st = smooth(.62, .72, noise(t.p * [1, 1, .4], 30, 8, 2)); c = mix(c, np.array([88, 168, 218.]), st * .30); g = 0 * v + .10 * smooth(.3, .8, t.ao)
        if tip: a, b = tip; k = smooth(a, b, t.p[:, 2]); c = mix(c, np.array([88, 176, 230.]) * (.7 + .4 * L)[:, None], (1 - k) * .55)
        if face:
            x, z = np.abs(t.p[:, 0]), t.p[:, 2] - 394 - .16 * np.abs(t.p[:, 0]); e = ((x / 110) ** 4 + (z / 42) ** 4) ** .25; fr = smooth(-60, -90, t.p[:, 1]); k = smooth(1.05, .97, e) * fr; c = mix(c, np.array([10, 22, 58.]), k)
            for s in (1, -1): d = np.linalg.norm((t.p - EY[s]) * [.9, .5, 1.1], axis=1); c = mix(c, np.array([40, 130, 200.]), smooth(58, 26, d) * k * .75)
            ln = line_dist(t.p * [1, 0, 1], np.array(ZIG) * [1, 0, 1])[0]; m = smooth(7, 3.5, ln) * fr * (1 - k); c = mix(c, np.array([34, 96, 160.]), m * .9); g = g * (1 - k) * (1 - m)
        return c, None, 0 * v, g, 0 * v
    return f
def frost(t): g = noise(t.p, 9, 3, 2); v = .30 + .60 * sun(t.n) ** 1.1 + .20 * (g - .5); v = v * (.5 + .5 * smooth(.10, .9, t.ao)); c = ramp(v, (0, (96, 150, 200)), (.35, (186, 222, 242)), (.62, (240, 250, 254)), (.9, (255, 255, 255))).astype(float); return c, None, 0 * v, .12 + 0 * v, 0 * v
def ragp(t):
    c, *r = heavy(t, [(16, 12, 28), (38, 30, 58), (62, 50, 88), (98, 84, 130)], (126, 112, 164), (8, 6, 16), fuzz=.06); a = np.arctan2(t.p[:, 1], t.p[:, 0]); q = t.p[:, 2] - (74 - ragz(a)); w = smooth(46, 4, q + 26 * (noise(t.p, 16, 5, 2) - .5)); c = mix(c, frost(t)[0] * .94, smooth(.35, .75, w)); return (c, *r)
BRZ = lambda t: iron(t, [(46, 18, 8), (112, 52, 18), (178, 92, 32), (240, 156, 70)], (255, 206, 120), (28, 11, 5), plate=40, gloss=.9, rust=.12)
def eyep(t): e = EY[1 if t.p[0, 0] > 0 else -1]; d = np.linalg.norm((t.p - e) * [.9, 0, 1.15], axis=1) / 29; return ramp(d, (0, (255, 255, 255)), (.5, (214, 252, 255)), (1.0, (96, 214, 255))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
PAINT = {"hl": ice(H1, face=True), "hr": ice(H2, face=True), "crown": ice(CR[:6], 7, tip=(490, 640), k0=.06), "earl": ice([CR[7]], 7, k0=.08), "earr": ice([CR[6]], 7, k0=.08), "sl": frost, "sr": frost, "eye_l": eyep, "eye_r": eyep, "rag": ragp, "collar": BRZ, "bolt": BRZ, "chain": BRZ, "arm_l": ice(AP + AC, 8), "arm_r": ice(AP + AC, 8), "leg_l": ice(LP, 8), "leg_r": ice(LP, 8)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 100)), ("head", 1, (0, 0, 268)), ("headr", 2, (0, 0, 268)), ("crown", 2, (0, 10, 520)), ("arm_l", 1, (72, 0, 222)), ("arm_r", 1, (-72, 0, 222)), ("leg_l", 0, (56, 4, 100)), ("leg_r", 0, (-56, 4, 100)), ("chain", 1, (0, -72, 240))]
