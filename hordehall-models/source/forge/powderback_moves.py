from crowdmoves import *
import gait18 as g8
KEG = ("keg0", "keg1", "keg2")
class Ogre(Two):
    def walk(s, t):
        """All belly: it rolls from one foot to the other, arms dragging behind, and the kegs on its back knock about after it."""
        a = TAU * t; p, f = g8.gait(s, t, duty=.56, lift=.080, heel=-9, toe=14, bend=.85, low=.030, dip=.013, shift=.044, hip=(5, 7), sho=(11, 11), lean=7, nod=2.4, sq=.030, keep=.75)
        for sd, g in (("l", -1), ("r", 1)): q = g * C(a - .55); s.arm(p, sd, (.62 + .10 * abs(q), .22 + .55 * q, -.80), (.34 - .10 * q, .50 + .45 * q, -.80 + .28 * max(0, q)))
        p["skirt"] = R(3 * C(2 * a - 2), -7 * S(a - .8), 5 * C(a - .6)); w = S(a - 1.0); z = C(2 * a - 2.2)
        for n, x, y in (("keg0", 3, 8), ("keg1", 5, 6), ("keg2", 5, 6)): p[n] = (R(x * z * (1 if n != "keg2" else -1), -y * w, 0), np.array([0, 0, 5 * C(2 * a - (2.0 if n == "keg0" else 2.6))]))
        s.feet(p, *f, (6, -6)); return s._x(p, "walk", t)
    def lunge(s, t):
        """Wades in heaving both fists over its head, leans back under them and hangs, then drops its whole weight; the belly and the kegs land after it."""
        c = key(t, (0, 0.), (.34, .92), (.51, 1.12), (.60, 0.)); f0 = g8.strike(t, .51, .61); f = f0 * key(t, (.86, 1.), (1, .78)); hit = math.sin(math.pi * np.clip((t - .605) / .16, 0, 1)); late = math.sin(math.pi * np.clip((t - .64) / .18, 0, 1)); c1 = min(1, c)
        l, r, pt, cyc = g8.under(s, t, 3.48, stride=.52, duty=.60, lift=.045, heel=-8, toe=14); a = TAU * cyc; go = 1 - ease((t - .44) / .1)
        p = s.base(z=.012 * c - .078 * f - .030 * hit - .010 * go * C(2 * a - 1.15), x=.030 * go * S(a), y=.050 * c - .11 * f, lean=-18 * c + 42 * f + 5 * hit, roll=7 * go * S(a), yaw=6 * go * C(a), sq=-.05 * c + .06 * f + .07 * hit); p["head"] = R(10 * c - 32 * f + 10 * late, 0, 0)
        fa = g8.strike(t, .49, .615) * key(t, (.86, 1.), (1, .78)); cu = key(t, (0, 0.), (.34, .92), (.49, 1.))
        for sd in "lr": s.arm(p, sd, g8.arc3(slerp3((.85, .2, -.6), (.62, .02, .95), cu), (.50, .75, .75), (.42, .95, -.34 - .08 * hit), fa), g8.arc3(slerp3((.4, .45, -.75), (.15, -.38, 1.0), cu), (.05, .80, .80), (.05, .80, -.86), fa))
        for n, g in (("keg0", 0), ("keg1", 1), ("keg2", -1)): p[n] = (R(-9 * late + 5 * c, 7 * g * late, 0), np.array([0, 0, 16 * f0 * (1 - f0) * 4 + 9 * late]))
        p["skirt"] = R(-10 * late + 6 * c); s.feet(p, l, r, pt, (8, -8)); return s._x(p, "lunge", t)
    def fallen(s, t):
        """The body without the kegs: swells, is thrown off its feet by the blast, sits down hard, looks about, then goes over on its back."""
        H = s.H; w = key(t, (0, 0.), (.20, 1.), (.25, 0.)); sit = key(t, (.23, 0.), (.40, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); b1 = math.sin(math.pi * np.clip((t - .40) / .10, 0, 1)); tip = key(t, (.58, 0.), (.80, 1.), e=lambda u: u ** 2 if u > 0 else 0); b2 = math.sin(math.pi * np.clip((t - .80) / .12, 0, 1)); j = w * math.sin(t * 190); sway = math.sin(math.pi * np.clip((t - .42) / .20, 0, 1))
        p = {"root": (R(-10 * sit - 74 * tip + 7 * b2, 0, 5 * tip), np.array([.010 * j, .10 * sit + .02 * tip, 0]) * H), "body": (R(-7 * w + 16 * key(t, (.23, 0.), (.31, 1.), (.46, 0.)) + 9 * b1, 3 * sway), np.zeros(3), (1 + .11 * w + .07 * b1 + .04 * b2, 1 + .11 * w + .05 * b1 - .05 * b2, 1 + .05 * w - .08 * b1)), "head": R(-16 * w + key(t, (.23, 0.), (.33, 26.), (.46, -8.), (.58, 6.), (.80, -14.), (.88, 8.), (1, 0.)), 6 * sway, 6 * j + 14 * sway + 34 * tip)}
        p["skirt"] = R(-10 * sit + 30 * tip); fl = [key(t, (.80 + .03 * i, 0.), (.88 + .03 * i, 1.), (1, .0)) for i in (0, 1)]
        for i, (sd, g) in enumerate((("l", 1), ("r", -1))):
            up = math.sin(math.pi * np.clip((t - .56 - .02 * i) / .26, 0, 1)); s.arm(p, sd, slerp3(slerp3((.85, .2, -.6), (.95, .1, .35), w), slerp3((.95, .05, -.50), (.80, .05 - .3 * fl[i], -.55) if g > 0 else (.55, .55 - .3 * fl[i], -.60), tip), sit), slerp3(slerp3((.4, .45, -.75), (.55, .3, .8), w), slerp3((.55, .10, -.85), (.55, -.20 - .4 * fl[i], -.75) if g > 0 else (-.70, .75 - .3 * fl[i], -.10), tip), sit)); leg = key(t - .03 * i, (.23, 0.), (.40, 1.)); p["leg_" + sd] = (R(-80 * leg - 26 * up + 62 * tip, 0, 14 * g * leg), np.array([.01 * g, -.02 * leg, .015 * leg]) * H)
        lo = s.low(p); p["root"] = (p["root"][0], p["root"][1] + np.array([0, 0, -lo * ease((t - .215) / .05) + 6 * b1 + 5 * b2])); return p, w, j
    def low(s, p):
        """The lowest corner of the body in this pose, so it always rests on the floor."""
        if not hasattr(s, "_m"):
            import pickle, make; m = pickle.load(open(f"{make.CACHE}/powderback_mesh.pkl", "rb")); wi, ww = m["wi"]; k = ~np.isin(wi[:, 0], [s.i[n] for n in ("keg0", "keg1", "keg2", "flame", "skirt")]); ix = np.where(k)[0][::6]; s._m = (m["V"][ix], wi[ix], ww[ix] / ww[ix].sum(1, keepdims=True))
        V, wi, ww = s._m; G, T, _, _ = s.rig.solve(p); z = np.zeros(len(V))
        for j in range(wi.shape[1]): b = wi[:, j]; z += ww[:, j] * (np.einsum("nj,nj->n", G[b][:, 2], V - s.at[b]) + T[b][:, 2])
        return float(z.min())
    def die(s, t):
        """The fuses flare and it swells; the kegs are blown off its back, tumble, land and roll out, and one goes up on the floor beside it."""
        TB, H = .24, s.H; p, w, j = s.fallen(t); ib = s.i["body"]; D3 = unit(np.array([.42, .52, .74]))
        if t <= TB:
            k = 1 + .10 * w
            for n in KEG: p[n] = (R(6 * j), np.zeros(3), (k, k, k))
            k = 1 + 2.4 * w; p["flame"] = (np.eye(3), np.zeros(3), (k, k, k)); return p
        if not hasattr(s, "_b0"): q = s.fallen(TB)[0]; G, T, _, _ = s.rig.solve(q); s._b0 = (G[ib].copy(), T[ib].copy())
        G0, T0 = s._b0; G, T, _, _ = s.rig.solve(p); Gb, Tb = G[ib], T[ib]
        for n, C, D, to, top, axs, late in (("keg0", (0, 26, 606), np.array([0, .10, .995]), (-205, -215, 72), 330, (1, .25, 0), 0.), ("keg1", (118, 122, 520), D3, (330, 150, 66), 240, (.2, 1, .1), .02), ("keg2", (-118, 122, 520), D3 * [-1, 1, 1], (-310, 250, 66), 260, (-.5, -1, 0), .01)):
            C, to = np.array(C, float), np.array(to, float); c0 = T0 + G0 @ (C - s.at[ib]); u = np.clip((t - TB) / (.50 + late), 0, 1); u1, u2 = .62, .86; e = 1 - (1 - min(1, u / .95)) ** 1.7; c = c0 + (to - c0) * e
            if u < u1: q = u / u1; c[2] = c0[2] + (to[2] - c0[2]) * q + 4 * top * q * (1 - q) * (1 - .35 * (1 - q))
            else: q = np.clip((u - u1) / (u2 - u1), 0, 1); c[2] = to[2] + 4 * 34 * q * (1 - q)
            side = unit(np.cross(unit((to - c0) * [1, 1, 0]), [0, 0, 1.])); Wf = align(D, side); W = rot3(np.array(axs, float), 360 * (1 - (1 - u) ** 1.6)) @ mix_(G0, Wf, ease(min(1, u / u1))); k = 1.
            pop = (t - TB - .50 * u1) / .16 if n == "keg0" else -1
            if pop > .0: k = 1 + .55 * ease(min(1, pop / .55)) if pop < .55 else max(.02, 1.55 * (1 - (pop - .55) / .14))
            tl = Gb.T @ (c - W @ (C - s.at[s.i[n]]) - Tb) - (s.at[s.i[n]] - s.at[ib]); p[n] = (Gb.T @ W, tl + Gb.T @ (W @ ((C - s.at[s.i[n]]) * (1 - k))), (k, k, k))
            if n == "keg0":      # its flame becomes the flash
                f = .02 if pop < .45 else max(.02, 3.0 * math.sin(math.pi * np.clip((pop - .45) / .75, 0, 1)) ** .7); fa = s.at[s.i["flame"]]; kk = 1.6 * (1 - ease(u / .3)) if pop < .45 else f; kk = max(kk, .9) if pop < .45 else kk; mid = C - fa if pop >= .45 else np.zeros(3); p["flame"] = (W.T if pop >= .45 else np.eye(3), mid + (W.T @ np.array([0, 0, -30.]) if pop >= .45 else 0), (kk, kk, kk))
        return p
def rot3(a, d):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_rotvec(unit(a) * math.radians(d)).as_matrix()
def mix_(A, B, k):
    from scipy.spatial.transform import Rotation as Ro, Slerp; return Slerp([0, 1], Ro.from_matrix([A, B]))(float(np.clip(k, 0, 1))).as_matrix()
def clips(rig):
    sp = [dict(bone="flame", tip=(0, 0, 34), k=220, c=12, g=0, wind=1.0, max=45), dict(bone="skirt", tip=(0, 0, -110), k=90, c=9, g=200, wind=.35, max=14)]
    m = Ogre(rig, 722, stride=.52, foot=(100, 0, 0), hand=(.03, -.08, -1), springs=sp, lift=.04, lean=6, heavy=.9, swing=.75, aw=.55, wide=.8); m.grow = 1.2; m.thick = .22; c, x = m.all(1.2 / 3.4 * 722)
    c["die"] = (rig.bake(30, m.die, False, [], fps=26), 2); c["lunge"] = (rig.bake(20, m.lunge, False, sp, fps=22), 2); x["deep"] = .16; return c, x
