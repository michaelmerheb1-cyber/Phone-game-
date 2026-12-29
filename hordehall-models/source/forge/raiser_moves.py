from crowdmoves import *
SX, SY = -155, -218
def clips(rig):
    sp = [dict(bone="flame", tip=(0, 0, 60), k=200, c=11, g=0, wind=1.0, max=45), dict(bone="lantern", tip=(0, 0, -90), k=20, c=3, g=800, max=35, hang=True, stop=(0, -1, 0)), dict(bone="hem_l", tip=(10, 0, -200), k=90, c=9, g=200, wind=.35, max=16), dict(bone="hem_r", tip=(-10, 0, -200), k=90, c=9, g=200, wind=.35, max=16)]; H = 860; hold = np.array([SX, SY, 430.])
    def hand(p, T_, W):
        """The staff goes where it is told, the right hand holds on to it."""
        a = rig.at[rig.i["arm_r"]]; e = rig.at[rig.i["fore_r"]]; G, T, _, _ = rig.solve({k: v for k, v in p.items() if k in ("root", "body")}); B = rig.i["body"]; sh = T[B] + G[B] @ (a - rig.at[B]); l1, l2 = np.linalg.norm(e - a), np.linalg.norm(hold - e); d = T_ - sh; L = min(np.linalg.norm(d), (l1 + l2) * .995); u = unit(d); h = np.array([-1., .25, -.35]); h = unit(h - u * (h @ u)); ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); K = sh + u * l1 * ca + h * l1 * math.sqrt(max(0, 1 - ca * ca)); E = sh + u * L
        W1 = align(G[B] @ (e - a), K - sh) @ G[B]; W2 = align(W1 @ (hold - e), E - K) @ W1; p["arm_r"] = G[B].T @ W1; p["fore_r"] = W1.T @ W2; g0 = p.get("root", (np.eye(3), np.zeros(3)))[0]; r0 = p.get("root", (0, np.zeros(3)))[1]; p["staff"] = (g0.T @ W, g0.T @ (E - rig.at[0] - r0) - (rig.at[rig.i["staff"]] - rig.at[0]))
    def x(p, n, t):
        b = t * 4; r = p["root"][1]
        if n == "walk":      # planted with the left step, swung forward with the right
            D = m.D; u = (t + .02) % 1
            if u < .55: k = u / .55; y, z = -D * .55 * (.5 - k), 0
            else: k = (u - .55) / .45; y, z = -D * .55 * (-.5 + ease5(k)), .05 * H * math.sin(math.pi * k)
            hand(p, hold + [0, y * .8 - 30, z], R(-(y * .10), 0, 0))
        elif n == "sway": s_ = math.tanh(2.2 * C(math.pi * b)) / .976; hand(p, hold + [40 + 55 * s_, 20, 205 - 40 * snap(b, .3)], R(0, 33 * s_, 0))
        elif n == "pull": d = snap(b / 2 % 1, .24); hand(p, hold + [0, -10, 70 * (1 - d)], R(4 * d, 0, 0))
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; hand(p, hold + [-30 * o, 0, 190 * o], R(-6 * o, -14 * o, 0))
        elif n == "bang": d = snap(t * 2, .22); hand(p, hold + [0, -20, 50 * (1 - d)], R(-3 + 6 * d))
        elif n == "stomp": q = b % 1; u = math.sin(math.pi * q); hand(p, hold + [0, 0, 60 * u], R(0, 6 * u, 0))
        elif n in ("lunge", "die"): return
        elif n == "rise": k = ease5(min(1, t / .72)); hand(p, hold + [0, 0, -1.02 * (1 - k) * H], R(0, 0, 0))
        else: hand(p, hold + [0, 0, 0], R(5 * C(TAU * t), 6 * S(TAU * t), 0))
        if n in ("walk", "sway", "stomp", "pull"):
            G, T, _, _ = rig.solve(p)
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); p["hem_" + sd] = R(-math.degrees(math.atan2(-f[1], -f[2])) * .22)
    class Old(Two):
        def sway(s, t):
            """The staff goes up over his head and swings from side to side there, its green light drawing one arc through the hall with all the others."""
            b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30); p = s.base(z=-.035 * dip, x=-.015 * side, lean=-3 + 4 * dip, roll=9 * side, yaw=6 * side, sq=.05 * dip); p["head"] = R(-9 + 9 * dip, 4 * side, 5 * side)
            s.arm(p, "l", (.55 - .25 * side, .25, 1), (-.10 + .55 * side, .15, 1)); tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.012, 0, .035 * tl ** 2), (-.012, 0, .035 * tr ** 2), (12 * tl, 12 * tr), (10, -10)); return s._x(p, "sway", t)
        def lunge(s, t):
            """Heaves the staff up over his shoulder, hangs there, swings the burning end round and down across him."""
            c = key(t, (0, 0.), (.42, 1.), (.54, 1.06), (.65, 0.)); f = key(t, (.54, 0.), (.66, 1.), (.84, 1.), (1, .80)); j = f * math.sin(t * 70) * (1 - ease((t - .66) / .2)) * 1.2
            p = s.base(z=.015 * c - .075 * f, y=.07 * c - .15 * f, lean=-19 * c + 10 * f + j, yaw=22 * c - 20 * f, sq=-.05 * c + .05 * f); p["head"] = R(4 * c + 12 * f, 0, -12 * c + 26 * f)
            s.arm(p, "l", slerp3(slerp3((.8, .3, -.6), (.65, .75, .55), c), (.95, .15, -.10), f), slerp3(slerp3((.4, .6, -.5), (.1, .8, 1), c), (.75, .5, -.2), f)); s.feet(p, (.02, -.14 * f + .03 * c, .06 * math.sin(math.pi * np.clip((t - .48) / .2, 0, 1))), (-.02, .06 * f + .04 * c, 0), (-10 * c, 18 * f))
            r = p["root"][1]; hand(p, hold + r * .8 + [-34 * c + -60 * f, 110 * c - 290 * f, 250 * c + -40 * f], R(z=45 * f ** 1.6) @ R(-46 * c + 94 * f, 4 * c, 0)); return p
        def die(s, t):
            """His strength goes: sags on the staff, slides down it, sits, then tips over sideways and the staff clatters the other way."""
            g = key(t, (0, 0.), (.10, 1.), (.26, 0.)); sit = key(t, (.10, 0.), (.46, 1.), e=lambda u: u ** 1.4 if u > 0 else 0); tip = key(t, (.52, 0.), (.80, 1.), e=lambda u: u ** 2 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .80) / .14, 0, 1)); b1 = math.sin(math.pi * np.clip((t - .46) / .10, 0, 1))
            dn = 92 * sit; p = {"root": (R(0, 80 * tip - 5 * b, 0), np.array([-.05 * tip, .06 * sit, .135 * tip ** 1.3 + .012 * b]) * H + [0, 0, -dn * (1 - tip * .55)]), "body": (R(-9 * g + 17 * sit * (1 - .6 * tip), 3 * S(t * 30) * g, 0), np.zeros(3), (1 + .05 * sit + .04 * b1, 1 + .05 * sit + .04 * b1, 1 - .05 * sit - .06 * b1)), "head": R(-12 * g + 30 * sit - 8 * tip + 8 * b1, 14 * tip - 8 * b, 0)}
            s.arm(p, "l", slerp3(slerp3((.8, .3, .1 * g - .6), (.75, .45, -.8), sit), (.7, .75, -.2), tip), slerp3(slerp3((.4, .6, -.3), (.2, .8, -.6), sit), (.3, .9, .1), tip))
            for sd, h in (("l", 1), ("r", -1)): p["leg_" + sd] = (R(-58 * sit * (1 - .45 * tip), 0, 12 * h * sit), np.array([8 * h, -34, 26]) * sit, (1, 1, 1 - .12 * sit)); p["hem_" + sd] = (R(-20 * sit), np.zeros(3), (1.06, 1.06, 1 - .10 * sit))
            hand(p, hold + [16 * sit, 20 * sit, 40 * g - 60 * sit], R(-5 * sit, 0, 0)); fl = key(t, (.50, 0.), (.82, 1.), e=lambda u: u ** 2.2 if u > 0 else 0); k = ease((t - .48) / .14)
            if k > 0:      # he lets go
                s.arm(p, "r", slerp3((.7, .8, -.1), (.75, .55, -.5), ease((t - .5) / .3)), slerp3((.1, 1, .1), (.3, .85, -.4), ease((t - .5) / .3))); W = R(0, -86 * fl + 3 * b, -10 * fl) @ R(-5); base_ = np.array([SX + 6, SY + 20, 26 * fl]); at = base_ + W @ np.array([0, 0, 370 + 60 * fl]); r0 = p["root"]; p["staff"] = (r0[0].T @ W, r0[0].T @ (at - rig.at[0] - r0[1]) - (rig.at[rig.i["staff"]] - rig.at[0]))
            return p
    m = Old(rig, H, stride=.50, foot=(92, 0, 0), hand=(.40, -.18, -.9), springs=sp, lift=.035, lean=9, heavy=.4, swing=.6, hold={}, extra=x, aw=.4); m.grow = 1.10; m.thick = .16; c, x_ = m.all(1.4 / 2.6 * H); c["lunge"] = (rig.bake(20, m.lunge, False, sp, fps=24), 2); c["die"] = (rig.bake(28, m.die, False, sp[:1], fps=24), 2); return c, x_
