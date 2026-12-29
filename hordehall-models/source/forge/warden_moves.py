"""The Warden's moves: slow, proud and heavy. Hips and shoulders turn against each other, the keys swing after him. He hammers with
both fists, swats with a caged arm, and when he dies the ice gives way: an arm drops, the legs shatter, the trunk comes down and splits, the crown falls last."""
from crowdmoves import *
from scipy.spatial.transform import Rotation as Ro
H = 815
def via(a, m, b, k):
    """From a to b by way of m, so a rising arm swings forward and not through the shoulder."""
    return slerp3(a, m, k * 2) if k < .5 else slerp3(m, b, k * 2 - 1)
def dn_(a, m, b, k, down): return via(a, m, b, k) if down else slerp3(a, b, k)
def dn_v(a, m, b, k, on): return slerp3(a, b, k) if not on else via(a, m, b, k)
def bump(t, a, b): return math.sin(math.pi * min(1, max(0, (t - a) / (b - a))))
def ring_(t, at, f=9., d=9.):
    """What is left of a blow: swings past, back, and dies away."""
    u = t - at; return 0. if u <= 0 else math.exp(-u * d) * math.sin(u * f * math.pi) * ease(u / .02)
def part_(M, k): return Ro.from_rotvec(Ro.from_matrix(M).as_rotvec() * k).as_matrix()
class Warden(Boss):
    own = ("walk", "idle", "die")
    def bend(s, p, lag=.45):
        """What the shared poses do with the whole trunk is shared out between hips and chest."""
        b = p["body"]; b = b if isinstance(b, tuple) else (b, np.zeros(3)); h = part_(b[0], 1 - lag); p["body"] = (h, *b[1:]); p["chest"] = (h.T @ b[0], np.zeros(3), *b[2:])
    def walk(s, t):
        """One leg after the other with the whole weight on it: the hip goes forward with the leg, the shoulder goes back, and the trunk rolls over the standing foot."""
        a = TAU * t; p = Boss.walk(s, t); r = p["root"]; dn = C(2 * a - .9)
        p["root"] = (r[0], np.array([.034 * S(a - .05), 0, -.016 - .016 * dn]) * H); p["body"] = (R(2.5 + 1.5 * C(2 * a - .4), 4.5 * S(a - .1), -11 * C(a + .1)), np.zeros(3), (1 + .006 * dn, 1 + .006 * dn, 1 - .012 * dn))
        p["chest"] = R(2.5 + 2.2 * C(2 * a - 1.3), -7.5 * S(a - .45), 23 * C(a - .22)); p["head"] = R(-4 + 2.0 * C(2 * a - 1.9), 3.0 * S(a - .7), -11 * C(a - .4))
        for sd, g in (("l", 1), ("r", -1)):
            q = -g * C(a - .30); w = -g * C(a - .75); s.arm(p, sd, (.50 + .05 * max(0, q), .10 + .52 * q, -.95), (.10 + .06 * w, .30 + .55 * w + .12 * max(0, q), -.95))
        fl = [None, None]; D = s.D / s.H; duty = .5
        def step(u):
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0., -12 * (1 - ease(k / .2)) + 16 * ease((k - .74) / .26)
            k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .35 + .65 * ease5(k))), .050 * math.sin(math.pi * k ** .8) ** 1.2, 16 * (1 - ease(k / .4)) - 12 * ease((k - .55) / .45)
        (f1, h1, p1), (f2, h2, p2) = step(t), step(t + .5); s.feet(p, (0, -f1, h1), (0, -f2, h2), (p1, p2), (5, -5)); return s._x(p, "walk", t)
    def idle(s, t):
        """Stands on one leg, then on the other: the hips slide over, the shoulders turn against them, the arms and the keys come after."""
        a = TAU * t; br = S(2 * a - .6); sw = S(a); p = s.base(z=-.010 + .005 * br - .004 * abs(sw), x=.026 * sw); p["body"] = (R(1.0 + .5 * br, 3.4 * S(a), -7 * S(a + .25)), np.zeros(3), (1 + .004 * br, 1 + .004 * br, 1 - .004 * br))
        p["chest"] = (R(1.5 - 1.6 * br, -5.2 * S(a - .35), 13.5 * S(a - .20)), np.array([0, 0, 2.5 * br]), (1 + .012 * br, 1 + .018 * br, 1 + .006 * br)); p["head"] = R(-2 + 1.6 * S(2 * a - 1.2), 2.4 * S(a - .8), -7 * S(a - .55))
        for sd, g in (("l", 1), ("r", -1)): q = -g * S(a - .65); w = -g * S(a - 1.15); s.arm(p, sd, (.50 + .035 * br, .12 + .17 * q, -.95), (.14 + .03 * w, .36 + .21 * w, -.95))
        s.feet(p, (.014, -.012, 0), (-.014, .012, 0), (0, 0), (7, -7)); return s._x(p, "idle", t)
    def slam(s, t):
        """Both fists go up behind his head and keep climbing while he strains; hips go first, then the back, then the arms, and they hit the floor before his feet at .64. He bounces, sinks in, heaves himself up past straight and settles."""
        cr = np.clip((t - .30) / .24, 0, 1); c = key(t, (0, 0.), (.32, 1.), (.525, 1.13), (.625, 0.)); tr = cr * (t < .60) * math.sin(t * 95) * .5 * (1 - ease((t - .54) / .05))
        hp = key(t, (.50, 0.), (.605, 1.), (.76, 1.02), (.93, -.10), (1, 0.)); f = key(t, (.520, 0.), (.64, 1.), (.78, .97), (.94, -.03), (1, .0), e=lambda u: ease(u) ** 1.25); fa = max(0, f); b = bump(t, .648, .735); b2 = bump(t, .735, .80); st = bump(t, .50, .63)
        p = s.base(z=.016 * c + .006 * cr * (t < .55) - .136 * fa + .046 * b - .012 * b2, y=.045 * c - .045 * f, sq=-.03 * c + .05 * fa - .05 * b + .02 * b2); q = p["body"][2]
        p["body"] = (R(-6 * c + 24 * hp - 3 * b, 0, 3 * tr), np.zeros(3), q); p["chest"] = (R(-10 * c + 30 * f - 9 * b + 3 * b2, .8 * tr, 5 * math.sin(math.pi * min(1, t / .55)) - 3 * tr), np.zeros(3), q); p["head"] = (R(12 * c - 42 * f + 14 * b - 4 * b2, 0, -3 * math.sin(math.pi * min(1, t / .55))), np.array([0, -14 * fa, 12 * fa]))
        for sd, g in (("l", 1), ("r", -1)):
            ca = min(1, key(t, (.0 if g > 0 else .025, 0.), (.33 if g > 0 else .37, 1.))) if t < .64 else 0.; u1, u2 = slerp3((.62, .05, .85), (.70, -.28, .80), cr), slerp3((-.42, -.30, 1), (-.50, -.75, .62), cr)
            s.arm(p, sd, dn_(via((.50, .12, -.95), (.75, .85, .05), u1, ca), (.45, .85, .60), (.20, .94, -.32 + .10 * b), fa, t < .64), dn_(via((.14, .36, -.95), (-.20, .75, .70), u2, ca), (-.25, .35, 1), (-.16, .95, -.26 + .26 * b - .05 * b2), fa, t < .64))
        s.feet(p, (.045, .02 * c, .030 * st + .032 * fa), (-.045, .02 * c, .032 * fa), (4 * fa, 4 * fa), (9 + 8 * fa, -9 - 8 * fa)); return s._x(p, "slam", t)
    def pour(s, t):
        """The caged left arm coils across his chest and winds tighter; the hips let go first and the arm comes round last, past the end of its swing and back."""
        cr = np.clip((t - .34) / .18, 0, 1); hp = key(t, (0, 0.), (.36, -1.), (.52, -1.12), (.64, 1.0), (.74, 1.18), (.86, .85), (1, 0.)); ch = key(t, (0, 0.), (.40, -1.), (.545, -1.14), (.66, 1.0), (.75, 1.16), (.87, .85), (1, 0.)); c = key(t, (0, 0.), (.42, 1.), (.555, 1.08), (.655, 0.)); f = key(t, (.555, 0.), (.665, 1.), (.745, 1.12), (.85, .92), (1, 0.)); fa = min(1, max(0, f)); dn = bump(t, .52, .74); cw = min(1, key(t, (0, 0.), (.42, 1.))); ca = cw if t < .67 else 0.; fk = min(1, max(0, key(t, (.575, 0.), (.68, 1.), (.88, 1.), (1, 0.)))); cb = cw if t < .68 else 0.
        p = s.base(z=-.026 * min(1, c) - .034 * dn, x=.034 * hp, y=-.02 * fa); p["body"] = R(3 * c + 7 * dn, -4 * hp, 17 * hp); p["chest"] = R(5 * c + 5 * fa, -3 * ch, 25 * ch); p["head"] = R(-3, 0, -27 * ch)
        s.arm(p, "l", slerp3(slerp3((.50, .12, -.95), (-.25, .95, .05 + .12 * cr), ca), (1, .28 - .55 * max(0, f - 1) * 4, .12), fa), dn_v(slerp3((.14, .36, -.95), (-.95, .40 - .22 * cr, .25 + .15 * cr), cb), (.05, 1, .2), (1, .35 - .9 * max(0, f - 1) * 4, .10), fk, t < .68))
        s.arm(p, "r", slerp3(slerp3((.50, .12, -.95), (.85, -.35 - .15 * cr, -.6), ca), (.6, .5, -.7), fa), slerp3(slerp3((.14, .36, -.95), (.4, .3, -.9), ca), (.0, .9, -.2), fa))
        s.feet(p, (.04, -.03 * fa, .024 * bump(t, .47, .62)), (-.04, .03 * min(1, c), 0), (0, 0), (9, -9)); return s._x(p, "pour", t)
    def roar(s, t):
        """Draws in and down, then throws chest, head and arms open one after the other and shakes until every key rattles."""
        c = key(t, (0, 0.), (.24, 1.), (.315, 1.1), (.40, 0.)); f = key(t, (.30, 0.), (.405, 1.12), (.47, .96), (.76, 1.03), (.90, -.07), (.98, 0.)); fa = max(0, min(1, f)); fl = key(t, (.33, 0.), (.44, 1.10), (.52, .97), (.79, 1.), (.93, -.05), (1, 0.)); j = min(1, max(0, (t - .40) / .05)) * math.sin(t * 74) * (1 - ease((t - .55) / .35)); sw = S(t * 13) * fa; ck = min(1, key(t, (0, 0.), (.24, 1.))) if t < .435 else 0.
        p = s.base(z=-.050 * c + .014 * f, x=.004 * j + .008 * sw); p["body"] = R(8 * c - 5 * f + .4 * j, .5 * j + 1.5 * sw, 1.0 * j); p["chest"] = (R(11 * c - 11 * f + .9 * j, 1.1 * j - 2 * sw, 1.4 * j + 4 * sw), np.zeros(3), (1 + .03 * fa, 1 + .04 * fa, 1 + .015 * fa)); p["head"] = R(18 * c - 21 * f + 2 * j, 2 * j, -4 * sw)
        for sd, g in (("l", 1), ("r", -1)): e = min(1.15, max(-.05, fl)) + .03 * j * g; s.arm(p, sd, slerp3(slerp3((.50, .12, -.95), (.35, .75, -.6), ck), (1, .12 - .06 * e, .10 + .05 * sw * g), min(1, max(0, e))), slerp3(slerp3((.14, .36, -.95), (-.6, .8, .2), ck), (.45 + .5 * max(0, e - 1), .45, .95), min(1, max(0, e))))
        s.feet(p, (.035, 0, 0), (-.035, 0, 0), (0, 0), (10, -10)); return s._x(p, "roar", t)
    # ---- the end
    def stand(s, t):
        """He himself, as long as there is something of him that stands."""
        p = {}; fz = key(t, (0, 0.), (.07, 1.)); J = ((.10, 2.6, -2.4, 4), (.17, -2.0, 3.0, -5), (.235, 3.0, -3.2, 5), (.29, -2.6, 2.0, -4), (.335, 2.5, 1.5, 3)); jl = jr = jy = 0
        for at, l, r, y in J: k = np.clip((t - at) / .008, 0, 1); u = max(0, t - at); w = k * math.exp(-u * 40) * math.cos(u * 140); jl += l * (.4 * k + .8 * w); jr += r * (.4 * k + .8 * w); jy += y * (.4 * k + .8 * w)
        cr = ease((t - .08) / .28); lose = ease((t - .235) / .06); u = np.clip((t - s.T0) / (s.T1 - s.T0), 0, 1); dr = u * u; sq = bump(t, s.T1, s.T1 + .05); tl = ease((t - s.T1) / .10)
        p["root"] = (np.eye(3), np.array([-.012 * lose, .018 * fz, -.004 * cr - .272 * dr + .010 * sq]) * H)
        p["body"] = (R(-3 * fz + .4 * jl + 9 * tl, .5 * jr - 5 * lose * (1 - tl) + 4 * tl, .4 * jy), np.zeros(3), (1 + .10 * tl + .04 * sq, 1 + .10 * tl + .04 * sq, 1 - .06 * sq - .26 * tl)); p["chest"] = R(-7 * fz + 6 * cr + .8 * jl + 5 * dr - 5 * sq, jr - 4 * lose, 5 * fz + jy); p["head"] = R(-8 * fz + 16 * cr - .6 * jl + 12 * dr, -.6 * jr - 6 * lose, -9 * fz + 14 * cr - jy)
        s.arm(p, "l", slerp3((.50, .12, -.95), (.72, .42, -.70), fz), slerp3((.14, .36, -.95), (.05, 1.0, -.02 + .22 * cr), fz)); s.arm(p, "r", slerp3((.50, .12, -.95), (.70, .30, -.75), fz), slerp3((.14, .36, -.95), (.15, .75, -.45), fz * (1 - .5 * cr))); s.feet(p, (.02, 0, 0), (-.02, 0, 0), (0, 0), (9, -9)); return p
    T0, T1 = .35, .475      # the legs give way; the trunk is down
    # bone, lets go, lies, where to (sheet units), how it lies, thrown up, what it lies on
    FALL = [("leg_l", .345, .46, (262, 40), (R(z=24) @ R(y=82), 20), 26, 0), ("leg_r", .355, .46, (-262, -120), (R(z=-34), 0), 14, 0), ("arm_l", .235, .345, (318, -88), (R(y=-74, z=18), 0), 0, 0), ("sh_l", .492, .59, (200, -130), (R(x=26, y=58, z=22), 0), 34, 0), ("arm_r", .505, .625, (-330, 30), (R(y=70, x=14, z=-30), 0), 26, 0), ("sh_r", .515, .625, (-176, -104), (R(x=30, y=-66, z=-24), 0), 40, 0), ("chest", .545, .65, (40, 70), (R(x=-34, y=22, z=20), 0), 10, 44), ("harn", .56, .69, (30, -150), (R(x=80, z=12), 0), 24, 6), ("pad_l", .53, .66, (300, 90), (R(y=64, z=50), 0), 60, 0), ("pad_r", .55, .69, (-296, -190), (R(y=-150, z=20), 0), 64, 0), ("head", .555, .67, (-50, -240), (R(x=-16, y=70, z=16), 0), 46, 0), ("crown", .665, .775, (196, -318), (R(x=70, y=-24, z=30), 0), 84, 0)]
    def low(s, b, W):
        """How far below its joint a loose piece reaches when it is turned so."""
        V, wi = s.hull_(); sub = [k for k in range(len(s.at)) if s.anc(k, s.i[b])]; q = V[np.isin(wi, sub)] - s.at[s.i[b]]; return (q @ W.T)[:, 2].min()
    def anc(s, k, a):
        if s.gone.get(k, k) != k and k != a: return False
        while k >= 0:
            if k == a: return True
            if k in s.loose: return False
            k = s.rig.par[k]
        return False
    gone = {}
    def hull_(s):
        if not hasattr(s, "_h"): import pickle, make; m = pickle.load(open(f"{make.CACHE}/warden_mesh.pkl", "rb")); wi, ww = m["wi"]; s._h = (m["V"][::3], np.where(ww[:, 0] >= .5, wi[:, 0], wi[:, 1])[::3])
        return s._h
    def fall(s, t):
        """Cracks run through him, jolt after jolt. An arm drops off, the legs burst from under him, the trunk comes straight down, splits and falls apart; the head rolls off, and the crown falls last."""
        s.loose = {s.i[f[0]] for f in s.FALL}; p = s._x(s.stand(t), "die", t); par = s.rig.par
        for b, t0, t1, to, (Wr, _), up, on in sorted(s.FALL, key=lambda f: s.i[f[0]]):
            if t <= t0: continue
            k = s.i[b]; key_ = ("go", b)
            if not hasattr(s, "_go"): s._go = {}
            if b not in s._go:      # where it was at the moment it let go, and how it was moving
                q0 = s.pose_at(t0, b); q1 = s.pose_at(t0 - .008, b); G, T = q0; s._go[b] = (G[k], T[k], (T[k] - q1[1][k]) / .008, {n: np.array(v[0] if isinstance(v, tuple) else v) for n, v in s.last.items() if n in ("fore_l", "fore_r", "fing_l", "fing_r")})
            G0, A, v0, frozen = s._go[b]; u = (t - t0) / (t1 - t0); e = min(1, u); aft = max(0, t - t1); Q0, Q1 = Ro.from_matrix(G0), Ro.from_matrix(Wr); d = (Q1 * Q0.inv()).as_rotvec(); hop = min(.055, .3 * (t1 - t0)); b1 = math.sin(math.pi * min(1, aft / hop)) if aft else 0; b2 = math.sin(math.pi * np.clip((aft - hop) / (hop * .7), 0, 1)); past = ring_(t, t1, 8, 16)
            tw = e * (.80 + .0 * e) + .20 * ease(aft / hop); W = Ro.from_rotvec(d * (tw + .05 * past)).as_matrix() @ G0; h0 = A[2] + s.low(b, G0); lo = s.low(b, W); sl = e * .86 + .14 * (1 - math.exp(-aft * 34)); xy = A[:2] + (np.array(to, float) - A[:2]) * sl
            ht = (h0 - on) * (1 - e * e) + on + up * 4 * e * (1 - e) + (4 + .16 * up + .02 * h0) * b1 + (1 + .05 * up) * b2; pos = np.array([*xy, ht - lo]); GG, TT, _, _ = s.rig.solve(p); g = GG[par[k]]; p[b] = (g.T @ W, g.T @ (pos - TT[par[k]]) - (s.at[k] - s.at[par[k]]), (1, 1, 1))
            if b[:3] == "arm":
                for n, v in frozen.items():
                    if n.endswith(b[-2:]): p[n] = (v, np.zeros(3)) if not n.startswith("fing") else p.get(n, v)
        if t > .5: z = ease((t - .5) / .12); p["harn"] = (*p["harn"][:2], (1, 1 - .45 * z, 1)) if isinstance(p.get("harn"), tuple) and len(p["harn"]) > 2 else p.get("harn", np.eye(3))
        return p
    def pose_at(s, t, b):
        """The whole figure at a moment, with every piece that let go before this one already on its way."""
        F = s.FALL; ix = [f[0] for f in F].index(b); keep = s.FALL; s.FALL = [f for j, f in enumerate(F) if j != ix and f[1] < F[ix][1]]
        try: p = Warden.fall(s, t)
        finally: s.FALL = keep; s.loose = {s.i[f[0]] for f in keep}
        s.last = p; G, T, _, _ = s.rig.solve(p); return G, T
