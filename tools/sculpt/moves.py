"""The clips small two-legged monsters share. Angles in degrees, moves in model units. Beat lands on t = 0."""
import math
S, C, PI2 = math.sin, math.cos, math.tau


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def snap(t, k=3): return 1 - (1 - min(1, max(0, t))) ** k
def key(t, *ks):
    """key(t, (0, a), (.5, b) ...) eased between the points."""
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: return x + (y - x) * ease((t - a) / (b - a))
    return ks[-1][1]
def land(t):
    """0 on the beat (squashed), up to 1 in the middle of the hop."""
    return S(math.pi * (t % 1)) ** .8


def small(s, H=1.2, arm=1.0, lean=1.0, hop=1.0, arms=(1, 1), stretch=1.0, extra=None, slim=1.0, groove=False):
    """H = body height. Bones: body head arm_l fore_l arm_r fore_r leg_l leg_r (flame)."""
    def P(y=0, sq=1, body=(0, 0, 0), head=(0, 0, 0), al=(0, 0, 0), fl=(0, 0, 0), ar=(0, 0, 0), fr=(0, 0, 0), ll=(0, 0, 0), lr=(0, 0, 0), root=(0, 0, 0), x=0, z=0, lly=0, lry=0, fm=0, fs=1, hs=1, long=1, lit=0):
        y, sq = y * hop, 1 + (sq - 1) * hop ** .5; w = 1 / math.sqrt(max(.2, sq)); long = 1 + (long - 1) * stretch
        al, fl = [tuple(q * arms[0] for q in v) for v in (al, fl)]; ar, fr = [tuple(q * arms[1] for q in v) for v in (ar, fr)]
        ll, lr = [(q[0] * slim, q[1], q[2] * slim) for q in (ll, lr)]
        return dict(root=dict(t=(x * H, y * H, z * H), r=root), body=dict(r=body, s=(w, sq, w), t=(0, (sq - 1) * .12 * H, 0)), head=dict(r=head, s=hs), arm_l=dict(r=al, s=long), fore_l=dict(r=fl), arm_r=dict(r=ar, s=long), fore_r=dict(r=fr), hand_l=dict(s=max(.01, lit), r=(0, 0, 0)), hand_r=dict(s=max(.01, lit), r=(0, 0, 0)),
            leg_l=dict(r=ll, t=(0, lly * H, 0)), leg_r=dict(r=lr, t=(0, lry * H, 0)), flame=dict(r=(fm * .4, 0, fm), s=(1 / fs ** .4, fs, 1 / fs ** .4)))

    def walk(t):
        a = PI2 * t; h = land(t * 2)
        return P(y=.10 * h, sq=.86 + .20 * h, body=(6 * lean, 9 * S(a), 9 * S(a)), head=(-3, -7 * S(a), -13 * S(a)),
            al=(42 * S(a) * arm, 0, -28 - 14 * h), ar=(-42 * S(a) * arm, 0, 28 + 14 * h), fl=(-25 - 20 * S(a), 0, 0), fr=(-25 + 20 * S(a), 0, 0),
            ll=(-40 * S(a), 0, 0), lr=(40 * S(a), 0, 0), lly=.09 * max(0, C(a)), lry=.09 * max(0, -C(a)), fm=-18 * S(a - .7), fs=.9 + .25 * h)

    def pull(t):
        """Rings an imaginary bell: reaches for the rope, hauls it down on the beat."""
        up = key(t * 2 % 1, (0, 0), (.22, .1), (.62, 1), (.8, 1), (1, 0)); q = 1 if t < .5 else -1
        return P(y=.20 * up, sq=.74 + .42 * up, body=(4 + 14 * (1 - up), 12 * q * (1 - up), 0), head=(-22 * up + 10 * (1 - up), 0, 10 * q * (1 - up)),
            long=1.3 + .6 * up, lit=1, al=(-55 * (1 - up), 0, -16 - 126 * up), ar=(-55 * (1 - up), 0, 16 + 126 * up), fl=(-50 * (1 - up), 0, -14 * up), fr=(-50 * (1 - up), 0, 14 * up),
            ll=(-8 * up, 0, -14 * (1 - up)), lr=(12 * up, 0, 14 * (1 - up)), fm=10 * q * up, fs=.75 + .6 * up)

    def sway(t):
        """Arms up like a concert crowd, the whole body leaning over on every second beat."""
        a = PI2 * t; q = S(a) if abs(S(a)) > 1e-6 else 0; q = math.copysign(abs(q) ** .6, q); h = land(t * 4)
        return P(y=.05 * h, sq=.90 + .14 * h, x=.10 * q, root=(0, 0, -20 * q), body=(0, 14 * q, -6 * q), head=(-6, 0, -18 * q),
            long=1.8, lit=1.1, al=(0, 0, -128 - 20 * q), ar=(0, 0, 128 - 20 * q), fl=(0, 0, -10 - 18 * q), fr=(0, 0, 10 - 18 * q),
            ll=(0, 0, 18 * q - 8), lr=(0, 0, 18 * q + 8), lly=.12 * max(0, q), lry=.12 * max(0, -q), fm=34 * S(a - .9), fs=1.05 + .15 * h)

    def star(t):
        """Two star jumps, then a full spin."""
        b = t * 4; h = land(b)
        if b < 2:
            o = key(b % 1, (0, 0), (.4, 1), (.75, 1), (1, 0))
            return P(y=.24 * o, sq=.76 + .36 * o, long=1.3 + .5 * o, lit=1, al=(0, 0, -30 - 85 * o), ar=(0, 0, 30 + 85 * o), fl=(-20, 0, 0), fr=(-20, 0, 0), ll=(0, 0, -44 * o), lr=(0, 0, 44 * o), head=(-14 * o + 6, 0, 0), fs=.8 + .5 * o)
        q = ease((b - 2) / 2)
        return P(y=.08 * h, sq=.88 + .16 * h, root=(0, 360 * q, 0), long=1.7, lit=1, al=(0, 0, -78), ar=(0, 0, 78), fl=(0, 0, 0), fr=(0, 0, 0), ll=(26 * S(b * math.pi), 0, 0), lr=(-26 * S(b * math.pi), 0, 0), head=(0, 0, 14 * S(b * math.pi)), fm=20, fs=1.1)

    def lunge(t):
        """Wind up low, then throw itself forward with both arms over its head."""
        w = key(t, (0, 0), (.4, 1), (.55, 0), (1, 0)); g = key(t, (0, 0), (.4, 0), (.7, 1), (1, .75))
        return P(y=-.04 * w + .22 * g, z=-.10 * w + .12 * g, sq=1 - .34 * w + .16 * g, body=(-16 * w + 30 * g, 0, 0), head=(12 * w - 26 * g, 0, 0), hs=1 + .10 * g, long=1 + .8 * g, al=(40 * w - 125 * g, 0, -20 - 22 * g), ar=(40 * w - 125 * g, 0, 20 + 22 * g),
            fl=(-30 * w, 0, 0), fr=(-30 * w, 0, 0), ll=(30 * g, 0, 0), lr=(44 * g, 0, 0), fm=0, fs=1 - .4 * w + .8 * g)

    def die(t):
        """Knocked off its feet: snaps back, head and arms fly wide, folds flat."""
        k = snap(t * 1.6); f = ease((t - .35) / .65)
        return dict(root=dict(t=(0, (.34 * S(math.pi * min(1, t * 1.25))) * H, -.62 * k * H), r=(-84 * ease(t * 1.5), 0, 0)), body=dict(s=(1 + .25 * f, 1 - .55 * f, 1 - .1 * f), t=(0, 0, 0)),
            head=dict(t=(.04 * H * k, .30 * H * k, .22 * H * f), r=(-60 * k, 40 * k, 30 * k), s=1 - .5 * f), arm_l=dict(t=(-.26 * H * k, .05 * H, 0), r=(0, 0, -150 * k), s=1 - .6 * f), arm_r=dict(t=(.28 * H * k, .05 * H, 0), r=(0, 0, 160 * k), s=1 - .6 * f),
            leg_l=dict(t=(-.10 * H * k, 0, .1 * H * k), r=(-70 * k, 0, 0), s=1 - .5 * f), leg_r=dict(t=(.12 * H * k, 0, .06 * H * k), r=(-40 * k, 0, 0), s=1 - .5 * f), flame=dict(s=max(.02, 1 - 1.7 * t)), hand_l=dict(s=.01), hand_r=dict(s=.01))

    def rise(t):
        """Climbs out of the floor and stretches."""
        k = snap(t, 2); o = S(math.pi * k)
        return P(y=-1.15 * (1 - k), sq=.7 + .3 * k + .35 * o, al=(-160 * (1 - k * .8), 0, -20), ar=(-160 * (1 - k * .8), 0, 20), head=(-20 * (1 - k), 0, 0), fs=max(.05, k))

    def stun(t):
        a = PI2 * t
        return P(sq=.82, body=(12, 8 * S(a), 7 * C(a)), head=(16 + 8 * S(a), 30 * S(a), 16 * C(a)), al=(-10, 0, -12), ar=(-10, 0, 12), fs=.5, fm=20 * S(a))

    # ---- the little crowd: both arms in the air nearly all the time, so any single picture reads as a dance floor.
    # Every clip is the same turned the other way after half its length, so a row that starts half way leans against the next.
    def G(up=1.0, tilt=0.0, e=1.0, open_=0.0, bend=16, **kw):
        """up 0..1 raises both arms, tilt swings them sideways, e stretches the forearms, open_ spreads them."""
        a = 106 * up - open_; d = P(al=(-10, 0, -a - tilt), ar=(-10, 0, a - tilt), fl=(0, 0, -bend * up - tilt * .5), fr=(0, 0, bend * up - tilt * .5), long=1 + .5 * up, **kw); q = .125 * H * e * up
        d["fore_l"]["t"], d["fore_r"]["t"] = (-q, -q, 0), (q, -q, 0)
        for h in ("hand_l", "hand_r"): d[h] = dict(s=1 + .28 * up)
        return d
    def beat_(t):
        """One beat: down on it with bent knees, a clear hop, land. Gives (height, squash 0..1)."""
        b = t % 1; return max(0.0, S(math.pi * min(1, max(0, (b - .14) / .72)))) ** .8, max(0.0, 1 - b / .20, (b - .84) / .16)
    def side(t):
        """-1..1 and stays at the ends most of the time."""
        v = S(PI2 * t); return math.copysign(min(1, abs(v) * 1.7) ** .8, v) if abs(v) > 1e-6 else 0.0
    def legs(q, h, c): return dict(ll=(-16 * c, 0, 15 * q - 12 * c - 10 * h), lr=(-16 * c, 0, 15 * q + 12 * c + 10 * h), lly=.13 * max(0, q) + .05 * c, lry=.13 * max(0, -q) + .05 * c)
    def g_walk(t):
        """Comes up the hall with its hands up, stepping and pumping one arm at a time."""
        a = PI2 * t; h, c = beat_(t * 2); q = side(t + .10); d = G(.96, -4 * q, .9, y=.09 * h, sq=1.04 - .14 * c + .03 * h, x=.05 * q, root=(0, 0, -12 * q), body=(5, 10 * q, -5 * q), head=(-5, 0, -8 * q),
            ll=(-34 * S(a), 0, 0), lr=(34 * S(a), 0, 0), lly=.10 * max(0, C(a)), lry=.10 * max(0, -C(a)), fm=22 * S(a - .8), fs=1 + .15 * h)
        for n, sg in (("fore_l", -1), ("fore_r", 1)): k = .10 * H * (1 + .5 * sg * q); d[n]["t"] = (sg * k, -k, 0)
        return d
    def g_pull(t):
        """Up, up, up: hands stay high, the whole body leans one way on one beat and the other way on the next."""
        h, c = beat_(t * 2); q = side(t + .06)
        return G(1 - .06 * c, -9 * q, 1.0 + .12 * c, y=.18 * h, sq=1.06 - .18 * c + .03 * h, x=.09 * q, root=(0, 0, -19 * q), body=(6 * c, 12 * q, -7 * q), head=(-6 - 2 * c, 0, -10 * q), fm=30 * side(t - .06), fs=1 + .25 * h - .1 * c, **legs(q, h, c))
    def g_sway(t):
        """A slow concert wave: two beats over to one side, two to the other, a bounce on each."""
        h, c = beat_(t * 4); q = side(t + .05)
        return G(1.0, -12 * q, 1.05 + .08 * c, y=.09 * h, sq=1.05 - .15 * c, x=.13 * q, root=(0, 0, -24 * q), body=(4 * c, 16 * q, -9 * q), head=(-6 - 2 * c, 0, -14 * q), fm=36 * side(t - .05), fs=1.05 + .15 * h, **legs(q, h, c * .8))
    def g_star(t):
        """A star jump on each beat, with a spin one way, then the other."""
        h, c = beat_(t * 4); u = t * 2 % 1; g = 1 if t < .5 else -1; turn = ease((u - .5) / .5); q = g * (1 - turn) * min(1, u * 5)
        d = G(1 - .04 * c, -3 * q, 1.0 + .12 * c, 12 * h, y=.22 * h, sq=1.06 - .18 * c + .03 * h, root=(0, 360 * turn * g, -13 * q), head=(-8 * h - 6 * c, 0, -8 * q), fm=20 * q, fs=1 + .35 * h - .1 * c)
        d["leg_l"], d["leg_r"] = dict(r=(-14 * c, 0, -30 * h - 10 * c)), dict(r=(-14 * c, 0, 30 * h + 10 * c)); return d
    if groove: walk, pull, sway, star = g_walk, g_pull, g_sway, g_star

    names = {b[0] for b in s.bones}
    for name, n, fn, kw in (("walk", 16, walk, dict(beats=2)), ("pull", 16, pull, dict(beats=2)), ("sway", 24, sway, dict(beats=4)), ("star", 32, star, dict(beats=4)), ("lunge", 12, lunge, dict(loop=False)),
            ("die", 12, die, dict(loop=False)), ("rise", 10, rise, dict(loop=False)), ("stun", 12, stun, dict(beats=2))):
        def f(t, fn=fn, name=name):
            q = {k: v for k, v in fn(t).items() if k in names}
            if extra:
                for k, v in extra(name, t).items(): q[k] = {**q.get(k, {}), **v}
            return q
        s.clip(name, n, f, **kw)


