"""The ice lancer: a drilled knight. The lance goes where the move wants it, his hands hold on to it."""
from crowdmoves import *
import gait18 as g8
LX, LY, HZ, BREAK = -204.4, -164., 420.8, 364.7; H = 857; HOLD = np.array([LX, LY, HZ]); LEFT = np.array([179, -19, 254.]); PV = np.array([LX, LY, BREAK])
def mixR(a, b, k):
    from scipy.spatial.transform import Rotation as Ro; r = Ro.from_matrix(a.T @ b).as_rotvec(); return a @ Ro.from_rotvec(r * k).as_matrix()
class Lancer(Two):
    def parade(u, D, duty, lift, heel, toe, bend):
        """The straight leg goes up in front, hangs there, and is stamped down."""
        u %= 1
        if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, heel * (1 - ease(k / .12)) + toe * ease((k - .82) / .18)
        k = (u - duty) / (1 - duty); e = ease(k / .74) * 1.10 - .10 * ease((k - .74) / .26); return D * duty * (-.5 + e), lift * (ease(k / .62) * (1 - ease((k - .80) / .20) ** 1.3)), toe * (1 - ease(k / .35)) + heel * ease((k - .35) / .30)
    parade = staticmethod(parade)
    CANE = .52      # the lance comes down with the right foot
    def walk(s, t):
        """Parade march: bolt upright, straight legs stamped down, the free arm swinging stiff and high, the lance set on the floor at every second step."""
        a = TAU * t; p, f = g8.gait(s, t, duty=.60, lift=.085, heel=-15, toe=18, low=.010, dip=.010, shift=.012, hip=(3, 9), sho=(3, 10), lean=-2, nod=1.5, sq=.0, keep=.95, steps=s.parade); f1 = f
        p["head"] = R(-3 + 2 * C(2 * a - 2.0), 0, -6 * C(a - .25)); q = -C(a - .22); s.arm(p, "l", (.24, .10 + .80 * q, -.85 + .25 * max(0, q)), (.06, .16 + 1.0 * q, -.85 + .55 * max(0, q))); s.feet(p, *f1); return s._x(p, "walk", t)
    def cane(s, p, w, t):
        """The butt of the lance: down with the right foot, stays where it stands while he walks past it, then is carried forward."""
        D = s.D / s.H; duty = .60; u = (t - s.CANE + .02) % 1
        if u < duty: k = u / duty; y, z = -D * duty * (.5 - k), 0
        else: k = (u - duty) / (1 - duty); y, z = -D * duty * (-.5 + ease5(k)), .075 * math.sin(math.pi * k)
        a = math.degrees(math.asin(np.clip(y * s.H * .80 / HZ, -.6, .6))); W = R(a, 1.5 * S(TAU * t)); hand = w(HOLD, .35); butt = W @ np.array([0, 0, -HZ]); hand[2] = -butt[2] + z * s.H; s.give(p, hand, W)
    def sway(s, t):
        """On parade: he keeps upright, the lance is thrust at the roof on every beat, the free fist answers it, and his shoulders turn left and right."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        p = s.base(z=-.028 * dip, x=.02 * side, lean=-3 + 4 * dip, roll=7 * side, yaw=17 * side, sq=.02 * dip); p["head"] = R(-7 + 7 * dip, 3 * side, -9 * side); k = .5 + .5 * side; s.arm(p, "l", slerp3((.85, .15, .35), (.50, .10, 1), 1 - dip), slerp3((.15, .55, 1), (.05, .05, 1), 1 - dip))
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.010, -.03 * tl, .045 * tl ** 2), (-.010, -.03 * tr, .045 * tr ** 2), (12 * tl, 12 * tr), (10, -10)); return s._x(p, "sway", t)
    def give(s, p, at, W, grip=HZ, left=None, hint=(-1, .5, -.55), lhint=(1, .2, -.6), take=1.0):
        """Right hand to `at` (world), lance through it turned by W, held at height `grip` of the shaft. left = how far up the shaft the other hand holds."""
        E, _ = reach(s.rig, p, "arm_r", "fore_r", HOLD, at, hint); carry(s.rig, p, "lance", np.array([LX, LY, grip]), E, W)
        if left is not None and take > 0:      # take: 0 the free hand hangs, 1 it holds the shaft
            G, T, _, _ = s.rig.solve(p); i = s.i["fore_l"]; free = T[i] + G[i] @ (LEFT - s.at[i]); a = T[s.i["arm_l"]]; q = E + W @ np.array([0, 0, left]); g = free * (1 - take) + q * take + np.array([40., -70, 0]) * math.sin(math.pi * take); reach(s.rig, p, "arm_l", "fore_l", LEFT, g, lhint)
    def body0(s, p): G, T, _, _ = s.rig.solve({k: v for k, v in p.items() if k in ("root", "body")}); return lambda x, k=1.0: T[1] + (mixR(np.eye(3), G[1], k)) @ (np.array(x, float) - s.at[1])
    def cloth(s, p):
        G, _, _, _ = s.rig.solve(p); B = G[1]; a = b = 0
        for sd in "lr": f = B.T @ G[s.i["leg_" + sd]] @ np.array([0, 0, -1.]); q = math.degrees(math.atan2(-f[1], -f[2])); a, b = max(a, q), min(b, q); p["tass_" + sd] = R(-q * .45, 0, 0)
        p["tass_f"] = R(-min(a, 80) * .80); p["tass_b"] = R(-max(b, -60) * .30)
    def _x(s, p, n, t):
        b = t * 4; w = s.body0(p); up = np.array([0, 0, 1.])
        if n == "walk": s.cane(p, w, t)
        elif n == "sway": k = math.tanh(2.2 * C(math.pi * b)) / .976; d = snap(b, .3); s.give(p, w((-215, -110, 690 - 175 * d), .8), R(4, 13 * k, 0), 405, hint=(-1, .3, -.3))      # thrust up between the beats, pulled down on them
        elif n == "pull": q = snap(t * 2 % 1, .24); s.give(p, w((-205, -140, 440 + 170 * (1 - q)), .6), R(2, 6 * (1 if t < .5 else -1) * (1 - q)), 405)
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; s.give(p, w((-210, -120 - 10 * o, 470 + 175 * o), .8), R(-4 - 4 * o, -12 * o), 405)
        elif n == "bang": q = b / 2 % 1; d = snap(q, .16); s.give(p, w((LX, LY - 10, 0), 0) * [1, 1, 0] + np.array([0, 0, HZ + 90 * (1 - d)]), R(4 * d, 0), HZ)      # the butt comes down on every beat
        elif n == "stomp": a = 720 * t; s.give(p, w((-130, -235, 480), .3), R(0, a, 0), 430, hint=(-1, .2, -.8))      # twirls it before him
        elif n in ("lunge", "run"):
            if n == "run": c, f, l = 1, 0, 1
            else: l = key(t, (0, 0.), (.28, 1.), (1, 1.)); c = key(t, (.05, 0.), (.34, .92), (.51, 1.14), (.60, 0.)); f = g8.strike(t) * key(t, (.90, 1.), (1, .8)); rec = math.sin(math.pi * np.clip((t - .605) / .20, 0, 1))
            a = w((-185 + 14 * f, -45 + 95 * c - 215 * f + (34 * rec if n == "lunge" else 0), 372 + 40 * c + 22 * f), .8); W0, W1 = R(3), R(90 - 5 * c + 2 * f, 0, 0); W1 = R(z=(7 if n == "run" else -30 * min(1, c) + 52 * f)) @ W1; g = HZ * (1 - l) + (370 - 60 * f) * l; at = w(HOLD, .6) * (1 - l) + a * l + [0, 0, (3 * S(2 * TAU * t) if n == "run" else 0)]
            s.give(p, at, mixR(W0, W1, l), g, 175 - 30 * f, hint=(-1, -.5, .2), lhint=(1, .3, -.8), take=1 if n == "run" else ease((t - .02) / .30))
            if n == "lunge" and l <= .5: pass
        elif n == "die":
            f = key(t, (.10, 0.), (.40, 1.)); sl = key(t, (.46, 0.), (.80, 1.)); at0 = w(HOLD, .5); at = np.array([-140, -205 - 25 * sl, 335 - 50 * sl]) * f + at0 * (1 - f); zg = 335 * f + HZ * (1 - f)
            s.give(p, at, R(6 * f + 10 * sl, 7 * f - 3 * sl), zg - 6 * f, -45 + 30 * sl, lhint=(1, .3, -.5), take=ease((t - .16) / .34))
            br = np.clip((t - .30) / .40, 0, 1); G, T, _, _ = s.rig.solve(p); L, tp = s.i["lance"], s.i["tip"]
            if br > 0:      # it snaps, and the blade goes over sideways and rings on the floor
                P0 = T[tp]; k = br ** 1.7; b2 = math.sin(math.pi * np.clip((t - .70) / .14, 0, 1)); W = mixR(G[L], R(82, 0, 58), k) if 0 else R(0, -92 * k + 7 * b2, 0) @ mixR(G[L], np.eye(3), k); Pw = P0 * (1 - k) + np.array([-210, -190, 26 + 16 * b2]) * k; p["tip"] = (G[L].T @ W, G[L].T @ (Pw - T[L]) - (s.at[tp] - s.at[L]))
        elif n == "rise": k = ease5(min(1, t / .72)); s.give(p, w(HOLD, .4), R(6 * (1 - k)))
        elif n == "stun": s.give(p, np.array([LX + 20, LY - 20, 402 + 0 * t]), R(5 + 2 * C(TAU * t), 4 * S(TAU * t)), 405)
        else: s.give(p, w(HOLD, .5), R(3))
        s.cloth(p); return p
    def run(s, t):
        """The charge: low, lance levelled, short hard strides."""
        D = s.D / s.H * 2.2; duty = .25      # nine metres a second: long bounds, not a blur of feet
        def step(u):
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, 26 * ease((k - .55) / .45)
            k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .3 + .7 * ease5(k))), .085 * math.sin(math.pi * k ** .75) ** 1.1, 40 * (1 - ease(k / .6)) - 14 * ease((k - .6) / .4)
        fl, hl, pl = step(t); fr, hr, pr = step(t + .5); a = TAU * t; p = s.base(z=-.040 - .012 * C(2 * a - .9), y=.02, lean=24 + 2 * C(2 * a), roll=2.5 * S(a), yaw=-20 + 4 * C(a)); p["head"] = R(-20, 0, 18); s.feet(p, (0, -fl, hl), (0, -fr, hr), (pl, pr)); return s._x(p, "run", t)
    def lunge(s, t):
        """Marches in, levels the lance, coils side-on and hangs there, then runs it through; it stops dead and his whole body runs up behind it."""
        c = key(t, (0, 0.), (.34, .92), (.51, 1.14), (.60, 0.)); f = g8.strike(t) * key(t, (.90, 1.), (1, .85)); over = math.sin(math.pi * np.clip((t - .605) / .18, 0, 1)); l, r, pt, cyc = g8.under(s, t, 2.24, stride=.58, duty=.60, lift=.055, heel=-14, toe=20, hold=.84, pull=.0); a = TAU * cyc; go = 1 - ease((t - .44) / .1)
        p = s.base(z=-.045 * c - .075 * f - .018 * over - .008 * go * C(2 * a - 1.15), y=.045 * c - .13 * f - .02 * over, lean=-5 * c + 28 * f + 6 * over, yaw=-46 * c - 16 * f + 4 * over, roll=-4 * c + 3 * go * S(a)); p["head"] = R(4 * c - 24 * f + 8 * over, 0, 42 * c + 15 * f); s.armrest(p, "l", .3 * c)
        k = f; s.feet(p, (l[0] + .02 * k, l[1] - .06 * k, l[2]), (r[0] - .03 * max(c, k) * 1.0, r[1] + .02 * k, r[2]), (pt[0], pt[1] + 10 * k), (0, -24 * min(1, c) - 12 * f)); return s._x(p, "lunge", t)
    def die(s, t):
        """The lance breaks under him. He goes down on both knees and hangs on what is left of it."""
        h = key(t, (0, 0.), (.09, 1.), (.24, 0.)); kn = key(t, (.12, 0.), (.40, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .40) / .16, 0, 1)); b3 = math.sin(math.pi * np.clip((t - .82) / .13, 0, 1)); sl = key(t, (.46, 0.), (.80, 1.), (1, 1.06))
        p = s.base(z=-.150 * kn - .008 * sl + .012 * b, y=.03 * h - .03 * kn - .035 * sl, lean=-15 * h + 8 * kn + 26 * sl - 3 * b, roll=5 * h - 7 * sl, yaw=-8 * h + 6 * sl); p["head"] = R(-20 * h + 14 * kn + 22 * sl + 8 * b + 9 * b3, 5 * h, 8 * sl); s.armrest(p, "l", .4 * h)
        s.feet(p, (.03 * kn, .165 * kn - .01, -.015 * kn), (-.03 * kn, .175 * kn + .05 * h, -.015 * kn), (152 * kn, 152 * kn), (6 * kn, -6 * kn)); return s._x(p, "die", t)
    def all(s, speed=None):
        d, x = super().all(speed); d["run"] = (s.rig.bake(18, s.run, True, s.sp, speed=3.0 * s.H, fps=30), 2); d["die"] = (s.rig.bake(28, s.die, False, s.sp, fps=26), 2); d["lunge"] = (s.rig.bake(20, s.lunge, False, s.sp, fps=22), 2); x["deep"] = .12; return d, x
def clips(rig):
    sp = [dict(bone="tass_" + q, tip=t, k=170, c=13, g=60, wind=.12, max=26) for q, t in (("f", (0, -20, -160)), ("b", (0, 20, -160)), ("l", (40, 0, -110)), ("r", (-40, 0, -110)))]
    m = Lancer(rig, H, stride=.58, hand=(.17, -.14, -1), springs=sp, lift=.05, lean=2.5, heavy=.1, swing=.6, wide=.8); return m.all(1.6 / 2.0 * H)
