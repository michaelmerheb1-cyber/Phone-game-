"""Shared by the monsters: paints with the light baked in, glowing cracks, projecting sheet lines onto a body."""
import math
import numpy as np
from paint import noise, cells, smooth, mix, ramp, bump, line_dist
from shapes import unit

KEY = unit(np.array([-.38, -.62, .70]))
def sun(n): return np.clip(.42 + .58 * (n @ np.array([-.42, 0, .74]) + .34 * np.abs(n[:, 1])) / .84, 0, 1)      # from above and a little from its right, front and back alike
def facets(t, size, k=.22, jit=.95):
    """Chipped stone: every chip faces its own way."""
    d1, d2, idn = cells(t.p, size, t.seed, jit, .10); r = np.stack([np.sin(idn * 917.3), np.sin(idn * 533.7 + 1.7), np.sin(idn * 1371.1 + 4.1)], 1); return unit(t.n + r * k), d2, idn
def daylight(t, n, top=.30, side=.75, floor=.34):
    """The studio light of the sheets, painted in: soft from the front and above, dark in the corners."""
    L = floor + side * sun(n) ** 1.4 + top * np.clip(n[:, 2], 0, 1); return L * (.30 + .70 * np.clip(t.ao * 1.12, 0, 1) ** 1.35) * (.45 + .55 * smooth(.15, .72, t.near))
def warm_rim(t, n, c, color, k=.6, a=.35, b=.95, size=26):
    """Firelight on what faces up."""
    e = smooth(a, b, n[:, 2]) * smooth(.45, .85, t.ao) * (.35 + .65 * smooth(.35, .7, noise(t.p, size, t.seed + 61, 2))); return mix(c, np.asarray(color, float), e * k)
def cracks(t, c, lines, w=5.0, seed=5, hot=(255, 176, 40), mid=(255, 112, 14), lip=(26, 12, 10), spill=(150, 52, 14), spill_w=17):
    """lines = [(points, width at start, width at end)]. Returns color and glow."""
    p = t.p + (np.stack([noise(t.p, 24, seed + i, 2) for i in range(3)], 1) - .5) * 6; glow = np.zeros(len(p)); near = np.full(len(p), 1e9)
    for pts, a, b in lines:
        d, s = line_dist(p, pts); r = (a + (b - a) * s) * w * (.80 + .4 * noise(t.p, 20, seed + 9, 1)); glow = np.maximum(glow, smooth(1.12, .72, d / np.maximum(r, .3)) * (r > .35)); near = np.minimum(near, np.maximum(d - r, 0) + 6 * (r < .8))
        k = smooth(.95, .1, d / np.maximum(r, .3)); c = mix(c, np.asarray(mid, float), glow); c = mix(c, np.asarray(hot, float), k * .85)
    out = (1 - glow); c = mix(c, np.asarray(spill, float), smooth(spill_w, 0, near) * .55 * out); c = mix(c, np.asarray(lip, float), smooth(3.2, .6, near) * .8 * out); return c, glow
def bend_weights(axis, at, w, lo, hi):
    """Two bones shared across a joint: before `at` along axis it is lo, after it hi."""
    ax = unit(np.asarray(axis, float))
    def f(V): k = smooth(-w, w, (V - np.asarray(at, float)) @ ax); return [(lo, 1 - k), (hi, k)]
    return f


def coal(t, tones=((34, 25, 27), (47, 35, 37), (62, 46, 47), (84, 60, 56)), chip=24, rim=(226, 98, 32), rim_k=.55, k=.30, edge=(150, 84, 54)):
    n, d2, idn = facets(t, chip, k * .8); n2, d3, id3 = facets(t, chip * .55, k * .45); n = unit(n + (n2 - t.n)); big = noise(t.p, 80, t.seed + 1, 2)
    v = .46 + .12 * (idn - .5) + .10 * (id3 - .5) + .22 * (big - .5); c = ramp(v, *zip((0, .35, .65, 1), tones)).astype(float); c = c * (daylight(t, n) * 1.42)[:, None]
    hi = smooth(.075, .02, np.abs(d2 - .035)) * smooth(.40, .75, noise(t.p, 34, t.seed + 5, 2)); up = np.clip(n[:, 2] * .8 + .35, 0, 1); c = mix(c, np.asarray(edge, float), hi * up * .42); c = mix(c, c * .6, smooth(.04, .0, d2) * (1 - hi) * .5)
    c = mix(c, c * .4, t.groove() * .8); e = smooth(.30, .92, t.n[:, 2] + .10 * (idn - .5)) * smooth(.40, .85, t.ao); return mix(c, np.asarray(rim, float) * (.55 + .5 * v)[:, None], e * rim_k), n


