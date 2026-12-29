"""The healer's own moves: the heart is hugged in front, thrown up over the hood in the dances, slammed down in the attack. Two-bone arms that keep hold of it."""
from porter_moves import *
import mender as m_
C0, SH_, EL, HN = m_.C0, m_.SH, m_.ELB, m_.HND
UP = np.array([0, -196., 936])          # where the heart is when it is held high
def lerp(a, b, k): return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
def reach(rig, p, sd, target, hint=(1, .25, -.55), G=None):
    """Shoulder, elbow, hand to a place in the world. The shoulder gives a little when it is far."""
    g = 1 if sd == "l" else -1; f = np.array([g, 1, 1.]); G, T, _, _ = rig.solve({k: v for k, v in p.items() if k in ("root", "body")}); GB, TB = G[1], T[1]; S0, E0, H0 = SH_ * f, EL * f, HN * f
    A = S0 - rig.at[1]; t = GB.T @ (np.asarray(target, float) - TB); a, b = E0 - S0, H0 - E0; l1, l2 = np.linalg.norm(a), np.linalg.norm(b); u = t - A; L = np.linalg.norm(u); u = u / L; far = (l1 + l2) * .985; sh = np.zeros(3); el = 0.0
    if L > far: x = L - far; sh = u * min(x, 62); el = max(0, x - 62); L = far
    h = unit(np.array(hint, float) * f); h = unit(h - u * (h @ u)); ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); K = u * l1 * ca + h * l1 * math.sqrt(max(0, 1 - ca * ca)); W1 = align(a, K); W2 = align(W1 @ b, u * L - K) @ W1
    p["arm_" + sd] = (W1, sh); p["fore_" + sd] = (W1.T @ W2, W1.T @ (u * min(el, 60)))
