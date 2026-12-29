"""Skeleton math for the moves. A pose is {bone: (turn matrix, shift)}; axes as in the models: x right, y back, z up."""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Ro
S, C, TAU = math.sin, math.cos, math.tau


def R(x=0, y=0, z=0):
    """Degrees. x: lean (+ = forward/down for a figure facing -y), y: roll (+ = toward its right... see below), z: turn (+ = to its left)."""
    return Ro.from_euler("xyz", [x, y, z], degrees=True).as_matrix()
def ease(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def ease5(t): t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def key(t, *ks, e=ease):
    """key(t, (0, a), (.5, b) ...) eased from point to point. Values may be numbers or lists."""
    if t <= ks[0][0]: return np.asarray(ks[0][1], float) if np.ndim(ks[0][1]) else ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: k = e((t - a) / max(b - a, 1e-9)); return np.asarray(x, float) * (1 - k) + np.asarray(y, float) * k
    return np.asarray(ks[-1][1], float) if np.ndim(ks[-1][1]) else ks[-1][1]
def spline(t, ks, loop=False):
    """A smooth curve through keys, for whole-body moves with no stops in them."""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    x = [k[0] for k in ks]; y = np.array([k[1] for k in ks], float)
    if loop: return CubicSpline(x, y, bc_type="periodic", axis=0)(t % 1.0 if x[-1] == 1 else t)
    return PchipInterpolator(x, y, axis=0)(min(max(t, x[0]), x[-1]))


def unit3(v): return v / max(np.linalg.norm(v), 1e-9)
class Rig:
    def __init__(s, bones):
        s.names = [b[0] for b in bones]; s.par = [b[1] for b in bones]; s.at = np.array([b[2] for b in bones], float); s.i = {n: k for k, n in enumerate(s.names)}
    def solve(s, pose):
        """World turn and place of each bone."""
        n = len(s.names); G = np.zeros((n, 3, 3)); T = np.zeros((n, 3)); Rl = np.tile(np.eye(3), (n, 1, 1)); tl = np.zeros((n, 3))
        for k, nme in enumerate(s.names):
            p = pose.get(nme)
            if p is not None:
                if isinstance(p, tuple): Rl[k], tl[k] = p[0], p[1]
                else: Rl[k] = p
            q = s.par[k]
            if q < 0: G[k] = Rl[k]; T[k] = s.at[k] + tl[k]
            else: G[k] = G[q] @ Rl[k]; T[k] = T[q] + G[q] @ (s.at[k] - s.at[q] + tl[k])
        return G, T, Rl, tl
    def ik(s, pose, up, lo, end, target, hint, endrot=None, stretch=1.0):
        """Two-bone reach: puts bone `end` at the target. hint = where the knee or elbow points. endrot = world turn of the end."""
        G, T, _, _ = s.solve(pose); a, b, c = s.i[up], s.i[lo], s.i[end]; A = T[a]; l1 = np.linalg.norm(s.at[b] - s.at[a]); l2 = np.linalg.norm(s.at[c] - s.at[b])
        d = np.asarray(target, float) - A; L = np.linalg.norm(d); Lm = (l1 + l2) * .9985; ds = s.soft * Lm; L2 = min(L, Lm) if ds <= 0 or L < Lm - ds else Lm - ds + ds * (1 - math.exp(-(L - Lm + ds) / ds)); u = d / max(L, 1e-9)
        h = np.asarray(hint, float); h = h - u * (h @ u); h /= max(np.linalg.norm(h), 1e-9); ca = np.clip((l1 * l1 + L2 * L2 - l2 * l2) / (2 * l1 * L2), -1, 1); K = A + u * l1 * ca + h * l1 * math.sqrt(1 - ca * ca); E = A + u * L2
        # a knee is a hinge: both halves turn about the same side axis, so the shin can swing up behind him without ever flipping over
        def aim(rest, want, rest_s, want_s):
            f = lambda d_, s_: (lambda z: (lambda x: np.stack([x, np.cross(z, x), z], 1))(unit3(s_ - z * (s_ @ z))))(d_ / np.linalg.norm(d_)); return f(want, want_s) @ f(rest, rest_s).T
        rh = np.asarray(s.hint0.get(up, (0, -1, 0)), float); r1, r2 = s.at[b] - s.at[a], s.at[c] - s.at[b]; W1 = aim(r1, K - A, np.cross(rh, r1), np.cross(h, u)); W2 = aim(r2, E - K, np.cross(rh, r2), np.cross(h, u)); P0 = G[s.par[a]]
        pose[up] = P0.T @ W1; pose[lo] = W1.T @ W2
        if endrot is not None: pose[end] = W2.T @ endrot
        return pose
    hint0 = {}
    dense = dense_loop = 1          # more pictures for quick strikes: between two pictures the game only blends, and a big turn would shrink the arm
    soft = 0.0          # share of the leg over which a knee eases into being straight, so it never snaps
    def bake(s, frames, fn, loop, springs=(), speed=None, settle=3, fps=30, extra=None):
        """Poses for every frame, then the loose parts (bell, cloth) follow with real weight. speed: ground speed in model units a second, so cloth trails."""
        kd = s.dense_loop if loop else s.dense; frames = int(frames * kd); fps = fps * kd
        P = [fn(i / frames if loop else i / max(1, frames - 1)) for i in range(frames)]
        if any(isinstance(v, tuple) and len(v) > 2 for p in P for v in p.values()):      # squash of one bone's own body: (turn, shift, (sx, sy, sz))
            Sc = np.tile(np.eye(3), (frames, len(s.names), 1, 1))
            for f, p in enumerate(P):
                for k, n in enumerate(s.names):
                    v = p.get(n)
                    if isinstance(v, tuple) and len(v) > 2: Sc[f, k] = np.diag(np.broadcast_to(np.asarray(v[2], float), (3,)))
            extra = {**(extra or {}), "S": Sc}
        W = [s.solve(p) for p in P]; Rl = np.array([w[2] for w in W]); tl = np.array([w[3] for w in W])
        if springs:
            dt = 1 / fps; sub = 4; st = {}; rounds = settle if loop else 1
            for rd in range(rounds + (1 if not loop else 0)):
                for f in range(frames):
                    ff = f if (loop or rd > 0) else 0
                    pose = {n: (Rl[ff, k], tl[ff, k]) for k, n in enumerate(s.names)}; G, T, _, _ = s.solve(pose)
                    for sp in springs:
                        k = s.i[sp["bone"]]; q = s.par[k]; L = np.asarray(sp["tip"], float); base = T[q] + G[q] @ (s.at[k] - s.at[q] + tl[ff, k]); rest = np.eye(3) if sp.get("hang") else G[q] @ Rl[ff, k]; goal = base + rest @ L
                        if sp["bone"] not in st: st[sp["bone"]] = [goal.copy(), np.zeros(3)]
                        x, v = st[sp["bone"]]; g = np.array([0, 0, -sp.get("g", 900.)]); wind = np.array([0, sp.get("wind", 0.) * (speed or 0), 0]); k_, c_ = sp["k"], sp["c"]
                        for _ in range(sub):
                            a = (goal - x) * k_ - v * c_ + g + wind - G[q] @ np.asarray(sp.get("bias", (0, 0, 0)), float); v = v + a * dt / sub; x = x + v * dt / sub
                            d = x - base; d = d / np.linalg.norm(d) * np.linalg.norm(L); 
                            u0 = rest @ L / np.linalg.norm(L); u1 = d / np.linalg.norm(d); an = math.acos(np.clip(u0 @ u1, -1, 1)); lim = math.radians(sp.get("max", 40))
                            if an > lim: ax = np.cross(u0, u1); ax /= max(np.linalg.norm(ax), 1e-9); u1 = Ro.from_rotvec(ax * lim).apply(u0); v = v * .6
                            if "stop" in sp:       # may not swing into the body
                                nw = G[q] @ np.asarray(sp["stop"], float); dd = (u1 - u0) @ nw
                                if dd < 0: u1 = u1 - nw * dd; u1 /= np.linalg.norm(u1); v = v - nw * min(0, v @ nw)
                            x = base + u1 * np.linalg.norm(L)
                            if "floor" in sp and x[2] < sp["floor"]: x[2] = sp["floor"]; v = v * [.6, .6, 0]; u1 = unit3(x - base); x = base + u1 * np.linalg.norm(L)
                        st[sp["bone"]] = [x, v]; ax = np.cross(u0, u1); sn = np.linalg.norm(ax); W_ = Ro.from_rotvec(ax / max(sn, 1e-9) * math.atan2(sn, u0 @ u1)).as_matrix()
                        new = G[q].T @ W_ @ rest
                        if loop and rd < rounds - 1: pass
                        if (loop and rd == rounds - 1) or (not loop and rd == 1): out = new; s._put(Rl2 := s.__dict__.setdefault("_o", {}), sp["bone"], f, out)
                        # children of a loose part see it where it really is
                        T2 = T; G[k] = G[q] @ new
                        for j in range(k + 1, len(s.names)):
                            if s.par[j] == k or s.par[j] > k: G[j] = G[s.par[j]] @ Rl[ff, j]; T[j] = T[s.par[j]] + G[s.par[j]] @ (s.at[j] - s.at[s.par[j]] + tl[ff, j])
            for b, fr in s._o.items():
                for f, m in fr.items(): Rl[f, s.i[b]] = m
            s._o = {}
        if loop:      # the last frame is the first again, so it never hitches
            Rl = np.concatenate([Rl, Rl[:1]]); tl = np.concatenate([tl, tl[:1]])
        return (len(Rl), Rl, tl, loop, extra)
    @staticmethod
    def _put(d, b, f, m): d.setdefault(b, {})[f] = m