# ---- shapes many of them share
import shapes as sh
from sdf import Clay, clay, lighten
def lobes(a, spec, span=math.tau):
    """Wax hanging down: spec = [(angle, half width, length)]. Rounded drips along an edge."""
    o = np.zeros(np.shape(a))
    for c, w, l in spec: d = np.abs((np.asarray(a) - c + math.pi) % math.tau - math.pi) / w; o = np.maximum(o, l * np.sqrt(np.clip(1 - np.clip(d, 0, 1) ** 2.2, 0, 1)))
    return o
def drape(rows, hem, nu=22, nv=6, thick=8, a0=None, a1=None, folds=None, lip=0.0, hi_n=(420, 220)):
    """A hanging cloth or wax sheet round the body: rows = [(z, x0, x1, y0, y1)], hem(angle) -> how much lower than the last row.
    Angle 0 is the left side, -90 degrees the front. a0..a1 leaves it open."""
    from scipy.interpolate import PchipInterpolator
    q = np.array(sorted(rows), float); zs = q[:, 0]; f = [PchipInterpolator(zs, q[:, i], extrapolate=True) for i in range(1, 5)]; closed = a0 is None; fa = (lambda v: -math.pi * 1.5) if closed else (a0 if callable(a0) else lambda v: a0); fb = (lambda v: math.pi * .5) if closed else (a1 if callable(a1) else lambda v: a1)
    def fn(u, v):
        a = fa(v) + (fb(v) - fa(v)) * u; ztop, zb = zs[-1], zs[0]; z = ztop + (zb - hem(a) - ztop) * v; zc = np.maximum(z, zb - 200); x0, x1, y0, y1 = (g(np.maximum(zc, zb)) for g in f); c, s = np.cos(a), np.sin(a); k = 1 + (folds(a, z) if folds else 0) + lip * smooth(.86, 1, v)
        return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * c * k, (y0 + y1) / 2 + (y1 - y0) / 2 * s * k, z], -1)
    if closed:
        def one(hi):
            a, b = hi_n if hi else (nu, nv); u = np.arange(a) / a; v = np.linspace(0, 1, b); U, V = np.meshgrid(v, u, indexing="ij"); P = fn(V, U); N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
            c = P.mean((0, 1)); N = N * np.sign(((P - c) * N).sum()); O, I = P, P - N * thick; rim = (O[-1] + I[-1]) / 2 - [0, 0, thick * .35]; return sh.outward(sh.skin(np.concatenate([O, rim[None], I[::-1]]), wv=True))
        return sh.pair(one)
    return sh.shell(fn, nu, nv, thick, hi_n)
def wax_cape(neck, hem_r, drips_, base=16, k=15, tris=520, z0=640, zh=590, cy=6, extra=None, step=2.6):
    """Molten wax over the shoulders. neck = (rx, ry), hem_r = (rx, ry), drips_ = [(angle, reach below the hem, thickness)]."""
    c = Clay(k).ball((0, cy, (z0 + zh) / 2 + 4), (hem_r[0] * .86, hem_r[1] * .86, (z0 - zh) * .75))
    for a, l, w in drips_:
        u = np.array([math.cos(a), math.sin(a)]); p0 = [neck[0] * u[0], cy + neck[1] * u[1], z0]; p1 = [hem_r[0] * .93 * u[0], cy + hem_r[1] * .93 * u[1], zh + 6]; p2 = [hem_r[0] * u[0], cy + hem_r[1] * u[1], zh - l * .5]; p3 = [hem_r[0] * .985 * u[0], cy + hem_r[1] * .985 * u[1], zh - l]; c.line([p0, p1, p2, p3], [base * 1.15, base * 1.25, w * .82, w], k=k)
    if extra: extra(c)
    return clay(c, tris, step, 1)
