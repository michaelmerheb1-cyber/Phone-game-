from crowdmoves import *
DY = -162
def clips(rig):
    # the door is a partner: it stays in front in the walk, and goes up and round in the dances. Hands never leave it.
    hands = {"l": np.array([200, -140, 350.]), "r": np.array([-200, -140, 350.])}; d0 = rig.at[rig.i["door"]]; b0 = rig.at[rig.i["body"]]
    def grip(p, n, t):
        q = {"walk": lambda: (0, 0, .012 * C(2 * TAU * t), 0, 2.5 * S(TAU * t), 0)}.get(n)
        b = t * 4
        if n == "walk": x, y, z, rx, ry, rz = 0, 0, .010 * C(2 * TAU * t), -2, -2.0 * S(TAU * t), 2 * C(TAU * t)
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; x, y, z, rx, ry, rz = .05 * s_, 0, .12 + .03 * (1 - snap(b, .3)), 0, 15 * s_, 6 * s_
        elif n == "pull": q = (t * 2) % 1; k = snap(q, .24) * (1 if t < .5 else -1); x, y, z, rx, ry, rz = .02 * k, -.02, .05, 0, 9 * k, 20 * k
        elif n == "star": q = b % 1; o = math.sin(math.pi * q) ** .8; x, y, z, rx, ry, rz = 0, -.02, .20 * o - .02 * (1 - o), -10 * o, 8 * o * (1 if int(b) % 2 else -1), 0
        elif n == "bang": q = (t * 2) % 1; d = snap(q, .22); x, y, z, rx, ry, rz = 0, -.02, .04 * (1 - d), -8 + 16 * d, 0, 0
        elif n == "stomp": q = b % 1; g = 1 if int(b) % 2 else -1; u = math.sin(math.pi * q); x, y, z, rx, ry, rz = 0, 0, .06 * u, 0, 12 * g * u, 10 * g * u
        elif n == "lunge": c = key(t, (0, 0.), (.4, 1.), (.62, 0.)); f = key(t, (.36, 0.), (.66, 1.), (1, .85)); x, y, z, rx, ry, rz = 0, .05 * c - .12 * f, .08 * c, 12 * c - 16 * f, 0, 0
        elif n == "die": f = key(t, (0, 0.), (.3, 1.), (1, 1.)); x, y, z, rx, ry, rz = .02 * f, -.03 * f, .05 * f, 6 * f, 5 * f, 0
        elif n == "rise": x, y, z, rx, ry, rz = 0, 0, .10 * (1 - ease(t)), 0, 0, 0
        else: x, y, z, rx, ry, rz = 0, 0, -.01, 3, 5 * S(TAU * t), 4 * C(TAU * t)
        W = R(rx, ry, rz); sh = np.array([x, y, z]) * 752; p["door"] = (W, sh)
        for sd in "lr":
            a = rig.at[rig.i["arm_" + sd]]; h = hands[sd]; to = d0 + sh + W @ (h - d0); v0, v1 = h - a, to - a; st = float(np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .8, 1.3)); p["arm_" + sd] = (align(v0, v1), np.zeros(3), (1, st, 1)); p.pop("fore_" + sd, None)
            e = to - a - align(v0, v1) @ (v0 * [1, st, 1]); p["arm_" + sd] = (p["arm_" + sd][0], e * .8, p["arm_" + sd][2])
    m = Two(rig, 752, stride=.60, foot=(92, 0, 0), hand=(.3, .9, -.3), lift=.045, lean=4, extra=grip, heavy=.35); m.arm = lambda *a, **k: None; m.armrest = lambda *a, **k: None; m.thick = .20
    return m.all(1.8 / 1.8 * 752)
