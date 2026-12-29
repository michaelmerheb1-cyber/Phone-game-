from crowdmoves import *
import gait18 as g8
H = 857; FY = np.array([-160, -130, 552.])
class Monk(Two):
    def walk(s, t):
        """A procession: long even steps with a pause on each, bowed over, one hand up in blessing, the lamp swinging wide a beat behind."""
        a = TAU * t
        p, f = g8.gait(s, t, duty=.60, lift=.058, heel=-7, toe=20, bend=.8, low=.026, dip=.010, shift=.022, hip=(3, 6), sho=(6, 10), lean=9, nod=3, sq=.012, keep=.8)
        q = C(a - 1.0); s.raw(p, "r", (.74, .66 + .32 * q, -.28 - .10 * abs(q)), (.66, .78 + .28 * q, .10 + .22 * q)); w = C(2 * a - 1.9); s.arm(p, "l", (.80, .55, -.10 + .05 * w), (.12 + .10 * S(a - .8), .42 + .10 * w, 1.05))
        sl, s.slide = s.slide, 1.; s.feet(p, *f); s.slide = sl; s._x(p, "walk", t); s.lamp(p, -34 * C(a - 1.95), 9 + 18 * S(a - 1.3)); p["tassel"] = R(16 * C(2 * a - 2.2), 13 * S(a - 1.1)); return p
    def lunge(s, t):
        """Walks in with the lamp drawn out behind his side, turns after it and hangs, then whips it round across you in one wide arc and is pulled along by it."""
        c = key(t, (0, 0.), (.30, .92), (.50, 1.12), (.60, 0.)); f = g8.strike(t, .49, .62); e = key(t, (.80, 0.), (1, 1.)); m = math.sin(math.pi * f); over = math.sin(math.pi * np.clip((t - .62) / .22, 0, 1)); g = f * (1 - .45 * e); c1 = min(1, c)
        l, r, pt, cyc = g8.under(s, t, 2.53, stride=.50, duty=.60, lift=.042, heel=-6, toe=18); a = TAU * cyc; go = 1 - ease((t - .44) / .1)
        p = s.base(z=-.020 * c - .050 * g - .012 * over - .008 * go * C(2 * a - 1.15), x=-.045 * c + .035 * g + .012 * go * S(a), y=.03 * c - .11 * f, lean=-8 * c + 22 * g + 4 * over, roll=-13 * c + 10 * g + 5 * over, yaw=-24 * c + 44 * g + 12 * over); p["head"] = R(-6 * c - 14 * g, 10 * c, 32 * c - 28 * g - 6 * over)
        out, fo = np.array((1.25, -.10, .22)), np.array((1.25, -.20, .30)); u0, f0 = np.array((.62, .75, -.30)), np.array((.50, .85, .08)); u = u0 * (1 - c1) * (1 - f) + out * c1 * (1 - f) + m * np.array((.35, 1.0, .05)) + g * np.array((-.75, .85, .05)) + (f - g) * u0; v = f0 * (1 - c1) * (1 - f) + fo * c1 * (1 - f) + m * np.array((.40, 1.1, .10)) + g * np.array((-1.0, .65, .15)) + (f - g) * f0
        s.raw(p, "r", tuple(u), tuple(v)); s.arm(p, "l", slerp3(slerp3((.62, .50, -.42), (.85, .55, .20), c1), (1.0, -.55, -.10), g), slerp3(slerp3((.10, .62, .95), (.55, .80, .75), c1), (.95, -.60, .35), g))
        sl, s.slide = s.slide, 1.; s.feet(p, l, r, pt); s.slide = sl; s.lamp(p, -56 * m + 10 * c * S(t * 30) * (t < .49), 60 * c1 * (1 - f) + 18 * m - 56 * g * (1 - e) - 16 * over + 14 * math.sin(math.pi * np.clip((t - .84) / .16, 0, 1)))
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
            t0, a0 = s.drop0; fl = min(1, (t - t0) / .12) ** 2; k = smooth_((t - t0 - .09) / .16); ro = ease((t - t0 - .20) / .34); kn1 = math.sin(math.pi * np.clip((t - t0 - .12) / .10, 0, 1)); hang = 470.
            z = (a0[2] * (1 - fl) + 474 * fl) * (1 - k) + 137 * k + 14 * kn1; at1 = np.array([a0[0] - 60 * k - 260 * ro, a0[1] - 60 * k - 90 * ro, z]); Wl = R(z=-24 * k) @ R(x=-87 * k) @ R(z=-250 * ro); c0 = np.array([0, 0, -268.]); ax = Wl @ c0 - R(z=-24 * k) @ R(x=-87 * k) @ c0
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
