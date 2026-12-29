from crowdmoves import *
import silence as Q
H = 760; PAN = Q.PAN; DD = Q.DD; PV = Q.PV; L0 = 296.; RB = 78.
OFF = (np.eye(3), np.zeros(3), (.01, .01, .01))
def hangdir(f=0., s=0.):      # world direction of the tongue. f: degrees forward, s: degrees toward its left
    a, b = math.radians(f), math.radians(s); return np.array([S(b), -S(a) * C(b), -C(a) * C(b)])
def bump(t, a, b): return math.sin(math.pi * min(1, max(0, (t - a) / (b - a))))
class Quiet(Boss):
    """No legs: it hangs in the air like a coat on a hook. The hem always finds the floor, the tongue always hangs from the clasp."""
    def put(s, p, hover=.012, out=0., wave=0., ph=0., kick=(), open_=0., trail=0., f=-9., sd=0., ext=0., flat=0., eyes=.9, free=None, floor=False):
        """Everything that hangs on the body, after the body itself is posed."""
        i = s.i; b = p.get("body", np.eye(3)); b = b if isinstance(b, tuple) else (b, np.zeros(3)); rt = p["root"][0]; sz = 1 - .74 * flat; Gb = rt @ b[0]; p["body"] = (b[0], b[1], (1 + .16 * flat, 1 + .16 * flat, sz * (b[2][2] if len(b) > 2 else 1)))
        kids = ["head", "chain", "clap", "arm_l", "arm_r"] + ["p_" + n for n, _ in PAN]; sh = {n: np.array([0, 0, (sz - 1) * (s.at[i[n]] - s.at[i["body"]])[2]]) for n in kids}
        for n in ("head", "arm_l", "arm_r"):
            v = p.get(n, np.eye(3)); v = v if isinstance(v, tuple) else (v, np.zeros(3)); p[n] = (v[0], v[1] + sh[n], *(v[2:] or ((1, 1, 1),)))
        T0 = p["root"][1] + rt @ (s.at[1] + b[1]); hv = hover * H
        for n, a in PAN:
            u = np.array([math.cos(a), math.sin(a), 0]); tn = np.array([-math.sin(a), math.cos(a), 0]); o = out + wave * S(ph - 1.5 * a); sdw = 0.
            for (c, w, k) in kick: o += k * math.exp(-(((a - c + math.pi) % TAU - math.pi) / w) ** 2)
            if n == "fl": sdw += open_; o += open_ * .35
            if n == "fr": sdw -= open_; o += open_ * .35
            d = unit(np.array([0, 0, -1.]) + u * math.tan(math.radians(np.clip(o, -14, 50))) + tn * math.tan(math.radians(sdw)) + np.array([0, 1., 0]) * math.tan(math.radians(trail))); k = "p_" + n; loc = align(np.array([0, 0, -1.]), Gb.T @ d); T = T0 + Gb @ (s.at[i[k]] - s.at[1] + sh[k]); z = float(np.clip((T[2] - hv) / (553 * max(.3, -d[2])), .045, 1.07)); q = 1 + .30 * max(0, 1 - z); p[k] = (loc, sh[k], (q, q, z))
        d = hangdir(f, sd); T = T0 + Gb @ (PV - s.at[1] + sh["clap"])
        if floor and d[2] < -.05: ext = ext + (max(0, (T[2] - RB) / -d[2] - L0) - ext) * floor
        elif d[2] < -.05: ext = min(ext, (T[2] - RB) / -d[2] - L0) if T[2] - RB + d[2] * (L0 + ext) < 0 else ext
        W = Gb.T @ align(DD, d); p["chain"] = (W, sh["clap"]); p["clap"] = (W, sh["clap"] + W @ DD * ext); p["eyes"] = OFF if eyes < .02 else (np.eye(3), np.array([0, -106, 0.]), (1, 1, eyes))
        if free is not None: carry(s.rig, p, "clap", Q.BALL, *free); p["chain"] = (W, sh["chain"], (.5, .5, .12))
        return p
    def bd(s, z=0., x=0., y=0., lean=0., roll=0., yaw=0.): return {"root": (np.eye(3), np.array([x, y, z]) * H), "body": (R(lean, roll, yaw), np.zeros(3))}
    def arms(s, p, l, r=None):
        """(out, front, up) for sleeve and cuff, both sides alike unless told otherwise."""
        s.arm(p, "l", *l); s.arm(p, "r", *(r or l))
    REST = ((.50, .06, -.86), (.47, .10, -.87))
    def idle(s, t):
        a = TAU * t; p = s.bd(z=.009 * S(2 * a), x=.020 * S(a), lean=3 + 1.6 * S(2 * a - .5), roll=2.6 * S(a - .1), yaw=6 * S(a + .5)); p["head"] = R(1 - 3 * S(2 * a - 1.0), -1.5 * S(a - .7), -5 * S(a + .1)); k = .5 + .5 * S(2 * a - .9); l = S(a - .5)
        s.arms(p, slerp3u(s.REST, ((.70, .22 + .12 * l, -.70), (.48, .42 + .10 * l, -.78)), k), slerp3u(s.REST, ((.70, .22 - .12 * l, -.70), (.48, .42 - .10 * l, -.78)), k)); return s.put(p, wave=2.6, ph=a, f=1 + 4 * S(2 * a - .8), sd=11 * S(a - .7), open_=2 + 2 * S(2 * a - .6))
    def walk(s, t):
        """There are feet in there, or something like them: it leans into each step, dips, is pushed up again, and one knee after the other lifts the cloth. Hem, sleeves and tongue come after."""
        a = TAU * t; q = (2 * t) % 1; dn = C(2 * a - .5); push = S(2 * a - 1.2); k1 = max(0, S(a + .5)) ** 1.5; k2 = max(0, -S(a + .5)) ** 1.5
        p = s.bd(z=.006 - .026 * dn, x=.026 * S(a - .2), y=-.016 * S(2 * a - .9), lean=11 + 5.0 * C(2 * a - .9), roll=5.5 * S(a - .15), yaw=10 * C(a + .1)); p["head"] = R(-7 - 4.5 * C(2 * a - 1.9), -5.0 * S(a - .7), -9 * C(a - .35))
        w = C(a - .5); s.arms(p, ((.54 + .06 * dn, .06 - .34 * w, -.74), (.55, -.10 - .30 * w, -.82)), ((.54 + .06 * dn, .06 + .34 * w, -.74), (.55, -.10 + .30 * w, -.82)))
        return s.put(p, hover=.012, wave=2.5, ph=2 * a, trail=9 + 5 * C(2 * a - 1.6), f=5 - 13 * C(2 * a - 1.7), sd=15 * S(a - .9), open_=3 + 3 * push, kick=[(-math.pi / 2 - .62, .55, 17 * k1), (-math.pi / 2 + .62, .55, 21 * k2), (math.pi / 2, .9, 7 + 6 * C(2 * a - 2.2))])
    def toll(s, b, big, f0, up):
        """The tongue hits one side on each beat; that side of the robe is thrown out by it."""
        w = math.tanh(2.4 * C(math.pi * b)) / math.tanh(2.4); q = b % 1; hit = math.exp(-q * 5.0) * (1 - math.exp(-q * 40)) if q > 0 else 0; g = 1 if int(b) % 2 == 0 else -1; return w, hit, g, big * w, f0 + up * S(math.pi * q)
    def dance(s, t):
        b = t * 4; w, hit, g, sd, f = s.toll(b, 27, -2, 24); d = snap(b, .24); p = s.bd(z=.030 - .030 * d, x=-.030 * w, lean=3 + 5 * d, roll=-7 * w, yaw=9 * w); p["head"] = R(-8 + 16 * d, 7 * w, 5 * w); o = .5 + .5 * w
        lo, hi = ((.80, .25, -.45), (.45, .75, -.30)), ((.85, .15, .35), (.45, .25, .85)); s.arms(p, slerp3u(lo, hi, 1 - o), slerp3u(lo, hi, o)); return s.put(p, wave=3, ph=TAU * t * 2, kick=[(-.75 if g > 0 else math.pi + .75, .9, 24 * hit)], f=f, sd=sd, open_=8 * hit, ext=16 * S(math.pi * (b % 1)))
    def rave(s, t):
        b = t * 4; w, hit, g, sd, f = s.toll(b, 40, 2, 46); d = snap(b, .22); p = s.bd(z=.060 - .055 * d, x=-.045 * w, lean=-3 + 11 * d, roll=-11 * w, yaw=14 * w); p["head"] = R(-14 + 28 * d, 9 * w, 8 * w); s.arms(p, ((.80 - .15 * w, .20, .62), (.35 - .45 * w, .15 - .1 * d, 1.)), ((.80 + .15 * w, .20, .62), (.35 + .45 * w, .15 - .1 * d, 1.)))
        return s.put(p, out=4, wave=6, ph=TAU * t * 2, kick=[(-.65 if g > 0 else math.pi + .65, 1.0, 34 * hit)], f=f, sd=sd, open_=7 + 12 * hit, ext=50 * S(math.pi * (b % 1)), eyes=.75 + .25 * d)
    def slam(s, t):
        """The tongue swings to one side, then far out to the other and up beside the hood, circles there, and is thrown down on the floor before it at .64; it jumps, drags the cloth after it and is hauled in."""
        cr = np.clip((t - .38) / .16, 0, 1); c = key(t, (0, 0.), (.40, 1.), (.545, 1.10), (.63, 0.)); f = key(t, (.545, 0.), (.64, 1.), (.70, 1.10), (.78, .97), (.93, -.10), (1, 0.)); fa = min(1, max(0, f)); hit = bump(t, .64, .76); h2 = bump(t, .74, .82)
        if t < .545: th = key(t, (0, -4.), (.13, -46.), (.40, 116.), (.47, 121.), (.545, 128.)); az = 90 + 16 * cr * S(cr * 5.2); ext = key(t, (.13, 0.), (.40, 60.), (.545, 82.))
        elif t < .64: u = (t - .545) / .095; th = 128 - 90 * u ** 1.25; az = (90 + 16 * S(5.2)) * (1 - u ** 1.9); ext = 82 + 50 * u
        else: th = key(t, (.64, 38.), (.80, 40.), (.92, -17.), (1, -4.)); az = 0.; ext = key(t, (.64, 132.), (.80, 180.), (.92, 0.), (1, 0.))
        if t < .13: az = 90.
        a, e = math.radians(az), math.radians(th); q = np.array([S(e) * S(a), -S(e) * C(a), -C(e)]); an = math.degrees(math.atan2(-q[1], -q[2])); sd = math.degrees(math.asin(np.clip(q[0], -1, 1))); back = key(t, (0, 0.), (.13, 1.), (.30, 0.))
        fl = (1. if t <= .80 else max(0, 1 - (t - .80) / .05)) if t >= .64 else np.clip((t - .575) / .065, 0, 1) ** 2; jump = 0 if t < .645 else bump(t, .645, .70)
        p = s.bd(z=.060 * c - .012 * back - .045 * fa + .022 * hit - .012 * h2, x=-.050 * c + .02 * back, y=.02 * c - .06 * f, lean=-6 * c + 32 * f - 7 * hit + 3 * h2, roll=-11 * c + 6 * back + 3 * fa * (1 - hit), yaw=-16 * c + 14 * fa * key(t, (.64, 1.), (.86, 0.))); p["head"] = R(-4 * c - 18 * f + 11 * hit - 4 * h2, -7 * c, 18 * c + 4 * S(cr * 6))
        ck = min(1, key(t, (0, 0.), (.38, 1.))) if t < .64 else 0.; s.arms(p, slerp3u(slerp3u(s.REST, ((.90, .10, .42 + .08 * S(cr * 6)), (.75, .05, .75)), ck), ((.55, .85, -.30), (.10, .95, -.35)), fa), slerp3u(slerp3u(s.REST, ((.70, .60, -.25), (-.05, .92, .15 + .08 * S(cr * 6))), ck), ((.95, -.30, -.10), (.80, -.45, .15)), fa))
        if fl > 0 and jump: q = hangdir(an, sd); an += 7 * jump
        return s.put(p, out=6 * c + 10 * hit, wave=2.5, ph=t * 14, f=an, sd=sd, ext=ext - 60 * jump, floor=fl * (1 - .30 * jump), open_=9 * c + 16 * fa * (1 - .4 * hit), kick=[(-math.pi / 2, 1.0, 14 * hit), (math.pi, .9, 15 * c)], eyes=.9 + .15 * fa)
    def pour(s, t):
        """Winds the tongue out to its right, tighter and tighter, and sweeps it low across the hall, straight ahead at .64; it runs on past the end and swings back."""
        cr = np.clip((t - .36) / .16, 0, 1); c = key(t, (0, 0.), (.36, 1.), (.53, 1.12), (.63, 0.)); az = key(t, (0, 0.), (.38, -92.), (.53, -108.), (.64, 0.), (.735, 92.), (.80, 104.), (.88, 78.), (1, 0.), e=lambda u: u if .53 < t < .735 else ease(u)); el = key(t, (0, -9.), (.14, 16.), (.38, 58.), (.53, 68.), (.64, 62.), (.76, 60.), (.90, 24.), (1, -9.)); ext = key(t, (.1, 0.), (.40, 60.), (.53, 84.), (.64, 150.), (.76, 130.), (.94, 0.), (1, 0.)); m = key(t, (.52, 0.), (.64, 1.), (.76, 1.05), (.92, -.06), (1, 0.)); ma = min(1, max(0, m))
        yaw = key(t, (0, 0.), (.38, -28.), (.53, -36.), (.70, 32.), (.78, 37.), (.88, 22.), (1, 0.)); dn = bump(t, .53, .74); p = s.bd(z=.02 * c - .030 * dn, x=.03 * c - .03 * m, lean=2 + 6 * dn + 7 * m, roll=9 * c - 7 * m, yaw=yaw); p["head"] = R(-4 + 4 * dn, 3 * m, -key(t, (0, 0.), (.38, -28.), (.53, -36.), (.73, 32.), (.81, 37.), (.90, 20.), (1, 0.)) * .75)
        ck = min(1, key(t, (0, 0.), (.36, 1.))) if t < .64 else 0.; s.arm(p, "r", *slerp3u(slerp3u(s.REST, ((1., -.10 - .12 * cr, .05 + .10 * cr), (.95, .25 - .2 * cr, .10 + .12 * cr)), ck), ((.45, .90, .05), (-.25, 1., .10)), ma)); s.arm(p, "l", *slerp3u(slerp3u(s.REST, ((.60, .65, -.40), (-.05, .85, .10 + .10 * cr)), ck), ((1., -.25, .10), (.90, -.30, .20)), ma))
        a, e = math.radians(az), math.radians(el); q = np.array([S(e) * S(a), -S(e) * C(a), -C(e)]); fz = math.degrees(math.atan2(-q[1], -q[2])); sd = math.degrees(math.asin(np.clip(q[0], -1, 1))); return s.put(p, f=fz, sd=sd, ext=ext, wave=3, ph=t * 12, out=4 * ma, kick=[(math.pi, 1.0, 17 * c), (0, 1.0, 15 * ma)], open_=5 * c + 6 * ma)
    def roar(s, t):
        """Folds in on itself, lower and lower, then is flung open: body, hood, sleeves, cloth, one after the other."""
        c = key(t, (0, 0.), (.23, 1.), (.315, 1.12), (.40, 0.)); f = key(t, (.30, 0.), (.40, 1.12), (.47, .95), (.74, 1.03), (.87, -.09), (.96, 0.)); fl = key(t, (.33, 0.), (.45, 1.10), (.53, .96), (.77, 1.02), (.90, -.07), (.98, 0.)); fa = min(1, max(0, f)); fb = min(1, max(0, fl)); j = min(1, max(0, (t - .39) / .05)) * S(t * 74) * (1 - ease((t - .5) / .4)) * fa; sw = S(t * 15) * fa
        p = s.bd(z=-.050 * c + .080 * f, x=.012 * sw, lean=21 * c - 14 * f + j, roll=.8 * j + 2.5 * sw, yaw=4 * S(t * 15 - .8) * fa); p["head"] = R(24 * c - 27 * fl + 2.5 * j, 2 * j - 3 * sw, 0); o = .10 * S(t * 15 - 1.2) * fb
        ck = min(1, key(t, (0, 0.), (.23, 1.))) if t < .44 else 0.; s.arms(p, slerp3u(slerp3u(s.REST, ((.30, .70, -.50), (-.45, .75, -.05)), ck), ((1., .10, .30 + o), (.80, .25, .62 + 1.4 * o)), fb), slerp3u(slerp3u(s.REST, ((.30, .70, -.50), (-.45, .75, -.05)), ck), ((1., .10, .30 - o), (.80, .25, .62 - 1.4 * o)), fb))
        return s.put(p, out=-7 * c + 13 * fl, wave=4 * fb, ph=t * 30, open_=-3 * c + 22 * fl, f=-20 * c - 4 * fa + 14 * fa * S(t * 30), sd=26 * fa * S(t * 37), eyes=max(0, f))
    def hurt(s, t):
        k = key(t, (0, 0.), (.16, 1.), (1, 0.)); w = S(t * 17) * (1 - t); p = s.bd(z=.01 * k, y=.06 * k, lean=-15 * k, roll=7 * k + 2 * w, yaw=-13 * k); p["head"] = R(-20 * k, 9 * k, 12 * k); s.arms(p, slerp3u(s.REST, ((.85, .50, .15), (.45, .65, .45)), k)); return s.put(p, out=5 * k, kick=[(-math.pi / 2, 1.1, 20 * k)], f=-9 + 44 * k * C(t * 9), sd=20 * w, open_=10 * k, wave=4 * k, ph=t * 14)
    def stun(s, t):
        a = TAU * t; p = s.bd(x=.03 * S(a), z=-.012, lean=9 + 5 * C(a), roll=9 * S(a), yaw=7 * S(a + .8)); p["head"] = R(14 + 7 * C(a - .7), 14 * S(a - .7), 0); s.arms(p, ((.55, .20 + .2 * S(a), -.80), (.25, .30 + .15 * C(a), -.92)), ((.55, .20 - .2 * S(a), -.80), (.25, .30 + .15 * C(a), -.92))); return s.put(p, wave=5, ph=a, f=4 + 18 * C(a - .9), sd=24 * S(a - .9), open_=4)
    HEAPZ = -.578
    def enter(s, t):
        """A heap of cloth on the floor. It stirs, is pulled up as if by a hook, tolls twice, then opens."""
        up = ease5(np.clip((t - .12) / .30, 0, 1)); hd = ease5(np.clip((t - .24) / .22, 0, 1)); stir = S(t * 60) * math.exp(-((t - .10) / .05) ** 2); ov = math.sin(math.pi * np.clip((t - .38) / .14, 0, 1)); f = key(t, (.72, 0.), (.82, 1.), (.93, 1.), (1, .15)); tl = key(t, (.42, 0.), (.52, 1.), (.55, .9), (.65, -1.), (.68, -.9), (.76, 0.)); h1 = math.exp(-((t - .545) / .03) ** 2); h2 = math.exp(-((t - .675) / .03) ** 2)
        p = s.bd(z=s.HEAPZ * (1 - up) + .035 * ov + .05 * f + .006 * stir, lean=16 * (1 - up) - 11 * f, roll=-7 * tl + 2 * stir, yaw=5 * tl); p["head"] = (R(64 * (1 - hd) - 24 * f - 6 * ov, 14 * (1 - hd) + 6 * tl, 10 * (1 - hd)), np.array([0, -26., -8]) * (1 - hd), (1, 1, 1 - .42 * (1 - hd))); s.arms(p, slerp3u(slerp3u(((.80, .55, -.26), (.75, .60, -.30)), s.REST, up), ((1., .10, .28), (.80, .25, .60)), f))
        q = s.put(p, flat=1 - up, out=5 * ov + 10 * f, wave=5 * up * (1 - up) * 4 + 1.5, ph=t * 30, sd=27 * tl, f=-9 + 21 * abs(tl) + 20 * f * S(t * 40), kick=[(-.7, .9, 24 * h1), (math.pi + .7, .9, 24 * h2)], open_=6 * (h1 + h2) + 20 * f, eyes=max(f, .9 * ease((t - .72) / .06)))
        if up < .999: W = ease5(np.clip((t - .20) / .18, 0, 1)); G, T, _, _ = s.rig.solve(q); k = s.i["clap"]; hung = T[k] + G[k] @ (Q.BALL - s.at[k]); at = np.array([26., -205, RB]) * (1 - W) + hung * W; at[2] = max(at[2], RB); carry(s.rig, q, "clap", Q.BALL, at, slerpR(R(-78, 20, 30), G[k], W))
        if up < .6: q["chain"] = (q["chain"][0], q["chain"][1], (.5, .5, .1 + .9 * up / .6))
        return q
    def die(s, t):
        """The tongue breaks off and rolls away. With nothing left inside, the cloth falls in on itself, the hood last."""
        g = key(t, (0, 0.), (.07, 1.), (.22, 0.)); sg = key(t, (.12, 0.), (.34, 1.)); fl = key(t, (.36, 0.), (.60, 1.), e=lambda u: max(0, u) ** 1.9); hd = key(t, (.44, 0.), (.68, 1.), e=lambda u: max(0, u) ** 1.7); w = S(t * 46) * (1 - fl) * min(1, t * 8); pf = math.sin(math.pi * np.clip((t - .60) / .18, 0, 1))
        p = s.bd(z=.02 * g - .06 * sg * (1 - fl) + s.HEAPZ * fl, y=.03 * g, x=.01 * w, lean=-13 * g + 7 * sg + 8 * fl, roll=3.5 * w, yaw=4 * w); p["head"] = (R(-22 * g + 14 * sg + 52 * hd - 8 * pf, 3 * w + 13 * hd, 12 * hd), np.array([0, -24., 14 * math.sin(math.pi * np.clip((t - .40) / .24, 0, 1)) * 5 - 8 * hd]), (1, 1, 1 - .42 * hd)); s.arms(p, slerp3u(slerp3u(slerp3u(s.REST, ((.95, .25, .30), (.60, .30, .70)), max(g, 0)), ((.50, .15, -.85), (.30, .10, -.95)), sg * (1 - fl)), ((.80, .55, -.26), (.75, .60, -.30)), fl))
        q = s.put(p, flat=fl, out=8 * g + 10 * math.sin(math.pi * fl), wave=4 * (1 - fl), ph=t * 40, f=-9 + 40 * S(t * 26) * min(1, t * 6), sd=16 * S(t * 31), open_=10 * g + 8 * sg, eyes=max(0, g - .2))
        if t > .30:
            q0 = s._drop if getattr(s, "_drop", None) is not None else None
            if q0 is None: G, T, _, _ = s.rig.solve(q); k = s.i["clap"]; q0 = s._drop = (T[k] + G[k] @ (Q.BALL - s.at[k]), G[k].copy())
            u = min(1, (t - .30) / .13); z = q0[0][2] + (RB - q0[0][2]) * u ** 2; b1 = np.clip((t - .43) / .14, 0, 1); b2 = np.clip((t - .57) / .09, 0, 1); z += 62 * 4 * b1 * (1 - b1) + 16 * 4 * b2 * (1 - b2); rr = 1 - (1 - np.clip((t - .30) / .66, 0, 1)) ** 2.0; y = q0[0][1] + (-430 - q0[0][1]) * rr; x = q0[0][0] + 118 * rr; carry(s.rig, q, "clap", Q.BALL, np.array([x, y, z]), R(82 * min(1, rr * 1.35), 0, 0) @ R(0, 0, 0) @ q0[1] if rr < .74 else R(82, 0, 0) @ R(z=-34 * (rr - .74) / .26) @ q0[1]); q["chain"] = (q["chain"][0], q["chain"][1], (1, 1, 1 - .9 * fl))
        return q
