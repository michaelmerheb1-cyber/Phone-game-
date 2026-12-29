"""The drip, small singer of the Drowned Choir: a drop of dark sea water with a curling crest, standing in a little bell gone green."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, line_dist
from crowdkit import *
SCALE = 1.24 / 690; FAR = 300; TEX = 512
HC = np.array([0, -4, 392.])
def crest():
    c = Clay(26).ball(HC, (160, 150, 126)).cap((0, 0, 430), (-6, 8, 548), 112, 54)
    c.line([(-6, 8, 548), (6, 14, 616), (46, 14, 662), (98, 8, 662), (126, 4, 628), (112, 4, 604)], [54, 39, 30, 23, 16, 9], k=16)
    for x, y, z, w in ((-128, -44, 266, 24), (134, -30, 276, 23), (-92, 96, 262, 25), (98, 92, 270, 24), (0, 128, 258, 25)): c.line([(x * .98, y * .98, 350), (x, y, 300), (x * .98, y * .98, z)], [34, 24, w], k=20)
    return clay(c, 800, 3.0, 1)
def face(x, z): X, Y, Z = 160, 150, 126; return np.array([x, HC[1] - Y * math.sqrt(max(.02, 1 - (x / X) ** 2 - ((z - HC[2]) / Z) ** 2)), z])
EY = {s: face(s * 64, 424) for s in (1, -1)}; ED = {s: unit((EY[s] - HC) * [1, 1.2, .5]) for s in (1, -1)}
def lens(s): return turned([(30, -10), (28, 2), (0, 8)], [0, 6, 0], EY[s], ED[s], (0, 0, 1), seg=11, squash=(1, 1.28), arc=0)
MO = face(0, 336); MD_ = unit(np.array([0, -1, -.16]))
lips = turned([(26, -8), (28, 16), (38, 20), (46, 10), (46, -14)], [0, 5, 7, 6, 0], MO, MD_, (0, 0, 1), seg=11, arc=0); throat = turned([(32, 4), (0, 7)], 0, MO, MD_, (0, 0, 1), seg=11, arc=0)
BELL = [(46, -130, 130, -126, 126), (60, -133, 133, -128, 128), (76, -124, 124, -118, 118), (86, -112, 112, -107, 107), (140, -98, 98, -93, 93), (200, -88, 88, -83, 83), (246, -74, 74, -70, 70), (282, -44, 44, -42, 42)]
bell = bodyform(BELL, seg=16, n=2.0, hseg=420)
def arm(): return clay(Clay(12).line([(64, 0, 246), (122, -4, 210), (172, -14, 162)], [25, 22, 25]).ball((186, -18, 142), (39, 38, 42), k=10), 110, 2.6, 1)
def leg(): c = Clay(12).cap((56, 4, 58), (58, 0, 28), 24, 32); c.ball((60, -24, 18), (43, 60, 24), k=12); c.box((60, -10, -40), (90, 90, 40), 0, k=2, cut=True); return clay(c, 90, 2.6, 1)
A, G = arm(), leg()
def crw(V): k = smooth(520, 600, V[:, 2]); return [("head", 1 - k), ("curl", k)]
parts = [Part("bell", bell, "bronze", "body", 1.0), Part("head", crest(), "water", crw, 1.05, reach=20), Part("lips", lips, "water", "head", 1.1), Part("throat", throat, "eye", "head", 1.0, noao=True), Part("eye_l", lens(1), "eye", "head", 1.3, noao=True), Part("eye_r", lens(-1), "eye", "head", 1.3, noao=True),
         Part("arm_l", A, "water", bend_weights((.72, 0, -.69), (122, -4, 210), 15, "arm_l", "fore_l"), .9), Part("arm_r", mirrored(A), "water", bend_weights((-.72, 0, -.69), (-122, -4, 210), 15, "arm_r", "fore_r"), .9), Part("leg_l", G, "water", "leg_l", .8), Part("leg_r", mirrored(G), "water", "leg_r", .8)]
SEA = ((4, 30, 50), (10, 72, 98), (28, 126, 146), (94, 204, 202))
def water(t, foam=True):
    """Dark sea water: deep in the middle, light sitting low and in the thin parts, a hard wet shine on top."""
    n = t.n; big = noise(t.p, 90, t.seed, 2); ao = .45 + .55 * t.ao; v = .10 + .52 * sun(n) ** 1.3 + .16 * (big - .5); thin = smooth(520, 660, t.p[:, 2]); low = smooth(.1, -.7, n[:, 2]) * .22; v = (v + .22 * thin + low) * (.35 + .65 * smooth(.1, .9, ao)); c = ramp(v, *zip((0, .30, .58, .95), SEA)).astype(float)
    q = t.p + (np.stack([noise(t.p, 60, t.seed + i, 2) for i in range(3)], 1) - .5) * 50; d1, d2, _ = cells(q, 92, t.seed + 5, .9, .2); net = smooth(.05, .010, d2) * smooth(.40, .55, noise(t.p, 50, t.seed + 6, 1)) * smooth(.15, .7, sun(n)); c = mix(c, np.array([96., 214, 198]), net * .42)      # light nets, as on the flooded floor
    s = shine(n, 9) ** 1.6 * smooth(.4, .8, ao); c = c + (s * .95)[:, None] * np.array([150, 190, 176.]); rim = smooth(.55, .95, n[:, 2]) * smooth(.5, .9, t.ao); c = mix(c, np.array([92., 196, 184]), rim * .30); return c, None, .5 + 0 * v, 0 * v, 0 * v
def headp(t):
    c, *r = water(t); f = t.p[:, 1] < 0
    for s in (1, -1): d = np.linalg.norm((t.p - EY[s]) * [1, .5, .78], axis=1); c = mix(c, np.array([70., 224, 196]), smooth(58, 28, d) * .75 * f); c = mix(c, np.array([2., 14, 20]), smooth(39, 35, d) * smooth(27, 32, d) * .8 * f)
    d = np.linalg.norm((t.p - MO) * [1, .5, 1], axis=1); c = mix(c, np.array([50., 190, 170]), smooth(80, 44, d) * .45 * f)
    k = smooth(9, 3, np.abs(t.p[:, 2] - 640 - .0 * t.p[:, 0])) * 0; tip = smooth(84, 118, t.p[:, 0]) * smooth(585, 610, t.p[:, 2]); foam = np.maximum(tip, smooth(.60, .70, noise(t.p, 22, 9, 2)) * smooth(610, 668, t.p[:, 2]) * .8); c = mix(c, np.array([214., 246, 232]) * (.6 + .5 * sun(t.n))[:, None], foam * .85); return (c, *r)
def eyep(t): s = 1 if t.p[:, 0].mean() > 0 else -1; d = np.linalg.norm((t.p - EY[s]) * [1, .3, .78], axis=1) / 29; return ramp(d, (0, (246, 255, 236)), (.45, (206, 255, 222)), (.8, (120, 244, 206)), (1.05, (40, 190, 170))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
def throatp(t): d = np.linalg.norm((t.p - MO) * [1, .2, 1], axis=1) / 30; return ramp(d, (0, (8, 70, 74)), (.5, (24, 140, 132)), (.85, (120, 240, 206)), (1.05, (200, 255, 226))).astype(float), None, 0 * d, .35 + .65 * smooth(.3, .9, d), 0 * d
def bellp(t):
    c, *r = iron(t, [(8, 30, 28), (26, 76, 66), (56, 126, 106), (118, 186, 154)], (226, 138, 70), (6, 16, 14), plate=60, gloss=.7, rust=.24); z = t.p[:, 2] + 6 * (noise(t.p, 40, 3, 2) - .5); L = (.35 + .8 * sun(t.n))[:, None]
    bare = smooth(.72, .80, noise(t.p, 46, 11, 2)) * .5; c = mix(c, np.array([186., 92, 40]) * L, bare); lip = np.maximum(smooth(7, 3, np.abs(z - 52)), .7 * smooth(6, 2, np.abs(z - 196))); c = mix(c, np.array([236., 150, 78]) * L, lip * .85); c = mix(c, np.array([4., 14, 14]), np.maximum(smooth(7, 2, np.abs(z - 90)), .7 * smooth(6, 2, np.abs(z - 184))) * .75); c = mix(c, np.array([6., 26, 28]), smooth(236, 262, t.p[:, 2]) * .7); return (c, *r)
PAINT = {"bell": bellp, "head": headp, "lips": lambda t: water(t), "throat": throatp, "eye_l": eyep, "eye_r": eyep, **{k: water for k in ("arm_l", "arm_r", "leg_l", "leg_r")}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 110)), ("head", 1, (0, 0, 280)), ("curl", 2, (-2, 10, 552)), ("arm_l", 1, (70, 0, 242)), ("fore_l", 4, (122, -4, 210)), ("arm_r", 1, (-70, 0, 242)), ("fore_r", 6, (-122, -4, 210)), ("leg_l", 0, (58, 2, 86)), ("leg_r", 0, (-58, 2, 86))]
