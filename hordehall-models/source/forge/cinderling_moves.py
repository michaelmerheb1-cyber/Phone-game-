from crowdmoves import *
import gait18 as g8
class Imp(Two):
    def walk(s, t):
        """Eager little stomps: head first, knees up, both fists pumping, its flame blown back a beat behind."""
        a = TAU * t; p, f = g8.gait(s, t, duty=.50, lift=.082, heel=-10, toe=26, bend=.75, low=.020, dip=.015, shift=.018, hip=(4, 9), sho=(6, 17), lean=12, nod=3.5, sq=.045)
        for sd, g in (("l", -1), ("r", 1)): q = g * C(a - .30); s.arm(p, sd, (.72, .10 + .95 * q, -.40 - .12 * abs(q)), (.26, .80 + .45 * q, .34 + .80 * q))
        p["flame"] = R(-13 + 7 * C(2 * a - 2.6), -9 * S(a - .9), 0); p["tip"] = R(-16 + 10 * C(2 * a - 3.4), -14 * S(a - 1.5), 0); s.feet(p, *f, (5, -5)); return p
    def sway(s, t):
        """Four beats. The hips kick out one way while the head and both fists snap over the other way; the higher fist stabs on the beat."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.4 * C(a)) / math.tanh(2.4); dip = snap(b, .26); late = math.tanh(2.0 * C(a - .55)) / math.tanh(2.0)
        p = s.base(z=-.058 * dip, x=-.062 * side, lean=3 + 3 * dip, roll=23 * side, yaw=-13 * side, sq=.10 * dip); p["head"] = R(-11 + 13 * dip, -15 * side + 5 * late, 12 * side)
        for sd, g in (("l", 1), ("r", -1)): k = .5 + .5 * side * g; s.arm(p, sd, (.62 - .14 * k, .04 + .10 * (1 - k), 1.0 - .30 * (1 - k)), slerp3((.62, .30, .72), (.02, .02, 1.15), k * (1 - .35 * dip)))
        p["flame"] = R(8 * dip, -20 * late, 0); p["tip"] = R(14 * dip, -30 * (2 * late - side), 0)
        tl, tr = max(0, -C(a)), max(0, C(a)); Two.feet(s, p, (.016, -.01, .055 * tl ** 2), (-.016, -.01, .055 * tr ** 2), (22 * tl, 22 * tr), (14, -14)); return s._x(p, "sway", t)
    def lunge(s, t):
        """Runs in with both fists drawn back behind its head, bends further, hangs there, then slams them down past itself, sinks in and shakes it off."""
        c = key(t, (0, 0.), (.26, .92), (.50, 1.12), (.58, 0.)); f = g8.strike(t); hang = ease((t - .30) / .1) * (t < .505); over = math.sin(math.pi * np.clip((t - .605) / .17, 0, 1)); up = key(t, (.78, 0.), (1, 1.)); f1 = f * (1 - .45 * up); sh = math.sin((t - .80) / .20 * TAU * 1.5) * math.sin(math.pi * np.clip((t - .80) / .20, 0, 1)) if t > .8 else 0; tr = .7 * math.sin(t * 90) * hang
        l, r, pt, cyc = g8.under(s, t, 1.24, stride=.76, duty=.50, lift=.075, pull=.17); a = TAU * cyc; go = 1 - ease((t - .44) / .1)
        p = s.base(z=-.050 * c - .055 * f1 - .030 * over - .012 * go * C(2 * a - 1.15), y=.060 * c - .13 * f * (1 - .75 * up), lean=-23 * c + 52 * f1 + 8 * over, yaw=tr + 9 * sh + 7 * go * C(a), roll=5 * sh + 4 * go * S(a), sq=.11 * c + .13 * over); p["head"] = R(-4 * c - 32 * f1 + 12 * over, 0, -16 * sh - 6 * go * C(a))
        fa = g8.strike(t, .49, .615); cu = key(t, (0, 0.), (.26, .92), (.49, 1.))
        for sd in "lr": s.arm(p, sd, g8.arc3(slerp3((.72, .10, -.45), (.62, -.30, .80), cu), (.40, .55, .95), (.34, 1., -.26 - .12 * over + .20 * up), fa), g8.arc3(slerp3((.30, .80, .25), (.10, -.50, 1.), cu), (.05, .75, 1.0), (.04, .85, -.66 - .10 * over + .60 * up), fa))
        s.feet(p, l, r, pt, (4, -4)); g0 = s.grow; s.grow = 1 + .62 * min(1, max(c, f1)); s.reach_(p); s.grow = g0; return p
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