def links(at, n, r, wire, step, d=(0, 0, -1)):
    """A short chain, each link turned a quarter."""
    ps = []
    for i in range(n):
        a = np.linspace(0, math.tau, 24, endpoint=False); s = np.sin(a) * r * 1.35; c = np.cos(a) * r; z = np.zeros(24); p = np.stack([c, z, s], 1) if i % 2 == 0 else np.stack([z, c, s], 1); up = (0, 1, 0) if i % 2 == 0 else (1, 0, 0)
        ps.append(sh.sweep(p + np.asarray(at, float) + np.asarray(d, float) * step * i, [(-wire, -wire), (wire, -wire), (wire, wire), (-wire, wire)], wire * .9, up, closed=True, lo=8, arc=0))
    return sh.group(ps)


# ---- paints with the light in them
def shine(n, k): return np.clip(n[:, 2] * .72 + np.abs(n[:, 1]) * .62 - n[:, 0] * .30, 0, 1) ** k
def lit(fn, k=1.0, spec=None, soft=0.0):
    """Turns one of the hero's paints into a crowd paint: bumps and shine become light and shade."""
    def f(t):
        if soft: t.ao = soft + (1 - soft) * t.ao; t.near = soft + (1 - soft) * t.near
        c, h, gl, e, m = fn(t); n = bump(t.n, t.p, h, .9, .8)[0] if h is not None else t.n; L = .50 + .84 * sun(n) ** 1.4 + .10 * n[:, 2]; c = c * (L * k)[:, None]
        s = gl * shine(n, 14) * smooth(.3, .7, t.ao); c = c + (s * (spec if spec is not None else .45))[:, None] * np.array([255, 214, 160.]); return c, None, gl, e, m
    return f
WAX = [(128, 58, 14), (196, 112, 36), (238, 166, 70), (255, 212, 124)]
def rel(x, p=90): return x / max(np.percentile(np.abs(x), p), .40 if p in (90, 92) or p == 95.5 else .13)      # never blows a smooth skin's tiny ripples up into spots
def wax(t, tones=WAX, glow=(232, 112, 20), hollow=(104, 44, 12), gloss=.8, soft=.18, blotch=.14, curve=.17):
    """Candle wax: light sits in it, hollows go deep orange, a wet shine on what bulges."""
    ao = soft + (1 - soft) * t.ao; nr = soft + (1 - soft) * t.near; big = noise(t.p, 60, t.seed + 1, 2); n = bump(t.n, t.p, lambda p: 1.2 * noise(p, 18, t.seed + 2, 1), .9, .7)[0]; b = np.clip(rel(t.broad), -1, 1); f = np.clip(rel(t.fine, 91), -1, 1)
    v = .06 + .70 * sun(n) ** 1.15 + blotch * (big - .5) + curve * b + .07 * f; v = v * (.22 + .78 * smooth(.10, .96, ao) ** 1.15); c = ramp(v, *zip((0, .30, .56, .88), tones)).astype(float)
    c = mix(c, np.asarray(glow, float), smooth(.80, .30, nr) * .38); c = mix(c, np.asarray(hollow, float), np.clip(smooth(.15, 1.0, -b) * smooth(.75, .35, ao) * .65 + smooth(.40, .10, ao) * .6, 0, 1)); s = shine(n, 20) * smooth(.45, .8, ao) * (.45 + .55 * smooth(-.1, .8, b)); c = c + (s * gloss)[:, None] * np.array([80, 80, 74.]); return c, None, .34 * smooth(.3, .8, ao), 0 * v, 0 * v
def heavy(t, tones, edge=(150, 100, 90), dark=(18, 10, 14), warm=(196, 92, 40), fuzz=.10, k=1.0):
    """Heavy cloth for the crowd: calm between the folds, light on every ridge."""
    big = noise(t.p, 90, t.seed, 2); st = noise(t.p * [1, 1, .22], 9, t.seed + 5, 2); b = np.clip(rel(t.broad, 95.5), -1, 1); f = np.clip(rel(t.fine, 97), 0, 1); v = .10 + .66 * sun(t.n) ** 1.2 + .16 * (big - .5) + fuzz * (st - .5) + .10 * b; v = v * (.25 + .75 * smooth(.10, .96, t.ao) ** 1.15)
    c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float); c = mix(c, np.asarray(dark, float), smooth(.42, .12, t.near) * .7); c = mix(c, np.asarray(edge, float), f * smooth(.4, .8, t.ao) * .42); return c * k, None, .10 + .10 * f * smooth(.4, .8, t.ao), 0 * v, 0 * v
