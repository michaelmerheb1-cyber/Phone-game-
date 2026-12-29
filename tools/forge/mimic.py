"""The coin mimic, sheet 34. A chest that wears a coat of coins, in the Gilded Treasury."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells
from crowdkit import *
SCALE = 1.8 / 612; FAR = 850; TEX = 1024
rng = np.random.default_rng(34); F = -math.pi / 2
# ---- the heap under the coins, and the coins on it like roof tiles
B0 = [(92, -178, 178, -140, 158), (112, -200, 200, -158, 184), (180, -204, 204, -156, 196), (290, -172, 172, -128, 162), (345, -156, 156, -60, 154), (400, -156, 156, 30, 150), (480, -146, 146, 46, 132), (540, -106, 106, 40, 104), (584, -40, 40, 16, 62)]
core = bodyform(B0, seg=14, lo_rows=8, n=2.1, hseg=300)
def coin(c, d, r, h, seg=11, dome=0):
    """A worn coin with a raised rim. The light one has no back, it is never seen."""
    hi = turned([(0, -h * .5), (r, -h * .5), (r, h * .5), (r - 9, h * .5), (r - 12, h * .5 - 3.2), (0, h * .5 - 2.2)], [0, 2, 4, 2, 2, 0], c, d, (0, 0, 1), seg=seg)[0]
    lo = turned([(r * 1.0, -h * .5), (r * 1.01, h * .42), (0, h * .5 - 1.5)], 0, c, d, (0, 0, 1), seg=seg, arc=0)[1]; return hi, lo
def place(z, a, out, tilt, r, h, lean=0.0):
    """On the heap at height z and angle a: the upper edge tucked in, the lower edge standing off."""
    p, n = on(core, z, a); n = unit(n * [1, 1, 0]); t = np.array([-n[1], n[0], 0]); d = unit(n * math.cos(tilt) + np.array([0, 0, 1.]) * math.sin(tilt) + t * lean); return p + n * out, d, r, h
ROWS = [(122, 13, 55, 19, .45, 12), (156, 12, 64, 21, .80, 23), (214, 11, 64, 21, .86, 22), (272, 11, 62, 20, .86, 20), (328, 10, 57, 20, .84, 17), (384, 10, 52, 18, .80, 16), (440, 9, 49, 17, .78, 15), (496, 8, 46, 17, .80, 13), (546, 6, 42, 16, .95, 10)]
CO = []
for i, (z, n, r, h, tl, out) in enumerate(ROWS):
    row = []
    for j in range(n):
        a = F + (j + (.5 if i % 2 else 0)) * math.tau / n + rng.uniform(-.09, .09); zz = z + rng.uniform(-13, 13); front = math.cos(a - F)
        if (z > 330 and front > -.02) or (z > 300 and front > .45): continue
        row.append(place(zz, a, out + rng.uniform(-3, 4), tl + rng.uniform(-.12, .12), r * rng.uniform(.88, 1.10), h, rng.uniform(-.18, .18)))
    CO.append(row)
TOP = [((8, 26, 600), (.12, -.10, 1), 44, 17), ((-8, -4, 574), (-.06, -.50, 1), 46, 17), ((62, 16, 574), (.55, -.25, 1), 42, 16), ((-76, 18, 566), (-.72, -.28, 1), 41, 16), ((-124, 20, 516), (-1.25, -.45, .8), 42, 16), ((128, 22, 512), (1.35, -.4, .8), 42, 16), ((-160, 30, 462), (-1.6, -.4, .7), 42, 16), ((158, 32, 446), (1.6, -.4, .7), 40, 16)]; TOP = [(np.array(c, float), unit(np.array(d, float)), r, h) for c, d, r, h in TOP]
CO[7] += [place(z, F + a, -8, tl, 44, 15, 0) for z, a, tl in ((506, -.62, .25), (500, 0, .2), (506, .62, .25))]; CO[8] += [place(z, F + a, -10, tl, 42, 15, 0) for z, a, tl in ((548, -.42, .45), (552, .45, .45))]
def coins(row, seg=12): return group([coin(c, d, r, h, seg) for c, d, r, h in row])
# ---- the chest: rings with the plan of a rounded box
RX, RY, NP = 146., 122., 2.35; HG = np.array([0, 4, 410.]); CY = -94.
def plan(off, a): c, s = np.cos(a), np.sin(a); k = (np.abs(c) ** NP + np.abs(s) ** NP) ** (-1 / NP); return (RX + off) * c * k, (RY + off) * s * k
def loop(prof, r, seg=20, cap=False):
    """prof = [(out from the plan, height)], measured from the hinge line."""
    def one(hi):
        n = 420 if hi else seg; a = np.arange(n) / n * math.tau; q = outline(prof, r, closed=not cap, hi=hi, arc=0 if not hi else None); P = np.array([np.stack([*plan(o, a), np.full(n, z)], 1) for o, z in q]) + [0, CY, 0]; m = skin(P, wu=not cap, cap=(False, cap)); return m
    p = pair(one); N = p[0].normals(); return p
def fix(p, inward=False):
    """Right way out, judged by the outermost points."""
    o = []
    for m in p:
        N = m.normals(); d = (m.V - [0, CY, 0]) * [1, 1, 0]; far = np.linalg.norm(d / [RX, RY, 1], axis=1); q = far > np.percentile(far, 70); s = (d[q] * N[q]).sum(); o.append(m if (s > 0) != inward else Mesh(m.V, m.F[:, ::-1], m.A))
    return tuple(o)
def tip(p, ang): return moved(moved(p, None, (0, 0, 0)), rot("x", ang), HG)
def T(v, ang): return rot("x", ang) @ np.asarray(v, float) + HG
LID, JAW = -26.0, 13.0; DH, DM = 86., 2.0
def dome_z(x, y): q = np.abs(x / (RX - 6)) ** NP + np.abs((y - CY) / (RY - 6)) ** NP; return 26 + DH * np.clip(1 - q, 0, 1) ** (1 / DM)
dome = bodyform([(26 + DH * t, -(RX - 6) * k, (RX - 6) * k, CY - (RY - 6) * k, CY + (RY - 6) * k) for t in (0, .25, .5, .7, .85, .95, 1) for k in ((1 - min(t, .9992) ** DM) ** (1 / NP),)], seg=18, lo_rows=6, n=NP, hseg=420, caps=(False, True))
brim = fix(loop([(-20, 0), (8, 0), (9, 30), (-10, 32)], [4, 6, 5, 3], 20)); roof = fix(loop([(-19, 3), (-26, 40), (-60, 74)], 0, 16, cap=True), True)
def strap(s):
    ys = np.linspace(CY - RY + 9, CY + RY - 20, 22); xs = np.interp(ys, [ys[0], CY, ys[-1]], [98, 66, 84]) * s; P = np.stack([xs, ys, dome_z(xs, ys)], 1); P = P[P[:, 2] > 36]
    def up(p): e = 2.0; g = lambda a, b: dome_z(a, b); n = np.stack([-(g(p[:, 0] + e, p[:, 1]) - g(p[:, 0] - e, p[:, 1])) / (2 * e), -(g(p[:, 0], p[:, 1] + e) - g(p[:, 0], p[:, 1] - e)) / (2 * e), np.ones(len(p))], 1); return unit(np.clip(n, -6, 6))
    return sweep(P, [(-15, -4), (15, -4), (15, 7), (-15, 7)], 3, up, lo=10, arc=0)
straps = group([strap(1), strap(-1)])
def front_y(x): return CY - (RY + 9) * max(0, 1 - abs(x / (RX + 9)) ** NP) ** (1 / NP)
buckle = block((56, 20, 60), 5, (0, CY - RY - 13, 22), seg=1)
lst = group([rivet((s * 97, front_y(97) + 22, 58), unit(np.array([s * .25, -1, .55])), 12, 9, seg=7) for s in (1, -1)] + [rivet((s * (RX - 1), CY - 26, 58), unit(np.array([s, 0, .45])), 12, 9, seg=7) for s in (1, -1)])
bowl = fix(loop([(-20, -2), (6, -2), (8, -62), (-14, -66)], [4, 6, 8, 3], 20)); well = fix(loop([(-19, -4), (-24, -44), (-50, -58)], 0, 16, cap=True), True); under = fix(loop([(6, -60), (-30, -84), (-60, -90)], 4, 14, cap=True))
jst = group([rivet((s * 100, front_y(100) - 1, -32), unit(np.array([s * .45, -1, 0])), 15, 11, seg=8) for s in (1, -1)])
hinge = group([turned([(0, 18), (12, 18), (14, 12), (20, 11), (22, 16), (28, 14), (30, 8), (30, -30), (0, -30)], [0, 3, 2, 2, 2, 3, 3, 0, 0], (s * 146, 4, 410), (s, 0, 0), (0, 0, 1), seg=12, arc=0) for s in (1, -1)])
for q in (dome, brim, roof, straps, buckle, lst): tip(q, LID)
for q in (bowl, well, under, jst): tip(q, JAW)
leg = turned([(0, 0), (68, 0), (70, 6), (69, 40), (64, 45), (56, 47), (61, 51), (60, 77), (54, 81), (57, 84), (64, 87), (63, 110), (50, 116), (0, 122)], [0, 5, 4, 6, 3, 2, 3, 5, 2, 2, 3, 5, 5, 0], (104, 0, 0), seg=13, squash=(1, 1.17), arc=0)
leg = (leg[0], turned([(0, 0), (69, 0), (69, 44), (56, 47), (60, 52), (59, 79), (55, 82), (64, 88), (62, 112)], 0, (104, 0, 0), seg=13, squash=(1, 1.17), arc=0)[1])
def share(k): return lambda V: [("coat", np.full(len(V), k)), ("body", np.full(len(V), 1 - k))]
SH = [1, 1, .75, .4, .15, 0, 0, 0, 0]
parts = [Part("core", core, "dark", lambda V: [("coat", smooth(330, 200, V[:, 2])), ("body", 1 - smooth(330, 200, V[:, 2]))], .35),
         *[Part(f"row{i}", coins(CO[i], 12 if i else 10), "gold", share(SH[i]), 1.0) for i in range(len(ROWS)) if CO[i]], Part("top", coins(TOP, 12), "gold", "top", 1.05),
         Part("dome", dome, "wood", "lid", 1.1), Part("brim", brim, "bronze", "lid", 1.2), Part("roof", roof, "in", "lid", .5), Part("straps", straps, "bronze", "lid", 1.1), Part("buckle", buckle, "brass", "lid", 1.3), Part("lst", lst, "brass", "lid", 1.0),
         Part("bowl", bowl, "bronze", "jaw", 1.25), Part("well", well, "in", "jaw", .5), Part("under", under, "dark", "jaw", .3), Part("jst", jst, "brass", "jaw", 1.1), Part("hinge", hinge, "bronze", "body", .9), Part("leg_l", leg, "goldleg", "leg_l", 1.0), Part("leg_r", mirrored(leg), "goldleg", "leg_r", 1.0)]
def metal(t, tones, edge, dark, big_=.20, vein=.35, vsize=52, hi=.30, pct=95, ek=.80, chip=.90, gloss=.8, soft=.0):
    """The sheet's worked metal: broad soft light, thin bright worn edges, dark seams, faint pale veins."""
    n = t.n; A = soft + (1 - soft) * t.ao; big = noise(t.p, 70, t.seed + 1, 2); d1, d2, idn = cells(t.p, vsize, t.seed + 3, .95, .18); f = np.clip(rel(t.fine, pct), -1, 1); ao = smooth(.08, .92, A); v = .05 + .68 * sun(n) ** 1.35 + big_ * (big - .5) + .07 * (idn - .5); v = v * (.24 + .76 * ao)
    c = ramp(v, *zip((0, .30, .56, .90), tones)).astype(float); c = c * (1 + hi * smooth(.55, .85, noise(t.p, 40, t.seed + 7, 2)) * ao)[:, None]; on_ = smooth(.48, .66, noise(t.p, 58, t.seed + 8, 2)); L = (.45 + .62 * sun(n))[:, None]
    c = mix(c, np.asarray(edge, float) * L, smooth(.036, .008, d2) * on_ * vein); c = mix(c, np.asarray(dark, float), np.clip(smooth(.30, .95, -f) * .7 + smooth(.40, .10, t.near) * .5, 0, 1)); br = noise(t.p, 15, t.seed + 9, 2); e = smooth(.30, .75, f + .40 * (br - .5)) * smooth(.2, .55, A)
    c = mix(c, np.asarray(edge, float) * (.66 + .42 * sun(n))[:, None], e * ek); c = mix(c, np.asarray(dark, float), smooth(chip, chip + .06, noise(t.p, 13, t.seed + 12, 1)) * smooth(.25, .6, f) * .7); s = shine(n, 14) * ao * gloss; return c + s[:, None] * np.array([80, 60, 34.]), None, 0 * v, 0 * v, 0 * v
