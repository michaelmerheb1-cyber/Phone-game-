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
ES = {1: 1.18, -1: 1.0}      # one eye rounder than the other: startled, not cross
def lens(s): k = 36 * ES[s]; return turned([(k, -10), (k * .93, 3), (0, 10)], [0, 6, 0], EY[s], ED[s], (0, 0, 1), seg=11, squash=(1, 1.10), arc=0)
MO = face(0, 336); MD_ = unit(np.array([0, -1, -.16]))
lips = turned([(19, -8), (21, 15), (30, 19), (37, 9), (37, -14)], [0, 5, 7, 6, 0], MO, MD_, (0, 0, 1), seg=11, arc=0); throat = turned([(25, 4), (0, 7)], 0, MO, MD_, (0, 0, 1), seg=11, arc=0)
BELL = [(46, -130, 130, -126, 126), (60, -133, 133, -128, 128), (76, -124, 124, -118, 118), (86, -112, 112, -107, 107), (140, -98, 98, -93, 93), (200, -88, 88, -83, 83), (246, -74, 74, -70, 70), (282, -44, 44, -42, 42)]
bell = bodyform(BELL, seg=16, n=2.0, hseg=420)
def arm(): return clay(Clay(12).line([(64, 0, 246), (122, -4, 210), (172, -14, 162)], [25, 22, 25]).ball((186, -18, 142), (39, 38, 42), k=10), 110, 2.6, 1)
def leg(): c = Clay(12).cap((56, 4, 58), (58, 0, 28), 24, 32); c.ball((60, -24, 18), (43, 60, 24), k=12); c.box((60, -10, -40), (90, 90, 40), 0, k=2, cut=True); return clay(c, 90, 2.6, 1)
A, G = arm(), leg()
def crw(V): k = smooth(520, 600, V[:, 2]); return [("head", 1 - k), ("curl", k)]
parts = [Part("bell", bell, "bronze", "body", 1.0), Part("head", crest(), "water", crw, 1.05, reach=20), Part("lips", lips, "water", "head", 1.1), Part("throat", throat, "eye", "head", 1.0, noao=True), Part("eye_l", lens(1), "eye", "head", 1.3, noao=True), Part("eye_r", lens(-1), "eye", "head", 1.3, noao=True),
         Part("arm_l", A, "water", bend_weights((.72, 0, -.69), (122, -4, 210), 15, "arm_l", "fore_l"), .9), Part("arm_r", mirrored(A), "water", bend_weights((-.72, 0, -.69), (-122, -4, 210), 15, "arm_r", "fore_r"), .9), Part("leg_l", G, "water", "leg_l", .8), Part("leg_r", mirrored(G), "water", "leg_r", .8)]
SEA = ((14, 12, 58), (30, 44, 118), (56, 150, 196), (150, 232, 238)); FOAM = ((40, 84, 150), (150, 210, 224), (236, 252, 248), (255, 255, 252)); INK = np.array([20., 12, 58])
def water(t, k=None):
    """Sea water beaten to foam: white on top, aqua below, indigo where it is deep. The hall is teal, so nothing here may be."""
    n = t.n; big = noise(t.p, 90, t.seed, 2); ao = .45 + .55 * t.ao; k = np.zeros(len(t.p)) if k is None else k; v = .16 + .52 * sun(n) ** 1.2 + .16 * (big - .5); v = v * (.35 + .65 * smooth(.1, .9, ao)); st = (0, .30, .58, .95)
    k = np.clip(k + .5 * (noise(t.p, 34, t.seed + 3, 2) - .5) * smooth(0, .3, k) * smooth(1.3, .8, k), 0, 1); c = mix(ramp(v, *zip(st, SEA)).astype(float), ramp(v + .10, *zip(st, FOAM)).astype(float), k)
    q = t.p + (np.stack([noise(t.p, 60, t.seed + i, 2) for i in range(3)], 1) - .5) * 50; d1, d2, _ = cells(q, 62, t.seed + 5, .9, .2); bub = smooth(.07, .015, d2); c = mix(c, np.array([92., 178, 214]), bub * k * .34); c = mix(c, np.array([150., 226, 240]), bub * (1 - k) * .30 * smooth(.1, .6, sun(n)))      # foam bubbles
    s = shine(n, 9) ** 1.6 * smooth(.4, .8, ao); c = c + (s * .8)[:, None] * np.array([150, 170, 180.]); return c, None, .5 + 0 * v, .28 * k * smooth(.3, .7, t.ao), 0 * v
