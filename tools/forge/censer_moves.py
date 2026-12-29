from crowdmoves import *
H = 857; FY = np.array([-160, -130, 552.])
class Monk(Two):
    def lunge(s, t):
        """Swings the lamp far back over the shoulder, then brings it round like a flail."""
        c = key(t, (0, 0.), (.42, 1.), (.52, 1.05), (.64, 0.)); f = key(t, (.50, 0.), (.66, 1.), (.84, 1.), (1, .80))
        p = s.base(z=.012 * c - .05 * f, y=.05 * c - .17 * f, lean=-16 * c + 30 * f, roll=6 * c - 4 * f, yaw=-46 * c + 34 * f, sq=-.05 * c + .02 * f); p["head"] = R(-4 * c - 18 * f, 0, 36 * c - 26 * f)
        s.raw(p, "r", slerp3(slerp3((.6, .75, -.25), (.95, -.75, .55), c), (.15, 1, .25), f), slerp3(slerp3((.5, .85, 0), (.55, -.6, 1), c), (-.10, 1, .30), f)); s.arm(p, "l", slerp3(slerp3((.8, .2, -.6), (.7, .7, .1), c), (.95, -.45, .1), f), slerp3(slerp3((.4, .5, -.7), (.2, 1, .3), c), (.8, -.3, .4), f))
        s.feet(p, (.02, -.13 * f + .02 * c, .05 * math.sin(math.pi * np.clip((t - .46) / .2, 0, 1))), (-.01, .09 * f + .05 * c, 0), (-8 * f, 24 * f)); s.lamp(p, 58 * c - 78 * f, 12 * c)
        return s._x(p, "lunge", t)
    def lamp(s, p, pitch, roll=0):      # the lamp hangs at this angle in the world
        G, T, _, _ = s.rig.solve(p); p["lamp"] = G[s.i["fore_r"]].T @ (R(z=0) @ R(pitch, roll))
    def raw(s, p, sd, up, fo): h = s.hold; s.hold = {}; s.arm(p, sd, up, fo); s.hold = h
    def die(s, t):
        """Knees go, he holds the lamp out one last time, folds over it and lies still, a heap of cloth and wax."""
        g = key(t, (0, 0.), (.10, 1.), (.28, 0.)); kn = key(t, (.12, 0.), (.38, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); tip = key(t, (.42, 0.), (.74, 1.), e=lambda u: u ** 2.0 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .74) / .16, 0, 1)); w = S(t * 26) * (1 - kn) * g
        ky = .60 * kn; sq = 1 - .42 * kn * (1 - .55 * tip); drop = 440 * (1 - sq) * kn
        W = R(82 * tip - 4 * b, 8 * tip, -10 * tip); p = {"root": (W, np.array([.02 * w * H, (.03 * g - .02 * kn - .12 * tip) * H, (.085 * tip ** 1.4 + .012 * b) * H])), "body": (R(-11 * g + 14 * kn * (1 - tip) - 6 * tip, 4 * w, 6 * w), np.array([0, 0, -drop * (1 - tip) - 40 * tip]), (1 + .10 * kn, 1 + .10 * kn, 1 - .02 * b)), "head": R(-16 * g + 26 * kn * (1 - tip) - 22 * tip + 8 * b, 0, 20 * tip)}
        s.raw(p, "r", slerp3(slerp3((.6, .75, -.30), (.5, .9, .05), kn), (.35, .35, 1), tip), slerp3(slerp3((.5, .85, 0), (.2, 1, .35), kn), (.1, .1, 1), tip)); s.arm(p, "l", slerp3(slerp3((.8, .3, .2 * g - .5), (.6, .6, -.6), kn), (.95, .1, .5), tip), slerp3(slerp3((.4, .7, .2), (.2, .8, -.8), kn), (.7, .0, .8), tip))
        for sd, h in (("l", 1), ("r", -1)):
            p["leg_" + sd] = (R(30 * kn * (1 - tip), 0, 8 * h * kn), np.array([8 * h * kn, 60 * kn * (1 - tip), 0]), (1, 1, 1 - .30 * kn * (1 - tip))); p["hem_" + sd] = (R(-6 * kn * (1 - tip)), np.array([0, 0, (drop - 60) * kn * (1 - tip) * .18]), (1 + .18 * kn * (1 - .6 * tip), 1 + .18 * kn * (1 - .6 * tip), sq))
        if t <= .44: s.lamp(p, 16 * g * math.sin(t * 20) + 10 * kn, 8 * w)
        else:      # the lamp lies down beside his hand
            k = smooth_((t - .44) / .3); G, T, _, _ = s.rig.solve(p); L = s.i["lamp"]; q = s.rig.par[L]; at = T[q] + G[q] @ (s.at[L] - s.at[q]); lie = R(-84, 0, -20); wv = R(0) if k <= 0 else R(-84 * k, 0, -20 * k); z = max(at[2], 62 * k); p["lamp"] = (G[q].T @ wv, G[q].T @ np.array([0, 0, max(z - at[2], (1 - k) * max(0, 330 - at[2]))]))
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
            for sd in "lr": f = G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-f[1], -f[2])); p["hem_" + sd] = R(-a * .30)
    m = Monk(rig, H, stride=.50, foot=(62, 0, 0), hand=(.35, -.12, -.95), springs=sp, lift=.03, lean=7, hold={"r": carry_}, extra=push, swing=.6, squash=.5, slide=.35, wide=.7, aw=.45); m.grow = 1.25; m.thick = .13
    c, x = m.all(1.6 / 2.4 * H); c["lunge"] = (rig.bake(20, m.lunge, False, sp[1:], fps=24), 2); c["die"] = (rig.bake(28, m.die, False, [], fps=24), 2); x["deep"] = .40; return c, x