GOLD = [(98, 38, 0), (196, 98, 2), (244, 152, 12), (255, 196, 46)]
def gold(row):
    C_ = np.array([x[0] for x in row]); D = np.array([x[1] for x in row]); Rr = np.array([x[2] for x in row]); Hh = np.array([x[3] for x in row])
    def f(t):
        """Every coin by itself: calm face, a bright worn rim, a darker side, shadow where the next one covers it."""
        q = t.p; w = q[:, None] - C_[None]; ax = (w * D[None]).sum(2); rd = np.linalg.norm(w - ax[..., None] * D[None], axis=2); i = np.argmin(np.maximum(np.abs(ax) / (Hh * .5), rd / Rr), 1); k = np.arange(len(q)); a = ax[k, i]; r = rd[k, i]; h = Hh[i] * .5; e = Rr[i]
        c, *z = metal(t, GOLD, (255, 236, 132), (96, 36, 0), vein=.0, vsize=30, ek=.0, chip=2, soft=.06, gloss=.35, hi=.08, big_=.14); sn = sun(t.n); L = (.62 + .46 * sn)[:, None]; face = smooth(h - 5.5, h - 3.2, a) * smooth(e + 1, e - 2, r); br = noise(q, 26, 77, 2); d1, d2, idn = cells(q, 26, 5, .95, .2)
        up = ((q - C_[i]) / e[:, None])[:, 2]; c = c * (1 + .07 * np.sin(i * 7.7))[:, None]; c = c * (1.04 - .34 * smooth(-.3, .8, up) * face)[:, None]; c = mix(c, c * [.84, .72, .55], (1 - face) * .6); c = mix(c, np.array([255., 206, 84]) * L, smooth(.05, .01, d2) * smooth(.5, .68, noise(q, 40, 8, 2)) * face * .28)
        rim = smooth(e - 13.5, e - 11, r) * smooth(h - 6, h - 4, a); c = mix(c, np.array([255., 190, 58]) * L, rim * .55); c = mix(c, np.array([168., 78, 6]) * L, smooth(3.4, 1.2, np.abs(r - (e - 13))) * smooth(h - 7, h - 4, a) * .7)
        lip = smooth(3.0, 1.2, np.hypot(a - (h - 1.5), r - (e - 1.5))) ; c = mix(c, np.array([255., 236, 136]) * (.74 + .34 * sn)[:, None], lip * (.45 + .5 * smooth(.35, .6, br))); low = smooth(2.6, 1.0, np.abs(a + h - 1.8)) * smooth(e - 5, e - 2, r); c = mix(c, np.array([255., 196, 70]) * L, low * .35)
        nk = smooth(.955, .985, noise(q, 13, 91, 1)) * (r > e - 9); c = mix(c, np.array([130., 58, 4]), nk * .7); c = mix(c, np.array([92., 34, 0]), smooth(.70, .20, t.near) * .65); z[2] = .30 * smooth(.25, .7, t.ao) * (.55 + .45 * smooth(-.6, .6, -up)); return c, *z
    return f
