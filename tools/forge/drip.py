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
BELL = [(106, -112, 112, -106, 106), (119, -115, 115, -109, 109), (133, -106, 106, -100, 100), (142, -95, 95, -90, 90), (180, -86, 86, -81, 81), (222, -78, 78, -74, 74), (254, -66, 66, -63, 63), (284, -42, 42, -40, 40)]
bell = bodyform(BELL, seg=16, n=2.0, hseg=420)
def arm(): return clay(Clay(12).line([(64, 0, 246), (122, -4, 210), (172, -14, 162)], [25, 22, 25]).ball((186, -18, 142), (39, 38, 42), k=10), 110, 2.6, 1)
def leg(): c = Clay(12).cap((50, 4, 128), (54, 0, 34), 23, 29); c.ball((60, -26, 24), (47, 66, 33), k=12); c.box((60, -10, -40), (90, 90, 40), 0, k=2, cut=True); return clay(c, 90, 2.6, 1)
A, G = arm(), leg()
def crw(V): k = smooth(520, 600, V[:, 2]); return [("head", 1 - k), ("curl", k)]
parts = [Part("bell", bell, "bronze", "body", 1.0), Part("head", crest(), "water", crw, 1.05, reach=20), Part("lips", lips, "water", "head", 1.1), Part("throat", throat, "eye", "head", 1.0, noao=True), Part("eye_l", lens(1), "eye", "head", 1.3, noao=True), Part("eye_r", lens(-1), "eye", "head", 1.3, noao=True),
         Part("arm_l", A, "water", bend_weights((.72, 0, -.69), (122, -4, 210), 15, "arm_l", "fore_l"), .9), Part("arm_r", mirrored(A), "water", bend_weights((-.72, 0, -.69), (-122, -4, 210), 15, "arm_r", "fore_r"), .9), Part("leg_l", G, "water", "leg_l", .8), Part("leg_r", mirrored(G), "water", "leg_r", .8)]
SEA = ((26, 8, 92), (48, 34, 176), (62, 84, 240), (128, 160, 255)); INK = np.array([12., 4, 44]); FRONT = unit(np.array([0, -.93, .36]))
def water(t, k=None):
    """One clean drop of deep water: dark blue inside, violet below, and a thin bright edge where you can see through it."""
    n = t.n; ao = .45 + .55 * t.ao; v = .10 + .50 * sun(n) ** 1.3 + .10 * (noise(t.p, 90, t.seed, 2) - .5); v = v * (.4 + .6 * smooth(.1, .9, ao)); c = ramp(v, *zip((0, .30, .60, .95), SEA)).astype(float)
    dn = smooth(.1, -.7, n[:, 2]); c = mix(c, np.array([104., 40, 190]) * (.45 + .5 * ao)[:, None], dn * .75)      # violet in its shade
    f = np.clip(1 - np.abs(n @ FRONT), 0, 1); side = smooth(-.05, -.25, n @ FRONT); thin = smooth(.36, .70, f) * (1 - side); rim = smooth(.58, .78, f) * (1 - side) * smooth(.2, .6, t.ao)
    c = mix(c, np.array([124., 160, 255]), thin * .65); c = mix(c, np.array([226., 236, 255]), rim * .92); s = shine(n, 40) ** 2 * smooth(.4, .8, ao); c = c + (s * 1.3)[:, None] * np.array([190, 200, 215.]); return np.clip(c, 0, 255), None, 1.0 + 0 * v, np.maximum(.10 + .46 * rim, .20 * thin), 0 * v
def headp(t):
    f = t.p[:, 1] < 0; c, *r = water(t); g = r[2]; p = t.p
    glint = np.maximum(smooth(1.06, .92, np.hypot((p[:, 0] + 62 + .42 * (p[:, 2] - 506)) / 19, (p[:, 2] - 506) / 37)), smooth(1.1, .9, np.hypot((p[:, 0] + 104) / 11, (p[:, 2] - 452) / 13))) * f      # one hard window of light on it
    low = smooth(24, 0, np.abs(np.hypot(p[:, 0] / 148, (p[:, 2] - 392) / 122) - .86) * 130) * smooth(372, 318, p[:, 2]) * smooth(-40, 60, p[:, 0]) * f; c = mix(c, np.array([150., 186, 255]), low * .9)      # and the light that comes out below, on the other side
    c = mix(c, np.array([255., 255, 255]), glint); g = np.maximum(np.maximum(g, .30 * low), .70 * glint); ms = np.zeros(len(c))
    for s in (1, -1): d = np.linalg.norm((p - EY[s]) * [1, .5, .91], axis=1) / ES[s]; ms = np.maximum(ms, smooth(52, 45, d) * f)
    d = np.linalg.norm((p - MO) * [1, .5, 1], axis=1); ms = np.maximum(ms, smooth(45, 40, d) * f); c = mix(c, INK, ms); r[2] = g * (1 - ms); return (c, *r)
def eyep(t):
    s = 1 if t.p[:, 0].mean() > 0 else -1; q = (t.p - EY[s]) / ES[s]; d = np.linalg.norm(q * [1, .3, .91], axis=1) / 35; w = np.array([-s * 7., 0, 3]); p = np.hypot(q[:, 0] - w[0], (q[:, 2] - w[2])); c = ramp(d, (0, (255, 255, 246)), (.7, (252, 255, 240)), (1.02, (196, 238, 240))).astype(float); pu = smooth(13, 10.5, p); c = mix(c, INK, pu); return c, None, 0 * d, .76 * (1 - pu), 0 * d
def throatp(t): d = np.linalg.norm((t.p - MO) * [1, .2, 1], axis=1) / 24; return ramp(d, (0, (54, 8, 40)), (.6, (96, 18, 52)), (1.05, (30, 10, 50))).astype(float), None, 0 * d, 0 * d, 0 * d
def lipp(t): L = (.55 + .6 * sun(t.n))[:, None]; return np.clip(np.array([244., 104, 78]) * L, 0, 255), None, .5 + 0 * t.ao, .20 + 0 * t.ao, 0 * t.ao
def bellp(t):
    c, *r = iron(t, [(48, 14, 20), (112, 40, 34), (176, 78, 48), (238, 146, 92)], (255, 206, 150), (26, 6, 14), plate=60, gloss=.9, rust=.10); z = t.p[:, 2] + 6 * (noise(t.p, 40, 3, 2) - .5); L = (.45 + .75 * sun(t.n))[:, None]
    lip = np.maximum(smooth(9, 4, np.abs(z - 114)), .8 * smooth(8, 3, np.abs(z - 214))); c = mix(c, np.array([255., 206, 120]) * L, lip * .9); c = mix(c, INK, np.maximum(smooth(7, 2, np.abs(z - 144)), .7 * smooth(6, 2, np.abs(z - 200))) * .75); c = mix(c, INK, smooth(236, 262, t.p[:, 2]) * .7); r[2] = np.maximum(r[2], .20 * smooth(.2, .6, t.ao)); return (c, *r)
def armp(t): return water(t)
PAINT = {"bell": bellp, "head": headp, "lips": lipp, "throat": throatp, "eye_l": eyep, "eye_r": eyep, "arm_l": armp, "arm_r": armp, "leg_l": water, "leg_r": water}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 130)), ("head", 1, (0, 0, 280)), ("curl", 2, (-2, 10, 552)), ("arm_l", 1, (70, 0, 242)), ("fore_l", 4, (122, -4, 210)), ("arm_r", 1, (-70, 0, 242)), ("fore_r", 6, (-122, -4, 210)), ("leg_l", 0, (52, 2, 124)), ("leg_r", 0, (-52, 2, 124))]
