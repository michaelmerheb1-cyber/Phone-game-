from crowdmoves import *
H = 958
class Singer(Two):
    def sway(s, t):
        """The choir: head thrown back, the breath fills it on every beat, and both hands wave after the body like weed in water."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        late = C(a - .75); w2 = C(a - 1.35); p = s.base(z=-.020 * dip, x=-.02 * side, lean=-7 + 4 * dip, roll=12 * side, yaw=5 * side, sq=.05 * dip); q = 1 + .07 * (1 - dip); p["head"] = (R(-17 + 6 * dip, 9 * late, 5 * side), np.zeros(3), (q, q, q))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.62 + .30 * late * g, .05, 1), (.06 + .85 * w2 * g, -.05, 1))
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.012, 0, .02 * tl ** 2), (-.012, 0, .02 * tr ** 2), (12 * tl, 12 * tr), (10, -10)); return s._x(p, "sway", t)
    def lunge(s, t):
        """Rears back with a long breath, then throws the whole body and the open mouth at him, claws first."""
        c = key(t, (0, 0.), (.42, 1.), (.52, 1.05), (.64, 0.)); f = key(t, (.50, 0.), (.68, 1.), (.84, 1.), (1, .82)); j = f * math.sin(t * 60) * .8
        p = s.base(z=.015 * c - .055 * f, y=.075 * c - .20 * f, lean=-24 * c + 40 * f, roll=5 * c, sq=-.06 * c + .02 * f); p["head"] = R(-26 * c - 30 * f + j, -6 * c, 0)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.8, .15, -.6), (.95, -.55, .30), c), (.42, 1, .85), f), slerp3(slerp3((.4, .45, -.7), (.55, -.35, .95), c), (.0, 1.0, .62 + .02 * j), f))
        s.feet(p, (.01, -.15 * f + .03 * c, .06 * math.sin(math.pi * np.clip((t - .48) / .2, 0, 1))), (-.01, .10 * f + .03 * c, 0), (-10 * c, 26 * f)); return s._x(p, "lunge", t)
    def die(s, t):
        """The last note: a hand to the brow, the other arm out, a slow half turn, and it folds up and lies down on its side."""
        g = key(t, (0, 0.), (.25, 1.), (.42, .8), (.62, 0.)); tr = key(t, (.10, 0.), (.55, 1.)); sk = key(t, (.24, 0.), (.52, 1.)); f = key(t, (.40, 0.), (.74, 1.), e=lambda u: u ** 1.8 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .74) / .14, 0, 1)); q = key(t, (.70, 0.), (.94, 1.))
        zs = 1 - .26 * sk + .06 * f; wd = 1 + .14 * sk - .08 * f; lay = 78 * f - 5 * b; W = R(0, lay, 0) @ R(0, 0, 62 * tr); th = .160 * H * wd
        p = {"root": (W, np.array([-.16 * f * H, .03 * H * g, th * math.sin(math.radians(max(lay, 0))) ** 1.2 - (330 - 330 * zs) * math.cos(math.radians(lay))])), "body": (R(-13 * g + 16 * sk * (1 - f) + 18 * f, -6 * g, 0), np.zeros(3), (wd, wd, zs))}
        dz = lambda z: (z - 330) * (zs - 1)
        p["head"] = (R(-26 * g + 14 * f, 12 * g - 20 * f + 5 * b, 10 * g), np.array([0, -10 * f, dz(690)]))
        up = {"r": (slerp3((.8, .15, -.6), (.75, .30, .60), g), slerp3((.4, .4, -.8), (-.55, .45, .75), g)), "l": (slerp3((.8, .15, -.6), (1, -.20, .30), g), slerp3((.4, .4, -.8), (.9, -.10, .55), g))}
        for sd, h in (("l", 1), ("r", -1)):
            late = key(t, (.40 if sd == "l" else .60, 0.), (.70 if sd == "l" else .88, 1.)); a, fo = up[sd]; s.arm(p, sd, slerp3(a, (.10, .45, .95) if sd == "l" else (.45, .85, .10), late), slerp3(fo, (-.25, .40, 1) if sd == "l" else (.05, 1, .05), late)); p["arm_" + sd] = (p["arm_" + sd], np.array([0, 0, dz(612)])); p["hem_" + sd] = (R(-20 * f), np.array([0, 0, dz(470)]), (wd, wd, zs))
            p["leg_" + sd] = (R(24 * f + 10 * sk * h, 0, 0), np.array([0, -10 * f, (330 - 330 * zs) * (1 - f)]), (1, 1, 1 - .25 * sk))
        return p
def clips(rig):
    sp = [dict(bone="hem_l", tip=(20, 0, -330), k=60, c=7, g=300, wind=.5, max=22), dict(bone="hem_r", tip=(-20, 0, -330), k=60, c=7, g=300, wind=.5, max=22)]
    def push(p, n, t):
        if n in ("walk", "sway", "stomp", "bang", "pull"):
            G, T, _, _ = rig.solve(p)
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-f[1], -f[2])); p["hem_" + sd] = R(-a * .35)
        if n == "walk": p["head"] = p["head"] @ R(-6 + 3 * S(2 * TAU * t), 7 * S(TAU * t + .5), 0)      # sings as it goes
    m = Singer(rig, H, stride=.50, foot=(70, 0, 0), hand=(.40, -.12, -.90), springs=sp, lift=.035, lean=6, extra=push, swing=.38, squash=.5, slide=.35, wide=.7, aw=.35); m.grow = 1.3; m.thick = .13
    c, x = m.all(1.6 / 2 * H); b = c["die"]; c["die"] = (rig.bake(26, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, sp, fps=24), 2); x["deep"] = .55; return c, x
