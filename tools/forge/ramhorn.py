"""The stone ram, sheet 06, second build. A battering ram that walks: one massive horn from the neck over the brow, curling into a spiral."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, bump
from crowdkit import *
SCALE = 1.8 / 460; FAR = 1000; TEX = 1024
# ---- the horn. x = its left, y = back
TH = math.radians(56); E1 = np.array([math.sin(TH), math.cos(TH), 0]); ND = unit(np.array([math.cos(TH), -math.sin(TH), .52])); UP = unit(np.cross(ND, E1)); UP = UP * np.sign(UP[2]); SC = np.array([14, -292, 316.]); R0, KR = 112, .150
def rowsof(hi):
    """Middle line, half width, half thickness, way it faces, for each row."""
    arch = [(0, -6, 310), (0, -58, 376), (0, -118, 418), (0, -188, 432), (-6, -258, 424), (-26, -316, 384)]; ph = np.linspace(0, math.tau * 2.25, 120); r = R0 * np.exp(-KR * ph) * .69
    sp = SC - E1 * (r * np.cos(ph))[:, None] - UP * (r * np.sin(ph))[:, None] + ND * (14 * smooth(1.2, 8, ph))[:, None]; pts = np.concatenate([np.array(arch, float), sp]); c = curve(pts, 1, n=1600)
    d = np.linalg.norm(c[:, None] - sp[None, :1], axis=2)[:, 0]; k0 = int(np.argmin(d)); from scipy.ndimage import gaussian_filter1d
    w_ = np.exp(-((np.arange(1600) - k0 + 10) / 95.) ** 4)[:, None]; c = c * (1 - w_) + gaussian_filter1d(c, 34, axis=0, mode="nearest") * w_; L = np.arange(1600) / 1600; T = unit(np.gradient(c, axis=0)); a = smooth(k0 * .38, k0 * 1.12, np.arange(1600)); W = unit(np.array([1., 0, 0]) * (1 - a)[:, None] + ND * a[:, None])
    # how far round the spiral each point is
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]; phi = np.interp(s - s[k0], ss, ph, left=-1); R = R0 * np.exp(-KR * np.maximum(phi, 0)); f = np.clip(s / s[k0], 0, 1)
    ht = np.where(phi < 0, np.interp(f, [0, .25, .6, 1], [40, 50, 47, R0 * .335]), R * .335); hw = np.where(phi < 0, np.interp(f, [0, .3, .62, 1], [66, 80, 76, 60]), 60 - 24 * smooth(0, 9, phi))
    e = s[-1] - s; k = np.clip(e / 16, 0, 1) ** .5; ht, hw = ht * (.35 + .65 * k), hw * (.6 + .4 * k)
    if hi: i = np.linspace(0, 1599, 520).astype(int)
    else: w = np.where(phi < 0, .034, .17 / np.maximum(R / R0 * 2.6, .55) * .45); q = np.cumsum(w); i = np.unique(np.searchsorted(q, np.linspace(q[0], q[-1], 32)).clip(0, 1599))
    return c[i], T[i], W[i], hw[i], ht[i], s[i] / s[-1]
SECT = np.array([(-.60, 1), (.60, 1), (1, .52), (1, -.62), (.62, -1), (-.62, -1), (-1, -.62), (-1, .52)], float)
def horn_(hi):
    c, T, W, hw, ht, s = rowsof(hi); O = np.cross(W, T); mid = SC + [0, 100, 40]; O = O * np.sign((O[len(O) // 6] @ (c[len(O) // 6] - mid))); q = SECT
    if hi:
        q = []
        for a, b in zip(SECT, np.roll(SECT, -1, 0)): q += [a + (b - a) * t for t in (np.linspace(.0, 1, 26, endpoint=False))]
        q = np.array(q); w = np.exp(-(np.arange(-3, 4) / 1.5) ** 2); w /= w.sum(); q = sum(np.roll(q, j, 0) * k for j, k in zip(range(-3, 4), w))
    P = c[:, None] + W[:, None] * (q[None, :, 0] * hw[:, None])[..., None] + O[:, None] * (q[None, :, 1] * ht[:, None])[..., None]; m = outward(skin(P, cap=(True, True)))
    if hi:
        n = len(m.V); face = np.zeros(n); g = np.tile(np.where((np.abs(q[:, 0]) < .66) | ((q[:, 1] < .60) & (q[:, 1] > -.70)), 1., 0.), (len(c), 1)); face[:g.size] = g.ravel(); along = np.zeros(n); along[:g.size] = np.repeat(s, len(q)); side = np.zeros(n); side[:g.size] = np.tile(q[:, 0], len(c)); m.A = {"face": face, "along": along, "side": side}
    return m
horn = pair(horn_)
HC0, HK = np.array([0., -30, 352]), np.array([.60, .72, .78]); HO = np.array([0., -44, 20])      # a slim crest, set back on the neck, so the face and the side horns come first
def unhorn(p): return (p - HO - HC0) / HK + HC0
for m_ in horn: m_.V = HC0 + (m_.V - HC0) * HK + HO
# ---- the pair that curls out to both sides of the head
SP = np.array([(48, -262, 246), (104, -250, 300), (170, -246, 312), (228, -262, 280), (250, -292, 220), (232, -322, 172), (194, -336, 166), (174, -338, 196), (190, -338, 214)], float) + [0, -8, 54]; SR = [46, 50, 48, 42, 34, 26, 18, 11, 4]
from scipy.interpolate import CubicSpline, PchipInterpolator
def shorn_(hi):
    u0 = np.linspace(0, 1, len(SP)); n = 420 if hi else 15; u = np.linspace(0, 1, n); c = CubicSpline(u0, SP)(u); r = PchipInterpolator(u0, SR)(u); T = unit(np.gradient(CubicSpline(u0, SP)(np.linspace(0, 1, 2000)), axis=0))[(u * 1999).astype(int)]
    ctr = np.array([196., -308, 280]); B = unit(np.cross(T, np.array([.12, -1, .25]))); B = B * np.sign((B * (c - ctr)).sum(1) + 1e-6)[:, None] if False else B; W = unit(np.cross(B, T)); k = 96 if hi else 6; a = np.arange(k) / k * math.tau
    ph = u * 21; rg = 1 + (.075 * (1 - np.abs(2 * (ph % 1) - 1) ** .6 * 1.0) * 1.0 - .02) * (1 if hi else 0) * smooth(1, .9, u); q = np.stack([np.cos(a), np.sin(a)], 1); w = np.stack([1.0 + .10 * np.cos(3 * a), 1.0 + .10 * np.cos(3 * a)], 1); q = q * w
    m = outward(skin(c[:, None] + (B[:, None] * q[None, :, :1] + W[:, None] * q[None, :, 1:] * .92) * (r * rg)[:, None, None], cap=(True, True)))
    if hi: al = np.ones(len(m.V)); al[:n * k] = np.repeat(u, k); m.A = {"along": al}
    return m
shorn = pair(shorn_)
# ---- flesh
def bodyc():
    c = Clay(46).ball((0, -62, 262), (150, 118, 142)).ball((0, 128, 214), (146, 112, 112)).ball((0, 30, 214), (138, 120, 108)).ball((0, 20, 296), (120, 120, 80)); c.cap((0, -90, 312), (0, -160, 306), 92, 80, k=30); c.ball((0, -70, 150), (104, 90, 62), k=30)
    for s in (1, -1): c.ball((s * 96, -108, 282), (74, 62, 78), k=26); c.ball((s * 106, 140, 196), (72, 92, 96), k=24)
    return c
BC_ = bodyc()
def body(): return clay(BC_, 460, 3.2, 1)
def arm():
    c = Clay(16).cap((122, -104, 184), (130, -112, 128), 60, 62).cap((130, -112, 128), (130, -114, 52), 60, 60); c.cap((130, -122, 50), (130, -124, 38), 66, 68, k=6); c.box((130, -120, -20), (120, 120, 40), 0, k=0, cut=True); return clay(c, 190, 2.6, 1)
def thigh():
    c = Clay(16).cap((104, 150, 190), (110, 176, 112), 74, 59).cap((110, 176, 110), (110, 180, 52), 56, 57); c.cap((110, 172, 48), (110, 170, 38), 62, 64, k=6); c.box((110, 172, -20), (120, 120, 40), 0, k=0, cut=True); return clay(c, 180, 2.6, 1)
def hoof(x, y, w, d):
    """Two big toes with a deep gap and a rounded top."""
    o = []
    for s in (1, -1):
        c = Clay(6); X = x + s * w * .25; c.box((X, y + d * .02, 4), (w * .25, d * .44, 56), 20); c.box((X, y - d * .22, 0), (w * .25, d * .30, 48), 20, rot('x', 16), k=10); c.box((X, y, -46), (90, 140, 48), 0, k=0, cut=True); c.box((x - s * 60 + s * 1.5, y, 20), (60, 160, 80), 3, k=3, cut=True); o.append(clay(c, 58, 1.8, 1))
    return group(o)
def head():
    c = Clay(22).ball((0, -222, 196), (86, 84, 84)).cap((0, -236, 224), (0, -206, 240), 62, 56, k=26); c.ball((0, -262, 168), (74, 56, 58)); c.cap((0, -276, 158), (0, -322, 136), 50, 38, k=20); c.box((0, -318, 122), (58, 34, 37), 29, k=11); c.ball((0, -300, 94), (48, 38, 24), k=8)
    for s in (1, -1):
        c.cap((s * 29, -362, 128), (s * 24, -334, 118), 15, 11, k=6, cut=True); c.ball((s * 72, -286, 188), (46, 40, 40), k=14); c.ball((s * 77, -319, 194), (36, 24, 24), rot("y", s * 24), k=5, cut=True); c.cap((s * 26, -336, 196), (s * 112, -282, 236), 13, 13, k=6)
        c.line([(s * 78, -212, 232), (s * 108, -214, 250), (s * 128, -218, 268)], [21, 20, 4], k=8); c.ball((s * 108, -232, 250), (16, 11, 13), rot("y", -s * 35), k=4, cut=True)
    c.cap((-36, -345, 98), (36, -345, 98), 4, k=3, cut=True); return clay(c, 500, 2.3, 1)
HS, HP_, HD = 1.15, np.array([0., -222, 180]), np.array([0., -44, 58])      # the face, bigger, lower and further forward
def hin(p): return (p - HD - HP_) / HS + HP_
def hout(p): return HP_ + (np.asarray(p, float) - HP_) * HS + HD
def headm():
    p = head()
    for m in p: m.V = hout(m.V)
    return p
EY0 = lambda s: np.array([s * 72, -318, 188.])
EY = lambda s: hout(EY0(s))
eye = lambda s: turned([(33, -10), (28, 5), (0, 10)], [0, 5, 0], EY(s), (s * .42, -1, .62), (s * .95, 0, 1), seg=8, squash=(1.26, .58), arc=1)
# ---- plates. Raised rims live on the dense shape and are painted in
def strap(pts, w, th, lo, c0, seg_r=.7, dome=0):
    c0 = np.asarray(c0, float); out = lambda p: unit((p - c0) * [1, .3, 1]); return sweep(pts, [(-w, -th), (w, -th), (w, th), (0, th + dome), (-w, th)] if dome else [(-w, -th), (w, -th), (w, th), (-w, th)], th * seg_r, out, lo=lo, arc=1 if not dome else 0)
CP = [(140, -120, 96), (170, -150, 176), (167, -148, 276), (118, -112, 356), (0, -66, 404)]; CP = CP + [(-x, y, z) for x, y, z in CP[-2::-1]]
_CS = outline([(-38, -13), (38, -13), (38, 19), (26, 19), (24, 11), (-24, 11), (-26, 19), (-38, 19)], [4, 4, 4, 3, 1, 1, 3, 4], True, True)
collar = sweep(CP, [(-38, -13), (38, -13), (38, 16), (-38, 16)], 7, lambda p: unit((p - [0, -20, 230]) * [1, .3, 1]), lo=15, arc=1, hi_sect=_CS)
# a second band behind the first, over the shoulders, and one round the rump
def band(pts, w, lo, c0, fl=(1, .3, 1)):
    q = outline([(-w, -9), (w, -9), (w, 13), (w - 9, 13), (w - 11, 6), (11 - w, 6), (9 - w, 13), (-w, 13)], [3, 3, 3, 2, 1, 1, 2, 3], True, True); return sweep(pts, [(-w, -9), (w, -9), (w, 10), (-w, 10)], 5, lambda p: unit((p - np.asarray(c0, float)) * np.array(fl)), lo=lo, arc=0, hi_sect=q)
RP = [(148, 158, 214), (134, 172, 268), (96, 178, 306), (48, 176, 326), (0, 174, 332)]; RP = RP + [(-x, y, z) for x, y, z in RP[-2::-1]]
rump = band(RP, 26, 9, (0, 110, 200), (1, .35, 1))
HB_ = [0.0]      # the raised border, on the dense shape only
def cap_(at, r, ax, ang, th, nu=13, nv=4, sq=0):
    A = frame(ax, (0, 1, 0)); at = np.asarray(at, float); r = np.asarray(r, float)
    def fn(u, v): a = u * math.tau; t = v * ang * (1 + sq * np.cos(2 * a)) + .02; d = np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], -1) @ A.T; return at + d * r * (1 + .10 * smooth(.62, 1, v) + HB_[0] * .075 * smooth(.80, .85, v))[..., None]
    def one(hi):
        HB_[0] = 1.0 if hi else .5; a, b = (420, 150) if hi else (nu, nv); u = np.arange(a) / a; v = np.linspace(0, 1, b); V, U = np.meshgrid(v, u, indexing="ij"); P = fn(U, V); N = unit(P - at); o = [P, (P[-1] - N[-1] * th * .5)[None] + 0, (P[-1] - N[-1] * th)[None], P[-1 - (10 if hi else 1)][None] - N[-1 - (10 if hi else 1)] * th]; return outward(skin(np.concatenate(o), cap=(True, False)))
    return pair(one)
pld = cap_((122, -108, 178), (104, 106, 104), (.66, .06, .74), 1.34, 14, 15, 3)      # the lower shoulder plate
plu = cap_((116, -118, 252), (98, 98, 94), (.74, -.30, .60), 1.22, 13, 14, 3)      # the one lying on it
def sadd(u, v):
    q = 2 * u - 1; w = 2 * v - 1; a = q * 1.62 * (1 - .13 * np.abs(w) ** 4); w = w * (1 - .11 * np.abs(q) ** 4); top = 396 - 66 * smooth(-1, 1.1, w); hw = 158 - 6 * w; P = np.stack([hw * np.sin(a), 62 + w * 96, 236 + (top - 236) * np.cos(a)], -1); d = unit((P - [0, 62, 236]) * [1, 0, 1]); sp = P.shape; P, d = P.reshape(-1, 3), d.reshape(-1, 3)
    for _ in range(14): P = P + d * np.clip(17 - BC_.field(P), 0, 20)[:, None]
    return P.reshape(sp)
def sadh(u, v): q = np.abs(2 * u - 1); w = np.abs(2 * v - 1); d = np.minimum((1 - q) * 243, (1 - w) * 96); P = sadd(u, v); return P + unit((P - [0, 62, 236]) * [1, 0, 1]) * (10 * smooth(30, 24, d))[..., None]
saddle = shell(sadh, 12, 4, 18, (300, 150))[0], shell(sadd, 12, 4, 18, (24, 11))[1]
def tagged(p, fn): p[0].A = {k: v for k, v in fn(p[0].V).items()}; return p
girth = group([strap([(s * 156, 62, 226), (s * 152, 62, 160), (s * 112, 62, 108), (s * 40, 62, 92)], 25, 9, 5, (0, 62, 220)) for s in (1, -1)] + [block((18, 72, 62), 8, (s * 154, 62, 138), rot("y", s * 12)) for s in (1, -1)])
def cuff(x, y, tilt, w):
    p = turned([(w - 14, -25), (w, -27), (w + 6, -20), (w + 4, 20), (w - 2, 27), (w - 14, 26)], [0, 5, 4, 4, 5, 0], (x, y, 92), (0, tilt, 1), seg=12, arc=0); R = frame((0, tilt, 1), (0, 1, 0)); o = [p]
    for a in ((-1.25,) if y < 0 else ()): d = np.array([math.cos(a), math.sin(a), 0]); o.append(rivet(np.array([x, y, 92]) + d * (w + 4), d, 15, 12, seg=6))
    return group(o)
ds = lambda s: [((0, -62, 420), (0, 0, 1), 17), ((s * 106, -106, 376), (s * .6, -.3, .75), 17), ((s * 180, -166, 286), (s * .9, -.5, .3), 18), ((s * 158, -4, 248), (s, 0, .1), 17), ((s * 152, 122, 246), (s, 0, .15), 17), ((s * 120, 186, 288), (s * .7, .5, .5), 14)]
bolts = group([rivet(p, d, r, r * .78, seg=5) for s in (1, -1) for i, (p, d, r) in enumerate(ds(s)) if i or s > 0] + [rivet((0, 186, 334), (0, .5, 1), 14, 11, seg=7)])
tail = limb([(0, 200, 302), (0, 244, 284), (0, 262, 226), (0, 254, 142)], [32, 28, 20, 4], lo=6, seg=7)
def ankle(leg, hf):
    def f(V): k = smooth(48, 70, V[:, 2]); return [(leg, k), (hf, 1 - k)]
    return f
LF, LB, HF, HB, CF, CB = arm(), thigh(), hoof(130, -136, 156, 150), hoof(110, 168, 140, 132), cuff(130, -114, -.16, 68), cuff(110, 180, .06, 64)
parts = [Part("horn", horn, "stone", "head", 1.15, reach=16), Part("head", headm(), "hide", "head", 1.25), Part("sh_l", shorn, "stone", "head", 1.1, reach=16), Part("sh_r", mirrored(shorn), "stone", "head", 1.1, reach=16), Part("body", body(), "hide", "body", .85, reach=24), Part("eye_l", eye(1), "eye", "eyes", 1.2), Part("eye_r", eye(-1), "eye", "eyes", 1.2)]
for s in "lr":
    m = (lambda q: q) if s == "l" else mirrored
    parts += [Part("leg_" + s, m(LF), "hide", ankle("leg_" + s, "hoof_" + s), .85), Part("back_" + s, m(LB), "hide", ankle("back_" + s, "heel_" + s), .75), Part("hoof_" + s, m(HF), "stone", "hoof_" + s, 1), Part("heel_" + s, m(HB), "stone", "heel_" + s, .8), Part("cuff_" + s, m(CF), "stone", "leg_" + s, .9), Part("cufb_" + s, m(CB), "stone", "back_" + s, .75), Part("pld_" + s, m(pld), "stone", "body", 1.0, reach=14), Part("plu_" + s, m(plu), "stone", "body", 1.0, reach=14)]
parts += [Part("collar", collar, "stone", "body", 1, reach=16), Part("rump", rump, "stone", "body", .8, reach=14), Part("saddle", saddle, "stone", "body", .95, sheet=70, reach=22), Part("girth", girth, "stone", "body", .7), Part("bolts", bolts, "bolt", "body", .9), Part("tail", tail, "hide", "tail", .8)]
# ---- paint: dark forged iron, broad light, thin bright rubbed edges. Nothing speckled
def calm(t):
    """Evens out the edge measure over the nearest spots, or a thin ridge comes out as a row of stitches."""
    if getattr(t, "calmed", None) is not None: return
    from scipy.spatial import cKDTree
    q = cKDTree(t.p); _, i = q.query(t.p, k=min(24, len(t.p)), workers=2); t.fine = t.fine[i].mean(1); t.n = unit(t.n[i].mean(1)); t.ao = t.ao[i].mean(1); t.near = t.near[i].mean(1); t.calmed = i
def forged(t, tones=((4, 5, 9), (11, 14, 23), (23, 29, 46), (50, 61, 88)), edge=(104, 122, 158), plate=44, k=1.0, line=1.0, lift=.06, tint=None):
    calm(t); d1, d2, idn = cells(t.p, plate, t.seed, .95, .30); q1, q2, qid = cells(t.p, plate * .45, t.seed + 5, .95, .35); big = noise(t.p, 90, t.seed + 1, 2); f = np.clip(rel(t.fine, 97), -1, 1); b = np.clip(rel(t.broad, 95.5), -1, 1); ao = smooth(.08, .95, t.ao)
    v = .03 + lift + .74 * sun(t.n) ** 1.5 + .26 * (big - .5) + .075 * (idn - .5) + .05 * (qid - .5) + .07 * b; v = v * (.20 + .80 * ao); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    on = smooth(.45, .62, noise(t.p, 46, t.seed + 8, 2)); c = mix(c, np.asarray(edge, float), smooth(.045, .012, d2) * on * .075 * line * ao)      # the fine web of light lines
    c = mix(c, np.array([10., 9, 11]), np.clip(smooth(.25, .95, -f) * .7 + smooth(.40, .10, t.near) * .6, 0, 1)); e = smooth(.34, .72, f) * smooth(.25, .6, t.ao) * (.50 + .50 * np.clip(t.n[:, 2] + .7, 0, 1)); c = mix(c, np.asarray(edge, float), e * .80)
    c = c + (shine(t.n, 14) * smooth(.4, .8, t.ao) * .34 * k)[:, None] * np.array([92, 91, 98.]); return c, None, .3 + .3 * e, 0 * v, 0 * v
def rim(c, d, w, t, edge=(104, 122, 158), a=5.0):
    """A plate's raised border: d = distance to its edge. A soft light band on its top, a dark one inside it. The step
    itself is laid over with one plain tone, since the fine shape there breaks up into dots."""
    L = .45 + .75 * sun(t.n); ao = smooth(.1, .7, t.ao); E = np.asarray(edge, float) * np.clip(L, 0, 1.1)[:, None]; m = w - 6.5
    pl = np.array([18., 22, 34]) * (.6 + .8 * sun(t.n))[:, None]; c = mix(c, c * 1.35 + 6, smooth(w, w - 3, d) * .8); c = mix(c, pl, smooth(13, 8, np.abs(d - w - 1)) * .95); c = mix(c, c * .45, smooth(w + 11, w + 5, d) * smooth(w - 3, w + 4, d) * .85)
    c = mix(c, E, smooth(a * 1.7, a * .4, np.abs(d - m)) * .80 * ao); return mix(c, E, smooth(a * 1.4, a * .5, np.abs(d - 2)) * .75 * ao)
def crack(c, p, pts, w, edge=(134, 134, 139), seed=3, wob=9):
    from paint import line_dist
    q = p + (np.stack([noise(p, 26, seed + i, 2) for i in range(3)], 1) - .5) * wob; d, s = line_dist(q, np.array(pts, float)); r = w * (1 - .75 * s) * (.75 + .5 * noise(p, 14, seed + 5, 1)); c = mix(c, np.asarray(edge, float), smooth(r + 4, r + 1.5, d) * .45); return mix(c, np.array([8., 7, 8]), smooth(r + 1, r - .6, d) * .96)
CR = None
def ember(c, gl, p, pts, w, seed=3, wob=14):
    """A crack with fire in it."""
    from paint import line_dist
    q = p + (np.stack([noise(p, 26, seed + i, 2) for i in range(3)], 1) - .5) * wob; d, s = line_dist(q, np.array(pts, float)); r = w * (1 - .6 * s) * (.75 + .5 * noise(p, 14, seed + 5, 1)); c = mix(c, np.array([150., 44, 8]), smooth(r + 13, r, d) * .6); h = smooth(r + 1.2, r * .3, d); c = mix(c, ramp(h, (0, (190, 60, 8)), (.5, (255, 126, 20)), (1, (255, 206, 90))).astype(float), smooth(r + 1.5, r - .5, d)); return c, np.maximum(gl, .76 * h)
WARM = ((74, 54, 34), (176, 148, 104), (242, 218, 170), (255, 252, 226))
def shornp(t):
    c, *r = forged(t, tones=WARM, edge=(250, 242, 226), plate=60, line=.4); u = t.x["along"][t.calmed].mean(1); ph = (u * 21) % 1; g = smooth(.20, .05, np.minimum(ph, 1 - ph)) * smooth(.99, .93, u); c = mix(c, np.array([62., 40, 22]), g * .85); c = mix(c, np.array([250., 240, 220]) * (.55 + .5 * sun(t.n))[:, None], smooth(.22, .06, np.abs(ph - .30)) * smooth(.2, .6, t.ao) * .45)
    c = mix(c, c * [.62, .58, .56], smooth(.16, .0, u) * .8); return (c, *r)
def hornp(t):
    t.p = unhorn(t.p)
    c, *r = forged(t, tones=((10, 12, 20), (30, 36, 54), (58, 68, 94), (108, 122, 154)), edge=(176, 190, 216)); fc, al, sd = t.x["face"][t.calmed].mean(1), t.x["along"], t.x["side"]; c = mix(c * .92, c * 1.18, smooth(.25, .75, fc)); g = np.abs(fc - .5); c = mix(c, np.array([150., 166, 198]) * (.55 + .5 * sun(t.n))[:, None], smooth(.50, .06, g) * smooth(.15, .5, t.ao) * .85)
    w = (noise(t.p, 44, 4, 1) - .5); gl = 0 * al
    for a0, k, s0 in ((.31, .0105, 1), (.20, .0085, -1), (.43, .0070, 1)):
        d = np.abs(al - a0 - .030 * w - .012 * np.sin(sd * 5 + a0 * 40)); ln = smooth(k * (1.05 - .3 * sd * s0) * .62, k * .25, d); c = mix(c, np.array([164., 163, 174]), smooth(k * 1.5, k * .8, d) * (1 - ln) * .5 * (fc > .4)); c = mix(c, np.array([7., 6, 7]), ln * .95); hot = smooth(k * .55, k * .15, d) * (fc > .4); c = mix(c, np.array([255., 138, 26]), hot * .95); c = mix(c, np.array([214., 84, 20]), smooth(k * 2.6, k * .6, d) * (1 - ln) * .45); gl = np.maximum(gl, .74 * hot)
    # little nicks along the bright edges
    nk = smooth(.80, .92, np.sin(al * 210 + 3 * w)) * smooth(.45, .2, g) ; c = mix(c, np.array([18., 17, 19]), 0 * nk); q = t.p - SC; uu, vv_, dn = q @ E1, q @ UP, q @ ND; rho = np.hypot(uu, vv_); ph0 = np.arctan2(-vv_, -uu) % math.tau; ph1 = -np.log(np.maximum(rho, 1) / (R0 * .69)) / KR; h = ((ph1 - ph0) / math.tau) % 1; on = smooth(R0 * .62, R0 * .50, rho) * smooth(-30, -5, dn) * (t.n @ ND > .25); gd = np.abs(h - .5) * math.tau * KR * rho; c = mix(c, np.array([22., 20, 26]), smooth(8.5, 4.5, gd) * on * .95); c = mix(c, np.array([238., 228, 212]), smooth(3.5, 1, np.abs(gd - 12.5)) * on * (h < .5) * .75); core = 0 * rho; c = mix(c, np.array([255., 120, 20]), core); gl = np.maximum(gl, core * .9); q = np.linalg.norm(q - (q @ ND)[:, None] * ND, axis=1); return (mix(c, np.array([15., 15, 17]) * (.5 + sun(t.n))[:, None], smooth(9, 5, q) * .9), r[0], r[1], gl, r[3])
HT = ((14, 12, 15), (40, 35, 40), (72, 64, 70), (118, 108, 114))
def hide(t, tones=HT):
    j = np.linalg.norm((np.abs(t.p) * [1, 0, 0] + t.p * [0, 1, 1] - [104, 156, 152]) / [84, 90, 62], axis=1); j = smooth(1.25, .75, j); q_ = unit(np.stack([t.p[:, 0] - 104 * np.sign(t.p[:, 0]), t.p[:, 1] - 146, np.full(len(t.p), 12.)], 1)); t.n = unit(t.n * (1 - j)[:, None] + q_ * j[:, None]); t.fine = t.fine * (1 - j); t.broad = t.broad * (1 - j); t.ao = t.ao * (1 - j) + .80 * j; t.near = np.maximum(t.near, j)      # no dark seam where the thigh meets the body
    big = noise(t.p, 80, t.seed + 1, 2); d1, d2, idn = cells(t.p, 34, t.seed + 3, .95, .35); f = np.clip(rel(t.fine, 97), -1, 1); b = np.clip(rel(t.broad, 95.5), -1, 1); ao = smooth(.08, .95, t.ao); v = .06 + .62 * sun(t.n) ** 1.3 + .16 * (big - .5) + .035 * (idn - .5) + .16 * b; v = v * (.14 + .86 * ao); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    c = mix(c, np.array([9., 6, 7]), np.clip(smooth(.25, .95, -f) * .6 + smooth(.42, .10, t.near) * .6, 0, 1)); c = mix(c, np.array([132., 118, 120]), smooth(.6, 1, f) * smooth(.3, .7, t.ao) * .3); return c, None, .14 + 0 * v, 0 * v, 0 * v
LEGT = ((44, 37, 34), (98, 85, 76), (144, 128, 114), (196, 180, 160))
def legp(t):      # dark where it leaves the body, pale toward the hoof
    c, *r = hide(t, LEGT); d = hide(t)[0]; return (mix(c, d, smooth(120, 205, t.p[:, 2])), *r)
HEADT = ((56, 42, 32), (134, 110, 88), (196, 172, 142), (248, 228, 194))
def headp(t):
    t.p = hin(t.p); c, *r = hide(t, HEADT); sn = smooth(-272, -300, t.p[:, 1]) * smooth(170, 156, t.p[:, 2]); g = forged(t, tones=((62, 46, 36), (150, 124, 100), (214, 190, 158), (255, 240, 212)))[0]; c = mix(c, g, sn * .8)
    for s in (1, -1):
        d = np.linalg.norm((t.p - EY0(s)) * [.8, .6, 1.1], axis=1); c = mix(c, np.array([176., 74, 14]), smooth(54, 28, d) * .6); n = np.linalg.norm((t.p - [s * 28, -350, 125]) * [1, .5, 1], axis=1); c = mix(c, np.array([8., 5, 6]), smooth(17, 11, n) * .85)
    return (c, *r)
def bodyp(t): c, *r = hide(t); c = crack(c, t.p, onbody([(156, 118, 236), (152, 140, 216), (148, 156, 206), (140, 176, 176)]), 5, (92, 84, 85)); c = crack(c, t.p, onbody([(-150, 120, 226), (-148, 142, 206), (-140, 166, 180)]), 4.5, (92, 84, 85)); return (c, *r)
def hoofp(y0):
    def f(t): c, *r = forged(t, tones=((48, 40, 33), (124, 108, 90), (184, 166, 140), (238, 222, 192)), edge=(255, 244, 218), plate=30); z = t.p[:, 2]; c = mix(c, c * .55, smooth(10, 0, z) * .7); c = mix(c, np.array([150., 149, 159]), smooth(2.6, 1, np.abs(z - 9 - 4 * noise(t.p, 18, 5, 1))) * smooth(.3, .7, t.ao) * .5); return (c, *r)
    return f
def capp(s, at=(122, -108, 178), r_=(104, 106, 104), ax=(.66, .06, .74), ang=1.34):
    A = frame(ax, (0, 1, 0))
    def f(t):
        c, *r = forged(t); p = t.p * [s, 1, 1]; q = unit((p - np.array(at)) / np.array(r_)) @ A; a = np.arccos(np.clip(q[:, 2], -1, 1)); d = (ang - a) * 100; c = rim(c, d, 17, t); X, Y = A[:, 0], A[:, 1]; pt = lambda x, y: np.array(at) + unit(A @ np.array([x, y, 1.])) * np.array(r_) * 1.02; g = r[2]
        for L, w in (([(-.9, .35), (-.35, .10), (.1, .32), (.55, .05), (1.0, .25)], 5.5), ([(.1, .32), (.18, -.25), (.0, -.75)], 4.5)): c, g = ember(c, g, p, [pt(*q) for q in L], w, seed=6)
        return (c, r[0], r[1], g, r[3])
    return f
def collarp(t):
    c, *r = forged(t); p = curve(CP, 1, n=400); from scipy.spatial import cKDTree
    _, i = cKDTree(p).query(t.p); T = unit(np.gradient(p, axis=0))[i]; U = unit((p[i] - [0, -20, 230]) * [1, .3, 1]); X = unit(np.cross(U, T)); d = 38 - np.abs(((t.p - p[i]) * X).sum(1)); top = smooth(.1, .5, (t.n * U).sum(1)); return (mix(c, rim(c, d, 13, t), top), *r)
def saddlep(t):
    c, *r = forged(t, plate=50); p = t.p; w0 = (p[:, 1] - 62) / 96; tp = 396 - 66 * smooth(-1, 1.1, w0); hw = 158 - 6 * w0; a = np.arctan2(p[:, 0] / hw, (p[:, 2] - 236) / (tp - 236)); q = np.clip(np.abs(a) / 1.62, 0, 1); yl = 96 * (1 - .11 * q ** 4); d = np.minimum((1.62 * (1 - .13 * np.clip(np.abs(w0), 0, 1) ** 4) - np.abs(a)) * 150, yl - np.abs(p[:, 1] - 62)); in_ = smooth(24, 30, d); c = mix(c * 1.12, c * .78, in_); c = rim(c, d, 26, t)
    on = lambda *q: [sadd(np.array([u]), np.array([v]))[0] for u, v in q]
    for m in (0, 1): g = lambda u: 1 - u if m else u; c = crack(c, p, on((g(.74), .22), (g(.79), .42), (g(.77), .52), (g(.80), .78)), 6, seed=5 + m); c = crack(c, p, on((g(.79), .42), (g(.85), .36)), 4.5, seed=5 + m)
    c, g = ember(c, r[2], p, on((.40, .16), (.46, .40), (.42, .60), (.52, .86)), 6.5, seed=2); c, g = ember(c, g, p, on((.46, .40), (.60, .52), (.72, .44)), 5, seed=4); return (c, r[0], r[1], g, r[3])
def onbody(pts):
    q = np.array(pts, float); d = unit(q - [0, 60, 220])
    for _ in range(30): q = q - d * BC_.field(q)[:, None] * .8
    return q
BT = lambda t: forged(t, tones=((40, 26, 16), (112, 72, 38), (182, 122, 64), (244, 190, 120)), edge=(255, 224, 168), plate=80, k=1.8, line=0)
def dim(f):      # full glow comes out speckled in the game
    def g(t): c, a, b, q, d = f(t); return c, a, b, .78 * q, d
    return g
PAINT = {"sh_l": shornp, "sh_r": shornp, "horn": hornp, "head": headp, "body": bodyp, "tail": hide, "collar": collarp, "saddle": saddlep, "girth": forged, "bolts": BT, "pld_l": capp(1), "pld_r": capp(-1), "plu_l": capp(1, (116, -118, 252), (98, 98, 94), (.74, -.30, .60), 1.22), "plu_r": capp(-1, (116, -118, 252), (98, 98, 94), (.74, -.30, .60), 1.22), "rump": lambda t: forged(t), **{k + "_" + s: v for s in "lr" for k, v in (("leg", legp), ("back", legp), ("hoof", hoofp(0)), ("heel", hoofp(0)), ("cuff", forged), ("cufb", forged))}, "eye_l": dim(glow_eye(EY(1), 38)), "eye_r": dim(glow_eye(EY(-1), 38))}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 20, 210)), ("head", 1, (0, -112, 296)), ("leg_l", 0, (126, -108, 205)), ("leg_r", 0, (-126, -108, 205)), ("back_l", 0, (108, 158, 190)), ("back_r", 0, (-108, 158, 190)), ("tail", 1, (0, 206, 298)), ("eyes", 2, (0, -304, 189)), ("hoof_l", 3, (130, -114, 58)), ("hoof_r", 4, (-130, -114, 58)), ("heel_l", 5, (110, 180, 58)), ("heel_r", 6, (-110, 180, 58))]

if __name__ == "__main__": print({p.name: len(p.lo.F) for p in parts} if hasattr(parts[0], "lo") else [k for k in vars(parts[0])])
