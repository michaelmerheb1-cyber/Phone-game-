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
_fat = lambda k, m: (k[0], k[1] - m, k[2] + m, k[3] - m * (k[0] < 330), k[4] + m)
fill = bodyform([_fat(k, 13 if k[0] < 330 else 5) if k[0] > 100 else k for k in B0], seg=16, lo_rows=8, n=2.1, hseg=300)      # what shows between the coins: more gold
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
        if (z > 330 and front > -.10) or (z > 250 and front > .40): continue
        if z > 400 and front < -.52: continue      # the back of the chest is there
        row.append(place(zz, a, out + rng.uniform(-3, 4), tl + rng.uniform(-.12, .12), r * rng.uniform(.88, 1.10), h, rng.uniform(-.18, .18)))
    CO.append(row)
TOP = [((10, 40, 596), (.22, -.16, 1), 46, 17), ((-8, -4, 574), (-.06, -.50, 1), 46, 17), ((-44, 74, 578), (-.42, .42, 1), 44, 16), ((62, 84, 568), (.58, .42, 1), 44, 16), ((62, 16, 574), (.55, -.25, 1), 42, 16), ((-76, 18, 566), (-.72, -.28, 1), 41, 16), ((-124, 20, 516), (-1.25, -.45, .8), 42, 16), ((128, 22, 512), (1.35, -.4, .8), 42, 16), ((-160, 30, 462), (-1.6, -.4, .7), 42, 16), ((158, 32, 446), (1.6, -.4, .7), 40, 16)]; TOP = [(np.array(c, float), unit(np.array(d, float)), r, h) for c, d, r, h in TOP]
CO[7] += [place(z, F + a, -8, tl, 44, 15, 0) for z, a, tl in ((506, -.62, .25), (500, 0, .2), (506, .62, .25))]; CO[8] += [place(z, F + a, -10, tl, 42, 15, 0) for z, a, tl in ((548, -.42, .45), (552, .45, .45))]
def coins(row, seg=12): return group([coin(c, d, r, h, seg) for c, d, r, h in row])
# ---- the chest: rings with the plan of a rounded box
RX, RY, NP = 172., 134., 3.6; HG = np.array([0, 4, 416.]); CY = -108.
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
LID, JAW = -30.0, 14.0; DH, DM = 96., 2.2
def dome_z(x, y): q = np.abs(x / (RX - 6)) ** NP + np.abs((y - CY) / (RY - 6)) ** NP; return 26 + DH * np.clip(1 - q, 0, 1) ** (1 / DM)
dome = bodyform([(26 + DH * t, -(RX - 6) * k, (RX - 6) * k, CY - (RY - 6) * k, CY + (RY - 6) * k) for t in (0, .25, .5, .7, .85, .95, 1) for k in ((1 - min(t, .9992) ** DM) ** (1 / NP),)], seg=16, lo_rows=5, n=NP, hseg=420, caps=(False, True))
brim = fix(loop([(-20, 0), (8, 0), (9, 30), (-10, 32)], [4, 6, 5, 3], 17)); roof = fix(loop([(-19, 3), (-26, 40), (-60, 74)], 0, 12, cap=True), True)
def strap(s):
    ys = np.linspace(CY - RY + 9, CY + RY - 20, 22); xs = np.interp(ys, [ys[0], CY, ys[-1]], [114, 92, 100]) * s; P = np.stack([xs, ys, dome_z(xs, ys)], 1); P = P[P[:, 2] > 36]
    def up(p): e = 2.0; g = lambda a, b: dome_z(a, b); n = np.stack([-(g(p[:, 0] + e, p[:, 1]) - g(p[:, 0] - e, p[:, 1])) / (2 * e), -(g(p[:, 0], p[:, 1] + e) - g(p[:, 0], p[:, 1] - e)) / (2 * e), np.ones(len(p))], 1); return unit(np.clip(n, -6, 6))
    return sweep(P, [(-15, -4), (15, -4), (15, 7), (-15, 7)], 3, up, lo=10, arc=0)
