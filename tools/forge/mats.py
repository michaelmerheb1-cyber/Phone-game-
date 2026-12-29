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


def metal(t, tones, edge, dark, plate=19, gloss=.62, vein=.8, hammer=1.0, edge_w=(.30, .75), nicks=.5, scratch=.35, edge_k=.85, patch=.80, trim=0.0):
    """Hammered bronze as on the sheets: small dished facets, some lit, fine light ridges between them, bright rubbed edges, dark seams."""
    rb = t.broad / max(np.percentile(t.broad, 86 if trim else 96), .30 if trim else .42); d1, d2, idn = cells(t.p, plate, t.seed, .92, .16); big = noise(t.p, 70, t.seed + 1, 2); on = smooth(.34, .62, noise(t.p, 44, t.seed + 3, 2)); rim = np.clip(t.broad, -1, 1)
    v = .46 + patch * (.20 * (idn - .5) + .13 * smooth(.60, .72, idn)) * (.35 + .65 * on) + .16 * (big - .5) + .16 * t.n[:, 2] + .12 * rim
    c = ramp(v, *zip((0, .35, .62, 1), tones)).astype(float)
    ln = smooth(.058, .016, d2) * smooth(.50, .66, noise(t.p, 26, t.seed + 5, 2)) * vein; c = mix(c, mix(np.array([tones[3]], float), edge, .55)[0], ln * .46)
    q = t.p @ np.array([[.96, .1, .2], [-.1, .99, .05], [-.2, .1, .97]]); s1 = noise(q * [1, 1, .12], 3.2, t.seed + 21, 1); sc = smooth(.90, .97, s1) * smooth(.62, .8, noise(t.p, 30, t.seed + 22)) * scratch; c = mix(c, np.asarray(edge, float), sc * .5)
    c = shade(t, c, dark, .15); c = c * (1 - .24 * smooth(.55, .1, rb) * trim)[:, None]
    g = t.groove(.05, .30); c = mix(c, np.asarray(dark, float) * .5, g * .92); c = mix(c, c * .66, t.hollow(.25, 1.3) * .6)
    wob = .10 * (noise(t.p, 9, t.seed + 7, 2) - .5); e = np.maximum(smooth(.10, .24, t.fine + wob * .5), .85 * smooth(.50, .92, rb + wob * 1.6)) * (.55 + .45 * np.clip(t.n[:, 2] * 1.5 + .7, 0, 1))
    c = mix(c, np.asarray(edge, float), np.clip(e * edge_k, 0, 1) * smooth(.05, .30, t.ao))
    chip = smooth(.80, .86, noise(t.p, 9, t.seed + 31, 2)) * smooth(.06, .16, t.fine) * nicks; c = mix(c, np.asarray(dark, float) * 1.3, chip * .8); e = e * (1 - chip)
    def h(p):
        a, b, i = cells(p, plate, t.seed, .92, .16); return hammer * (4.2 * a * a - .5 * smooth(.05, .0, b)) + .5 * noise(p, 16, t.seed + 2, 1)
    gl = gloss * (.80 + .36 * (idn - .5) + .45 * e) * (1 - .8 * g); return c, h, gl, np.zeros(len(c)), np.full(len(c), .85)


def cloth(t, tones, edge, dark, weave=2.6, fuzz=.6):
    """Heavy wool: calm and dark, light only where a fold lifts, deep between the folds."""
    big = noise(t.p, 80, t.seed, 2); b = np.clip(t.broad, -1.3, 1.3); v = .44 + .14 * (big - .5) + .17 * t.n[:, 2] + .26 * b
    c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); st = noise(t.p * [1, 1, .30], 7, t.seed + 5, 2); c = c * (1 + .07 * (st[:, None] - .5))
    c = shade(t, c, dark, .30); c = mix(c, np.asarray(dark, float) * .55, np.clip(t.groove(.05, .30) * .8 + smooth(.15, 1.0, -b) * .45, 0, 1))
    e = t.edge(.06, .26); c = mix(c, np.asarray(edge, float), e * .55 * smooth(.2, .6, t.ao)); d1, d2, idn = cells(t.p, 26, t.seed + 6, .95, .3); c = mix(c, np.asarray(edge, float), smooth(.030, .008, d2) * smooth(.62, .74, noise(t.p, 34, t.seed + 9, 2)) * .09)
    return c, lambda p: .5 * noise(p, 15, t.seed + 1, 2), .10 + .10 * e, np.zeros(len(c)), np.zeros(len(c))


