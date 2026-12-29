from crowdmoves import *
KEG = ("keg0", "keg1", "keg2")
class Ogre(Two):
    def lunge(s, t):
        """Heaves both fists over its head and hangs there, then drops its whole weight on them."""
        c = key(t, (0, 0.), (.40, 1.), (.54, 1.08), (.66, 0.)); f = key(t, (.54, 0.), (.68, 1.), (.88, 1.), (1, .8)); hit = math.sin(math.pi * np.clip((t - .67) / .16, 0, 1))
        p = s.base(z=.015 * c - .085 * f - .02 * hit, y=.055 * c - .13 * f, lean=-17 * c + 40 * f, sq=-.05 * c + .07 * f + .04 * hit); p["head"] = R(12 * c - 30 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.85, .2, -.6), (.62, .05, .95), c), (.42, .95, -.30), f), slerp3(slerp3((.4, .45, -.75), (.15, -.30, 1.0), c), (.05, .80, -.80), f))
        q = math.sin(math.pi * np.clip((t - .50) / .18, 0, 1)); s.feet(p, (.03, -.10 * f, .035 * q), (-.03, .05 * f, 0), (-4 * f, 16 * f), (8, -8)); return s._x(p, "lunge", t)
    def die(s, t):
        """The fuse flares and it swells; the kegs blow off its back, it is knocked onto its seat, sits a moment and tips over."""
        H = s.H; w = key(t, (0, 0.), (.22, 1.), (.27, 0.)); bl = key(t, (.24, 0.), (.62, 1.), e=lambda u: max(0, u)); sit = key(t, (.24, 0.), (.44, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); b1 = math.sin(math.pi * np.clip((t - .44) / .12, 0, 1)); tip = key(t, (.62, 0.), (.86, 1.), e=lambda u: u ** 2 if u > 0 else 0); b2 = math.sin(math.pi * np.clip((t - .86) / .14, 0, 1)); j = w * math.sin(t * 190)
        pv = np.array([0, .10, .0]) * H; W = R(-12 * sit * (1 - tip) + 0 * tip, 0, 0); roll = R(0, 84 * tip - 4 * b2, 0); G = roll @ W
        # sitting: hips on the floor. Lying: the body's side on the floor
        p = {"root": (G, np.array([.010 * j + (.02 - .30) * tip, .13 * sit - .03 * tip, -.135 * sit * (1 - tip) + .235 * tip ** 1.4 - .015 * b1 + .012 * b2]) * H), "body": (R(-7 * w + 14 * key(t, (.24, 0.), (.32, 1.), (.50, 0.)) + 6 * b1), np.zeros(3), (1 + .11 * w + .05 * b1, 1 + .11 * w + .05 * b1, 1 + .05 * w - .05 * b1)), "head": R(-16 * w + key(t, (.24, 0.), (.34, 28.), (.54, -10.), (.64, 14.), (1, 10.)), -14 * tip, 6 * j)}
        for sd, g in (("l", 1), ("r", -1)):
            s.arm(p, sd, slerp3(slerp3((.85, .2, -.6), (.95, .1, .35), w), slerp3((.95, .35, -.45), (.85, .6, -.1), tip), sit), slerp3(slerp3((.4, .45, -.75), (.55, .3, .8), w), slerp3((.55, .5, -.75), (.5, .8, -.2), tip), sit)); p["leg_" + sd] = (R(-78 * sit + 22 * tip, 0, 14 * g * sit), np.array([.01 * g, -.02 * sit, .015 * sit]) * H)
        inv = G.T; body = p["body"][0]
        for n, d, spin in (("keg0", (.06, .10, .95), (150, 40)), ("keg1", (.75, .70, .55), (-120, 200)), ("keg2", (-.80, .65, .60), (130, -190))):
            if bl <= 0: k = 1 + .10 * w; p[n] = (R(6 * j), np.zeros(3), (k, k, k)); continue
            u = bl; v = np.array(d) * H * .85 * (1 - (1 - u) ** 2) + np.array([0, 0, -.55]) * H * u * u; k = max(.02, 1.1 * (1 - u ** 3)); p[n] = (R(spin[0] * u, spin[1] * u), body.T @ inv @ v, (k, k, k))
        k = 1 + 2.4 * w if bl <= 0 else .02; p["flame"] = (np.eye(3), np.zeros(3), (k, k, k)); return p
def clips(rig):
    sp = [dict(bone="flame", tip=(0, 0, 34), k=220, c=12, g=0, wind=1.0, max=45), dict(bone="skirt", tip=(0, 0, -110), k=90, c=9, g=200, wind=.35, max=14)]
    m = Ogre(rig, 722, stride=.52, foot=(100, 0, 0), hand=(.03, -.08, -1), springs=sp, lift=.04, lean=6, heavy=.9, swing=.75, aw=.55, wide=.8); m.grow = 1.2; m.thick = .22; c, x = m.all(1.2 / 3.4 * 722)
    c["die"] = (rig.bake(30, m.die, False, [sp[1]], fps=26), 2); c["lunge"] = (rig.bake(20, m.lunge, False, sp, fps=22), 2); x["deep"] = .16; return c, x