straps = group([strap(1), strap(-1)])
def front_y(x): return CY - (RY + 9) * max(0, 1 - abs(x / (RX + 9)) ** NP) ** (1 / NP)
buckle = block((66, 22, 68), 5, (0, CY - RY - 13, 22), seg=1)
lst = group([rivet((s * 113, front_y(113) + 24, 62), unit(np.array([s * .25, -1, .55])), 12, 9, seg=7) for s in (1, -1)] + [rivet((s * (RX - 1), CY - 26, 58), unit(np.array([s, 0, .45])), 12, 9, seg=7) for s in (1, -1)])
bowl = fix(loop([(-20, -2), (6, -2), (9, -84), (-14, -88)], [4, 6, 8, 3], 17)); well = fix(loop([(-19, -4), (-24, -60), (-50, -78)], 0, 12, cap=True), True); under = fix(loop([(6, -82), (-30, -100), (-60, -106)], 4, 10, cap=True))
jst = group([rivet((s * 113, front_y(113) - 1, -42), unit(np.array([s * .45, -1, 0])), 15, 11, seg=8) for s in (1, -1)])
cheek = group([block((14, 150, 120), 5, (s * 150, 46, 420), seg=1) for s in (1, -1)] + [block((290, 14, 130), 5, (0, 4, 435), seg=1)])
hinge = group([turned([(0, 18), (12, 18), (14, 12), (20, 11), (22, 16), (28, 14), (30, 8), (30, -30), (0, -30)], [0, 3, 2, 2, 2, 3, 3, 0, 0], (s * 178, 4, 416), (s, 0, 0), (0, 0, 1), seg=10, arc=0) for s in (1, -1)])
# ---- what bites: teeth on both edges, a tongue over the front of the box, two eyes down in the dark
def tooth(a, up, h, w, off):
    x, y = plan(off, a); o = unit(np.array([math.cos(a), math.sin(a), 0]) * .10 + np.array([0, 0, 1. if up else -1.])); return turned([(0, -10), (w, -10), (w * .86, h * .30), (w * .46, h * .72), (0, h)], [0, 0, 6, 6, 1.5], (x, y + CY, 0), o, (1, 0, 0), seg=5, arc=0)
UT = [tooth(F + a, False, h, w, -10) for a, h, w in ((-1.22, 40, 19), (-.82, 66, 25), (-.42, 48, 22), (-.02, 44, 21), (.40, 48, 22), (.80, 66, 25), (1.20, 40, 19))]
LT = [tooth(F + a, True, h, w, -9) for a, h, w in ((-1.34, 40, 19), (-1.00, 50, 22), (-.64, 58, 23), (.62, 58, 23), (.98, 50, 22), (1.32, 40, 19))]
uteeth, lteeth = group(UT), group(LT)
_ty = CY - RY; tongue = sweep(np.array([(6, CY + 60, -36), (2, CY - 20, -14), (-2, _ty + 34, 10), (-6, _ty - 6, 14), (-10, _ty - 26, -12), (-12, _ty - 28, -60), (-14, _ty - 22, -106)], float), [(-44, -8), (44, -8), (46, 2), (30, 12), (0, 5), (-30, 12), (-46, 2)], 6, lambda p: unit(np.array([[0, -.1, 1]] * 2 + [[0, -.35, 1]] + [[0, -.8, .8]] + [[0, -1, .3]] * 1 + [[0, -1, 0]] * 2, float)[np.clip((np.linspace(0, 6, len(p)) + .5).astype(int), 0, 6)]), size=lambda k: (1 - .55 * max(0, (k - .80) / .20) ** 2, 1), lo=7, arc=0)
EYE = {s: np.array([s * 66., CY - 44, 432.]) for s in (1, -1)}; ED = lambda s: unit(np.array([s * .10, -1, .42]))
def eyeball(s): return turned([(0, -10), (34, -10), (36, 0), (27, 13), (0, 19)], [0, 3, 8, 10, 0], EYE[s], ED(s), (0, 0, 1), seg=9, arc=0)
for q in (dome, brim, roof, straps, buckle, lst, uteeth): tip(q, LID)
for q in (bowl, well, under, jst, lteeth, tongue): tip(q, JAW)
# ---- the back of the chest: a shut lid with straps, a band and two hinges
BY, BX, BZ, BH, BD = 58., 152., 420., 152., 112.
def backp(a, t): k = np.clip(1 - t ** 2.1, 0, 1) ** (1 / 2.3); c, s = np.cos(a), np.sin(a); q = (np.abs(c) ** NP + np.abs(s) ** NP) ** (-1 / NP); return np.stack([BX * c * q * k, BY + BD * s * q * k, np.broadcast_to(BZ + BH * t, np.shape(c * k))], -1)
back = shell(lambda u, v: backp(-.10 + u * (math.pi + .20), v * .96), 13, 6, 6, (300, 120))
def bstrap(s):
    x0 = 92 * s; t = np.linspace(.0, .93, 16); P = []
    for q in t:
        a = np.linspace(.02, math.pi - .02, 400); w = backp(a, np.full(400, q)); x = x0 * (1 - .22 * q); P.append(w[np.argmin(np.abs(w[:, 0] - x))])
    P = np.array(P); return sweep(P, [(-15, -4), (15, -4), (15, 7), (-15, 7)], 3, lambda p: unit((p - [0, BY - 20, BZ - 30]) * [.7, 1, .9]), lo=6, arc=0)