def legp(t):
    c, *z = metal(t, GOLD, (255, 232, 124), (92, 34, 0), vein=.30, vsize=34, ek=.5, pct=93, gloss=.5, hi=.12); h = t.p[:, 2]; L = (.62 + .46 * sun(t.n))[:, None]; br = .3 + .7 * smooth(.3, .55, noise(t.p, 22, 41, 2)); e = np.max([smooth(3.4, 1.4, np.abs(h - q)) for q in (42, 53, 75, 87, 108, 3)], 0); g = np.max([smooth(3.4, 1.4, np.abs(h - q)) for q in (48, 81, 114)], 0)
    c = mix(c, np.array([255., 220, 110]) * L, e * br * .8); c = mix(c, np.array([84., 32, 0]), g * .8); return c * (.55 + .45 * smooth(122, 60, h))[:, None], z[0], z[1], .28 * smooth(.2, .6, t.ao), z[3]
BRZ = lambda t: metal(t, [(58, 22, 6), (142, 68, 22), (214, 118, 44), (255, 182, 92)], (255, 212, 122), (34, 11, 3), vein=.30, vsize=44, pct=84, soft=.15, hi=.18, ek=.9); BOW = lambda t: metal(t, [(48, 18, 8), (112, 50, 22), (166, 80, 36), (232, 138, 70)], (255, 184, 96), (30, 10, 4), vein=.22, vsize=46, pct=92, soft=.12, hi=.18); BRS = lambda t: metal(t, [(90, 36, 6), (178, 92, 22), (240, 148, 50), (255, 202, 108)], (255, 232, 156), (48, 16, 3), vein=0, pct=88, ek=.7, soft=.2)
def banded(fn, ang, z0, z1, k=1.0):
    """A band of the chest with the bright worn lines along both its edges."""
    M = rot("x", ang)
    def f(t):
        c, *q = fn(t); v = (t.p - HG) @ M; z = v[:, 2]; o = np.abs(v[:, 0] / RX) ** NP + np.abs((v[:, 1] - CY) / RY) ** NP; out = smooth(.97, 1.06, o); br = .35 + .65 * smooth(.3, .55, noise(t.p, 24, 71, 2)); L = (.62 + .46 * sun(t.n))[:, None]
        e = np.maximum(smooth(3.6, 1.6, np.abs(z - z0 + 1.2)), smooth(3.6, 1.6, np.abs(z - z1 - 1.5))) * out; c = mix(c, c * .62, np.maximum(smooth(4, 1.5, np.abs(z - z0 + 8)), smooth(4, 1.5, np.abs(z - z1 - 8.5))) * out * .55); return (mix(c, np.array([255., 184, 88]) * L, e * br * k * .85), *q)
    return f
