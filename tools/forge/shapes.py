"""Solid modeling in numpy. Every shape is made twice from the same recipe: a dense one that carries the sculpted
detail, and a light one for the game. Units are the art sheet's pixels: x right (the character's left), y back, z up."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator

HI, LO = 1.6, 9.0          # length of an edge on the dense and on the light mesh


class Mesh:
    def __init__(s, V, F, A=None): s.V, s.F, s.A = np.asarray(V, float), np.asarray(F, np.int64), A or {}
    def copy(s): return Mesh(s.V.copy(), s.F.copy(), {k: v.copy() for k, v in s.A.items()})
    def normals(s):
        a, b, c = (s.V[s.F[:, i]] for i in range(3)); n = np.cross(b - a, c - a)
        N = np.zeros_like(s.V); k = len(s.V)
        for i in range(3):
            for j in range(3): N[:, j] += np.bincount(s.F[:, i], n[:, j], k)
        return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    def move(s, R=None, t=(0, 0, 0), s_=1.0):
        s.V = s.V * s_
        if R is not None:
            s.V = s.V @ np.asarray(R).T
        s.V = s.V + np.asarray(t, float); return s
    def mirror(s):
        m = s.copy(); m.V[:, 0] *= -1; m.F = m.F[:, ::-1]; return m
    def push(s, fn, times=1):
        """Moves every point along its normal by fn(V, N)."""
        for _ in range(times):
            N = s.normals(); s.V = s.V + N * np.asarray(fn(s.V, N)).reshape(-1, 1)
        return s


def join(ms):
    V, F, n = [], [], 0; keys = set().union(*[m.A.keys() for m in ms]) if ms else set(); A = {k: [] for k in keys}
    for m in ms:
        V.append(m.V); F.append(m.F + n); n += len(m.V)
        for k in keys: A[k].append(m.A.get(k, np.zeros(len(m.V))))
    return Mesh(np.concatenate(V), np.concatenate(F), {k: np.concatenate(v) for k, v in A.items()})


def rot(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def frame(d, up=(0, 0, 1)):
    """Columns: side, up, along d."""
    d = unit(d); up = np.asarray(up, float)
    if abs(d @ unit(up)) > .98: up = np.array([0., 1, 0]) if abs(d[1]) < .9 else np.array([1., 0, 0])
    x = unit(np.cross(up, d)); return np.stack([x, np.cross(d, x), d], 1)
def smooth(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def outline(pts, r=0, closed=True, hi=True, edge=None, arc=None):
    """A polyline with rounded corners. r = one radius or one for each point. Dense: cut into short edges."""
    p = np.asarray(pts, float); n = len(p); r = np.broadcast_to(np.asarray(r, float), (n,)); out = []
    k = arc if arc is not None else (7 if hi else 2)
    if k == 0: r = np.zeros(n)
    for i in range(n):
        if (not closed and i in (0, n - 1)) or r[i] <= 0: out.append(p[i]); continue
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv; half = math.acos(np.clip(u @ v, -1, 1)) / 2
        if half > 1.5: out.append(b); continue
        t = min(r[i] / math.tan(half), lu * .49, lv * .49); q = t * math.tan(half)
        m = b + unit(u + v) * (q / math.sin(half)); s, e = b + u * t - m, b + v * t - m
        w = math.acos(np.clip(unit(s) @ unit(e), -1, 1))
        for j in range(k + 1):
            f = j / k; out.append(m + (s * math.sin((1 - f) * w) + e * math.sin(f * w)) / max(math.sin(w), 1e-9))
    out = np.array(out); keep = np.r_[True, np.linalg.norm(np.diff(out, axis=0), axis=1) > 1e-6]; out = out[keep]
    if closed and np.linalg.norm(out[0] - out[-1]) < 1e-6: out = out[:-1]
    e = edge or (HI if hi else None)
    if e: out = cut(out, e, closed)
    return out
def cut(p, e, closed=False):
    q = np.concatenate([p, p[:1]]) if closed else p; o = []
    for a, b in zip(q[:-1], q[1:]):
        m = max(1, int(math.ceil(np.linalg.norm(b - a) / e))); o += [a + (b - a) * i / m for i in range(m)]
    if not closed: o.append(p[-1])
    return np.array(o)
def curve(pts, e, closed=False, n=None):
    """A smooth line through points (Catmull-Rom), evenly spaced."""
    p = np.asarray(pts, float)
    q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    o = []
    for i in range(len(q) - 3):
        a, b, c, d = q[i:i + 4]; t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.concatenate(o + [p[:1] if closed else p[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
    m = n or max(3, int(round(s[-1] / e)) + 1); t = np.linspace(0, s[-1], m + (1 if closed else 0))
    o = np.stack([np.interp(t, s, o[:, k]) for k in range(p.shape[1])], 1)
    return o[:-1] if closed else o


def skin(P, wu=False, wv=True, cap=(False, False)):
    """Triangles over a grid P[u, v]. wu, wv: the grid closes on itself. cap: fill the first and last u row."""
    nu, nv = P.shape[:2]; V = P.reshape(-1, 3); I = np.arange(nu * nv).reshape(nu, nv)
    a = I if wu else I[:-1]; b = np.roll(I, -1, 0) if wu else I[1:]
    if wv: a0, a1, b0, b1 = a, np.roll(a, -1, 1), b, np.roll(b, -1, 1)
    else: a0, a1, b0, b1 = a[:, :-1], a[:, 1:], b[:, :-1], b[:, 1:]
    q = np.stack([a0, a1, b1, b0], -1).reshape(-1, 4)
    d1 = np.linalg.norm(V[q[:, 0]] - V[q[:, 2]], axis=1); d2 = np.linalg.norm(V[q[:, 1]] - V[q[:, 3]], axis=1); w = d1 <= d2 + 1e-9
    F = np.concatenate([q[w][:, [0, 1, 2]], q[w][:, [0, 2, 3]], q[~w][:, [0, 1, 3]], q[~w][:, [1, 2, 3]]])
    ex = []
    for on, row, fl in ((cap[0], I[0], True), (cap[1], I[-1], False)):
        if not on: continue
        c = len(V) + len(ex); ex.append(V[row].mean(0)); r2 = np.roll(row, -1); t = np.stack([np.full(nv, c), row, r2], 1); F = np.concatenate([F, t[:, ::-1] if fl else t])
    if ex: V = np.concatenate([V, np.array(ex)])
    m = Mesh(V, F); ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); m.F = F[ar > 1e-9]
    return m
def outward(m):
    """Turns a closed shape the right way out."""
    a, b, c = (m.V[m.F[:, i]] for i in range(3)); c0 = m.V.mean(0)
    if (np.cross(a - c0, b - c0) * (c - c0)).sum() < 0: m.F = m.F[:, ::-1]
    return m


def pair(fn): return fn(True), fn(False)          # (dense, light)


def turned(prof, r=0, at=(0, 0, 0), d=(0, 0, 1), up=(0, 1, 0), seg=16, squash=(1, 1), ring=False, arc=None, hseg=None, fine=None):
    """Lathe work. prof = [(radius, along)]. ring: the outline closes on itself, else it starts and ends on the axis."""
    R = frame(d, up); at = np.asarray(at, float)
    def one(hi):
        q = outline(fine if hi and fine else prof, 0 if hi and fine else r, closed=ring, hi=hi, arc=arc if hi is False else None); rm = np.abs(q[:, 0]).max()
        n = (hseg or max(24, int(math.tau * rm * max(squash) / HI))) if hi else seg
        a = np.arange(n) / n * math.tau
        P = np.stack([q[:, :1] * np.cos(a) * squash[0], q[:, :1] * np.sin(a) * squash[1], np.repeat(q[:, 1:], n, 1)], -1)
        return outward(skin(P @ R.T + at, wu=ring))
    return pair(one)


def sweep(path, sect, r=0, up=(0, 0, 1), closed=False, twist=0, size=None, lo=None, arc=None, smooth_=True, caps=True, lo_edge=None, hi_sect=None):
    """Pushes a cross-section along a line. sect = [(side, up)]. up: a direction, or fn(points) for one at each point.
    size: fn(0..1) -> scale or (side, up) scale. twist: full turns over the length. lo: points on the light path."""
    def one(hi):
        e = HI if hi else (lo_edge or LO)
        p = curve(path, e, closed, None if hi or not lo else lo) if smooth_ else (cut(np.asarray(path, float), e, closed) if hi else np.asarray(path, float))
        q = outline(sect, r, True, hi, arc=arc if not hi else None) if (hi_sect is None or not hi) else hi_sect
        n = len(p); T = unit(np.gradient(p, axis=0)) if not closed else unit(np.roll(p, -1, 0) - np.roll(p, 1, 0))
        U = up(p) if callable(up) else np.tile(np.asarray(up, float), (n, 1))
        if up is None: pass
        X = unit(np.cross(U, T)); Y = np.cross(T, X); t = np.linspace(0, 1, n, endpoint=not closed)
        S = np.array([np.broadcast_to(size(k), (2,)) for k in t]) if size else np.ones((n, 2)); a = t * twist * math.tau
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]; u, v = q[None, :, 0] * S[:, :1], q[None, :, 1] * S[:, 1:]
        u, v = u * c - v * s, u * s + v * c
        P = p[:, None] + X[:, None] * u[..., None] + Y[:, None] * v[..., None]
        return outward(skin(P, wu=closed, cap=(not closed and caps,) * 2)) if not closed else _ringout(skin(P, wu=True), p)
    return pair(one)
def _ringout(m, p):
    from scipy.spatial import cKDTree
    _, i = cKDTree(p).query(m.V); N = m.normals()
    if ((m.V - p[i]) * N).sum() < 0: m.F = m.F[:, ::-1]
    return m


def rope(path, r, turns, up=(.3, .4, .86), closed=False, lo=None, seg=7, lo_edge=16):
    """Three strands laid round each other."""
    a = np.linspace(0, math.tau, 48, endpoint=False); f = a % (math.tau / 3) - math.pi / 3
    o = r * .5; k = r * .56; rad = o * np.cos(f) + np.sqrt(np.maximum(k * k - (o * np.sin(f)) ** 2, 0)); hs = np.stack([rad * np.cos(a), rad * np.sin(a)], 1)
    b = np.arange(seg) / seg * math.tau; ls = np.stack([np.cos(b), np.sin(b)], 1) * r * .95
    return sweep(path, ls, 0, up, closed, turns, None, lo, hi_sect=hs, lo_edge=lo_edge)[0], sweep(path, ls, 0, up, closed, 0, None, lo, lo_edge=lo_edge)[1]


def bodyform(rows, axis="z", lo_rows=None, seg=16, n=2.3, caps=(True, True), hseg=None):
    """A trunk from stacked ovals: rows = [(z, x0, x1, y0, y1, n?)], smooth between them."""
    q = np.array([list(t) + [n] * (6 - len(t)) for t in sorted(rows)], float); f = [PchipInterpolator(q[:, 0], q[:, i]) for i in range(1, 6)]
    def at(z, a):
        x0, x1, y0, y1, m = (g(z) for g in f); c, s = np.cos(a), np.sin(a); m = np.maximum(m, 1.2)
        k = (np.abs(c) ** m + np.abs(s) ** m) ** (-1 / m)
        return np.stack([(x0 + x1) / 2 + (x1 - x0) / 2 * c * k, (y0 + y1) / 2 + (y1 - y0) / 2 * s * k, np.broadcast_to(z, np.shape(c * z))], -1)
    def one(hi):
        z = np.linspace(q[0, 0], q[-1, 0], int((q[-1, 0] - q[0, 0]) / HI)) if hi else (np.linspace(q[0, 0], q[-1, 0], lo_rows) if lo_rows else q[:, 0])
        m = hseg or int(math.pi * max((q[:, 2] - q[:, 1]).max(), (q[:, 4] - q[:, 3]).max()) / HI) if hi else seg
        a = np.arange(m) / m * math.tau; return outward(skin(at(z[:, None], a[None]), cap=caps))
    p = pair(one); p[0].at = at; return p


def limb(path, rad, sect_n=2.0, up=(0, -1, 0), lo=7, seg=10, round_=(True, True)):
    """A tube through points with a radius at each: rad = [r or (side, up)]. Rounded ends."""
    p = np.asarray(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]
    q = np.array([np.broadcast_to(x, (2,)) for x in rad], float); f = PchipInterpolator(s, q); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    def one(hi):
        c = curve(p, HI if hi else 1, n=None if hi else lo); n = len(c); t = np.linspace(0, 1, n); S = f(t)
        T = unit(np.gradient(c, axis=0)); X = unit(np.cross(np.broadcast_to(np.asarray(up, float), T.shape), T)); Y = np.cross(T, X)
        m = max(24, int(math.tau * q.max() / HI)) if hi else seg; a = np.arange(m) / m * math.tau
        e = sect_n; k = (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (-1 / e); rows, cs = [], []
        def add(c0, sc, i): rows.append(c0 + X[i] * (np.cos(a) * k * S[i, 0] * sc)[:, None] + Y[i] * (np.sin(a) * k * S[i, 1] * sc)[:, None])
        g = np.linspace(0, 1, 14 if hi else 3)[:-1]
        if round_[0]:
            for u in g: add(c[0] - T[0] * S[0].min() * .6 * (1 - u) ** 1.0 if 0 else c[0] - T[0] * S[0].min() * .6 * math.cos(u * math.pi / 2), max(math.sin(u * math.pi / 2), .02), 0)
        for i in range(n): add(c[i], 1, i)
        if round_[1]:
            for u in g[::-1]: add(c[-1] + T[-1] * S[-1].min() * .6 * math.cos(u * math.pi / 2), max(math.sin(u * math.pi / 2), .02), -1)
        return outward(skin(np.array(rows), cap=(True, True)))
    return pair(one)


def shell(fn, nu, nv, thick, hi_n=None, both=True):
    """A sheet of metal or cloth: fn(u, v) -> point, u and v from 0 to 1. Gets a back side and closed edges."""
    def one(hi):
        a, b = hi_n if hi else (nu, nv); u, v = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing="ij"); P = fn(u, v)
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = unit(np.cross(du, dv))
        O, I = P, P - N * thick
        rim = lambda X: np.concatenate([X[:, 0], X[-1, 1:], X[-2::-1, -1], X[0, -2:0:-1]])
        f = skin(O, wv=False); g = skin(I, wv=False); g.F = g.F[:, ::-1]; e = skin(np.stack([rim(O), (rim(O) + rim(I)) / 2, rim(I)]), wv=True)
        m = join([f, g, e]) if both else join([f, e])
        N2 = f.normals(); nn = N.reshape(-1, 3)
        if (N2 * nn).sum() < 0: f.F = f.F[:, ::-1]; g.F = g.F[:, ::-1]; m = join([f, g, e])
        c = P.reshape(-1, 3).mean(0); en = e.normals(); 
        if ((e.V - c) * en).sum() < 0: e.F = e.F[:, ::-1]; m = join([f, g, e])
        return weld(m)
    return pair(one)
def weld(m, eps=1e-4):
    k = np.round(m.V / eps).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    F = inv[m.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); return Mesh(m.V[i], F[ok], {k: v[i] for k, v in m.A.items()})


def block(size, r=3, at=(0, 0, 0), R=None, seg=2):
    """A box with rounded edges."""
    h = np.asarray(size, float) / 2
    def one(hi):
        k = 5 if hi else 1; parts = []
        # a sphere of corner radius r pushed apart to the box, as a rounded cube
        for ax in range(3):
            for sg in (-1, 1):
                a, b = [i for i in range(3) if i != ax]
                def line(w):
                    inner = w - r; g = r * np.tan(np.linspace(0, math.pi / 4, k + 1))[::-1]
                    m = max(1, int(2 * inner / HI)) if hi else 1
                    return np.r_[-inner - g[:-1], np.linspace(-inner, inner, m + 1), inner + g[::-1][1:]]
                u, v = np.meshgrid(line(h[a]), line(h[b]), indexing="ij"); P = np.zeros(u.shape + (3,)); P[..., a], P[..., b], P[..., ax] = u, v, sg * h[ax]
                c = np.clip(P, -(h - r), h - r); P = c + unit(P - c) * r; m_ = skin(P, wv=False)
                n = m_.normals().mean(0)
                if n[ax] * sg < 0: m_.F = m_.F[:, ::-1]
                parts.append(m_)
        m = weld(join(parts)); return m.move(R, at)
    return pair(one)


def rivet(at, d, r, h=None, seg=10):
    h = h or r * .7; return turned([(r, -r * .4), (r, h * .15), (r * .8, h * .75), (0, h)], [0, r * .25, r * .5, 0], at, d, seg=seg, arc=2 if seg > 7 else 0)


def both(p, fn): fn(p[0]); fn(p[1]); return p
def moved(p, R=None, t=(0, 0, 0), s=1.0): p[0].move(R, t, s); p[1].move(R, t, s); return p
def mirrored(p): return p[0].mirror(), p[1].mirror()
def group(ps): return join([p[0] for p in ps]), join([p[1] for p in ps])
