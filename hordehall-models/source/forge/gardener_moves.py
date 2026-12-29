from crowdmoves import *
from crowdmoves import _about
import gardener as g
g_ = g
from shapes import unit
M_ = np.diag([-1., 1, 1])
def bump(t, a, b): return math.sin(math.pi * min(1, max(0, (t - a) / (b - a))))
def via_(a, m, b, k, on): return slerp3(a, b, k) if not on else slerp3(a, m, k * 2) if k < .5 else slerp3(m, b, k * 2 - 1)
def cl(x): return min(1, max(0, x))
class Big(Boss):
    """Hunched and stamping, two shears that never stop snapping."""
    def shears(s, p, l, r):
        for sd, a in (("l", l), ("r", r)):
            for n, q in (("ba", 1), ("bb", -1)): W = _about(g.SN, q * a); p[f"{n}_{sd}"] = W if sd == "l" else M_ @ W @ M_
    def hunch(s, p, lean=0, roll=0, yaw=0, z=0, y=0, head=None):
        b = p["body"]; p["body"] = (R(lean, roll, yaw) @ b[0], b[1], *b[2:]); r = p["root"]; p["root"] = (r[0], r[1] + np.array([0, y, z]) * s.H, *r[2:])
        if head is not None: p["head"] = R(*head)
    def sag(s, p, q):
        """The whole of him sinks into his boots and spreads, head and arms go down with it."""
        b = p["body"]; k = b[2] if len(b) > 2 else (1, 1, 1); p["body"] = (b[0], b[1], (k[0] * (1 + q * .7), k[1] * (1 + q * .7), k[2] * (1 - q))); z0 = s.at[1][2]
        for n in ("head", "arm_l", "arm_r", "skirt"):
            v = p.get(n, np.eye(3)); v = v if isinstance(v, tuple) else (v, np.zeros(3)); d = s.at[s.i[n]] - s.at[1]; p[n] = (v[0], v[1] + d * np.array([q * .7, q * .7, -q]), *v[2:])
    def face(s, p, sd, w):
        """Rolls a forearm about itself, so the shears open to the sides and the hero sees them gape."""
        if w <= 0: return
        g = 1 if sd == "l" else -1; k = s.i["fore_" + sd]; G, _, _, _ = s.rig.solve(p); G = G[k]; d = G @ s.fore[sd]; n = G @ (g_.SN * [g, 1, 1]); q = -np.cross(d, [1., 0, 0]); q = q - d * (q @ d); q = unit(q); n = unit(n - d * (n @ d)); a = math.degrees(math.atan2(np.cross(n, q) @ d, n @ q))
        if g * a < -130: a += 360 * g
        v = p["fore_" + sd]; W = _about(s.fore[sd], a * w); p["fore_" + sd] = (v[0] @ W, *v[1:]) if isinstance(v, tuple) else v @ W
    # when each arm begins to come down and when it lands: the right one leads, the left one follows
    HIT = {"r": (.53, .64), "l": (.625, .715)}
    def slam(s, t):
        """Crouches, heaves one pair of shears up and then the other, strains with both wide open, and brings them down one after the other: the first snaps shut in the floor at .64, the second right after it."""
        cr = cl((t - .34) / .20); c = key(t, (0, 0.), (.38, 1.), (.545, 1.10), (.63, 0.)); f = key(t, (.545, 0.), (.64, 1.), (.72, 1.0), (.80, 1.03), (.93, -.10), (1, 0.)); fa = max(0, min(1, f)); b = bump(t, .645, .70); b2 = bump(t, .72, .79); st = bump(t, .50, .635); sw = key(t, (0, 0.), (.38, 1.), (.55, 1.15), (.645, -1.), (.725, .8), (.90, .15), (1, 0.))
        p = s.base(z=.014 * c - .078 * fa + .018 * b + .012 * b2, x=.020 * sw, y=.035 * c - .080 * f, lean=-13 * c + 33 * f - 5 * b - 3 * b2, roll=4.5 * sw, yaw=13 * sw, sq=-.03 * c + .05 * fa); p["head"] = R(8 * c - 22 * f + 8 * b + 5 * b2, -3 * sw, -9 * sw); s.feet(p, (.035, .03 * c, 0), (-.035, -.075 * fa, .045 * st), (0, 8 * st), (8, -8)); return s._x(p, "slam", t)
    def tool(s, p, n, t):
        s.tool_(p, n, t)
        if n == "walk": a = TAU * t; s.sag(p, .050 * C(2 * a - 1.0) + .012 * C(4 * a - 1.6))
        elif n == "idle": s.sag(p, -.020 * S(TAU * t * 2))
        elif n == "slam": h, h2 = max(0, t - .635), max(0, t - .715); s.sag(p, .075 * bump(t, 0, .20) - .055 * key(t, (.16, 0.), (.40, 1.), (.55, 1.15), (.62, 0.)) + .13 * math.exp(-h * 14) * S(h * 38) + .10 * math.exp(-h2 * 14) * S(h2 * 38) - .03 * bump(t, .84, .98))
        elif n in ("pour", "roar"): h = max(0, t - (.64 if n == "pour" else .40)); s.sag(p, .06 * math.exp(-h * 12) * S(h * 36) + (.045 * bump(t, .02, .34) if n == "roar" else 0))
        elif n == "die": h = max(0, t - .74); s.sag(p, .07 * math.exp(-h * 14) * C(h * 40) if t > .74 else 0)
    def tool_(s, p, n, t):
        b = t * 4; cut = lambda q, w=.16: 26 * (1 - snap(q, w)) + 3          # shut on the beat, open between
        if n == "idle":
            a = TAU * t; s.hunch(p, 9 + 1.5 * S(a)); p["head"] = R(-9 - 2 * S(a), 2 * S(a), 7 * S(a + 1.2))
            for sd, h in (("l", 1), ("r", -1)): k = S(a + h * .5); s.arm(p, sd, (.62, .30 + .05 * k, -.72), (.30, .62 + .06 * k, -.62 + .05 * k))
            s.shears(p, 15 + 12 * S(a * 2), 15 - 12 * S(a * 2 + .6))
        elif n == "walk":
            a = TAU * t; s.hunch(p, 7 + 3.0 * C(2 * a - .7), 5.0 * S(a + .05), 5 * C(a - .2)); p['head'] = R(-10 - 3.4 * C(2 * a - 1.5), -5.0 * S(a - .2), -5 * C(a - .2)) @ p['head']      # from boot to boot, the head nods after each
            for sd, h in (("l", 1), ("r", -1)): k = -h * C(a - .40); k2 = -h * C(a - .95); o = .10 * C(2 * a - 1.4); s.arm(p, sd, (.62 + o, .18 + .50 * k, -.78), (.26 + o, .46 + .62 * k2, -.74 + .24 * max(0, k2)))      # the shears are heavy: they come after the shoulders
            s.shears(p, 5 + 30 * max(0, -C(a - .9)), 5 + 30 * max(0, C(a - .9)))
        elif n == "dance":
            q = b % 1; k = math.tanh(2 * C(math.pi * b)) / .964; s.hunch(p, 5)
            for sd, h in (("l", 1), ("r", -1)): o = .5 + .5 * k * h; s.arm(p, sd, slerp3((.85, .35, -.45), (.80, .40, .42), o), slerp3((.20, .90, -.30), (.05, .42, .92), o))
            s.shears(p, cut(b), cut(b + .5 if 0 else b))
        elif n == "rave":
            side = math.tanh(2.0 * C(math.pi * b)) / .964
            for sd, h in (("l", 1), ("r", -1)): k = side * h; s.arm(p, sd, (.85 + .15 * k, .22, .62), (.40 + .40 * k, .30, .95))
            s.shears(p, cut(b * 2 % 1 + int(b * 2), .24), cut(b * 2 % 1, .24))
        elif n == "slam":
            c = key(t, (0, 0.), (.38, 1.), (.55, 1.08), (.62, 0.)); f = key(t, (.54, 0.), (.64, 1.), (.80, 1.), (.94, -.08), (1, 0.)); dip = bump(t, 0, .22); h_ = max(0, t - .64); s.hunch(p, 13 * f - 8 * c + 9 * dip, 0, z=.010 * c); shut = {}
            for sd, lag, top in (("r", 0., 1.), ("l", .055, .80)):
                t0, t1 = s.HIT[sd]; k = cl(key(t, (.04 + lag, 0.), (.36 + lag, 1.))); cr = cl((t - .36 - lag) / (t0 - .36 - lag)) if t < t1 else 1; u = cl((t - t0) / (t1 - t0)); d = u * u * (1.6 - .6 * u); a = max(0, t - t1); reb = math.exp(-a * 15) * math.sin(a * 46) if a else 0; back = key(t, (.79 + lag * .5, 0.), (.93 + lag * .5, 1.05), (1, 1.)); bk = cl(back); tr = S(t * 88 + lag * 90) * cr * (1 - u) * .025
                up0, up1 = (.62, .30, -.72), (.78 - .12 * cr, .12 - .30 * cr, .85 * top + .10 * cr); u_ = slerp3(up0, up1, k ** 1.6); fo = slerp3((.30, .62, -.62), (-.10, .95, .35), k / .4) if k < .4 else slerp3((-.10, .95, .35), (.16 + tr, .05 - .34 * cr, 1.0), (k - .4) / .6)
                dn_u, dn_f = (.30, 1.0, -.16 + .32 * reb), (.0, .72 + .16 * reb, -.95)
                if t < t1: A = slerp3(u_, (.55, .95, .45), d * 2) if d < .5 else slerp3((.55, .95, .45), dn_u, d * 2 - 1); B = slerp3(fo, (.10, .85, .75), d * 2) if d < .5 else slerp3((.10, .85, .75), dn_f, d * 2 - 1)
                else: A = slerp3(dn_u, up0, bk); B = slerp3(dn_f, (.30, .62, -.62), bk)
                s.arm(p, sd, A, B); s.face(p, sd, ease(k * 1.4 - .4) * (1 - bk)); wide = 8 + 40 * ease(k * 1.1) + 10 * cr + 3 * S(t * 60) * cr; cut_ = ease((t - t1 + .022) / .030)
                shut[sd] = wide * (1 - cut_) + cut_ * (1 + 15 * abs(reb) * (a < .12) + 24 * bump(t, .80 + lag, .92 + lag) + 7 * bk)
            p["head"] = R(*(np.array([-8 + 4 * c - 20 * f + 7 * bump(t, .645, .72) + 5 * bump(t, .72, .80), 0, 0]))) @ R(0, 0, 9 * key(t, (.10, 0.), (.40, -1.), (.60, -1.), (.70, 1.), (.90, 0.))); s.shears(p, shut["l"], shut["r"])
        elif n == "pour":
            cr = cl((t - .34) / .18); c = key(t, (0, 0.), (.36, 1.), (.53, 1.12), (.62, 0.)); f = key(t, (.53, 0.), (.655, 1.), (.73, 1.12), (.84, .95), (1, 0.)); fa = cl(f); l2 = cl(key(t, (.60, 0.), (.74, 1.), (.86, .95), (1, 0.))); ov = max(0, f - 1) * 4; cw = cl(key(t, (0, 0.), (.36, 1.))); cr_ = cw if t < .665 else 0.; cl_ = cw if t < .74 else 0.; s.hunch(p, 6 + 8 * fa - 3 * ov, -3 * c + 4 * f, -8 * c + 12 * f)
            s.arm(p, "r", via_(slerp3((.62, .30, -.72), (1, -.45 - .22 * cr, .12 + .16 * cr), cr_), (.9, .5, .1), (.12 - .35 * ov, 1, -.10), fa, t < .66), via_(slerp3((.30, .62, -.62), (.95, -.75 - .2 * cr, .25 + .25 * cr), cr_), (.75, .8, .2), (-.42 - .5 * ov, 1, -.05), cl(key(t, (.545, 0.), (.665, 1.), (.86, 1.), (1, 0.))), t < .665))
            s.arm(p, "l", slerp3(slerp3((.62, .30, -.72), (.55, .85, -.10 + .14 * cr), cl_), (1, .05, .05), l2), slerp3(slerp3((.30, .62, -.62), (-.10, 1, .22 + .16 * cr), cl_), (1, .25, .30), l2)); cu = ease((t - .622) / .028); v = p["fore_r"]; p["fore_r"] = v @ _about(s.fore["r"], -75 * ease(cw) * (1 - ease((t - .56) / .24)))
            s.shears(p, 8 + 12 * c + 26 * l2 * (1 - ease((t - .78) / .03)), (6 + 40 * min(1, c) + 6 * cr) * (1 - cu) + cu * (1 + 12 * bump(t, .65, .72) + 7 * ease((t - .8) / .15)) if t > .5 else 6 + 40 * min(1, c) + 6 * cr + 2.5 * S(t * 60) * cr)
        elif n == "roar":
            c = key(t, (0, 0.), (.24, 1.), (.315, 1.12), (.40, 0.)); s.hunch(p, 9 * c); fa = 0
            for sd, lag, g in (("r", 0., -1), ("l", .035, 1)): f = key(t, (.30 + lag, 0.), (.405 + lag, 1.12), (.48 + lag, .95), (.80, 1.03), (.94, -.06), (1, 0.)); e = cl(f); w = S(t * 27 + g) * e * .10; o = max(0, f - 1) * 3; ck = cl(key(t, (0, 0.), (.24, 1.))) if t < .40 + lag else 0.; s.arm(p, sd, slerp3(slerp3((.62, .30, -.72), (.30, .85, -.45), ck), (.86, .34 - o, -.12 + .4 * o + w), e), slerp3(slerp3((.30, .62, -.62), (-.65, .75, .25), ck), (.10 + w * 1.5, .62 - o, .95), e)); s.face(p, sd, e); fa = max(fa, e)
            sn = lambda q: abs(S(q)) ** .6; s.shears(p, 6 + fa * 34 * sn(t * 30), 6 + fa * 34 * sn(t * 30 + 1.5))
        elif n == "hurt": k = key(t, (0, 0.), (.16, 1.), (1, 0.)); s.shears(p, 14 + 26 * k, 14 + 18 * k)
        elif n == "stun": s.hunch(p, 5); p['head'] = R(-10) @ p['head']; s.shears(p, 16 + 6 * S(TAU * t), 16 + 6 * C(TAU * t))
        elif n == "enter":
            up = ease5(np.clip((t - .10) / .30, 0, 1)); f = key(t, (.72, 0.), (.82, 1.), (.93, 1.), (1, .25)); s.hunch(p, 9 * up * (1 - f) + 4 * (1 - up))
            sn = snap(max(0, (t - .42) * 8), .3) if t > .40 else 0; a = 3 + 24 * up * (1 - sn) * (1 - f) + f * (16 + 14 * S(t * 70)); s.shears(p, a, a)
            for sd in "lr": s.arm(p, sd, slerp3(slerp3((.45, .35, -.9), (.80, .25, -.65), up), (.84, .36, -.05), f), slerp3(slerp3((.05, .3, -1), (.22, .72, -.45), up), (.08, .60, .95), f))      # never straight out: the elbows stay bent
        elif n == "die": tip = key(t, (.46, 0.), (.74, 1.)); kn = key(t, (.20, 0.), (.40, 1.)); s.shears(p, 8 + 24 * tip, 14 + 12 * tip + 8 * kn)
def clips(rig):
    sp = [dict(bone="skirt", tip=(0, 20, -190), k=70, c=8, g=260, wind=.25, max=13)]
    m = Big(rig, g.FEET - 127, stride=.42, foot=(g.LX, 0, 0), hand=(.24, -.045, -1), springs=sp, lift=.050, lean=7, heavy=1.0, wide=1.0); m.thick = .22; m.hip = .25; return m.all()
