from crowdmoves import *
HOLD = np.array([-210, -178, 356.]); H = 682
class Candle(Boss):
    def tool(s, p, n, t):
        """The ladle: planted in the walk, thrown over the shoulder and brought down in the slam, swept across in the pour."""
        b = t * 4; r = p["root"]; W, off = np.eye(3), np.zeros(3); hint = (-1, .4, -.5)
        if n == "idle": off = np.array([0, 0, 4 * S(TAU * t)]); W = R(0, 1.5 * S(TAU * t))
        elif n == "walk":
            D = s.D; u = t % 1
            if u < .55: k = u / .55; y, z = -D * .55 * (.5 - k), 0
            else: k = (u - .55) / .45; y, z = -D * .55 * (-.5 + ease5(k)), 34 * math.sin(math.pi * k)
            off = np.array([0, y * .6 - 10, z]); W = R(-y * .06)
        elif n == "dance": q = b % 1; k = math.tanh(2 * C(math.pi * b)) / .964; off = np.array([0, 0, 50 - 34 * k + 14 * math.sin(math.pi * q)]); W = R(0, 9 * k)
        elif n == "rave": k = math.tanh(2 * C(math.pi * b)) / .964; off = np.array([-10 + 34 * k, 20, 170 - 22 * snap(b, .22)]); W = R(0, 20 * k)
        elif n == "slam":
            c = key(t, (0, 0.), (.40, 1.), (.52, 1.05), (.63, 0.)); f = key(t, (.52, 0.), (.64, 1.), (.78, 1.), (1, .1)); off = np.array([20, 120, 250.]) * c + np.array([110, -150, -120.]) * f; W = R(-62 * c + 96 * f, 6 * c, 0)
        elif n == "pour":
            c = key(t, (0, 0.), (.44, 1.), (.52, 1.), (.64, 0.)); f = key(t, (.50, 0.), (.72, 1.), (.84, 1.), (1, .1)); off = np.array([-70, 110, 40.]) * c + np.array([170, -70, 10.]) * f; W = R(-12 * c + 34 * f, -34 * c + 0 * f, 0) @ R(0, 0, 0) if f < .01 else R(-12 * c + 40 * f, -34 * c + 46 * f, 0)
        elif n == "roar": c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); off = np.array([0, -20, -20.]) * c + np.array([-60, 60, 160.]) * f; W = R(14 * c - 10 * f, -22 * f + 2 * f * math.sin(t * 74))
        elif n == "hurt": k = key(t, (0, 0.), (.16, 1.), (1, 0.)); off = np.array([-20, 50, 40.]) * k; W = R(-16 * k, -14 * k)
        elif n == "stun": W = R(5 * C(TAU * t), 8 * S(TAU * t)); off = np.array([0, 0, -10.])
        elif n == "enter": k = ease5(np.clip((t - .10) / .30, 0, 1)); f = key(t, (.72, 0.), (.82, 1.), (.93, 1.), (1, .25)); off = np.array([0, 30, -20.]) * (1 - k) + np.array([-50, 50, 160.]) * f; W = R(0, 4 * (1 - k) - 20 * f)
        elif n == "die":
            f = key(t, (.30, 0.), (.70, 1.), e=lambda u: u ** 2 if u > 0 else 0); G, T, _, _ = s.rig.solve(p); E = T[s.i["fore_r"]] + G[s.i["fore_r"]] @ (HOLD - s.at[s.i["fore_r"]]); at = E * (1 - f) + np.array([-330, -330, 40.]) * f; carry(s.rig, p, "ladle", HOLD, at, R(80 * f, -30 * f, 0) if f < 1 else R(80, -30, 0)); return
        G, T, _, _ = s.rig.solve({k: v for k, v in p.items() if k in ("root", "body")}); base = HOLD + off + np.array([T[1][0] - s.at[1][0], T[1][1] - s.at[1][1], 0]) * .8; E, _ = reach(s.rig, p, "arm_r", "fore_r", HOLD, base, hint); carry(s.rig, p, "ladle", HOLD, E, W)
def clips(rig):
    sp = [dict(bone="crown", tip=(0, 0, 40), k=240, c=13, g=0, wind=.6, max=22), dict(bone="apron", tip=(0, -4, -180), k=60, c=7, g=300, wind=.2, max=24, stop=(0, -1, 0))]
    def knee(p, n, t):
        if n in ("walk", "dance", "slam", "pour", "roar", "enter", "rave", "idle"):
            G, T, _, _ = rig.solve(p); a = 0
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = max(a, math.degrees(math.atan2(-f[1], -f[2])))
            p["apron"] = R(-a * .5)
    m = Candle(rig, H, stride=.46, foot=(92, 0, 0), hand=(.03, -.14, -1), springs=sp, lift=.045, lean=4, heavy=.9, extra=knee, wide=1.0); m.thick = .25; m.hip = .22; return m.all()
