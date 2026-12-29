from crowdmoves import *
from crowdmoves import _about
import gardener as g
from shapes import unit
M_ = np.diag([-1., 1, 1])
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
    def tool(s, p, n, t):
        s.tool_(p, n, t)
        if n == "walk": a = TAU * t; s.sag(p, .050 * C(2 * a - 1.0) + .012 * C(4 * a - 1.6))
        elif n == "idle": s.sag(p, -.020 * S(TAU * t * 2))
        elif n == "slam": h = max(0, t - .64); s.sag(p, .075 * math.sin(math.pi * np.clip(t / .20, 0, 1)) - .055 * key(t, (.16, 0.), (.40, 1.), (.55, 1.), (.62, 0.)) + (.13 * math.exp(-h * 9) * C(h * 34) if t >= .64 else 0) + .03 * key(t, (.80, 0.), (.88, 1.), (1, 0.)))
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
            c = key(t, (0, 0.), (.38, 1.), (.52, 1.06), (.62, 0.)); f = key(t, (.52, 0.), (.64, 1.), (.80, 1.), (1, .08)); dip = math.sin(math.pi * np.clip(t / .22, 0, 1)); h_ = max(0, t - .64); reb = math.exp(-h_ * 11) * math.sin(h_ * 40) if t > .64 else 0; yank = key(t, (.79, 0.), (.87, 1.), (1, 0.)); s.hunch(p, 13 * f - 8 * c + 9 * dip - 5 * reb - 7 * yank, 3 * reb, z=.012 * c); j = 5 * f * S(t * 90) * (1 - ease((t - .64) / .12))
            k = min(1, c); fo = slerp3((.30, .62, -.62), (-.18, .95, .40), k / .4) if k < .4 else slerp3((-.18, .95, .40), (.02, -.05, 1.0), (k - .4) / .6)      # the elbows bend first, then the arms go up
            for sd, h in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.62, .30, -.72), (.72, .15, .85), k ** 1.7), (.34, 1.0, -.16 + .30 * reb), f), slerp3(fo, (.02, .66 + .10 * reb, -.95), f))
            p["head"] = R(-8 + 4 * c - 20 * f + j, 0, 0); a = 6 + 34 * c - 3 * f + 9 * abs(reb) + 16 * yank; s.shears(p, a, a)
        elif n == "pour":
            c = key(t, (0, 0.), (.42, 1.), (.53, 1.05), (.62, 0.)); f = key(t, (.52, 0.), (.70, 1.), (.84, 1.), (1, .08)); s.hunch(p, 6 + 6 * f, 0, -6 * c + 8 * f)
            s.arm(p, "r", slerp3(slerp3((.62, .30, -.72), (1, -.45, .12), min(1, c)), (.12, 1, -.10), f), slerp3(slerp3((.30, .62, -.62), (.95, -.75, .25), min(1, c)), (-.42, 1, -.05), f))
            s.arm(p, "l", slerp3(slerp3((.62, .30, -.72), (.55, .85, -.10), min(1, c)), (1, .05, .05), f), slerp3(slerp3((.30, .62, -.62), (-.10, 1, .22), min(1, c)), (1, .25, .30), f)); s.shears(p, 8 + 20 * f, 4 + 34 * c - 2 * f)
        elif n == "roar":
            c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); s.hunch(p, 8 * c)
            for sd in "lr": s.arm(p, sd, slerp3(slerp3((.62, .30, -.72), (.30, .85, -.45), c), (.86, .34, -.12), f), slerp3(slerp3((.30, .62, -.62), (-.65, .75, .25), c), (.10, .62, .95), f))
            a = 6 + f * (18 + 14 * S(t * 60)); s.shears(p, a, a)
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
