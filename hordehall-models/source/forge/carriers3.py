"""What the smith, the crankman and the plater share: cloth without a hood in it, skin, eyes, legs and boots. Each has a body of his own in his own file."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, line_dist
from crowdkit import *
import porter
from porter import SCALE, BRZ, GOLD, STEEL, DARKI, LEA, HOSE, SHAFT, BRASS, TONES, spill, lift, bar2
F = -math.pi / 2
def wool(kind, own=.22, tones=None):
    T, E, K = tones or TONES[kind]; base = lambda t: heavy(t, T, E, K, fuzz=.10); E = np.asarray(E, float)
    def f(t):
        c, *q = base(t); w = np.stack([noise(t.p, 90, 11 + i, 1) for i in range(3)], 1) * 50; r = noise((t.p + w) * [1, 1, .30], 30, 21, 2); k = smooth(.46, .22, r); L = (.89 + .20 * smooth(.25, .75, noise(t.p, 120, 31, 2))) * (.82 + .20 * smooth(110, 420, t.p[:, 2]))
        c = c * L[:, None]; c = mix(c, c * .62, k * .28); c = mix(c, E, smooth(.58, .82, r) * np.clip(sun(t.n), 0, 1) * smooth(.4, .9, t.ao) * .14); q[2] = own * smooth(.2, .6, t.ao); return (c, *q)
    return f
def striped(base, dist, col, w0=8, w1=24):
    col = np.array(col, float)
    def f(t): c, *q = base(t); d = dist(t.p); on = smooth(w0 - 2, w0 + 1, d) * smooth(w1 + 2, w1 - 1, d); L = (.34 + .74 * sun(t.n)) * (.45 + .55 * t.ao); c = mix(c, c * .5, smooth(w0 - 6, w0 - 1, d) * smooth(w1 + 6, w1 + 1, d) * (1 - on) * .8); return (mix(c, col * L[:, None], on), *q)
    return f
SK = [(112, 48, 28), (196, 104, 64), (242, 158, 106), (255, 210, 158)]
def skin_(t): c, *r = wax(t, SK, (210, 90, 60), (98, 42, 28), gloss=.30, soft=.30); r[2] = .16 * smooth(.2, .6, t.ao); return (c, *r)
def eyeballs(cx, cz, r, pr, look=(0, 0), white=(255, 248, 226), iris=(30, 14, 10), lid=None):
    """White eyes with a pupil and one light. lid(x, z) > 0 is covered by a dark lid; x is counted outward from the nose."""
    def f(t):
        s = np.sign(t.p[:, 0]); x = np.abs(t.p[:, 0]) - cx; z = t.p[:, 2] - cz; c = np.tile(np.array(white, float), (len(x), 1)); d = np.hypot(x - look[0] * s, z - look[1]); c = mix(c, np.array(iris, float), smooth(pr + 1.2, pr - 1.2, d)); c = mix(c, np.array([255., 255, 255]), smooth(pr * .36 + 1, pr * .36 - 1, np.hypot(t.p[:, 0] - s * cx - look[0] + pr * .35, z - look[1] - pr * .4)))
        e = .55 * (1 - smooth(pr + 1.2, pr - 1.2, d))
        if lid is not None: k = smooth(-1.2, 1.2, lid(x, z)); c = mix(c, np.array([44., 18, 12]), k); e = e * (1 - k)
        return c, None, 0 * x + .4, e, 0 * x
    return f
def legs(x=82, r=31, boot_w=1.0):
    leg = limb([(x - 2, 24, 196), (x - 1, 16, 140), (x, 12, 92)], [r + 6, r + 3, r], lo=3, seg=7)
    b_ = Clay(12).cap((x, 14, 88), (x, 12, 56), 46 * boot_w, 47 * boot_w).cap((x, -26, 42), (x, -88, 36), 48 * boot_w, 45 * boot_w); b_.box((x, -40, -40), (100, 150, 40), 0, k=0, cut=True); boot = clay(b_, 150, 2.6, 1); sole = turned([(0, 0), (54, 0), (56, 5), (56, 16), (50, 20), (0, 20)], [0, 3, 3, 3, 3, 0], (x, -38, 0), seg=12, squash=(boot_w, 1.62), arc=0)
    return leg, boot, sole
def ankle(sd): return lambda V: (lambda k: [("foot_" + sd, 1 - k), ("shin_" + sd, k)])(smooth(78, 118, V[:, 2]))
def leg_parts(x=82, r=31, boot_w=1.0):
    a, b, c = legs(x, r, boot_w); P = []
    for sd, g in (("l", 1), ("r", -1)): m = (lambda p: p) if g > 0 else mirrored; P += [Part("hose_" + sd, m(a), "hose", "shin_" + sd, .5), Part("boot_" + sd, m(b), "boot", ankle(sd), .7), Part("sole_" + sd, m(c), "boot", "foot_" + sd, .7)]
    return P
def leg_bones(names, x=82):
    r = names.index("root"); n = len(names); return [("leg_l", r, (x - 2, 8, 290)), ("leg_r", r, (2 - x, 8, 290)), ("shin_l", n, (x - 1, 4, 174)), ("shin_r", n + 1, (1 - x, 4, 174)), ("foot_l", n + 2, (x, 8, 66)), ("foot_r", n + 3, (-x, 8, 66))]
def front(c, x, z, out=6., y0=-420.):
    """Where the clay is met by somebody looking at him from the front."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); s = x.shape; P = np.stack([x.ravel(), np.zeros(x.size), z.ravel()], 1); ys = np.arange(y0, 60, 4.); V = np.stack([c.field(P + np.array([0, y, 0])) for y in ys]); i = np.clip(np.argmax(V < out, 0), 1, len(ys) - 1); q = np.arange(V.shape[1]); v0, v1 = V[i - 1, q], V[i, q]; y = np.where((V < out).any(0), ys[i - 1] + 4 * np.clip((v0 - out) / np.maximum(v0 - v1, 1e-6), 0, 1), 0.); return np.stack([x, y.reshape(s), z], -1)
def fist(at, d, side, r=34, n=4, tris=230, k=5):
    """A closed hand: at = middle of the palm, d = the way the forearm points, side = the way the row of fingers runs."""
    at = np.asarray(at, float); d = unit(np.asarray(d, float)); b = unit(np.asarray(side, float) - d * (np.asarray(side, float) @ d)); q = np.cross(b, d); c = Clay(k).cap(at - d * r * .9, at + d * r * .1, r * .92, r * 1.02)
    for i in range(n): o = at + b * (i - (n - 1) / 2) * r * .52 * 4 / n; w = r * .37 * 4 / n * .98; c.line([o + d * r * .55 + q * r * .75, o + d * r * 1.05 + q * r * .1, o + d * r * .75 - q * r * .75], [w, w * 1.05, w], k=k * .7)
    c.line([at - d * r * .2 - q * r * .8 + b * r * .7, at + d * r * .5 - q * r * 1.05 + b * r * .1], [r * .38, r * .34], k=k); return clay(c, tris, 2.4, 1)