WOOD = lambda t: metal(t, [(34, 13, 8), (82, 37, 23), (122, 58, 37), (172, 94, 60)], (190, 104, 64), (24, 8, 5), vein=.22, vsize=46, pct=97, ek=.3, chip=2, gloss=.3, hi=.12)
def buck(t):
    c, *z = BRS(t); v = (t.p - HG) @ rot('x', LID) - [0, CY - RY - 13, 22]; d = np.minimum(28 - np.abs(v[:, 0]), 30 - np.abs(v[:, 2])); f = v[:, 1] < -7; L = (.64 + .46 * sun(t.n))[:, None]; c = mix(c, c * .5, smooth(2.6, 1, np.abs(d - 10)) * f * .7); c = mix(c, np.array([255., 214, 124]) * L, smooth(3.4, 1.4, np.abs(d - 5)) * f * .8); return c, *z
def inside(t): z = t.p[:, 2]; b = np.abs(((t.p[:, 0] / 34) % 1) - .5); c = mix(np.tile([34., 13, 8], (len(z), 1)), np.array([66., 28, 16]), np.clip(-t.n[:, 1] * .7 + .25, 0, 1)); c = c * (.45 + .55 * smooth(.47, .40, b))[:, None]; return c * (.5 + .5 * t.ao)[:, None], None, 0 * z, 0 * z, 0 * z
dk = lambda t: (mix(np.tile([92., 38, 4], (len(t.p), 1)), np.array([34., 13, 7]), smooth(318, 336, t.p[:, 2]) * smooth(462, 440, t.p[:, 2]) * (t.p[:, 1] < 60)) * (.35 + .5 * t.ao)[:, None], None, 0 * t.ao, 0 * t.ao, 0 * t.ao)
PAINT = {"core": dk, "under": dk, "top": gold(TOP), **{f"row{i}": gold(CO[i]) for i in range(len(ROWS)) if CO[i]}, "dome": WOOD, "brim": banded(BRZ, LID, 30, 0), "roof": inside, "straps": BRZ, "buckle": buck, "lst": BRS, "bowl": banded(BOW, JAW, -2, -62, .9), "well": inside, "jst": BRS, "hinge": BRZ, "leg_l": legp, "leg_r": legp}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 118)), ("coat", 1, (0, 10, 330)), ("jaw", 1, (0, 4, 410)), ("lid", 1, (0, 4, 410)), ("top", 1, (0, 40, 520)), ("leg_l", 0, (104, 0, 118)), ("leg_r", 0, (-104, 0, 118))]
