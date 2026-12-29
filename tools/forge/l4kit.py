"""Moves, turns or swells a finished part, and lets its old paint follow it."""
import copy, numpy as np
from shapes import Mesh
class Xf:
    def __init__(s, k=1.0, piv=(0, 0, 0), d=(0, 0, 0), R=None): s.k = np.ones(3) * k; s.piv = np.array(piv, float); s.d = np.array(d, float); s.R = np.eye(3) if R is None else np.asarray(R)
    def on(s, V): return ((np.asarray(V, float) - s.piv) * s.k) @ s.R.T + s.piv + s.d
    def off(s, V): return ((V - s.piv - s.d) @ s.R) / s.k + s.piv
    def geo(s, p):
        out = []
        for m in p: m = m.copy(); m.V = s.on(m.V); out.append(m)
        return tuple(out)
    def paint(s, fn):
        def f(t): u = copy.copy(t); u.p = s.off(t.p); u.n = t.n @ s.R; return fn(u)
        return f
def chain(*fs):
    def g(fn):
        for x in fs: fn = x.paint(fn)
        return fn
    return g
def rx(a): a = np.radians(a); return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])

def without(m, parts, names):
    """The far model leaves out what is smaller than a pixel down there."""
    i = [k for k, p in enumerate(parts) if p.name in names]; m["T"] = m["T"][~np.isin(m["pid"][m["T"][:, 0]], i)]; return m
