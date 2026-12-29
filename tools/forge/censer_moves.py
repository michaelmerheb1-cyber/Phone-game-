from crowdmoves import *
H = 857; FY = np.array([-160, -130, 552.])
class Monk(Two):
    def walk(s, t):
        """A procession: slow even steps, one hand up in blessing, the lamp swinging front to back a beat behind them."""
        D = s.D / s.H; duty = .56; a = TAU * t
        def step(u):      # the sole stays flat while it carries him
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, 12 * ease((k - .90) / .10)
            k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .35 + .65 * ease5(k))), .042 * math.sin(math.pi * k ** .8), 12 + 14 * S(math.pi * min(1, k / .5)) - 12 * ease(k / .5) - 9 * S(math.pi * np.clip((k - .4) / .6, 0, 1))
        p = {}; (fl, hl, pl), (fr, hr, pr) = step(t), step(t + .5); l, r, pt = (0, -fl, hl), (0, -fr, hr), (pl, pr); p["root"] = (np.eye(3), np.array([.012 * S(a + .15), 0, -.016 - .008 * C(2 * a - .5)]) * s.H); p["body"] = (R(6 + 2.2 * C(2 * a - .5), 4.5 * S(a + .15), 7 * C(a)), np.zeros(3), (1, 1, 1)); p["head"] = R(-3 + 4 * C(2 * a - 1.4), -4 * S(a - .4), -7 * C(a))
        q = C(a - .9); s.raw(p, "r", (.62, .72 + .26 * q, -.30 - .10 * abs(q)), (.50, .82 + .22 * q, .08 + .20 * q)); w = C(2 * a - 1.2); s.arm(p, "l", (.80, .55, -.12), (.12, .42 + .10 * w, 1.05))
        sl, s.slide = s.slide, 1.; s.feet(p, l, r, pt); s.slide = sl; s._x(p, "walk", t); s.lamp(p, -30 * C(a - 1.75), 5 * S(a - .6)); p["tassel"] = R(14 * C(2 * a - 1.6), 8 * S(a - .5)); return p
    def lunge(s, t):
        """Draws the lamp out to his side as far as the arm goes, turns after it, then swings it round across you in one wide arc."""
        c = key(t, (0, 0.), (.34, 1.), (.50, 1.06), (.62, 0.)); f = key(t, (.48, 0.), (.68, 1.)); e = key(t, (.80, 0.), (1, 1.)); m = math.sin(math.pi * f); over = math.sin(math.pi * np.clip((t - .67) / .18, 0, 1)); g = f * (1 - .45 * e)
        p = s.base(z=-.030 * c - .045 * g, x=-.045 * c + .035 * g, y=.05 * c - .15 * f, lean=-9 * c + 21 * g, roll=-13 * c + 9 * g + 3 * over, yaw=-14 * c + 38 * g + 7 * over); p["head"] = R(-6 * c - 14 * g, 10 * c, 28 * c - 26 * g)
        out, fo = np.array((1.25, .10, .22)), np.array((1.25, .05, .30)); u0, f0 = np.array((.62, .75, -.30)), np.array((.50, .85, .08)); u = u0 * (1 - c) * (1 - f) + out * c * (1 - f) + m * np.array((.35, 1.0, .05)) + g * np.array((-.70, .85, .05)) + (f - g) * u0; v = f0 * (1 - c) * (1 - f) + fo * c * (1 - f) + m * np.array((.40, 1.1, .10)) + g * np.array((-.95, .70, .15)) + (f - g) * f0
        s.raw(p, "r", tuple(u), tuple(v)); s.arm(p, "l", slerp3(slerp3((.62, .50, -.42), (.85, .55, .20), c), (1.0, -.55, -.10), g), slerp3(slerp3((.10, .62, .95), (.55, .80, .75), c), (.95, -.60, .35), g))
        s.feet(p, (.03 + .02 * c, -.12 * f + .02 * c, .05 * math.sin(math.pi * np.clip((t - .46) / .2, 0, 1))), (-.03 - .02 * c, .06 * f + .02 * c, 0), (-6 * f, 22 * g)); s.lamp(p, -52 * m, 62 * min(1, c) * (1 - f) + 18 * m - 50 * g * (1 - e) + 8 * over)
        return s._x(p, "lunge", t)
    def lamp(s, p, pitch, roll=0):      # the lamp hangs at this angle in the world
        G, T, _, _ = s.rig.solve(p); p["lamp"] = G[s.i["fore_r"]].T @ (R(z=0) @ R(pitch, roll))
    def raw(s, p, sd, up, fo): h = s.hold; s.hold = {}; s.arm(p, sd, up, fo); s.hold = h
    def die(s, t):
        """Knees go, he holds the lamp out one last time, folds over it; the lamp drops, tips and rolls away from his hand."""
        g = key(t, (0, 0.), (.10, 1.), (.28, 0.)); kn = key(t, (.12, 0.), (.38, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); tip = key(t, (.42, 0.), (.74, 1.), e=lambda u: u ** 2.0 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .74) / .16, 0, 1)); w = S(t * 26) * (1 - kn) * g
        ky = .60 * kn; sq = 1 - .42 * kn * (1 - .55 * tip); drop = 440 * (1 - sq) * kn
        W = R(82 * tip - 4 * b, 8 * tip, -10 * tip); p = {"root": (W, np.array([.02 * w * H, (.03 * g - .02 * kn - .12 * tip) * H, (.085 * tip ** 1.4 + .012 * b) * H])), "body": (R(-11 * g + 14 * kn * (1 - tip) - 6 * tip, 4 * w, 6 * w), np.array([0, 0, -drop * (1 - tip) - 40 * tip]), (1 + .10 * kn, 1 + .10 * kn, 1 - .02 * b)), "head": R(-16 * g + 26 * kn * (1 - tip) - 22 * tip + 8 * b, 0, 20 * tip)}
        s.raw(p, "r", slerp3(slerp3((.6, .75, -.30), (.5, .9, .05), kn), (.35, .35, 1), tip), slerp3(slerp3((.5, .85, 0), (.2, 1, .35), kn), (.1, .1, 1), tip)); s.arm(p, "l", slerp3(slerp3((.8, .3, .2 * g - .5), (.6, .6, -.6), kn), (.95, .1, .5), tip), slerp3(slerp3((.4, .7, .2), (.2, .8, -.8), kn), (.7, .0, .8), tip))
        for sd, h in (("l", 1), ("r", -1)):
            p["leg_" + sd] = (R(30 * kn * (1 - tip), 0, 8 * h * kn), np.array([8 * h * kn, 60 * kn * (1 - tip), 0]), (1, 1, 1 - .30 * kn * (1 - tip))); p["hem_" + sd] = (R(-6 * kn * (1 - tip)), np.array([0, 0, (drop - 60) * kn * (1 - tip) * .18]), (1 + .18 * kn * (1 - .6 * tip), 1 + .18 * kn * (1 - .6 * tip), sq))
        if t <= .44: s.lamp(p, 16 * g * math.sin(t * 20) + 10 * kn, 8 * w)
        else:      # it falls straight, knocks, lies down and rolls out to the side
            G, T, _, _ = s.rig.solve(p); L = s.i["lamp"]; q = s.rig.par[L]; at = T[q] + G[q] @ (s.at[L] - s.at[q])
            if not hasattr(s, "drop0") or s.drop0[0] > t: s.drop0 = (t, at.copy())
            t0, a0 = s.drop0; fl = min(1, (t - t0) / .12) ** 2; k = smooth_((t - t0 - .09) / .16); ro = ease((t - t0 - .20) / .34); kn1 = math.sin(math.pi * np.clip((t - t0 - .12) / .10, 0, 1)); hang = 447 * 1.0
            z = (a0[2] * (1 - fl) + 452 * fl) * (1 - k) + 98 * k + 14 * kn1; at1 = np.array([a0[0] - 60 * k - 260 * ro, a0[1] - 60 * k - 90 * ro, z]); Wl = R(z=-24 * k) @ R(x=-87 * k) @ R(z=-250 * ro); c0 = np.array([0, 0, -330.]); ax = Wl @ c0 - R(z=-24 * k) @ R(x=-87 * k) @ c0
            p["lamp"] = (G[q].T @ Wl, G[q].T @ (at1 - ax - at))
        return p
