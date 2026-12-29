"""The stone ram, sheet 06, second build. A battering ram that walks: one massive horn from the neck over the brow, curling into a spiral."""
import numpy as np, math
from shapes import *
from sdf import Clay, clay, lighten
from bake import Part
from paint import smooth, mix, ramp, noise, cells, bump
from crowdkit import *
SCALE = 1.8 / 460; FAR = 760; TEX = 1024
# ---- the horn. x = its left, y = back
TH = math.radians(64); E1 = np.array([math.sin(TH), math.cos(TH), 0]); ND = unit(np.array([math.cos(TH), -math.sin(TH), .52])); UP = unit(np.cross(ND, E1)); UP = UP * np.sign(UP[2]); SC = np.array([26, -300, 290.]); R0, KR = 112, .152
def rowsof(hi):
    """Middle line, half width, half thickness, way it faces, for each row."""
    arch = [(0, -20, 312), (0, -66, 374), (0, -122, 412), (0, -186, 424), (-10, -250, 410), (-32, -304, 366)]; ph = np.linspace(0, math.tau * 1.62, 90); r = R0 * np.exp(-KR * ph) * .69
    sp = SC - E1 * (r * np.cos(ph))[:, None] - UP * (r * np.sin(ph))[:, None] + ND * (14 * smooth(1.2, 8, ph))[:, None]; pts = np.concatenate([np.array(arch, float), sp]); c = curve(pts, 1, n=1600)
    d = np.linalg.norm(c[:, None] - sp[None, :1], axis=2)[:, 0]; k0 = int(np.argmin(d)); from scipy.ndimage import gaussian_filter1d
    w_ = np.exp(-((np.arange(1600) - k0 + 10) / 95.) ** 4)[:, None]; c = c * (1 - w_) + gaussian_filter1d(c, 34, axis=0, mode="nearest") * w_; L = np.arange(1600) / 1600; T = unit(np.gradient(c, axis=0)); a = smooth(k0 * .38, k0 * 1.12, np.arange(1600)); W = unit(np.array([1., 0, 0]) * (1 - a)[:, None] + ND * a[:, None])
    # how far round the spiral each point is
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]; phi = np.interp(s - s[k0], ss, ph, left=-1); R = R0 * np.exp(-KR * np.maximum(phi, 0)); f = np.clip(s / s[k0], 0, 1)
    ht = np.where(phi < 0, np.interp(f, [0, .25, .6, 1], [30, 37, 36, R0 * .325]), R * .325); hw = np.where(phi < 0, np.interp(f, [0, .3, .62, 1], [62, 86, 82, 56]), 56 - 22 * smooth(0, 9, phi))
    e = s[-1] - s; k = np.clip(e / 16, 0, 1) ** .5; ht, hw = ht * (.35 + .65 * k), hw * (.6 + .4 * k)
    if hi: i = np.linspace(0, 1599, 520).astype(int)
    else: w = np.where(phi < 0, .034, .17 / np.maximum(R / R0 * 2.6, .55) * .45); q = np.cumsum(w); i = np.unique(np.searchsorted(q, np.linspace(q[0], q[-1], 33)).clip(0, 1599))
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
# ---- flesh
def bodyc():
    c = Clay(46).ball((0, -62, 262), (150, 118, 142)).ball((0, 128, 214), (146, 112, 112)).ball((0, 30, 214), (138, 120, 108)).ball((0, 20, 296), (120, 120, 80)); c.cap((0, -90, 312), (0, -160, 306), 92, 80, k=30); c.ball((0, -70, 150), (104, 90, 62), k=30)
    for s in (1, -1): c.ball((s * 96, -108, 282), (74, 62, 78), k=26); c.ball((s * 106, 140, 196), (72, 92, 96), k=24)
    return c
BC_ = bodyc()
def body(): return clay(BC_, 540, 3.2, 1)
def arm():
    c = Clay(16).cap((122, -104, 184), (130, -112, 128), 60, 62).cap((130, -112, 128), (130, -114, 52), 60, 60); c.cap((130, -122, 50), (130, -124, 38), 66, 68, k=6); c.box((130, -120, -20), (120, 120, 40), 0, k=0, cut=True); return clay(c, 190, 2.6, 1)
