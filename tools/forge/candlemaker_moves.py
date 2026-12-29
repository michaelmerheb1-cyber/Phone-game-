from crowdmoves import *
HOLD = np.array([-210, -178, 356.]); H = 682
class Candle(Boss):
    def tool(s, p, n, t):
        """The ladle: planted in the walk, thrown over the shoulder and brought down in the slam, swept across in the pour."""
        if n == "walk": s._w(p, t)
        s.chest(p, n, t); b = t * 4; r = p["root"]; gp = 0; a = TAU * t; W, off = np.eye(3), np.zeros(3); hint = (-1, .4, -.5)
        if n == "idle":      # leans on it, then lifts it and knocks it down once
            u = key(t, (.40, 0.), (.60, 1.), (.66, 1.), (.72, 0.)); k = math.exp(-max(0, t - .72) * 22) * abs(math.sin((t - .72) * 40)) if t > .72 else 0
            off = np.array([22 * S(a - .5), -14 * S(a - .9) - 10 * u, 8 * S(a - .8) + 72 * u + 12 * k]); W = R(5 * S(a - 1.2) - 11 * u + 6 * k, 10 * S(a - .9) + 3.5 * S(2 * a), 0)
        elif n == "walk":      # the bowl is heavier than he likes: the fist goes with his shoulder, the bowl comes after
            off = np.array([12 * S(a - .5), -78 * C(a - .30) - 6, 10 + 17 * C(2 * a - 2.5)]); W = R(12.5 * C(a - 1.0) + 2.5 * S(2 * a - 1.0), -8.5 * S(a - .75), 0)
        elif n == "dance": q = b % 1; k = math.tanh(2 * C(math.pi * b)) / .964; off = np.array([0, 0, 50 - 34 * k + 18 * math.sin(math.pi * q)]); W = R(6 * snap(b - .08, .25), 15 * math.tanh(2 * C(math.pi * (b - .14))), 0)
        elif n == "rave": k = math.tanh(2 * C(math.pi * b)) / .964; off = np.array([-10 + 34 * k, 20, 170 - 22 * snap(b, .22)]); W = R(0, 20 * k)
        elif n == "slam":
            c = key(t, (0, 0.), (.40, 1.), (.52, 1.05), (.63, 0.)); f = key(t, (.52, 0.), (.64, 1.), (.78, 1.), (1, .1)); off = np.array([20, 120, 250.]) * c + np.array([110, -150, -120.]) * f; W = R(-62 * c + 96 * f, 6 * c, 0)
        elif n == "pour":
            c, f, o = s.sweep(t); gp = 40 * c * (1 - f) + 165 * f; az = -118 * c * (1 - f) + 80 * f; tl = 56 * c * (1 - f) + 84 * f
            if t > .83: az, tl = 80, 84 * f
            az += 14 * o; Z = R(z=az); W = Z @ R(tl) @ Z.T; m = math.sin(math.pi * min(1, f)) * (t < .74); off = np.array([-45, 95, 60.]) * c * (1 - min(1, f)) + np.array([225, -150, 30.]) * f + np.array([-30, -30, 0.]) * m
        elif n == "roar": c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); off = np.array([0, -20, -20.]) * c + np.array([-60, 60, 160.]) * f; W = R(14 * c - 10 * f, -22 * f + 2 * f * math.sin(t * 74))
        elif n == "hurt": k = key(t, (0, 0.), (.16, 1.), (1, 0.)); off = np.array([-20, 50, 40.]) * k; W = R(-16 * k, -14 * k)
        elif n == "stun": W = R(5 * C(TAU * t), 8 * S(TAU * t)); off = np.array([0, 0, -10.])
        elif n == "enter": k = ease5(np.clip((t - .10) / .30, 0, 1)); f = key(t, (.72, 0.), (.82, 1.), (.93, 1.), (1, .25)); off = np.array([0, 30, -20.]) * (1 - k) + np.array([-50, 50, 160.]) * f; W = R(0, 4 * (1 - k) - 20 * f)
        elif n == "die":
            f = key(t, (.30, 0.), (.70, 1.), e=lambda u: u ** 2 if u > 0 else 0); G, T, _, _ = s.rig.solve(p); E = T[s.i["fore_r"]] + G[s.i["fore_r"]] @ (HOLD - s.at[s.i["fore_r"]]); at = E * (1 - f) + np.array([-330, -330, 40.]) * f; carry(s.rig, p, "ladle", HOLD, at, R(80 * f, -30 * f, 0) if f < 1 else R(80, -30, 0)); return
        G, T, _, _ = s.rig.solve({k: v for k, v in p.items() if k in ("root", "body")}); base = HOLD + off + np.array([T[1][0] - s.at[1][0], T[1][1] - s.at[1][1], 0]) * .8; E, _ = reach(s.rig, p, "arm_r", "fore_r", HOLD, base, hint); carry(s.rig, p, "ladle", HOLD - [0, 0, gp], E, W)      # gp: the shaft runs out through his fist, so the bowl reaches further
    def chest(s, p, n, t):
        """What stands above the belt comes late and swings against the hips. The belly sinks and takes the shoulders with it."""
        a = TAU * t; L = Y = Z = 0.0; h = None; b = t * 4
        if n == "walk": L, Y, Z = -2.0 + 3.0 * C(2 * a - 1.5), -6.5 * S(a - .55), -15 * C(a - .45); h = (.75, 1.0)
        elif n == "idle": L, Y, Z = 2.2 * S(2 * a - 1.2), -7.5 * S(a - .7), 10.0 * S(a - .9); h = (.7, .8)
        elif n in ("dance", "rave"): k = math.tanh(2 * C(math.pi * (b - .16))) / .964; L, Y, Z = 6 * snap(b - .10, .25), 6.5 * k * (1 if n == "dance" else -1), -9 * k; h = (.6, .7)
        elif n == "slam": c = key(t, (0, 0.), (.43, 1.), (.545, 1.05), (.65, 0.)); f = key(t, (.55, 0.), (.66, 1.), (.80, .9), (1, .05)); L, Z = -11 * c + 13 * f, 12 * c - 9 * f; h = (.6, .8)
        elif n == "pour": c, f, o = s.sweep(max(0, t - .02)); w = c * (1 - f); L, Y, Z = 5 * f, 4 * w - 4 * f, -17 * w + 15 * f + 6 * o; h = (.5, .8)
        elif n == "roar": c = key(t, (0, 0.), (.30, 1.), (.42, 0.)); f = key(t, (.30, 0.), (.44, 1.), (.82, 1.), (1, 0.)); L = 9 * c - 9 * f; h = (.3, 1)
        elif n == "hurt": k = key(t, (0, 0.), (.24, 1.), (.5, -.25), (1, 0.)); L, Y, Z = -9 * k, 6 * k, -9 * k; h = (.4, .4)
        elif n == "stun": L, Y = 5 * C(a - .8), 6 * S(a - .8)
        elif n == "die": k = key(t, (.05, 0.), (.16, 1.), (.34, -.6), (.60, -.3), (.80, .5), (.92, 0.)); L = -9 * k
        v = p["body"]; q = 1 - v[2][2] if isinstance(v, tuple) and len(v) > 2 else 0.0; M = R(L, Y, Z); p["chest"] = (M, np.array([0, 0, -140 * q]), (1 + .3 * q, 1 + .3 * q, 1 - .3 * q))
        if h is not None:      # the eye stays on the hero whatever the shoulders do
            m = p.get("head", np.eye(3)); m = m[0] if isinstance(m, tuple) else m; p["head"] = M.T @ R(L * (1 - h[0]), Y * (1 - h[0]), Z * (1 - h[1])) @ m
    def walk(s, t):
        """Rolls from boot to boot. Each time one lands the kettle sinks into itself and the rest of him follows."""
        p = Boss.walk(s, t); return p
    def _w(s, p, t):
        a = TAU * t; q = .030 * C(2 * a - 1.0) + .006 * C(4 * a - 1.4); p["body"] = (R(4 + 2.2 * C(2 * a - .5), 8.5 * S(a + .10), 7.5 * C(a)), np.zeros(3), (1 + q * .7, 1 + q * .7, 1 - q)); p["head"] = R(-3 + 3.0 * C(2 * a - 1.4), -7.0 * S(a - .1), -6.5 * C(a))
    def idle(s, t):
        """Shifts his weight from boot to boot, breathes, knocks the ladle on the stones."""
        a = TAU * t; q = -.022 * S(2 * a) + .030 * math.exp(-((t - .74) / .03) ** 2); p = s.base(z=-.010 + .004 * S(2 * a), x=.036 * S(a), lean=3 + 1.6 * S(2 * a), roll=5.4 * S(a), yaw=-5 * S(a + .4), sq=q); p["head"] = R(-2 - 2 * S(2 * a - .8), -5.5 * S(a - .5), 5.5 * S(a + .4) + 4 * S(a - 1.0))
        s.arm(p, "l", (.85 + .06 * S(a - .9), .15 + .26 * S(a - 1.0), -.72 + .10 * S(a - .9)), (.30, .45 + .30 * S(a - 1.6), -.70 + .22 * S(a - 1.3))); s.arm(p, "r", (.85, .15, -.72), (.30, .45, -.75)); s.feet(p, (.02, 0, 0), (-.02, 0, 0), (0, 0), (7, -7)); return s._x(p, "idle", t)
    def sweep(s, t):      # drawn back, going round (0 to 1, the front of him at .64), too far
        c = key(t, (0, 0.), (.40, 1.)) if t < .53 else 1.0; f = key(t, (.545, 0.), (.735, 1.), (.83, 1.), (1, 0.)); return c * (t < .80), f, math.sin(math.pi * np.clip((t - .705) / .13, 0, 1))
    def pour(s, t):
        """Turns right away with the ladle far behind him, holds, then the whole of him goes round and the wax with it. The weight pulls him past the end."""
        c, f, o = s.sweep(t); w = c * (1 - f); st = math.sin(math.pi * np.clip((t - .54) / .18, 0, 1)); p = s.base(z=-.030 * w - .035 * f, x=-.045 * w + .050 * f + .014 * o, y=.015 * w - .035 * st, lean=-3 * w + 7 * f + 7 * st, roll=6 * w - 7 * f - 3 * o, yaw=-35 * w + 52 * f + 9 * o, sq=.03 * w + .02 * f); p["head"] = R(-2, 0, 27 * w - 38 * f - 5 * o)
        s.arm(p, "l", slerp3(slerp3((.85, .15, -.7), (.75, .75, -.05), w), (.95, -.30, .05), f), slerp3(slerp3((.3, .45, -.75), (.0, 1, .35), w), (.8, -.2, .4), f)); s.arm(p, "r", slerp3((.9, -.4, .1), (.2, 1, .0), f), slerp3((.8, -.3, .3), (-.3, 1, 0), f))
        s.feet(p, (.04 + .02 * f, .03 * w - .06 * f, .03 * st), (-.04 - .015 * w, .04 * w + .02 * f, 0), (0, 0), (10, -10)); return s._x(p, "pour", t)
def clips(rig):
    sp = [dict(bone="crown", tip=(0, 0, 40), k=240, c=13, g=0, wind=.6, max=22), dict(bone="apron", tip=(0, -4, -180), k=60, c=7, g=300, wind=.2, max=24, stop=(0, -1, 0)), dict(bone="drip", tip=(0, 0, -86), k=30, c=4.5, g=420, wind=.4, max=38)]
    def knee(p, n, t):
        if n in ("walk", "dance", "slam", "pour", "roar", "enter", "rave", "idle"):
            G, T, _, _ = rig.solve(p); a = 0
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = max(a, math.degrees(math.atan2(-f[1], -f[2])))
            p["apron"] = R(-a * .5)
    m = Candle(rig, H, stride=.46, foot=(92, 0, 0), hand=(.03, -.14, -1), springs=sp, lift=.045, lean=4, heavy=.9, extra=knee, wide=1.0); m.thick = .25; m.hip = .22; return m.all()
