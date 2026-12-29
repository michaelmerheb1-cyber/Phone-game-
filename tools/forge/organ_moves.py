"""How the Organ moves: six planted legs, two claws, three pipes that breathe. Same clips, beats and strike times as the other bosses."""
from crowdmoves import *
import organ as M
H = 602.; CP_ = M.CW[1].V; JW = dict(M.jawish(1)(CP_))["jaw_l"] > .5; LG = [k + s for k in "abc" for s in "lr"]
class Crab:
    def __init__(s, rig, stride=.24, lift=.055):
        s.rig, s.D, s.lift, s.i, s.at = rig, stride * H, lift * H, rig.i, rig.at; s.foot = {}
        for k in "abc":
            for sd, g in (("l", 1), ("r", -1)): s.foot[k + sd] = np.array(M.LEGS[k][3], float) * [g, 1, 1]
    # ---- parts
    def body(s, x=0, y=0, z=0, lean=0, roll=0, yaw=0): return {"body": (R(lean, roll, yaw), np.array([x, y, z], float))}
    def claw(s, p, sd, up=0, out=0, turn=0, bend=0, wrist=0, jaw=0):
        """up: lifts the arm. out: opens it sideways. bend: lifts the claw on the arm. turn: swings the claw outward. jaw: how far it gapes."""
        g = 1 if sd == "l" else -1; p["arm_" + sd] = R(z=out * g) @ R(x=-up); p["claw_" + sd] = R(z=turn * g) @ R(x=-bend) @ R(y=wrist * g); p["jaw_" + sd] = R(x=-jaw)
    def pipes(s, p, c=(0, 0), l=(0, 0), r=(0, 0), lean=(0, 0, 0), side=(0, 0, 0)):
        """Each (lift, swell): swell > 0 grows fat and short, < 0 thin and tall."""
        for n, (up, q), a, b in (("pipe_c", c, lean[0], side[0]), ("pipe_l", l, lean[1], side[1]), ("pipe_r", r, lean[2], side[2])):
            if up > 5: q -= (up - 5) / 170; up = 5      # the foot stays in its socket, the rest stretches
            p[n] = (R(a, b), np.array([0, 0, up], float), (1 + .6 * q, 1 + .6 * q, 1 - q))
    def water(s, p, t, k=1, z=0): a = TAU * t; p["foam"] = (R(1.6 * S(2 * a) * k, 1.8 * S(a) * k), np.array([0, 0, z + 2.2 * S(3 * a) * k])); p["flames"] = (np.eye(3), np.zeros(3), (1, 1, 1 + .13 * S(5 * a) + .08 * S(8 * a + 1)))
    def legs(s, p, sh=None):
        """Feet to their places (shifts from rest, in the world), knees out and up."""
        sh = sh or {}
        for k in LG:
            f = s.foot[k]; g = 1 if k[1] == "l" else -1; o = unit(np.array([f[0], (f[1] - 20) * .8, 0])); h = s.at[s.i["th_" + k]]; to = f + np.asarray(sh.get(k, (0, 0, 0)), float); reach(s.rig, p, "th_" + k, "sh_" + k, f, to, o * .8 + np.array([0, 0, 1.]))
        s.floor(p); return p
    def floor(s, p):
        """A claw that would go through the floor rests on it instead."""
        G, T, _, _ = s.rig.solve(p)
        for sd, g in (("l", 1), ("r", -1)):
            a, c, j = s.i["arm_" + sd], s.i["claw_" + sd], s.i["jaw_" + sd]; V = CP_ * [g, 1, 1]; low = lambda gc, tc, gj, tj: min((tc + (V[~JW] - s.at[c]) @ gc.T)[:, 2].min(), (tj + (V[JW] - s.at[j]) @ gj.T)[:, 2].min())
            if low(G[c], T[c], G[j], T[j]) >= 2: continue
            lo, hi = 0.0, 60.0
            for _ in range(11):
                q = (lo + hi) / 2; D = G[a] @ R(x=-q) @ G[a].T; ok = low(D @ G[c], T[a] + D @ (T[c] - T[a]), D @ G[j], T[a] + D @ (T[j] - T[a])) >= 2; lo, hi = (lo, q) if ok else (q, hi)
            p["arm_" + sd] = p["arm_" + sd] @ R(x=-hi)
    def eyes(s, p, o): p["eyes"] = (np.eye(3), np.zeros(3), (1, 1, max(.04, float(o))))
    def tap(s, u, n=1.0):
        u = u % 1; return max(0.0, math.sin(math.pi * min(1, u / n))) if u < n else 0.0
    # ---- the clips
    def idle(s, t):
        a = TAU * t; b = t * 4; p = s.body(z=-3 + 3.5 * S(a), lean=1.2 * S(a - .4), roll=1.2 * S(a + .8)); p["head"] = R(-2 * S(a), 0, 3 * S(a)); j1, j2 = s.tap(b - 1, .45) * (1 <= b < 2), s.tap(b - 3, .45) * (b >= 3)
        s.claw(p, "l", 5 + 3 * S(a - .6), 3 + 2 * S(a), jaw=6 + 22 * j1, bend=4 * j1); s.claw(p, "r", 5 + 3 * S(a - .9), 3 - 2 * S(a), jaw=6 + 22 * j2, bend=4 * j2); q = lambda o: .018 * S(a * 2 + o); s.pipes(p, (0, q(0)), (0, q(2.1)), (0, q(4.2))); s.water(p, t); s.eyes(p, 1 - s.tap(b - 2.2, .28) * (2.2 <= b < 2.5)); return s.legs(p)
    def walk(s, t):
        D, du = s.D, .60; a = TAU * t; sh = {}
        for k in LG:
            u = (t + (0 if k in ("al", "br", "cl") else .5) + {"a": 0, "b": .04, "c": .08}[k[0]]) % 1
            if u < du: sh[k] = (0, -D * du * (.5 - u / du), 0)
            else: q = (u - du) / (1 - du); sh[k] = (6 * math.sin(math.pi * q) * (1 if k[1] == "l" else -1), -D * du * (-.5 + (.3 * q + .7 * ease5(q))), s.lift * math.sin(math.pi * q ** .85))
        p = s.body(z=-7 - 2.5 * C(2 * a - .4), x=6 * S(a + .3), lean=1.0 * S(2 * a), roll=2.6 * S(a + .3), yaw=2.6 * C(a)); p["head"] = R(1.5 * C(2 * a), 0, -4 * C(a))
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, 10 + 5 * S(a) * g, 3 + 4 * C(a) * g, bend=3 * S(a - .5) * g, jaw=7 + 5 * S(2 * a + g))
        s.pipes(p, (0, .012 * C(2 * a)), (0, .012 * C(2 * a - .5)), (0, .012 * C(2 * a - .5)), lean=(1.0 * S(2 * a - .8),) * 3, side=(-1.0 * S(a - .4),) * 3); s.water(p, t, 1.3); return s.legs(p, sh)
    def dance(s, t):
        """Four beats: side to side, one claw up and snapping, the pipes jump like organ keys."""
        b = t * 4; k = math.tanh(2 * C(math.pi * b)) / .964; land = snap(b, .2); up = math.sin(math.pi * (b % 1)); L = int(b) % 2 == 0; p = s.body(x=20 * k, z=-10 * land + 3 * up, roll=6 * k, yaw=5 * k, lean=1.5 * land); p["head"] = R(5 * land - 3, 5 * k, 0); sn = s.tap(b * 2, .8)
        for sd, g in (("l", 1), ("r", -1)): o = .5 + .5 * k * g; s.claw(p, sd, 14 + 56 * o, 4 + 14 * o, bend=6 + 24 * o, turn=-4 + 10 * o, jaw=8 + 26 * o * sn)
        q = b % 4; f = lambda c: snap((q - c) % 4, .16) if (q - c) % 4 < 1 else 0.0; c_, l_, r_ = max(f(1), f(3)), f(0), f(2); s.pipes(p, (14 * c_, -.05 * c_), (14 * l_, -.05 * l_), (14 * r_, -.05 * r_), side=(-3 * k,) * 3); s.water(p, t, 2, 3 * land)
        lf = lambda on: (0, 0, .062 * H * up) if on else (0, 0, 0); return s.legs(p, {"al": lf(not L), "bl": (0, 0, 0), "cl": lf(not L), "ar": lf(L), "br": (0, 0, 0), "cr": lf(L)})
    def rave(s, t):
        b = t * 4; k = math.tanh(2 * C(math.pi * b)) / .964; d = snap(b, .2); p = s.body(x=12 * k, z=2 - 13 * d, roll=5 * k, lean=-7 + 5 * d, yaw=4 * k); p["head"] = R(-6 + 12 * d, 4 * k); sn = s.tap(b, .42)
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, 80 - 12 * d + 8 * k * g, 32 + 8 * k * g, bend=26 - 8 * d, turn=6, jaw=34 * (1 - d) + 4)
        e = snap(b + .5, .2); s.pipes(p, (18 * d, -.07 * d + .03 * e), (18 * e, -.07 * e + .03 * d), (18 * e, -.07 * e + .03 * d), lean=(3 - 6 * d,) * 3, side=(-2.5 * k,) * 3); s.water(p, t * 2 % 1, 2.4, 5 * d); up = math.sin(math.pi * (b % 1)); L = int(b) % 2 == 0
        return s.legs(p, {"al": (0, 0, 26 * up * (not L)), "ar": (0, 0, 26 * up * L), "cl": (0, 0, 20 * up * L), "cr": (0, 0, 20 * up * (not L))})
    def enter(s, t):
        """Lies shut like a building, opens its eyes, stands up, each pipe sounds, then both claws go up."""
        up = ease5(np.clip((t - .12) / .26, 0, 1)); lk = ease(np.clip((t - .03) / .12, 0, 1)); f = key(t, (.70, 0.), (.80, 1.), (.93, 1.), (1, .15)); j = f * math.sin(t * 150) * (1 - ease((t - .84) / .12)); st = lambda a: math.sin(math.pi * np.clip((t - a) / .11, 0, 1)); s1, s2 = st(.42), st(.56); l1, l2 = st(.53) * .6, st(.67) * .6; sag = 1 - up
        p = s.body(z=-50 * sag - 8 * (l1 + l2) + 6 * f, lean=5 * sag - 9 * f + .5 * j, roll=-4 * s1 + 4 * s2, y=8 * f); p["head"] = (R(14 * (1 - lk) - 8 * f), np.array([0, 22 * (1 - lk), 0]))
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, -4 * sag + 12 * up + 66 * f, -8 * sag + 3 * up + 34 * f, bend=8 * sag + 24 * f, jaw=2 + 6 * up + 32 * f + 3 * j)
        pp = lambda a: math.sin(math.pi * np.clip((t - a) / .13, 0, 1)); s.pipes(p, (-26 * sag + 20 * pp(.56) + 22 * f, .06 * sag - .06 * pp(.56) - .05 * f), (-20 * sag + 18 * pp(.42) + 18 * f, .06 * sag - .06 * pp(.42) - .05 * f), (-20 * sag + 18 * pp(.49) + 18 * f, .06 * sag - .06 * pp(.49) - .05 * f)); s.water(p, t * 3 % 1, .4 + 1.5 * f, -8 * sag)
        s.eyes(p, ease(np.clip((t - .05) / .06, 0, 1)) * (1 - .8 * s.tap(t - .20, .05) * (t > .2))); q = 26 * sag; return s.legs(p, {"al": (q, 0, 34 * s1), "cl": (q * .5, q * .4, 30 * s1), "ar": (-q, 0, 34 * s2), "cr": (-q * .5, q * .4, 30 * s2), "bl": (q, q * .3, 0), "br": (-q, q * .3, 0)})
    def slam(s, t):
        """Rears with both claws high, hangs, and brings them down at .64."""
        c = key(t, (0, 0.), (.40, 1.), (.52, 1.06), (.63, 0.)); f = key(t, (.53, 0.), (.64, 1.), (.78, 1.), (1, .08)); sh = math.sin(math.pi * np.clip((t - .64) / .16, 0, 1)); p = s.body(z=16 * c - 20 * f - 5 * sh, y=26 * c - 40 * f, lean=-15 * c + 13 * f); p["head"] = R(-6 * c + 6 * f)
        for sd in "lr": s.claw(p, sd, 92 * c - 8 * f, 26 * c + 6 * f, bend=30 * c + 2 * f, turn=-4 * c, jaw=6 + 26 * c * (t < .6) + 0 * f)
        w = np.clip((t - .64) / .10, 0, 1); sp = math.sin(math.pi * w); s.pipes(p, (8 * c + 26 * sp, -.03 * c + .05 * f - .05 * sp), (6 * c + 22 * sp, -.03 * c + .05 * f - .05 * sp), (6 * c + 22 * sp, -.03 * c + .05 * f - .05 * sp), lean=(-3 * c + 5 * f,) * 3); s.water(p, t * 2 % 1, 1 + 2 * f, 12 * sp)
        h = math.sin(math.pi * np.clip((t - .50) / .14, 0, 1)); return s.legs(p, {"al": (4 * c, -26 * f + 4 * c, 24 * h), "ar": (-4 * c, -26 * f + 4 * c, 24 * h)})
    def pour(s, t):
        """Turns away, the pipes swell full, then it whips round and everything goes over the front at .64."""
        c = key(t, (0, 0.), (.44, 1.), (.52, 1.05), (.64, 0.)); f = key(t, (.50, 0.), (.66, 1.), (.82, 1.), (1, .08)); j = c * math.sin(t * 110) * (t < .56); p = s.body(z=-10 * c - 8 * f, x=-14 * c + 16 * f, y=12 * c - 26 * f, yaw=-24 * c + 22 * f, roll=4 * c - 4 * f, lean=-5 * c + 9 * f); p["head"] = R(0, 0, 20 * c - 16 * f)
        s.claw(p, "r", 34 * c + 14 * f, 40 * c - 26 * f, bend=12 * c + 4 * f, turn=26 * c - 20 * f, jaw=8 + 28 * c); s.claw(p, "l", 14 * c + 40 * f, 0 * c + 30 * f, bend=8 * f, turn=14 * f, jaw=8 + 20 * f)
        s.pipes(p, (2 * c + 10 * f, .10 * c + .012 * j - .08 * f), (2 * c + 8 * f, .11 * c - .012 * j - .08 * f), (2 * c + 8 * f, .11 * c + .012 * j - .08 * f), lean=(-7 * c + 12 * f, -7 * c + 14 * f, -7 * c + 14 * f)); s.water(p, t * 2 % 1, 1 + 2 * f, -5 * c + 14 * f); return s.legs(p, {"al": (0, 8 * c - 16 * f, 0), "ar": (0, -10 * c + 6 * f, 0)})
    def roar(s, t):
        """Folds up, then claws and pipes burst open at .40: the great chord."""
        c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); j = f * math.sin(t * 78) * (1 - ease((t - .5) / .42)); p = s.body(z=-24 * c + 10 * f, y=10 * f, lean=6 * c - 12 * f + .8 * j, roll=.7 * j); p["head"] = R(10 * c - 10 * f)
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, 4 * c + 58 * f + j, -12 * c + 40 * f, bend=6 * c + 22 * f, turn=-6 * c + 16 * f, jaw=2 + 38 * f + 3 * j)
        o = lambda q: (-10 * c + 34 * f + 3 * j * q, .08 * c - .10 * f + .02 * j * q); s.pipes(p, o(1), o(-1), o(1), lean=(-2 * f,) * 3, side=(0, 7 * f, -7 * f)); s.water(p, t * 3 % 1, 1 + 2.5 * f, -4 * c + 10 * f); return s.legs(p)
    def hurt(s, t):
        k = key(t, (0, 0.), (.16, 1.), (1, 0.)); w = math.sin(t * 17) * (1 - t); p = s.body(z=-12 * k, y=30 * k, lean=-9 * k, roll=6 * k + 2 * w, yaw=-7 * k); p["head"] = (R(-6 * k), np.array([0, 10 * k, 0])); s.claw(p, "l", 5 + 40 * k, 3 + 16 * k, bend=20 * k, jaw=6 + 30 * k); s.claw(p, "r", 5 + 26 * k, 3 + 24 * k, bend=16 * k, jaw=6 + 24 * k); s.pipes(p, (0, .05 * k), (0, .05 * k), (0, .05 * k), lean=(-7 * k + 3 * w, -9 * k + 4 * w, -9 * k - 3 * w), side=(3 * w, 5 * k, -4 * k)); s.water(p, t, 1 + 2 * k, 6 * k); s.eyes(p, 1 - .75 * k); st = 14 * math.sin(math.pi * min(1, t * 2.6)); return s.legs(p, {"al": (0, 12 * k, st), "br": (0, 10 * k, st)})
    def stun(s, t):
        a = TAU * t; p = s.body(x=12 * S(a), z=-22, y=5 * C(a), lean=3 + 3 * C(a), roll=7 * S(a), yaw=5 * S(a + .8)); p["head"] = R(8 + 4 * C(a - .7), 6 * S(a - .7))
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, 14 + 4 * C(a + g), 12 + 5 * S(a) * g, bend=-2, wrist=10, jaw=18 + 4 * S(2 * a))
        s.pipes(p, (0, .03), (0, .03), (0, .03), lean=(4 * C(a - .6), 5 * C(a - .9), 5 * C(a - .3)), side=(-6 * S(a - .6), -8 * S(a - .9), -7 * S(a - .4))); s.water(p, t, 2.6, -3); s.eyes(p, .55 + .25 * S(a)); return s.legs(p, {k: (8 if k[1] == "l" else -8, 0, 0) for k in LG})
    def die(s, t):
        """Staggers, its legs fold outward, the whole hull comes down, the pipes lean over like broken chimneys."""
        E2 = lambda u: u ** 2 if u > 0 else 0; g0 = key(t, (0, 0.), (.09, 1.), (.24, 0.)); w = S(t * 36) * (1 - ease(t / .34)); up = key(t, (.16, 0.), (.30, 1.), (.40, 0.)); dn = key(t, (.30, 0.), (.46, 1.), e=E2); b = math.sin(math.pi * np.clip((t - .46) / .14, 0, 1)); b2 = math.sin(math.pi * np.clip((t - .60) / .10, 0, 1)); fl = key(t, (.40, 0.), (.70, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); q = math.sin(math.pi * np.clip((t - .70) / .10, 0, 1))
        p = s.body(x=8 * w - 6 * dn, y=22 * g0, z=-14 * g0 + 12 * up - 58 * dn + 9 * b + 3 * b2, lean=-8 * g0 - 5 * up + 6 * dn - 2 * b, roll=5 * w + 7 * dn - 3 * b, yaw=4 * w + 3 * dn); p["head"] = (R(-8 * g0 + 12 * dn), np.array([0, 16 * dn, -4 * dn]))
        s.claw(p, "l", 40 * g0 + 46 * up + 4 * dn, 12 * g0 + 26 * dn + 10 * up, bend=16 * up + 4 * dn, turn=12 * dn, jaw=8 + 26 * up + 12 * dn, wrist=0); s.claw(p, "r", 26 * g0 + 60 * up + 9 * dn, 10 * g0 + 32 * dn + 16 * up, bend=20 * up + 2 * dn, turn=18 * dn, jaw=8 + 30 * up + 18 * dn)
        s.pipes(p, (14 * up - 20 * dn, .05 * g0 + .05 * b), (12 * up - 16 * dn, .05 * g0 + .05 * b), (12 * up - 16 * dn, .05 * g0 + .05 * b), lean=(4 * w + 12 * fl - 2 * q, 3 * w + 9 * fl, 3 * w + 14 * fl), side=(4 * w - 10 * fl + 2 * q, 5 * w + 26 * fl - 4 * q, 5 * w - 20 * fl + 3 * q)); s.water(p, t * 3 % 1, 1 + b, -6 * dn + 12 * b); k = key(t, (0, 1.), (.5, 1.), (.75, 0.)); p["flames"] = (np.eye(3), np.zeros(3), (1, 1, max(.05, k)))
        s.eyes(p, key(t, (0, 1.), (.08, .3), (.2, 1.), (.56, 1.), (.64, .25), (.68, .7), (.78, .0)))
        sh = {}
        for n in LG: g = 1 if n[1] == "l" else -1; o = {"a": (44, -8), "b": (40, 16), "c": (22, 34)}[n[0]]; h = 22 * math.sin(math.pi * np.clip((t - .28 - .03 * "abc".index(n[0])) / .16, 0, 1)); sh[n] = (g * o[0] * dn, o[1] * dn, h + 8 * dn)
        return s.legs(p, sh)
    def all(s):
        b = lambda fr, fn, loop, beats, fps: (s.rig.bake(fr, fn, loop, (), fps=fps), beats)
        return {"idle": b(40, s.idle, True, 4, 21), "walk": b(36, s.walk, True, 4, 24), "dance": b(48, s.dance, True, 4, 26), "rave": b(48, s.rave, True, 4, 26), "enter": b(72, s.enter, False, 6, 24), "slam": b(40, s.slam, False, 2, 24), "pour": b(40, s.pour, False, 2, 24), "roar": b(36, s.roar, False, 2, 24), "hurt": b(16, s.hurt, False, 1, 30), "stun": b(28, s.stun, True, 2, 30), "die": b(60, s.die, False, 4, 26)}, {"stride": round(s.D / H, 4), "boss": 1}
def clips(rig): return Crab(rig).all()
