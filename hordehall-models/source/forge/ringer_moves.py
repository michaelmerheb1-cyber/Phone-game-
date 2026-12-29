"""The bell carrier's own moves: he trudges bent under the yoke, the bell swings late and pulls at his shoulders. It is his whole weapon."""
from porter_moves import *
import ringer as m_
SH_, EL, HN, YC, PIV = m_.SH, m_.ELB, m_.HND, m_.YC, m_.PIV
def reach(rig, p, sd, target, hint=(1, .15, -.7)):
    g = 1 if sd == "l" else -1; f = np.array([g, 1, 1.]); G, T, _, _ = rig.solve({k: v for k, v in p.items() if k in ("root", "body")}); GB, TB = G[1], T[1]; S0, E0, H0 = SH_ * f, EL * f, HN * f
    A = S0 - rig.at[1]; t = GB.T @ (np.asarray(target, float) - TB); a, b = E0 - S0, H0 - E0; l1, l2 = np.linalg.norm(a), np.linalg.norm(b); u = t - A; L = np.linalg.norm(u); u = u / L; far = (l1 + l2) * .985; sh = np.zeros(3); el = 0.0
    if L > far: x = L - far; sh = u * min(x, 40); el = max(0, x - 40); L = far
    h = unit(np.array(hint, float) * f); h = unit(h - u * (h @ u)); ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); K = u * l1 * ca + h * l1 * math.sqrt(max(0, 1 - ca * ca)); W1 = align(a, K); W2 = align(W1 @ b, u * L - K) @ W1
    p["arm_" + sd] = (W1, sh); p["fore_" + sd] = (W1.T @ W2, W1.T @ (u * min(el, 50)))