class Mender(Porter):
    def walk(s, t):
        p = Porter.walk(s, t); a = TAU * t; g = C(2 * a - .9); r, sh = p["root"]; p["root"] = (r, sh + np.array([0, 0, -.014 * g - .012]) * s.H); p["body"] = (R(-1 + 4 * C(2 * a - .5), 7 * S(a + .15), 9 * C(a)), np.zeros(3), (1 + .022 * g, 1 + .022 * g, 1 - .040 * g)); p["head"] = R(-17 - 4 * C(2 * a - 1.4), -7 * S(a - .3), -7 * C(a)); return p
    def sway(s, t):
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30); p = s.base(z=-.045 * dip - .01, x=-.01 * side, lean=1 + 3 * dip, roll=9 * side, yaw=12 * side, sq=.08 * dip); p["head"] = R(-7 + 6 * dip, 9 * side, -6 * side)
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.015, 0, .035 * tl ** 2), (-.015, 0, .035 * tr ** 2), (0, 0), (8, -8)); return s._x(p, "sway", t)
def clips(rig):
    i, at = rig.i, rig.at
    def x(p, n, t):
        b = t * 4; u = 0.0; sx = sy = sz = rx = ry = rz = 0.0; follow = .5; tip = 0.0
        if n == "walk": u, sz, sx, rx, ry = .0, .022 * C(2 * TAU * t - 2.2), .014 * S(TAU * t - .5), 5 * C(2 * TAU * t - 2.0), -9 * S(TAU * t - .7); tip = 9 * C(2 * TAU * t - 2.2)
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; up = 1 - snap(b, .3); u = .88 + .12 * up; sx, ry = .16 * s_, 20 * s_ + 12 * C(math.pi * b - .6); tip = 16 * C(math.pi * b - 1.0)
        elif n == "pull": q = (t * 2) % 1; k = snap(q, .24); sg = 1 if t < .5 else -1; u = .42 + .58 * k; sx, ry, rz = -.05 * k * sg, -14 * k * sg, 10 * k * sg; tip = 14 * k * sg
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; u = .20 + .80 * o; rx = -8 * o; tip = 16 * o
        elif n == "bang": d = snap((t * 2) % 1, .22); u = 1 - .85 * d; rx = 16 * d - 4; tip = -14 * d
        elif n == "stomp": g = 1 if int(b) % 2 else -1; w = math.sin(math.pi * (b % 1)); u = .62 + .38 * w; ry, sx = 14 * g * w, .04 * g * w; tip = 12 * g * w
        elif n == "lunge":
            c, f, hit = beats(t); u = min(1, 1.0 * c) * (1 - f); sy, sz, rx = .12 * c, .05 * c, -24 * c; k = f; tip = 18 * c - 20 * f
        elif n == "rise": u, rx = .5 * (1 - ease(t)), -10 * (1 - ease(t))
        elif n == "stun": sx, sz, ry, rx = .03 * S(TAU * t), -.02, 14 * S(TAU * t - .5), 7 * C(TAU * t); tip = 14 * S(TAU * t - 1)
        p["tip"] = R(0, tip, 0)
        if n == "bang": p["head"] = R(-12 + 14 * d, 0, 0)      # the face stays in sight
        if n == "die": return death(p, t)
        G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]; e = Ro_(GB); fl = follow if n != "lunge" else .8; Q = R(e[0] * fl, e[1] * fl, e[2]); W = Q @ R(rx, ry, rz)
        E = TB + GB @ (lerp(C0, UP, u) - at[1] + np.array([sx, sy, sz]) * H)
        if n == "lunge" and k > 0:      # down on the floor before him, and up again a hand's breadth
            fl_ = np.array([0, -470., 232]) + np.array([0, 20, 120]) * hit; E = lerp(E, fl_, k); E[2] += 40 * math.sin(math.pi * k); W = lerp(W, R(38, 0, 0) @ R(-16 * hit), k); q_, r_ = np.linalg.qr(W); W = q_ * np.sign(np.diag(r_))
        q = (t * 2) % 1; bt = 1 + .06 * math.exp(-((q - .10) / .055) ** 2) + .04 * math.exp(-((q - .30) / .06) ** 2); g0, r0 = p["root"][0], p["root"][1]; p["thing"] = (g0.T @ W, g0.T @ (E - at[0] - r0) - (C0 - at[0]), (bt, bt, bt))
        for sd, g in (("l", 1), ("r", -1)): lo = max(0, u); reach(rig, p, sd, E + W @ (HN * [g, 1, 1] - C0), (1, .25 - .1 * lo, -.55 + .35 * lo))
        if n in ("walk", "stomp", "sway", "pull", "bang"): p["skirt"] = (R(2.5 * C(2 * TAU * t - 1.4) if n == "walk" else 0, 5 * S(TAU * t - .6) if n == "walk" else -e[1] * .5), np.zeros(3), (1.03, 1.04, 1.0))
    def death(p, t):
        """The heart jumps out of his arms and bounces away to one side. He sits down with a bump and rolls over to the other."""
        g = key(t, (0, 0.), (.10, 1.), (.30, 0.)); k = key(t, (.08, 0.), (.40, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); j = math.sin(math.pi * np.clip((t - .40) / .14, 0, 1)); o = key(t, (.50, 0.), (.80, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); j2 = math.sin(math.pi * np.clip((t - .80) / .16, 0, 1))
        roll = -86 * o + 6 * j2; Rr = R(0, roll, 14 * o); cen = np.array([0, 0, 168.]); goal = np.array([-190 * o, 60 * k + 30 * o, 168 + 34 * o]); p["root"] = (Rr, goal - Rr @ cen)
        sq = -.06 * g + .12 * j + .05 * j2; p["body"] = (R(-12 * g - 8 * k), np.array([0, 0, -122 * k]), (1 + sq * .5, 1 + sq * .5, 1 - sq)); p["head"] = R(-16 * g + 22 * j - 8 * k, -14 * o, 16 * o); p["tip"] = R(0, 20 * g - 26 * j, 0); p["skirt"] = (np.eye(3), np.zeros(3), (1.05, 1.05, 1 - .15 * k))
        for sd, q in (("l", 1), ("r", -1)): p["leg_" + sd] = (R(-84 * k, 0, 0) @ R(0, 0, q * 16 * k), np.array([q * 6 * k, 30 * k, -236 * k])); p["shin_" + sd] = R(10 * k + 8 * j); p["foot_" + sd] = R(-8 * k, 0, q * 14 * k)
        G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]
        for sd, q in (("l", 1), ("r", -1)):      # thrown up after it, then down on the floor beside him
            a = np.array([q * 330, -120, 640 if t < .5 else 560.]); d = np.array([q * 330, -210, 330.]); h0 = HN * [q, 1, 1]; f = key(t, (.0, 0.), (.13, 1.)); h1 = lerp(lerp(h0, a, f), d, key(t, (.22, 0.), (.50, 1.))); reach(rig, p, sd, TB + GB @ (h1 - at[1]), (1, .4, -.4))
        A = [(0.0, C0), (.40, np.array([190, -330, 190.])), (.66, np.array([330, -300, 176.])), (.84, np.array([384, -280, 150.])), (1.0, np.array([396, -276, 118.]))]; hp = [330, 130, 34, 0]; n = next((q for q in range(3, -1, -1) if t >= A[q][0])); v = np.clip((t - A[n][0]) / (A[n + 1][0] - A[n][0]), 0, 1); E = lerp(A[n][1], A[n + 1][1], v) + np.array([0, 0, hp[n] * 4 * v * (1 - v)])
        fall = ease((t - .62) / .30); W = R(-66 * fall, 0, 0) @ R(0, 46 * ease(t / .5) + 10 * fall, 0); r0 = p["root"][1]; s_ = 1 - .10 * sum(math.exp(-((t - q) / .03) ** 2) for q in (.40, .66)); p["thing"] = (Rr.T @ W, Rr.T @ (E - r0) - C0, (1 + (1 - s_), 1, s_))
    LX = m_.LX
    m = Mender(rig, H, stride=.60, foot=(LX, 0, 0), hand=(.1, .8, -.5), springs=[dict(bone="skirt", tip=(0, 0, -180), k=150, c=14, g=200, wind=.30, max=12)], lift=.058, lean=0, extra=x, heavy=.45, squash=.8, slide=.4, wide=.7)
    m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .22; return m.all(1.3 / 1.9 * H)