def beast(s, H=1.0):
    """Four legs, a heavy head. Bones: body head leg_l leg_r (front) back_l back_r tail."""
    def P(y=0, r=(0, 0, 0), b=(0, 0, 0), h=(0, 0, 0), fl=0, fr=0, bl=0, br=0, ly=(0, 0, 0, 0), sq=1, z=0, tail=0, ht=0):
        return dict(root=dict(t=(0, y * H, z * H), r=r), body=dict(r=b, s=(1 / math.sqrt(sq), sq, 1)), head=dict(r=h, t=(0, ht * H, 0)), leg_l=dict(r=(fl, 0, 0), t=(0, ly[0] * H, 0)), leg_r=dict(r=(fr, 0, 0), t=(0, ly[1] * H, 0)),
            back_l=dict(r=(bl, 0, 0), t=(0, ly[2] * H, 0)), back_r=dict(r=(br, 0, 0), t=(0, ly[3] * H, 0)), tail=dict(r=(0, 0, tail)))
    def walk(t):
        a = PI2 * t; h = land(t * 2)
        return P(y=.05 * h, b=(0, 0, 4 * S(a)), h=(7 * C(2 * a), 0, -4 * S(a)), fl=30 * S(a), fr=-30 * S(a), bl=-28 * S(a), br=28 * S(a), ly=(.07 * max(0, C(a)), .07 * max(0, -C(a)), .06 * max(0, -C(a)), .06 * max(0, C(a))), tail=30 * S(a), sq=.96 + .05 * h)
    def bang(t):
        k = key(t * 2 % 1, (0, 1), (.3, .6), (.7, -1), (1, 1)); q = 1 if t < .5 else -1
        return P(y=.04 * (1 - k), h=(24 * k, 14 * q, 8 * q), ht=.05 * -k, b=(4 * k, 0, 0), sq=.97 - .05 * k, tail=50 * q)
    def sway(t):
        a = PI2 * t; q = S(a)
        return P(r=(0, 14 * q, 0), b=(0, 0, 10 * q), h=(-14, 26 * q, 20 * q), ly=(.1 * max(0, q), .1 * max(0, -q), 0, 0), tail=60 * S(2 * a), sq=.95 + .06 * land(t * 4))
    def star(t):
        o = land(t * 2)
        return P(y=.12 * o, r=(-26 * o, 0, 0), h=(-20 * o, 0, 0), fl=-60 * o, fr=-60 * o, bl=24 * o, br=24 * o, tail=30 * o, sq=.9 + .12 * o)
    def lunge(t):
        w = key(t, (0, 0), (.45, 1), (.6, 0), (1, 0)); g = key(t, (0, 0), (.45, 0), (.7, 1), (1, .6))
        return P(y=.10 * g - .03 * w, z=-.14 * w, h=(30 * w - 34 * g, 0, 0), b=(8 * w, 0, 0), fl=-50 * g + 20 * w, fr=-50 * g - 10 * w, bl=40 * g, br=40 * g, sq=1 - .1 * w)
    def die(t):
        k = snap(t * 1.4); f = ease((t - .3) / .7)
        return P(y=.12 * S(PI2 * min(.5, t)), r=(0, 0, 100 * ease(t * 1.5)), h=(-40 * k, 30 * k, 0), fl=-60 * k, fr=-40 * k, bl=50 * k, br=30 * k, sq=1 - .4 * f)
    def rise(t): k = snap(t, 2); return P(y=-1.1 * (1 - k), sq=.8 + .2 * k, h=(-30 * (1 - k), 0, 0))
    def stun(t): a = PI2 * t; return P(sq=.9, h=(20 + 6 * S(a), 24 * S(a), 14 * C(a)), b=(0, 0, 5 * C(a)))
    for n, k, f, kw in (("walk", 16, walk, dict(beats=2)), ("pull", 16, bang, dict(beats=2)), ("sway", 24, sway, dict(beats=4)), ("star", 32, star, dict(beats=4)), ("lunge", 12, lunge, dict(loop=False)), ("die", 12, die, dict(loop=False)), ("rise", 10, rise, dict(loop=False)), ("stun", 12, stun, dict(beats=2))): s.clip(n, k, f, **kw)
