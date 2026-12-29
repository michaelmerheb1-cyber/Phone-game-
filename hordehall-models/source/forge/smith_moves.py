from carriers3_moves import *
import smith as m_
D = m_.HAMMER; GR, d0, HC = np.array(D["grip"]), np.array(D["d"]), np.array(D["head"]); REST = math.degrees(math.atan2(d0[1], d0[2]))      # how far it leans back
def tilt(deg, side=0): return R(deg + REST, 0, 0) @ R(0, side, 0)      # 0 = straight up, 90 = pointing at the hero
class Smith(Worker):
    def lunge(s, t):
        """Both hands on the shaft, up and far behind him, a held breath, down on the floor before him, and the head bounces."""
        c, f, b = beats(t, 1); st = .06 * S(math.pi * np.clip((t - .50) / .17, 0, 1)); p = s.base(z=-.05 * c - .10 * f + .02 * b, y=.06 * c - .16 * f, lean=-20 * c + 40 * f - 6 * b, yaw=-16 * c + 6 * f, sq=.04 * c + .06 * f - .05 * b); p["head"] = R(14 * c - 26 * f, 0, 12 * c)
        s.feet(p, (.02, -.17 * f + .02 * c, st), (-.02, .08 * f + .02 * c, 0), (-8 * c - 4 * f, 26 * f), (8, -8)); return s._x(p, "lunge", t)
    def die(s, t):
        """The hammer was the heavier of the two: it drags him over backwards, hits first, and he sits down and drops beside it."""
        g = key(t, (0, 0.), (.12, 1.), (.26, .4), (.4, 0.)); k = key(t, (.12, 0.), (.50, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); j = math.sin(math.pi * np.clip((t - .50) / .20, 0, 1)); H_ = s.H
        p = {"root": (R(-84 * k + 6 * j, 0, -10 * k), np.array([.02 * k, .02 * g + .30 * k, .155 * k ** 1.4 + .022 * j]) * H_), "body": (R(-10 * g + 6 * (1 - k) * k, 8 * g, 0), np.zeros(3), (1 + .04 * j, 1 + .04 * j, 1 - .06 * j)), "head": R(key(t, (0, 0.), (.12, -16.), (.46, 24.), (.60, -12.), (.85, 6.)), 14 * k, 0)}
        f = key(t, (0, 0.), (.16, .8), (.46, 1.), (.64, .5), (1, .42)); s.arm(p, "l", slerp3((.6, .2, -.8), (1., .5, .5), f), slerp3((.3, .5, -.8), (.7, .7, .5 - .6 * k), f)); s.arm(p, "r", slerp3((.6, .2, -.8), (1., -.1, .5), max(f, k * .8)), slerp3((.3, .9, .2), (.9, .3 - .3 * k, .4), max(f, k * .8)))
        for sd, q, o in (("l", 1, 0.), ("r", -1, .07)): u = key(t - o, (.05, 0.), (.30, 1.), (.56, .42), (.80, .16)); p["leg_" + sd] = R(-60 * u, 0, 6 * q * k); p["shin_" + sd] = R(52 * u); p["foot_" + sd] = R(16 * k)
        return s._x(p, "die", t)
def clips(rig):
    i, at = rig.i, rig.at; elbows(rig); rest = tilt(-REST)
    def x(p, n, t):
        b = t * 4; sx = sy = sz = ry = rz = 0.; ang = -REST      # shift in body heights, how the hammer leans
        G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]
        if n == "die":
            fly = np.clip((t - .06) / .40, 0, 1); q = fly ** 1.7; bn = math.sin(math.pi * np.clip((t - .46) / .18, 0, 1)); hc = HC * (1 - q) + np.array([-300, 490, 100.]) * q + np.array([0, 0, 150.]) * 4 * fly * (1 - fly) * .5 + np.array([0, 0, 30.]) * bn; W = R(-(100 - REST) * q + 8 * bn, 0, -12 * q); place(rig, p, "thing", HC, hc, W); return
        if n == "walk": sy, sz, ang, ry = -.012 * C(2 * TAU * t - 1.0), .012 * C(2 * TAU * t - 1.3), -REST + 5.5 * C(2 * TAU * t - 1.7), -4 * S(TAU * t - .5); a = C(TAU * t - .15); s = m; s.arm(p, "l", (.55, S(-1.1 * a) - .02, -.95 * C(.9 * a)), (.16, S(-1.1 * a + .55 + .25 * max(0, -a)) + .05, -.9)); 
        elif n == "sway": u = 1 - snap(b, .3); sd = math.tanh(2.2 * C(math.pi * b)) / .976; sx, sz, ang, ry = .05 * sd, .06 + .20 * u, -12 + 8 * (1 - u), 14 * C(math.pi * b - .6)
        elif n == "pull": k = snap((t * 2) % 1, .24); g = 1 if t < .5 else -1; sz, ang, ry = .04 + (.22 * k if g > 0 else -.06 * k), -14, 8 * k * g
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; sx, sz, ang, ry = -.03 * o, .26 * o - .02, -REST + 26 * o, -10 * o
        elif n == "bang": k = snap((t * 2) % 1, .22); sy, sz, ang = -.06 * k, .24 * (1 - k) - .04 * k, -20 * (1 - k) + 34 * k
        elif n == "stomp": g = 1 if int(b) % 2 == 0 else -1; u = math.sin(math.pi * min(1, (b % 1) / .92)) if (b % 1) < .92 else 0; sz, ang, ry = .04 + (.20 * u if g > 0 else .03 * u), -18, 9 * g * u
        elif n == "rise": k = 1 - ease(t); sz, ang = .10 * k, -REST - 10 * k
        elif n == "stun": sx, ang, ry = .03 * S(TAU * t), -REST + 10 * C(TAU * t), 14 * S(TAU * t - .5)
        if n == "lunge":
            c, f, hit = beats(t, 1); up = key(t, (0, 0.), (.32, 1.), (.50, 1.05), (.62, .80), (.70, 0.), (1, 0.)); dn = key(t, (.50, 0.), (.70, 1.), (.80, 1.), (1, .62))
            E = GR + up * np.array([176, 60, 250.]) + dn * np.array([226, -236, -112.]) + np.array([0, -6, 34.]) * hit; ang = -REST - 40 * up * (1 - dn) + (REST + 122) * dn - 15 * hit; W = tilt(ang) @ np.eye(3); place(rig, p, "thing", GR, E, W); lo = min(1, up + dn) if t < .8 else 1 - .0 * t
            m.reach(p, "r", E - W @ d0 * 46 * lo - W @ (GR - at[i["hand_r"]]), turn=None); tl = E - W @ d0 * (92 + 34 * lo)      # low on the shaft, so a good length of it shows between fists and head
            k = ease(t / .22); a0 = TB + GB @ (at[i["hand_l"]] - at[1]); m.reach(p, "l", a0 * (1 - k) + tl * k + np.array([0, -60, 0]) * math.sin(math.pi * k)); return
        e = Ro_(GB); W = R(e[0] * .5, e[1] * .6, e[2]) @ tilt(ang) @ R(0, ry, rz); hd = GR - at[i["hand_r"]]; E = TB + GB @ (GR - at[1] + np.array([sx, sy, sz]) * H); place(rig, p, "thing", GR, E, W); m.reach(p, "r", E - GB @ hd)
    m = Smith(rig, H, stride=.71, foot=(86, 0, 0), springs=[dict(bone="skirt", tip=(0, 0, -120), k=150, c=14, g=200, wind=.25, max=12)], lift=.062, lean=5, extra=x, heavy=.35, squash=.8, slide=.4, wide=.7, aw=.25)
    for sd in "lr": m.fore[sd] = unit(at[i["hand_" + sd]] - at[i["fore_" + sd]])
    m.thick = .22; m.slow = True; return m.all(1.3 / 1.9 * H)