bband = sweep(backp(np.linspace(-.10, math.pi + .10, 40), np.full(40, .0)) + [0, 0, 2], [(-15, -4), (15, -4), (15, 9), (-15, 9)], 3, lambda p: unit((p - [0, BY, 0]) * [1, 1, 0]), lo=13, arc=0)
_yb = BY + BD + 13
bhin = group([limb([(-108, _yb, 412), (0, _yb, 412), (108, _yb, 412)], [11, 11, 11], lo=2, seg=6, round_=(False, False))] + [turned([(0, -10), (15, -10), (18, -6), (18, 6), (15, 10), (0, 10)], [0, 3, 3, 3, 3, 0], (s * x, _yb, 412), (1, 0, 0), seg=7, arc=0) for s in (1, -1) for x in (60, 86)])
bst = group([rivet(backp(np.array([a]), np.array([.36]))[0] + np.array([0, 2, 0]), (s * .25, 1, .3), 12, 9, seg=7) for s, a in ((1, 1.13), (-1, math.pi - 1.13))])
leg = turned([(0, 0), (68, 0), (70, 6), (69, 40), (64, 45), (56, 47), (61, 51), (60, 77), (54, 81), (57, 84), (64, 87), (63, 110), (50, 116), (0, 122)], [0, 5, 4, 6, 3, 2, 3, 5, 2, 2, 3, 5, 5, 0], (104, 0, 0), seg=13, squash=(1, 1.17), arc=0)
leg = (leg[0], turned([(0, 0), (69, 0), (69, 44), (56, 47), (60, 52), (59, 79), (55, 82), (64, 88), (62, 112)], 0, (104, 0, 0), seg=13, squash=(1, 1.17), arc=0)[1])
def share(k):
    def f(V): u = 1. * ((V[:, 2] > 440) & (V[:, 1] < 92) & (np.abs(V[:, 0]) < 135)); return [("coat", k * (1 - u)), ("body", (1 - k) * (1 - u)), ("top", u)]      # what lies on the lid rides with the top coins
    return f