class Ringer(Porter):
    def walk(s, t):
        """Long tired steps, bent under the load; each swing of the bell drags the shoulders after it."""
        p = Porter.walk(s, t); a = TAU * t; g = C(2 * a - .9); lag = S(a - 1.5); r, sh = p["root"]; p["root"] = (r, sh + np.array([0, 0, -.010 - .006 * g]) * s.H); p["body"] = (R(12 + 4 * C(2 * a - .5), 5 * S(a + .15) + 5 * lag, 7 * C(a) - 6 * lag), np.zeros(3), (1 + .008 * g, 1 + .008 * g, 1 - .016 * g)); p["head"] = R(-20 - 5 * C(2 * a - 1.5), -8 * S(a - .7), -5 * C(a) + 5 * lag); return p
    def sway(s, t):
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30); p = s.base(z=-.045 * dip - .01, x=-.01 * side, lean=5 + 3 * dip, roll=13 * side, yaw=9 * side, sq=.04 * dip); p["head"] = R(-14 + 6 * dip, 6 * side, 5 * side)
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.015, 0, .035 * tl ** 2), (-.015, 0, .035 * tr ** 2), (0, 0), (8, -8)); return s._x(p, "sway", t)
def clips(rig):
    i, at = rig.i, rig.at
    def x(p, n, t):
        b = t * 4; sx = sy = sz = rx = ry = rz = 0.0; side = fwd = clap = tip = 0.0; follow = .85      # the yoke lies on him, so it goes with him; side and fwd: the bell's own swing, in the world
        if n == "walk": side, fwd = 32 * S(TAU * t - 1.4), 5 * C(2 * TAU * t - 1.8); clap = 20 * S(TAU * t - 2.3); ry = -5 * S(TAU * t - 1.4); tip = 9 * C(2 * TAU * t - 2.0)
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; up = 1 - snap(b, .3); sx, sz, ry = .05 * s_, .27 + .07 * up, 9 * s_; side = -38 * C(math.pi * b - .9); clap = -26 * C(math.pi * b - 1.7); tip = 14 * C(math.pi * b - 1)
        elif n == "pull": q = (t * 2) % 1; k = snap(q, .24); sg = 1 if t < .5 else -1; sz, sx, ry, rz = .22 + .11 * k, -.03 * k * sg, -14 * k * sg, 10 * k * sg; side = 34 * C(TAU * t - .9); clap = 22 * C(TAU * t - 1.8); tip = 12 * k * sg
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; sz, rx = .33 * o + .02 * (1 - o), -8 * o; fwd = 26 * o; clap = 20 * S(math.pi * b - 1); tip = 14 * o
        elif n == "bang": d = snap((t * 2) % 1, .22); sz, rx = .31 * (1 - d) - .01 * d, 16 * d - 6; fwd = 30 * (1 - d) - 6 * d; clap = 18 * S(TAU * t - 1); tip = -14 * d
        elif n == "stomp": g = 1 if int(b) % 2 else -1; u = math.sin(math.pi * (b % 1)); sz, ry, sx = .23 + .10 * u, 14 * g * u, .03 * g * u; side = -28 * S(math.pi * b - .8) ; clap = 24 * S(math.pi * b - 1.6); tip = 12 * g * u
        elif n == "lunge":      # twists away with the bell flying out to his side, holds, whips round: the bell comes over from above and strikes the floor
            c, f, hit = beats(t, True); sz, rx, rz = .10 * c + .02 * f, -10 * c + 16 * f, 26 * c; side = 58 * c * (1 - f); m = math.sin(math.pi * np.clip((t - .50) / .20, 0, 1)); fwd = 14 * c * (1 - f) + 96 * m + 30 * f + 16 * hit; clap = 40 * m - 24 * hit; tip = 20 * c - 24 * f; follow = 1
        elif n == "rise": sz = .04 * (1 - ease(t)); side = 24 * S(TAU * t) * (1 - t)
        elif n == "stun": sx, sz, ry, rx = .03 * S(TAU * t), -.02, 10 * S(TAU * t - .5), 5 * C(TAU * t); side = 24 * S(TAU * t - 1); clap = 24 * S(TAU * t - 1.8)
        p["tip"] = R(tip)
        if n == "bang": p["head"] = R(-24 + 10 * d, 0, 0)
        if n == "die": return death(p, t)
        G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]; e = Ro_(GB); Q = R(e[0] * follow, e[1] * follow, e[2] * (1 if follow == 1 else .9)); W = Q @ R(rx, ry, rz); E = TB + GB @ (YC - at[1] + np.array([sx, sy, sz]) * H)
        g0, r0 = p["root"][0], p["root"][1]; p["thing"] = (g0.T @ W, g0.T @ (E - at[0] - r0) - (YC - at[0])); hang = R(0, 0, e[2] * .9) @ R(-fwd, side, 0); p["spin"] = W.T @ hang; p["clap"] = R(0, clap, 0)
        for sd, g in (("l", 1), ("r", -1)): reach(rig, p, sd, E + W @ (HN * [g, 1, 1] - YC))
        if n in ("walk", "stomp", "sway", "pull", "bang"): _, TT, _, _ = rig.solve(p); ah = max(0., *[-(TT[i["shin_" + q]][1] - at[i["shin_" + q]][1]) for q in "lr"]) if n == "walk" else 0; p["skirt"] = (R(-.10 * ah + (3.5 * C(2 * TAU * t - 1.4) - 5) if n == "walk" else 0, 6 * S(TAU * t - .6) if n == "walk" else -e[1] * .5), np.zeros(3), (1.06, 1.10 + .0012 * ah, 1.0))
    def death(p, t):
        """The bell drops and pulls him down after it: knees first, then he folds over it, and the yoke slides off to one side."""
        dr = key(t, (.06, 0.), (.26, 1.), e=lambda u: u ** 2 if u > 0 else 0); k = key(t, (.12, 0.), (.40, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); f = key(t, (.44, 0.), (.76, 1.), e=lambda u: u ** 1.8 if u > 0 else 0); j = math.sin(math.pi * np.clip((t - .40) / .12, 0, 1)); j2 = math.sin(math.pi * np.clip((t - .76) / .16, 0, 1)); g = key(t, (0, 0.), (.08, 1.), (.26, 0.))
        p["root"] = (np.eye(3), np.zeros(3)); p["body"] = (R(-9 * g + 16 * k + 8 * j - 8 * f, 0, 0) @ R(0, 82 * f - 6 * j2, 0) @ R(0, 0, -16 * f), np.array([90 * f, 70 * k + 40 * f, -196 * k - 82 * f]), (1, 1, 1 - .05 * j)); p["head"] = R(-16 * g + 14 * k + 12 * j - 20 * f, 14 * f, 16 * f); p["tip"] = R(24 * g - 24 * j); p["skirt"] = (R(-20 * k + 8 * f), np.zeros(3), (1.06, 1.12, 1 - .22 * k))
        for sd, q in (("l", 1), ("r", -1)): p["leg_" + sd] = (R(-22 * k, 0, 0) @ R(0, 0, q * 8 * k), np.array([q * 10 * k + 60 * f, 60 * k, -196 * k - 20 * f])); p["shin_" + sd] = R(104 * k); p["foot_" + sd] = R(-4 * k)      # down on his knees
        y0 = 26 * math.sin(math.pi * np.clip((t - .26) / .13, 0, 1)); wob = 9 * math.sin((t - .26) * 26) * (1 - ease((t - .26) / .5)) if t > .26 else 0; low = -(m_.BT[2] - m_.BL - 6)      # the bell stands where it fell
        fall = key(t, (.30, 0.), (.60, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); YW = R(26 * dr * (1 - fall) + 10 * fall, -30 * fall + 4 * math.sin(math.pi * np.clip((t - .60) / .14, 0, 1)), 24 * fall); Ey = YC + np.array([-70 * fall, -30 * dr - 40 * fall, -150 * dr - 372 * fall]); p["thing"] = (YW, Ey - YC)
        PV = PIV; Wb = R(wob, -.6 * wob, 0); base = np.array([0, m_.BT[1], m_.BT[2] - m_.BL]); tgt = np.array([0, m_.BT[1] - 60 * dr, base[2] * (1 - dr) + 4 * dr + y0]); org = tgt - Wb @ (base - PV); p["spin"] = (YW.T @ Wb, YW.T @ (org - Ey) - (PV - YC)); p["clap"] = R(0, 24 * math.sin(t * 20) * (1 - t), 0)
        for sd, q in (("l", 1), ("r", -1)):
            G, T, _, _ = rig.solve({q_: v for q_, v in p.items() if q_ in ("root", "body")}); on_ = Ey + YW @ (HN * [q, 1, 1] - YC); off = T[1] + G[1] @ (np.array([q * 200, -230, 560.]) - at[1]); z = key(t, (.30, 0.), (.50, 1.)); reach(rig, p, sd, on_ * (1 - z) + off * z, (1, .3, -.4))
    m = Ringer(rig, H, stride=.74, foot=(m_.LX, 0, 0), hand=(.1, .8, -.5), springs=[dict(bone="skirt", tip=(0, 0, -220), k=130, c=12, g=200, wind=.35, max=14)], lift=.075, lean=3, extra=x, heavy=.40, squash=.6, slide=.4, wide=.6)
    m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .22; return m.all(1.3 / 1.9 * H)
