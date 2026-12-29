from crowdmoves import *
H = 800; FC = np.array([0, -278, 286.])
def clips(rig):
    """The flask is the star: held steady in the walk, swung about in the dances. Hands never leave it, until it falls."""
    hands = {"l": np.array([172, -270, 206.]), "r": np.array([-172, -270, 206.])}
    def grip(p, n, t):
        b = t * 4; x = y = z = rx = ry = rz = 0.0; body = p["body"]; lean = body[0]
        if n == "walk": z = .006 * C(2 * TAU * t + .5); rx = -3; ry = -2.6 * S(TAU * t + .4)
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; x, z, ry, rz = .055 * s_, .09 + .03 * (1 - snap(b, .3)), 14 * s_, 10 * s_
        elif n == "pull": q = (t * 2) % 1; k = snap(q, .24) * (1 if t < .5 else -1); x, z, ry, rz = .05 * k, .05 + .05 * abs(k), 10 * k, 16 * k
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; y, z, rx = -.02 * o, .17 * o - .02 * (1 - o), -10 * o
        elif n == "bang": d = snap((t * 2) % 1, .22); y, z, rx = -.03 * d, .08 * (1 - d) - .02 * d, 12 * d - 6
        elif n == "stomp": g = 1 if int(b) % 2 else -1; u = math.sin(math.pi * (b % 1)); x, z, ry = -.03 * g * u, .07 * u, 12 * g * u
        elif n == "lunge": c = key(t, (0, 0.), (.4, 1.), (.62, 0.)); f = key(t, (.36, 0.), (.66, 1.), (1, .85)); y, z, rx = .05 * c - .10 * f, .13 * c - .02 * f, -12 * c + 14 * f
        elif n == "rise": z = .10 * (1 - ease(t)); rx = -14 * (1 - ease(t))
        elif n == "stun": x, z, ry, rx = .02 * S(TAU * t), -.02, 9 * S(TAU * t - .5), 5 * C(TAU * t)
        sh = np.array([x, y, z]) * H; W = R(rx, ry, rz); burst = 0
        if n == "die":      # thrown up, comes down in front, bursts into a bright puddle
            k = np.clip((t - .06) / .50, 0, 1); G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); g0 = FC.copy(); land = np.array([30, -330, 104.]); at = g0 * (1 - k) + land * k + np.array([0, 0, 300.]) * 4 * k * (1 - k) * .55; burst = ease((t - .56) / .12)
            at[2] = at[2] * (1 - burst) + 16 * burst; W = G[1].T @ R(110 * k * (1 - burst), 30 * k * (1 - burst), 0); q = rig.i["flask"]; sh = G[1].T @ (at - T[1]) - (FC - rig.at[1]); r = 1 + .75 * burst; p["flask"] = (W, sh, (r, r, 1 - .84 * burst))
        else: p["flask"] = (W, sh)
        for sd in "lr":
            a = rig.at[rig.i["arm_" + sd]]; h = hands[sd]; v0 = h - a; gd = 1 if sd == "l" else -1
            if n == "die": f = key(t, (.05, 0.), (.22, 1.), (.55, .9), (1, .6)); v1 = slerp3(v0, (gd * 260, -60, 150), f) * np.linalg.norm(v0) if f > 0 else v0; p["arm_" + sd] = align(v0, v1); continue
            v1 = FC + sh + W @ (h - FC) - a; st = float(np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .8, 1.25)); A = align(v0, v1); p["arm_" + sd] = (A, v1 - A @ v0)
        # the cushion stays level, a beat late
        if n != "die":
            G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body", "head")}); hd = G[rig.i["head"]]; e = Ro_(hd); p["tray"] = hd.T @ R(e[0] * .55, e[1] * .55, e[2])
        else: k = key(t, (.05, 0.), (.45, 1.)); p["tray"] = (R(-40 * k, 24 * k), np.array([.05 * k, .04 * k, .10 * math.sin(math.pi * k)]) * H)
    sp = [dict(bone="skirt", tip=(0, 0, -240), k=90, c=9, g=200, wind=.30, max=12)]
    m = Two(rig, H, stride=.42, foot=(82, 0, 0), hand=(.1, .8, -.5), springs=sp, lift=.030, lean=3, extra=grip, heavy=.55, squash=.8, slide=.4, wide=.6); m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .22
    c, ex = m.all(1.3 / 2.4 * H); return c, {**ex, "dye": 1.0}
def Ro_(M):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(M).as_euler("xyz", degrees=True)
