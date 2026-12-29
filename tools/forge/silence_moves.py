from crowdmoves import *
import silence as Q
H = 760; PAN = Q.PAN; DD = Q.DD; PV = Q.PV; L0 = 296.; RB = 78.
OFF = (np.eye(3), np.zeros(3), (.01, .01, .01))
def hangdir(f=0., s=0.):      # world direction of the tongue. f: degrees forward, s: degrees toward its left
    a, b = math.radians(f), math.radians(s); return np.array([S(b), -S(a) * C(b), -C(a) * C(b)])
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
        a = TAU * t; p = s.bd(z=.006 * S(a), x=.008 * S(a), lean=3 + S(a), roll=1.2 * S(a), yaw=2 * S(a + .8)); p["head"] = R(2 - 2 * S(a), 2.5 * S(a), 7 * S(a + 1.2)); k = .5 + .5 * S(a + .5); s.arms(p, slerp3u(s.REST, ((.70, .22, -.70), (.48, .42, -.78)), k)); return s.put(p, wave=2.6, ph=a, f=1 + 3 * S(2 * a), sd=9 * S(a), open_=1.5 * S(a))
    def walk(s, t):
        a = TAU * t; p = s.bd(z=.010 + .008 * S(2 * a), x=.012 * S(a), lean=9 + 1.5 * S(2 * a), roll=3.5 * S(a), yaw=5 * C(a)); p["head"] = R(-6 + 2 * S(2 * a - .6), -2.5 * S(a), -5 * C(a)); s.arms(p, ((.54, .10 + .14 * S(a), -.74), (.55, -.10 + .20 * S(a - .5), -.82)), ((.54, .10 - .14 * S(a), -.74), (.55, -.10 - .20 * S(a - .5), -.82)))
        return s.put(p, hover=.02, wave=4.5, ph=2 * a, trail=6, f=4 + 8 * S(2 * a - .4), sd=12 * S(a - .5), open_=3 + 2 * S(2 * a))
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
        """The tongue swings back, out and up over the hood, hangs there, and comes down on the floor at .64."""
        c = key(t, (0, 0.), (.40, 1.), (.52, 1.05), (.63, 0.)); f = key(t, (.52, 0.), (.64, 1.), (.78, 1.), (1, .08)); an = key(t, (0, -9.), (.14, -32.), (.44, 158.), (.52, 166.), e=ease) if t < .52 else (166 - 126 * ((t - .52) / .12) ** 1.7 if t < .64 else key(t, (.64, 40.), (.80, 40.), (.93, -20.), (1, -9.))); hit = math.sin(math.pi * np.clip((t - .64) / .15, 0, 1))
        p = s.bd(z=.055 * c - .035 * f - .012 * hit, y=.03 * c - .06 * f, lean=-13 * c + 33 * f, roll=2 * c); p["head"] = R(-14 * c - 14 * f + 8 * hit, 0, 0); s.arms(p, slerp3u(slerp3u(s.REST, ((.85, .15, .30), (.45, .20, .85)), min(1, c)), ((.90, .30, -.30), (.70, .45, -.50)), f))
        ext = key(t, (.16, 0.), (.44, 60.), (.52, 70.)) if t < .52 else (70 + 60 * (t - .52) / .12 if t < .64 else key(t, (.64, 130.), (.80, 190.), (.93, 0.), (1, 0.))); return s.put(p, out=7 * c + 9 * hit, wave=2, ph=t * 9, f=an, ext=ext, floor=(1.0 if .64 <= t <= .80 else (np.clip((t - .56) / .08, 0, 1) ** 2 if t < .64 else max(0, 1 - (t - .80) / .06))) , open_=10 * c + 14 * f * (1 - .4 * hit), kick=[(-math.pi / 2, 1.0, 12 * hit)], eyes=.9 + .15 * f)
    def pour(s, t):
        """Winds the tongue out to its right and sweeps it low across the hall, straight ahead at .64."""
        c = key(t, (0, 0.), (.42, 1.), (.52, 1.), (.62, 0.)); f = key(t, (.50, 0.), (.64, .55), (.74, 1.), (.84, 1.), (1, 0.)); az = key(t, (0, 0.), (.42, -98.), (.52, -104.), (.64, 0.), (.75, 84.), (.84, 88.), (1, 0.), e=lambda u: u if .52 < t < .75 else ease(u)); el = key(t, (0, -9.), (.16, 14.), (.42, 62.), (.52, 66.), (.64, 62.), (.76, 60.), (.88, 28.), (1, -9.)); ext = key(t, (.1, 0.), (.44, 70.), (.64, 150.), (.76, 130.), (.94, 0.), (1, 0.)); m = key(t, (.50, 0.), (.64, 1.), (.80, .8), (1, 0.))
        yaw = -30 * c + 34 * key(t, (.52, 0.), (.75, 1.), (.84, 1.), (1, 0.)); p = s.bd(z=.02 * c, x=.03 * c - .02 * m, lean=2 + 9 * m, roll=9 * c - 5 * m, yaw=yaw); p["head"] = R(-4, 0, -yaw * .75); s.arm(p, "r", *slerp3u(slerp3u(s.REST, ((1., -.10, .05), (.95, .25, .10)), c), ((.45, .90, .05), (-.25, 1., .10)), m)); s.arm(p, "l", *slerp3u(slerp3u(s.REST, ((.60, .65, -.40), (-.05, .85, .10)), c), ((1., -.25, .10), (.90, -.30, .20)), m))
        a, e = math.radians(az), math.radians(el); q = np.array([S(e) * S(a), -S(e) * C(a), -C(e)]); fz = math.degrees(math.atan2(-q[1], -q[2])); sd = math.degrees(math.asin(np.clip(q[0], -1, 1))); return s.put(p, f=fz, sd=sd, ext=ext, wave=3, ph=t * 8, out=3 * m, kick=[(math.pi if t < .58 else 0, 1.0, 16 * c + 12 * m)], open_=7 * (c + m) * .7)
    def roar(s, t):
        c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.41, 1.), (.80, 1.), (1, 0.)); j = f * S(t * 74) * (1 - ease((t - .5) / .45)); p = s.bd(z=-.045 * c + .075 * f, lean=20 * c - 13 * f + j, roll=.8 * j); p["head"] = R(24 * c - 27 * f + 2.5 * j, 2 * j, 0); s.arms(p, slerp3u(slerp3u(s.REST, ((.30, .70, -.50), (-.45, .75, -.05)), c), ((1., .10, .30), (.80, .25, .62)), f))
        return s.put(p, out=-7 * c + 12 * f, wave=3 * f, ph=t * 40, open_=-3 * c + 22 * f, f=-20 * c - 4 * f + 14 * f * S(t * 30), sd=26 * f * S(t * 37), eyes=f)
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
    m = Quiet(rig, H, stride=.36, foot=(100, 0, 0), hand=(.42, -.06, -.90)); sp = [dict(bone="p_" + n, tip=(0, 0, -553), k=70, c=7.5, g=0, wind=.10, max=30) for n, _ in PAN]; v = .25 * H; nm = {0: sp}
    b = lambda n, fr, loop, beats, fps, speed=0, s_=sp: (rig.bake(fr, getattr(m, n), loop, s_, speed=speed, fps=fps), beats)
    return {"idle": b("idle", 40, True, 4, 21), "walk": b("walk", 36, True, 4, 24, v), "dance": b("dance", 48, True, 4, 26), "rave": b("rave", 48, True, 4, 26), "enter": b("enter", 72, False, 6, 24, 0, ()), "slam": b("slam", 40, False, 2, 24), "pour": b("pour", 40, False, 2, 24), "roar": b("roar", 36, False, 2, 24), "hurt": b("hurt", 16, False, 1, 30), "stun": b("stun", 28, True, 2, 30), "die": b("die", 60, False, 4, 26, 0, ())}, {"stride": .36, "boss": 1, "deep": .4}