def thigh():
    c = Clay(16).cap((108, 150, 200), (110, 176, 110), 60, 58).cap((110, 176, 110), (110, 180, 52), 56, 57); c.cap((110, 172, 48), (110, 170, 38), 62, 64, k=6); c.box((110, 172, -20), (120, 120, 40), 0, k=0, cut=True); return clay(c, 180, 2.6, 1)
def hoof(x, y, w, d):
    """Two big toes with a deep gap and a rounded top."""
    o = []
    for s in (1, -1):
        c = Clay(6); X = x + s * w * .25; c.box((X, y - d * .06, 8), (w * .25, d * .50, 58), 34); c.cap((X, y - d * .30, 6), (X, y - d * .26, 30), w * .25, w * .16, k=14); c.box((X, y, -46), (90, 140, 48), 0, k=0, cut=True); c.box((x - s * 60 + s * 1.5, y, 20), (60, 160, 80), 3, k=3, cut=True); o.append(clay(c, 74, 1.8, 1))
    return group(o)
def head():
    c = Clay(22).ball((0, -222, 196), (86, 84, 84)).cap((0, -236, 260), (0, -196, 338), 60, 56, k=26); c.ball((0, -262, 168), (74, 56, 58)); c.cap((0, -276, 158), (0, -322, 136), 50, 38, k=20); c.box((0, -318, 122), (58, 34, 37), 29, k=11); c.ball((0, -300, 94), (48, 38, 24), k=8)
    for s in (1, -1):
        c.cap((s * 29, -362, 128), (s * 24, -334, 118), 15, 11, k=6, cut=True); c.ball((s * 63, -299, 191), (26, 22, 18), rot("y", s * 24), k=6, cut=True); c.cap((s * 18, -308, 204), (s * 84, -278, 226), 15, 13, k=9)
        c.line([(s * 78, -212, 232), (s * 108, -214, 250), (s * 128, -218, 268)], [21, 20, 4], k=8); c.ball((s * 108, -232, 250), (16, 11, 13), rot("y", -s * 35), k=4, cut=True)
    c.cap((-36, -345, 98), (36, -345, 98), 4, k=3, cut=True); return clay(c, 560, 2.3, 1)
EY = lambda s: np.array([s * 62, -303, 190.])
eye = lambda s: turned([(19, -7), (17, 2), (0, 6)], [0, 5, 0], EY(s), (s * .40, -1, .22), (s * .62, 0, 1), seg=8, squash=(1.18, .60), arc=1)
# ---- plates. Raised rims live on the dense shape and are painted in
def strap(pts, w, th, lo, c0, seg_r=.7, dome=0):
    c0 = np.asarray(c0, float); out = lambda p: unit((p - c0) * [1, .3, 1]); return sweep(pts, [(-w, -th), (w, -th), (w, th), (0, th + dome), (-w, th)] if dome else [(-w, -th), (w, -th), (w, th), (-w, th)], th * seg_r, out, lo=lo, arc=1 if not dome else 0)
CP = [(140, -120, 96), (170, -150, 176), (167, -148, 276), (118, -112, 356), (0, -66, 404)]; CP = CP + [(-x, y, z) for x, y, z in CP[-2::-1]]
collar = strap(CP, 38, 13, 15, (0, -20, 230))
def cap_(at, r, ax, ang, th, nu=13, nv=4, sq=0):
    A = frame(ax, (0, 1, 0)); at = np.asarray(at, float); r = np.asarray(r, float)
    def fn(u, v): a = u * math.tau; t = v * ang * (1 + sq * np.cos(2 * a)) + .02; d = np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], -1) @ A.T; return at + d * r * (1 + .10 * smooth(.62, 1, v))[..., None]
    def one(hi):
        a, b = (420, 150) if hi else (nu, nv); u = np.arange(a) / a; v = np.linspace(0, 1, b); V, U = np.meshgrid(v, u, indexing="ij"); P = fn(U, V); N = unit(P - at); o = [P, (P[-1] - N[-1] * th * .5)[None] + 0, (P[-1] - N[-1] * th)[None], P[-1 - (10 if hi else 1)][None] - N[-1 - (10 if hi else 1)] * th]; return outward(skin(np.concatenate(o), cap=(True, False)))
    return pair(one)
