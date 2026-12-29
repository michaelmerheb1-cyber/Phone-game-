"""How the Organ moves: six planted legs, two claws, three pipes that breathe. Same clips, beats and strike times as the other bosses."""
from crowdmoves import *
import organ as M
H = 602.; CP_ = M.CW[1].V; JW = dict(M.jawish(1)(CP_))["jaw_l"] > .5; UP, BD = 84, 40; LG = [k + s for k in "abc" for s in "lr"]
class Crab:
    def __init__(s, rig, stride=.24, lift=.055):
        s.rig, s.D, s.lift, s.i, s.at = rig, stride * H, lift * H, rig.i, rig.at; s.foot = {}; s.gr = {"l": 0., "r": 0.}
        for k in "abc":
            for sd, g in (("l", 1), ("r", -1)): s.foot[k + sd] = np.array(M.LEGS[k][3], float) * [g, 1, 1]
    # ---- parts
    def body(s, x=0, y=0, z=0, lean=0, roll=0, yaw=0): return {"body": (R(lean, roll, yaw), np.array([x, y, z], float))}
    def claw(s, p, sd, up=0, out=0, turn=0, bend=0, wrist=0, jaw=0, grow=0):
        """up: lifts the arm. out: opens it sideways. bend: lifts the claw on the arm. turn: swings the claw outward. jaw: how far it gapes."""
        g = 1 if sd == "l" else -1; p["arm_" + sd] = R(z=out * g) @ R(x=-up); p["claw_" + sd] = R(z=turn * g) @ R(x=-bend) @ R(y=wrist * g); p["jaw_" + sd] = R(x=-jaw); s.gr[sd] = grow      # grow: in a big blow arm and claw stretch, or the shell hides them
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
        """Stretches the arms, and a claw that would go through the floor rests on it instead."""
        for sd, g in (("l", 1), ("r", -1)):
            q = 1 + s.gr[sd]; a, c, j = s.i["arm_" + sd], s.i["claw_" + sd], s.i["jaw_" + sd]; e = np.ones(3) * q; ar = np.array([1 / math.sqrt(q), q * 1.12, 1 / math.sqrt(q)]) if getattr(s, "thin", False) else e; s.gr[sd] = 0.; p["arm_" + sd] = (p["arm_" + sd], np.zeros(3), tuple(ar)); p["claw_" + sd] = (p["claw_" + sd], (s.at[c] - s.at[a]) * (ar - 1), tuple(e)); p["jaw_" + sd] = (p["jaw_" + sd], (s.at[j] - s.at[c]) * (q - 1), tuple(e))
        G, T, _, _ = s.rig.solve(p)
        for sd, g in (("l", 1), ("r", -1)):
            a, c, j = s.i["arm_" + sd], s.i["claw_" + sd], s.i["jaw_" + sd]; q = p["claw_" + sd][2][0]; V = CP_ * [g, 1, 1]; low = lambda gc, tc, gj, tj: min((tc + (V[~JW] - s.at[c]) * q @ gc.T)[:, 2].min(), (tj + (V[JW] - s.at[j]) * q @ gj.T)[:, 2].min())
            if low(G[c], T[c], G[j], T[j]) >= 2: continue
            lo, hi = 0.0, 60.0
            for _ in range(11):
                m = (lo + hi) / 2; D = G[a] @ R(x=-m) @ G[a].T; ok = low(D @ G[c], T[a] + D @ (T[c] - T[a]), D @ G[j], T[a] + D @ (T[j] - T[a])) >= 2; lo, hi = (lo, m) if ok else (m, hi)
            p["arm_" + sd] = (p["arm_" + sd][0] @ R(x=-hi), *p["arm_" + sd][1:])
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
        b = t * 4; k = math.tanh(2 * C(math.pi * b)) / .964; land = snap(b, .2); up = math.sin(math.pi * (b % 1)); L = int(b) % 2 == 0; p = s.body(x=34 * k, z=-15 * land + 8 * up, roll=11 * k, yaw=9 * k, lean=3 * land - 4 * up); p["head"] = R(5 * land - 3, 5 * k, 0); sn = s.tap(b * 2, .8)
        for sd, g in (("l", 1), ("r", -1)): o = .5 + .5 * k * g; s.claw(p, sd, 16 + 66 * o, 4 + 36 * o, bend=6 + 34 * o, turn=-4 + 14 * o, jaw=8 + 30 * o * sn, grow=.45 * o)
        q = b % 4; f = lambda c: snap((q - c) % 4, .16) if (q - c) % 4 < 1 else 0.0; c_, l_, r_ = max(f(1), f(3)), f(0), f(2); s.pipes(p, (30 * c_, -.05 * c_), (30 * l_, -.05 * l_), (30 * r_, -.05 * r_), side=(-7 * k,) * 3); s.water(p, t, 2, 3 * land)
        lf = lambda on: (0, 0, .062 * H * up) if on else (0, 0, 0); return s.legs(p, {"al": lf(not L), "bl": (0, 0, 0), "cl": lf(not L), "ar": lf(L), "br": (0, 0, 0), "cr": lf(L)})
    def rave(s, t):
        b = t * 4; k = math.tanh(2 * C(math.pi * b)) / .964; d = snap(b, .2); p = s.body(x=22 * k, z=6 - 20 * d, roll=9 * k, lean=-7 + 5 * d, yaw=4 * k); p["head"] = R(-6 + 12 * d, 4 * k); sn = s.tap(b, .42)
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, 84 - 22 * d + 8 * k * g, 42 + 12 * k * g, bend=36 - 10 * d, turn=10, jaw=34 * (1 - d) + 4, grow=.45)
        e = snap(b + .5, .2); s.pipes(p, (18 * d, -.07 * d + .03 * e), (18 * e, -.07 * e + .03 * d), (18 * e, -.07 * e + .03 * d), lean=(3 - 6 * d,) * 3, side=(-2.5 * k,) * 3); s.water(p, t * 2 % 1, 2.4, 5 * d); up = math.sin(math.pi * (b % 1)); L = int(b) % 2 == 0
        return s.legs(p, {"al": (0, 0, 26 * up * (not L)), "ar": (0, 0, 26 * up * L), "cl": (0, 0, 20 * up * L), "cr": (0, 0, 20 * up * (not L))})
    def enter(s, t):
        """Lies shut like a building, opens its eyes, stands up, each pipe sounds, then both claws go up."""
        up = ease5(np.clip((t - .12) / .26, 0, 1)); lk = ease(np.clip((t - .03) / .12, 0, 1)); f = key(t, (.70, 0.), (.80, 1.), (.93, 1.), (1, .15)); j = f * math.sin(t * 150) * (1 - ease((t - .84) / .12)); st = lambda a: math.sin(math.pi * np.clip((t - a) / .11, 0, 1)); s1, s2 = st(.42), st(.56); l1, l2 = st(.53) * .6, st(.67) * .6; sag = 1 - up
        p = s.body(z=-50 * sag - 8 * (l1 + l2) + 6 * f, lean=5 * sag - 9 * f + .5 * j, roll=-4 * s1 + 4 * s2, y=8 * f); p["head"] = (R(14 * (1 - lk) - 8 * f), np.array([0, 22 * (1 - lk), 0]))
        for sd, g in (("l", 1), ("r", -1)): s.claw(p, sd, -4 * sag + 12 * up + 66 * f, -8 * sag + 3 * up + 34 * f, bend=8 * sag + 24 * f, jaw=2 + 6 * up + 32 * f + 3 * j)
        pp = lambda a: math.sin(math.pi * np.clip((t - a) / .13, 0, 1)); s.pipes(p, (-26 * sag + 20 * pp(.56) + 22 * f, .06 * sag - .06 * pp(.56) - .05 * f), (-20 * sag + 18 * pp(.42) + 18 * f, .06 * sag - .06 * pp(.42) - .05 * f), (-20 * sag + 18 * pp(.49) + 18 * f, .06 * sag - .06 * pp(.49) - .05 * f)); s.water(p, t * 3 % 1, .4 + 1.5 * f, -8 * sag)
        s.eyes(p, ease(np.clip((t - .05) / .06, 0, 1)) * (1 - .8 * s.tap(t - .20, .05) * (t > .2))); q = 26 * sag; return s.legs(p, {"al": (q, 0, 34 * s1), "cl": (q * .5, q * .4, 30 * s1), "ar": (-q, 0, 34 * s2), "cr": (-q * .5, q * .4, 30 * s2), "bl": (q, q * .3, 0), "br": (-q, q * .3, 0)})
    def slam_(s, t):      # the arms get thin as they stretch
        s.thin = True
        try: return s.slam(t)
        finally: s.thin = False
    def slam(s, t):
        """Rears right up with both claws open over the pipes, hangs there, and everything comes down at .64. The shell jumps after it."""
        c = key(t, (0, 0.), (.38, 1.), (.53, 1.05), (.63, 0.)); f = key(t, (.54, 0.), (.64, 1.), (.80, 1.), (1, 0.)); sq = math.sin(math.pi * np.clip((t - .63) / .10, 0, 1)); jp = math.sin(math.pi * np.clip((t - .69) / .13, 0, 1)); p = s.body(z=26 * c - 26 * f - 6 * sq + 20 * jp, y=34 * c - 46 * f, lean=-19 * c + 15 * f - 5 * jp); p["head"] = R(-8 * c + 8 * f - 6 * jp)
        for sd in "lr": s.claw(p, sd, (UP + 6) * c - 8 * f + 9 * jp, 54 * c + 16 * f, bend=(BD - 6) * c + 2 * f + 8 * jp, turn=44 * c + 8 * f, jaw=6 + 32 * c * (t < .58) + 16 * jp, grow=.62 * c + .36 * f)
        s.pipes(p, (8 * c + 30 * jp, -.03 * c + .09 * f * sq - .05 * jp), (6 * c + 26 * jp, -.03 * c + .09 * f * sq - .05 * jp), (6 * c + 26 * jp, -.03 * c + .09 * f * sq - .05 * jp), lean=(-4 * c + 9 * f - 8 * jp,) * 3, side=(0, 4 * jp, -4 * jp)); s.water(p, t * 2 % 1, 1 + 2 * f, 16 * jp)
        h = math.sin(math.pi * np.clip((t - .48) / .16, 0, 1)); hc = 30 * c; return s.legs(p, {"al": (12 * c, -30 * f - 8 * c, 26 * h + hc), "ar": (-12 * c, -30 * f - 8 * c, 26 * h + hc)})
    def pour(s, t):
        """Turns away with one claw drawn far back, the pipes swell full, then the claw goes round the whole front at .64 and everything with it."""
        c = key(t, (0, 0.), (.42, 1.), (.52, 1.05), (.62, 0.)); f = key(t, (.50, 0.), (.68, 1.), (.80, 1.06), (1, 0.)); j = c * math.sin(t * 110) * (t < .56); mid = math.sin(math.pi * np.clip((t - .50) / .20, 0, 1)); p = s.body(z=-10 * c - 8 * f, x=-20 * c + 24 * f, y=12 * c - 26 * f, yaw=-32 * c + 32 * f, roll=6 * c - 7 * f, lean=-5 * c + 9 * f); p["head"] = R(0, 0, 26 * c - 22 * f)
        s.claw(p, "r", 40 * c + 30 * f + 14 * mid, 74 * c - 34 * f, bend=10 * c + 14 * f, turn=30 * c - 30 * f, jaw=8 + 30 * c + 10 * mid, grow=.45 * c + .55 * f + .1 * mid); s.claw(p, "l", 14 * c + 26 * f, 58 * f, bend=8 * f, turn=24 * f, jaw=8 + 24 * f)
        s.pipes(p, (2 * c + 10 * f, .10 * c + .012 * j - .08 * f), (2 * c + 8 * f, .11 * c - .012 * j - .08 * f), (2 * c + 8 * f, .11 * c + .012 * j - .08 * f), lean=(-7 * c + 12 * f, -7 * c + 14 * f, -7 * c + 14 * f), side=(6 * c - 8 * f,) * 3); s.water(p, t * 2 % 1, 1 + 2 * f, -5 * c + 14 * f); return s.legs(p, {"al": (0, 8 * c - 16 * f, 0), "ar": (0, -10 * c + 6 * f, 0)})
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
    def hull(s):      # the corners of the shell and the pipes, to lay them on the floor
        import pickle, make
        m = pickle.load(open(f"{make.CACHE}/organ_mesh.pkl", "rb")); wi, ww = m["wi"]; n = [s.i[q] for q in ("body", "head", "pipe_c", "pipe_l", "pipe_r")]; k = np.isin(wi[:, 0], n) & (ww[:, 0] > ww[:, 1]); return m["V"][k][::7], wi[k, 0][::7]
    def die(s, t):
        """Rears up, its legs give way outward, the shell drops, tips over on one side with the pipes a moment later, and the claws hit the floor last."""
        E2 = lambda u: u ** 2 if u > 0 else 0; g0 = key(t, (0, 0.), (.08, 1.), (.20, 0.)); w = S(t * 36) * (1 - ease(t / .26)); up = key(t, (.10, 0.), (.28, 1.), (.38, 0.)); dn = key(t, (.30, 0.), (.45, 1.), e=E2); b = math.sin(math.pi * np.clip((t - .45) / .13, 0, 1)); tip = key(t, (.50, 0.), (.68, 1.), e=E2); b2 = math.sin(math.pi * np.clip((t - .68) / .11, 0, 1)); fl = key(t, (.54, 0.), (.76, 1.), e=E2); q = math.sin(math.pi * np.clip((t - .76) / .12, 0, 1)); fc = key(t, (.62, 0.), (.80, 1.), e=E2); q2 = math.sin(math.pi * np.clip((t - .80) / .09, 0, 1))
        roll = 5 * w + 3 * dn + 21 * tip - 4 * b2; p = s.body(x=8 * w + 26 * tip, y=22 * g0 + 20 * up, z=0, lean=-7 * g0 - 16 * up + 7 * dn - 3 * b, roll=roll, yaw=4 * w + 8 * tip); p["head"] = (R(-8 * g0 - 8 * up + 14 * dn), np.array([0, 16 * dn, -4 * dn]))
        s.claw(p, "l", 34 * g0 + UP * .8 * up + 30 * dn * (1 - fc), 12 * g0 + 20 * up + 46 * dn, bend=30 * up + 24 * dn * (1 - fc) + 5 * q2, turn=20 * dn, jaw=8 + 30 * up + 16 * dn, grow=.4 * up); s.claw(p, "r", 26 * g0 + UP * .9 * up + 52 * dn * (1 - fc) + 8 * fc, 10 * g0 + 22 * up + 52 * dn, bend=34 * up + 34 * dn * (1 - fc) + 6 * q2, turn=26 * dn, jaw=8 + 32 * up + 22 * dn, grow=.4 * up)
        s.pipes(p, (14 * up - 12 * dn, .05 * g0 + .08 * b), (12 * up - 10 * dn, .05 * g0 + .08 * b), (12 * up - 10 * dn, .05 * g0 + .08 * b), lean=(4 * w + 6 * dn + 5 * fl, 3 * w + 6 * dn, 3 * w + 6 * dn + 6 * fl), side=(4 * w + 11 * fl - 5 * q, 5 * w + 22 * fl - 8 * q, 5 * w + 8 * fl - 4 * q)); s.water(p, t * 3 % 1, 1 + b, -6 * dn + 12 * b)
        k = key(t, (0, 1.), (.5, 1.), (.75, 0.)); p["flames"] = (np.eye(3), np.zeros(3), (1, 1, max(.05, k))); s.eyes(p, key(t, (0, 1.), (.08, .3), (.2, 1.), (.56, 1.), (.64, .25), (.68, .7), (.78, .0)))
        if not hasattr(s, "hv"): s.hv = s.hull()
        V, B = s.hv; G, T, _, _ = s.rig.solve(p); low = min((T[k_] + (V[B == k_] - s.at[k_]) @ G[k_].T)[:, 2].min() for k_ in np.unique(B)); stand = -14 * g0 + 26 * up; lie = 3 - low + 16 * b + 9 * b2; p["body"] = (p["body"][0], p["body"][1] + [0, 0, stand * (1 - dn) + lie * dn])
        sh = {}
        for n in LG: g = 1 if n[1] == "l" else -1; o = {"a": (66, -20), "b": (62, 16), "c": (40, 44)}[n[0]]; h = 26 * math.sin(math.pi * np.clip((t - .27 - .03 * "abc".index(n[0])) / .18, 0, 1)); sh[n] = (g * o[0] * dn, o[1] * dn, h + 8 * dn + (22 * up if n[0] == "a" else 0) + (14 * tip if g < 0 else 0))
        return s.legs(p, sh)
    def all(s):
        b = lambda fr, fn, loop, beats, fps: (s.rig.bake(fr, fn, loop, (), fps=fps), beats)
        return {"idle": b(40, s.idle, True, 4, 21), "walk": b(36, s.walk, True, 4, 24), "dance": b(48, s.dance, True, 4, 26), "rave": b(48, s.rave, True, 4, 26), "enter": b(72, s.enter, False, 6, 24), "slam": b(40, s.slam_, False, 2, 24), "pour": b(40, s.pour, False, 2, 24), "roar": b(36, s.roar, False, 2, 24), "hurt": b(16, s.hurt, False, 1, 30), "stun": b(28, s.stun, True, 2, 30), "die": b(60, s.die, False, 4, 26)}, {"stride": round(s.D / H, 4), "boss": 1}
def clips(rig): return Crab(rig).all()
