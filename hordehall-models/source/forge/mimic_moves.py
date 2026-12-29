from crowdmoves import *
H = 612
class Chest(Two):
    """No arms and no head: it talks with its lid. mouth 0 = as drawn, 1 = shut, below 0 = wider."""
    def mouth(s, p, a, chew=0.0): p["lid"] = R(26 * a, 0, 0); p["jaw"] = R(-13 * a if a > 0 else -7 * a + 4 * chew)
    def fin(s, p, n, t, l=(0, 0, 0), r=(0, 0, 0), pit=(0, 0), yaw=(0, 0)): s.feet(p, l, r, pit, yaw); return p
    def walk(s, t, run=False):
        D = s.D / s.H * (1.8 if run else 1); duty = .56 if not run else .30
        def step(u):
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, 12 * ease((k - .7) / .3)
            k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .35 + .65 * ease5(k))), s.lift * (1.5 if run else 1) * math.sin(math.pi * k ** .8), 12 * (1 - ease(k / .4)) - 10 * ease((k - .55) / .45)
        fl, hl, pl = step(t); fr, hr, pr = step(t + .5); a = TAU * t; q = 1.25 if run else 1
        p = s.base(z=-.018 - .012 * C(2 * a - .5), x=.035 * S(a + .15), lean=(9 if run else 3) + 1.5 * C(2 * a), roll=7.5 * q * S(a + .15), yaw=9 * q * C(a), sq=.018 * C(2 * a - .5))
        if run: s.mouth(p, .34 + .66 * C(2 * a - .4), .5)
        else: s.mouth(p, .06 + .26 * C(2 * a - .8))
        p["top"] = R(2.5 * C(2 * a - 1.2), -5 * S(a - .3)); return s.fin(p, "walk", t, (0, -fl, hl), (0, -fr, hr), (pl, pr))
    def run(s, t): return s.walk(t, True)
    def hide(s, t):
        """Four beats: a heap of gold with a shut chest in it. Once it peeps."""
        b = t * 4; br = S(TAU * t); pk = key(b % 4, (2.0, 0.), (2.25, 1.), (2.9, 1.), (3.05, 0.)); p = {"root": (np.eye(3), np.array([0, 0, -.158]) * s.H), "body": (R(0, 0, 7 * pk * S((b - 2.25) * 4.5)), np.zeros(3), (1.03 - .006 * br, 1.03 - .006 * br, .97 + .010 * br)), "coat": (np.eye(3), np.zeros(3), (1.05, 1.05, 1))}; s.mouth(p, 1 - .42 * pk); return s.fin(p, "hide", t, (0, 0, -.02), (0, 0, -.02))
    def sway(s, t):
        """The lid flies open on every beat and the heap inside jumps, then it claps shut again; it rocks from foot to foot under it."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.2 * C(a)) / math.tanh(2.2); q = b % 1; o = ease(q / .20) if q < .20 else 1 - ease((q - .20) / .62); o = max(0, o); hop = math.sin(math.pi * np.clip(q / .62, 0, 1)); cl = math.exp(-((q - .86) / .07) ** 2)
        p = s.base(z=-.050 * (1 - o), x=.045 * side, lean=4 - 9 * o + 5 * cl, roll=9 * side, yaw=11 * side, sq=.08 * (1 - o) - .05 * o); s.mouth(p, .72 - 1.85 * o + .20 * cl, .4); p["top"] = (R(-10 * o, 12 * C(a - .8), 0), np.array([10 * C(a - .8), 8 * o, 46 * hop])); w = 1 + .07 * hop; p["coat"] = (R(0, -5 * side), np.zeros(3), (w, w, 1 - .03 * hop))
        tl, tr = max(0, -C(a)), max(0, C(a)); return s.fin(p, "sway", t, (0, 0, .035 * tl ** 2), (0, 0, .035 * tr ** 2), (10 * tl, 10 * tr), (12, -12))
    def pull(s, t):
        """Two beats: swings to one side with the mouth open, snaps it shut on the beat, then the other."""
        b = t * 2; q = b % 1; first = b < 1; k = (2 * ease(q / .24) - 1) * (-1 if first else 1); d = snap(q, .16); p = s.base(z=-.035 * d, x=.03 * k, lean=5 * d, roll=6 * k, yaw=26 * k, sq=.06 * d); s.mouth(p, 1.0 - 1.45 * math.sin(math.pi * q) ** 1.2); p["top"] = R(-8 * (1 - d) + 6 * d, 6 * k)
        l, r = max(0, -k), max(0, k); return s.fin(p, "pull", t, (.01, -.02 * l, .035 * l * d), (-.01, -.02 * r, .035 * r * d), (0, 0), (10, -10))
    def star(s, t):
        b = t * 4; q = b % 1; o = math.sin(math.pi * q) ** .8; alt = 1 if int(b) % 2 == 0 else -1; low = 1 - o; h = .045 * o; p = s.base(z=h - .06 * low, lean=7 * low - 9 * o, roll=7 * alt * o, yaw=10 * alt * o, sq=.10 * low - .07 * o); s.mouth(p, .95 * low - .95 * o); p["coat"] = (np.eye(3), np.zeros(3), (1 + .10 * o, 1 + .10 * o, 1)); p["top"] = (R(-10 * o), np.array([0, 0, 16 * o]))
        w = .07; return s.fin(p, "star", t, (w * o, 0, h * .8), (-w * o, 0, h * .8), (16 * o, 16 * o), (16 * o, -16 * o))
    def bang(s, t):
        """The lid slams on each beat."""
        b = t * 2; q = b % 1; d = snap(q, .16); m = S(math.pi * b); p = s.base(z=-.04 * d, y=-.02 * d, lean=-7 + 17 * d, roll=5 * m, yaw=6 * m, sq=.06 * d); s.mouth(p, -.75 + 1.75 * d); p["top"] = R(-10 + 18 * d); return s.fin(p, "bang", t, (.02, -.02, 0), (-.02, .02, 0), (0, 0), (12, -12))
    def stomp(s, t):
        b = t * 4; q = b % 1; left = int(b) % 2 == 0; up = math.sin(math.pi * min(1, q / .92)) ** .9 if q < .92 else 0; g = 1 if left else -1; p = s.base(z=.012 * up - .035 * (1 - up), x=-.05 * g * up, lean=2, roll=-14 * g * up, yaw=8 * g * up, sq=.06 * (1 - up)); s.mouth(p, .75 - 1.0 * up); p["top"] = R(0, -8 * g * up); hi = .10 * up; return s.fin(p, "stomp", t, (.015, -.05 * up * left, hi * left), (-.015, -.05 * up * (not left), hi * (not left)), (-10 * up * left, -10 * up * (not left)), (10, -10))
    def lunge(s, t):
        """Rears back with the mouth thrown wide, leaps, and bites shut."""
        c = key(t, (0, 0.), (.38, 1.), (.46, 1.), (.64, 0.)); f = key(t, (.44, 0.), (.68, 1.), (1, .9)); bite = key(t, (.58, 0.), (.68, 1.), e=lambda u: u * u if u > 0 else 0); sh = math.sin(t * 60) * (1 - ease((t - .7) / .28)) if t > .7 else 0; hop = math.sin(math.pi * np.clip((t - .44) / .24, 0, 1))
        p = s.base(z=-.06 * c + .10 * hop - .03 * f * (1 - hop), y=.10 * c - .30 * f, lean=-20 * c + 27 * f, roll=3 * sh, yaw=4 * sh, sq=.09 * c - .07 * hop + .05 * bite); op = -1.30 * c - .9 * hop * (1 - bite); s.mouth(p, op * (1 - bite) + 1.05 * bite); o_ = max(0, -op) * (1 - bite); p["top"] = (R(-20 * o_ - 24 * f * bite), np.array([0, 44 * o_, 34 * o_])); p["coat"] = R(-10 * hop)      # the coins ride up on the lid, they never poke through it
        return s.fin(p, "lunge", t, (.02, .03 * c - .28 * f, .07 * hop), (-.02, .05 * c - .20 * f, .09 * hop), (18 * hop, 24 * hop), (8, -8))
    def die(s, t):
        """The lid claps shut, it totters, its legs go, and it melts down into a loose heap with the chest askew on it."""
        cl = key(t, (0, -.6), (.10, 1.1), (.18, .8), (.30, 1.), (.62, 1.), (.72, .72), (.80, 1.), (.88, .92), (.94, 1.), (1, 1.)); w = S(t * 30) * (1 - ease((t - .16) / .26)); k = key(t, (.24, 0.), (.62, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .62) / .16, 0, 1)); g = key(t, (0, 0.), (.08, 1.), (.24, .3), (.4, 0.)); H_ = s.H
        p = {"root": (np.eye(3), np.array([.03 * k, .05 * g, -.175 * k + .015 * b]) * H_), "body": (R(-12 * g + 5 * k, 5 * w + 4 * k, 6 * w), np.array([0, 0, 0.]), (1 + .20 * k + .05 * b, 1 + .20 * k + .05 * b, 1 - .40 * k - .05 * b)), "coat": (R(0, -3 * k), np.array([0, 0, -.115 * k]) * H_, (1 + .42 * k + .08 * b, 1 + .36 * k + .08 * b, 1 - .52 * k)),
             "top": (R(6 * k, 20 * k, 30 * k), np.array([.02, .05, -.27]) * H_ * k, (1 + .15 * k, 1 + .15 * k, 1 - .1 * k))}
        s.mouth(p, cl); L = p["lid"]; J = p["jaw"]; Q = R(12 * k, 13 * k, 9 * k); sh = np.array([-.03, -.06, -.185]) * H_ * k; p["lid"] = (Q @ L, sh); p["jaw"] = (Q @ J, sh)
        for sd, q in (("l", 1), ("r", -1)): p["leg_" + sd] = (R(-20 * k, 0, 14 * q * k), np.array([.05 * q * k, -.05 * k, .12 * k]) * H_, (1, 1, 1 - .35 * k))
        return p
    def rise(s, t):
        """Coins heave up through the floor, then the lid pops."""
        k = ease5(min(1, t / .66)); o = math.sin(math.pi * np.clip((t - .56) / .40, 0, 1)); p = s.base(z=-1.04 * (1 - k) + .03 * o, yaw=40 * (1 - k), roll=5 * S(t * 26) * (1 - k), sq=-.07 * o); s.mouth(p, 1 - 1.9 * o - .6 * ease((t - .85) / .15)); p["top"] = R(-14 * o); return s.fin(p, "rise", t, (0, 0, -1.04 * (1 - k)), (0, 0, -1.04 * (1 - k)))
    def stun(s, t):
        a = TAU * t; p = s.base(x=.035 * S(a), z=-.03, lean=5 + 6 * C(a), roll=11 * S(a), yaw=9 * S(a + .8)); s.mouth(p, -.05 + .40 * S(2 * a + .6)); p["jaw"] = R(6 + 5 * C(2 * a), 5 * S(a)); p["top"] = R(8 * C(a - .8), 14 * S(a - .8)); return s.fin(p, "stun", t, (.02, -.02, 0), (-.02, .03, 0), (0, 0), (10, -10))
def far_heap(V, N, uv, T, tris, W):
    """The light version, made here because the shared one tears a coat of eighty loose coins: only the faces of the coins, and a simpler chest."""
    import pickle, make, mimic, meshoptimizer
    pid = pickle.load(open(f"{make.CACHE}/mimic_mesh.pkl", "rb"))["pid"][T[:, 0]]; g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]; keep = []; P = np.ascontiguousarray(V.astype("f4"))
    for i, p in enumerate(mimic.parts):
        t = T[pid == i]; n = g[pid == i]
        if p.name.startswith("row") or p.name == "top":
            row = mimic.TOP if p.name == "top" else mimic.CO[int(p.name[3:])]; c = V[t].mean(1); k = np.argmin(np.linalg.norm(c[:, None] - np.array([x[0] for x in row])[None], axis=2), 1); D = np.array([x[1] for x in row])[k]; t = t[(n * D).sum(1) > .8]; want = .27
        elif p.name in ("back", "bstr", "bband", "bhin", "bst", "core"): t = t[(n[:, 1] > -.6) | (p.name == "core")]; want = .4      # the shut lid behind
        elif p.name in ("well", "under", "lst", "hinge"): t = t[n[:, 1] < .1]; want = .45
        else: t = t[n[:, 1] < .55]; want = .37
        if not len(t): continue
        a = np.ascontiguousarray(t.astype("u4").ravel()); o = np.zeros_like(a); k = meshoptimizer.simplify(o, a, P, target_index_count=int(len(t) * want) * 3, target_error=.05); keep.append(o[:k].reshape(-1, 3))
    t = np.concatenate(keep); u, inv = np.unique(t, return_inverse=True); return u, inv.reshape(-1, 3)
def clips(rig):
    import __main__
    if hasattr(__main__, "far_mesh"): __main__.far_mesh = far_heap
    sp = [dict(bone="coat", tip=(0, 0, -220), k=150, c=11, g=0, wind=.15, max=11)]
    m = Chest(rig, H, stride=.56, foot=(104, 0, 0), springs=sp, lift=.055); v = 1.6 / 1.8 * H; no = ()
    b = lambda n, fr, loop, beats, fps, speed=0, s_=sp: (rig.bake(fr, getattr(m, n), loop, s_, speed=speed, fps=fps), beats)
    return {"walk": b("walk", 20, True, 2, 40, v), "run": b("run", 16, True, 2, 40, v), "hide": b("hide", 32, True, 4, 18, 0, no), "pull": b("pull", 20, True, 2, 22), "sway": b("sway", 32, True, 4, 18), "star": b("star", 40, True, 4, 22, 0, no), "bang": b("bang", 16, True, 2, 18), "stomp": b("stomp", 32, True, 4, 18),
            "lunge": b("lunge", 20, False, 2, 24, 0, no), "die": b("die", 26, False, 2, 24, 0, no), "rise": b("rise", 14, False, 2, 20, 0, no), "stun": b("stun", 14, True, 2, 16)}, {"stride": round(.56 * 1.8 / 2.0, 4)}
