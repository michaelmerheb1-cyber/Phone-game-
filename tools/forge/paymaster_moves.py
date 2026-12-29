"""The Paymaster: a heavy box that swings coin arms like springs and flings its own door open to boast."""
from crowdmoves import *
CH = ("arm_", "ar2_", "ar3_", "hand_"); H = 556
def shut(q, a=.16):
    """Open between the beats, bangs shut on each and rattles once."""
    q = q % 1; return math.sin(math.pi * min(1, (q - a) / (1 - a))) ** .8 if q > a else .13 * math.sin(math.pi * q / a)
class Pay(Boss):
    def arm(s, p, sd, up, fo=None, twist=0):
        """The arm is a chain: its first part goes where `up` says, its end where `fo` says, the coins between curve over."""
        fo = up if fo is None else fo; g = 1 if sd == "l" else -1; w = lambda d: np.array([d[0] * g, -d[1], d[2]], float); at = [s.at[s.i[b + sd]] for b in CH]; end = at[3] + np.array([g * .02, -.42, -1.]) * 60; at = at + [end]; W0 = np.eye(3); a, b = w(up), w(fo)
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
        elif n == "rave": door = 100 * shut(b, .14); dial = 90 * (int(b) + ease(q / .4)); st = [1.12 + .16 * math.sin(math.pi * q)] * 2; cl = [-14 + 40 * snap(b)] * 2
        elif n == "slam": c = key(t, (0, 0.), (.44, 1.), (.56, .9), (.64, 0.)); f = key(t, (.54, 0.), (.64, 1.), (.78, .8), (1, .02)); st = [1 + .20 * c + .24 * f] * 2; cl = [45 * max(c, f)] * 2; door = 26 * math.exp(-max(0, t - .64) * 16) * abs(math.sin((t - .64) * 26)) if t > .64 else 0; dial = 0
        elif n == "pour": c = key(t, (0, 0.), (.44, 1.), (.52, 1.), (.64, 0.)); f = key(t, (.50, 0.), (.66, 1.), (.76, .7), (1, .0)); st = [1, 1 + .12 * c + .62 * f]; cl = [10, 40 * c - 16 * f]; dial = 180 * ease5((t - .1) / .4)
        elif n == "roar": f = key(t, (.30, 0.), (.40, 1.12), (.48, 1.), (.84, 1.), (.93, 0.), (.96, .10), (1, 0.)); door = 108 * f; dial = -90 * ease5(t / .28) + 90 * ease5((t - .93) / .07); st = [1 + .22 * f] * 2; cl = [-18 * f] * 2
        elif n == "hurt": k = key(t, (0, 0.), (.18, 1.), (.55, .3), (.7, 0.), (1, 0.)); door = 42 * k; st = [1 + .18 * k] * 2; cl = [-15 * k] * 2; dial = 90 * ease(t / .5)
        elif n == "stun": door = 26 + 16 * S(TAU * t); dial = 90 * t; st = [1.10] * 2; cl = [0, 0]
        elif n == "enter": f = key(t, (.72, 0.), (.80, 1.12), (.85, 1.), (.93, 1.), (.985, 0.), (1, .0)); door = 104 * f + 14 * math.sin(math.pi * np.clip((t - .54) / .08, 0, 1)) + 14 * math.sin(math.pi * np.clip((t - .68) / .06, 0, 1)); dial = 360 * ease5((t - .02) / .26); st = [1 + .24 * f + .1 * (1 - ease5((t - .1) / .3))] * 2; cl = [-16 * f] * 2
        elif n == "die": door = key(t, (0, 0.), (.09, 80.), (.18, 40.), (.30, 112.), (.50, 100.), (.70, 96.), (.76, 82.), (.84, 91.), (1, 91.)); dial = 300 * ease(t / .5); st = [1 + .30 * ease((t - .2) / .3)] * 2; cl = [-10, -10]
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
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.85, .15, -.72), (.55, .75, -.50), c), (.92, .42, .16), f), slerp3(slerp3((.30, .45, -.75), (-.60, .80, .25), c), (-.38, .55, 1.0), f))
        s.feet(p, (.035, 0, 0), (-.035, 0, 0), (0, 0), (10, -10)); return s._x(p, "roar", t)
    def arms_up(s, p, f):
        for sd in "lr": s.arm(p, sd, slerp3((.85, .2, -.65), (.92, .42, .16), f), slerp3((.35, .6, -.5), (-.38, .55, 1.0), f))
    def enter(s, t):
        """As every boss wakes, but it ends flexing, not with its arms straight out to the lanterns."""
        f = key(t, (.70, 0.), (.80, 1.), (.93, 1.), (1, .25)); s.flex = f; p = Boss.enter(s, t); s.flex = None; return p
    flex = None
    def tool(s, p, n, t):
        if n == "enter" and s.flex: s.arms_up(p, s.flex)
        s.doors(p, n, t)
    def dance(s, t):
        """Stamps with one bent arm pumping up, the other fist at the door."""
        b = t * 4; q = b % 1; k = math.tanh(2.0 * C(math.pi * b)) / math.tanh(2.0); up = math.sin(math.pi * q) ** 1.1; g = 1 if int(b) % 2 == 0 else -1; land = snap(b, .18)
        p = s.base(z=.008 * up - .022 * land, x=-.030 * g * up, lean=4 + 2 * land, roll=-5.5 * g * up, yaw=9 * k, sq=.030 * land)
        for sd, h in (("l", 1), ("r", -1)): o = .5 + .5 * k * h; s.arm(p, sd, slerp3((.85, .45, -.55), (.80, .45, .30), o), slerp3((-.25, .95, .05), (-.25, .35, 1), o))
        s.feet(p, (.02, -.02 * up * (g > 0), .065 * up * (g > 0)), (-.02, -.02 * up * (g < 0), .065 * up * (g < 0)), (8 * up * (g > 0), 8 * up * (g < 0)), (8, -8)); return s._x(p, "dance", t)
    def fall(s, t):
        """Staggers with its door flung open, legs give way, sits down hard and topples on its side, spilling."""
        g = key(t, (0, 0.), (.09, 1.), (.24, .1), (.30, 0.)); kn = key(t, (.22, 0.), (.40, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); b1 = math.sin(math.pi * np.clip((t - .40) / .10, 0, 1)); tip = key(t, (.48, 0.), (.72, 1.), e=lambda u: u ** 2.3 if u > 0 else 0); b2 = math.sin(math.pi * np.clip((t - .72) / .12, 0, 1)); w = S(t * 40) * (1 - kn)
        W = R(0, -86 * tip + 5 * b2, 0) @ R(-7 * g + 9 * kn * (1 - tip) - 3 * b1, 3 * w, 6 * w * g - 10 * kn); P = np.array([-172, 0, 0.]); T = P - R(0, -86 * tip + 5 * b2, 0) @ P + R(0, -86 * tip + 5 * b2, 0) @ np.array([6 * w, 14 * g, -150 * kn + 9 * b1]) + np.array([190 * tip, 0, 14 * tip])
        p = {"root": (W, T), "body": (np.eye(3), np.zeros(3), (1 + .04 * b1, 1 + .04 * b1, 1 - .06 * b1))}
        s.arm(p, "l", slerp3(slerp3((.95, .3, .5 * g - .4), (.85, .35, -.55), kn), (.05, .95, .12), tip), slerp3(slerp3((.6, .5, .6 * g - .2), (.7, .6, -.5), kn), (-.95, .35, -.10), tip))
        s.arm(p, "r", slerp3(slerp3((.95, .3, .5 * g - .4), (.85, .35, -.55), kn), (.30, .30, .95), tip), slerp3(slerp3((.6, .5, .6 * g - .2), (.7, .6, -.5), kn), (.12, .55, .85), tip))
        for sd, q in (("l", 1), ("r", -1)): a = 78 * kn; p["leg_" + sd] = (R(0, 0, 24 * q * kn) @ R(-a + (22 if sd == "l" else 8) * tip), np.array([10 * q * kn, -20 * kn, 62 * kn]))
        return s._x(p, "die", t)
def clips(rig):
    sp = [dict(bone=b + s_, tip=(g * x, y, z), k=k, c=c, g=0, wind=0, max=m) for s_, g in (("l", 1), ("r", -1)) for b, x, y, z, k, c, m in (("ar3_", 2, -14, -70, 420, 24, 16), ("hand_", 0, -20, -80, 300, 19, 24))]
    return Pay(rig, H, stride=.40, foot=(102, 0, 0), hand=(.20, -.12, -1), springs=sp, lift=.050, lean=3, heavy=1.0, wide=1.0, swing=.8).all()