SH = [1, 1, .75, .4, .15, 0, 0, 0, 0]
parts = [Part("core", fill, "dark", lambda V: [("coat", smooth(330, 200, V[:, 2])), ("body", 1 - smooth(330, 200, V[:, 2]))], .35),
         *[Part(f"row{i}", coins(CO[i], (10 if i in (1, 2, 7, 8) else 11) if i else 8), "gold", share(SH[i]), 1.0) for i in range(len(ROWS)) if CO[i]], Part("top", coins(TOP, 10), "gold", "top", 1.05),
         Part("back", back, "wood", "body", .95, sheet=70), Part("bstr", group([bstrap(1), bstrap(-1)]), "bronze", "body", .9), Part("bband", bband, "bronze", "body", .95), Part("bhin", bhin, "bronze", "body", .9), Part("bst", bst, "brass", "body", .9), Part("dome", dome, "wood", "lid", 1.1), Part("brim", brim, "bronze", "lid", 1.2), Part("roof", roof, "in", "lid", .5), Part("straps", straps, "bronze", "lid", 1.1), Part("buckle", buckle, "brass", "lid", 1.3), Part("lst", lst, "brass", "lid", 1.0),
         Part("bowl", bowl, "bronze", "jaw", 1.25), Part("well", well, "in", "jaw", .5), Part("under", under, "dark", "jaw", .3), Part("jst", jst, "brass", "jaw", 1.1), Part("uteeth", uteeth, "ivory", "lid", 1.2), Part("lteeth", lteeth, "ivory", "jaw", 1.2), Part("tongue", tongue, "tongue", "jaw", 1.1), Part("eye_l", eyeball(1), "eye", "jaw", 1.2), Part("eye_r", eyeball(-1), "eye", "jaw", 1.2), Part("cheek", cheek, "wood", "body", .6), Part("hinge", hinge, "bronze", "body", .9), Part("leg_l", leg, "goldleg", "leg_l", 1.0), Part("leg_r", mirrored(leg), "goldleg", "leg_r", 1.0)]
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
        rim = smooth(e - 14.5, e - 8.5, r) * smooth(h - 6, h - 4, a); c = mix(c, np.array([255., 190, 58]) * L, rim * .55); c = mix(c, np.array([168., 78, 6]) * L, smooth(6.5, 1.0, np.abs(r - (e - 16.5))) * smooth(h - 14, h - 9, a) * .62)
        lip = smooth(3.0, 1.2, np.hypot(a - (h - 1.5), r - (e - 1.5))) ; c = mix(c, np.array([255., 218, 98]) * (.74 + .34 * sn)[:, None], lip * (.35 + .45 * smooth(.35, .6, br))); low = smooth(2.6, 1.0, np.abs(a + h - 1.8)) * smooth(e - 5, e - 2, r); c = mix(c, np.array([255., 196, 70]) * L, low * .35)
        nk = smooth(.975, .995, noise(q, 13, 91, 1)) * (r > e - 9); c = mix(c, np.array([130., 58, 4]), nk * .7); c = mix(c, np.array([92., 34, 0]), smooth(.70, .20, t.near) * .65); z[2] = .30 * smooth(.25, .7, t.ao) * (.55 + .45 * smooth(-.6, .6, -up)); return c, *z
    return f
def legp(t):
    c, *z = metal(t, GOLD, (255, 232, 124), (92, 34, 0), vein=.30, vsize=34, ek=.5, pct=93, gloss=.5, hi=.12); h = t.p[:, 2]; L = (.62 + .46 * sun(t.n))[:, None]; br = .3 + .7 * smooth(.3, .55, noise(t.p, 22, 41, 2)); e = np.max([smooth(3.4, 1.4, np.abs(h - q)) for q in (42, 53, 75, 87, 108, 3)], 0); g = np.max([smooth(3.4, 1.4, np.abs(h - q)) for q in (48, 81, 114)], 0)
    c = mix(c, np.array([255., 220, 110]) * L, e * br * .8); c = mix(c, np.array([84., 32, 0]), g * .8); return c * (.55 + .45 * smooth(122, 60, h))[:, None], z[0], z[1], .28 * smooth(.2, .6, t.ao), z[3]