pld = cap_((118, -104, 196), (102, 104, 106), (.60, .10, .80), 1.36, 16, 16, 3)
def sadd(u, v):
    q = 2 * u - 1; w = 2 * v - 1; a = q * 1.62 * (1 - .13 * np.abs(w) ** 4); w = w * (1 - .11 * np.abs(q) ** 4); top = 396 - 66 * smooth(-1, 1.1, w); hw = 158 - 6 * w; P = np.stack([hw * np.sin(a), 62 + w * 96, 236 + (top - 236) * np.cos(a)], -1); d = unit((P - [0, 62, 236]) * [1, 0, 1]); sp = P.shape; P, d = P.reshape(-1, 3), d.reshape(-1, 3)
    for _ in range(14): P = P + d * np.clip(17 - BC_.field(P), 0, 20)[:, None]
    return P.reshape(sp)
saddle = shell(sadd, 12, 4, 18, (300, 150))
def tagged(p, fn): p[0].A = {k: v for k, v in fn(p[0].V).items()}; return p
girth = group([strap([(s * 156, 62, 226), (s * 152, 62, 160), (s * 112, 62, 108), (s * 40, 62, 92)], 25, 9, 5, (0, 62, 220)) for s in (1, -1)] + [block((18, 72, 62), 8, (s * 154, 62, 138), rot("y", s * 12)) for s in (1, -1)] + [rivet((s * 164, 62, 138), (1 * s, 0, -.2), 18, 7, seg=5) for s in (1, -1)])
def cuff(x, y, tilt, w):
    p = turned([(w - 14, -25), (w, -27), (w + 6, -20), (w + 4, 20), (w - 2, 27), (w - 14, 26)], [0, 5, 4, 4, 5, 0], (x, y, 92), (0, tilt, 1), seg=12, arc=0); R = frame((0, tilt, 1), (0, 1, 0)); o = [p]
    for a in (-1.72, -.55) if tilt else (-1.5, -.3): d = np.array([math.cos(a), math.sin(a), 0]); o.append(rivet(np.array([x, y, 92]) + d * (w + 4), d, 15, 12, seg=6))
    return group(o)
ds = lambda s: [((0, -62, 420), (0, 0, 1), 17), ((s * 106, -106, 376), (s * .6, -.3, .75), 17), ((s * 180, -166, 286), (s * .9, -.5, .3), 18), ((s * 188, -160, 196), (s, -.4, 0), 15), ((s * 158, -4, 248), (s, 0, .1), 17), ((s * 152, 122, 246), (s, 0, .15), 17)]
bolts = group([rivet(p, d, r, r * .78, seg=7) for s in (1, -1) for i, (p, d, r) in enumerate(ds(s)) if i or s > 0])
tail = limb([(0, 200, 302), (0, 244, 284), (0, 262, 226), (0, 254, 142)], [32, 28, 20, 4], lo=6, seg=7)
def ankle(leg, hf):
    def f(V): k = smooth(48, 70, V[:, 2]); return [(leg, k), (hf, 1 - k)]
    return f
