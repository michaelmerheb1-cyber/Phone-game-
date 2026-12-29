"""The paints. Each takes the texels of one part and gives color 0..255, a height for the bumps, gloss and glow."""
import math
import numpy as np
from paint import noise, cells, smooth, mix, ramp, bump, line_dist


class Tx:
    """One part's texels."""
    def __init__(s, G, q, seed):
        s.p, s.n, s.fine, s.broad, s.ao, s.near, s.seed = G["pos"][q], G["nor"][q], G["fine"][q], G["broad"][q], G["ao"][q], G["near"][q], seed
        s.x = {k[2:]: v[q] for k, v in G.items() if k.startswith("a_")}
    def edge(s, a=.05, b=.30, wob=.5):
        return smooth(a, b, s.fine * (1 + wob * (noise(s.p, 9, s.seed + 7, 2) - .5) * 2))
    def worn(s, a=.25, b=1.2): return smooth(a, b, s.broad + .5 * (noise(s.p, 16, s.seed + 9) - .5))
    def groove(s, a=.04, b=.35): return smooth(a, b, -s.fine)
    def hollow(s, a=.3, b=1.6): return smooth(a, b, -s.broad)
    def sky(s, k=.12): return 1 + k * s.n[:, 2]


def shade(t, c, dark, floor=.22, power=1.5):
    """Soft shadow painted into the corners, warm instead of black."""
    a = (floor + (1 - floor) * np.clip(t.ao * 1.10, 0, 1) ** power) * (.86 + .14 * np.clip(t.n[:, 2] + .5, 0, 1)); c = mix(np.asarray(dark, float)[None] * c / 255 * 1.6, c, a); return mix(np.asarray(dark, float) * .45, c, smooth(.18, .74, t.near))


def metal(t, tones, edge, dark, plate=17, gloss=.62, vein=.5, hammer=1.0, edge_w=(.12, .36), nicks=.5, scratch=.6, edge_k=.66):
    """Old hammered metal: plates of slightly different tone, light worn lines, bright rubbed edges, dark seams."""
    d1, d2, idn = cells(t.p, plate, t.seed, .85, .13); big = noise(t.p, 60, t.seed + 1, 3); small = noise(t.p, 7, t.seed + 2, 3)
    v = .40 + .08 * (idn - .5) + .52 * (big - .5) + .10 * (small - .5) + .20 * t.n[:, 2] + .10 * np.clip(t.broad, -1, 1)
    c = ramp(v, *zip((0, .35, .62, 1), tones)).astype(float)
    ln = smooth(.050, .0, d2) * smooth(.56, .76, noise(t.p, 28, t.seed + 3)) * vein; c = mix(c, np.asarray(tones[3], float) * 1.0, ln * .42)
    dk = smooth(.045, 0, d2) * smooth(.55, .72, noise(t.p, 26, t.seed + 13)) * .14; c = mix(c, np.asarray(dark, float), dk * .6)
    # long thin scratches
    q = t.p @ np.array([[.96, .1, .2], [-.1, .99, .05], [-.2, .1, .97]]); s1 = noise(q * [1, 1, .12], 3.2, t.seed + 21, 1); sc = smooth(.86, .97, s1) * smooth(.55, .8, noise(t.p, 30, t.seed + 22)) * scratch; c = mix(c, np.asarray(edge, float), sc * .6)
    c = shade(t, c, dark)
    g = t.groove(); c = mix(c, np.asarray(dark, float) * .55, g * .85); c = mix(c, c * .72, t.hollow() * .5)
    e = smooth(*edge_w, t.broad + .16 * (noise(t.p, 8, t.seed + 7, 2) - .5)) * (.62 + .38 * np.clip(t.n[:, 2] * 1.5 + .6, 0, 1)); w = 0; c = mix(c, np.asarray(edge, float) * (.82 + .3 * small[:, None]), np.clip(e * edge_k, 0, 1) * smooth(.05, .35, t.ao))
    chip = smooth(.72, .80, noise(t.p, 12, t.seed + 31, 2)) * smooth(.10, .25, t.broad) * nicks; c = mix(c, np.asarray(dark, float) * 1.2, chip * .8); e = e * (1 - chip)
    def h(p):
        a, b, i = cells(p, plate, t.seed, .85, .13); return hammer * (.38 * smooth(0, .22, b) + .7 * (noise(p, 14, t.seed + 2, 2) - .5))
    gl = gloss * (.72 + .45 * (idn - .5) + .5 * e + .2 * big) * (1 - .7 * g) * (1 - .5 * dk); return c, h, gl, np.zeros(len(c)), np.full(len(c), .85)