def leather(t, tones, edge, dark, grain=6, gloss=.34):
    d1, d2, idn = cells(t.p, grain, t.seed, .92, .2); big = noise(t.p, 50, t.seed + 1, 2); v = .46 + .14 * (big - .5) + .16 * (idn - .5) + .16 * t.n[:, 2] + .16 * np.clip(t.broad, -1.5, 1.5)
    c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = mix(c, np.asarray(edge, float), smooth(.06, .015, d2) * smooth(.45, .62, noise(t.p, 22, t.seed + 5, 2)) * .34)
    c = shade(t, c, dark, .32); c = mix(c, np.asarray(dark, float) * .6, t.groove() * .85); e = t.edge(.05, .28); w = t.worn(.4, 1.5); c = mix(c, np.asarray(edge, float), np.clip(e * .6 + w * .30, 0, 1) * smooth(.15, .5, t.ao))
    def h(p):
        a, b, i = cells(p, grain, t.seed, .92, .2); return 1.6 * a * a
    return c, h, gloss * (.7 + .5 * idn) + .15 * e, np.zeros(len(c)), np.zeros(len(c))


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
BRONZE = dict(tones=[(54, 27, 15), (94, 51, 28), (136, 75, 41), (190, 111, 59)], edge=(248, 158, 82), dark=(38, 15, 8))
TRIM = dict(tones=[(106, 52, 21), (164, 87, 37), (208, 118, 52), (242, 150, 70)], edge=(255, 196, 108), dark=(48, 19, 8))
BELL = dict(tones=[(62, 31, 16), (106, 57, 30), (148, 82, 43), (196, 115, 59)], edge=(250, 162, 82), dark=(42, 17, 8))
COAT = dict(tones=[(25, 21, 31), (41, 36, 50), (57, 51, 70), (86, 79, 104)], edge=(120, 106, 126), dark=(17, 12, 20))
GLOVE = dict(tones=[(50, 26, 19), (80, 44, 33), (108, 62, 46), (140, 86, 64)], edge=(184, 116, 84), dark=(30, 14, 11))
BOOT = dict(tones=[(58, 29, 15), (100, 54, 29), (142, 79, 42), (194, 114, 60)], edge=(246, 154, 78), dark=(34, 14, 7))
ROPE = dict(tones=[(98, 44, 14), (158, 78, 27), (202, 110, 42), (242, 156, 74)], edge=(244, 158, 80), dark=(62, 25, 9))
WOOD = dict(tones=[(74, 38, 18), (122, 68, 32), (164, 98, 48), (206, 134, 72)], edge=(244, 176, 104), dark=(48, 22, 10))
MATS = {
    "bronze": lambda t: metal(t, **BRONZE), "trim": lambda t: metal(t, **TRIM, plate=15, gloss=.80, hammer=.6, patch=.6, vein=.45, trim=1.0), "bell": lambda t: metal(t, **BELL, plate=21, gloss=.60),
    "trim2": lambda t: metal(t, **BOOT, plate=16, gloss=.45, hammer=.6, trim=1.0), "coat": lambda t: cloth(t, **COAT), "lining": lambda t: cloth(t, **{**COAT, "tones": [tuple(int(v * .6) for v in c) for c in COAT["tones"]]}),
    "glove": lambda t: leather(t, **GLOVE, grain=17, gloss=.26), "stitch": lambda t: plain(t, [(150, 74, 28), (186, 98, 40), (216, 126, 56), (240, 156, 78)], (60, 24, 10)), "boot": lambda t: metal(t, **BOOT, plate=20, gloss=.46, hammer=.7, patch=.6, vein=.6), "patch": lambda t: leather(t, [(62, 34, 27), (92, 52, 41), (116, 68, 52), (146, 90, 68)], (190, 124, 92), (36, 17, 14), grain=20),
    "rope": lambda t: ropes(t, **ROPE), "wood": lambda t: woods(t, **WOOD, axis=0), "dark": lambda t: plain(t, [(30, 17, 12), (44, 26, 18), (60, 36, 24), (80, 50, 34)], (24, 12, 10)),
}
