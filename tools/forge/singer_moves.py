from crowdmoves import *
H = 958
class Singer(Two):
    def lunge(s, t):
        """Rears back with a long breath, then throws the whole body and the open mouth at him, claws first."""
        c = key(t, (0, 0.), (.42, 1.), (.52, 1.05), (.64, 0.)); f = key(t, (.50, 0.), (.68, 1.), (.84, 1.), (1, .82)); j = f * math.sin(t * 60) * .8
        p = s.base(z=.015 * c - .055 * f, y=.075 * c - .20 * f, lean=-24 * c + 40 * f, roll=5 * c, sq=-.06 * c + .02 * f); p["head"] = R(-26 * c - 30 * f + j, -6 * c, 0)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.8, .15, -.6), (.95, -.55, .30), c), (.42, 1, .85), f), slerp3(slerp3((.4, .45, -.7), (.55, -.35, .95), c), (.0, 1.0, .62 + .02 * j), f))
        s.feet(p, (.01, -.15 * f + .03 * c, .06 * math.sin(math.pi * np.clip((t - .48) / .2, 0, 1))), (-.01, .10 * f + .03 * c, 0), (-10 * c, 26 * f)); return s._x(p, "lunge", t)
    def die(s, t):
        """The wax gives way: knees, then the robe sinks into itself and the head sags down on the heap."""
        g = key(t, (0, 0.), (.10, 1.), (.26, 0.)); k = key(t, (.10, 0.), (.62, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .60) / .16, 0, 1)); q = key(t, (.55, 0.), (.95, 1.)); w = S(t * 22) * (1 - k) * g
        zs = 1 - .70 * k - .06 * q + .10 * b; wd = 1 + .42 * k + .10 * q; dn = 322 - (322 - 134) * zs - 2; top = lambda z: (z - 330) * zs + 330
        p = {"root": (np.eye(3), np.array([.01 * w * H, .02 * g * H, -(330 - (330 - 134) * zs) + 6])), "body": (R(-9 * g + 7 * k * (1 - q), 5 * w, 14 * k), np.zeros(3), (wd, wd, zs))}
        p["head"] = (R(-24 * g + 38 * k + 30 * q, 10 * k, 16 * k), np.array([0, -36 * k - 40 * q, top(690) - 690 + 6 * k - 34 * q]))
        for sd, h in (("l", 1), ("r", -1)):
            s.arm(p, sd, slerp3((.8, .4, .3 * g - .6), (.95, .50, -.30), k), slerp3((.5, .7, .3 * g - .5), (.75, .62, -.10), k)); p["arm_" + sd] = (p["arm_" + sd], np.array([30 * k * h, -14 * k, top(612) - 612 - 16 * k - 26 * q])); p["hem_" + sd] = (np.eye(3), np.array([0, 0, top(470) - 470]), (wd, wd, zs))
            up = 330 - (330 - 134) * zs - 6; p["leg_" + sd] = (R(0, 0, 14 * h * k), np.array([10 * h * k, -20 * k, up * .98 - 150 * k]), (1, 1, 1 - .75 * k))
        return p
def clips(rig):
    sp = [dict(bone="hem_l", tip=(20, 0, -330), k=60, c=7, g=300, wind=.5, max=22), dict(bone="hem_r", tip=(-20, 0, -330), k=60, c=7, g=300, wind=.5, max=22)]
    def push(p, n, t):
        if n in ("walk", "sway", "stomp", "bang", "pull"):
            G, T, _, _ = rig.solve(p)
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-f[1], -f[2])); p["hem_" + sd] = R(-a * .35)
        if n == "walk": p["head"] = p["head"] @ R(-6 + 3 * S(2 * TAU * t), 7 * S(TAU * t + .5), 0)      # sings as it goes
    m = Singer(rig, H, stride=.50, foot=(70, 0, 0), hand=(.40, -.12, -.90), springs=sp, lift=.035, lean=6, extra=push, swing=.6, squash=.5, slide=.35, wide=.7, aw=.35); m.grow = 1.3; m.thick = .13
    c, x = m.all(1.6 / 2 * H); b = c["die"]; c["die"] = (rig.bake(26, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, sp, fps=24), 2); x["deep"] = .55; return c, x