def clips(rig):
    sp = [dict(bone="skirt", tip=(0, -10, -190), k=52, c=6, g=250, wind=.2, max=28, stop=(0, -1, 0)), dict(bone="skirt_b", tip=(0, 14, -190), k=52, c=6, g=250, wind=.2, max=28, stop=(0, 1, 0)), dict(bone="ring", tip=(0, 0, -110), k=30, c=2.6, g=700, wind=.1, max=50, stop=(0, -1, 0))] + [dict(bone="key_" + q, tip=(0, 0, -130), k=k, c=c, g=700, wind=.1, max=50, stop=(0, -1, 0)) for q, k, c in (("a", 22, 1.9), ("b", 27, 2.4), ("c", 18, 2.1))]
    def cloth(p, n, t):
        if n not in ("walk", "idle", "die", "slam", "pour", "roar"): m.bend(p)
        q = {"slam": 78, "dance": 62, "rave": 40, "walk": 24, "roar": 30 + 40 * (t < .3), "pour": 50, "die": 55 * ease(t / .07)}.get(n, 14)
        for sd, g in (("l", 1), ("r", -1)): p["fing_" + sd] = (R(0, q * g, 0), np.array([-10 * g, 0, 6.]) * q / 78)
        for sd, g in (("l", 1), ("r", -1)):      # the shoulder plates ride up with the arm, a good part of the way, and stay outside of it
            A = p["arm_" + sd]; A = A[0] if isinstance(A, tuple) else A; v = Ro.from_matrix(A).as_rotvec(); an = np.linalg.norm(v); up = A @ unit(np.array([.29 * g, 0, -.95])); rise = max(0, (up[2] + .75) / 1.75); a = math.degrees(math.atan2(up[0] * g, -up[2] + 1.05)) - 9; fr = up[1]
            k = ease(rise * 1.15); p["pad_" + sd] = (R(y=g * 24 * k) @ R(x=8 * fr), np.array([54 * g * k, -6 * k, 40 * k]))
        G, T, _, _ = rig.solve(p); B = G[rig.i["body"]]; a = b = 0
        for sd in "lr": f = B.T @ G[rig.i["leg_" + sd]] @ np.array([0, 0, -1.]); q = math.degrees(math.atan2(-f[1], -f[2])); a = max(a, q); b = min(b, q)
        yw = math.degrees(math.atan2(-B[0, 1], B[1, 1])); Z = R(z=-yw * .75)      # the hem stays with the legs when the chest turns
        if n == "slam": lf = max(0, key(t, (.555, 0.), (.64, 1.), (.80, 1.), (.95, 0.))); a += 62 * lf; p["ring"] = (np.eye(3), np.array([0, -34, 128.]) * lf)      # hem and keys fold up over his knees and not into the floor
        if n == "die": lf = ease((t - m.T0) / (m.T1 - m.T0)); a, b = 58 * lf, -52 * lf; p["ring"] = (R(x=70 * lf), np.array([0, -60, 40.]) * lf)
        for n_, k in (("skirt", R(-min(a, 60) * .62)), ("skirt_b", R(-max(b, -45) * .5))): d = rig.at[rig.i[n_]] - np.array([0, 8, 372.]); p[n_] = (Z @ k, Z @ d - d)
    m = Warden(rig, H, stride=.44, foot=(108, 0, 0), hand=(.12, -.05, -1), springs=sp, lift=.042, lean=3, heavy=1.0, swing=.8, extra=cloth, wide=1.0); m.thick = .17; m.hip = .24; return m.all()