LF, LB, HF, HB, CF, CB = arm(), thigh(), hoof(130, -136, 156, 150), hoof(110, 168, 140, 132), cuff(130, -114, -.16, 68), cuff(110, 180, .06, 64)
parts = [Part("horn", horn, "stone", "head", 1.15, reach=16), Part("head", head(), "hide", "head", 1.15), Part("body", body(), "hide", "body", .85, reach=24), Part("eye_l", eye(1), "eye", "eyes", 1.2), Part("eye_r", eye(-1), "eye", "eyes", 1.2)]
for s in "lr":
    m = (lambda q: q) if s == "l" else mirrored
    parts += [Part("leg_" + s, m(LF), "hide", ankle("leg_" + s, "hoof_" + s), .85), Part("back_" + s, m(LB), "hide", ankle("back_" + s, "heel_" + s), .75), Part("hoof_" + s, m(HF), "stone", "hoof_" + s, 1), Part("heel_" + s, m(HB), "stone", "heel_" + s, .8), Part("cuff_" + s, m(CF), "stone", "leg_" + s, .9), Part("cufb_" + s, m(CB), "stone", "back_" + s, .75), Part("pld_" + s, m(pld), "stone", "body", 1.05, reach=14)]
parts += [Part("collar", collar, "stone", "body", 1, reach=16), Part("saddle", saddle, "stone", "body", .95, sheet=70), Part("girth", girth, "stone", "body", .7), Part("bolts", bolts, "bolt", "body", .9), Part("tail", tail, "hide", "tail", .8)]
# ---- paint: dark forged iron, broad light, thin bright rubbed edges. Nothing speckled
def forged(t, tones=((17, 17, 18), (41, 41, 44), (68, 68, 72), (116, 116, 121)), edge=(168, 168, 173), plate=44, k=1.0, line=1.0, lift=0, tint=None):
    d1, d2, idn = cells(t.p, plate, t.seed, .95, .30); q1, q2, qid = cells(t.p, plate * .45, t.seed + 5, .95, .35); big = noise(t.p, 90, t.seed + 1, 2); f = np.clip(rel(t.fine, 97), -1, 1); b = np.clip(rel(t.broad, 95.5), -1, 1); ao = smooth(.08, .95, t.ao)
    v = .07 + lift + .66 * sun(t.n) ** 1.3 + .20 * (big - .5) + .075 * (idn - .5) + .05 * (qid - .5) + .07 * b; v = v * (.20 + .80 * ao); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    on = smooth(.45, .62, noise(t.p, 46, t.seed + 8, 2)); c = mix(c, np.asarray(edge, float), smooth(.045, .012, d2) * on * .075 * line * ao)      # the fine web of light lines
    c = mix(c, np.array([10., 9, 11]), np.clip(smooth(.25, .95, -f) * .7 + smooth(.40, .10, t.near) * .6, 0, 1)); e = smooth(.34, .72, f) * smooth(.25, .6, t.ao) * (.50 + .50 * np.clip(t.n[:, 2] + .7, 0, 1)); c = mix(c, np.asarray(edge, float), e * .80)
    c = c + (shine(t.n, 14) * smooth(.4, .8, t.ao) * .34 * k)[:, None] * np.array([92, 91, 98.]); return c, None, .3 + .3 * e, 0 * v, 0 * v
def rim(c, d, w, t, edge=(190, 190, 197), a=2.9):
    """A plate's raised border: d = distance to its edge. A thin light line, then a dark one inside it."""
    L = .45 + .75 * sun(t.n); ao = smooth(.1, .7, t.ao); c = mix(c, c * .42, smooth(w + 8, w + 1, d) * smooth(w - 1, w + 1, d) * .85); c = mix(c, np.asarray(edge, float) * np.clip(L, 0, 1.1)[:, None], smooth(a, a * .4, np.abs(d - w + 1)) * .62 * ao); return mix(c, np.asarray(edge, float) * np.clip(L, 0, 1.1)[:, None], smooth(a * 1.2, a * .4, np.abs(d - 2)) * .62 * ao)
def crack(c, p, pts, w, edge=(134, 134, 139), seed=3, wob=9):
    from paint import line_dist
    q = p + (np.stack([noise(p, 26, seed + i, 2) for i in range(3)], 1) - .5) * wob; d, s = line_dist(q, np.array(pts, float)); r = w * (1 - .75 * s) * (.75 + .5 * noise(p, 14, seed + 5, 1)); c = mix(c, np.asarray(edge, float), smooth(r + 4, r + 1.5, d) * .45); return mix(c, np.array([8., 7, 8]), smooth(r + 1, r - .6, d) * .96)