def cloth(t, tones, edge, dark, weave=2.6, fuzz=.6):
    """Heavy wool: faded on the folds, deep between them."""
    big = noise(t.p, 55, t.seed, 3); mid = noise(t.p, 15, t.seed + 1, 3); v = .46 + .5 * (big - .5) + .28 * (mid - .5) + .10 * t.n[:, 2] + .16 * np.clip(t.broad, -1.5, 1.5)
    c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float)
    # brush strokes
    st = noise(t.p * [1, 1, .45], 9, t.seed + 5, 2); c = c * (1 + .10 * (st[:, None] - .5))
    c = shade(t, c, dark, .34); c = mix(c, np.asarray(dark, float) * .5, t.groove() * .7)
    e = t.edge(.05, .30); c = mix(c, np.asarray(edge, float), e * .35 * smooth(.2, .6, t.ao)); fr = smooth(.74, .9, noise(t.p, 11, t.seed + 6, 2)) * smooth(.4, .7, big); c = mix(c, np.asarray(edge, float), fr * .16)
    def h(p):
        a = p[:, 0] * .8 + p[:, 1] * .6; return 0 * a + 1.6 * (noise(p, 13, t.seed + 1, 3) - .5)
    return c, h, .10 + .12 * mid, np.zeros(len(c)), np.zeros(len(c))


def leather(t, tones, edge, dark, grain=6, gloss=.34):
    d1, d2, idn = cells(t.p, grain, t.seed); big = noise(t.p, 40, t.seed + 1, 3); v = .48 + .55 * (big - .5) + .18 * (idn - .5) + .10 * t.n[:, 2] + .12 * np.clip(t.broad, -1.5, 1.5)
    c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = mix(c, np.asarray(dark, float), smooth(.08, 0, d2) * .14)
    c = shade(t, c, dark, .32); c = mix(c, np.asarray(dark, float) * .6, t.groove() * .8); e = t.edge(.05, .28); w = t.worn(.5, 1.8); c = mix(c, np.asarray(edge, float), np.clip(e * .7 + w * .22, 0, 1) * smooth(.15, .5, t.ao))
    def h(p):
        a, b, i = cells(p, grain, t.seed); return .16 * smooth(0, .2, b) + .7 * (noise(p, 18, t.seed + 2, 2) - .5)
    return c, h, gloss * (.7 + .5 * big) + .15 * e, np.zeros(len(c)), np.zeros(len(c))


def ropes(t, tones, edge, dark):
    big = noise(t.p, 30, t.seed, 2); fib = noise(t.p * [1, 1, 1], 2.4, t.seed + 1, 2); v = .48 + .3 * (big - .5) + .32 * np.clip(t.broad, -1, 1.2) + .30 * (fib - .5) + .08 * t.n[:, 2]
    c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = shade(t, c, dark, .34); c = mix(c, np.asarray(dark, float) * .8, smooth(.0, .55, -t.broad) * .9); c = mix(c, np.asarray(edge, float), smooth(.35, .85, t.broad) * .40)
    return c, lambda p: .8 * noise(p, 2.4, t.seed + 1, 2), .16 + 0 * v, np.zeros(len(c)), np.zeros(len(c))


def woods(t, tones, edge, dark, axis=2, ring=5.0):
    k = np.ones(3); k[axis] = .10; w = noise(t.p * k, ring, t.seed, 3); l = noise(t.p * k, ring * .4, t.seed + 1, 2); big = noise(t.p, 50, t.seed + 2, 2); v = .48 + .55 * (w - .5) + .3 * (big - .5) + .08 * t.n[:, 2]
    c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = mix(c, np.asarray(dark, float), smooth(.68, .85, l) * .55); c = shade(t, c, dark, .30); c = mix(c, np.asarray(dark, float) * .5, t.groove() * .85); c = mix(c, np.asarray(edge, float), t.edge(.05, .28) * .75 * smooth(.15, .5, t.ao))
    return c, lambda p: 1.3 * noise(p * k, ring, t.seed, 3) - 1.0 * smooth(.68, .85, noise(p * k, ring * .4, t.seed + 1, 2)), .26 + .1 * w, np.zeros(len(c)), np.zeros(len(c))


