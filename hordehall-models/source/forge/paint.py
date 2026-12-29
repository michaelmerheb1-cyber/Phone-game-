"""Paints texel by texel in 3D, so nothing smears and no seam shows. Colors are the art sheets' own."""
import math
import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree


@njit(fastmath=True)
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777215.0
@njit(parallel=True, fastmath=True, cache=True)
def _noise(P, s):
    o = np.empty(len(P))
    for q in prange(len(P)):
        x, y, z = P[q]; i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); u, v, w = x - i, y - j, z - k
        u, v, w = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10), w * w * w * (w * (w * 6 - 15) + 10); r = 0.0
        for a in range(2):
            for b in range(2):
                for c in range(2): r += _h(i + a, j + b, k + c, s) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
        o[q] = r
    return o
def noise(P, scale, seed=0, oct=3, gain=.5):
    """0..1, soft clouds. scale = size of a cloud in pixels."""
    P = np.asarray(P, float); r = np.zeros(len(P)); a, t = 1.0, 0.0
    for i in range(oct): r += a * _noise(np.ascontiguousarray(P / scale * 2 ** i + 31.7 * i), seed + i); t += a; a *= gain
    return np.clip((r / t - .5) * 1.7 + .5, 0, 1)


@njit(parallel=True, fastmath=True, cache=True)
def _cells(P, s, jit):
    n = len(P); d1 = np.empty(n); d2 = np.empty(n); idn = np.empty(n)
    for q in prange(n):
        x, y, z = P[q]; i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); a = 1e9; b = 1e9; c = 0.0; ax = ay = az = 0.0
        for u in range(-2, 3):
            for v in range(-2, 3):
                for w in range(-2, 3):
                    I, J, K = i + u, j + v, k + w
                    px, py, pz = I + .5 + (_h(I, J, K, s) - .5) * jit, J + .5 + (_h(I, J, K, s + 1) - .5) * jit, K + .5 + (_h(I, J, K, s + 2) - .5) * jit
                    d = (x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2
                    if d < a: a = d; ax, ay, az = px, py, pz; c = _h(I, J, K, s + 3)
        # true distance to the border between the two nearest cells
        for u in range(-2, 3):
            for v in range(-2, 3):
                for w in range(-2, 3):
                    I, J, K = i + u, j + v, k + w
                    px, py, pz = I + .5 + (_h(I, J, K, s) - .5) * jit, J + .5 + (_h(I, J, K, s + 1) - .5) * jit, K + .5 + (_h(I, J, K, s + 2) - .5) * jit
                    ex, ey, ez = px - ax, py - ay, pz - az; l = math.sqrt(ex * ex + ey * ey + ez * ez)
                    if l > 1e-6: b = min(b, ((px + ax) * .5 - x) * ex / l + ((py + ay) * .5 - y) * ey / l + ((pz + az) * .5 - z) * ez / l)
        d1[q] = math.sqrt(a); d2[q] = b; idn[q] = c
    return d1, d2, idn
def cells(P, scale, seed=0, jit=.9, warp=.35):
    """Plates: distance to the middle, distance to the edge, and a number for each plate."""
    P = np.asarray(P, float); W = np.stack([noise(P, scale * .8, seed + 50 + i, 2) for i in range(3)], 1) - .5
    return _cells(np.ascontiguousarray(P / scale + W * warp * 2), seed, jit)


def smooth(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t); t = t[:, None] if t.ndim == 1 else t; return a * (1 - t) + np.asarray(b) * t
def ramp(t, *ks):
    """ramp(t, (0, color), (1, color)) with colors as (r, g, b) 0..255"""
    x = [k[0] for k in ks]; c = np.array([k[1] for k in ks], float); return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], 1)
def bump(nor, pos, fn, e=.8, strength=1.0):
    """Tilts directions by a height given as fn(points)."""
    h = fn(pos); g = np.stack([fn(pos + np.eye(3)[i] * e) - h for i in range(3)], 1) / e * strength; g -= nor * (g * nor).sum(1)[:, None]
    n = nor - g; return n / np.linalg.norm(n, axis=1)[:, None], h
def line_dist(P, pts):
    """Distance from points to a line through pts, and how far along (0..1)."""
    pts = np.asarray(pts, float); d = np.full(len(P), 1e9); s = np.zeros(len(P)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; u = b - a; w = u @ u; t = np.clip(((P - a) @ u) / w, 0, 1); e = np.linalg.norm(P - a - t[:, None] * u, axis=1); q = e < d; d[q] = e[q]; s[q] = (L[i] + t[q] * (L[i + 1] - L[i])) / L[-1]
    return d, s