def slerp3u(a, b, k): return slerp3(a[0], b[0], k), slerp3(a[1], b[1], k)
def slerpR(A, B, k):
    from scipy.spatial.transform import Rotation as Ro_, Slerp; return Slerp([0, 1], Ro_.from_matrix([A, B]))(k).as_matrix()
def clips(rig):
    m = Quiet(rig, H, stride=.36, foot=(100, 0, 0), hand=(.42, -.06, -.90)); v = .25 * H
    cloth = lambda k, c, mx=34: [dict(bone="p_" + n, tip=(0, 0, -553), k=k * (.86 + .14 * math.sin(a * 3)), c=c, g=0, wind=.10, max=mx) for n, a in PAN]
    sleeve = lambda k, c, mx=42: [q for g, sd in ((1, "l"), (-1, "r")) for q in (dict(bone="arm_" + sd, tip=rig.at[rig.i["fore_" + sd]] - rig.at[rig.i["arm_" + sd]], k=k * 1.9, c=c * 1.35, g=0, max=mx), dict(bone="fore_" + sd, tip=np.array([.42 * g, -.06, -.90]) * 190, k=k, c=c, g=0, max=mx))]
    soft, mid = cloth(30, 4.2) + sleeve(46, 5.0), cloth(60, 6.0) + sleeve(120, 9.5)
    b = lambda n, fr, loop, beats, fps, speed=0, s_=mid: (rig.bake(fr, getattr(m, n), loop, s_, speed=speed, fps=fps), beats)
    return {"idle": b("idle", 40, True, 4, 21, 0, soft), "walk": b("walk", 36, True, 4, 24, v, soft), "dance": b("dance", 48, True, 4, 26), "rave": b("rave", 48, True, 4, 26), "enter": b("enter", 72, False, 6, 24, 0, ()), "slam": b("slam", 40, False, 2, 24), "pour": b("pour", 40, False, 2, 24), "roar": b("roar", 36, False, 2, 24), "hurt": b("hurt", 16, False, 1, 30), "stun": b("stun", 28, True, 2, 30), "die": b("die", 60, False, 4, 26, 0, ())}, {"stride": .36, "boss": 1, "deep": .4}