def iron(t, tones, edge, dark, plate=30, gloss=.6, rust=.3, dent=1.0):
    """Worn metal for the crowd: broad soft light, bright rubbed rims, a few dents."""
    d1, d2, idn = cells(t.p, plate, t.seed, .9, .15); n = unit(t.n + .10 * np.stack([np.sin(idn * 917.3), np.sin(idn * 533.7), np.sin(idn * 1371.1)], 1)); big = noise(t.p, 50, t.seed + 1, 3); b = np.clip(rel(t.broad, 92), -1, 1); f = np.clip(rel(t.fine, 95), -1, 1)
    v = .04 + .70 * sun(n) ** 1.3 + rust * (big - .5) + .10 * (idn - .5); v = v * (.24 + .76 * smooth(.10, .95, t.ao)); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    c = mix(c, np.asarray(dark, float), np.clip(smooth(.2, .9, -f) * .6 + smooth(.45, .12, t.near) * .6, 0, 1)); e = smooth(.24, .74, np.maximum(f, b * .8) + .22 * (noise(t.p, 14, t.seed + 7, 2) - .5)) * smooth(.3, .7, t.ao) * (.45 + .55 * np.clip(n[:, 2] + .6, 0, 1)); c = mix(c, np.asarray(edge, float), e * .72)
    s = shine(n, 18) * smooth(.4, .8, t.ao) * gloss; c = c + s[:, None] * np.array([110, 92, 70.]); gl = np.clip((.50 + .35 * e + .25 * (big - .5)) * min(1, .35 + gloss * .6) * smooth(.15, .55, t.ao) * (1 - .5 * smooth(.2, .9, -f)), 0, 1); sd = t.seed
    return c, (lambda p: dent * (7 * noise(p, 34, sd + 21, 1) + 2.6 * noise(p, 14, sd + 22, 1))), gl, 0 * v, 1 + 0 * v
def stone(t, tones, edge, dark=(14, 12, 13), plate=70, crack=1.0, chip=26):
    """Carved stone: calm faces, pale worn edges, a few fine dark cracks."""
    n, d2, idn = facets(t, chip, .13); c1, e1, i1 = cells(t.p, plate, t.seed + 3, .95, .25); big = noise(t.p, 60, t.seed + 1, 3); f = np.clip(rel(t.fine, 95), -1, 1); b = np.clip(rel(t.broad, 92), -1, 1)
    v = .08 + .66 * sun(n) ** 1.25 + .24 * (big - .5) + .08 * (idn - .5); v = v * (.24 + .76 * smooth(.10, .95, t.ao)); c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float)
    on = smooth(.62, .74, noise(t.p, 60, t.seed + 8, 2)) * crack; ln = smooth(.022, .006, e1) * on; c = mix(c, np.asarray(dark, float), ln * .85); c = mix(c, np.asarray(edge, float), smooth(.030, .040, e1) * smooth(.062, .045, e1) * on * .22)
    c = mix(c, np.asarray(dark, float), np.clip(smooth(.2, .9, -f) * .6 + smooth(.42, .12, t.near) * .6, 0, 1)); e = smooth(.34, .85, np.maximum(f, b * .7) + .28 * (noise(t.p, 16, t.seed + 7, 2) - .5)) * smooth(.3, .7, t.ao) * (.40 + .60 * np.clip(n[:, 2] + .6, 0, 1)); c = mix(c, np.asarray(edge, float), e * .75)
    c = c + (shine(n, 16) * smooth(.4, .8, t.ao) * .30)[:, None] * np.array([100, 98, 100.]); return c, None, .22 + .25 * e, 0 * v, 0 * v
