"""The Warden's moves: slow, proud and heavy. He hammers with both fists and swats with the back of a caged arm."""
from crowdmoves import *
H = 815
def via(a, m, b, k):
    """From a to b by way of m, so a rising arm swings forward and not through the shoulder."""
    return slerp3(a, m, k * 2) if k < .5 else slerp3(m, b, k * 2 - 1)
class Warden(Boss):
    def slam(s, t):
        """Both fists go up behind his head, hang there, and come down together at .64. They stay down a moment."""
        c = key(t, (0, 0.), (.38, 1.), (.52, 1.05), (.63, 0.)); f = key(t, (.53, 0.), (.64, 1.), (.80, 1.), (1, .10), e=lambda u: ease(u) ** 1.3); sh = math.sin(math.pi * np.clip((t - .64) / .14, 0, 1)); st = math.sin(math.pi * np.clip((t - .48) / .16, 0, 1))
        p = s.base(z=.014 * c - .080 * f - .022 * sh, y=.040 * c - .075 * f, lean=-13 * c + 29 * f + 2 * sh, sq=-.03 * c + .05 * f + .03 * sh); p["head"] = (R(12 * c - 34 * f + 6 * sh), np.array([0, -14 * f, 12 * f]))
        for sd in "lr": s.arm(p, sd, slerp3(via((.55, .12, -.95), (.75, .85, .05), (.62, .05, .85), min(1, c)), (.34, .92, -.45), f), slerp3(via((.10, .35, -.95), (-.20, .75, .70), (-.42, -.30, 1), min(1, c)), (-.30, .80, -.80), f))
        s.feet(p, (.035, .02 * c, .030 * st), (-.035, .02 * c, 0), (4 * f, 4 * f), (9, -9)); return s._x(p, "slam", t)
    def pour(s, t):
        """The caged left arm coils across his chest, then swats everything before him with the back of it."""
        c = key(t, (0, 0.), (.42, 1.), (.53, 1.04), (.66, 0.)); f = key(t, (.53, 0.), (.74, 1.), (.86, 1.), (1, .08)); p = s.base(z=-.030 * c - .022 * f, x=-.030 * c + .040 * f, y=-.02 * f, lean=6 * c + 9 * f, roll=5 * c - 7 * f, yaw=-36 * c + 36 * f, sq=.03 * c); p["head"] = R(-3, 0, 28 * c - 24 * f)
        s.arm(p, "l", slerp3(slerp3((.55, .12, -.95), (-.25, .95, .05), min(1, c)), (1, .28, .12), f), slerp3(slerp3((.10, .35, -.95), (-.95, .40, .25), min(1, c)), (1, .35, .10), f)); s.arm(p, "r", slerp3(slerp3((.55, .12, -.95), (.85, -.35, -.6), min(1, c)), (.6, .5, -.7), f), slerp3(slerp3((.10, .35, -.95), (.4, .3, -.9), min(1, c)), (.0, .9, -.2), f))
        s.feet(p, (.04, -.03 * f, .02 * math.sin(math.pi * np.clip((t - .5) / .2, 0, 1))), (-.04, .03 * c, 0), (0, 0), (9, -9)); return s._x(p, "pour", t)
    def roar(s, t):
        """Draws himself up, then throws his arms wide and shakes until every key rattles."""
        c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.82, 1.), (1, 0.)); j = f * math.sin(t * 74) * (1 - ease((t - .55) / .4)); p = s.base(z=-.045 * c + .012 * f, x=.004 * j, lean=17 * c - 13 * f + 1.2 * j, roll=1.5 * j, yaw=2.0 * j, sq=.05 * c - .03 * f); p["head"] = R(18 * c - 20 * f + 2 * j, 2 * j, 0)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.55, .12, -.95), (.35, .75, -.6), c), (1, .12, .10), f), slerp3(slerp3((.10, .35, -.95), (-.6, .8, .2), c), (.45, .45, .95), f))
        s.feet(p, (.035, 0, 0), (-.035, 0, 0), (0, 0), (10, -10)); return s._x(p, "roar", t)
    def idle(s, t):
        """Slow breath, chin up, weight shifting so the keys swing."""
        a = TAU * t; br = S(a); p = s.base(z=-.006 + .006 * br, x=.014 * S(a), lean=1 + 1.2 * br, roll=2.2 * S(a), yaw=3 * S(a + .6), sq=-.012 * br); p["head"] = R(-1 - 2 * br, -1.5 * S(a), 5 * S(a + 1.2))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.50 + .03 * br, .10, -.95), (.16, .34 + .04 * br, -.95))
        s.feet(p, (.012, 0, 0), (-.012, 0, 0), (0, 0), (6, -6)); return s._x(p, "idle", t)
def clips(rig):
    sp = [dict(bone="skirt", tip=(0, -10, -190), k=70, c=8, g=250, wind=.2, max=26, stop=(0, -1, 0)), dict(bone="skirt_b", tip=(0, 14, -190), k=70, c=8, g=250, wind=.2, max=26, stop=(0, 1, 0)), dict(bone="ring", tip=(0, 0, -110), k=50, c=4.5, g=700, wind=.1, max=48, stop=(0, -1, 0))] + [dict(bone="key_" + q, tip=(0, 0, -130), k=60, c=c, g=700, wind=.1, max=44, stop=(0, -1, 0)) for q, c in (("a", 3.2), ("b", 4.0), ("c", 3.6))]
    def cloth(p, n, t):
        q = {"slam": 78, "dance": 62, "rave": 40, "walk": 24, "roar": 30 + 40 * (t < .3), "pour": 50}.get(n, 12)
        for sd, g in (("l", 1), ("r", -1)): p["fing_" + sd] = (R(0, q * g, 0), np.array([-10 * g, 0, 6.]) * q / 78)
        G, T, _, _ = rig.solve(p); B = G[rig.i["body"]]; a = b = 0
        for sd in "lr": f = B.T @ G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); q = math.degrees(math.atan2(-f[1], -f[2])); a = max(a, q); b = min(b, q)
        yw = math.degrees(math.atan2(-B[0, 1], B[1, 1])); Z = R(z=-yw * .75)      # the hem stays with the legs when the chest turns
        for n_, k in (("skirt", R(-min(a, 60) * .62)), ("skirt_b", R(-max(b, -45) * .5))): d = rig.at[rig.i[n_]] - np.array([0, 8, 372.]); p[n_] = (Z @ k, Z @ d - d)
    m = Warden(rig, H, stride=.44, foot=(108, 0, 0), hand=(.12, -.05, -1), springs=sp, lift=.042, lean=3, heavy=1.0, swing=.8, extra=cloth, wide=1.0); m.thick = .17; m.hip = .24; return m.all()