BRZ = lambda t: metal(t, [(58, 22, 6), (142, 68, 22), (214, 118, 44), (255, 182, 92)], (255, 212, 122), (34, 11, 3), vein=.30, vsize=44, pct=84, soft=.15, hi=.18, ek=.9); BOW = lambda t: metal(t, [(48, 18, 8), (112, 50, 22), (166, 80, 36), (232, 138, 70)], (255, 184, 96), (30, 10, 4), vein=.22, vsize=46, pct=92, soft=.12, hi=.18); BOW2 = lambda t: metal(t, [(58, 22, 6), (142, 68, 22), (214, 118, 44), (255, 182, 92)], (255, 196, 104), (34, 11, 3), vein=.1, vsize=44, soft=.2, hi=.1, ek=.25, chip=2); BRS = lambda t: metal(t, [(90, 36, 6), (178, 92, 22), (240, 148, 50), (255, 202, 108)], (255, 232, 156), (48, 16, 3), vein=0, pct=88, ek=.7, soft=.2)
def banded(fn, ang, z0, z1, k=1.0):
    """A band of the chest with the bright worn lines along both its edges."""
    M = rot("x", ang)
    def f(t):
        c, *q = fn(t); v = (t.p - HG) @ M; z = v[:, 2]; o = np.abs(v[:, 0] / RX) ** NP + np.abs((v[:, 1] - CY) / RY) ** NP; out = smooth(.97, 1.06, o); br = .35 + .65 * smooth(.3, .55, noise(t.p, 24, 71, 2)); L = (.62 + .46 * sun(t.n))[:, None]
        e = np.maximum(smooth(3.6, 1.6, np.abs(z - z0 + 1.2)), smooth(3.6, 1.6, np.abs(z - z1 - 1.5))) * out; c = mix(c, c * .62, np.maximum(smooth(4, 1.5, np.abs(z - z0 + 8)), smooth(4, 1.5, np.abs(z - z1 - 8.5))) * out * .55); return (mix(c, np.array([255., 184, 88]) * L, e * br * k * .85), *q)
    return f
WOOD = lambda t: metal(t, [(24, 11, 12), (66, 32, 30), (108, 54, 44), (158, 90, 68)], (186, 110, 80), (14, 6, 8), vein=.22, vsize=46, pct=97, ek=.3, chip=2, gloss=.3, hi=.12)
IRON = lambda t: metal(t, [(34, 36, 50), (96, 102, 124), (168, 176, 198), (236, 242, 255)], (255, 255, 255), (18, 18, 28), vein=.25, vsize=44, pct=84, soft=.15, hi=.18, ek=.9)
def boxp(t):
    """The box: dark planks, an iron band along each edge and an iron strap by each corner."""
    v = (t.p - HG) @ rot("x", JAW); z, x = v[:, 2], np.abs(v[:, 0]); w = banded(WOOD, JAW, -2, -84, 0)(t)[0]; i = IRON(t)[0]; k = np.maximum(np.maximum(smooth(-21, -18, z), smooth(-65, -68, z)), smooth(17, 14, np.abs(x - 113)) * (v[:, 1] < CY - 60)); pl = np.abs(((z + 21) / 15.6) % 1 - .5); w = w * (1 - .55 * smooth(.42, .48, pl))[:, None]; e = smooth(4, 1.5, np.abs(z + 22.5)) + smooth(4, 1.5, np.abs(z + 63.5)); return mix(mix(w, w * .4, np.clip(e, 0, 1)), i, k), None, 0 * z, 0 * z, 0 * z
def toothp(t): v = .30 + .70 * sun(t.n); c = ramp(v * (.45 + .55 * t.ao), (0, (120, 92, 84)), (.35, (206, 184, 158)), (.7, (250, 240, 218)), (1, (255, 255, 246))).astype(float); return c, None, 0 * v, .22 * smooth(.2, .6, t.ao), 0 * v
def tonguep(t):
    v = (.25 + .75 * sun(t.n)) * (.4 + .6 * t.ao); c = ramp(v, (0, (52, 4, 34)), (.35, (134, 14, 66)), (.7, (206, 38, 100)), (1, (255, 124, 160))).astype(float); x = t.p[:, 0]; c = mix(c, np.array([92., 6, 48]), smooth(9, 2, np.abs(x + 6)) * .6); return c, None, 0 * v, 0 * v, 0 * v
