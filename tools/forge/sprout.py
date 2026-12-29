"""The sprout: hall 3's small crowd monster, a seedling that pulled itself out of the ground. Same wood, leaves and petals as the briar."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise
from crowdkit import *
from briar import leafshape, thorn, vine, thornp, D2
SCALE = 1.24 / 640; FAR = 300; TEX = 512; F = -math.pi / 2
# a fat closed bud, its petals wrapped round each other to a curled point
BR = [(262, 58), (282, 104), (320, 138), (368, 148), (420, 134), (472, 102), (524, 64), (572, 32), (612, 16), (640, 5)]
def tipx(z): return 26 * smooth(500, 640, z), 20 * smooth(520, 640, z)
rows = []
for z, r in BR: a, b = tipx(z); rows.append((z, a - r, a + r, b - r * .96, b + r * .96))
bud = bodyform(rows, seg=11, lo_rows=9, n=2.0, hseg=420)
def wrapf(V):      # the edges of the petals run up round the bud in a slow spiral
    z = V[:, 2]; tx, ty = tipx(z); a = np.arctan2(V[:, 1] - ty, V[:, 0] - tx); s = (a / math.tau + .5) * 4 + (z - 262) / 378 * 1.7 + .10; return s % 1, z
def carve(V, N): f, z = wrapf(V); k = smooth(300, 360, z) * smooth(640, 590, z); return (np.where(f < .10, f / .10, 1 - (f - .10) / .90) - .5) * 15 * k
bud[0].push(carve)
EY = {}
for g in (1, -1): a = F + g * .44; EY[g] = bud[0].at(np.array([396.]), np.array([a]))[0]
def eye(g): p = EY[g]; d = unit(np.array([p[0], p[1], 6.])); return turned([(42, -12), (39, 4), (0, 13)], [0, 6, 0], p, d, (-g * .20, 0, 1), seg=10, squash=(.94, 1.12), arc=0)
eyes = group([eye(1), eye(-1)])
# green sepals hold the bud from below like a ragged collar
def sepal(a, top, w, fl):
    zr, rr = np.array(BR).T
    def fn(u, v):
        q = 2 * u - 1; k = np.sin(math.pi * np.clip(v, 0, 1) ** .62) ** .8 + .30 * (1 - v) + .03; z = 256 + (top - 256) * v; r = np.interp(z, zr, rr) + 9 + fl * v ** 2.6 + 7 * q * q * v; an = a + q * k * w / np.maximum(r, 60); return np.stack([r * np.cos(an), r * np.sin(an), z - 10 * v ** 3 * fl / 40], -1)
    return shell(fn, 4, 4, 8, (60, 80))
SEP = [sepal(F + math.tau * i / 5, [284, 372, 420, 420, 372][i], [44, 58, 66, 66, 58][i], [22, 46, 40, 40, 46][i]) for i in range(5)]
sepals = group(SEP)
stem = limb([(0, 6, 176), (0, 2, 220), (0, 0, 274)], [34, 32, 40], lo=3, seg=7)
def ball():      # the clod of root it stands on
    c = Clay(9).ball((0, 0, 150), (84, 76, 66)); rng = np.random.default_rng(4)
    for i in range(9): a = math.tau * i / 9 + .2; w = rng.uniform(.5, 1.1); c.line([(30 * math.cos(a), 28 * math.sin(a), 212), (80 * math.cos(a + .2 * w), 74 * math.sin(a + .2 * w), 168), (86 * math.cos(a + .5 * w), 78 * math.sin(a + .5 * w), 128), (52 * math.cos(a + .9 * w), 46 * math.sin(a + .9 * w), 90)], [15, 17, 15, 9], k=5)
    return clay(c, 210, 2.4, 1)
def leg():
    c = Clay(8).line([(44, 0, 128), (62, 4, 78), (66, -4, 34)], [34, 30, 34]); c.ball((68, -14, 20), (42, 54, 28), k=10)
    for x, l in ((-26, 34), (2, 44), (30, 36)): c.line([(68 + x * .7, -48, 18), (68 + x * 1.3, -56 - l * .5, 12), (68 + x * 1.5, -58 - l * .8, 14)], [16, 13, 6], k=6)
    c.box((68, -10, -60), (120, 120, 60), 0, k=0, cut=True); return clay(c, 150, 2.4, 1)
from briar import lifted
LEG = leg()
stalk = limb([(60, 0, 196), (108, -4, 206), (150, -8, 188)], [17, 14, 12], lo=3, seg=6)
LB, LT = np.array([140, -8, 192.]), np.array([318, -40, 150.])
leaf = leafshape(LB, LT, (.25, .62, .78), 92, 26, 4, 5, 8, (70, 100))
arm = group([stalk, leaf])
TB = group([thorn((0, 78, 250), (0, 1, .5), 30, 13), thorn((-40, 60, 226), (-.8, .8, .4), 26, 12), thorn((44, 58, 222), (.8, .8, .3), 24, 12), thorn((30, -70, 218), (.3, -1, .2), 24, 11), thorn((-22, -78, 150), (-.2, -1, .1), 20, 11)])
def aw(V): k = smooth(116, 150, np.abs(V[:, 0])); return [("arm_l", 1 - k), ("fore_l", k)]
def ar(V): return [(n[:-1] + "r", w) for n, w in aw(V)]
def bw(V): k = smooth(470, 560, V[:, 2]); return [("head", 1 - k), ("tip", k)]
parts = [Part("bud", bud, "bud", bw, 1.3), Part("eyes", eyes, "eye", "head", 1.2, noao=True), Part("sepals", sepals, "leaf", "head", .9, sheet=40), Part("stem", stem, "vine", "body", .5), Part("ball", ball(), "root", "body", .8), Part("leg_l", LEG, "root", "leg_l", .8), Part("leg_r", mirrored(LEG), "root", "leg_r", .8),
         Part("arm_l", arm, "leaf", aw, 1, sheet=40), Part("arm_r", mirrored(arm), "leaf", ar, 1, sheet=40), Part("tb", TB, "thorn", "body", .5)]
LG = [(30, 62, 8), (86, 150, 20), (160, 214, 44), (226, 248, 120)]
def budp(t):
    f, z = wrapf(t.p); st = noise(np.stack([f * 60, 0 * f, z * .16], 1), 7, t.seed, 2) - .5; h = np.clip((z - 270) / 360, 0, 1); lt = .10 + .56 * sun(t.n) ** 1.1 + .26 * st + .12 * h; lt = lt * (.45 + .55 * smooth(.1, .9, t.ao)); c = ramp(lt, (0, (120, 14, 92)), (.24, (226, 40, 150)), (.48, (255, 84, 178)), (.74, (255, 138, 206)), (1, (255, 214, 238))).astype(float)
    k = smooth(290, 340, z) * smooth(645, 620, z); c = mix(c, np.array([255., 176, 136]) * (.62 + .45 * sun(t.n))[:, None], smooth(.055, .10, f) * smooth(.24, .17, f) * k * .9); c = mix(c, np.array([40., 6, 34]), (smooth(.93, 1, f) + smooth(.05, .0, f)) * k * .8); c = mix(c, np.array([255., 196, 150]), smooth(560, 640, z) * .75)
    d = np.min([np.linalg.norm((t.p - e) * [1, .5, .74], axis=1) for e in EY.values()], 0); c = mix(c, np.array([96., 4, 66]), smooth(54, 45, d) * .9)
    x, y = t.p[:, 0], t.p[:, 2] - 322 - 26 * (t.p[:, 0] / 70) ** 2; fr = t.p[:, 1] < -40; w = np.sqrt(np.clip(1 - (x / 74) ** 2, 0, 1)); m = smooth(2, -2, np.maximum(y - 3 * w, -y - 25 * w)) * fr * (np.abs(x) < 74); c = mix(c, np.array([48., 2, 26]), m); fg = np.max([smooth(1.5, -1.5, np.maximum(y - 2 * w, -(y + 20) + np.abs(x - q) * 1.55)) for q in (-40, -14, 14, 40)], 0) * m; c = mix(c, np.array([255., 250, 226]), fg); c = mix(c, c * .5, smooth(330, 280, z) * .5); return c, None, 0 * lt, 0 * lt, 0 * lt
def eyep(t):      # big yellow eyes squeezed by a sly lid
    d = np.min([np.linalg.norm((t.p - e) * [1, .3, .88], axis=1) for e in EY.values()], 0) / 40; c = ramp(d, (0, (255, 252, 180)), (.6, (255, 236, 90)), (.9, (255, 190, 30)), (1.05, (240, 120, 8))).astype(float); q = np.min([np.hypot((t.p[:, 0] - e[0] * .80), (t.p[:, 2] - e[2] + 5)) for e in EY.values()], 0); pu = smooth(13, 11, q); c = mix(c, np.array([40., 4, 26]), pu); li = smooth(-1.5, 1.5, t.p[:, 2] - 396 - 12 - .30 * np.abs(t.p[:, 0]) + 12); c = mix(c, np.array([150., 20, 104]), li); return c, None, 0 * d, .78 * (1 - pu) * (1 - li), 0 * d
def leafp(t): c, *r = vine(t, LG); f = np.clip(rel(t.fine, 93), 0, 1); c = mix(c, np.array([214., 232, 130]), f * .6 * smooth(.3, .7, t.ao)); return (c, *r)
def armp(t):
    c, *r = leafp(t); x = t.p * [1 if t.p[:, 0].mean() > 0 else -1, 1, 1]; ax = unit(LT - LB); q = x - LB; l = q @ ax; s = np.linalg.norm(q - l[:, None] * ax, axis=1) * np.sign(q @ np.cross([0, 0, 1.], ax)); on = smooth(4, 16, l); c = mix(c, np.array([206., 224, 120]), smooth(5.5, 2.5, np.abs(s)) * on * .75); w = np.abs(((l + np.abs(s) * -.7) / 25) % 1 - .5); c = mix(c, c * .58, smooth(.40, .5, w) * on * .6); return (c, *r)
def rootp(t):
    g = noise(t.p * [1, 1, .35], 13, t.seed, 2) - .5; f = np.clip(rel(t.fine, 95), -1, 1); b = np.clip(rel(t.broad, 92), -1, 1); v = .05 + .72 * sun(t.n) ** 1.2 + .26 * g + .10 * b; v = v * (.22 + .78 * smooth(.1, .95, t.ao)); c = ramp(v, (0, (44, 20, 10)), (.32, (106, 54, 22)), (.60, (170, 98, 42)), (.95, (234, 164, 88))).astype(float); return mix(c, np.array([26., 10, 6]), np.clip(smooth(.45, .12, t.near) * .6 + smooth(.3, .9, -f) * .5, 0, 1)), None, 0 * v, 0 * v, 0 * v
PAINT = {"bud": budp, "eyes": eyep, "sepals": leafp, "stem": lambda t: vine(t, LG), "ball": rootp, "leg_l": rootp, "leg_r": rootp, "arm_l": armp, "arm_r": armp, "tb": thornp}
for k_, g_ in (("bud", (1.40, 1.30, 1.22)), ("sepals", (1.3, 1.25, 1.1)), ("arm_l", (1.1, 1.1, 1)), ("arm_r", (1.1, 1.1, 1)), ("ball", (1.15,) * 3), ("leg_l", (1.15,) * 3), ("leg_r", (1.15,) * 3)): PAINT[k_] = lifted(PAINT[k_], g_)
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 120)), ("head", 1, (0, 0, 258)), ("tip", 2, (0, 0, 500)), ("arm_l", 1, (62, 0, 196)), ("fore_l", 4, (138, -8, 192)), ("arm_r", 1, (-62, 0, 196)), ("fore_r", 6, (-138, -8, 192)), ("leg_l", 0, (50, 0, 112)), ("leg_r", 0, (-50, 0, 112))]
