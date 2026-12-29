"""How the five carriers move: the thing they carry leads, the hands stay on it, and in the end each loses it in its own way."""
from crowdmoves import *
import porter
H = 700.
def Ro_(M):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(M).as_euler("xyz", degrees=True)
def beats(t, slow=0):
    """Wind-up, a held moment, the blow, the small rebound after it. The body and the load share them."""
    a, z = (.50, .70) if slow else (.52, .65)
    return key(t, (0, 0.), (.32, 1.), (a, 1.05), (z - .01, 0.)), key(t, (a - .01, 0.), (z, 1.), (z + .10, 1.), (1, .48)), math.sin(math.pi * np.clip((t - z) / .16, 0, 1))
BALL, HEEL = np.array([0, -116., -66]), np.array([0, 44., -66])
class Porter(Two):
    def sway(s, t):
        """Knees bend on the beat, hips go out one way, what he carries sails over to the other."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        p = s.base(z=-.045 * dip - .01, x=(-.01 if s.shield else -.035) * side, lean=1 + 3 * dip, roll=(11 if s.shield else -8) * side, yaw=14 * side, sq=.05 * dip); p["head"] = R(-7 + 6 * dip, 15 * side, -6 * side)
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.015, 0, .035 * tl ** 2), (-.015, 0, .035 * tr ** 2), (0, 0), (8, -8)); return s._x(p, "sway", t)
    shield = slow = False
    def feet(s, p, l, r, pit=(0, 0), yaw=(0, 0)):
        """Hip, knee and ankle under the robe. A lifted heel turns about the ball of the foot, a landing one about the heel, so what touches the floor stays where it is."""
        for sd, d, pt, yw in (("l", l, pit[0], yaw[0]), ("r", r, pit[1], yaw[1])):
            d = np.array(d, float) * s.H; W = R(x=pt) if not yw else R(z=yw) @ R(x=pt); pv = BALL if pt > 0 else HEEL; E = s.foot[sd] + d + pv - W @ pv
            p["leg_" + sd] = (np.eye(3), np.array([d[0] * .5, max(-26, (E - s.foot[sd])[1] * .40), 0.]))      # the hips turn with the step, out of sight
            G, T, _, _ = s.rig.solve({b: v for b, v in p.items() if b in ("root", "leg_" + sd)}); sh = p["leg_" + sd][1]; q = {"root": p["root"], "leg_" + sd: p["leg_" + sd]}; g = 1 if sd == "l" else -1
            A = T[s.i["leg_" + sd]]; a, b = s.at[s.i["shin_" + sd]] - s.at[s.i["leg_" + sd]], s.at[s.i["foot_" + sd]] - s.at[s.i["shin_" + sd]]; l1, l2 = np.linalg.norm(a), np.linalg.norm(b); u = E - A; L = np.linalg.norm(u); u = u / L; far = (l1 + l2) * .995
            if L > far: sh = sh + u * (L - far); A = A + u * (L - far); L = far
            h = np.array([.12 * g, -1., 0]); h = unit(h - u * (h @ u)); ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); K = A + u * l1 * ca + h * l1 * math.sqrt(max(0, 1 - ca * ca)); W1 = align(a, K - A); W2 = align(W1 @ b, E - K) @ W1; g0 = p["root"][0] if isinstance(p["root"], tuple) else p["root"]
            p["leg_" + sd] = (g0.T @ W1, sh); p["shin_" + sd] = W1.T @ W2; p["foot_" + sd] = W2.T @ W
    def walk(s, t):
        """Heavy load: heel down, the knee gives, the ball of the foot pushes off. What they carry rocks a little later."""
        D = s.D / s.H; duty = .52; a = TAU * t
        def step(u):
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, -17 * (1 - ease(k / .20)) + 36 * ease((k - .66) / .34)
            k = (u - duty) / (1 - duty); m = -(1 - duty) / duty      # it leaves and meets the floor at the floor's own speed
            return D * duty * (-.5 + (k ** 3 - 2 * k ** 2 + k) * m + (3 * k ** 2 - 2 * k ** 3) + (k ** 3 - k ** 2) * m), s.lift * math.sin(math.pi * k ** .8), 36 + 16 * S(math.pi * min(1, k / .5)) - 36 * ease(k / .55) - 17 * ease((k - .45) / .45)
        fl, hl, pl = step(t); fr, hr, pr = step(t + .5); g = C(2 * a - .9)
        p = s.base(z=-.022 - .014 * g, x=.026 * S(a + .15), lean=s.lean + 1 + 3.0 * C(2 * a - .5), roll=5 * S(a + .15), yaw=8 * C(a), sq=.020 * g); p["head"] = R(-3 - 3 * C(2 * a - 1.3), -4 * S(a - .2), -6 * C(a))
        s.feet(p, (0, -fl, hl), (0, -fr, hr), (pl, pr)); return s._x(p, "walk", t)
    def lunge(s, t):
        """Sits back with the load behind the head and holds it there, then the whole body goes over with it. It comes up again halfway."""
        c, f, b = beats(t, s.slow); k = .62 if s.shield else 1; st = .06 * S(math.pi * np.clip((t - .50) / .17, 0, 1))
        p = s.base(z=-.085 * c - .050 * f + .016 * b, y=.075 * c - .20 * f, lean=-17 * c * k + 31 * f * (.8 if s.shield else 1) - 5 * b, yaw=(18 * c - 12 * f) if s.shield else 0, sq=.10 * c + .05 * f - .06 * b); p["head"] = R(13 * c - 16 * f, 0, 0)
        s.feet(p, (.015, -.16 * f + .03 * c, st), (-.015, .09 * f + .03 * c, 0), (-8 * c - 4 * f, 26 * f)); return s._x(p, "lunge", t)
def clips(rig, kind, D):
    i = rig.i; at = rig.at; PV = np.array(D["pivot"], float); hand = {sd: np.array(D["hands"][sd][0], float) for sd in "lr"}; high = kind in ("mender", "crankman", "ringer")
    def x(p, n, t):
        b = t * 4; sx = sy = sz = rx = ry = rz = 0.0; spin = clap = 0.0; follow = .5      # shift in body heights, turn in degrees
        if n == "walk":
            rx, ry, sz = 7.5 * C(2 * TAU * t - 1.7), -5 * S(TAU * t - .5), .012 * C(2 * TAU * t - 1.2); spin, clap = 360 * t, 0
            if kind == "ringer": spin = 13 * S(TAU * t - .5); clap = 16 * S(TAU * t - 1.5)
        elif n == "sway":
            s_ = math.tanh(2.2 * C(math.pi * b)) / .976; up = 1 - snap(b, .3); lt = C(math.pi * b - .6); sx, sz, ry = .19 * s_, .045 + .085 * up, 24 * s_ + 14 * lt; spin, clap = 360 * t, 0      # high from side to side over his head, tipping over late
            if kind == "smith": sx, sz, rx, ry = .10 * s_, .03 + .17 * up, -14 * up + 6, 12 * s_ + 22 * lt      # pumped at the roof
            if kind == "plater": sx, sz, rx, rz, ry = .12 * s_, .02 + .17 * up, -10 * up, 14 * lt, 14 * s_      # held up for all to see
            if kind == "ringer": spin, clap = 26 * S(math.pi * b + .5), 30 * S(math.pi * b - .6)
            if kind in ("plater", "smith"): sz += .02
        elif n == "pull":
            q = (t * 2) % 1; k = snap(q, .24); sg = 1 if t < .5 else -1; sz, ry, sx, rz = .11 * k - .02, 9 * k * sg, .03 * k * sg, 12 * k * sg; spin = 360 * t if kind != "ringer" else 22 * S(TAU * t); clap = 26 * S(TAU * t - 1)
        elif n == "star":
            o = math.sin(math.pi * (b % 1)) ** .8; sz, rx = .14 * o - .03 * (1 - o), -8 * o; spin = 360 * t if kind != "ringer" else 24 * S(math.pi * b); clap = 28 * S(math.pi * b - 1)
            if not high: sz += .10 * o
        elif n == "bang":
            d = snap((t * 2) % 1, .22); sy, sz, rx = -.05 * d, .06 * (1 - d) - .03 * d, 20 * d - 6; spin = 360 * t if kind != "ringer" else 26 * S(TAU * t); clap = 30 * S(TAU * t - 1)
            if kind == "smith": rx = 52 * d - 14; sz += .06 * (1 - d)
        elif n == "stomp":
            g = 1 if int(b) % 2 else -1; u = math.sin(math.pi * (b % 1)); sz, ry = .07 * u, 14 * g * u; spin = 360 * t if kind != "ringer" else 22 * S(math.pi * b); clap = 28 * S(math.pi * b - 1)
        elif n == "lunge":
            c, f, hit = beats(t, kind == "smith")
            if kind == "smith": sy, sz, rx, ry = .16 * c - .10 * f, .26 * c - .05 * f, -52 * c + 100 * f - 10 * hit, 14 * c + 10 * f
            elif kind == "plater": sy, sz, rx, rz = .02 * c - .27 * f, .10 * c + .09 * f, -10 * c - 18 * f + 8 * hit, 9 * c - 4 * f
            elif kind == "ringer": sy, sz, rx = .20 * c - .27 * f, -.02 * c - .19 * f + .03 * hit, -40 * c + 62 * f - 12 * hit
            else: sy, sz, rx = .30 * c - .27 * f, -.10 * c - .19 * f + .03 * hit, -38 * c + 62 * f - 12 * hit      # behind his head, arms bent back over the shoulders
            spin = (-60 * c + 540 * ease(t)) if kind != "ringer" else 0; clap = 0
        elif n == "rise": k = 1 - ease(t); sz, rx = .06 * k, -14 * k; spin = 60 * t if kind != "ringer" else 20 * S(TAU * t) * (1 - t)
        elif n == "stun": sx, sz, ry, rx = .03 * S(TAU * t), -.03, 14 * S(TAU * t - .5), 7 * C(TAU * t); spin = 40 * S(TAU * t) if kind != "ringer" else 18 * S(TAU * t - .8); clap = 24 * S(TAU * t - 1.6)
        G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]
        if n == "die": death(p, t, GB, TB); return
        e = Ro_(GB); Q = R(e[0] * follow, e[1] * follow, e[2]); W = Q @ R(rx, ry, rz); E = TB + GB @ (PV - at[1] + np.array([sx, sy, sz]) * H)
        g0, r0 = p["root"][0], p["root"][1]; p["thing"] = (g0.T @ W, g0.T @ (E - at[0] - r0) - (PV - at[0]))
        if kind == "mender":      # the heart beats: twice, then rests
            q = (t * 2) % 1; k = 1 + .075 * math.exp(-((q - .10) / .055) ** 2) + .05 * math.exp(-((q - .30) / .06) ** 2); p["thing"] = (*p["thing"], (k, k, k))
        if "spin" in i: p["spin"] = R(0, spin, 0)
        if "clap" in i: p["clap"] = R(0, clap, 0)
        for sd in "lr":
            a = at[i["arm_" + sd]]; v0 = hand[sd] - a; v1 = GB.T @ (E + W @ (hand[sd] - PV) - TB) + at[1] - a; st = float(np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .75, 1.35)); A = align(v0, v1); p["arm_" + sd] = (A, v1 - A @ v0)
        if n in ("walk", "stomp", "sway", "pull", "bang"):
            y = [ahead(p, sd) for sd in "lr"]; a = max(0, max(y)); z = max(0, -min(y)); w = 1 if n == "walk" else .6
            p["skirt"] = (R(-(a - z) * .06 * w + (2.5 * C(2 * TAU * t - 1.4) if n == "walk" else 0), 4 * w * S(TAU * t - .6) if n == "walk" else -e[1] * .62), np.zeros(3), (1.0 if n == "walk" else 1.05, (1 if n == "walk" else 1.08) + (a + z) * .0015 * w, 1.0))
        # he looks up at what he holds now and then, and never lets the hero out of sight
        if n == "stun": return
    def ahead(p, sd): _, T, _, _ = rig.solve(p); return float(-(T[i["foot_" + sd]][1] - at[i["foot_" + sd]][1]))
    def death(p, t, GB, TB):
        """The robe empties to a heap; the thing goes its own way."""
        g = key(t, (0, 0.), (.12, 1.), (.30, 0.)); k = key(t, (.16, 0.), (.52, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); j = math.sin(math.pi * np.clip((t - .52) / .2, 0, 1)); sq = 1 - .80 * k + .05 * j; wd = 1 + .34 * k; lean = R(-13 * g + 10 * k, 4 * g, -10 * k); y = .05 * g * H
        p["root"] = (np.eye(3), np.array([0, 0, 0.])); dz = 280 * sq - 280; p["body"] = (lean, np.array([0, y, dz + 6 * k]), (wd, wd, sq))
        hz = 540 * sq + 10 * k; p["head"] = (R(24 * k - 16 * g, 16 * k, 30 * k), np.array([0, -46 * k, (hz - 280 * sq) - (540 - 280)]), (1 + .10 * k, 1 + .10 * k, 1 - .42 * k))
        for sd, q in (("l", 1), ("r", -1)):
            a = at[i["arm_" + sd]]; v0 = hand[sd] - a; f = key(t, (.02, 0.), (.16, 1.)); v1 = slerp3(slerp3(v0, (q * 1, -.2, .7), f), (q * 1, -.5, -.12), k); p["arm_" + sd] = (align(v0, v1), np.array([q * 24 * k, 0, (474 * sq - 280 * sq) - (474 - 280) + 14 * k]), (1 - .1 * k, 1 - .1 * k, 1 - .1 * k)); p["leg_" + sd] = (R(-86 * k, 0, 0) @ R(0, 0, q * 14 * k), np.array([q * 14 * k, 44 * k, -254 * k])); p["shin_" + sd] = R(8 * k); p["foot_" + sd] = R(-4 * k, 0, q * 16 * k)      # he sits down and the legs shoot out in front
        p["skirt"] = (np.eye(3), np.array([0, 0, 0.]), (wd, wd, sq)); p["skirt"] = (np.eye(3), np.array([0, 0, (300 - 280) * (sq - 1)]), (wd * 1.02, wd * 1.02, sq))
        fly = np.clip((t - .10) / .46, 0, 1); hop = 4 * fly * (1 - fly); bn = math.sin(math.pi * np.clip((t - .56) / .20, 0, 1)); st = (1, 1, 1); W = np.eye(3); P0 = PV
        if kind == "mender":      # comes down in front and bursts into a pool of light
            c0 = np.array([0, -30, 940.]); burst = ease((t - .56) / .12); C_ = c0 * (1 - fly) + np.array([30, -250, 150.]) * fly + np.array([0, 0, 130.]) * hop; C_[2] = C_[2] * (1 - burst) + 26 * burst; W = R(50 * fly * (1 - burst), 26 * fly * (1 - burst), 0) @ R(-90 * burst); r = 1 + .55 * burst - .25 * ease((t - .8) / .2); st = (r, 1 - .80 * burst, r); off = C_ - W @ ((c0 - PV) * np.array(st))
        elif kind == "plater": E = PV * (1 - fly) + np.array([0, -330, 40.]) * fly + np.array([0, 0, 60.]) * hop; W = R(96 * ease(fly) - 9 * bn, 0, 14 * fly); off = E + np.array([0, 0, 14 * bn])
        elif kind == "smith": E = PV * (1 - fly) + np.array([70, -210, 92.]) * fly + np.array([0, 0, 150.]) * hop; W = R(112 * ease(fly) - 7 * bn, 10 * fly, -22 * fly); off = E
        elif kind == "crankman":      # rolls away to the side, wobbles and drops
            c0 = np.array([0, -30, 906.]); rl = ease((t - .46) / .34); C_ = c0 * (1 - fly) + np.array([60, -150, 184.]) * fly + np.array([0, 0, 60.]) * hop + np.array([300, -60, 0.]) * rl; tip = ease((t - .70) / .20); W = R(84 * tip, 0, -14 * rl); C_[2] = C_[2] * (1 - tip) + 40 * tip; off = C_ - W @ (c0 - PV); p["spin"] = R(0, 200 * fly + 260 * rl, 0)
        else: E = PV * (1 - fly) + np.array([0, -120, 0.]) * fly + np.array([0, 0, 50.]) * hop; W = R(80 * ease((t - .30) / .34) - 5 * bn, 6 * fly, 8 * fly); E[2] = 560 * (1 - fly ** 1.5) + 70 * fly; off = E; p["spin"] = R(0, 26 * math.sin(t * 24) * (1 - t), 0); p["clap"] = R(0, -30 * math.sin(t * 24 - 1) * (1 - t), 0)
        p["thing"] = (W, off - PV, st)
    m = Porter(rig, H, stride=.71, foot=(82, 0, 0), hand=(.1, .8, -.5), springs=[dict(bone="skirt", tip=(0, 0, -200), k=150, c=14, g=200, wind=.30, max=12)], lift=.062, lean=4, extra=x, heavy=.45, squash=.8, slide=.4, wide=.7)
    m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .22; m.shield = kind == "plater"; m.slow = kind == "smith"; return m.all(1.3 / 1.9 * H)