def eyep_(t):
    s = 1 if t.p[:, 0].mean() > 0 else -1; q = t.p - EYE[s]; q = q - ED(s) * (q @ ED(s))[:, None]; x = q[:, 0] * s; z = q @ unit(np.array([0, .4, 1.])); d = np.hypot(x, z) / 34; c = ramp(d, (0, (244, 255, 226)), (.5, (206, 255, 150)), (.85, (120, 236, 84)), (1.05, (34, 120, 40))).astype(float); g = np.full(len(d), .76)
    pu = smooth(1.0, .7, np.hypot((x + 5) / 7, z / 19)); br = smooth(-2, 3, z - 6 - x * .55); c = mix(c, np.array([10., 26, 8]), pu); c = mix(c, np.array([16., 7, 10]), br); return c, None, 0 * d, g * (1 - pu) * (1 - br), 0 * d
def buck(t):
    c, *z = BRS(t); v = (t.p - HG) @ rot('x', LID) - [0, CY - RY - 13, 22]; d = np.minimum(28 - np.abs(v[:, 0]), 30 - np.abs(v[:, 2])); f = v[:, 1] < -7; L = (.64 + .46 * sun(t.n))[:, None]; c = mix(c, c * .5, smooth(2.6, 1, np.abs(d - 10)) * f * .7); c = mix(c, np.array([255., 214, 124]) * L, smooth(3.4, 1.4, np.abs(d - 5)) * f * .8); return c, *z
def inside(t): z = t.p[:, 2]; b = np.abs(((t.p[:, 0] / 34) % 1) - .5); c = mix(np.tile([16., 5, 8], (len(z), 1)), np.array([34., 12, 14]), np.clip(-t.n[:, 1] * .7 + .25, 0, 1)); c = c * (.45 + .55 * smooth(.47, .40, b))[:, None]; return c * (.5 + .5 * t.ao)[:, None], None, 0 * z, 0 * z, 0 * z
dk = lambda t: (mix(np.array([214., 118, 12]) * (.45 + .75 * np.clip(noise(t.p * [1, 1, 1.6], 30, 3, 2), 0, 1))[:, None], np.array([34., 13, 7]), smooth(318, 336, t.p[:, 2]) * smooth(462, 440, t.p[:, 2]) * (t.p[:, 1] < 60)) * (.42 + .62 * t.ao)[:, None], None, 0 * t.ao, 0 * t.ao, 0 * t.ao)
PAINT = {"back": WOOD, "bstr": IRON, "bband": IRON, "bhin": BOW2, "bst": BRS, "core": dk, "under": dk, "top": gold(TOP), **{f"row{i}": gold(CO[i]) for i in range(len(ROWS)) if CO[i]}, "dome": WOOD, "brim": banded(IRON, LID, 30, 0, .0), "roof": inside, "straps": IRON, "buckle": buck, "lst": BRS, "bowl": boxp, "well": inside, "jst": BRS, "hinge": BRS, "cheek": lambda t: (lambda c, *z: (mix(c, np.array([16., 5, 8]), (np.abs(t.p[:, 0]) < 141) * (t.p[:, 1] < 20) * .85), *z))(*WOOD(t)), "uteeth": toothp, "lteeth": toothp, "tongue": tonguep, "eye_l": eyep_, "eye_r": eyep_, "leg_l": legp, "leg_r": legp}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 0, 118)), ("coat", 1, (0, 10, 330)), ("jaw", 1, (0, 4, 416)), ("lid", 1, (0, 4, 416)), ("top", 1, (0, 40, 520)), ("leg_l", 0, (104, 0, 118)), ("leg_r", 0, (-104, 0, 118))]