def planks(t, tones, edge, dark, axis=2, ring=7.0):
    """Old boards: long grain, deep seams, bright worn edges."""
    q = np.ones(3); q[axis] = .07; w = noise(t.p * q, ring, t.seed, 3); l = noise(t.p * q, ring * .45, t.seed + 1, 2); big = noise(t.p, 70, t.seed + 2, 2); f = np.clip(rel(t.fine, 95), -1, 1); v = .06 + .60 * sun(t.n) ** 1.2 + .42 * (w - .5) + .16 * (big - .5); v = v * (.25 + .75 * smooth(.10, .95, t.ao))
    c = ramp(v, *zip((0, .32, .60, .95), tones)).astype(float); c = mix(c, np.asarray(dark, float), smooth(.70, .84, l) * .6); c = mix(c, np.asarray(edge, float), smooth(.66, .74, l) * smooth(.80, .74, l) * .3); c = mix(c, np.asarray(dark, float), np.clip(smooth(.15, .8, -f) * .75 + smooth(.42, .12, t.near) * .6, 0, 1)); e = smooth(.18, .7, f + .5 * (noise(t.p, 14, t.seed + 7, 2) - .5)) * smooth(.25, .6, t.ao); c = mix(c, np.asarray(edge, float), e * .75); return c, None, 0 * v, 0 * v, 0 * v
def glow_eye(at, r, cols=((255, 220, 90), (255, 178, 24), (244, 104, 4)), sq=(1, 1, 1)):
    def f(t): d = np.linalg.norm((t.p - np.asarray(at, float)) * np.asarray(sq, float), axis=1) / r; return ramp(d, (0, cols[0]), (.55, cols[1]), (1.05, cols[2])).astype(float), None, 0 * d, 1 + 0 * d, 0 * d
    return f
def table(fn_or_pts, a, blur=.05):
    """A smooth closed curve over the angle from a rough one."""
    x = np.linspace(-math.pi, math.pi, 1440, endpoint=False); from scipy.ndimage import gaussian_filter1d; y = gaussian_filter1d(fn_or_pts(x), blur / (math.tau / 1440), mode="wrap"); return np.interp((np.asarray(a) + math.pi) % math.tau - math.pi, np.r_[x, math.pi], np.r_[y, y[0]])
def dipped(seed, n, lo, hi, w=(.55, .95), base=0):
    """The upper edge of a waxed hem: rounded tongues of wax reaching up, smooth dips between."""
    rng = np.random.default_rng(seed); at = np.linspace(-math.pi, math.pi, n, endpoint=False) + rng.uniform(-.25, .25, n) * math.tau / n; H = np.where(np.arange(n) % 2 == 0, rng.uniform(.6, 1, n), rng.uniform(0, .45, n)); W = rng.uniform(.42, .56, n) * math.tau / n
    def rough(a): return np.max([lo + (hi - lo) * h * (np.abs((a - c + math.pi) % math.tau - math.pi) < q) for c, h, q in zip(at, H, W)] + [np.full(len(a), lo, float)], 0)
    return lambda a: base + table(rough, a, .05)
def with_wax(base, edge_fn, tones=WAX):
    """Cloth dipped in wax: edge_fn(points) > 0 is wax, with a raised, darker border."""
    def f(t):
        c, _, g, e, m = base(t); w = wax(t, tones)[0]; k = edge_fn(t.p); c = mix(c, c * .45, smooth(-9, -.5, k) * .75); c = mix(c, w, smooth(-.8, .8, k)); c = mix(c, np.array([252, 212, 136.]), smooth(0, 1.5, k) * smooth(6, 2.5, k) * .30); return c, None, g, e, m
    return f


# ---- small things many of them carry
def flame(at, h, w, seg=7, lean=.25, up=None):
    """A flame with a lean at the tip."""
    r = [(0, .55), (.12, .92), (.28, 1), (.45, .78), (.62, .50), (.80, .24), (1, .03)]; p = sh.bodyform([(h * z, h * lean * (z - .35) * z - w * k, h * lean * (z - .35) * z + w * k, -w * k, w * k) for z, k in r], seg=seg, n=2.0, hseg=48); R = sh.frame(up, (0, 1, 0)) if up is not None else None
    return sh.moved(p, R, at)
