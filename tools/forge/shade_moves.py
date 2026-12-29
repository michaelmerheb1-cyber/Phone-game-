from crowdmoves import *
H = 975
class Shade(Two):
    """No feet: it hangs over the floor on its own smoke. The tail trails, the arms reach."""
    def sway(s, t):
        """One long flame: the wave starts at the tail and runs up through the body to the hands, and it licks up tall between the beats."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        lick = 1 - dip; p = s.base(z=.020 * lick, x=-.030 * C(a), lean=-3 + 5 * dip, roll=16 * C(a - .15), yaw=8 * C(a - .1), sq=.09 * dip - .09 * lick); p["head"] = (R(-12 + 8 * dip, 10 * C(a - .5), 5 * C(a - .3)), np.zeros(3), (1, 1, 1 + .07 * lick))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.55 + .35 * g * C(a - .4), .05, 1), (.10 + .80 * g * C(a - .9), .0, 1))
        s._x(p, "sway", t); p["tail1"] = R(6 * dip, -22 * C(a + .4), 8 * S(a)); p["tail2"] = R(10 * C(2 * a), -34 * C(a + 1.1), 12 * C(a)); p["crest"] = R(-6 + 10 * dip, 16 * C(a - 1.8)); s.reach_(p); return p
    def tail(s, p, n, t):
        a = TAU * t; b = p.get("body"); L = 0
        if isinstance(b, tuple): v = b[0] @ np.array([0, 0, 1.]); L = math.degrees(math.atan2(-v[1], v[2])); r = math.degrees(math.atan2(v[0], v[2]))
        k = {"walk": 1, "run": 1, "sway": 2, "pull": 1, "bang": 1, "star": 2, "stomp": 2, "stun": 1}.get(n)
        if k is None: return
        w = 1.0 if n in ("walk", "run") else 1.35; q = a * k; L = -L * .5 if n == "run" else L
        p["tail1"] = R(-L * .45 + 7 * w * S(q - .6), -r * .55 + 9 * w * S(q * (1 if n in ("walk", "run") else .5) - .9), 10 * C(q)); p["tail2"] = R(-L * .25 + 13 * w * S(q - 1.7), -r * .25 + 17 * w * S(q * (1 if n in ("walk", "run") else .5) - 2.0), 14 * C(q - 1))
    def _x(s, p, n, t): s.tail(p, n, t); return p
    def walk(s, t):
        """One long slow wave: it hangs back, gathers, then pours itself forward. One hand gropes ahead, then the other; the tail comes after."""
        a = TAU * t; y = -.075 * S(a); sp = C(a)      # sp: how fast it is pouring forward
        p = s.base(z=.014 + .016 * S(a - .6), y=y, lean=13 + 12 * sp, roll=4 * S(a / 1 + .6), yaw=9 * S(a), sq=.05 * sp); p["head"] = R(-25 - 7 * C(a - .7), -5 * S(a + .4), -8 * S(a - .3)); L = 13 + 12 * sp
        p["tail1"] = R(-L * .55 + 15 * C(a - 1.0), 9 * S(a - .9), 10 * S(a)); p["tail2"] = R(-L * .25 + 24 * C(a - 1.9), 17 * S(a - 1.9), 14 * S(a - 1))
        for sd, g in (("l", 0), ("r", .5)):
            u = (t + g) % 1; q = ease(u / .42) if u < .42 else 1 - ease((u - .42) / .58); h = math.sin(math.pi * np.clip(u / .5, 0, 1))      # reach out over the top, close on nothing, draw back low
            s.arm(p, sd, slerp3((.80, -.10, -.55), (.62, .95, -.05 + .30 * h), q), slerp3((.45, .30, -.80), (.05, 1, -.10 + .45 * h), q))
        return p
    def run(s, t):
        a = TAU * t; p = s.base(z=.03 + .008 * S(2 * a), lean=40 + 2 * C(2 * a), roll=5 * S(a)); p["head"] = R(-26); 
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.75, .75, .30 + .12 * S(a) * g), (.12, 1, .22 - .12 * S(a) * g))
        return s._x(p, "run", t)
    def lunge(s, t):
        """Draws itself up tall and wide with both claws high, hangs, then falls on him."""
        c = key(t, (0, 0.), (.42, 1.), (.54, 1.06), (.64, 0.)); f = key(t, (.52, 0.), (.66, 1.12), (.74, .94), (.82, 1.), (1, .45)); j = c * math.sin(t * 70) * .7
        p = s.base(z=.10 * c - .05 * f, y=.09 * c - .27 * f, lean=-22 * c + 52 * f, roll=j, sq=-.12 * c); p["head"] = (R(-10 * c - 30 * f), np.zeros(3), (1 + .10 * f, 1 + .14 * f, 1 + .08 * c)); p["tail1"] = R(24 * c - 34 * f); p["tail2"] = R(30 * c - 26 * f, 12 * c); p["crest"] = R(-20 * c + 34 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.85, .25, -.45), (.95, -.25, .75), c), (.45, 1, -.05), f), slerp3(slerp3((.35, .55, -.75), (.55, .15, 1), c), (.0, 1, -.50), f))
        return p
    def die(s, t):
        """Spins, is drained into the floor from below, and the mask drops where it stood."""
        g = key(t, (0, 0.), (.12, 1.), (.26, .2)); k = key(t, (.12, 0.), (.72, 1.), e=lambda u: u ** 1.35 if u > 0 else 0); tw = 420 * k ** 1.4; z = 1 - .965 * k; wd = 1 + .18 * math.sin(math.pi * min(1, k * 1.2)) - .35 * k + 1.1 * key(t, (.60, 0.), (.80, 1.)); H_ = s.H
        up = lambda h: h * z      # every height shrinks toward the floor
        p = {"root": np.eye(3), "body": (R(-14 * g, 6 * g, tw), np.array([0, 0, up(440) - 440 + 6 * k]), (wd, wd, z)), "head": (R(-10 * g + 10 * k, 0, -tw * .25), np.array([0, 0, up(600) - up(440) - 160]), (wd * (1 - .12 * k), wd * (1 - .12 * k), z)), "tail1": (R(0, 0, tw * .3), np.array([0, 0, up(360) - up(440) + 80]), (wd * 1.1, wd * 1.1, z)), "tail2": (R(0, 0, tw * .3), np.array([0, 0, up(170) - up(360) + 190]), (1 + 2.0 * k, 1 + 2.0 * k, z)), "crest": (R(20 * g, 0, 0), np.array([0, 0, up(900) - up(600) - 300]), (1, 1, z))}
        for sd, h in (("l", 1), ("r", -1)):
            s.arm(p, sd, slerp3((.85, .3, .1 + .5 * g), (.9, .15, 1), k), slerp3((.4, .6, .3), (.15, .1, 1), k)); q = 1 - .86 * key(t, (.45, 0.), (.80, 1.)); p["arm_" + sd] = (p["arm_" + sd], np.array([-20 * h * k, 0, up(596) - up(440) - 156]), (q, q, q)); G, T, _, _ = s.rig.solve(p); i, a_ = s.i["fore_" + sd], s.i["arm_" + sd]; v = s.at[i] - s.at[a_]; p["fore_" + sd] = (p["fore_" + sd], v * q - v, (q, q, q))
        # the mask keeps to the head, then falls on its own and lies face up
        d = key(t, (.30, 0.), (.62, 1.), e=lambda u: u ** 2 if u > 0 else 0); G, T, _, _ = s.rig.solve({b: v for b, v in p.items() if b != "mask"}); b = abs(math.sin(math.pi * np.clip((t - .62) / .16, 0, 1))) * .035 + abs(math.sin(math.pi * np.clip((t - .78) / .10, 0, 1))) * .012; i, h = s.i["mask"], s.i["head"]
        A = T[h] + G[h] @ (s.at[i] - s.at[h]); W0 = G[h]; at = np.array([10, -190, 716.]) * (1 - .0) ; E = np.array([14, -200, 34 + b * H_]); zf = 716 * (1 - d) + E[2] * d; at = np.array([14 * d, -120 * (1 - d) - 200 * d, zf]); W = R(-84 * d + 10 * math.sin(t * 30) * (1 - d) * d, 14 * d * (1 - d) * 4, 18 * d) @ R(-14 * g)
        p["mask"] = (G[h].T @ W, G[h].T @ (at - T[h]) - (s.at[i] - s.at[h])); return p
    def rise(s, t):
        """Pours up out of the floor and unwinds."""
        k = ease5(min(1, t / .78)); z = .04 + .96 * k; o = math.sin(math.pi * np.clip((t - .62) / .38, 0, 1)); tw = -300 * (1 - k); wd = 1 + .5 * (1 - k) - .06 * o; up = lambda h: h * z
        p = {"body": (R(-8 * o, 0, tw), np.array([0, 0, up(440) - 440.]), (wd, wd, z)), "head": (R(16 * (1 - k) - 10 * o), np.array([0, 0, up(600) - up(440) - 160]), (1, 1, max(z, .3))), "tail1": (np.eye(3), np.array([0, 0, up(360) - up(440) + 80]), (wd, wd, z)), "tail2": (np.eye(3), np.array([0, 0, up(170) - up(360) + 190]), (1, 1, z)), "crest": (np.eye(3), np.array([0, 0, 300 * max(z, .3) - 300]), (1, 1, max(z, .3)))}
        q = .25 + .75 * ease(t / .6)
        for sd in "lr": s.arm(p, sd, slerp3((.5, .3, 1), (.85, .25, -.45), ease((t - .35) / .6)), slerp3((.2, .3, 1), (.35, .55, -.75), ease((t - .4) / .6))); p["arm_" + sd] = (p["arm_" + sd], np.array([0, 0, up(596) - up(440) - 156]))
        return p
def clips(rig):
    m = Shade(rig, H, stride=.62, foot=(40, 0, 0), hand=(.55, -.72, -.62), springs=[dict(bone="crest", tip=(20, 20, 90), k=130, c=8, g=0, wind=.5, max=34)], lift=0, lean=8, aw=.75, squash=1.0); m.grow = 1.3
    c, x = m.all(1.6 / 2 * H); c["walk"] = (rig.bake(36, m.walk, True, m.sp, speed=780, fps=30), 2); c["run"] = (rig.bake(16, m.run, True, m.sp, speed=1500, fps=36), 2); c["die"] = (rig.bake(28, m.die, False, [], fps=24), 2); c["lunge"] = (rig.bake(20, m.lunge, False, [], fps=24), 2); c["rise"] = (rig.bake(16, m.rise, False, [], fps=22), 2); x["deep"] = .0; x["stride"] = 1.7; x["run_stride"] = 2.4; return c, x
