"""How the Organ moves: six walking legs in two gangs of three, two claws that stand up beside it, three pipes that lag behind the shell. Same clips, beats and strike times as the other bosses."""
from crowdmoves import *
import organ as M
H = 602.; LG = [k + s for k in "abc" for s in "lr"]; E2 = lambda u: u ** 2 if u > 0 else 0
pulse = lambda t, a, w: math.sin(math.pi * np.clip((t - a) / w, 0, 1))
class Crab:
    def __init__(s, rig, stride=.24, lift=.10):
        s.rig, s.D, s.lift, s.i, s.at = rig, stride * H, lift * H, rig.i, rig.at; s.foot = {}
        for k in "abc":
            for sd, g in (("l", 1), ("r", -1)): s.foot[k + sd] = np.array(M.LEGS[k][3], float) * [g, 1, 1]
    # ---- parts
    def body(s, x=0, y=0, z=0, lean=0, roll=0, yaw=0): return {"body": (R(lean, roll, yaw), np.array([x, y, z], float))}
    def claw(s, p, sd, up=0, fwd=0, out=0, tip=0, turn=0, twist=0, jaw=0):
        """up: the whole arm out and up sideways. fwd: the arm forward and down. out: swings it back round its shoulder. tip: the claw forward on the wrist. turn: the claw outward. jaw: how far it gapes."""
        g = 1 if sd == "l" else -1; p["arm_" + sd] = R(z=out * g) @ R(x=fwd) @ R(y=-up * g); p["claw_" + sd] = R(z=twist * g) @ R(x=tip) @ R(y=turn * g); p["jaw_" + sd] = R(y=jaw * g)
    def pipes(s, p, c=(0, 0), l=(0, 0), r=(0, 0), lean=(0, 0, 0), side=(0, 0, 0)):
        """Each (lift, swell): swell > 0 grows fat and short, < 0 thin and tall."""
        for n, (up, q), a, b in (("pipe_c", c, lean[0], side[0]), ("pipe_l", l, lean[1], side[1]), ("pipe_r", r, lean[2], side[2])):
            if up > 5: q -= (up - 5) / 170; up = 5
            p[n] = (R(a, b), np.array([0, 0, up], float), (1 + .6 * q, 1 + .6 * q, 1 - q))
    def water(s, p, t, k=1, z=0, tall=1.0): a = TAU * t; p["foam"] = (R(1.0 * S(2 * a) * k, 1.0 * S(a) * k), np.array([0, 0, z + 1.6 * S(3 * a) * k]), (1, 1, tall)); p["flames"] = (np.eye(3), np.zeros(3), (1, 1, 1 + .13 * S(5 * a) + .08 * S(8 * a + 1)))
    def legs(s, p, sh=None):
        """Feet to their places (shifts from rest, in the world), knees out and up."""
        sh = sh or {}
        for k in LG:
            f = s.foot[k]; o = unit(np.array([f[0], (f[1] - 20) * .8, 0])); to = f + np.asarray(sh.get(k, (0, 0, 0)), float); reach(s.rig, p, "th_" + k, "sh_" + k, f, to, o * .55 + np.array([0, 0, 1.]))
        return p
    def eyes(s, p, o): p["eyes"] = (np.eye(3), np.zeros(3), (1, 1, max(.04, float(o))))
    def tap(s, u, n=1.0):
        u = u % 1; return max(0.0, math.sin(math.pi * min(1, u / n))) if u < n else 0.0
    def snapj(s, u):
        """One bite: opens wide slowly, shuts at once, rings a little."""
        u = u % 1; return 34 * ease(u / .55) if u < .55 else 34 * (1 - (u - .55) / .07) if u < .62 else -5 * math.sin((u - .62) * 40) * math.exp(-(u - .62) * 14)
    # ---- the clips
    def idle(s, t):
        a = TAU * t; roll = 5.5 * S(a); p = s.body(x=-10 * S(a), z=-4 + 6 * C(2 * a), roll=roll, lean=1.8 * S(2 * a - .5), yaw=2.5 * C(a)); p["head"] = R(-3 * S(2 * a), 0, 6 * S(a + .5))
        s.claw(p, "l", 5 * S(a - .7), 4 * S(2 * a - 1), 4 * S(a), tip=5 * S(2 * a - 1.4), turn=7 * S(a - 1.1), jaw=s.snapj(t + .10)); s.claw(p, "r", -5 * S(a - .7), 4 * S(2 * a - .6), -4 * S(a), tip=5 * S(2 * a - 1.0), turn=-7 * S(a - 1.1), jaw=6 + 5 * S(2 * a))
        q = lambda o: .022 * S(a * 2 + o); s.pipes(p, (0, q(0)), (0, q(2.1)), (0, q(4.2)), side=(4.0 * S(a - .9) - .4 * roll, 5.0 * S(a - 1.1) - .4 * roll, 5.0 * S(a - .8) - .4 * roll), lean=(2 * S(2 * a - 1.4),) * 3); s.water(p, t); b = t * 4; s.eyes(p, 1 - s.tap(b - 2.2, .28) * (2.2 <= b < 2.5)); return s.legs(p)
    def walk(s, t):
        D, du = s.D, .56; a = TAU * t; sh = {}
        for k in LG:
            u = (t + (0 if k in ("al", "br", "cl") else .5) + {"a": 0, "b": .05, "c": .10}[k[0]]) % 1; g = 1 if k[1] == "l" else -1
            if u < du: sh[k] = (0, -D * du * (.5 - u / du), 0)
            else: q = (u - du) / (1 - du); sh[k] = (20 * math.sin(math.pi * q) * g, -D * du * (-.5 + (.25 * q + .75 * ease5(q))), s.lift * math.sin(math.pi * q ** .8))
        roll = 8 * S(a + .3); p = s.body(z=-8 - 7 * C(2 * a - .4), x=-14 * S(a + .3), lean=2.4 * S(2 * a), roll=roll, yaw=5 * C(a)); p["head"] = R(3 * C(2 * a), -.3 * roll, -7 * C(a))
        s.claw(p, "l", 9 * S(a - .5), 9 * S(a), 7 * C(a), tip=8 * S(a - .6), turn=9 * S(a - .9), jaw=s.snapj(t)); s.claw(p, "r", -9 * S(a - .5), -9 * S(a), -7 * C(a), tip=-8 * S(a - .6), turn=-9 * S(a - .9), jaw=s.snapj(t + .5) * .8)
        s.pipes(p, (0, .02 * C(2 * a - .8)), (0, .02 * C(2 * a - 1.2)), (0, .02 * C(2 * a - 1.2)), lean=(3 * S(2 * a - 1.2),) * 3, side=(6 * S(a - .7) - .5 * roll, 7.5 * S(a - .9) - .5 * roll, 7.5 * S(a - .6) - .5 * roll)); s.water(p, t, 1.3); return s.legs(p, sh)
    def dance(s, t):
        """Four beats: side to side, one claw up and snapping, the pipes jump like organ keys."""
        b = t * 4; k = math.tanh(2 * C(math.pi * b)) / .964; land = snap(b, .2); up = math.sin(math.pi * (b % 1)); L = int(b) % 2 == 0; p = s.body(x=38 * k, z=-20 * land + 12 * up, roll=11 * k, yaw=9 * k, lean=3 * land - 4 * up); p["head"] = R(7 * land - 4, 5 * k, 0)
        for sd, g in (("l", 1), ("r", -1)): o = .5 + .5 * k * g; s.claw(p, sd, -12 + 44 * o, 12 * (1 - o), 0, tip=10 * (1 - o), turn=-8 + 18 * o, jaw=6 + 34 * o * s.tap(b * 2, .8))
        q = b % 4; f = lambda c: snap((q - c) % 4, .16) if (q - c) % 4 < 1 else 0.0; c_, l_, r_ = max(f(1), f(3)), f(0), f(2); s.pipes(p, (34 * c_, -.05 * c_), (34 * l_, -.05 * l_), (34 * r_, -.05 * r_), side=(-8 * k,) * 3); s.water(p, t, 2, 3 * land)
        lf = lambda on: (0, 0, .075 * H * up) if on else (0, 0, 0); return s.legs(p, {"al": lf(not L), "bl": (0, 0, 0), "cl": lf(not L), "ar": lf(L), "br": (0, 0, 0), "cr": lf(L)})
    def rave(s, t):
        b = t * 4; k = math.tanh(2 * C(math.pi * b)) / .964; d = snap(b, .2); p = s.body(x=26 * k, z=8 - 26 * d, roll=9 * k, lean=-6 + 7 * d, yaw=4 * k); p["head"] = R(-8 + 16 * d, 4 * k); sn = s.tap(b, .42)
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, 34 - 16 * d + 8 * k * g, 8 * d, 0, tip=12 * d - 6, turn=4 + 6 * d, jaw=38 * (1 - d))
        e = snap(b + .5, .2); s.pipes(p, (22 * d, -.07 * d + .03 * e), (22 * e, -.07 * e + .03 * d), (22 * e, -.07 * e + .03 * d), lean=(3 - 6 * d,) * 3, side=(-4 * k,) * 3); s.water(p, t * 2 % 1, 2.4, 5 * d); up = math.sin(math.pi * (b % 1)); L = int(b) % 2 == 0
        return s.legs(p, {"al": (0, 0, 40 * up * (not L)), "ar": (0, 0, 40 * up * L), "cl": (0, 0, 34 * up * L), "cr": (0, 0, 34 * up * (not L))})
    def enter(s, t):
        """Lies shut like a building with its claws before its face, opens its eyes, stands up on six legs, each pipe sounds, then both claws go up and bite."""
        up = ease5(np.clip((t - .12) / .26, 0, 1)); lk = ease(np.clip((t - .03) / .12, 0, 1)); f = key(t, (.70, 0.), (.80, 1.), (.93, 1.), (1, .1)); j = f * math.sin(t * 150) * (1 - ease((t - .84) / .12)); st = lambda a: pulse(t, a, .11); s1, s2 = st(.42), st(.56); l1, l2 = st(.53) * .6, st(.67) * .6; sag = 1 - up; un = ease5(np.clip((t - .22) / .24, 0, 1)); sh = 1 - un
        p = s.body(z=-54 * sag - 14 * (l1 + l2) + 10 * f, lean=6 * sag - 11 * f + .7 * j, roll=-6 * s1 + 6 * s2, y=10 * f); p["head"] = (R(16 * (1 - lk) - 10 * f), np.array([0, 20 * (1 - lk), 0]))
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, -22 * sh + 26 * f, 34 * sh + 5 * (l1 + l2), -30 * sh, tip=18 * sh - 8 * f, turn=-34 * sh + 10 * f, jaw=4 * un + 40 * f * (1 if t < .885 else 0) + 3 * j)
        pp = lambda a: pulse(t, a, .13); s.pipes(p, (-22 * sag + 24 * pp(.56) + 24 * f, .06 * sag - .06 * pp(.56) - .05 * f), (-16 * sag + 22 * pp(.42) + 20 * f, .06 * sag - .06 * pp(.42) - .05 * f), (-16 * sag + 22 * pp(.49) + 20 * f, .06 * sag - .06 * pp(.49) - .05 * f), side=(0, 6 * f, -6 * f)); s.water(p, t * 3 % 1, .4 + 1.5 * f, -8 * sag)
        s.eyes(p, ease(np.clip((t - .05) / .06, 0, 1)) * (1 - .8 * s.tap(t - .20, .05) * (t > .2))); q = 20 * sag; return s.legs(p, {"al": (q, 0, 50 * s1), "cl": (q * .5, q * .4, 44 * s1), "ar": (-q, 0, 50 * s2), "cr": (-q * .5, q * .4, 44 * s2), "bl": (q, q * .3, 0), "br": (-q, q * .3, 0)})
    def slam(s, t):
        """Rears up with both claws high and open, hangs there, and both hammer the floor before it at .64. The shell jumps after them."""
        c = key(t, (0, 0.), (.36, 1.), (.53, 1.08), (.62, 0.)); f = key(t, (.55, 0.), (.64, 1.), (.80, 1.), (1, 0.)); sq = pulse(t, .63, .10); jp = pulse(t, .69, .13); j = c * math.sin(t * 90) * (.40 < t < .55)
        p = s.body(z=34 * c - 34 * f - 8 * sq + 24 * jp, y=42 * c - 60 * f, lean=-20 * c + 17 * f - 6 * jp, roll=.6 * j); p["head"] = R(-10 * c + 6 * f - 8 * jp)
        for sd in "lr": s.claw(p, sd, 32 * c + 8 * f, -26 * c + 52 * f - 8 * jp, 4 * c - 16 * f, tip=-14 * c + 22 * f - 5 * jp, turn=14 * c - 8 * f, jaw=4 + 40 * c * (t < .60) + 10 * jp)
        s.pipes(p, (10 * c + 34 * jp, -.03 * c + .10 * f * sq - .05 * jp), (8 * c + 30 * jp, -.03 * c + .10 * f * sq - .05 * jp), (8 * c + 30 * jp, -.03 * c + .10 * f * sq - .05 * jp), lean=(-6 * c + 10 * f - 9 * jp,) * 3, side=(0, 5 * jp, -5 * jp)); s.water(p, t * 2 % 1, 1 + 2 * f, 12 * jp)
        h = pulse(t, .48, .16); hc = 70 * c; return s.legs(p, {"al": (14 * c, -40 * f - 10 * c, 30 * h + hc), "ar": (-14 * c, -40 * f - 10 * c, 30 * h + hc)})
    def pour(s, t):
        """Turns away with one claw drawn far back and gaping, holds, then the claw goes round the whole front at .64 and the shell with it."""
        c = key(t, (0, 0.), (.40, 1.), (.52, 1.06), (.62, 0.)); f = key(t, (.50, 0.), (.66, 1.), (.80, 1.06), (1, 0.)); j = c * math.sin(t * 110) * (t < .56); mid = pulse(t, .50, .22); p = s.body(z=-14 * c - 10 * f, x=-24 * c + 28 * f, y=14 * c - 34 * f, yaw=-34 * c + 36 * f, roll=8 * c - 9 * f, lean=-5 * c + 9 * f); p["head"] = R(0, 0, 28 * c - 24 * f)
        s.claw(p, "r", 20 * c + 10 * f, 6 * c + 56 * f + 8 * mid, 46 * c - 34 * f, tip=-10 * c + 22 * f, turn=14 * c - 6 * f, jaw=6 + 38 * c); s.claw(p, "l", 10 * c + 26 * f, 14 * c - 6 * f, -12 * c + 26 * f, tip=8 * c, turn=-10 * c + 10 * f, jaw=6 + 22 * f)
        s.pipes(p, (2 * c + 10 * f, .10 * c + .012 * j - .08 * f), (2 * c + 8 * f, .11 * c - .012 * j - .08 * f), (2 * c + 8 * f, .11 * c + .012 * j - .08 * f), lean=(-7 * c + 12 * f,) * 3, side=(8 * c - 13 * f,) * 3); s.water(p, t * 2 % 1, 1 + 2 * f, -5 * c + 10 * f); return s.legs(p, {"al": (0, 8 * c - 20 * f, 0), "ar": (0, -14 * c + 8 * f, 26 * pulse(t, .06, .22)), "br": (0, -10 * c, 22 * pulse(t, .12, .22))})
    def roar(s, t):
        """Folds up small, then claws and pipes burst open at .40: the great chord."""
        c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); j = f * math.sin(t * 78) * (1 - ease((t - .5) / .42)); p = s.body(z=-40 * c + 16 * f, y=14 * f, lean=9 * c - 14 * f + 1.0 * j, roll=1.0 * j); p["head"] = R(12 * c - 14 * f)
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, -18 * c + 30 * f + j, 26 * c - 10 * f, -22 * c + 6 * f, tip=16 * c - 8 * f, turn=-26 * c + 16 * f, jaw=42 * f + 4 * j)
        o = lambda q: (-10 * c + 38 * f + 3 * j * q, .08 * c - .10 * f + .02 * j * q); s.pipes(p, o(1), o(-1), o(1), lean=(-2 * f,) * 3, side=(0, 9 * f, -9 * f)); s.water(p, t * 3 % 1, 1 + 2.5 * f, -4 * c + 10 * f); return s.legs(p)
    def hurt(s, t):
        k = key(t, (0, 0.), (.16, 1.), (1, 0.)); w = math.sin(t * 17) * (1 - t); p = s.body(z=-16 * k, y=34 * k, lean=-10 * k, roll=9 * k + 3 * w, yaw=-9 * k); p["head"] = (R(-8 * k), np.array([0, 14 * k, 0])); s.claw(p, "l", 14 * k, 34 * k, -26 * k, tip=16 * k, turn=-24 * k, jaw=20 * k); s.claw(p, "r", 24 * k, -8 * k, 10 * k, tip=-10 * k, turn=8 * k, jaw=26 * k)
        s.pipes(p, (0, .05 * k), (0, .05 * k), (0, .05 * k), lean=(-8 * k + 3 * w, -10 * k + 4 * w, -10 * k - 3 * w), side=(4 * w - 5 * k, 6 * k - 5 * w, -9 * k + 4 * w)); s.water(p, t, 1 + 2 * k, 4 * k); s.eyes(p, 1 - .75 * k); st = 24 * math.sin(math.pi * min(1, t * 2.6)); return s.legs(p, {"al": (0, 14 * k, st), "br": (0, 12 * k, st)})
    def stun(s, t):
        a = TAU * t; p = s.body(x=14 * S(a), z=-44, y=6 * C(a), lean=3 + 3 * C(a), roll=9 * S(a), yaw=6 * S(a + .8)); p["head"] = R(10 + 5 * C(a - .7), 7 * S(a - .7))
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, -14 + 6 * S(a) * g, 40 + 5 * C(a + g), -8, tip=26 + 5 * C(a), turn=-6 + 6 * S(a - .6) * g, jaw=18 + 5 * S(2 * a))
        s.pipes(p, (0, .03), (0, .03), (0, .03), lean=(5 * C(a - .6), 6 * C(a - .9), 6 * C(a - .3)), side=(-7 * S(a - .6), -10 * S(a - .9), -9 * S(a - .4))); s.water(p, t, 2.6, -3); s.eyes(p, .50 + .25 * S(a)); return s.legs(p, {k: (22 if k[1] == "l" else -22, 0, 0) for k in LG})
    def hull(s, names=("body", "head")):
        import pickle, make
        m = pickle.load(open(f"{make.CACHE}/organ_mesh.pkl", "rb")); wi, ww = m["wi"]; n = [s.i[q] for q in names]; k = np.isin(wi[:, 0], n) & (ww[:, 0] > .5); return m["V"][k][::5], wi[k, 0][::5]
    def die(s, t):
        """Rears up in pain; the legs on one side give out, the shell crashes onto that corner and rocks; the three pipes break off one after the other; the claws sink open to the floor; the eyes go out."""
        g0 = key(t, (0, 0.), (.07, 1.), (.16, 0.)); w = S(t * 36) * (1 - ease(t / .24)); up = key(t, (.08, 0.), (.20, 1.), (.29, 0.)); d1 = key(t, (.22, 0.), (.32, 1.), e=E2); d2 = key(t, (.33, 0.), (.44, 1.), e=E2); b1 = pulse(t, .32, .09); b2 = pulse(t, .44, .09)
        roll = 5 * w + 20 * d1 - 13 * d2 - 3 * b1 + 2.5 * b2; p = s.body(x=8 * w + 22 * d1 - 6 * d2, y=24 * g0 + 24 * up, z=0, lean=-8 * g0 - 17 * up + 4 * d1 + 5 * d2 - 2 * b2, roll=roll, yaw=4 * w + 6 * d1 + 3 * d2); p["head"] = (R(-10 * g0 - 10 * up + 6 * d1 + 8 * d2, 4 * d1), np.zeros(3))
        fl = key(t, (.40, 0.), (.60, 1.), e=E2); fr = key(t, (.30, 0.), (.50, 1.), e=E2); q1, q2 = pulse(t, .60, .10), pulse(t, .50, .10)
        s.claw(p, "l", 34 * up + 2 * fl, -16 * up + 64 * fl - 5 * q1, 34 * fl, tip=-10 * up + 14 * fl - 8 * q1, turn=-10 * up + 20 * fl, jaw=36 * up + 24 * fl); s.claw(p, "r", 38 * up + 14 * fr, -16 * up + 70 * fr - 5 * q2, 42 * fr, tip=-10 * up + 14 * fr - 8 * q2, turn=-10 * up + 26 * fr, jaw=36 * up + 20 * fr)
        # the pipes: each wobbles, breaks at the foot, turns over and drops
        s.pipes(p, (12 * up, .05 * g0), (10 * up, .05 * g0), (10 * up, .05 * g0), lean=(4 * w, 3 * w, 3 * w), side=(4 * w - 3 * b1, 5 * w - 5 * b1, 5 * w - 4 * b1)); s.water(p, t * 3 % 1, 1 + b1, -4 * d1 - 26 * ease((t - .30) / .16), max(.05, 1 - .95 * ease((t - .24) / .20)))
        s.breaks = {"pipe_l": (.38, .58, 1), "pipe_r": (.52, .72, -1), "pipe_c": (.62, .84, 1)}
        k = key(t, (0, 1.), (.30, 1.), (.46, 0.)); p["flames"] = (np.eye(3), np.zeros(3), (max(.05, k), max(.05, k), max(.05, k))); s.eyes(p, key(t, (0, 1.), (.07, .3), (.16, 1.), (.50, 1.), (.56, .25), (.62, .7), (.74, .04)))
        if not hasattr(s, "hv"): s.hv = s.hull(); s.pv = {n: s.hull((n,))[0] for n in ("pipe_c", "pipe_l", "pipe_r")}
        V, B = s.hv; G, T, _, _ = s.rig.solve(p); low = min((T[k_] + (V[B == k_] - s.at[k_]) @ G[k_].T)[:, 2].min() for k_ in np.unique(B)); stand = -14 * g0 + 34 * up; hang = (1 - d1); lie = 3 - low + 14 * b1 * (1 - d2) + 9 * b2; p["body"] = (p["body"][0], p["body"][1] + [0, 0, stand * hang + lie * d1])
        G, T, _, _ = s.rig.solve(p); ib = s.i["body"]; Gb, Tb = G[ib], T[ib]
        for n, (a0, a1, g) in s.breaks.items():
            if t <= a0: continue
            i = s.i[n]; u = np.clip((t - a0) / (a1 - a0), 0, 1); q = pulse(t, a1, .07); r0 = p[n]; W0 = Gb @ (r0[0] if isinstance(r0, tuple) else r0); at0 = Tb + Gb @ (s.at[i] - s.at[ib])
            ang = {"pipe_l": 112, "pipe_r": 104, "pipe_c": 88}[n] * E2(u) ** .8; tw = {"pipe_l": -8, "pipe_r": 14, "pipe_c": 0}[n] * u
            if n == "pipe_c": W = R(z=-30 * u) @ R(x=ang) @ W0; dst = np.array([at0[0] - 34, -128., 0])      # the tall one falls forward over its own face
            else: W = R(z=tw * g) @ R(y=ang * g) @ W0; dst = np.array([at0[0] + g * 128, at0[1] - 60, 0])
            X = (s.pv[n] - s.at[i]) @ W.T; lay = 4 - X[:, 2].min(); 
            if n == "pipe_c": lay = max(lay, 262)      # it comes to rest on the head
            pos = at0 + (dst - at0) * [1, 1, 0] * ease(u); z = at0[2] + 26 * math.sin(math.pi * min(1, u * 1.6)) * (u < .62); pos[2] = z + (lay - z) * E2(u) + 14 * q; p[n] = (Gb.T @ W, Gb.T @ (pos - at0), (1, 1, 1))
        sh = {}
        for n in LG:
            g = 1 if n[1] == "l" else -1; e = d1 if g > 0 else d2; o = {"a": (78, -44), "b": (66, 14), "c": (64, 50)}[n[0]]; a0 = .20 if g > 0 else .31; h = 40 * pulse(t, a0 + .02 * "abc".index(n[0]), .14); sh[n] = (g * o[0] * e, o[1] * e, h + 8 * e + (60 * up if n[0] == "a" else 0))
        return s.legs(p, sh)
    def all(s):
        b = lambda fr, fn, loop, beats, fps: (s.rig.bake(fr, fn, loop, (), fps=fps), beats)
        return {"idle": b(40, s.idle, True, 4, 21), "walk": b(36, s.walk, True, 4, 24), "dance": b(48, s.dance, True, 4, 26), "rave": b(48, s.rave, True, 4, 26), "enter": b(72, s.enter, False, 6, 24), "slam": b(40, s.slam, False, 2, 24), "pour": b(40, s.pour, False, 2, 24), "roar": b(36, s.roar, False, 2, 24), "hurt": b(16, s.hurt, False, 1, 30), "stun": b(28, s.stun, True, 2, 30), "die": b(60, s.die, False, 4, 26)}, {"stride": round(s.D / H, 4), "boss": 1}
def clips(rig): return Crab(rig).all()
