from crowdmoves import *
class Imp(Two):
    def lunge(s, t):
        """Crouches deep with both fists behind its back, hangs there, then jumps at him fists first."""
        c = key(t, (0, 0.), (.34, 1.), (.50, 1.08), (.60, 0.)); f = key(t, (.50, 0.), (.68, 1.), (.86, 1.), (1, .85)); j = math.sin(math.pi * np.clip((t - .50) / .26, 0, 1))
        p = s.base(z=-.105 * c + .02 * f + .10 * j, y=.07 * c - .24 * f, lean=-20 * c + 48 * f, sq=.20 * c - .10 * f); p["head"] = R(-4 * c - 34 * f, 0, 0)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.8, .2, -.6), (.85, -.35, .80), c), (.30, 1.0, .30), f), slerp3(slerp3((.4, .5, -.6), (.55, -.50, 1.0), c), (.02, 1.0, .05), f))
        s.feet(p, (.015, -.19 * f + .02 * c, .10 * j), (-.015, .06 * f + .02 * c, .09 * j), (-12 * f, 36 * f)); return p
    def die(s, t):
        """The flame is blown out, it looks up at the smoke, topples on its face and the head rolls to one side."""
        o = key(t, (.04, 0.), (.20, 1.)); up = key(t, (0, 0.), (.16, 1.), (.34, 0.)); k = key(t, (.26, 0.), (.58, 1.), e=lambda u: u ** 1.9 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .58) / .20, 0, 1)); H = s.H; r = key(t, (.60, 0.), (.95, 1.))
        p = {"root": (R(80 * k - 7 * b, 0, 10 * k), np.array([0, -.12 * k, .155 * k ** 1.3 + .02 * b]) * H), "body": (R(-13 * up + 6 * k), np.zeros(3), (1 + .05 * b, 1 + .05 * b, 1 - .05 * b)), "head": R(-20 * up - 4 * k + 10 * b, 0, 34 * r)}
        q = 1 - o; g = 1 + .7 * math.sin(math.pi * min(1, o)) * (1 - o); p["flame"] = (np.eye(3), np.array([0, 0, -6. * o]), (max(.02, q * g), max(.02, q * g), max(.02, q))); p["tip"] = (np.eye(3), np.array([0, 0, -97 * (1 - max(.02, q))]), (max(.02, q), max(.02, q), max(.02, q)))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.8, .2, -.6), (.95, .3, .25), up), (.85, .45, .65), k), slerp3(slerp3((.4, .5, -.6), (.6, .5, .5), up), (.6, .25, .95), k)); p["leg_" + sd] = R(14 * k + 16 * b, 0, 6 * g * k)
        return p
def clips(rig):
    fire = [dict(bone="flame", tip=(0, 0, 90), k=210, c=13, g=0, wind=.9, max=26), dict(bone="tip", tip=(0, 0, 80), k=150, c=10, g=0, wind=1.4, max=40)]
    m = Imp(rig, 716, stride=.66, foot=(72, 0, 0), hand=(.45, -.10, -.75), springs=fire, lift=.045, lean=6, aw=.55); m.grow = 1.7; m.thick = .15
    c, x = m.all(); c["die"] = (rig.bake(24, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(18, m.lunge, False, fire, fps=24), 2); return c, x
