from carriers3_moves import *
import plater as m_
PV = np.array(m_.PIV); HD = {k: np.array(v, float) for k, v in m_.HD.items()}
class Turtle(Porter):
    shield = True
    def walk(s, t):
        """Short quick steps behind the wall. The shield hardly moves; the eyes come up over it, look one way, duck, and look the other."""
        p = Porter.walk(s, t); a = TAU * t; p["body"] = (R(6 + 2 * C(2 * a - .5), 5.5 * S(a + .15), 5 * C(a)), *p["body"][1:]); pk = .5 - .5 * C(2 * a - .4); p["head"] = (R(-27 + 5 * (1 - pk), 0, 22 * S(a - .2)), np.array([0, 0, .034 * pk - .024]) * s.H); return s._x(p, "walk", t)
    def lunge(s, t):
        """Pulls everything in behind the shield and holds, then throws shell, shield and all at the hero. The rim kicks up."""
        c, f, b = beats(t, 1); st = .05 * S(math.pi * np.clip((t - .50) / .17, 0, 1)); dk = key(t, (0, 0.), (.28, 1.), (.54, 1.), (.72, 0.)); p = s.base(z=-.09 * c - .02 * f + .02 * b, y=.12 * c - .34 * f + .03 * b, lean=8 * c + 17 * f - 5 * b, yaw=16 * c - 10 * f, sq=.13 * c - .02 * f - .05 * b); p["head"] = (R(12 * c - 14 * f, 0, -14 * c + 10 * f), np.array([0, .02 * dk, -.15 * dk + .03 * f]) * s.H)
        s.feet(p, (.02, -.36 * f + .07 * c, st), (-.02, -.10 * f + .10 * c, 0), (-6 * c, 30 * f)); return s._x(p, "lunge", t)
    def die(s, t):
        """Bowled over onto his own shell, he rocks on it like any turtle, legs in the air, slower and slower."""
        g = key(t, (0, 0.), (.12, 1.), (.26, .3), (.36, 0.)); k = key(t, (.08, 0.), (.40, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); q = np.clip((t - .40) / .60, 0, 1); ro = math.sin(TAU * 1.5 * q) * (1 - q) ** 1.1; j = math.sin(math.pi * np.clip((t - .38) / .16, 0, 1)); H_ = s.H
        W = R(0, 0, -12 * k) @ R(-86 * k - 8 * j, 36 * ro * k, 0); c0 = np.array([0, 60, 300.]); c1 = c0 * (1 - k) + np.array([40 * ro, 190, 196 + 20 * j]) * k; p = {"root": (W, c1 - W @ c0), "body": (R(-8 * g), np.zeros(3), (1, 1, 1)), "head": (R(-14 * g + 26 * k + 10 * ro, 12 * ro, 10 * k), np.array([0, 0, .02 * g - .035 * k]) * H_)}
        for sd, gd, o in (("l", 1, 0.), ("r", -1, .5)): u = key(t, (.06, 0.), (.34, 1.)); kick = S(TAU * (2.5 * q + o)) * (1 - q) * (t > .38); p["leg_" + sd] = (R(-34 * u + 24 * kick, 0, gd * 8 * u), np.array([0, 0, .05 * u]) * H_); p["shin_" + sd] = R(46 * u - 26 * kick); p["foot_" + sd] = R(18 * u)
        return s._x(p, "die", t)
def clips(rig):
    i, at = rig.i, rig.at
    def x(p, n, t):
        b = t * 4; sx = sy = sz = rx = ry = rz = 0.; G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]; hold = 1.
        if n == "die":      # he pulls the shield over with him: it lags, comes down on his belly like a lid, and only then do the hands let go
            k = key(t, (.08, 0.), (.40, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); lagg = math.sin(math.pi * np.clip((t - .10) / .36, 0, 1)); bn = math.sin(math.pi * np.clip((t - .46) / .14, 0, 1)); q = np.clip((t - .40) / .60, 0, 1); wob = math.sin(TAU * 1.5 * q - .7) * (1 - q) ** 1.1 * (t > .40)
            W = GB @ R(-9 * lagg + 5 * bn, 7 * wob, 0); E = TB + GB @ (PV - at[1] + np.array([12 * wob, 74 * k - 66 * lagg - 34 * bn, -34 * k + 20 * lagg])); place(rig, p, "thing", PV, E, W); hold = 1 - ease((t - .60) / .22)
        elif n == "walk": sz, rx, ry, sx = .022 * C(2 * TAU * t - 1.0) + .016, 4.5 * C(2 * TAU * t - 1.7), -5 * S(TAU * t - .5), .012 * S(TAU * t - .3)
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; up = 1 - snap(b, .3); lt = C(math.pi * b - .6); sx, sz, rx, rz, ry = .11 * s_, .05 + .20 * up, -12 * up, 12 * lt, 15 * s_
        elif n == "pull": q = (t * 2) % 1; k = snap(q, .24); sg = 1 if t < .5 else -1; sz, ry, sx, rz = .20 * k - .02, 9 * k * sg, .03 * k * sg, 12 * k * sg
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; sz, rx = .26 * o + .07 * (1 - o), -10 * o
        elif n == "bang": d = snap((t * 2) % 1, .22); sy, sz, rx = -.05 * d, .16 * (1 - d) + .12 * d, 16 * d - 8
        elif n == "stomp": g = 1 if int(b) % 2 else -1; u = math.sin(math.pi * (b % 1)); sz, ry = .14 * u, 14 * g * u
        elif n == "lunge": c, f, hit = beats(t, 1); sy, sz, rx, rz = .05 * c - .20 * f + .03 * hit, .03 * c + .11 * f, -6 * c - 30 * f + 11 * hit, 6 * c
        elif n == "rise": k = 1 - ease(t); sz, rx = .06 * k, -14 * k
        elif n == "stun": sx, sz, ry, rx = .03 * S(TAU * t), .05, 14 * S(TAU * t - .5), 7 * C(TAU * t)
        if n != "die": e = Ro_(GB); W = R(e[0] * .5, e[1] * .5, e[2]) @ R(rx, ry, rz); E = TB + GB @ (PV - at[1] + np.array([sx, sy, sz]) * H); place(rig, p, "thing", PV, E, W)
        G2, T2, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body", "thing")}); th = i["thing"]
        for sd, gd in (("l", 1), ("r", -1)):
            a = at[i["arm_" + sd]]; v0 = HD[sd] - a; w = T2[th] + G2[th] @ (HD[sd] - at[th]); v1 = GB.T @ (w - TB) + at[1] - a
            if hold < 1: f = key(t, (.58 if gd > 0 else .64, 0.), (.82 if gd > 0 else .90, 1.)); fl = math.sin(math.pi * np.clip((t - .82) / .14, 0, 1)); free = unit(np.array([gd * 1., .02 - .16 * fl, .42])) * np.linalg.norm(v0); v1 = v1 * (1 - f) + free * f
            st = float(np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .75, 1.35)); A = align(v0, v1); p["arm_" + sd] = (A, np.clip(v1 - A @ v0, -150, 150))
        if n in ("walk", "stomp"): p["skirt"] = R(1.5 * C(2 * TAU * t - 1.4), 3 * S(TAU * t - .6))
    m = Turtle(rig, H, stride=.56, foot=(126, 0, 0), springs=[dict(bone="skirt", tip=(0, 0, -160), k=150, c=14, g=200, wind=.25, max=10)], lift=.070, lean=5, extra=x, heavy=.4, squash=.8, slide=.4, wide=.8)
    m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .22; m.slow = True; return m.all(1.0 / 1.9 * H)
