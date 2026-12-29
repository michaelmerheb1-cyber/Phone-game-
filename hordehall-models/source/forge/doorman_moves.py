from crowdmoves import *
from scipy.spatial.transform import Rotation as Ro
DY = -168; HH = 752
def clips(rig):
    # the door is a partner: it stays in front in the walk, and goes up and round in the dances. Hands never leave it until he dies.
    hands = {"l": np.array([224, -156, 356.]), "r": np.array([-224, -156, 356.])}; d0 = rig.at[rig.i["door"]]; ib = rig.i["body"]
    def grip(p, n, t):
        b = t * 4
        if n == "walk":      # he heaves it from one side to the other: shoulders and door tip about fifteen degrees with every step, the head stays nearly level
            q = S(TAU * t + .15); B = p["body"]; p["body"] = (B[0] @ R(0, 9.0 * q, 0), *B[1:]) if isinstance(B, tuple) else B @ R(0, 9.0 * q, 0); p["head"] = p["head"] @ R(0, -7.5 * q, 0)
            x, y, z, rx, ry, rz = 0, -.015, .035 + .012 * C(2 * TAU * t - 1.2), -1.5 + 4 * C(2 * TAU * t - 1.2), 4.5 * S(TAU * t - .25), 4 * C(TAU * t)
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; x, y, z, rx, ry, rz = .05 * s_, 0, .0 + .02 * (1 - snap(b, .3)), 0, 15 * s_, 6 * s_
        elif n == "pull": q = (t * 2) % 1; k = snap(q, .24) * (1 if t < .5 else -1); x, y, z, rx, ry, rz = .02 * k, -.02, .0, 0, 9 * k, 20 * k
        elif n == "star": q = b % 1; o = math.sin(math.pi * q) ** .8; x, y, z, rx, ry, rz = 0, -.02, .08 * o - .03 * (1 - o), -10 * o, 8 * o * (1 if int(b) % 2 else -1), 0
        elif n == "bang": q = (t * 2) % 1; d = snap(q, .22); x, y, z, rx, ry, rz = 0, -.02, .04 * (1 - d), -8 + 16 * d, 0, 0
        elif n == "stomp": q = b % 1; g = 1 if int(b) % 2 else -1; u = math.sin(math.pi * q); x, y, z, rx, ry, rz = 0, 0, .03 * u, 0, 12 * g * u, 10 * g * u
        elif n == "lunge": c = key(t, (0, 0.), (.40, 1.), (.54, 1.08), (.66, 0.)); f = key(t, (.54, 0.), (.68, 1.), (.88, 1.), (1, .8)); x, y, z, rx, ry, rz = -.02 * c, .045 * c - .27 * f, .15 * c + .13 * f, -18 * c - 15 * f, 0, 14 * c
        elif n == "die": return
        elif n == "rise": x, y, z, rx, ry, rz = 0, 0, .10 * (1 - ease(t)), 0, 0, 0
        else: x, y, z, rx, ry, rz = 0, 0, -.01, 3, 5 * S(TAU * t), 4 * C(TAU * t)
        put(p, R(rx, ry, rz), np.array([x, y, z]) * HH)
    def put(p, W, sh, hold=1.0):
        """The door's place as seen from the body, and both arms out to it."""
        p["door"] = (W, sh)
        for sd in "lr":
            a = rig.at[rig.i["arm_" + sd]]; h = hands[sd]; to = d0 + sh + W @ (h - d0); v0, v1 = h - a, to - a; st = float(np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .8, 1.3)); A = align(v0, v1); e = to - a - A @ (v0 * [1, st, 1]); p["arm_" + sd] = (A, e * .8 * hold, (1, st, 1)); p.pop("fore_" + sd, None)
    class Door(Two):
        def lunge(s, t):
            """Plants a foot, swings the door up and back over one shoulder, then rams the whole door into him."""
            c = key(t, (0, 0.), (.40, 1.), (.54, 1.08), (.66, 0.)); f = key(t, (.54, 0.), (.68, 1.), (.88, 1.), (1, .8)); hit = math.sin(math.pi * np.clip((t - .67) / .14, 0, 1))
            p = s.base(z=-.055 * c - .035 * f, y=.075 * c - .20 * f + .02 * hit, lean=-19 * c + 15 * f, roll=5 * c, yaw=-16 * c + 7 * f, sq=.08 * c - .03 * f + .04 * hit); p["head"] = R(8 * c - 10 * f, 0, 12 * c); q = math.sin(math.pi * np.clip((t - .50) / .18, 0, 1))
            s.feet(p, (.01, -.15 * f - .02 * c, .06 * q), (-.02, .11 * f + .05 * c, 0), (-6 * f - 8 * c, 30 * f)); return s._x(p, "lunge", t)
        def die(s, t):
            """Topples over backwards with the door in his arms; it comes down flat on top of him and his hands drop to the floor."""
            H = s.H; pos = lambda a, d: math.sin(math.pi * np.clip((t - a) / d, 0, 1)); g = key(t, (0, 0.), (.12, 1.), (.40, 0.)); k = key(t, (.10, 0.), (.40, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); b = pos(.40, .15); th = pos(.50, .13) + .3 * pos(.65, .10)
            lift = key(t, (.16, 0.), (.38, 1.), (.50, 0.), e=lambda u: ease(u)); rest = key(t, (.36, 0.), (.52, 1.))
            p = {"root": (R(-88 * k + 5 * b, 0, 0), np.array([0, .22 * k, .205 * k ** 1.4 + .015 * b]) * H), "body": (R(-7 * g), np.zeros(3), (1 + .05 * b + .06 * th, 1 - .10 * th, 1)), "head": R(-6 * g + 26 * k - 10 * b + 7 * th, 0, 10 * ease((t - .62) / .2))}
            for sd, q in (("l", 1), ("r", -1)): u = key(t - .04 * (q < 0), (.10, 0.), (.32, 1.), (.56, .1), (.64, .30), (.84, .0)); p["leg_" + sd] = R(-46 * u, 0, 8 * q * k)
            # the door never leaves him: it floats up off his chest while he falls, slams back down, and stays there a little crooked
            put(p, R(-9 * g - 10 * lift + 3 * th, 9 * rest, 0), np.array([.01 * rest, -.015 - .16 * lift - .02 * th, .03 * g - .15 * rest]) * H)
            for sd, q in (("l", 1), ("r", -1)):      # the hands slip off its edge and drop beside him
                t0 = .34 if q > 0 else .40; a = ease((t - t0) / .15); v0 = unit(hands[sd] - s.at[s.i["arm_" + sd]]); fl = math.sin(math.pi * np.clip((t - t0 - .15) / .12, 0, 1)); limp = np.array([q * .92, .12 - .22 * fl, -.40 + .30 * (q < 0)])
                if a > 0: A, sh, sc = p["arm_" + sd]; F = lambda d, e: (lambda u, w: np.stack([u, w, np.cross(u, w)], 1))(unit(d), unit(e - unit(d) * (e @ unit(d)))); Z = F(limp, np.array([0, .10, 1.])) @ F(v0, np.array([q, 0, 0.])).T; w = Ro.from_matrix(A.T @ Z).as_rotvec(); p["arm_" + sd] = (A @ Ro.from_rotvec(w * a).as_matrix(), np.asarray(sh) * (1 - a), (1, 1 + (sc[1] - 1) * (1 - a), 1))
            return p
    m = Door(rig, HH, stride=.60, foot=(92, 0, 0), hand=(.3, .9, -.3), lift=.075, lean=4, extra=grip, heavy=.35); m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .20
    c, x = m.all(1.8 / 1.8 * HH); c["die"] = (rig.bake(28, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, [], fps=22), 2); x["deep"] = .28; return c, x