CR = None
def hornp(t):
    c, *r = forged(t, tones=((19, 19, 20), (46, 46, 49), (77, 77, 81), (130, 130, 135)), edge=(184, 184, 189)); fc, al, sd = t.x["face"], t.x["along"], t.x["side"]; c = mix(c * .42, c * 1.22, smooth(.25, .75, fc)); g = np.abs(fc - .5); c = mix(c, np.array([206., 205, 212]) * (.48 + .6 * sun(t.n))[:, None], smooth(.42, .1, g) * smooth(.2, .6, t.ao) * .85)
    w = (noise(t.p, 44, 4, 1) - .5)
    for a0, k, s0 in ((.29, .0075, 1), (.17, .005, -1)):
        d = np.abs(al - a0 - .030 * w - .012 * np.sin(sd * 5 + a0 * 40)); ln = smooth(k * (1.05 - .3 * sd * s0) * .62, k * .25, d); c = mix(c, np.array([164., 163, 174]), smooth(k * 1.5, k * .8, d) * (1 - ln) * .5 * (fc > .4)); c = mix(c, np.array([7., 6, 7]), ln * .95)
    # little nicks along the bright edges
    nk = smooth(.80, .92, np.sin(al * 210 + 3 * w)) * smooth(.45, .2, g) ; c = mix(c, np.array([18., 17, 19]), nk * .7); return (c, *r)
HT = ((15, 13, 14), (44, 39, 40), (76, 69, 71), (124, 115, 117))
def hide(t, tones=HT):
    big = noise(t.p, 80, t.seed + 1, 2); d1, d2, idn = cells(t.p, 34, t.seed + 3, .95, .35); f = np.clip(rel(t.fine, 97), -1, 1); b = np.clip(rel(t.broad, 95.5), -1, 1); ao = smooth(.08, .95, t.ao); v = .06 + .62 * sun(t.n) ** 1.3 + .16 * (big - .5) + .035 * (idn - .5) + .16 * b; v = v * (.14 + .86 * ao); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    c = mix(c, np.array([9., 6, 7]), np.clip(smooth(.25, .95, -f) * .6 + smooth(.42, .10, t.near) * .6, 0, 1)); c = mix(c, np.array([132., 118, 120]), smooth(.6, 1, f) * smooth(.3, .7, t.ao) * .3); return c, None, .14 + 0 * v, 0 * v, 0 * v
def headp(t):
    c, *r = hide(t); sn = smooth(-272, -300, t.p[:, 1]) * smooth(170, 156, t.p[:, 2]); g = forged(t, tones=((24, 21, 23), (56, 51, 54), (90, 83, 87), (136, 128, 132)))[0]; c = mix(c, g, sn * .8)
    for s in (1, -1):
        d = np.linalg.norm((t.p - EY(s)) * [.8, .6, 1.1], axis=1); c = mix(c, np.array([176., 74, 14]), smooth(33, 16, d) * .42); n = np.linalg.norm((t.p - [s * 28, -350, 125]) * [1, .5, 1], axis=1); c = mix(c, np.array([8., 5, 6]), smooth(17, 11, n) * .85)
    return (c, *r)
def bodyp(t): c, *r = hide(t); c = crack(c, t.p, onbody([(150, 118, 272), (150, 150, 240), (146, 168, 226), (140, 190, 196)]), 5, (92, 84, 85)); c = crack(c, t.p, onbody([(-120, 180, 268), (-140, 170, 230), (-146, 160, 206)]), 4.5, (92, 84, 85)); return (c, *r)
def hoofp(y0):
    def f(t): c, *r = forged(t, tones=((17, 17, 18), (50, 50, 53), (88, 88, 92), (150, 150, 155)), edge=(200, 200, 205), plate=30); z = t.p[:, 2]; c = mix(c, c * .55, smooth(10, 0, z) * .7); c = mix(c, np.array([150., 149, 159]), smooth(2.6, 1, np.abs(z - 9 - 4 * noise(t.p, 18, 5, 1))) * smooth(.3, .7, t.ao) * .5); return (c, *r)
    return f
