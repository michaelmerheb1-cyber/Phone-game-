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
HS = np.array([1.16, 1.08, 1.08]); hs = lambda p: tuple(np.array([0, 0, 268.]) + (np.array(p, float) - [0, 0, 268]) * HS)      # a big head for a small body
H1, H2 = [[hs(p) for p in half(1)]], [[hs(p) for p in half(-1)]]
def hollow(P, d):      # the dark slot it looks out of
    x, z = np.abs(P[:, 0]), P[:, 2] - 394 - .16 * np.abs(P[:, 0]); e = np.maximum(((x / 112) ** 4 + (z / 44) ** 4) ** .25 - 1, -1) * 40; return np.maximum(d, -np.maximum(e, P[:, 1] + 108))
def headhalf(h, tris):
    from scipy.spatial import ConvexHull
    c = Clay(2.0); p = np.array(h[0]); eq = ConvexHull(p).equations; c.ball(p.mean(0), 1); c.lo.append(p.min(0)); c.hi.append(p.max(0)); c.also(lambda P, d: np.minimum(d, (P @ eq[:, :3].T + eq[:, 3]).max(1))); return clay(c, tris, 3.0, 1)
HL, HR = headhalf(H1, 170), headhalf(H2, 170)
def shard(b, t, r, tw, n=5, neck=.62):
    b, t = np.array(b, float), np.array(t, float); d = unit(t - b); Q = frame(d, (0, 1, 0)); o = []
    for k, q in ((0, .92), (neck, 1.0)):
        for i in range(n): a = tw + i * math.tau / n; o.append(tuple(b + (t - b) * (k + .05 * math.sin(i * 2.3 + tw)) + Q @ np.array([math.cos(a), math.sin(a), 0]) * r * q))
    return o + [tuple(t)]
# the crown: four big splinters, no thorns
CR = [shard((10, 14, 530), (-6, 50, 752), 66, .3), shard((104, 4, 510), (206, 30, 690), 54, .9), shard((-104, 0, 506), (-190, 16, 652), 50, 1.6), shard((0, 104, 480), (8, 210, 640), 48, .4)]
crown = crystal(CR, 120, 2.4, 1.5)
def snowcap(s):      # frost lying along the brow, with short icicles
    c = Clay(8); X = [hs(p) for p in ((6, -136, 474), (52, -130, 484), (100, -108, 490), (134, -60, 490), (148, 0, 490))]; c.line([(s * x, y, z) for x, y, z in X], [11, 14, 15, 13, 8])
    for x, y, z, l in ((14, -140, 470, 16), (122, -94, 484, 44), (142, -44, 484, 30)): q = np.array(hs((x, y, z))) * [s, 1, 1]; c.cap(q, q - [0, 2, l], 11, 2, k=6)
    return clay(c, 84, 2.4, 1)
S1, S2 = snowcap(1), snowcap(-1)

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
AP, AC = arm(); _g = lambda h: [tuple(np.array([70, 0, 218]) + (np.array(p) - [70, 0, 218]) * np.array([1.40, 1.40, 1.36])) for p in h]; AP, AC = [_g(h) for h in AP], [_g(h) for h in AC]; arml = crystal(AP + AC, 88, 2.2, 2.0)
LP = [[(24, -26, 104), (24, 34, 104), (88, -26, 104), (88, 34, 104), (20, -34, 40), (22, 40, 40), (96, -34, 40), (94, 40, 40)], [(12, -72, 0), (16, 46, 0), (104, -72, 0), (100, 46, 0), (18, -84, 16), (98, -84, 16), (22, -58, 46), (92, -58, 46), (20, 46, 40), (96, 46, 40)]]; legl = crystal(LP, 52, 2.4, 2.0)

parts = [Part("hl", HL, "ice", "head", 1.45), Part("hr", HR, "ice", "headr", 1.45), Part("crown", crown, "ice", "crown", 1), Part("sl", S1, "frost", "head", .9), Part("sr", S2, "frost", "headr", .9),
         Part("rag", rag, "robe", "body", 1), Part("collar", collar, "bronze", "body", .9), Part("bolt", bolt, "bronze", "body", .7), Part("chain", chain, "bronze", "chain", .7), Part("arm_l", arml, "ice", "arm_l", .9), Part("arm_r", mirrored(arml), "ice", "arm_r", .9), Part("leg_l", legl, "ice", "leg_l", .8), Part("leg_r", mirrored(legl), "ice", "leg_r", .8)]

