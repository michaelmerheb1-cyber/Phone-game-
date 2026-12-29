"""The Warden's moves: slow, proud and heavy. He hammers with both fists and swats with the back of a caged arm."""
from crowdmoves import *
H = 815
def via(a, m, b, k):
    """From a to b by way of m, so a rising arm swings forward and not through the shoulder."""
    return slerp3(a, m, k * 2) if k < .5 else slerp3(m, b, k * 2 - 1)
class Warden(Boss):
    def slam(s, t):
        """Both fists go up behind his head and hang there; then knees and back give and they hit the floor before his feet at .64. He bounces once and is slow to get up."""
        c = key(t, (0, 0.), (.36, 1.), (.56, 1.06), (.635, 0.)); f = key(t, (.555, 0.), (.64, 1.), (.80, 1.), (1, .06), e=lambda u: ease(u) ** 1.3); b = math.sin(math.pi * np.clip((t - .655) / .10, 0, 1)); sh = math.sin(math.pi * np.clip((t - .755) / .08, 0, 1)); st = math.sin(math.pi * np.clip((t - .50) / .14, 0, 1))
        p = s.base(z=.016 * c - .136 * f + .040 * b - .010 * sh, y=.045 * c - .045 * f, lean=-15 * c + 54 * f - 8 * b + 2 * sh, sq=-.03 * c + .05 * f - .04 * b + .02 * sh); p["head"] = (R(12 * c - 44 * f + 10 * b), np.array([0, -14 * f, 12 * f]))
        for sd in "lr": s.arm(p, sd, slerp3(via((.55, .12, -.95), (.75, .85, .05), (.62, .05, .85), min(1, c)), (.20, .94, -.32), f), slerp3(via((.10, .35, -.95), (-.20, .75, .70), (-.42, -.30, 1), min(1, c)), (-.16, .95, -.26), f))
        s.feet(p, (.045, .02 * c, .030 * st + .032 * f), (-.045, .02 * c, .032 * f), (4 * f, 4 * f), (9 + 8 * f, -9 - 8 * f)); return s._x(p, "slam", t)
    def pour(s, t):
        """The caged left arm coils across his chest, then swats everything before him with the back of it."""
        c = key(t, (0, 0.), (.42, 1.), (.53, 1.04), (.66, 0.)); f = key(t, (.53, 0.), (.74, 1.), (.86, 1.), (1, .08)); p = s.base(z=-.030 * c - .022 * f, x=-.030 * c + .040 * f, y=-.02 * f, lean=6 * c + 9 * f, roll=5 * c - 7 * f, yaw=-36 * c + 36 * f, sq=.03 * c); p["head"] = R(-3, 0, 28 * c - 24 * f)
        s.arm(p, "l", slerp3(slerp3((.55, .12, -.95), (-.25, .95, .05), min(1, c)), (1, .28, .12), f), slerp3(slerp3((.10, .35, -.95), (-.95, .40, .25), min(1, c)), (1, .35, .10), f)); s.arm(p, "r", slerp3(slerp3((.55, .12, -.95), (.85, -.35, -.6), min(1, c)), (.6, .5, -.7), f), slerp3(slerp3((.10, .35, -.95), (.4, .3, -.9), min(1, c)), (.0, .9, -.2), f))
        s.feet(p, (.04, -.03 * f, .02 * math.sin(math.pi * np.clip((t - .5) / .2, 0, 1))), (-.04, .03 * c, 0), (0, 0), (9, -9)); return s._x(p, "pour", t)
    def fall(s, t):
        """Freezes where he stands. Cracks run through him, one hard jolt after another; one knee breaks; and the stiff body goes over slowly, like a statue, and strikes the floor."""
        E = lambda q: (lambda u: u ** q if u > 0 else 0.); fz = key(t, (0, 0.), (.09, 1.)); J = ((.17, 3.2, -2.6, 3), (.245, -2.2, 3.4, -4), (.30, 3.0, -1.6, 5), (.345, -3.4, -2.8, -3)); jl = jr = jy = kick = 0
        for at, l, r, y in J: k = np.clip((t - at) / .008, 0, 1); w = k * math.exp(-max(0, t - at) * 42) * math.cos(max(0, t - at) * 150); jl += l * (.45 * k + .9 * w); jr += r * (.45 * k + .9 * w); jy += y * (.4 * k + .8 * w); kick += abs(w)
        kn = key(t, (.385, 0.), (.445, 1.), e=E(2.0)); kb = math.sin(math.pi * np.clip((t - .445) / .06, 0, 1)); tip = key(t, (.53, 0.), (.815, 1.), e=E(3.0)); r1 = math.sin(math.pi * np.clip((t - .815) / .09, 0, 1)); r2 = math.sin(math.pi * np.clip((t - .905) / .05, 0, 1))
        p = s.base(z=-.004 * kick - .150 * kn + .012 * kb, x=-.035 * kn, y=.02 * fz, lean=-7 * fz + jl + 9 * kn - 2 * kb, roll=jr - 9 * kn, yaw=jy + 6 * kn, sq=-.02 * fz); p["head"] = R(-9 * fz - jl * .8 + 6 * kn, -jr * .6, 10 * fz + jy)
        s.arm(p, "l", slerp3((.50, .10, -.95), (.92, .22, .18), fz), slerp3((.16, .34, -.95), (.50, .30, .95), fz)); s.arm(p, "r", slerp3((.50, .10, -.95), (.85, .12, -.45), fz), slerp3((.16, .34, -.95), (.62, .34, -.60), fz))
        s.feet(p, (.03, -.055 * kn, .036 * kn), (-.03, .10 * kn, .045 * kn), (0, 30 * kn), (9, -9)); d = p["leg_r"]; p["leg_r"] = (d[0], d[1], tuple(np.array(d[2]) * [1, 1, 1 - .20 * kn]))
        p = s._x(p, "die", t); az = R(z=-34); W = az @ R(86 * tip - 6.5 * r1 - 2 * r2) @ az.T; p["root"] = (W, W @ p["root"][1]); G, T, _, _ = s.rig.solve(p); V, wi, sc = s.hull(p); q = np.einsum("nij,nj->ni", G[wi], (V - s.at[wi]) * sc) + T[wi]; low = q[:, 2].min(); up = min(1, tip * 6); p["root"] = (W, p["root"][1] + np.array([0, 0, (4 - low) * up])); return p
    def hull(s, p):      # corners of the whole body, to lay it on the floor
        if not hasattr(s, "_h"): import pickle, make; m = pickle.load(open(f"{make.CACHE}/warden_mesh.pkl", "rb")); s._h = (m["V"][::11], m["wi"][0][::11, 0])
        V, wi = s._h; S_ = np.ones((len(s.at), 3))
        for n, k in s.i.items():
            v = p.get(n)
            if isinstance(v, tuple) and len(v) > 2: S_[k] = v[2]
        return V, wi, S_[wi]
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
        q = {"slam": 78, "dance": 62, "rave": 40, "walk": 24, "roar": 30 + 40 * (t < .3), "pour": 50, "die": 55 * ease(t / .09)}.get(n, 12)
        for sd, g in (("l", 1), ("r", -1)): p["fing_" + sd] = (R(0, q * g, 0), np.array([-10 * g, 0, 6.]) * q / 78)
        G, T, _, _ = rig.solve(p); B = G[rig.i["body"]]; a = b = 0
        for sd in "lr": f = B.T @ G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); q = math.degrees(math.atan2(-f[1], -f[2])); a = max(a, q); b = min(b, q)
        yw = math.degrees(math.atan2(-B[0, 1], B[1, 1])); Z = R(z=-yw * .75)      # the hem stays with the legs when the chest turns
        if n == "slam": lf = key(t, (.555, 0.), (.64, 1.), (.80, 1.), (1, 0.)); a += 62 * lf; p["ring"] = (np.eye(3), np.array([0, -34, 128.]) * lf)      # hem and keys fold up over his knees and not into the floor
        for n_, k in (("skirt", R(-min(a, 60) * .62)), ("skirt_b", R(-max(b, -45) * .5))): d = rig.at[rig.i[n_]] - np.array([0, 8, 372.]); p[n_] = (Z @ k, Z @ d - d)
    m = Warden(rig, H, stride=.44, foot=(108, 0, 0), hand=(.12, -.05, -1), springs=sp, lift=.042, lean=3, heavy=1.0, swing=.8, extra=cloth, wide=1.0); m.thick = .17; m.hip = .24; return m.all()
