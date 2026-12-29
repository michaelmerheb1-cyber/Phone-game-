"""How the five carriers move: the thing they carry leads, the hands stay on it, and in the end each loses it in its own way."""
from crowdmoves import *
import porter
H = 700.
def Ro_(M):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(M).as_euler("xyz", degrees=True)
def clips(rig, kind, D):
    i = rig.i; at = rig.at; PV = np.array(D["pivot"], float); hand = {sd: np.array(D["hands"][sd][0], float) for sd in "lr"}; high = kind in ("mender", "crankman", "ringer")
    def x(p, n, t):
        b = t * 4; sx = sy = sz = rx = ry = rz = 0.0; spin = clap = 0.0; follow = .5      # shift in body heights, turn in degrees
        if n == "walk":
            rx, ry, sz = 2.5 * C(2 * TAU * t), -3.5 * S(TAU * t + .3), .008 * C(2 * TAU * t + .6); spin, clap = 360 * t, 0
            if kind == "ringer": spin = 13 * S(TAU * t - .5); clap = 16 * S(TAU * t - 1.5)
        elif n == "sway":
            s_ = math.tanh(2.2 * C(math.pi * b)) / .976; up = 1 - snap(b, .3); sx, sz, ry = .07 * s_, .05 + .05 * up, 17 * s_; spin, clap = 360 * t, 0
            if kind == "ringer": spin, clap = 26 * S(math.pi * b + .5), 30 * S(math.pi * b - .6)
            if kind in ("plater", "smith"): sz += .06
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
            c = key(t, (0, 0.), (.42, 1.), (.60, 0.)); f = key(t, (.42, 0.), (.64, 1.), (1, .85))
            if kind == "smith": sy, sz, rx, ry = .16 * c - .10 * f, .26 * c - .05 * f, -48 * c + 104 * f, 14 * c + 10 * f
            elif kind == "plater": sy, sz, rx, rz = -.05 * c - .22 * f, .16 * c + .07 * f, 8 * c - 20 * f, 7 * c
            else: sy, sz, rx = .10 * c - .20 * f, .07 * c - .12 * f, -24 * c + 58 * f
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
        if n in ("walk", "stomp", "sway"):
            a = 0
            for sd in "lr": f = G_leg(p, sd); a = max(a, f)
            p["skirt"] = R(-a * .28)
        # he looks up at what he holds now and then, and never lets the hero out of sight
        if n == "stun": return
    def G_leg(p, sd): G, _, _, _ = rig.solve(p); f = G[i["leg_" + sd]] @ np.array([0, 0, -1.]); return math.degrees(math.atan2(-f[1], -f[2]))
    def death(p, t, GB, TB):
        """The robe empties to a heap; the thing goes its own way."""
        g = key(t, (0, 0.), (.12, 1.), (.30, 0.)); k = key(t, (.16, 0.), (.52, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); j = math.sin(math.pi * np.clip((t - .52) / .2, 0, 1)); sq = 1 - .80 * k + .05 * j; wd = 1 + .34 * k; lean = R(-13 * g + 10 * k, 4 * g, -10 * k); y = .05 * g * H
        p["root"] = (np.eye(3), np.array([0, 0, 0.])); dz = 280 * sq - 280; p["body"] = (lean, np.array([0, y, dz + 6 * k]), (wd, wd, sq))
        hz = 540 * sq + 10 * k; p["head"] = (R(24 * k - 16 * g, 16 * k, 30 * k), np.array([0, -46 * k, (hz - 280 * sq) - (540 - 280)]), (1 + .10 * k, 1 + .10 * k, 1 - .42 * k))
        for sd, q in (("l", 1), ("r", -1)):
            a = at[i["arm_" + sd]]; v0 = hand[sd] - a; f = key(t, (.02, 0.), (.16, 1.)); v1 = slerp3(slerp3(v0, (q * 1, -.2, .7), f), (q * 1, -.5, -.12), k); p["arm_" + sd] = (align(v0, v1), np.array([q * 24 * k, 0, (474 * sq - 280 * sq) - (474 - 280) + 14 * k]), (1 - .1 * k, 1 - .1 * k, 1 - .1 * k)); p["leg_" + sd] = (R(0, 0, q * 22 * k), np.array([0, 0, -10 * k]), (1, 1, 1 - .5 * k))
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
    m = Two(rig, H, stride=.50, foot=(82, 0, 0), hand=(.1, .8, -.5), springs=[dict(bone="skirt", tip=(0, 0, -200), k=95, c=9, g=200, wind=.30, max=12)], lift=.035, lean=4, extra=x, heavy=.45, squash=.8, slide=.4, wide=.7)
    m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .22; return m.all(1.3 / 1.9 * H)
