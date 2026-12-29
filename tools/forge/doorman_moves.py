from crowdmoves import *
DY = -168; HH = 752
def clips(rig):
    # the door is a partner: it stays in front in the walk, and goes up and round in the dances. Hands never leave it until he dies.
    hands = {"l": np.array([190, -146, 356.]), "r": np.array([-190, -146, 356.])}; d0 = rig.at[rig.i["door"]]; ib = rig.i["body"]
    def grip(p, n, t):
        b = t * 4
        if n == "walk": x, y, z, rx, ry, rz = 0, 0, .030 + .012 * C(2 * TAU * t - 1.2), -1.5 + 5 * C(2 * TAU * t - 1.2), -4.0 * S(TAU * t - .3), 3 * C(TAU * t)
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
            """Loses the door, falls over backwards under it, and it comes down flat on top of him."""
            H = s.H; g = key(t, (0, 0.), (.14, 1.)); k = key(t, (.10, 0.), (.40, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .40) / .16, 0, 1)); fl = key(t, (.16, 0.), (.62, 1.), e=lambda u: u ** 2.3 if u > 0 else 0); th = math.sin(math.pi * np.clip((t - .62) / .14, 0, 1)) + .3 * math.sin(math.pi * np.clip((t - .78) / .10, 0, 1)); tw = math.sin(math.pi * np.clip((t - .74) / .16, 0, 1))
            p = {"root": (R(-88 * k + 5 * b, 0, 0), np.array([0, .22 * k, .205 * k ** 1.4 + .015 * b]) * H), "body": (R(-8 * g * (1 - k)), np.zeros(3), (1 + .05 * b + .10 * th, 1 - .10 * th * (k > .9) + 0 * b, 1)), "head": R(-14 * g * (1 - k) + 12 * k - 8 * b, 0, 16 * tw * 0)}
            for sd, q in (("l", 1), ("r", -1)): u = key(t - .05 * (q < 0), (.10, 0.), (.34, 1.), (.62, .1), (.72, .35), (1, .0)); p["leg_" + sd] = R(-44 * u, 0, 7 * q * k)
            G, T, _, _ = s.rig.solve(p)
            # the door stands on its own foot, teeters, then follows him down: it turns about its lower edge
            foot = np.array([0, DY, 92.]); ang = 6 * g - 88 * fl + 6 * th; W = R(ang, 0, 7 * math.sin(math.pi * min(1, t / .5)) * (1 - fl)); base = foot + np.array([.0, .10 * fl, -.100 * (1 - 0) * g * (1 - fl) + (.40 - 100 / HH) * fl + .012 * th]) * H; Dw = base + W @ (d0 - foot)
            Gb, Tb = G[ib], T[ib]; loc = Gb.T @ (Dw - Tb) - (d0 - s.at[ib]); p["door"] = (Gb.T @ W, loc)
            for sd, q in (("l", 1), ("r", -1)):
                a = s.at[s.i["arm_" + sd]]; v0 = unit(hands[sd] - a); up = np.array([q * .75, -.55, .75]); lie = np.array([q * 1.0, .10 - .25 * tw, .45 + .30 * tw * q]); drop = ease((t - (.48 if q > 0 else .60)) / .14); flop = math.sin(math.pi * np.clip((t - (.62 if q > 0 else .74)) / .14, 0, 1)); lie = np.array([q * 1.0, -.55, .75]) * (1 - drop) + np.array([q * .80, .42 - .38 * flop, -.62]) * drop      # the hands drop limp beside him
                d = slerp3(slerp3(v0, up, g), lie, k); p["arm_" + sd] = align(v0, d)
            return p
    m = Door(rig, HH, stride=.60, foot=(92, 0, 0), hand=(.3, .9, -.3), lift=.075, lean=4, extra=grip, heavy=.35); m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .20
    c, x = m.all(1.8 / 1.8 * HH); c["die"] = (rig.bake(28, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, [], fps=22), 2); x["deep"] = .28; return c, x
