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
        """The scream: a long breath bent far back, arms flung wide and the mouth growing, then head, arms and all are thrown at him and stay there, shaking."""
        c = key(t, (0, 0.), (.40, 1.), (.50, 1.08), (.62, 0.)); f = key(t, (.50, 0.), (.64, 1.12), (.72, .96), (.88, 1.), (1, .70)); j = max(0, min(1, f)) * math.sin(t * 75) * (1 - ease((t - .8) / .2))
        p = s.base(z=-.030 * c - .040 * f, y=.095 * c - .23 * f, lean=-31 * c + 38 * f, roll=1.5 * j, sq=-.10 * c + .05 * f); q = 1 + .06 * c + .14 * f; p["head"] = (R(-34 * c - 44 * f + 2.5 * j, 0, 0), np.zeros(3), (q, q, q)); m = .25 * c + .85 * f + .06 * j; p["maw"] = (R(0), np.array([0, -4 * f, 0]), (1 + .55 * m, 1 + .2 * m, 1 + 1.05 * m))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.8, .15, -.6), (1, -.50, .42), c), (.95, .85, .38), f), slerp3(slerp3((.4, .45, -.7), (.75, -.65, .75), c), (.62, 1.0, .75 + .05 * j), f))
        g0 = s.grow; s.grow = 1 + .15 * min(1, c) + .35 * max(0, min(1, f)); s.reach_(p); s.grow = g0
        s.feet(p, (.02, -.17 * f + .04 * c, .07 * math.sin(math.pi * np.clip((t - .46) / .18, 0, 1))), (-.02, .11 * f + .04 * c, 0), (-12 * c, 28 * max(0, min(1, f)))); return s._x(p, "lunge", t)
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
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-f[1], -f[2])); p["hem_" + sd] = R(-a * (.85 if n == "walk" else .35))
        if n == "walk":      # sings as it goes: the body rolls over each step, the head swings after it, a note on every heel
            a = TAU * t; b = p["body"]; p["body"] = (b[0] @ R(0, 5 * S(a + .15), 5 * C(a)),) + tuple(b[1:]); p["head"] = p["head"] @ R(-7 + 6 * S(2 * a - .4), 11 * S(a - .7), 0); o = max(0, C(2 * a - .6)); p["maw"] = (R(0), np.zeros(3), (1 + .12 * o, 1, 1 + .40 * o))
        elif n in ("sway", "stomp", "bang", "pull", "star"): o = max(0, C(TAU * 4 * t - .4)); p["maw"] = (R(0), np.zeros(3), (1 + .15 * o, 1, 1 + .45 * o))
    m = Singer(rig, H, stride=.66, foot=(70, 0, 0), hand=(.40, -.12, -.90), springs=sp, lift=.065, lean=8, extra=push, swing=.85, squash=.5, slide=.35, wide=.7, aw=.35); m.grow = 1.3; m.thick = .13
    c, x = m.all(1.6 / 2 * H); b = c["die"]; c["die"] = (rig.bake(26, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, sp, fps=24), 2); x["deep"] = .55; return c, x
