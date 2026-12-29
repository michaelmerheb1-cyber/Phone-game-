from crowdmoves import *
class Imp(Two):
    def walk(s, t):
        """A determined little march, straight at you: head first, elbows pumping, shoulders against the hips."""
        p = Two.walk(s, t); a = TAU * t; p["root"] = (np.eye(3), np.array([.014 * S(a + .15), 0, -.018 - .010 * C(2 * a - .5)]) * s.H); p["body"] = (R(11 + 2 * C(2 * a - .3), 4 * S(a + .15), 15 * C(a)), np.zeros(3), (1 + .012 * C(2 * a - .5), 1 + .012 * C(2 * a - .5), 1 - .024 * C(2 * a - .5)))
        p["head"] = R(-9 + 5 * C(2 * a - 1.1), -5 * S(a - .2), -13 * C(a)); fl, fr = s.last
        for sd, g in (("l", -1), ("r", 1)): q = g * C(a - .12); s.arm(p, sd, (.72, .10 + .85 * q, -.42 - .10 * abs(q)), (.30, .80 + .45 * q, .28 + .62 * q))
        Two.feet(s, p, fl[0], fl[1], fr); return p
    def feet(s, p, l, r, pit=(0, 0), yaw=(0, 0)): s.last = ((l, r), pit); Two.feet(s, p, l, r, pit, yaw)      # remembered, so the march can lean the body and still land on them
    def sway(s, t):
        """Four beats. The hips kick out one way while the head and both fists snap over the other way; the higher fist stabs on the beat."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.4 * C(a)) / math.tanh(2.4); dip = snap(b, .26); late = math.tanh(2.0 * C(a - .55)) / math.tanh(2.0)
        p = s.base(z=-.058 * dip, x=-.062 * side, lean=3 + 3 * dip, roll=23 * side, yaw=-13 * side, sq=.10 * dip); p["head"] = R(-11 + 13 * dip, -15 * side + 5 * late, 12 * side)
        for sd, g in (("l", 1), ("r", -1)): k = .5 + .5 * side * g; s.arm(p, sd, (.62 - .14 * k, .04 + .10 * (1 - k), 1.0 - .30 * (1 - k)), slerp3((.62, .30, .72), (.02, .02, 1.15), k * (1 - .35 * dip)))
        p["flame"] = R(8 * dip, -20 * late, 0); p["tip"] = R(14 * dip, -30 * (2 * late - side), 0)
        tl, tr = max(0, -C(a)), max(0, C(a)); Two.feet(s, p, (.016, -.01, .055 * tl ** 2), (-.016, -.01, .055 * tr ** 2), (22 * tl, 22 * tr), (14, -14)); return s._x(p, "sway", t)
    def lunge(s, t):
        """Bends right back with both fists behind its head, holds it, then slams them down past him; hangs over them and shakes itself off."""
        c = key(t, (0, 0.), (.30, 1.), (.48, 1.10), (.60, 0.)); f = key(t, (.48, 0.), (.63, 1.), e=lambda u: ease(max(0., min(1., u))) if 0 < u < 1 else float(u >= 1)); over = math.sin(math.pi * np.clip((t - .62) / .16, 0, 1)); up = key(t, (.76, 0.), (1, 1.)); f1 = f * (1 - .42 * up); sh = math.sin((t - .80) / .20 * TAU * 1.5) * math.sin(math.pi * np.clip((t - .80) / .20, 0, 1)) if t > .8 else 0; j = math.sin(math.pi * np.clip((t - .47) / .19, 0, 1)); tr = .5 * math.sin(t * 90) * np.clip((t - .32) / .06, 0, 1) * (t < .49)
        p = s.base(z=-.085 * c - .035 * f1 - .02 * over + .035 * j, y=.085 * c - .23 * f + .03 * up, lean=-25 * c + 50 * f1 + 7 * over, yaw=tr + 9 * sh, roll=5 * sh, sq=.13 * c - .12 * j + .10 * over); p["head"] = R(-9 * c - 30 * f1 + 9 * over, 0, -16 * sh)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.72, .10, -.45), (.62, -.30, .80), c), (.34, 1., -.22 + .15 * up), f), slerp3(slerp3((.30, .80, .25), (.10, -.42, 1.), c), (.04, .85, -.62 + .55 * up), f))
        Two.feet(s, p, (.015, -.20 * f + .02 * c, .075 * j), (-.015, .07 * f + .03 * c, 0), (-10 * c - 6 * f, 10 * c + 34 * f1)); g0 = s.grow; s.grow = 1 + .62 * min(1, max(c, f1)); s.reach_(p); s.grow = g0; return p
    def put(s, p, n, W, at, k):
        """Bone n leaves the body: k = 0 where it hangs, 1 turned W with its joint at a place in the world."""
        i = s.i[n]; q = s.rig.par[i]; G, T, _, _ = s.rig.solve({b: v for b, v in p.items() if b != n}); o = p.get(n, np.eye(3)); o = o if isinstance(o, tuple) else (o, np.zeros(3)); W0 = G[q] @ o[0]; P0 = T[q] + G[q] @ (s.at[i] - s.at[q] + o[1]); W1 = mix_(W0, W, k); P1 = P0 * (1 - k) + np.asarray(at, float) * k; p[n] = (G[q].T @ W1, G[q].T @ (P1 - T[q]) - (s.at[i] - s.at[q]), *o[2:])
    def die(s, t):
        """Staggers back, jolts as the cracks open, and falls apart: the head rolls off the heap and its flame goes out last."""
        H = s.H; st = key(t, (0, 0.), (.22, 1.)); jo = sum(math.exp(-((t - q) / .022) ** 2) * g for q, g in ((.15, 1), (.25, -1), (.34, 1.2))); fall = lambda a, d: float(np.clip((t - a) / d, 0, 1)) ** 1.9; k = fall(.36, .20); hd = fall(.38, .24); r = ease((t - .62) / .30); b = math.sin(math.pi * np.clip((t - .60) / .14, 0, 1))
        step = math.sin(math.pi * np.clip(t / .20, 0, 1)); p = s.base(z=-.02 * st, y=.13 * st, lean=-20 * st + 9 * abs(jo), roll=9 * jo, yaw=12 * jo, sq=-.10 * abs(jo)); p["head"] = R(-16 * st + 14 * abs(jo), -8 * jo, 0)
        up = st * (1 - k)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3((.72, .10, -.45), (1, .15, .45 + .25 * jo * g), up), slerp3((.30, .80, .25), (.9, .35, .85), up))
        Two.feet(s, p, (.02, .16 * st, .05 * step), (-.03, .04 * st, 0), (0, 0), (12 * st, -12 * st))
        if k > 0:
            y = .13 * H; s.put(p, "body", R(-62, 6, -14), (0, y + 30, 92), k)
            s.put(p, "head", R(22, 26 * r, 48 * r), (26 + 34 * r, y - 120 - 60 * r, 34 + 26 * b), hd)
            for sd, g, a in (("l", 1, .40), ("r", -1, .44)):
                e = fall(a, .17); s.put(p, "arm_" + sd, R(0, 0, 50 * g) @ R(0, 38 * g, 0), (g * 150, y - 40 - 24 * g, 58), e); s.put(p, "leg_" + sd, R(-78, 0, 26 * g), (g * 122, y + 30 + 40 * (g < 0), 50), fall(a - .02, .16))
        q = 1 - ease((t - .72) / .26); fl = 1 + .30 * abs(jo) + .22 * math.sin(t * 70) * (1 - q) * q * 4; z = max(.02, q); p["flame"] = (R(-22 * hd), np.array([0, 0, -6. * (1 - z)]), (max(.02, z * fl),) * 3); p["tip"] = (R(0), np.array([0, 0, -97 * (1 - z)]), (z, z, z)); return p
def mix_(a, b, k):
    from scipy.spatial.transform import Rotation as Ro; q = Ro.from_matrix(a); return a if k <= 0 else (q * Ro.from_rotvec((q.inv() * Ro.from_matrix(b)).as_rotvec() * k)).as_matrix()
def clips(rig):
    fire = [dict(bone="flame", tip=(0, 0, 90), k=170, c=11, g=0, wind=.9, max=34), dict(bone="tip", tip=(0, 0, 80), k=105, c=7.5, g=0, wind=1.4, max=52)]
    m = Imp(rig, 716, stride=.76, foot=(72, 0, 0), hand=(.45, -.10, -.75), springs=fire, lift=.055, lean=6, aw=.55); m.grow = 1.7; m.thick = .15
    c, x = m.all(); c["die"] = (rig.bake(24, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, fire, fps=24), 2); return c, x
