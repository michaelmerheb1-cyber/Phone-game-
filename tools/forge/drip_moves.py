from crowdmoves import *
H = 690
class Drip(Two):
    def sway(s, t):
        """A drop on legs: the bell goes first, the water in it slops after, bulging to the side it runs to, and the curl is thrown over last."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        l1, l2 = C(a - .3), C(a - 1.1); e = 1 - l1 * l1; p = s.base(z=-.040 * dip, x=-.015 * side, lean=1 + 2 * dip, roll=11 * side, yaw=6 * side, sq=.05 * dip); p["head"] = (R(-5 + 6 * dip, 19 * l1, 0), np.array([16 * l1, 0, -8 * abs(l1)]), (1.09 - .15 * e, 1 + .05 * dip, .93 + .16 * e)); p["curl"] = R(0, 42 * l2, 0)
        aw, s.aw = s.aw, .75
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.85 + .25 * g * l1, .05, 1.1), (.30 + .55 * g * l2, .05, 1))
        s.aw = aw
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.02, 0, .045 * tr ** 2), (-.02, 0, .045 * tl ** 2), (12 * tr, 12 * tl), (12, -12)); return s._x(p, "sway", t)
    def lunge(s, t):
        """Sinks and swells like a wave drawing back, then breaks forward over him."""
        c = key(t, (0, 0.), (.40, 1.), (.50, 1.06), (.62, 0.)); f = key(t, (.48, 0.), (.66, 1.), (.84, 1.), (1, .8))
        p = s.base(z=-.055 * c + .045 * f, y=.085 * c - .24 * f, lean=-26 * c + 46 * f, sq=.16 * c - .10 * f); p["head"] = (R(-16 * c - 18 * f), np.zeros(3), (1 + .16 * c - .10 * f, 1 + .10 * c + .24 * f, 1 - .20 * c + .02 * f)); p["curl"] = R(-30 * c + 46 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.8, .2, -.5), (.95, -.60, .40), c), (.40, 1, .75), f), slerp3(slerp3((.5, .4, -.7), (.55, -.45, .95), c), (.05, 1.0, .55), f))
        s.feet(p, (.01, -.16 * f + .02 * c, .05 * math.sin(math.pi * np.clip((t - .46) / .2, 0, 1))), (-.01, .10 * f + .02 * c, 0), (-6 * c, 30 * f)); return p
    def die(s, t):
        """Swells for a moment, then bursts flat: a puddle with the little bell sunk in it."""
        w = key(t, (0, 0.), (.12, 1.), (.20, 0.)); k = key(t, (.12, 0.), (.40, 1.), e=lambda u: u ** 1.8 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .40) / .20, 0, 1)) * (1 - .3 * t); q = key(t, (.42, 0.), (1, 1.))
        hz = 1 + .16 * w - .90 * k + .10 * b - .035 * q; hx = 1 + .12 * w + .62 * k + .22 * q - .10 * b; bz = 1 + .06 * w - .80 * k + .12 * b - .08 * q; bx = 1 + .06 * w + .30 * k + .12 * q
        hd = 12 + (280 - 255) * 0 - (280 + (0)) ; lift = -(110 - 46) * bz + 110 - 46      # the bell's rim stays on the floor
        p = {"root": np.eye(3), "body": (R(-10 * w * (1 - k)), np.array([0, 0, (-34 * k - (76 - 76 * bz)) if k else 0.]), (bx, bx, bz)), "head": (R(-8 * w, 0, 10 * k), np.array([0, -14 * k, (-(280 - 110) + (34 + 76 - 76 * bz) - 80 + 14) * k + 26 * w + 60 * b * .3]), (hx, hx, hz))}
        zt = (552 - 280) * hz - (552 - 280); p["curl"] = (R(30 * k, 0, 0), np.array([20 * k, -40 * k, zt]), (hx, hx, max(.12, hz)))
        for sd, g in (("l", 1), ("r", -1)):
            s.arm(p, sd, slerp3((.8, .2, .4 * w - .5), (1, .30, -.10), k), slerp3((.5, .4, .4 * w - .7), (1, .5, -.02), k)); p["arm_" + sd] = (p["arm_" + sd], np.array([44 * g * k, 0, -128 * k]), (1 + .2 * k, 1 + .2 * k, 1 - .45 * k)); p["leg_" + sd] = (R(0, 0, 16 * g * k), np.array([26 * g * k, -20 * k, -66 * k]), (1 + .4 * k, 1 + .4 * k, 1 - .84 * k))
        return p
def clips(rig):
    sp = [dict(bone="curl", tip=(40, 0, 90), k=150, c=8, g=0, wind=.6, max=34)]
    def slosh(p, n, t):      # the water in the head answers every step and beat, without leaving the floor
        if n == "walk":      # little steps: the whole drop tips forward and back with each one, never up, never sideways, and the curl comes late
            a = 2 * TAU * t; p["body"] = (R(5 + 8 * C(a - .3), 0, 6 * C(TAU * t)), np.zeros(3), (1, 1, 1)); p["root"] = (np.eye(3), np.array([0, 0, -.016 * H])); p["head"] = R(-3 + 5 * C(a - 1.3)); p["curl"] = R(16 * C(a - .3 - TAU / 4))
        k = {"walk": .035 * C(2 * TAU * t - .9), "pull": .06 * snap(t * 2 % 1, .26) - .02, "sway": .05 * snap(t * 4, .30) - .02, "bang": .07 * snap(t * 2, .22) - .02, "stomp": .04 * C(4 * TAU * t), "star": .05 * C(4 * TAU * t), "stun": .04 * S(2 * TAU * t)}.get(n, 0)
        if n == "stomp":      # the bell hides most of the leg
            for sd in "lr": q = p["leg_" + sd]; p["leg_" + sd] = (q[0], q[1] * [1, .5, .35], q[2])
        if k and not isinstance(p["head"], tuple): p["head"] = (p["head"], np.zeros(3), (1 + .6 * k, 1 + .6 * k, 1 - k))
    m = Drip(rig, H, stride=.62, foot=(56, -6, 0), hand=(.62, -.14, -.77), springs=sp, lift=.06, lean=5, aw=1.0, extra=slosh); m.grow = 1.5; m.thick = .15
    c, x = m.all(); c["die"] = (rig.bake(24, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(18, m.lunge, False, [], fps=24), 2); return c, x
