from crowdmoves import *
import gait18 as g8
FT = {"leg_l": "hoof_l", "leg_r": "hoof_r", "back_l": "heel_l", "back_r": "heel_r"}
class Ram(Four):
    """Hooves have a joint of their own and stay flat on the floor; the head carries a ton of iron, so everything starts from the horn."""
    up = 0.0          # 1 in the dances: chest and snout held clear of the floor also on the low beat, or his face sinks between his hooves in the game's view
    def b0(s, z=0, x=0, y=0, lean=0, roll=0, yaw=0, sq=0): return Four.b0(s, z + .050 * s.up, x, y, lean - 7 * s.up, roll, yaw, sq)
    def set(s, p, sh, pit={}, ride=0.0, flat=1.0):
        if s.up: p["head"] = p["head"] @ R(-10 * s.up)
        Four.set(s, p, sh, pit)
        for b in s.legs: s.sole(p, b, pit.get(b, 0), flat)
    def sole(s, p, b, pitch, flat=1.0):
        W, t, q = p[b]; h = s.i[FT[b]]; v = s.at[h] - s.at[s.i[b]]; p[FT[b]] = (W.T @ R(pitch) if flat else np.eye(3), v * np.asarray(q) - v)
    def ride(s, p, b, bend=0.0, hoof=0.0, tuck=1.0):
        """This leg hangs from the body instead of standing."""
        G, T, _, _ = s.rig.solve({n: v for n, v in p.items() if n in ("root", "body")}); B = s.i["body"]; k = s.i[b]; hip = T[B] + G[B] @ (s.at[k] - s.at[B]); W = G[B] @ R(bend); g = G[0]; p[b] = (g.T @ W, g.T @ (hip - T[0]) - (s.at[k] - s.at[0]), (1, 1, tuck)); v = s.at[s.i[FT[b]]] - s.at[k]; p[FT[b]] = (R(hoof), v * [1, 1, tuck] - v)
    def _blend(s, p, a, k):
        """k = 1 rides, 0 stands: used to lift the front end off the floor without a jump in the picture."""
        for n in a:
            for m in (n, FT[n]):
                A, B = p[m], a[n][m]; q = [np.asarray(x, float) for x in (A[1], B[1])]; from scipy.spatial.transform import Rotation as Ro, Slerp
                W = Slerp([0, 1], Ro.from_matrix(np.array([A[0], B[0]])))(k).as_matrix(); sa = np.asarray(A[2] if len(A) > 2 else (1, 1, 1), float); sb = np.asarray(B[2] if len(B) > 2 else (1, 1, 1), float); p[m] = (W, q[0] * (1 - k) + q[1] * k, tuple(sa * (1 - k) + sb * k)) if len(A) > 2 or len(B) > 2 else (W, q[0] * (1 - k) + q[1] * k)
    def rear(s, p, o, l=(-30, 40), r=(-46, 55)):
        a = {}
        for b, (be, ho) in (("leg_l", l), ("leg_r", r)): z = dict(p); s.ride(z, b, be, ho, .90); a[b] = {b: z[b], FT[b]: z[FT[b]]}
        s._blend(p, a, ease(o))
    def walk(s, t, run=False):
        if not run:      # a bull's walk: each front leg takes the weight with a drop of that shoulder, the low head swings away late, the hindquarters roll the other way
            D = s.D / s.H; duty = .66; ph = {"back_l": 0, "leg_l": .24, "back_r": .5, "leg_r": .74}; sh, pt = {}, {}
            for b, o in ph.items():
                u = (t + o) % 1; fr = b.startswith("leg")
                if u < duty: k = u / duty; sh[b] = (0, -D * duty * (.5 - k), 0); pt[b] = -5 * (1 - ease(k / .12)) + 17 * ease((k - .74) / .26)
                else: k = (u - duty) / (1 - duty); sh[b] = (0, -D * duty * (-.5 + (k * .30 + .70 * ease5(k))), (.185 if fr else .080) * math.sin(math.pi * k ** .75) ** 1.1); pt[b] = 17 * (1 - ease(k / .35)) + (34 if fr else 10) * math.sin(math.pi * np.clip(k / .8, 0, 1)) - 5 * ease((k - .7) / .3)
            a = TAU * (t + .24); w = S(a + .1); p = s.b0(z=.050 - .013 * C(2 * a - 1.3), x=.026 * w, y=.03, lean=-8.0 + 2.6 * C(2 * a - 1.3), roll=6 * w, yaw=6 * C(a - .2), sq=.025 * C(2 * a - 1.3))
            p["head"] = R(-4 + 4 * C(2 * a - 2.4), -4 * w - 5 * S(a - .9), -5 * C(a - .2) - 7 * C(a - 1.1)); p["tail"] = R(6 * C(2 * a - 2), 0, 26 * S(a - 1.2)); s.set(p, sh, pt); return p
        # the charge: a heavy gallop, head down, horn first
        D = s.D / s.H * 2.2; duty = .25; ph = {"back_l": 0, "back_r": .10, "leg_l": .46, "leg_r": .56}; sh, pt = {}, {}
        for b, o in ph.items():
            u = (t + o) % 1
            if u < duty: k = u / duty; sh[b] = (0, -D * duty * (.5 - k), 0); pt[b] = 11 * ease((k - .65) / .35)
            else: k = (u - duty) / (1 - duty); sh[b] = (0, -D * duty * (-.5 + (k * .35 + .65 * ease5(k))), .115 * math.sin(math.pi * k ** .85)); pt[b] = 11 * (1 - ease(k / .35)) - 9 * ease((k - .5) / .4) + 9 * ease((k - .86) / .14)
        a = TAU * (t + .06); p = s.b0(z=.045 + .018 * S(a), y=-.02, lean=-5 + 5.0 * C(a), roll=1.6 * S(a), sq=.03 * C(a)); p["head"] = R(-5 - 4.5 * C(a - .5), 0, 2 * S(a)); p["tail"] = R(-34 + 14 * C(a)); s.set(p, sh, pt); return p
    def star(s, t):
        """Rears up on every beat and lands with its whole weight."""
        b = t * 4; q = b % 1; o = math.sin(math.pi * q) ** .85; g = -1 if int(b) % 2 else 1; lo = 1 - o; a = -27 * o; p = s.b0(z=.115 * o - .03 * lo, y=.03 * o, lean=a, roll=4 * o * g, yaw=5 * g * o, sq=.05 * lo); p["head"] = R(14 * lo + 9 * o, 0, -6 * g * o); p["tail"] = R(-10 - 26 * o)
        s.set(p, {"back_l": (.01, 0, 0), "back_r": (-.01, 0, 0)}); s.rear(p, min(1, o * 1.6), *(((-34, 44), (-58, 66)) if g > 0 else ((-58, 66), (-34, 44)))); return p
    def bang(s, t):
        """Nods from the neck and the knees; the snout stops well above the stones."""
        b = t * 2; q = b % 1; d = snap(q, .22); m = S(math.pi * b); p = s.b0(z=-.035 * d, lean=-5 + 8 * d, yaw=5 * m, sq=.04 * d); p["head"] = R(-10 + 18 * d, 0, 9 * m); p["tail"] = R(10 - 26 * d); s.set(p, {}); return p
    def pull(s, t):
        """Two beats: leans its whole weight over one side with the far front hoof lifted, then the other, in step with the crowd's pull."""
        b = t * 2; q = b % 1; k = (2 * ease(q / .24) - 1) * (-1 if b < 1 else 1); g = 1 if k > 0 else -1; up = abs(k) ** 2 * (.55 + .45 * (1 - q)); d = snap(q, .2)
        p = s.b0(z=.01 * up - .03 * d, x=.045 * k, lean=-6 * up + 4 * d, roll=9 * k, yaw=8 * k, sq=.05 * d); p["head"] = R(-10 * up + 10 * d, 6 * k, 8 * k); p["tail"] = R(0, 0, -20 * k)
        h = "leg_r" if g > 0 else "leg_l"; s.set(p, {h: (0, -.07 * up, .20 * up)}, {h: -14 * up}); return p
    def stomp(s, t):
        """Four beats: one hoof after the other comes down, always left then right, so the body rocks with everyone else's."""
        b = t * 4; q = b % 1; up = math.sin(math.pi * min(1, q / .9)) if q < .9 else 0; o = ("leg_l", "back_r", "back_l", "leg_r")[int(b) % 4]; g = 1 if o.endswith("l") else -1; f = 1 if o.startswith("leg") else -1
        p = s.b0(z=-.025 * (1 - up), x=-.045 * g * up, lean=-5 * f * up, roll=-7 * g * up, sq=.05 * (1 - up)); p["head"] = R(-8 + 14 * (1 - up), 0, 8 * g * up); p["tail"] = R(0, 0, 16 * g * up)
        s.set(p, {o: (0, -.05 * up * (f > 0), .19 * up)}, {o: -12 * up}); return p
    def sway(s, t):
        """Heaves its front end up a little to one side, swings the horns across at the top, drops, and heaves to the other."""
        b = t * 4; a = math.pi * b; q = b % 1; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); o = math.sin(math.pi * q) ** .85; lo = 1 - o; p = s.b0(z=.050 * o - .035 * lo, x=.055 * side, y=.015 * o, lean=-13 * o + 2 * lo, roll=8 * side, yaw=8 * side, sq=.05 * lo); p["head"] = R(9 * lo - 8 * o, 13 * C(a - .5), 24 * C(a - .5)); p["tail"] = R(-16 * o, 0, -34 * C(a - .9))
        s.set(p, {"back_l": (.01, 0, 0), "back_r": (-.01, 0, 0)}); s.rear(p, min(1, o * 1.5), (-16, 26), (-22, 32)); return p
    def lunge(s, t):
        """The charge: sinks back on its haunches, horn aimed at the floor, one hoof tearing at it; then everything goes forward at once and the horn comes up through you."""
        c = key(t, (0, 0.), (.28, .94), (.50, 1.16), (.59, 0.)); f = g8.strike(t, .50, .61) * key(t, (.72, 1.), (1, .86)); hook = key(t, (.56, 0.), (.68, 1.12), (.78, .92), (1, .55)); paw = math.sin(TAU * np.clip(t / .42, 0, 1) * 2 - 1.2) * (1 if .05 < t < .42 else 0) * ease(t / .1) * (1 - ease((t - .34) / .08)); sk = c * math.sin(t * 95) * .4
        p = s.b0(z=-.045 * c - .01 * f, y=.17 * c - .30 * f, lean=8 * c - 10 * f * (1 - hook) - 13 * hook, roll=sk, yaw=-4 * c, sq=.09 * c - .03 * f); p["head"] = R((21 * c + 16 * f * (1 - hook) - 26 * hook) * s.hr, 0, -6 * c * (1 - f)); p["tail"] = R(-52 * c - 20 * f, 0, 10 * sk)
        s.set(p, {"leg_l": (.02 * c, .06 * c - .34 * f, .06 * math.sin(math.pi * np.clip((t - .49) / .13, 0, 1))), "leg_r": (-.02 * c, (.05 + .08 * paw) * c - .28 * f, max(0, -paw) * .05 * c + .04 * math.sin(math.pi * np.clip((t - .50) / .13, 0, 1))), "back_l": (.02 * c, .03 * c - .04 * f, 0), "back_r": (-.02 * c, .02 * c - .12 * f, 0)}, {"leg_r": 16 * max(0, -paw) * c, "back_l": 14 * f, "back_r": 18 * f}); return p
    def die(s, t):
        """The front legs go first: it ploughs down on its horn, rolls onto its side, settles, and the fire in its eyes goes out."""
        kn = key(t, (0, 0.), (.06, .12), (.26, 1.)); k = key(t, (.22, 0.), (.60, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .60) / .16, 0, 1)); b2 = math.sin(math.pi * np.clip((t - .76) / .12, 0, 1)); H = s.H; dn = kn * (1 - k); an = 76 * k - 8 * b - 3 * b2; wob = S(t * 60) * (1 - t) * 1.2
        w = .43; p = {"root": (R(0, an, 10 * k), np.array([.30 * k, -.10 * kn, w * math.sin(math.radians(min(an, 90))) + .034 * k + .02 * b + .012 * b2]) * H), "body": (R(12 * dn - 3 * k, 0, 0), np.array([0, -.03 * dn, -.06 * dn]) * H, (1 + .03 * b, 1, 1 - .05 * dn - .03 * b)), "head": R(5 * dn + key(t, (.3, 0.), (.60, -10.), (.74, 6.), (1, 3.)), -31 * k - 5 * b2, 14 * k - 10 * b), "tail": R(key(t, (0, 0.), (.4, 40.), (.8, 0.), (1, -20.)), 0, 34 * k)}
        for n, o, q in (("leg_l", .03, 1), ("leg_r", .0, -1), ("back_l", .06, 1), ("back_r", .09, -1)):
            u = t - o; fr = n.startswith("leg"); z = key(u, (0, 0.), (.20, 1.), (.44, .5), (.60, 1.), (.72, .35), (.86, .55), (1, .25)); p[n] = (R((-34 if fr else 22) * dn * (1 if fr else .3) + (30 if q > 0 else -24) * z * k), np.array([0, 0, .06 * dn * fr]) * H, (1, 1, 1 - .26 * dn * fr)); p[FT[n]] = R((34 if fr else -18) * z * max(dn, k))
        off = key(t, (.62, 0.), (.70, .7), (.74, .2), (.86, 1.)); p["eyes"] = (np.eye(3), np.array([0, 26 * off, 0]), (1, 1, max(.04, 1 - off))); return p
    def rise(s, t):
        p = Four.rise(s, t); k = ease((t - .30) / .30); p["eyes"] = (np.eye(3), np.array([0, 22 * (1 - k), 0]), (1, 1, max(.05, k))); return p
def clips(rig):
    f = {"leg_l": (130, -124, 0), "leg_r": (-130, -124, 0), "back_l": (110, 176, 0), "back_r": (-110, 176, 0)}; m = Ram(rig, 460, .72, f, heavy=.8, lift=.085); m.L = 300; m.hr = .74
    def held(f):
        def g(t):
            m.up = 1.0
            try: return f(t)
            finally: m.up = 0.0
        return g
    for n in ("sway", "star", "bang", "pull", "stomp"): setattr(m, n, held(getattr(m, n)))
    c, e = m.all(1.9 / 1.8 * 460); return c, {**e, "deep": .0, "run_stride": 1.27}      # the ground one bound of the gallop really covers; the measure cannot see it, its hooves touch down too briefly