def capp(s):
    A = frame((.60, .10, .80), (0, 1, 0))
    def f(t):
        c, *r = forged(t); p = t.p * [s, 1, 1]; q = unit((p - [118, -104, 196]) / [102, 104, 106]) @ A; a = np.arccos(np.clip(q[:, 2], -1, 1)); d = (1.36 - a) * 100; return (rim(c, d, 17, t), *r)
    return f
def collarp(t):
    c, *r = forged(t); p = curve(CP, 1, n=400); from scipy.spatial import cKDTree
    _, i = cKDTree(p).query(t.p); T = unit(np.gradient(p, axis=0))[i]; U = unit((p[i] - [0, -20, 230]) * [1, .3, 1]); X = unit(np.cross(U, T)); d = 38 - np.abs(((t.p - p[i]) * X).sum(1)); top = smooth(.1, .5, (t.n * U).sum(1)); return (mix(c, rim(c, d, 11, t), top), *r)
def saddlep(t):
    c, *r = forged(t, plate=50); p = t.p; w0 = (p[:, 1] - 62) / 96; tp = 396 - 66 * smooth(-1, 1.1, w0); hw = 158 - 6 * w0; a = np.arctan2(p[:, 0] / hw, (p[:, 2] - 236) / (tp - 236)); q = np.clip(np.abs(a) / 1.62, 0, 1); yl = 96 * (1 - .11 * q ** 4); d = np.minimum((1.62 * (1 - .13 * np.clip(np.abs(w0), 0, 1) ** 4) - np.abs(a)) * 150, yl - np.abs(p[:, 1] - 62)); in_ = smooth(24, 30, d); c = mix(c * 1.12, c * .78, in_); c = rim(c, d, 26, t)
    on = lambda *q: [sadd(np.array([u]), np.array([v]))[0] for u, v in q]
    for m in (0, 1): g = lambda u: 1 - u if m else u; c = crack(c, p, on((g(.74), .22), (g(.79), .42), (g(.77), .52), (g(.80), .78)), 6, seed=5 + m); c = crack(c, p, on((g(.79), .42), (g(.85), .36)), 4.5, seed=5 + m)
    c = crack(c, p, on((.40, .20), (.46, .45), (.44, .60), (.52, .85)), 5, seed=2); return (c, *r)
def onbody(pts):
    q = np.array(pts, float); d = unit(q - [0, 60, 220])
    for _ in range(30): q = q - d * BC_.field(q)[:, None] * .8
    return q
BT = lambda t: forged(t, tones=((26, 25, 28), (60, 59, 65), (98, 97, 105), (164, 163, 174)), edge=(200, 199, 210), plate=80, k=1.8, line=0)
PAINT = {"horn": hornp, "head": headp, "body": bodyp, "tail": hide, "collar": collarp, "saddle": saddlep, "girth": forged, "bolts": BT, "pld_l": capp(1), "pld_r": capp(-1), **{k + "_" + s: v for s in "lr" for k, v in (("leg", hide), ("back", hide), ("hoof", hoofp(0)), ("heel", hoofp(0)), ("cuff", forged), ("cufb", forged))}, "eye_l": glow_eye(EY(1), 21), "eye_r": glow_eye(EY(-1), 21)}
BONES = [("root", -1, (0, 0, 0)), ("body", 0, (0, 20, 210)), ("head", 1, (0, -112, 296)), ("leg_l", 0, (126, -108, 205)), ("leg_r", 0, (-126, -108, 205)), ("back_l", 0, (108, 158, 190)), ("back_r", 0, (-108, 158, 190)), ("tail", 1, (0, 206, 298)), ("eyes", 2, (0, -262, 191)), ("hoof_l", 3, (130, -114, 58)), ("hoof_r", 4, (-130, -114, 58)), ("heel_l", 5, (110, 180, 58)), ("heel_r", 6, (-110, 180, 58))]
