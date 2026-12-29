from crowdmoves import *
class Sprout(Two):
    """Light and springy: the bud nods after the body, the leaf arms flap."""
    def sway(s, t):
        """Throws its two leaves up together round the bud on every beat, bending at the knees, the point of the bud whipping from side to side."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        cl = math.exp(-((((b + .5) % 1) - .5) / .25) ** 2); p = s.base(z=-.055 * cl, x=.02 * side, lean=2 + 5 * cl, roll=9 * side, yaw=-9 * side, sq=.09 * cl - .03); p["head"] = R(-6 + 9 * cl, 8 * side, 0); p["tip"] = R(6 * cl, 24 * C(a - .7), 0)
        aw, s.aw = s.aw, 0      # up past the bud, not round it
        for sd in "lr": s.arm(p, sd, slerp3((1.0, -.05, .15), (.62, -.10, 1), cl), slerp3((1.0, -.05, .30), (-.10, -.10, 1), cl))
        s.aw = aw; g0 = s.grow; s.grow = 2.05; s.reach_(p); s.grow = g0; tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.03, 0, .035 * tl ** 2), (-.03, 0, .035 * tr ** 2), (12 * tl, 12 * tr), (16, -16)); return p
    def _x(s, p, n, t):
        if n == "walk": a = TAU * t; p["arm_l"] = p["arm_l"] @ R(0, -10 * S(2 * a), 0); p["arm_r"] = p["arm_r"] @ R(0, 10 * S(2 * a), 0)
        return p
    def lunge(s, t):
        """Winds its leaves right round behind it, crouches, then its whole face comes at you, the point of the bud whipping over, while both leaves clap shut."""
        c = key(t, (0, 0.), (.42, 1.), (.52, 1.08), (.64, 0.)); f = key(t, (.50, 0.), (.66, 1.), (.82, .95), (1, .85)); q = np.clip((t - .48) / .20, 0, 1); hop = math.sin(math.pi * q)
        p = s.base(z=-.095 * c + .045 * hop - .02 * f, y=.07 * c - .24 * f, lean=-24 * c + 24 * f, sq=.20 * c - .14 * hop + .06 * f); p["head"] = (R(-24 * c - 20 * f), np.array([0, -.03 * f * s.H, 0]), (1 + .16 * f, 1 + .16 * f, 1 + .10 * f)); p["tip"] = R(-30 * c + 44 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.95, .1, -.2), (.70, -.85, .55), c), (.45, 1.0, .25), f), slerp3(slerp3((.95, .1, -.3), (.45, -.8, .9), c), (-.30, 1.0, .15), f))
        s.feet(p, (.01, -.17 * f + .03 * c, .10 * hop), (-.01, .05 * f + .03 * c, .05 * hop), (-10 * hop, 30 * f)); return p
    def die(s, t):
        """Shivers, wilts: the bud sags and pulls it over, the leaves drop, it folds into a small heap."""
        H = s.H; sh = math.sin(t * 70) * key(t, (0, 0.), (.06, 1.), (.22, 0.)); w = key(t, (.08, 0.), (.40, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); d = key(t, (.30, 0.), (.62, 1.), e=lambda u: u ** 1.8 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .62) / .16, 0, 1))
        p = {"root": (np.eye(3), np.zeros(3)), "body": (R(-8 * (1 - w) * min(1, t * 12) + 10 * w + 24 * d, 3 * sh + 12 * w, 8 * d), np.array([0, -.05 * d, -.045 * w - .065 * d + .012 * b]) * H, (1 + .10 * d, 1 + .10 * d, 1 - .24 * d)), "head": (R(26 * w + 27 * d - 5 * b, 16 * w + 16 * d + 2 * sh, 0), np.zeros(3), (1 + .05 * d + .04 * b, 1 + .05 * d + .04 * b, 1 - .16 * d)), "tip": R(34 * w - 26 * d + 8 * b, 14 * w, 0)}
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3((.95, .1, .35 - .6 * w), (.85, .30 + .2 * g, .35), d), slerp3((.8, .1, .3 - 1.4 * w), (.80, .55 * (g > 0), .30), d))
        for sd, g in (("l", 1), ("r", -1)): p["leg_" + sd] = (R(-20 * w - 46 * d, 0, 26 * g * d), np.array([g * .05 * d, .02 * d, -.03 * w - .05 * d]) * H, (1, 1, 1 - .25 * w))
        return p
def clips(rig):
    sp = [dict(bone="tip", tip=(0, 0, 130), k=150, c=9, g=0, wind=.5, max=30), dict(bone="fore_l", tip=(120, 0, -40), k=170, c=11, g=0, wind=.2, max=26), dict(bone="fore_r", tip=(-120, 0, -40), k=170, c=11, g=0, wind=.2, max=26)]
    m = Sprout(rig, 640, stride=.56, foot=(66, -8, 0), hand=(.92, -.12, -.25), springs=sp, lift=.055, lean=6, aw=.75); m.grow = 1.45; c, e = m.all()
    c["lunge"] = (rig.bake(16, m.lunge, False, (), fps=22), 2); c["die"] = (rig.bake(24, m.die, False, (), fps=24), 2); return c, e
