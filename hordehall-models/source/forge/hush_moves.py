from crowdmoves import *
H = 640
def slerpm(a, b, t):
    from scipy.spatial.transform import Rotation as Q; d = Q.from_matrix(a.T @ b).as_rotvec(); return a @ Q.from_rotvec(d * t).as_matrix()
class Hush(Two):
    def sway(s, t):
        """Slinks: hips one way, hood the other, one finger ticking high over its head like a metronome, the point of the hood cracking after it."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        late = C(a - .55); p = s.base(z=-.045 * dip, x=.035 * side, lean=3 + 2 * dip, roll=-9 * side, yaw=9 * side, sq=.06 * dip); p["head"] = R(-7 + 9 * dip, 23 * side, 7 * side); p["tip"] = R(-10 + 14 * dip, 40 * C(a - 1.2), 0)
        aw, s.aw = s.aw, .3; s.arm(p, "r", (.70, .05, 1), (.10 - .75 * late, .05, 1)); s.aw = aw; s.arm(p, "l", (1.0, -.05, -.15 + .20 * side), (.75, .35, .55 + .35 * C(a - .9)))
        tl, tr = max(0, -C(a)), max(0, C(a)); g0 = s.grow; s.grow = 1.6; s.feet(p, (.01, 0, .035 * tr ** 2), (-.01, 0, .035 * tl ** 2), (10 * tr, 10 * tl), (10, -10)); s._x(p, "sway", t); s.grow = g0; return p
    def shh(s, p, k=1.0, w=0.0):
        """The right hand: one finger up in front of the bound mouth."""
        G, T, _, _ = s.rig.solve({b: v for b, v in p.items() if b not in ("arm_r", "fore_r")}); h = s.i["head"]; m = T[h] + G[h] @ (np.array([-6 + 40 * w, -186, 352.]) - s.at[h]); reach(s.rig, p, "arm_r", "fore_r", np.array([-188., -74, 88]), m, (-.55, -.45, -1))
    def walk(s, t):
        """Creeps after you: rocks over the foot that carries it and sinks a little on it, the bandaged feet kick out from under the torn hem, and hem and hood follow a moment late."""
        p = Two.walk(s, t); a = TAU * t; p["body"] = (R(12 + 3 * C(2 * a - .3), 9 * S(a + .15), 15 * C(a)), np.array([0, 0, 10 * C(2 * a + .4) - 6])); p["head"] = R(-12 + 7 * C(2 * a - 1.2), -13 * S(a - .55), -15 * C(a - .3))
        p["hem"] = R(-12 * C(2 * a - 1.0), 17 * S(a - 1.05), -20 * C(a - .7)); k = -C(a - .15); fw = .70 * k; s.arm(p, "l", (.75, S(fw) + .05, -C(fw) * .7), (.45, S(fw + .55), -C(fw + .55) * .8))
        k = -k; fw = .42 * k; s.arm(p, "r", (.80, .30 + S(fw), -.45), (-.20, .55 + .55 * k, 1)); s.feet_(p, t); return p
    def feet_(s, p, t):
        """The body turned after the feet were set, so they are set again."""
        D = s.D / s.H; duty = .56
        def step(u):
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, 10 * ease((k - .75) / .25)
            k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .35 + .65 * ease5(k))), .070 * math.sin(math.pi * k ** .8) ** 1.2, 16 * (1 - ease(k / .4)) - 8 * ease((k - .55) / .3) * (1 - ease((k - .85) / .15))
        l, r = step(t), step(t + .5); s.feet(p, (0, -l[0], l[1]), (0, -r[0], r[1]), (l[2], r[2]))
    def _x(s, p, n, t):
        a = TAU * t      # the hem follows whatever the body does
        q = {"sway": (0, 13 * C(4 * a - .7), 0), "pull": (6 * C(2 * a * 2), 0, -12 * C(a * 1)), "stomp": (7 * C(4 * a), 0, 0), "bang": (-10 * snap(t * 2, .22), 0, 0), "star": (8 * C(4 * a), 0, 0), "stun": (4 * S(2 * a), 3 * S(a), 0)}.get(n)
        if q: p["hem"] = R(*q)
        return Two._x(s, p, n, t)
    def lunge(s, t):
        """Finger to its lips, sinking back into the cloak; then it is on him, both hands clapped round his face. A shake, and it draws off."""
        c = key(t, (0, 0.), (.36, 1.), (.46, 1.10), (.56, 0.)); f = key(t, (.45, 0.), (.60, 1.14), (.69, .94), (.78, 1.), (.84, .98), (1, .30)); w = key(t, (.60, 0.), (.66, 1.), (.86, 0.)) * math.sin(t * 95)
        p = s.base(z=-.125 * c + .070 * f, y=.13 * c - .30 * f, lean=-12 * c + 40 * f, yaw=14 * c + 4 * w, sq=.36 * c - .18 * f); p["head"] = (R(14 * c - 38 * f, 4 * w, -12 * c + 5 * w), np.array([0, 0, -52 * c + 12 * f]), (1 + .07 * c, 1 + .07 * c + .10 * f, 1 - .12 * c + .06 * f)); p["tip"] = R(-30 * c + 40 * f - 10 * w, 24 * c - 20 * f); p["hem"] = (R(16 * c - 30 * f), np.zeros(3), (1 + .16 * c, 1 + .16 * c, 1 - .22 * c))
        s.arm(p, "l", slerp3(slerp3((.8, .1, -.6), (.95, -.75, .25), c), (.55, 1, .85), f), slerp3(slerp3((.4, .4, -.8), (.6, -.4, .95), c), (-.35, 1, .75), f)); up, fo = (.55, 1, .85), (-.35, 1, .75)
        s.arm(p, "r", up, fo) if f > .02 else s.shh(p)
        if .02 < f < .98: q = {b: v for b, v in p.items()}; s.shh(q); k = ease(min(1, f)); p["arm_r"] = slerpm(q["arm_r"], p["arm_r"], k); p["fore_r"] = slerpm(q["fore_r"], p["fore_r"], k)
        g0 = s.grow; s.grow = 1 + .30 * min(1, c) + .55 * max(0, min(1, f)); s.reach_(p); s.grow = g0
        h = math.sin(math.pi * np.clip((t - .42) / .20, 0, 1)); s.feet(p, (.01, -.16 * f + .03 * c, .07 * h), (-.01, .08 * f + .03 * c, .05 * h), (-10 * c, 28 * min(1, f))); return p
    def die(s, t):
        """Finger to its lips, once round, and there is nobody in the cloak: it drops empty, and the hood comes down last."""
        sh = key(t, (0, 0.), (.12, 1.), (.46, 1.), (.58, .0)); sp = key(t, (.10, 0.), (.52, 1.), e=lambda u: u * u * (3 - 2 * u)); k = key(t, (.44, 0.), (.70, 1.), e=lambda u: u ** 1.8 if u > 0 else 0); h = key(t, (.54, 0.), (.80, 1.), e=lambda u: u ** 2 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .70) / .14, 0, 1)); bh = math.sin(math.pi * np.clip((t - .80) / .12, 0, 1)); q = key(t, (.80, 0.), (1, 1.)); fl = math.sin(math.pi * np.clip((t - .10) / .44, 0, 1)); g = fl * (1 - k)
        z = 1 - .82 * k + .05 * b; wd = 1 + .22 * k + .06 * b + .04 * g; bt = -(110 - 46) * (1 - z) - 14 * k
        p = {"root": (R(0, 0, 360 * sp), np.zeros(3)), "body": (R(4 * g, 0, 0), np.array([0, 0, bt]), (wd, wd, z)), "hem": (R(0), np.array([0, 0, (236 - 110) * (z - 1)]), (wd * (1 + .16 * g), wd * (1 + .16 * g), z))}
        hz = 1 - .34 * h - .08 * q + .08 * bh; hw = 1 - .10 * h + .05 * bh; top = 300 * (1 - h) + 92 * h + 22 * bh + 10 * g; p["head"] = (R(-10 * g + 112 * h - 6 * bh, 10 * h, 20 * h), np.array([0, -60 * h, top - 300 - bt]), (hw, hw * (1 - .34 * h - .06 * q), hz)); p["tip"] = (R(20 * g + 26 * h, 30 * h + 16 * bh), np.zeros(3), (1, 1, 1 - .15 * h)); p["knot"] = (R(-30 * h, 30 * g), np.zeros(3), (1, 1, 1 - .3 * h))      # face down, the point toward you
        s.arm(p, "l", slerp3((.8, .2, -.4), (1, .2, .15), g), slerp3((.6, .4, -.6), (1, .1, .25), g)); s.arm(p, "r", (.8, .3, -.3), (.9, .4, -.2))
        if sh > .02: r = {n: v for n, v in p.items()}; s.shh(r); p["arm_r"] = slerpm(p["arm_r"], r["arm_r"], sh); p["fore_r"] = slerpm(p["fore_r"], r["fore_r"], sh)
        for sd, o in (("l", 1), ("r", -1)): m = 1 - .55 * k; p["arm_" + sd] = (p["arm_" + sd], np.array([20 * o * k, 0, 46 + (270 - 46) * z - 270 - bt]), (1, 1, m)); p["leg_" + sd] = (R(0, 0, 10 * o * k), np.array([0, 0, -44 * k]), (1 - .2 * k, 1 - .3 * k, 1 - .78 * k))
        return p
def clips(rig):
    sp = [dict(bone="tip", tip=(110, -30, -10), k=70, c=5, g=120, wind=.8, max=48), dict(bone="knot", tip=(40, 40, -110), k=80, c=5.5, g=200, wind=.8, max=46, stop=(1, 1, 0))]
    m = Hush(rig, H, stride=.42, foot=(56, 0, 0), hand=(.62, -.34, -.70), springs=sp, lift=.030, lean=6, aw=1.0, swing=.8); m.grow = 1.4; m.thick = .15; c, x = m.all()
    c["die"] = (rig.bake(28, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(18, m.lunge, False, [], fps=24), 2); return c, x
