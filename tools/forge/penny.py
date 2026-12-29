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
brow = sweep([(-128, YF - 8, ZC + 100), (-64, YF - 16, ZC + 70), (0, YF - 24, ZC + 32), (64, YF - 16, ZC + 70), (128, YF - 8, ZC + 100)], [(-22, -21), (22, -21), (15, 21), (-15, 21)], 6, (0, -1, 0), lo=5, arc=0, smooth_=True)
nose = turned([(24, -10), (22, 10), (10, 18), (0, 19)], [0, 6, 5, 0], (0, YF, ZC - 26), FD, seg=7, arc=0)
def arm():
    """A short dark sleeve out of the rim, and a big glove with a pale cuff."""
    c = Clay(8).line([(172, -10, 404), (222, -32, 372), (220, -62, 330)], [31, 32, 30], k=10); return clay(c, 60, 2.4, 1)
def glove():
    c = Clay(10).ball((214, -92, 272), (58, 60, 55)).cap((176, -118, 296), (166, -134, 266), 22, 19, k=6)
    for i in range(3): c.cap((246 - i * 27, -136 - i * 4, 286), (240 - i * 27, -128 - i * 4, 244), 19, 17, k=4)
    return clay(c, 150, 2.4, 1)
cuffg = turned([(0, -16), (42, -16), (48, 0), (42, 16), (0, 16)], [0, 5, 6, 5, 0], (220, -68, 318), unit(np.array([-.05, -.42, -.85])), seg=9, arc=0)
def boot():
    """A sturdy boot: round toe, thick shaft, rolled top."""
    c = Clay(16).cap((80, 14, 60), (80, 6, 176), 50, 47).ball((82, -34, 40), (56, 78, 44), k=20).ball((80, 26, 34), (48, 44, 38), k=14); c.box((80, 0, -40), (120, 160, 40), 0, k=0, cut=True); return clay(c, 118, 2.4, 1)
top_ = turned([(0, 146), (56, 146), (64, 162), (57, 180), (0, 180)], [0, 6, 7, 6, 0], (80, 4, 0), seg=9, arc=0)
thigh = turned([(0, 160), (40, 160), (44, 236), (0, 240)], [0, 0, 4, 0], (80, 2, 0), seg=7, arc=0)
A, Gl, Bt = arm(), glove(), boot()
parts = [Part("disc", disc, "copper", "body", 1.0), Part("eye_l", eye(1), "glow", "body", 1.3), Part("eye_r", eye(-1), "glow", "body", 1.3), Part("brow", brow, "gold", "body", 1.0), Part("nose", nose, "gold", "body", 1.0),
         Part("arm_l", A, "copper", bend_weights((-.1, -.55, -.8), (220, -42, 356), 14, "arm_l", "fore_l"), .8), Part("arm_r", mirrored(A), "copper", bend_weights((.1, -.55, -.8), (-220, -42, 356), 14, "arm_r", "fore_r"), .8), *[Part(n + sd, q if sd == "l" else mirrored(q), "copper", b + sd, r) for sd in "lr" for n, q, b, r in (("glove_", Gl, "fore_", .95), ("cuffg_", cuffg, "fore_", .7), ("boot_", Bt, "leg_", .9), ("top_", top_, "leg_", .7), ("thigh_", thigh, "leg_", .5))]]