def glass(t, center, axis, r, inner=(255, 226, 92), mid=(255, 178, 22), rim=(236, 98, 6)):
    """A lit pane: bright middle, deep rim, a soft glint."""
    v = t.p - np.asarray(center); a = np.asarray(axis, float); d = np.linalg.norm(v - np.outer(v @ a, a), axis=1) / r + .10 * (noise(t.p, r * .7, t.seed) - .5)
    c = ramp(d, (0, inner), (.38, mix(np.array([inner], float), mid, .5)[0]), (.72, mid), (1.0, rim)).astype(float); return c, None, np.full(len(d), .9), smooth(1.12, .9, d) * .96, np.zeros(len(d))


def plain(t, tones, dark):
    v = .5 + .5 * (noise(t.p, 30, t.seed) - .5); c = shade(t, ramp(v, *zip((0, .35, .65, 1), tones)).astype(float), dark, .25); return c, None, np.full(len(c), .12), np.zeros(len(c)), np.zeros(len(c))


# ---- colors read off the sheets
BRONZE = dict(tones=[(58, 29, 16), (94, 52, 30), (130, 73, 42), (180, 104, 58)], edge=(242, 150, 74), dark=(40, 16, 9))
TRIM = dict(tones=[(94, 45, 20), (146, 76, 34), (184, 100, 46), (230, 138, 64)], edge=(252, 154, 68), dark=(52, 21, 9))
BELL = dict(tones=[(128, 62, 25), (184, 98, 42), (222, 128, 58), (252, 170, 88)], edge=(255, 196, 108), dark=(54, 22, 10))
COAT = dict(tones=[(29, 26, 42), (45, 41, 65), (62, 57, 90), (90, 85, 126)], edge=(124, 108, 134), dark=(18, 13, 24))
GLOVE = dict(tones=[(48, 25, 18), (74, 41, 31), (98, 57, 43), (128, 78, 58)], edge=(168, 106, 78), dark=(30, 14, 11))
BOOT = dict(tones=[(58, 28, 14), (94, 50, 26), (128, 71, 37), (172, 98, 52)], edge=(226, 140, 72), dark=(38, 16, 8))
ROPE = dict(tones=[(98, 44, 14), (158, 78, 27), (202, 110, 42), (242, 156, 74)], edge=(244, 158, 80), dark=(62, 25, 9))
WOOD = dict(tones=[(74, 38, 18), (122, 68, 32), (164, 98, 48), (206, 134, 72)], edge=(244, 176, 104), dark=(48, 22, 10))
MATS = {
    "bronze": lambda t: metal(t, **BRONZE), "trim": lambda t: metal(t, **TRIM, plate=13, gloss=.72, edge_k=.86), "bell": lambda t: metal(t, **BELL, plate=19, gloss=.70, vein=.7),
    "trim2": lambda t: metal(t, **BOOT, plate=13, gloss=.4), "coat": lambda t: cloth(t, **COAT), "lining": lambda t: cloth(t, **{**COAT, "tones": [tuple(int(v * .6) for v in c) for c in COAT["tones"]]}),
    "glove": lambda t: leather(t, **GLOVE, grain=16, gloss=.26), "stitch": lambda t: plain(t, [(150, 74, 28), (186, 98, 40), (216, 126, 56), (240, 156, 78)], (60, 24, 10)), "boot": lambda t: metal(t, **BOOT, plate=22, gloss=.40, hammer=.35, vein=.2), "patch": lambda t: leather(t, [(92, 52, 46), (124, 74, 64), (150, 94, 80), (180, 118, 98)], (214, 152, 124), (50, 24, 22)),
    "rope": lambda t: ropes(t, **ROPE), "wood": lambda t: woods(t, **WOOD, axis=0), "dark": lambda t: plain(t, [(30, 17, 12), (44, 26, 18), (60, 36, 24), (80, 50, 34)], (24, 12, 10)),
}