def smooth_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clips(rig):
    sp = [dict(bone="lamp", tip=(0, 0, -230), k=8, c=2.6, g=900, max=48, hang=True, floor=66), dict(bone="tassel", tip=(0, 0, -80), k=20, c=4, g=700, wind=.4, max=60, hang=True, stop=(0, -1, 0)),
          dict(bone="hem_l", tip=(20, 0, -330), k=70, c=8, g=300, wind=.55, max=20), dict(bone="hem_r", tip=(-20, 0, -330), k=70, c=8, g=300, wind=.55, max=20)]
    def carry_(up, fo):      # the lamp hand stays well out to the side, and only lifts in the dances
        h = max(0, up[2]); return (.60 + 1.25 * h, .75 - .45 * h, -.25 + .62 * h), (.55 + 1.5 * h, .80 - .40 * h, .60 * h)
    def push(p, n, t):      # knees carry the front of the robe along
        if n in ("walk", "sway", "stomp", "bang", "pull"):
            G, T, _, _ = rig.solve(p)
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-f[1], -f[2])); p["hem_" + sd] = R(-a * (.42 if n == "walk" else .30))
    m = Monk(rig, H, stride=.50, foot=(62, 0, 0), hand=(.35, -.12, -.95), springs=sp, lift=.03, lean=7, hold={"r": carry_}, extra=push, swing=.6, squash=.5, slide=.35, wide=.7, aw=.45); m.grow = 1.25; m.thick = .13
    c, x = m.all(1.6 / 2.4 * H); c["walk"] = (rig.bake(20, m.walk, True, sp[1:], speed=1.6 / 2.4 * H, fps=40), 2); c["lunge"] = (rig.bake(20, m.lunge, False, sp[1:], fps=24), 2); c["die"] = (rig.bake(28, m.die, False, [], fps=24), 2); x["deep"] = .40; return c, x
