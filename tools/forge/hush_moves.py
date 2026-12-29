from crowdmoves import *
H = 640
def slerpm(a, b, t):
    from scipy.spatial.transform import Rotation as Q; d = Q.from_matrix(a.T @ b).as_rotvec(); return a @ Q.from_rotvec(d * t).as_matrix()
class Hush(Two):
    def shh(s, p, k=1.0, w=0.0):
        """The right hand: one finger up in front of the bound mouth."""
        G, T, _, _ = s.rig.solve({b: v for b, v in p.items() if b not in ("arm_r", "fore_r")}); h = s.i["head"]; m = T[h] + G[h] @ (np.array([-6 + 40 * w, -186, 352.]) - s.at[h]); reach(s.rig, p, "arm_r", "fore_r", np.array([-188., -74, 88]), m, (-.55, -.45, -1))
    def _x(s, p, n, t):
        if n == "walk": s.shh(p, 1, .05 * S(TAU * t)); q = p["head"]; p["head"] = q @ R(0, 5 * S(TAU * t))
        if n in ("stun",): pass
        return p
    def lunge(s, t):
        """Shrinks into its cloak with the finger up, then leaps out of it with both hands for his face."""
        c = key(t, (0, 0.), (.38, 1.), (.50, 1.08), (.60, 0.)); f = key(t, (.48, 0.), (.64, 1.), (.84, 1.), (1, .85))
        p = s.base(z=-.05 * c + .05 * f, y=.08 * c - .26 * f, lean=-16 * c + 42 * f, sq=.20 * c - .16 * f); p["head"] = (R(14 * c - 34 * f, 0, 0), np.array([0, 0, -34 * c + 10 * f]), (1 + .06 * c, 1 + .06 * c + .10 * f, 1 - .10 * c + .06 * f)); p["tip"] = R(-26 * c + 40 * f)
        s.arm(p, "l", slerp3(slerp3((.8, .2, -.6), (.9, -.5, .1), c), (.40, 1, .55), f), slerp3(slerp3((.4, .5, -.7), (.5, .2, .9), c), (.0, 1, .6), f)); s.arm(p, "r", (.40, 1, .55), (.0, 1, .6)) if f > .02 else s.shh(p)
        if .02 < f < .98: q = {b: v for b, v in p.items()}; s.shh(q); p["arm_r"] = slerpm(q["arm_r"], p["arm_r"], f); p["fore_r"] = slerpm(q["fore_r"], p["fore_r"], f)
        s.feet(p, (.01, -.15 * f + .02 * c, .07 * math.sin(math.pi * np.clip((t - .46) / .22, 0, 1))), (-.01, .10 * f + .02 * c, .05 * math.sin(math.pi * np.clip((t - .46) / .22, 0, 1))), (-8 * c, 30 * f)); return p
    def die(s, t):
        """Nobody was in there: a last shudder, the light goes, and the cloak drops flat with the hood on top."""
        g = key(t, (0, 0.), (.10, 1.), (.24, .3)); k = key(t, (.16, 0.), (.52, 1.), e=lambda u: u ** 1.9 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .52) / .18, 0, 1)) * (1 - .4 * t); q = key(t, (.56, 0.), (.92, 1.)); w = S(t * 46) * g * (1 - k)
        z = 1 - .80 * k + .06 * b; wd = 1 + .20 * k + .10 * q - .03 * b; bz = 110 - (110 - 48) * 1.0 * z - 48 + 46      # the hem stays on the floor
        p = {"root": (np.eye(3), np.array([.012 * w, .01 * g, 0]) * s.H), "body": (R(-8 * g * (1 - k), 5 * w, 16 * k), np.array([0, 0, -(110 - 46) * (1 - z) - 14 * k]), (wd, wd, z))}
        hz = 1 - .52 * k - .16 * q + .08 * b; top = 46 + (300 - 46) * z; p["head"] = (R(-18 * g * (1 - k) + 24 * k + 12 * q, 9 * k + 8 * q, 10 * k), np.array([0, -10 * k - 26 * q, top - 300 + (110 - 46) * (1 - z) + 14 * k - 14 * k - 16 * q]), (1 + .16 * k + .10 * q, 1 + .16 * k + .10 * q, hz)); p["tip"] = (R(-34 * g + 60 * k + 20 * q, 20 * k), np.array([0, 0, (556 - 300) * (hz - 1)]), (1, 1, 1 - .35 * k)); p["knot"] = (R(0, 0, 0), np.array([10 * k, 0, 0]), (1, 1, 1 - .4 * k))
        for sd, h in (("l", 1), ("r", -1)):
            s.arm(p, sd, slerp3((.8, .3, -.2), (1, .4, -.10), k), slerp3((.3, .7, .3), (.9, .7, -.06), k)); p["arm_" + sd] = (p["arm_" + sd], np.array([22 * h * k, 0, 46 + (270 - 46) * z - 270 + (110 - 46) * (1 - z) - 4 * k]), (1, 1, 1 - .45 * k)); p["leg_" + sd] = (R(0, 0, 10 * h * k), np.array([0, 0, -40 * k]), (1 - .1 * k, 1 - .2 * k, 1 - .72 * k))
        return p
def clips(rig):
    sp = [dict(bone="tip", tip=(-14, 100, 40), k=120, c=7, g=0, wind=.5, max=36), dict(bone="knot", tip=(24, 34, -90), k=90, c=6, g=200, wind=.6, max=40, stop=(1, 1, 0))]
    m = Hush(rig, H, stride=.42, foot=(56, 0, 0), hand=(.62, -.34, -.70), springs=sp, lift=.030, lean=6, aw=1.0, swing=.8); m.grow = 1.4; m.thick = .15; c, x = m.all()
    c["die"] = (rig.bake(24, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(18, m.lunge, False, [], fps=24), 2); return c, x
