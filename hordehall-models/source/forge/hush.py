"""The hush, small one of the Belfry: a hooded imp the shape of a little bell, its mouth bound shut, one finger always raised."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
SCALE = 1.24 / 640; FAR = 310; TEX = 512; F = -math.pi / 2
HC = np.array([0, 4, 408.])
def hood():
    c = Clay(20).ball(HC, (146, 136, 124)).cap((0, 20, 450), (0, 44, 520), 100, 62, k=26); c.line([(0, 40, 506), (16, 50, 566), (54, 46, 612), (106, 26, 618), (146, 6, 586), (158, -4, 546)], [66, 45, 32, 24, 17, 9], k=16)      # the tip has fallen over to one side
    c.ball((0, -122, 402), (108, 94, 92), k=10, cut=True); return clay(c, 480, 3.0, 1)
face = bodyform([(318, -30, 30, -52, 20), (346, -78, 78, -84, 40), (396, -98, 98, -98, 50), (446, -88, 88, -88, 44), (490, -34, 34, -50, 20)], seg=9, lo_rows=4, n=2.0, hseg=200)
EY = {s: np.array([s * 46, -101, 412.]) for s in (1, -1)}; ED = {s: unit(np.array([s * .22, -1, .10])) for s in (1, -1)}
def eye(s): return turned([(31, -8), (28, 5), (0, 10)], [0, 5, 0], EY[s], ED[s], (0, 0, 1), seg=11, squash=(1, 1.18), arc=0)
lipp = [(math.cos(a) * 110, -78 - 22 * abs(math.sin(a)) ** 2 - 6 * math.cos(a) ** 2 * 0, 404 + math.sin(a) * 99) for a in np.linspace(0, math.tau, 24, endpoint=False)]
lip = sweep(lipp, [(-9, -11), (9, -11), (9, 11), (-9, 11)], 9, lambda p: unit((p - [0, -80, 404]) * [1, .2, 1]), closed=True, lo=13, arc=0)
SR = [(222, -112, 112, -108, 96), (246, -164, 164, -162, 140), (298, -190, 190, -190, 158), (344, -172, 172, -174, 142), (372, -116, 116, -124, 98)]
scarf = bodyform(SR, seg=13, lo_rows=4, n=2.0, hseg=420); scarf = (outward(scarf[0]), outward(scarf[1]))
knot = clay(Clay(9).ball((168, 40, 300), (46, 46, 42)).line([(174, 52, 290), (204, 86, 226), (208, 100, 142)], [28, 38, 32], k=8).line([(182, 30, 294), (236, 28, 254), (258, 32, 190)], [24, 33, 26], k=8), 90, 2.6, 1)
TZ = [38, 128, 62, 150, 34, 112, 54, 138, 30, 120, 66, 146, 40, 116, 32, 142, 58, 124, 36, 150, 60, 118, 44, 134]      # the torn hem: a tip, a tear, a tip, all of different length
def hz(a): return np.interp((np.asarray(a) - F + math.pi) % math.tau, np.arange(25) * math.tau / 24, TZ + TZ[:1])
NF = 8
def V_(a): return .5 + .5 * np.cos(np.asarray(a) * NF - F * NF)
hem = lambda a: 6 * np.cos(np.asarray(a) * NF - F * NF) * 0
CR = [(60, 146, 134, 0), (76, 143, 131, 0), (150, 113, 104, 2), (230, 91, 84, 2), (306, 72, 68, 2)]
def cloak_(hi, tuck=0):
    from scipy.interpolate import PchipInterpolator; q = np.array(CR, float); f = [PchipInterpolator(q[:, 0], q[:, i]) for i in (1, 2, 3)]; n = 480 if hi else 24; a = np.arange(n) * math.tau / n - math.pi + F; b = hz(a)[None]
    u = (np.linspace(0, 1, 60) if hi else np.array([0.]))[:, None]; top = (np.linspace(172, 306, 90)[1:] if hi else np.array([172, 306.]))[:, None] + 0 * b; z = np.vstack([b + (172 - b) * u, top]) if hi else np.vstack([b, top]); zc = np.clip(z, 60, 306)
    k = 1 + (.13 * V_(a)[None] - .07) * smooth(300, 110, z) + .10 * smooth(90, 30, z); P = np.stack([f[0](zc) * np.cos(a) * k, f[1](zc) * np.sin(a) * k + f[2](zc), z], -1); return outward(skin(P, cap=(False, False)))
cloak = pair(cloak_)
under = turned([(118, 66), (92, 170), (66, 290)], [0, 0, 0], (0, 0, 0), (0, 0, 1), (0, -1, 0), seg=12, arc=0)      # the dark inside, seen through the tears
def arm():
    c = Clay(10).line([(70, 0, 270), (118, -8, 224), (158, -34, 178)], [26, 27, 31], k=8); return clay(c, 66, 2.6, 1)
def hand(point):
    c = Clay(7).cap((150, -34, 188), (166, -46, 156), 19, 25)
    if point: c.line([(160, -40, 160), (178, -60, 126), (188, -74, 88)], [15, 13.5, 11], k=5); c.ball((176, -40, 134), (21, 23, 19), k=6); c.line([(152, -58, 160), (142, -78, 146)], [12, 9], k=5)
    else: c.ball((174, -52, 134), (27, 28, 28), k=8); c.line([(154, -62, 156), (142, -82, 138)], [12, 9.5], k=5)
    m = clay(c, 88, 2.2, 1); o = np.array([152., -34, 186])
    for q in m: q.V[:] = o + (q.V - o) * 1.34      # hands that show from the back of the hall
    return m
def leg(): c = Clay(10).cap((54, 6, 74), (56, 2, 34), 26, 30); c.ball((58, -26, 24), (42, 58, 30), k=12); c.box((58, -10, -40), (90, 100, 40), 0, k=2, cut=True); return clay(c, 66, 2.6, 1)
A, G, HL, HR = arm(), leg(), hand(False), mirrored(hand(True))
def hoodw(V): k = smooth(540, 610, V[:, 2] + .55 * np.abs(V[:, 0])); return [("head", 1 - k), ("tip", k)]
BL = bend_weights((.72, -.1, -.69), (118, -8, 224), 16, "arm_l", "fore_l"); BR = bend_weights((-.72, -.1, -.69), (-118, -8, 224), 16, "arm_r", "fore_r")
def hemw(V): k = smooth(236, 96, V[:, 2]); return [("body", 1 - k), ("hem", k)]
parts = [Part("hood", hood(), "cloth", hoodw, 1.0, reach=16), Part("face", face, "dark", "head", .6), Part("lip", lip, "cloth", "head", 1.0), Part("eye_l", eye(1), "glow", "head", 1.2, noao=True), Part("eye_r", eye(-1), "glow", "head", 1.2, noao=True), Part("scarf", scarf, "linen", "head", 1.1), Part("knot", knot, "linen", "knot", .9),
         Part("cloak", cloak, "cloth", hemw, .95, sheet=50), Part("under", under, "dark", hemw, .4, noao=True), Part("arm_l", A, "cloth", BL, .8), Part("arm_r", mirrored(A), "cloth", BR, .8), Part("hand_l", HL, "linen", "fore_l", 1.0), Part("hand_r", HR, "linen", "fore_r", 1.1), Part("leg_l", G, "bronze", "leg_l", .7), Part("leg_r", mirrored(G), "bronze", "leg_r", .7)]
def cloth(t):
    c, *r = heavy(t, [(17, 14, 34), (48, 40, 84), (90, 78, 146), (158, 144, 214)], (206, 196, 244), (9, 7, 20), k=.80); up = smooth(.45, .95, t.n[:, 2]) * smooth(.45, .85, t.ao); return (mix(c, np.array([176., 186, 240]), up * .42), *r)
def linen(t):
    """Grave linen: strips wound round, frayed dark gaps between them."""
    v = .12 + .66 * sun(t.n) ** 1.1 + .22 * (noise(t.p, 26, t.seed, 2) - .5); v = v * (.32 + .68 * smooth(.1, .9, t.ao)); c = ramp(v, (0, (62, 50, 46)), (.3, (134, 116, 100)), (.6, (200, 184, 158)), (.95, (244, 234, 208))).astype(float); return c, None, 0 * v, 0 * v, 0 * v
CY = [(4, 58, 110), (6, 136, 190), (30, 214, 240), (176, 255, 255)]
def cyan(t, k=1.0): v = .12 + .70 * sun(t.n) ** 1.1 + .10 * (noise(t.p, 40, t.seed, 2) - .5); v = v * (.45 + .55 * smooth(.1, .9, t.ao)); return ramp(v, (0, CY[0]), (.28, CY[1]), (.58, CY[2]), (.98, CY[3])).astype(float) * k
def scarfp(t):
    """Bright cyan, wound three times round: the one thing you see of him from the back of the hall."""
    c = cyan(t); a = np.arctan2(t.p[:, 1], t.p[:, 0]); q = (t.p[:, 2] + 12 * np.sin(a * 2 + .6) + 5 * np.sin(a * 5)) / 46; k = np.abs((q % 1) - .5); c = mix(c, np.array([4., 70, 130]), smooth(.40, .45, k) * .85 * smooth(346, 336, t.p[:, 2]))
    x, z = t.p[:, 0], t.p[:, 2]; f = t.p[:, 1] < -60; zz = np.abs(z - 306 + 10 * (x / 62) ** 2); m = smooth(6.5, 4.5, zz) * (np.abs(x) < 70); st = smooth(5.4, 3.6, np.abs((x + 14) % 28 - 14)) * smooth(23, 19, zz) * (np.abs(x) < 70); mo = np.maximum(m, st) * f      # sewn shut where the mouth would be
    return mix(c, np.array([10., 8, 40]), mo), None, 0 * x, .74 * (1 - mo), 0 * x
def knotp(t): return cyan(t), None, 0 * np.asarray(t.ao), 0 * np.asarray(t.ao) + .74, 0 * np.asarray(t.ao)
def handp(t): c, *r = linen(t); q = ((np.abs(t.p[:, 0]) * .6 - t.p[:, 2]) / 19) % 1; return (mix(c, np.array([70., 54, 50]), smooth(.42, .48, np.abs(q - .5)) * .7), *r)
def facep(t): d = np.minimum(*[np.linalg.norm(t.p - EY[s], axis=1) for s in (1, -1)]); c = np.tile(np.array([5., 4, 10]), (len(d), 1)); c = mix(c, np.array([64., 92, 140]), smooth(70, 30, d) * .7); return c, None, 0 * d, 0 * d, 0 * d
def eyep(t): s = 1 if t.p[:, 0].mean() > 0 else -1; d = np.linalg.norm((t.p - EY[s]) * [1, .3, .85], axis=1) / 30; return ramp(d, (0, (255, 255, 250)), (.5, (232, 244, 255)), (.82, (170, 208, 255)), (1.05, (90, 130, 220))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
def lipp_(t): c, *r = cloth(t); L = (.4 + .7 * sun(t.n))[:, None]; return (mix(c, np.array([176., 166, 172]) * L, .55), *r)
def cloakp(t):
    c, *r = cloth(t); a = np.arctan2(t.p[:, 1], t.p[:, 0]); lo = smooth(300, 130, t.p[:, 2]); v = V_(a); c = c * (1 - .50 * smooth(.35, .0, v) * lo)[:, None]; L = (.4 + .7 * sun(t.n))[:, None]; e = t.p[:, 2] - hz(a); c = mix(c, np.array([206., 196, 226]) * L, smooth(17, 8, e + 5 * noise(t.p, 12, 3, 2)) * .85); return (c, *r)      # a frayed pale edge
BRZ = lambda t: white(linen)(t)
def glovep(t): c, r0, r1, g, r3 = handp(t); return np.clip(c * [.86, 1.04, 1.08] + [4, 14, 24], 0, 255), r0, r1, 0 * np.asarray(t.ao) + .50, r3      # its hands catch the light of its eyes, so they show when it dances
def white(f):      # the bandage, bone white
    def g(t): c, *r = f(t); r[2] = 0 * np.asarray(t.ao) + .46; return (np.clip(c * [.82, 1.0, 1.02] + [4, 12, 20], 0, 255), *r)      # half its own light, or the hall's coat dyes it purple
    return g
PAINT = {"hood": cloth, "face": facep, "lip": lipp_, "eye_l": eyep, "eye_r": eyep, "scarf": scarfp, "knot": knotp, "cloak": cloakp, "under": lambda t: (np.tile(np.array([12., 9, 22]), (len(t.p), 1)), None, 0 * t.ao, 0 * t.ao, 0 * t.ao), "arm_l": cloth, "arm_r": cloth, "hand_l": glovep, "hand_r": glovep, "leg_l": BRZ, "leg_r": BRZ}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 110)), ("head", 1, (0, 4, 300)), ("tip", 2, (40, 50, 588)), ("knot", 2, (168, 40, 300)), ("arm_l", 1, (70, 0, 270)), ("fore_l", 5, (118, -8, 224)), ("arm_r", 1, (-70, 0, 270)), ("fore_r", 7, (-118, -8, 224)), ("leg_l", 0, (56, 4, 100)), ("leg_r", 0, (-56, 4, 100)), ("hem", 1, (0, 0, 236))]