def headp(t):
    f = t.p[:, 1] < 0; z = t.p[:, 2] + 16 * np.sin(np.arctan2(t.p[:, 1], t.p[:, 0]) * 5 + 1); c, *r = water(t, .10 + .95 * smooth(292, 372, z)); g = r[2]
    lo = smooth(330, 318, z) * smooth(296, 308, z); c = mix(c, np.array([150., 236, 246]), lo * .7)      # a bright line where foam meets deep water
    band = np.abs(((t.p[:, 2] + .9 * t.p[:, 0]) / 62) % 1 - .5); cu = smooth(545, 580, t.p[:, 2]); c = mix(c, np.array([46., 60, 150]) * (.5 + .7 * sun(t.n))[:, None], smooth(.20, .14, band) * cu)      # the curl striped, so its shape shows
    ms = np.zeros(len(c))
    for s in (1, -1): d = np.linalg.norm((t.p - EY[s]) * [1, .5, .91], axis=1) / ES[s]; ms = np.maximum(ms, smooth(56, 47, d) * f)
    d = np.linalg.norm((t.p - MO) * [1, .5, 1], axis=1); ms = np.maximum(ms, smooth(46, 40, d) * f); c = mix(c, INK, ms); r[2] = g * (1 - ms); return (c, *r)
def eyep(t):
    s = 1 if t.p[:, 0].mean() > 0 else -1; q = (t.p - EY[s]) / ES[s]; d = np.linalg.norm(q * [1, .3, .91], axis=1) / 35; w = np.array([-s * 7., 0, 3]); p = np.hypot(q[:, 0] - w[0], (q[:, 2] - w[2])); c = ramp(d, (0, (255, 255, 246)), (.7, (252, 255, 240)), (1.02, (196, 238, 240))).astype(float); pu = smooth(13, 10.5, p); c = mix(c, INK, pu); return c, None, 0 * d, .76 * (1 - pu), 0 * d
def throatp(t): d = np.linalg.norm((t.p - MO) * [1, .2, 1], axis=1) / 24; return ramp(d, (0, (54, 8, 40)), (.6, (96, 18, 52)), (1.05, (30, 10, 50))).astype(float), None, 0 * d, 0 * d, 0 * d
def lipp(t): L = (.55 + .6 * sun(t.n))[:, None]; return np.clip(np.array([244., 104, 78]) * L, 0, 255), None, .5 + 0 * t.ao, .20 + 0 * t.ao, 0 * t.ao
def bellp(t):
    c, *r = iron(t, [(74, 14, 12), (158, 48, 28), (226, 96, 58), (255, 176, 124)], (255, 214, 160), (44, 8, 10), plate=60, gloss=.9, rust=.10); z = t.p[:, 2] + 6 * (noise(t.p, 40, 3, 2) - .5); L = (.45 + .75 * sun(t.n))[:, None]
    lip = np.maximum(smooth(9, 4, np.abs(z - 54)), .8 * smooth(8, 3, np.abs(z - 196))); c = mix(c, np.array([255., 218, 150]) * L, lip * .9); c = mix(c, INK, np.maximum(smooth(7, 2, np.abs(z - 90)), .7 * smooth(6, 2, np.abs(z - 182))) * .75); c = mix(c, INK, smooth(236, 262, t.p[:, 2]) * .7); r[2] = np.maximum(r[2], .20 * smooth(.2, .6, t.ao)); return (c, *r)
def armp(t): return water(t, smooth(100, 150, np.abs(t.p[:, 0])))      # deep blue at the shoulder, white mitts
PAINT = {"bell": bellp, "head": headp, "lips": lipp, "throat": throatp, "eye_l": eyep, "eye_r": eyep, "arm_l": armp, "arm_r": armp, "leg_l": water, "leg_r": water}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 110)), ("head", 1, (0, 0, 280)), ("curl", 2, (-2, 10, 552)), ("arm_l", 1, (70, 0, 242)), ("fore_l", 4, (122, -4, 210)), ("arm_r", 1, (-70, 0, 242)), ("fore_r", 6, (-122, -4, 210)), ("leg_l", 0, (58, 2, 86)), ("leg_r", 0, (-58, 2, 86))]