def flame_paint(at, h, hot=((255, 250, 176), (255, 224, 78), (255, 170, 20), (250, 112, 4)), up=(0, 0, 1)):
    def f(t): z = ((t.p - np.asarray(at, float)) @ unit(np.asarray(up, float))) / h + .16 * (noise(t.p * [1, 1, .4], h * .22, t.seed, 1) - .5); return ramp(z, *zip((.02, .28, .58, .98), hot)).astype(float), None, 0 * z, 1 + 0 * z, 0 * z
    return f
def many_flames(ats, hot=((255, 250, 176), (255, 224, 78), (255, 170, 20), (250, 112, 4))):
    ats = np.array(ats, float)
    def f(t): d = np.linalg.norm(t.p[:, None, :2] - ats[None, :, :2], axis=2); i = np.argmin(d + 50 * (t.p[:, None, 2] < ats[None, :, 2] - 6), axis=1); z = (t.p[:, 2] - ats[i, 2]) / ats[i, 3]; return ramp(z, *zip((.02, .28, .58, .98), hot)).astype(float), None, 0 * z, 1 + 0 * z, 0 * z
    return f
def hoop(form, z0, z1, th=6, seg=16, r=3, lip=0, a0=0.0):
    """A band that sits on a bodyform, dense and light."""
    at = form[0].at
    def one(hi):
        n = 300 if hi else seg; a = np.arange(n) / n * math.tau + a0; q = sh.outline([(-.5, z0), (th, z0), (th + lip, (z0 + z1) / 2), (th, z1), (-.5, z1)] if lip else [(-.5, z0), (th, z0), (th, z1), (-.5, z1)], [0, r, r, 0] if not lip else [0, r, 0, r, 0], closed=False, hi=hi, arc=0 if not hi else None); P = []
        for o, z in q: b = at(np.full(n, float(z)), a); c = b.mean(0); d = (b - c) * [1, 1, 0]; P.append(b + d / np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None] * o)
        P = np.array(P); return sh.outward(sh.skin(P)) if False else _face(sh.skin(P), P)
    return sh.pair(one)
def _face(m, P):
    c = P.mean((0, 1)); N = m.normals(); return m if (((m.V - c) * [1, 1, 0]) * N).sum() > 0 else sh.Mesh(m.V, m.F[:, ::-1], m.A)
def on(form, z, a, out=0.0):
    """A place on a bodyform and the way it faces."""
    f = form[0].at; p = f(np.array([float(z)]), np.array([a]))[0]; q = f(np.array([float(z)]), np.array([a + .02]))[0]; u = f(np.array([float(z) + 4]), np.array([a]))[0]; n = unit(np.cross(q - p, u - p)); return p + n * out, n
def staves(r, h, bulge, at, d, seg=11, lo_rows=4):
    """A small barrel."""
    def one(hi):
        n = 220 if hi else seg; z = np.linspace(-h / 2, h / 2, 60 if hi else lo_rows); a = np.arange(n) / n * math.tau; g = 1.6 * (np.abs(((a * 11 / math.tau) % 1) - .5) > .455) if hi else 0 * a; k = r + bulge * (1 - (2 * z / h) ** 2); P = np.stack([(k[:, None] - g) * np.cos(a), (k[:, None] - g) * np.sin(a), np.repeat(z[:, None], n, 1)], -1); return sh.outward(sh.skin(P @ sh.frame(d, (0, 1, 0)).T + np.asarray(at, float), cap=(True, True)))
    return sh.pair(one)
def ring(r, w, th, at, d, seg=11): return sh.turned([(r - 2, -w / 2), (r + th, -w / 2), (r + th, w / 2), (r - 2, w / 2)], [0, 2, 2, 0], at, d, (0, 1, 0), seg=seg, arc=0)
def torus(r, w, at, d, seg=10, up=(0, 1, 0), sq=(1, 1)):
    R = sh.frame(d, up); a = np.linspace(0, math.tau, 24, endpoint=False); p = np.stack([np.cos(a) * r * sq[0], np.sin(a) * r * sq[1], 0 * a], 1) @ R.T + np.asarray(at, float); return sh.sweep(p, [(-w, -w), (w, -w), (w, w), (-w, w)], w * .8, np.asarray(d, float), closed=True, lo=seg, arc=0)
