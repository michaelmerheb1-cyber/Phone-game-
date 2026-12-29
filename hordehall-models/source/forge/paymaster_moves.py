"""The Paymaster: a heavy box that swings coin arms like springs and flings its own door open to boast."""
from crowdmoves import *
from scipy.spatial.transform import Rotation as Ro, Slerp
FAR = -700.
CH = ("arm_", "ar2_", "ar3_", "hand_"); H = 556
def shut(q, a=.16):
    """Open between the beats, bangs shut on each and rattles once."""
    q = q % 1; return math.sin(math.pi * min(1, (q - a) / (1 - a))) ** .8 if q > a else .13 * math.sin(math.pi * q / a)
class Pay(Boss):
    def arm(s, p, sd, up, fo=None, twist=0):
        """The arm is a chain: its first part goes where `up` says, its end where `fo` says, the coins between curve over."""
        fo = up if fo is None else fo
        if sd == "r" and s.op > 0: k = s.op; up = (up[0] + (max(.92, up[0]) - up[0]) * k, up[1] + (min(-.22, up[1]) - up[1]) * k, up[2]); fo = (fo[0] + (max(-.05, fo[0]) - fo[0]) * k, fo[1] + (min(-.12, fo[1]) - fo[1]) * k, fo[2])      # the door swings open on this side: the arm stays behind it
        g = 1 if sd == "l" else -1; w = lambda d: np.array([d[0] * g, -d[1], d[2]], float); at = [s.at[s.i[b + sd]] for b in CH]; end = at[3] + np.array([g * .02, -.42, -1.]) * 60; at = at + [end]; W0 = np.eye(3); a, b = w(up), w(fo)
        if unit(a) @ unit(b) < -.9: b = b + np.array([g * .4, -.4, 0])
        for k in range(4): ru = unit(at[k + 1] - at[k]); W = align(W0 @ ru, slerp3(unit(a), unit(b), ease(k / 3) * .4 + k / 3 * .6)) @ W0; p[CH[k] + sd] = W0.T @ W; W0 = W
    def reachy(s, p, sd, st):
        """st = 1: as built. More: the stack stretches."""
        for k in (1, 2, 3):
            b = CH[k] + sd; q = s.i[b]; m = p.get(b, np.eye(3)); p[b] = (m[0] if isinstance(m, tuple) else m, (s.at[q] - s.at[s.i[CH[k - 1] + sd]]) * (st - 1))
    def doors(s, p, n, t):
        b = t * 4; q = b % 1; door = 0.0; dial = 0.0; st = [1.0, 1.0]; cl = [6., 6.]
        if n == "idle": dial = -90 * ease5((t - .30) / .16) + 90 * ease5((t - .72) / .16) ; st = [1 + .03 * S(TAU * t)] * 2; cl = [8 + 10 * S(TAU * t), 8 + 10 * S(TAU * t + 1.5)]; door = 2.0 * max(0, S(TAU * t))
        elif n == "walk": cl = [10, 10]; door = 5 * snap(t * 2 + .02, .12); dial = 0
        elif n == "dance": door = 34 * shut(b); dial = 90 * (int(b) + ease(q / .4)); st = [1 + .14 * math.sin(math.pi * q)] * 2; cl = [30 * snap(b), 30 * snap(b)]
        elif n == "rave": door = 95 * shut(b, .14); dial = 90 * (int(b) + ease(q / .4)); st = [1.12 + .16 * math.sin(math.pi * q)] * 2; cl = [-14 + 40 * snap(b)] * 2
        elif n == "slam": c = key(t, (0, 0.), (.44, 1.), (.56, .9), (.64, 0.)); f = key(t, (.54, 0.), (.64, 1.), (.78, .8), (1, .02)); st = [1 + .20 * c + .24 * f] * 2; cl = [45 * max(c, f)] * 2; door = 26 * math.exp(-max(0, t - .64) * 16) * abs(math.sin((t - .64) * 26)) if t > .64 else 0; dial = 0
        elif n == "pour": c = key(t, (0, 0.), (.44, 1.), (.52, 1.), (.64, 0.)); f = key(t, (.50, 0.), (.66, 1.), (.76, .7), (1, .0)); st = [1, 1 + .12 * c + .62 * f]; cl = [10, 40 * c - 16 * f]; dial = 180 * ease5((t - .1) / .4)
        elif n == "roar": f = key(t, (.30, 0.), (.40, 1.12), (.48, 1.), (.84, 1.), (.93, 0.), (.96, .10), (1, 0.)); door = 93 * f; dial = -90 * ease5(t / .28) + 90 * ease5((t - .93) / .07); st = [1 + .22 * f] * 2; cl = [-18 * f] * 2
        elif n == "hurt": k = key(t, (0, 0.), (.18, 1.), (.55, .3), (.7, 0.), (1, 0.)); door = 42 * k; st = [1 + .18 * k] * 2; cl = [-15 * k] * 2; dial = 90 * ease(t / .5)
        elif n == "stun": door = 26 + 16 * S(TAU * t); dial = 90 * t; st = [1.10] * 2; cl = [0, 0]
        elif n == "enter": f = key(t, (.72, 0.), (.80, 1.12), (.85, 1.), (.93, 1.), (.985, 0.), (1, .0)); door = 93 * f + 14 * math.sin(math.pi * np.clip((t - .54) / .08, 0, 1)) + 14 * math.sin(math.pi * np.clip((t - .68) / .06, 0, 1)); dial = 360 * ease5((t - .02) / .26); st = [1 + .24 * f + .1 * (1 - ease5((t - .1) / .3))] * 2; cl = [-16 * f] * 2
        elif n == "die": door = key(t, (0, 0.), (.05, 104.), (.10, 70.), (.17, 96.), (.24, 84.), (.32, 94.), (.42, 92.), (.47, 103.), (.54, 92.), (.59, 95.), (.62, 86.), (.66, 100.), (1, 100.)); dial = 300 * ease(t / .4); st = [1 + .06 * ease((t - .4) / .2)] * 2; cl = [-10 * ease(t / .4)] * 2
        if n != "die":
            for b in ("pile", "sp0", "sp1", "sp2"): p[b] = (np.eye(3), np.array([0, 0, 330.]) - s.at[s.i[b]], (.01,) * 3)      # what he spills in the end waits inside him, tiny
        p["door"] = R(z=-door); p["dial"] = R(y=dial)
        for sd, k, c, g in (("l", st[0], cl[0], 1), ("r", st[1], cl[1], -1)): s.reachy(p, sd, k); p["fing_" + sd] = R(-c * .35, g * c)
    def slam(s, t):
        """Both arms climb over its head, stretch, hang, and hammer the floor at .64."""
        c = key(t, (0, 0.), (.40, 1.), (.53, 1.06), (.63, 0.)); f = key(t, (.53, 0.), (.64, 1.), (.78, 1.), (1, .06)); sh = math.sin(math.pi * np.clip((t - .64) / .16, 0, 1)); m = min(1, c)
        p = s.base(z=.015 * c - .060 * f - .02 * sh, y=.05 * c - .06 * f, lean=-14 * c + 30 * f, sq=-.03 * c + .06 * f)
        w1, w2 = min(1, m * 2), max(0, m * 2 - 1)      # on the way up the elbows bend and the fists pass in front of the door, never straight out to the side
        for sd in "lr": s.arm(p, sd, slerp3(slerp3(slerp3((.85, .15, -.72), (.80, .62, -.22), w1), (.62, -.05, .80), w2), (.42, .92, -.10), f), slerp3(slerp3(slerp3((.30, .45, -.75), (-.55, .85, .50), w1), (-.12, -.25, 1.0), w2), (-.10, .55, -.95), f))
        s.feet(p, (.035, .02 * c + .05 * f, 0), (-.035, -.05 * f, .035 * math.sin(math.pi * np.clip((t - .50) / .14, 0, 1))), (10 * f, 0), (8, -8)); return s._x(p, "slam", t)
    def roar(s, t):
        """Draws in with the fists before the door, then flexes like a strong man while the door flies open."""
        c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); j = f * math.sin(t * 74) * (1 - ease((t - .5) / .4)); p = s.base(z=-.05 * c + .012 * f, lean=17 * c - 12 * f + .8 * j, roll=.9 * j, sq=.05 * c - .03 * f)
        s.op = min(1, f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.85, .15, -.72), (.55, .75, -.50), c), (.92, .42, .16), f), slerp3(slerp3((.30, .45, -.75), (-.60, .80, .25), c), (-.38, .55, 1.0), f))
        s.op = 0.0; s.feet(p, (.035, 0, 0), (-.035, 0, 0), (0, 0), (10, -10)); return s._x(p, "roar", t)
    op = 0.0
    def opened(s, fn, t, f): s.op = float(np.clip(f, 0, 1)); p = fn(s, t); s.op = 0.0; return p
    def rave(s, t): return s.opened(Boss.rave, t, 1.0)
    def dance(s, t): return s.opened(Pay.dance_, t, .75)
    def hurt(s, t): return s.opened(Boss.hurt, t, key(t, (0, 0.), (.18, 1.), (.55, .3), (.7, 0.), (1, 0.)))
    def arms_up(s, p, f):
        s.op = min(1, f)
        for sd in "lr": s.arm(p, sd, slerp3((.85, .2, -.65), (.92, .42, .16), f), slerp3((.35, .6, -.5), (-.38, .55, 1.0), f))
        s.op = 0.0
    def enter(s, t):
        """As every boss wakes, but it ends flexing, not with its arms straight out to the lanterns."""
        f = key(t, (.70, 0.), (.80, 1.), (.93, 1.), (1, .25)); s.flex = f; p = Boss.enter(s, t); s.flex = None; return p
    flex = None
    def tool(s, p, n, t):
        if n == "enter" and s.flex: s.arms_up(p, s.flex)
        s.doors(p, n, t)
    def dance_(s, t):
        """Stamps with one bent arm pumping up, the other fist at the door."""
        b = t * 4; q = b % 1; k = math.tanh(2.0 * C(math.pi * b)) / math.tanh(2.0); up = math.sin(math.pi * q) ** 1.1; g = 1 if int(b) % 2 == 0 else -1; land = snap(b, .18)
        p = s.base(z=.008 * up - .022 * land, x=-.030 * g * up, lean=4 + 2 * land, roll=-5.5 * g * up, yaw=9 * k, sq=.030 * land)
        for sd, h in (("l", 1), ("r", -1)): o = .5 + .5 * k * h; s.arm(p, sd, slerp3((.85, .45, -.55), (.80, .45, .30), o), slerp3((-.25, .95, .05), (-.25, .35, 1), o))
        s.feet(p, (.02, -.02 * up * (g > 0), .065 * up * (g > 0)), (-.02, -.02 * up * (g < 0), .065 * up * (g < 0)), (8 * up * (g > 0), 8 * up * (g < 0)), (8, -8)); return s._x(p, "dance", t)
    def put(s, p, b, x, W, sc=None):
        """Sets a bone to a place and turn in the room, whatever its parents do."""
        G, T, _, _ = s.rig.solve(p); k = s.i[b]; q = s.par[k]; a = (G[q].T @ W, G[q].T @ (np.asarray(x, float) - T[q]) - (s.at[k] - s.at[q])); p[b] = a if sc is None else (*a, sc)
    def fall(s, t):
        """The door flies open and everything he owns runs out. Two steps back with the fists in the air, the legs give way, he sits down hard, empty.
        The light inside goes out, and the door breaks off last."""
        H_ = s.H; cl = lambda a, b: float(np.clip((t - a) / (b - a), 0, 1)); hit = key(t, (0, 0.), (.06, 1.), (.20, .35), (.32, .15), (.40, 0.)); kn = key(t, (.30, 0.), (.43, 1.), e=lambda u: u ** 2.0 if u > 0 else 0); land = math.sin(math.pi * cl(.43, .53)); dn = ease(cl(.46, .64)); w = S(t * 46) * hit
        s1, s2 = ease(cl(.07, .15)), ease(cl(.17, .26)); h1, h2 = math.sin(math.pi * cl(.07, .15)), math.sin(math.pi * cl(.17, .26)); back = .5 * s1 + .5 * s2; last = math.sin(math.pi * cl(.80, .90))
        y = 40 * back + 10 * kn; p = {"root": (np.eye(3), np.array([-14 * h1 + 16 * h2, y, -6 * hit - 112 * kn + 10 * land])), "body": (R(-15 * hit + 10 * kn * (1 - dn) - 12 * dn - 3 * land, 7 * h1 - 8 * h2 + 2 * w - 9 * dn, 5 * w - 4 * dn), np.zeros(3), (1 + .05 * land, 1 + .05 * land, 1 - .08 * land + .01 * last))}
        for sd in "lr":
            s.op = 1.0 * (sd == "r") * (1 - dn); a = 1.0 if sd == "l" else .8; up = slerp3(slerp3((.85, .15, -.72), (.92, .25, .45 * a), ease(cl(0, .10))), (.95, .10, -.05), kn); fo = slerp3(slerp3((.30, .45, -.75), (.55, .30, .95 * a), ease(cl(0, .13))), (.80, .15, .35), kn); s.arm(p, sd, slerp3(up, (.72, .02, -.78), dn), slerp3(fo, (.62, .22, -.60), dn))
        s.op = 0.0; F = {}; q = dict(p); s.feet(q, (.03, .075 * s1, .06 * h1), (-.03, .095 * s2, .06 * h2), (-14 * h1, -14 * h2), (8, -8))
        for sd, g in (("l", 1), ("r", -1)):
            A, tl, _ = q["leg_" + sd]; B = R(0, 0, g * 56) @ R(-80); k = ease(cl(.33, .46)); d = np.array([g * 18, -6, 26.]); p["leg_" + sd] = (Slerp([0, 1], Ro.from_matrix(np.stack([A, B])))(k).as_matrix(), tl * (1 - k) + d * k)
        s._x(p, "die", t); G, T, _, _ = s.rig.solve(p); b = s.i["body"]; O = T[b] + G[b] @ (np.array([0, -112, 330.]) - s.at[b]); yb = np.array([0, 40., 0])
        # the flood: first a gushing column under the opening, then a heap that spreads as he sinks
        f = cl(.05, .13); g = ease(cl(.16, .50)); tall = key(t, (.05, .1), (.14, 2.7), (.26, 2.3), (.44, 1.12), (.52, .94), (.58, 1.), (1, 1.)); wide = .16 + .34 * f + .50 * g; c = np.array([0, -205., 0]) + yb; c = c + (np.array([O[0], O[1] - 25, 0]) - c) * (1 - g)
        s.put(p, "pile", c if f > 0 else O + [0, 90, 0], R(z=2 * w), (wide, wide * (.75 + .25 * g), max(.01, tall * f)) if f > 0 else (.01,) * 3)
        for i, (t0, dt, hi) in enumerate(((.05, .22, 60), (.12, .24, 90), (.21, .24, 60))):
            n = "sp%d" % i; u = cl(t0, t0 + dt); X = s.at[s.i[n]] - [0, FAR, 0] + yb; e = (1 - u) ** 2 * math.sin(0); bo = 16 * abs(math.sin(math.pi * cl(t0 + dt, t0 + dt + .09))); x = O * (1 - u) + X * u; x[2] = O[2] * (1 - u ** 1.7) + 4 * hi * u * (1 - u) + bo; sp = (1 - u) ** 1.2
            s.put(p, n, x if u > 0 else O + [0, 90, 0], R(-200 * sp, (90 - 60 * i) * sp, 70 * sp), (max(.01, .30 + .70 * ease(u / .7)),) * 3 if u > 0 else (.01,) * 3)
        em = 1 - .55 * ease(cl(.10, .50)); off = max(cl(.575, .585) * (1 - cl(.605, .615)), cl(.645, .655)); p["hoard"] = (np.eye(3), np.array([0, 40 * (1 - em), -20 * (1 - em)]) + np.array([0, 50, 0.]) * off, (max(.02, em * (1 - off)),) * 3); p["lid"] = (np.eye(3), np.array([0, -94. * off, 0]))
        # the door: hangs on one pin, breaks off, lands on its face beside him and rattles
        u = cl(.67, .78)
        if u > 0:
            k = s.i["door"]; ce = np.array([152., -30, 0]); C0 = T[k] + G[k] @ ce; v = cl(.78, .92); ra = math.sin(math.pi * 3 * v) * (1 - v); W1 = R(z=28) @ R(100 + 7 * abs(ra), 9 * ra, 0); C1 = np.array([-322, -238., 92 + 16 * abs(ra)]); x = C0 + (C1 - C0) * u; x[2] = C0[2] + (C1[2] - C0[2]) * u ** 2 + 26 * math.sin(math.pi * u); W = Slerp([0, 1], Ro.from_matrix(np.stack([G[k], W1])))(ease(u)).as_matrix(); s.put(p, "door", x - W @ ce, W)
        return p
def clips(rig):
    sp = [dict(bone=b + s_, tip=(g * x, y, z), k=k, c=c, g=0, wind=0, max=m) for s_, g in (("l", 1), ("r", -1)) for b, x, y, z, k, c, m in (("ar3_", 2, -14, -70, 420, 24, 16), ("hand_", 0, -20, -80, 300, 19, 24))]
    Pay.par = rig.par; return Pay(rig, H, stride=.40, foot=(102, 0, 0), hand=(.20, -.12, -1), springs=sp, lift=.050, lean=3, heavy=1.0, wide=1.0, swing=.8).all()