DARK = [(3, 4, 14), (10, 14, 36), (24, 34, 74), (74, 104, 168)]
WHITE = [(48, 150, 196), (134, 222, 244), (222, 243, 252), (255, 255, 255)]
def ice(hulls, w=9.0, tones=WHITE, face=False, claw=None, tip=None, k0=0.0):
    R1 = ridge(hulls, w); R2 = ridge([flip(h) for h in hulls], w); cx = np.mean([p[0] for p in hulls[0]])
    def f(t):
        q, i = (R2 if abs(cx) > 30 and np.sign(t.p[:, 0].mean()) != np.sign(cx) else R1)(t.p); big = noise(t.p, 70, 4, 2); v = .20 + k0 + .56 * sun(t.n) ** 1.1 + .16 * (big - .5) + .22 * (i - .5); v = v * (.42 + .58 * smooth(.08, .9, t.ao)); c = ramp(v, *zip((0, .30, .60, .95), tones)).astype(float)
        L = np.clip(.62 + .42 * sun(t.n), 0, 1); c = mix(c, np.array([246., 253, 255] if tones is WHITE else [120., 160, 226]) * (.80 + .22 * L)[:, None], smooth(.2, 1, q) * (.85 if tones is WHITE else .55) * smooth(.2, .6, t.ao)); st = smooth(.62, .72, noise(t.p * [1, 1, .4], 30, 8, 2)); c = mix(c, np.array([88, 168, 218.] if tones is WHITE else [30, 44, 92.]), st * .30); g = 0 * v + (.46 if tones is WHITE else .05) * smooth(.3, .8, t.ao)
        if tip: a, b = tip; k = smooth(a, b, t.p[:, 2]); c = mix(c, np.array([88, 176, 230.]) * (.7 + .4 * L)[:, None], (1 - k) * .55)
        if claw: k = smooth(claw + 10, claw - 10, t.p[:, 2] + 10 * (noise(t.p, 14, 6, 1) - .5)); w = ramp(.25 + .7 * sun(t.n), *zip((0, .30, .60, .95), WHITE)).astype(float); c = mix(c, w, k); g = np.maximum(g, .44 * k)
        if face:      # gleeful: eyes squeezed up into arches, and a grin from ear to ear with broken teeth
            x, z = np.abs(t.p[:, 0]) / HS[0], (t.p[:, 2] - 268) / HS[2] + 268; fr = smooth(-60, -90, t.p[:, 1]); e = np.hypot((x - 58) / 40, (z - 408) / 33); lo = np.hypot((x - 60) / 33, (z - 384) / 29); ey = smooth(1.03, .97, e) * smooth(.97, 1.03, lo) * fr; hal = smooth(1.45, 1.0, e) * fr
            mid = 338 + .0046 * x * x; op = 27 * np.clip(1 - (x / 112) ** 2, 0, 1) ** .6; m = smooth(1.5, -1.5, np.abs(z - mid) - op) * (x < 111) * fr; q_ = (t.p[:, 0] / HS[0] / 37 + .5) % 1; up = np.abs(q_ - .5) * 2; tooth = np.maximum(smooth(-1.5, 1.5, z - (mid + op - op * 1.25 * (1 - up))), smooth(1.5, -1.5, z - (mid - op + op * 1.05 * up))) * m
            c = mix(c, np.array([4., 5, 14]), np.maximum(hal * .8, smooth(9, 3, np.abs(z - mid) - op) * (x < 118) * fr)); am = ramp(1 - e, (0, (255, 150, 24)), (.35, (255, 196, 62)), (.8, (255, 232, 150))).astype(float); c = mix(c, am, ey); c = mix(c, np.array([255., 158, 30]), m); c = mix(c, np.array([232., 246, 255]), tooth * .96); g = np.maximum(np.maximum(g, .78 * ey), .72 * m * (1 - tooth)); g = np.where(tooth > .5, .42, g)
        return c, None, 0 * v, g, 0 * v
    return f
def frost(t): g = noise(t.p, 9, 3, 2); v = .30 + .60 * sun(t.n) ** 1.1 + .20 * (g - .5); v = v * (.5 + .5 * smooth(.10, .9, t.ao)); c = ramp(v, (0, (96, 150, 200)), (.35, (186, 222, 242)), (.62, (240, 250, 254)), (.9, (255, 255, 255))).astype(float); return c, None, 0 * v, .12 + 0 * v, 0 * v
def ragp(t):
    c, *r = heavy(t, [(16, 12, 28), (38, 30, 58), (62, 50, 88), (98, 84, 130)], (126, 112, 164), (8, 6, 16), fuzz=.06); a = np.arctan2(t.p[:, 1], t.p[:, 0]); q = t.p[:, 2] - (74 - ragz(a)); w = smooth(46, 4, q + 26 * (noise(t.p, 16, 5, 2) - .5)); c = mix(c, frost(t)[0] * .94, smooth(.35, .75, w)); return (c, *r)
BRZ = lambda t: iron(t, [(46, 18, 8), (112, 52, 18), (178, 92, 32), (240, 156, 70)], (255, 206, 120), (28, 11, 5), plate=40, gloss=.9, rust=.12)
PAINT = {"hl": ice(H1, tones=DARK, face=True), "hr": ice(H2, tones=DARK, face=True), "crown": ice(CR, 9, tip=(490, 600), k0=.10), "sl": frost, "sr": frost, "rag": ragp, "collar": BRZ, "bolt": BRZ, "chain": BRZ, "arm_l": ice(AP + AC, 8, DARK, claw=118), "arm_r": ice(AP + AC, 8, DARK, claw=118), "leg_l": ice(LP, 8, DARK), "leg_r": ice(LP, 8, DARK)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 100)), ("head", 1, (0, 0, 268)), ("headr", 2, (0, 0, 268)), ("crown", 2, (0, 10, 520)), ("arm_l", 1, (72, 0, 222)), ("arm_r", 1, (-72, 0, 222)), ("leg_l", 0, (56, 4, 100)), ("leg_r", 0, (-56, 4, 100)), ("chain", 1, (0, -72, 240))]