from mimic import metal
RIM = [(26, 12, 14), (62, 30, 26), (108, 60, 40), (178, 116, 70)]; GOT = [(150, 118, 40), (240, 210, 92), (255, 240, 158), (255, 254, 222)]      # a pale bright face in a dark rim: that parts it from gold light and from teal
CO_ = lambda t: metal(t, RIM, (232, 164, 96), (20, 8, 8), vein=.0, pct=92, soft=.16, hi=.18, gloss=.7, ek=.8, chip=2); GO = lambda t: metal(t, GOT, (255, 253, 220), (92, 62, 18), vein=.0, pct=90, soft=.2, hi=.1, gloss=.7, ek=.7, chip=2)
LEA = [(26, 12, 22), (64, 28, 44), (108, 48, 66), (168, 88, 98)]; lea = lambda t: heavy(t, LEA, (214, 128, 124), (14, 5, 10)); cream = lambda t: heavy(t, [(110, 84, 62), (182, 152, 112), (232, 208, 164), (255, 242, 210)], (255, 250, 228), (60, 40, 30))
def discp(t):
    g, *z = CO_(t); c = GO(t)[0]; x, y, h = t.p[:, 0], t.p[:, 1], t.p[:, 2] - ZC; r = np.hypot(x, h); a = np.arctan2(h, x); L = (.66 + .44 * sun(t.n))[:, None]; fr = y < 0; w = RC * 1.0
    for a0, wd, d in NICK: w = w - np.clip(1 - np.abs((a - a0 + math.pi) % math.tau - math.pi) / wd, 0, 1) * d
    face = np.abs(y) > TH - 24; rim = smooth(RC - 50, RC - 44, r) * smooth(w + 1, w - 5, r) * face; c = mix(c, g, rim)      # a dark raised lip round a pale face, and the edge of the coin is gold again
    br = .4 + .6 * smooth(.3, .55, noise(t.p, 34, 71, 2)); c = mix(c, np.array([240., 176, 104]) * L, smooth(9, 3, np.hypot(r - (w - 7), np.abs(y) - (TH - 5))) * br * .9); c = mix(c, np.array([70., 24, 4]), smooth(7, 2, np.abs(r - (RC - 46))) * face * .75)
    mill = np.abs(((a * 30 / math.tau) % 1) - .5); c = mix(c, c * [.50, .40, .30], smooth(.30, .40, mill) * smooth(TH - 14, TH - 24, np.abs(y)) * .8)      # milled edge
    dots = np.hypot((((a * 26 / math.tau) % 1) - .5) * math.tau * (RC - 66) / 26, r - (RC - 66)); c = mix(c, np.array([176., 128, 48]), smooth(9, 6, dots) * face * .55)
    e = np.zeros(len(x)); m = fr * face; mz = h + 86 + 22 * (np.abs(x) / 90) ** 2      # the slot, turned down at the corners
    d = np.maximum(np.abs(mz) - 19, np.abs(x) - 92); q = smooth(1.5, -1.5, d) * m; c = mix(c, np.array([64., 20, 4]), smooth(9, 2, d) * m * .8); teeth = smooth(.40, .33, np.abs(((x / 31) % 1) - .5)); c = mix(c, np.array([30., 8, 3]), q); gl = q * teeth * smooth(17, 11, np.abs(mz)); c = mix(c, np.array([255., 246, 214]), gl); e = gl * .35
    for s in (1, -1): dd = np.linalg.norm(t.p - EY[s], axis=1); c = mix(c, np.array([58., 22, 12]), smooth(54, 47, dd) * m)
    b = (~fr) * face; k = np.minimum(np.abs(np.hypot(x, h - 26) - 40), 1e3); bar = np.where((np.abs(x) < 15) & (h < -10) & (h > -112), 0, 1e3); c = mix(c, np.array([92., 32, 8]), np.maximum(smooth(11, 7, k), bar < 1) * b * .8)      # a keyhole on the back
    return c, z[0], z[1], np.maximum(e, (1 - rim) * np.where(fr & face, .30, .12) * smooth(.2, .6, t.ao)), z[3]
def eyep(t):      # white hot with a small black pupil that squints inward
    q = t.p - EY[1 if t.p[0, 0] > 0 else -1]; g = 1 if t.p[0, 0] > 0 else -1; d = np.linalg.norm(q * [1, 0, 1.08], axis=1) / 37; c = ramp(d, (0, (255, 252, 226)), (.6, (255, 240, 170)), (.95, (255, 196, 70)), (1.1, (190, 90, 20))).astype(float); u = np.hypot(q[:, 0] + 9 * g, q[:, 2] + 8); k = smooth(13, 9, u); return mix(c, np.array([30., 8, 10]), k), None, 0 * d, .78 * (1 - k), 0 * d
PAINT = {"disc": discp, "eye_l": eyep, "eye_r": eyep, "brow": CO_, "nose": GO, **{n + sd: f for sd in "lr" for n, f in (("arm_", CO_), ("glove_", lea), ("cuffg_", cream), ("boot_", lea), ("top_", cream), ("thigh_", CO_))}}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 214)), ("arm_l", 1, (182, -20, 400)), ("fore_l", 2, (220, -42, 356)), ("arm_r", 1, (-182, -20, 400)), ("fore_r", 4, (-220, -42, 356)), ("leg_l", 0, (80, -4, 204)), ("leg_r", 0, (-80, -4, 204))]
