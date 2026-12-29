"""The penny, hall 5's small one: a fat old copper coin with a scowl and a coin slot for a mouth. Hundreds of them walk down the hall."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells
from crowdkit import *
SCALE = 1.24 / 608; FAR = 420; TEX = 512
RC, ZC, TH = 200., 406., 78.; FD = np.array([0, -1., 0])
NICK = [(.72, .13, 34), (-2.55, .10, 20)]      # bites out of the edge: (angle from its left, half width, depth)
def bitten(m):
    v = m.V - [0, 0, ZC]; r = np.hypot(v[:, 0], v[:, 2]); a = np.arctan2(v[:, 2], v[:, 0])
    for a0, w, d in NICK: k = np.clip(1 - np.abs((a - a0 + math.pi) % math.tau - math.pi) / w, 0, 1) * smooth(110, 185, r) * d; r = r - k
    m.V = np.stack([np.cos(a) * r, v[:, 1], np.sin(a) * r + ZC], 1); return m
disc = turned([(0, -TH + 12), (RC - 44, -TH + 12), (RC - 36, -TH), (RC - 10, -TH), (RC, -TH + 12), (RC + 4, 0), (RC, TH - 12), (RC - 10, TH), (RC - 38, TH), (RC - 47, TH - 17), (0, TH - 13)], [0, 6, 5, 8, 8, 30, 8, 8, 6, 6, 0], (0, 0, ZC), FD, (0, 0, 1), seg=34, arc=0)
disc = (bitten(disc[0]), bitten(turned([(0, -TH), (RC - 8, -TH), (RC + 3, -TH + 22), (RC + 3, TH - 16), (RC - 10, TH), (RC - 38, TH), (RC - 48, TH - 17), (0, TH - 13)], 0, (0, 0, ZC), FD, (0, 0, 1), seg=34, arc=0)[1]))
YF = -(TH - 14)
EY = {s: np.array([s * 60, YF - 1, ZC + 18.]) for s in (1, -1)}
def eye(s): return turned([(39, -8), (36, 4), (0, 9)], [0, 5, 0], EY[s], FD, (0, 0, 1), seg=12, squash=(1, .92), arc=0)
brow = sweep([(-122, YF - 8, ZC + 88), (-62, YF - 14, ZC + 62), (0, YF - 20, ZC + 34), (62, YF - 14, ZC + 62), (122, YF - 8, ZC + 88)], [(-20, -16), (20, -16), (14, 16), (-14, 16)], 6, (0, -1, 0), lo=5, arc=0, smooth_=True)
nose = turned([(24, -10), (22, 10), (10, 18), (0, 19)], [0, 6, 5, 0], (0, YF, ZC - 26), FD, seg=7, arc=0)
def arm():
    c = Clay(8).line([(180, -20, 400), (222, -38, 362), (214, -78, 306)], [28, 28, 25], k=10); c.ball((206, -100, 276), (45, 46, 43), k=6); c.cap((178, -118, 292), (172, -128, 270), 17, 15, k=5)
    for i in range(3): c.cap((232 - i * 20, -128 - i * 5, 284), (228 - i * 20, -126 - i * 5, 254), 14, 13, k=3)
    return clay(c, 150, 2.2, 1)
STK = [(0, 46, 72), (50, 86, 60), (90, 128, 65), (132, 166, 56)]
LH = [(0, 0)] + [q for a, b, r in STK for q in ((r - 6, a), (r, a + 6), (r, b - 7), (r - 8, b), (46, b + 1))] + [(44, 215), (0, 218)]; LL = [(0, 0)] + [q for a, b, r in STK for q in ((r, a), (r, b))] + [(44, 212)]
leg = (turned(LH, 1.5, (80, -4, 0), seg=10, squash=(1, 1.12), hseg=10)[0], turned(LL, 0, (80, -4, 0), seg=10, squash=(1, 1.12), arc=0)[1])
A = arm()
parts = [Part("disc", disc, "copper", "body", 1.0), Part("eye_l", eye(1), "glow", "body", 1.3), Part("eye_r", eye(-1), "glow", "body", 1.3), Part("brow", brow, "gold", "body", 1.0), Part("nose", nose, "gold", "body", 1.0),
         Part("arm_l", A, "copper", bend_weights((-.1, -.55, -.8), (220, -42, 356), 14, "arm_l", "fore_l"), .8), Part("arm_r", mirrored(A), "copper", bend_weights((.1, -.55, -.8), (-220, -42, 356), 14, "arm_r", "fore_r"), .8), Part("leg_l", leg, "gold", "leg_l", .8), Part("leg_r", mirrored(leg), "gold", "leg_r", .8)]
from mimic import metal
CUT = [(54, 20, 12), (116, 46, 26), (164, 74, 42), (214, 124, 78)]; GOT = [(74, 58, 18), (166, 142, 52), (236, 214, 104), (255, 248, 184)]      # pale silver gold rims: hall 5 turns every warm gold the same orange
CO_ = lambda t: metal(t, CUT, (255, 196, 116), (44, 13, 3), vein=.30, vsize=60, pct=92, soft=.16, hi=.18, gloss=.7, ek=.6, chip=2); GO = lambda t: metal(t, GOT, (255, 252, 206), (54, 36, 10), vein=.0, pct=90, soft=.2, hi=.1, gloss=.7, ek=.7, chip=2)
def discp(t):
    c, *z = CO_(t); g = GO(t)[0]; x, y, h = t.p[:, 0], t.p[:, 1], t.p[:, 2] - ZC; r = np.hypot(x, h); a = np.arctan2(h, x); L = (.66 + .44 * sun(t.n))[:, None]; fr = y < 0; w = RC * 1.0
    for a0, wd, d in NICK: w = w - np.clip(1 - np.abs((a - a0 + math.pi) % math.tau - math.pi) / wd, 0, 1) * d
    face = np.abs(y) > TH - 24; rim = smooth(RC - 50, RC - 44, r); c = mix(c, g, rim)      # gold rim round a copper face
    br = .4 + .6 * smooth(.3, .55, noise(t.p, 34, 71, 2)); c = mix(c, np.array([255., 250, 200]) * L, smooth(9, 3, np.hypot(r - (w - 7), np.abs(y) - (TH - 5))) * br * .9); c = mix(c, np.array([70., 24, 4]), smooth(7, 2, np.abs(r - (RC - 46))) * face * .75)
    mill = np.abs(((a * 30 / math.tau) % 1) - .5); c = mix(c, c * .52, smooth(.36, .46, mill) * smooth(TH - 14, TH - 24, np.abs(y)) * .8)      # milled edge
    dots = np.hypot((((a * 26 / math.tau) % 1) - .5) * math.tau * (RC - 66) / 26, r - (RC - 66)); c = mix(c, np.array([255., 186, 96]) * L, smooth(9, 6, dots) * face * .8); c = mix(c, np.array([92., 32, 8]), smooth(13, 9.5, dots) * smooth(6, 9, dots) * face * .5)
    e = np.zeros(len(x)); m = fr * face; mz = h + 86 + 22 * (np.abs(x) / 90) ** 2      # the slot, turned down at the corners
    d = np.maximum(np.abs(mz) - 15, np.abs(x) - 92); q = smooth(1.5, -1.5, d) * m; c = mix(c, np.array([64., 20, 4]), smooth(9, 2, d) * m * .8); teeth = smooth(.40, .33, np.abs(((x / 31) % 1) - .5)); c = mix(c, np.array([30., 8, 3]), q); gl = q * teeth * smooth(17, 9, np.abs(mz)); c = mix(c, np.array([255., 186, 52]), gl); e = gl * .9
    for s in (1, -1): dd = np.linalg.norm(t.p - EY[s], axis=1); c = mix(c, np.array([255., 150, 40]), smooth(76, 38, dd) * m * .45)
    b = (~fr) * face; k = np.minimum(np.abs(np.hypot(x, h - 26) - 40), 1e3); bar = np.where((np.abs(x) < 15) & (h < -10) & (h > -112), 0, 1e3); c = mix(c, np.array([92., 32, 8]), np.maximum(smooth(11, 7, k), bar < 1) * b * .8)      # a keyhole on the back
    return c, z[0], z[1], np.maximum(e, rim * .20 * smooth(.2, .6, t.ao)), z[3]
def eyep(t): d = np.linalg.norm((t.p - EY[1 if t.p[0, 0] > 0 else -1]) * [1, 0, 1.08], axis=1) / 37; return ramp(d, (0, (255, 250, 190)), (.5, (255, 226, 90)), (.86, (255, 176, 26)), (1.05, (236, 104, 6))).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
def legp(t):
    c, *z = GO(t); h = t.p[:, 2]; L = (.66 + .44 * sun(t.n))[:, None]; br = .5 + .5 * smooth(.3, .55, noise(t.p, 24, 41, 2)); e = np.max([smooth(6, 2.5, np.abs(h - q)) for a, b, r in STK for q in (b - 4, a + 3)], 0); g = np.max([smooth(4.5, 2, np.abs(h - b - 2)) for a, b, r in STK], 0); k = ((h > 48) & (h < 88)) | (h > 130)
    c = np.where(k[:, None], CO_(t)[0], c); c = mix(c, np.array([255., 226, 122]) * L, e * br * .75); c = mix(c, np.array([64., 24, 2]), g * .85); return np.where((k & (h < 180))[:, None], c * [.86, .72, .62], c), z[0], z[1], .20 * smooth(.2, .6, t.ao), z[3]
PAINT = {"disc": discp, "eye_l": eyep, "eye_r": eyep, "brow": GO, "nose": GO, "arm_l": CO_, "arm_r": CO_, "leg_l": legp, "leg_r": legp}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 214)), ("arm_l", 1, (182, -20, 400)), ("fore_l", 2, (220, -42, 356)), ("arm_r", 1, (-182, -20, 400)), ("fore_r", 4, (-220, -42, 356)), ("leg_l", 0, (80, -4, 204)), ("leg_r", 0, (-80, -4, 204))]
