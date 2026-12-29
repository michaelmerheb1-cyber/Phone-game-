"""Walk, dances, attack, hurt and fall for anything on two legs. Feet are placed on the floor first, the body follows.
Every clip that repeats is told in beats, so the hall dances in time; the walk is told in ground covered, so no foot slides."""
import math
import numpy as np
from rig import R, ease, ease5, key, TAU
from shapes import unit
S, C = math.sin, math.cos


def align(a, b):
    """The shortest turn from direction a to b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: p = unit(np.cross(a, [1, 0, 0] if abs(a[0]) < .9 else [0, 1, 0])); return 2 * np.outer(p, p) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def slerp3(a, b, t): return unit(np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t)
def bounce(q): return abs(math.sin(q * math.pi))
def snap(q, a=.22):
    """0 at the beat, quickly 1, back to 0 at the next beat."""
    q = q % 1; return ease(q / a) if q < a else 1 - ease((q - a) / (1 - a)) ** 1.4


class Two:
    """spec: H height, feet at rest {l, r}, legs = 1 (stub) or 2 (knee), arms = rest directions read from the bones."""
    def __init__(s, rig, H, stride=.62, foot=None, hand=(1, -.1, -.6), swing=1.0, heavy=0.0, knee=(0, -1, 0), springs=(), hold=None, armup=1.0, lift=.055, wide=1.0, lean=5.0, squash=1.0, extra=None, slide=.55, aw=0.0):
        s.aw = aw          # a big head: raised arms go round it
        s.rig, s.H, s.D = rig, H, stride * H; s.i = rig.i; s.at = rig.at; s.sp = springs; s.hold = hold or {}; s.swing, s.heavy, s.lift, s.wide, s.lean, s.squash, s.armup, s.slide = swing, heavy, lift, wide, lean, squash, armup, slide; s.extra = extra
        s.two = "shin_l" in rig.i; s.foot = {}; s.knee = knee
        for sd, g in (("l", 1), ("r", -1)): f = s.at[s.i["foot_" + sd]] if s.two and "foot_" + sd in s.i else np.array(foot, float) * [g, 1, 1]; s.foot[sd] = f
        s.fore = {sd: unit(np.array(hand, float) * [g, 1, 1]) for sd, g in (("l", 1), ("r", -1))}
    def arm(s, p, sd, up, fo=None, twist=0):
        """Directions as (out, front, up) for the upper arm and the forearm, seen from the body."""
        if "arm_" + sd not in s.i: return
        if sd in s.hold and s.hold[sd] is not None: up, fo = s.hold[sd](up, fo if fo is not None else up)
        if s.aw: q = s.aw; up = (up[0] + q * max(0, up[2] + .2), up[1], up[2] * (1 - .35 * q)); fo = fo if fo is None else (fo[0] + q * .5 * max(0, fo[2] + .2), fo[1], fo[2])
        g = 1 if sd == "l" else -1; w = lambda d: np.array([d[0] * g, -d[1], d[2]], float); a, f = s.at[s.i["arm_" + sd]], s.at[s.i["fore_" + sd]] if "fore_" + sd in s.i else None
        ru = unit(f - a) if f is not None else s.fore[sd]; A = align(ru, w(up)) @ (R(z=0) if not twist else _about(ru, twist * g)); p["arm_" + sd] = A
        if f is not None: cur = A @ s.fore[sd]; p["fore_" + sd] = A.T @ align(cur, w(fo if fo is not None else up)) @ A
    def armrest(s, p, sd, fwd=0.0, out=None, bend=.35, lift=0.0):
        """A hanging arm swung forward by fwd (-1..1)."""
        a = s.at[s.i["arm_" + sd]]; ru = unit(s.at[s.i["fore_" + sd]] - a) if "fore_" + sd in s.i else s.fore[sd]; o = abs(ru[0]) if out is None else out; k = fwd * .75; s.arm(p, sd, (o, S(k) - ru[1] * .5, -abs(ru[2]) * C(k) + lift), (o * .55, S(k + bend) + .12, -C(k + bend) + lift))
    def feet(s, p, l, r, pit=(0, 0), yaw=(0, 0)):
        """Feet to places (as shifts from rest, world), after the body is posed."""
        for sd, d, pt, yw in (("l", l, pit[0], yaw[0]), ("r", r, pit[1], yaw[1])):
            if "leg_" + sd not in s.i: continue
            d = np.array(d, float) * s.H; E = s.foot[sd] + d; W = R(x=pt) if not yw else R(z=yw) @ R(x=pt)
            if s.two: s.rig.ik(p, "leg_" + sd, "shin_" + sd, "foot_" + sd, E, np.asarray(s.knee, float) + [(.25 if sd == "l" else -.25) * s.wide, 0, 0], W)
            else:
                k = s.i["leg_" + sd]; q = s.rig.par[k]; G, T, _, _ = s.rig.solve({b: v for b, v in p.items() if b != "leg_" + sd}); hip = T[q] + G[q] @ (s.at[k] - s.at[q]); v0 = s.foot[sd] - s.at[k]; v1 = E - hip; a = math.degrees(math.atan2(-(v1[1] - v0[1]), -v1[2])) * (1 - s.slide); roll = math.degrees(math.atan2(v1[0] - v0[0], -v1[2])) * .5
                W = R(z=yw) @ R(x=-a + pt * .5, y=-roll); st = np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .72, 1.18) if s.squash else 1; wl = W @ (v0 * [1, 1, st]); sh = E - wl - hip; p["leg_" + sd] = (G[q].T @ W, G[q].T @ sh, (1 / math.sqrt(st), 1 / math.sqrt(st), st))
    def base(s, z=0, x=0, y=0, lean=0, roll=0, yaw=0, sq=0):
        q = s.squash * sq; return {"root": (np.eye(3), np.array([x, y, z]) * s.H), "body": (R(lean, roll, yaw), np.zeros(3), (1 + q * .5, 1 + q * .5, 1 - q))}
    # ---- the clips
    def walk(s, t):
        D = s.D / s.H; h = D / 2; duty = getattr(s, "duty", None) or (.56 if s.two else .5)
        def step(u):        # u = 0: heel comes down in front. returns forward place, height, pitch of the foot
            u %= 1
            if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, -14 * (1 - ease(k / .18)) + 20 * ease((k - .72) / .28)
            k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .35 + .65 * ease5(k))), s.lift * math.sin(math.pi * k ** .8) ** 1.2, 20 * (1 - ease(k / .4)) - 14 * ease((k - .55) / .45)
        fl, hl, pl = step(t); fr, hr, pr = step(t + .5); a = TAU * t; hv = s.heavy
        drop = (1 - C(2 * a)) * .5        # lowest just after each foot comes down, a small, real dip and no hop
        p = s.base(z=-.012 - (.010 + .010 * hv) * C(2 * a - .5), x=(.012 + .02 * hv) * S(a + .15), lean=s.lean + 1.5 * C(2 * a), roll=(3.5 + 4 * hv) * S(a + .15), yaw=9 * C(a) * (1 - .4 * hv)); p["head"] = R(-s.lean * .7 + 2.0 * C(2 * a - .9), -(2.5 + 2.5 * hv) * S(a + .15), -7 * C(a) * (1 - .4 * hv))
        s.armrest(p, "l", -C(a - .15) * s.swing, bend=.45 + .2 * max(0, -C(a))); s.armrest(p, "r", C(a - .15) * s.swing, bend=.45 + .2 * max(0, C(a))); s.feet(p, (0, -fl, hl), (0, -fr, hr), (pl, pr)); return s._x(p, "walk", t)
    def _x(s, p, n, t):
        if s.extra: s.extra(p, n, t)
        if n in ("sway", "pull", "star", "bang", "stomp"): s.reach_(p)
        return p
    grow = 1.0         # in a dance the arms are this much bigger, so raised hands show beside the head from far down the hall
    def reach_(s, p):
        q = s.grow
        if q == 1: return
        for sd in "lr":
            if s.hold.get(sd) is not None: continue
            a = "arm_" + sd; m = p.get(a)
            if m is None or isinstance(m, tuple): continue
            p[a] = (m, np.zeros(3), (q, q, q)); names = list(s.i); todo = [s.i[a]]
            while todo:      # all that hangs on the arm moves out with it
                k = todo.pop()
                for n in names:
                    c = s.i[n]
                    if c != k and s.rig.par[c] == k:
                        o = p.get(n, np.eye(3)); o = o if isinstance(o, tuple) else (o, np.zeros(3)); sc = np.array(o[2] if len(o) > 2 else (1, 1, 1), float); p[n] = (o[0], np.asarray(o[1], float) + (s.at[c] - s.at[k]) * (q - 1), tuple(sc * q)); todo.append(c)
    def sway(s, t):
        """Four beats. Both arms straight up, the whole body leans one way and then the other with everybody else, a dip on each beat."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30); u = s.armup; hv = 1 - .35 * s.heavy
        p = s.base(z=-.055 * dip, x=-.02 * side, lean=2 - 2 * dip, roll=19 * side * hv, yaw=7 * side, sq=.07 * dip); p["head"] = R(-8 + 10 * dip, 5 * side, 6 * side); wv = S(a - .5)
        for sd, g in (("l", 1), ("r", -1)): k = side * g; s.arm(p, sd, (.52 + .16 * k, .05, 1.0 * u + .06 * k - .12 * dip), (.16 + .34 * k + .16 * wv * g, .06 - .06 * dip, 1.1 * u))
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.012 - .02 * tl, 0, .045 * tl ** 2), (-.012 + .02 * tr, 0, .045 * tr ** 2), (14 * tl, 14 * tr), (10, -10)); return s._x(p, "sway", t)
    def pull(s, t):
        """Two beats. One fist drives straight up while the other pulls down, hips against shoulders."""
        b = t * 2; q = b % 1; first = b < 1; e = ease(q / .24); k = (2 * e - 1) * (1 if first else -1); dip = snap(q, .26); u = s.armup
        p = s.base(z=-.050 * dip, x=-.02 * k, lean=4 + 3 * dip, roll=-13 * k, yaw=18 * k, sq=.06 * dip); p["head"] = R(-4 + 10 * dip, 6 * k, -10 * k)
        for sd, g in (("l", 1), ("r", -1)): h = .5 + .5 * k * -g; s.arm(p, sd, slerp3((1.0, .10, -.25), (.36, .10, 1.05 * u), h), slerp3((.45, .85, .55), (.0, .05, 1.1 * u), h))
        l, r = max(0, k), max(0, -k); s.feet(p, (.01, -.02 * l, .045 * l * dip), (-.01, -.02 * r, .045 * r * dip), (12 * l * dip, 12 * r * dip), (12, -12)); return s._x(p, "pull", t)
    def star(s, t):
        """Four beats: crouched with the arms in on the beat, then arms and legs flung wide. It stretches up on its toes and hardly leaves the floor. The game holds it at the top."""
        b = t * 4; q = b % 1; o = math.sin(math.pi * min(1, q / 1.0)) ** .8; alt = 1 if int(b) % 2 == 0 else -1; low = 1 - o; u = s.armup; h = .045 * o * (1 - .45 * s.heavy)
        p = s.base(z=h - .095 * low, lean=10 * low - 5 * o, roll=9 * alt * o, yaw=9 * alt * o, sq=.12 * low - .08 * o); p["head"] = R(10 * low - 12 * o, 4 * alt * o, 0)
        for sd in "lr": s.arm(p, sd, slerp3((.8, .3, -.75), (.78, .02, .92 * u), o), slerp3((.25, .8, -.15), (.42, .0, 1.1 * u), o))
        w = .060 * s.wide; s.feet(p, (w * o, .01 * o, h * .55), (-w * o, .01 * o, h * .55), (12 * o, 12 * o), (16 * o, -16 * o)); return s._x(p, "star", t)
    def bang(s, t):
        """Two beats, both arms up between them, head and fists thrown down on each."""
        b = t * 2; q = b % 1; d = snap(q, .22); side = 1 if b < 1 else -1; m = S(math.pi * b); u = s.armup
        p = s.base(z=-.065 * d, y=.02 * d, lean=-4 + 26 * d, roll=6 * m, yaw=6 * m, sq=.07 * d); p["head"] = R(-16 + 34 * d, 0, 6 * m)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3((.85, .45, -.10), (.60, .10, .95 * u), 1 - d), slerp3((.20, .95, .10), (.22, .15, 1.1 * u), 1 - d))
        s.feet(p, (.03, -.03, 0), (-.03, .03, 0), (0, 0), (12, -12)); return s._x(p, "bang", t)
    def stomp(s, t):
        """Four beats. A knee high and the other arm punched up, then the foot comes down with weight."""
        b = t * 4; q = b % 1; left = int(b) % 2 == 0; up = math.sin(math.pi * min(1, q / .92)) ** .9 if q < .92 else 0; g0 = 1 if left else -1; u = s.armup
        p = s.base(z=.012 * up - .050 * (1 - up), x=-.025 * g0 * up, lean=4, roll=-14 * g0 * up, yaw=11 * g0 * up, sq=.07 * (1 - up)); p["head"] = R(-4 + 8 * (1 - up), 6 * g0 * up, 0)
        for sd, g in (("l", 1), ("r", -1)): h = up if g != g0 else 0; j = up if g == g0 else 0; s.arm(p, sd, slerp3((.85, .2, -.40), (.40, .10, 1.05 * u), h) if not j else slerp3((.85, .2, -.40), (1.0, -.10, .30), j), slerp3((.45, .7, .25), (.02, .05, 1.1 * u), h) if not j else slerp3((.45, .7, .25), (.75, .1, .55), j))
        hi = .13 * up; s.feet(p, (.015, -.05 * up * left, hi * left), (-.015, -.05 * up * (not left), hi * (not left)), (-10 * up * left, -10 * up * (not left)), (10, -10)); return s._x(p, "stomp", t)
    def lunge(s, t):
        """Coils, then throws itself forward with both arms."""
        c = key(t, (0, 0.), (.40, 1.), (.62, 0.)); f = key(t, (.36, 0.), (.66, 1.), (1, .85)); p = s.base(z=-.07 * c + .02 * f, y=.05 * c - .16 * f, lean=-14 * c + 34 * f, sq=.10 * c - .05 * f); p["head"] = R(10 * c - 26 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.8, .2, -.6), (.85, -.55, .35), c), (.35, .95, .45), f), slerp3(slerp3((.4, .5, -.6), (.6, -.35, .9), c), (.10, 1.0, .10), f))
        s.feet(p, (.01, -.13 * f + .02 * c, .04 * math.sin(math.pi * min(1, max(0, (t - .36) / .3)))), (-.01, .08 * f + .02 * c, 0), (-6 * f, 24 * f)); return s._x(p, "lunge", t)
    def die(s, t):
        """Knocked back off its feet, lands on its back and stays there."""
        k = key(t, (0, 0.), (.10, .22), (.50, 1.), e=lambda u: u ** 1.35 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .50) / .22, 0, 1)) * (1 - .4 * s.heavy); ang = -86 * k; H = s.H; thick = getattr(s, "thick", .16)
        p = {"root": (R(ang + 7 * b, 9 * k * (1 - k) * 2, -14 * k), np.array([.03 * k, .24 * k, .06 * math.sin(math.pi * min(1, t / .5)) * (1 - s.heavy * .7) + thick * k ** 1.5 + .025 * b]) * H), "body": (R(8 * (1 - k) - 10 * b), np.zeros(3), (1 + .05 * b, 1 + .05 * b, 1 - .05 * b)), "head": R(key(t, (0, 0.), (.10, 26.), (.48, 20.), (.60, -16.), (.85, -4.)))}
        f = key(t, (0, 0.), (.12, .7), (.45, 1.), (.62, .55), (1, .5))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3((.8, .2, -.6), (.85, .5, .45 + .1 * g), f), slerp3((.4, .5, -.6), (.75, .55 * (1 - k) - .1, .55), f))
        for sd, g, o in (("l", 1, .0), ("r", -1, .08)):
            q = key(t - o, (0, 0.), (.22, 1.), (.55, .35), (.75, .15)); p["leg_" + sd] = R(-46 * q, -10 * g * k)
            if s.two: p["shin_" + sd] = R(38 * q); p["foot_" + sd] = R(14 * k)
        return s._x(p, "die", t)
    def rise(s, t):
        """Climbs up out of the floor and shakes itself awake."""
        k = ease5(min(1, t / .72)); o = math.sin(math.pi * np.clip((t - .62) / .38, 0, 1)); p = s.base(z=-1.02 * (1 - k) + .02 * o, lean=26 * (1 - k) - 5 * o, yaw=22 * (1 - k), sq=-.05 * o); p["head"] = R(24 * (1 - k) - 10 * o)
        for sd in "lr": s.arm(p, sd, slerp3((.45, .35, .95), (.8, .2, -.6), ease((t - .3) / .6)), slerp3((.25, .5, .9), (.35, .5, -.7), ease((t - .35) / .6)))
        s.feet(p, (0, 0, -1.02 * (1 - k)), (0, 0, -1.02 * (1 - k))); return s._x(p, "rise", t)
    def stun(s, t):
        """Two beats, reeling on its feet."""
        a = TAU * t; p = s.base(x=.03 * S(a), z=-.03, lean=10 + 5 * C(a), roll=9 * S(a), yaw=8 * S(a + .8)); p["head"] = R(12 + 6 * C(a - .7), 13 * S(a - .7), 0)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.7, .15 + .15 * S(a) * g, -.75), (.25, .35 + .15 * C(a), -.9))
        s.feet(p, (.02, -.02, 0), (-.02, .03, 0), (0, 0), (10, -10)); return s._x(p, "stun", t)
    def all(s, speed=None):
        v = speed or 1.6 / 1.24 * s.H; b = lambda n, fr, fn, loop, beats, **k: ((s.rig.bake(fr, fn, loop, s.sp if loop else [q for q in s.sp], speed=k.get("speed", 0), fps=k.get("fps", 30))), beats)
        return {"walk": b("walk", 20, s.walk, True, 2, speed=v, fps=40), "pull": b("pull", 20, s.pull, True, 2, fps=22), "sway": b("sway", 32, s.sway, True, 4, fps=18), "star": b("star", 40, s.star, True, 4, fps=22), "bang": b("bang", 16, s.bang, True, 2, fps=18), "stomp": b("stomp", 32, s.stomp, True, 4, fps=18),
                "lunge": b("lunge", 14, s.lunge, False, 2, fps=20), "die": b("die", 22, s.die, False, 2, fps=24), "rise": b("rise", 12, s.rise, False, 2, fps=20), "stun": b("stun", 14, s.stun, True, 2, fps=16)}, {"stride": round(s.D / s.H, 4)}
def _about(ax, deg):
    from scipy.spatial.transform import Rotation; return Rotation.from_rotvec(unit(ax) * math.radians(deg)).as_matrix()


class Four(Two):
    """A heavy thing on four stub legs. Bones: leg_l, leg_r in front, back_l, back_r, head, tail."""
    def __init__(s, rig, H, stride, feet, springs=(), heavy=.6, lift=.06, slide=.4, headroom=1.0):
        s.rig, s.H, s.D, s.i, s.at, s.sp, s.heavy, s.lift, s.slide, s.squash, s.extra, s.two = rig, H, stride * H, rig.i, rig.at, springs, heavy, lift, slide, 1.0, None, False; s.legs = feet; s.hr = headroom; s.L = abs(feet["leg_l"][1] - feet["back_l"][1])
    def set(s, p, sh, pit={}):
        """sh = {leg: (x, y, z) shift in heights}"""
        for b, f in s.legs.items():
            f = np.array(f, float); d = np.array(sh.get(b, (0, 0, 0)), float) * s.H; E = f + d; k = s.i[b]; G, T, _, _ = s.rig.solve({n: v for n, v in p.items() if n == "root" or n == "body"}); B = s.i["body"]; hip = T[B] + G[B] @ (s.at[k] - s.at[B]); hip = s.at[k] * .35 + hip * .65 + (T[0] * .35)
            v0 = f - s.at[k]; v1 = E - hip; a = math.degrees(math.atan2(-(v1[1] - v0[1]), -v1[2])) * (1 - s.slide); W = R(x=-a + pit.get(b, 0) * .5); st = float(np.clip(np.linalg.norm(v1) / np.linalg.norm(v0), .70, 1.22)); wl = W @ (v0 * [1, 1, st]); root = p.get("root", (np.eye(3), np.zeros(3))); g = root[0]; tr = s.at[0] + root[1]; hw = E - wl
            p[b] = (g.T @ W, g.T @ (hw - tr) - (s.at[k] - s.at[0]), (1 / math.sqrt(st), 1 / math.sqrt(st), st))
    def b0(s, z=0, x=0, y=0, lean=0, roll=0, yaw=0, sq=0): return {"root": (np.eye(3), np.zeros(3)), "body": (R(lean, roll, yaw), np.array([x, y, z]) * s.H, (1 + sq * .5, 1, 1 - sq))}
    def walk(s, t, run=False):
        D = s.D / s.H; duty = .62 if not run else .45; ph = {"back_l": 0, "leg_l": .22, "back_r": .5, "leg_r": .72} if not run else {"back_l": 0, "back_r": .08, "leg_l": .48, "leg_r": .56}; sh, pt = {}, {}
        for b, o in ph.items():
            u = (t + o) % 1
            if u < duty: k = u / duty; sh[b] = (0, -D * duty * (.5 - k), 0); pt[b] = 14 * ease((k - .75) / .25)
            else: k = (u - duty) / (1 - duty); sh[b] = (0, -D * duty * (-.5 + (k * .35 + .65 * ease5(k))), s.lift * math.sin(math.pi * k ** .85)); pt[b] = 14 * (1 - ease(k / .4)) - 8 * ease((k - .6) / .4)
        a = TAU * t; p = s.b0(z=-.008 * C(2 * a), x=.018 * S(a + .5), lean=1.6 * S(2 * a), roll=3.2 * S(a + .5), yaw=3 * C(a)); p["head"] = R(3.5 * C(2 * a - .8), -2.5 * S(a), -4 * C(a)); p["tail"] = R(4 * C(2 * a), 0, 14 * S(a)); s.set(p, sh, pt); return p
    def sway(s, t):
        b = t * 4; a = math.pi * b; side = math.tanh(2.2 * C(a)) / math.tanh(2.2); dip = snap(b, .3); p = s.b0(z=-.03 * dip, x=.07 * side, roll=9 * side, yaw=7 * side, lean=-3 + 4 * dip, sq=.04 * dip); p["head"] = R(-8 + 14 * dip, 10 * side, 12 * side); p["tail"] = R(-14 * dip, 0, -30 * side)
        l, r = max(0, -side), max(0, side); s.set(p, {"leg_l": (0, 0, .06 * l * (1 - dip)), "leg_r": (0, 0, .06 * r * (1 - dip))}); return p
    def pull(s, t):
        b = t * 2; q = b % 1; L = b < 1; up = math.sin(math.pi * min(1, q / .9)) if q < .9 else 0; g = 1 if L else -1; p = s.b0(z=.01 * up - .025 * (1 - up), x=-.04 * g * up, lean=-7 * up + 2 * (1 - up), roll=-6 * g * up, sq=.04 * (1 - up)); p["head"] = R(-12 * up + 10 * (1 - up), 6 * g * up, 10 * g * up); p["tail"] = R(0, 0, 20 * g * up)
        s.set(p, {"leg_l": (0, -.07 * up * L, .20 * up * L), "leg_r": (0, -.07 * up * (not L), .20 * up * (not L))}, {"leg_l": -14 * up * L, "leg_r": -14 * up * (not L)}); return p
    def star(s, t):
        """Rears up on every beat."""
        b = t * 4; q = b % 1; o = math.sin(math.pi * q) ** .8; k = s.L * .5 / s.H; a = -25 * o; p = s.b0(z=.13 * o - .03 * (1 - o), y=.05 * o, lean=a, roll=4 * o * (1 if int(b) % 2 else -1), sq=.05 * (1 - o)); p["head"] = R(12 * (1 - o) - 4 * o); p["tail"] = R(-20 * o); s.set(p, {"leg_l": (0, -.05 * o, .36 * o), "leg_r": (0, -.05 * o, .30 * o)}, {"leg_l": -30 * o, "leg_r": -30 * o}); return p
    def bang(s, t):
        b = t * 2; q = b % 1; d = snap(q, .22); m = S(math.pi * b); p = s.b0(z=-.04 * d, lean=-6 + 13 * d, yaw=5 * m, sq=.04 * d); p["head"] = R((-16 + 38 * d) * s.hr, 0, 9 * m); p["tail"] = R(10 - 26 * d); s.set(p, {}); return p
    def stomp(s, t):
        b = t * 4; k = int(b) % 4; q = b % 1; up = math.sin(math.pi * min(1, q / .9)) if q < .9 else 0; o = ["leg_l", "back_r", "leg_r", "back_l"][k]; g = 1 if o.endswith("l") else -1; f = 1 if o.startswith("leg") else -1; p = s.b0(z=-.02 * (1 - up), x=-.04 * g * up, lean=-5 * f * up, roll=-6 * g * up, sq=.04 * (1 - up)); p["head"] = R(-8 + 14 * (1 - up), 0, 8 * g * up); p["tail"] = R(0, 0, 16 * g * up); s.set(p, {o: (0, -.03 * up, .15 * up)}); return p
    def lunge(s, t):
        c = key(t, (0, 0.), (.42, 1.), (.62, 0.)); f = key(t, (.38, 0.), (.66, 1.), (1, .8)); p = s.b0(z=-.05 * c, y=.10 * c - .30 * f, lean=9 * c - 5 * f, sq=.06 * c); p["head"] = R((26 * c - 24 * f) * s.hr); p["tail"] = R(-20 * f); s.set(p, {"leg_l": (0, .02 * c - .32 * f, .05 * math.sin(math.pi * min(1, max(0, (t - .38) / .28)))), "leg_r": (0, .05 * c - .26 * f, 0), "back_l": (0, -.05 * f, 0), "back_r": (0, -.12 * f, 0)}); return p
    def die(s, t):
        k = key(t, (0, 0.), (.12, .10), (.50, 1.), e=lambda u: u ** 1.5 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .5) / .24, 0, 1)); W = R(0, 88 * k - 7 * b); H = s.H; w = getattr(s, "half", .42)
        p = {"root": (W, np.array([.30 * k, .10 * k, w * math.sin(math.radians(88 * k)) + .03 * b]) * H), "body": (R(-6 * k), np.zeros(3), (1, 1, 1)), "head": R(key(t, (0, 0.), (.14, -22.), (.6, 10.), (1, 4.)), 0, 10 * k), "tail": R(0, 0, 30 * k)}
        for n, o in (("leg_l", -1), ("leg_r", 1), ("back_l", 1), ("back_r", -1)): p[n] = R(key(t, (0, 0.), (.3, 26. * o), (.65, 12. * o), (1, 8. * o)))
        return p
    def rise(s, t):
        k = ease5(min(1, t / .75)); o = math.sin(math.pi * np.clip((t - .6) / .4, 0, 1)); p = {"root": (R(-20 * (1 - k)), np.array([0, 0, -1.05 * (1 - k) + .015 * o]) * s.H), "head": R(-16 * (1 - k) + 14 * o), "tail": R(0, 0, 20 * o)}; return p
    def stun(s, t):
        a = TAU * t; p = s.b0(x=.03 * S(a), z=-.03, lean=5, roll=6 * S(a)); p["head"] = R(12 + 6 * C(a - .6), 12 * S(a - .6)); s.set(p, {}); return p
    def all(s, speed=None):
        c, e = Two.all(s, speed); c["run"] = (s.rig.bake(14, lambda t: s.walk(t, True), True, s.sp, fps=36), 1); return c, {**e, "run_stride": round(s.D / s.H * 1.0, 4)}


def reach(rig, p, arm, fore, hold, to, hint):
    """Bends an arm so its hand (at `hold` in the rest pose) comes to `to`, in the world. Returns where the hand got to."""
    a, e = rig.at[rig.i[arm]], rig.at[rig.i[fore]]; G, T, _, _ = rig.solve({k: v for k, v in p.items() if k in ("root", "body", "chest")}); B = rig.par[rig.i[arm]]; sh = T[B] + G[B] @ (a - rig.at[B]); l1, l2 = np.linalg.norm(e - a), np.linalg.norm(hold - e); d = np.asarray(to, float) - sh; L = float(np.clip(np.linalg.norm(d), abs(l1 - l2) * 1.05 + 1, (l1 + l2) * .995)); u = unit(d); h = G[B] @ np.asarray(hint, float); h = h - u * (h @ u); h = unit(h); ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); K = sh + u * l1 * ca + h * l1 * math.sqrt(max(0, 1 - ca * ca)); E = sh + u * L
    W1 = align(G[B] @ (e - a), K - sh) @ G[B]; W2 = align(W1 @ (hold - e), E - K) @ W1; p[arm] = G[B].T @ W1; p[fore] = W1.T @ W2; return E, W2
def carry(rig, p, bone, hold, at, W):
    """Puts a held thing (a child of the root) in the world: its grip at `at`, turned by W."""
    r = p.get("root", (np.eye(3), np.zeros(3))); g, s = (r[0], r[1]) if isinstance(r, tuple) else (r, np.zeros(3)); k = rig.at[rig.i[bone]]; p[bone] = (g.T @ W, g.T @ (at + W @ (k - hold) - rig.at[0] - s) - (k - rig.at[0]))


class Boss(Two):
    """Slower, heavier, and with moves of its own. Strikes land at .64 of slam and pour, the call at .40 of roar, as the game expects."""
    def tool(s, p, n, t): pass
    def _x(s, p, n, t):
        s.tool(p, n, t)
        if s.extra: s.extra(p, n, t)
        return p
    def idle(s, t):
        """Four beats of heavy breathing, always looking at the hero."""
        a = TAU * t; br = S(a); p = s.base(z=-.008 + .006 * br, x=.010 * S(a * .5 * 2), lean=3 + 1.2 * br, roll=1.4 * S(a), yaw=2.5 * S(a + .6), sq=-.012 * br); p["head"] = R(-2 - 2 * br, 1.5 * S(a), 5 * S(a + 1.2)); s.arm(p, "l", (.85, .15 + .05 * br, -.72), (.30, .45, -.75 + .08 * br)); s.arm(p, "r", (.85, .15, -.72), (.30, .45, -.75)); s.feet(p, (.02, 0, 0), (-.02, 0, 0), (0, 0), (7, -7)); return s._x(p, "idle", t)
    def dance(s, t):
        """Four beats: stamps left, right, with the fists going, the way a giant would."""
        b = t * 4; q = b % 1; k = math.tanh(2.0 * C(math.pi * b)) / math.tanh(2.0); up = math.sin(math.pi * q) ** 1.1; g = 1 if int(b) % 2 == 0 else -1; land = snap(b, .18)
        p = s.base(z=.008 * up - .022 * land, x=-.030 * g * up, lean=4 + 2 * land, roll=-5.5 * g * up, yaw=9 * k, sq=.030 * land); p["head"] = R(-5 + 9 * land, 4 * g * up, -6 * k)
        for sd, h in (("l", 1), ("r", -1)): o = .5 + .5 * k * h; s.arm(p, sd, slerp3((.9, .25, -.45), (.75, .45, .55), o), slerp3((.25, .85, .1), (.05, .35, 1), o))
        s.feet(p, (.02, -.02 * up * (g > 0), .065 * up * (g > 0)), (-.02, -.02 * up * (g < 0), .065 * up * (g < 0)), (8 * up * (g > 0), 8 * up * (g < 0)), (8, -8)); return s._x(p, "dance", t)
    def rave(s, t):
        """Eight beats with both arms up, for when it is nearly beaten and furious."""
        b = t * 4; side = math.tanh(2.0 * C(math.pi * b)) / math.tanh(2.0); d = snap(b, .22); p = s.base(z=-.030 * d, x=.035 * side, lean=-2 + 7 * d, roll=8 * side, yaw=7 * side, sq=.035 * d); p["head"] = R(-10 + 20 * d, 6 * side, 4 * side)
        for sd, g in (("l", 1), ("r", -1)): k = side * g; s.arm(p, sd, (.72 + .2 * k, .15, .85), (.35 + .4 * k, .2 - .1 * d, 1.0))
        s.feet(p, (.03, 0, .03 * max(0, -side)), (-.03, 0, .03 * max(0, side)), (0, 0), (8, -8)); return s._x(p, "rave", t)
    def slam(s, t):
        """Up slowly, hangs, comes down at .64, stays down a moment, gets up."""
        c = key(t, (0, 0.), (.40, 1.), (.52, 1.06), (.63, 0.), e=ease); f = key(t, (.52, 0.), (.64, 1.), (.78, 1.), (1, .12)); sh = math.sin(math.pi * np.clip((t - .64) / .16, 0, 1))
        p = s.base(z=.012 * c - .075 * f - .02 * sh, y=.035 * c - .085 * f, lean=-13 * c + 33 * f, yaw=10 * c - 6 * f, sq=-.03 * c + .05 * f); p["head"] = R(8 * c - 22 * f, 0, -8 * c + 4 * f); s.arm(p, "l", slerp3(slerp3((.85, .15, -.7), (.95, .05, .25), min(1, c)), (.8, .55, -.35), f), slerp3(slerp3((.3, .45, -.75), (.5, .45, .7), min(1, c)), (.45, .75, -.45), f)); s.arm(p, "r", slerp3((.5, .3, .9), (.35, .95, -.2), f), slerp3((.2, -.1, 1), (.1, 1, -.35), f))
        s.feet(p, (.035, .03 * c + .05 * f, 0), (-.035, -.07 * f, .035 * math.sin(math.pi * np.clip((t - .50) / .14, 0, 1))), (10 * f, 0), (8, -8)); return s._x(p, "slam", t)
    def pour(s, t):
        """Winds up to one side and sweeps across at .64."""
        c = key(t, (0, 0.), (.44, 1.), (.52, 1.), (.64, 0.)); f = key(t, (.50, 0.), (.72, 1.), (.84, 1.), (1, .1)); p = s.base(z=-.03 * c - .03 * f, x=-.03 * c + .04 * f, lean=4 + 10 * f, roll=5 * c - 6 * f, yaw=-34 * c + 34 * f, sq=.03 * f); p["head"] = R(-2, 0, 24 * c - 22 * f); s.arm(p, "l", slerp3((.85, .3, -.5), (.9, -.3, -.1), f), slerp3((.2, .85, .1), (.7, .1, .3), f)); s.arm(p, "r", slerp3((.9, -.4, .1), (.2, 1, .0), f), slerp3((.8, -.3, .3), (-.3, 1, 0), f))
        s.feet(p, (.04, -.02, 0), (-.04, .02, 0), (0, 0), (10, -10)); return s._x(p, "pour", t)
    def roar(s, t):
        """Draws in, then throws head and arms open at .40 and shakes."""
        c = key(t, (0, 0.), (.28, 1.), (.40, 0.)); f = key(t, (.28, 0.), (.42, 1.), (.80, 1.), (1, 0.)); j = f * math.sin(t * 74) * (1 - ease((t - .5) / .4)); p = s.base(z=-.05 * c + .012 * f, lean=19 * c - 15 * f + .8 * j, roll=.9 * j, sq=.05 * c - .03 * f); p["head"] = R(20 * c - 22 * f + 2 * j, 1.5 * j, 0)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.85, .15, -.7), (.35, .7, -.5), c), (1, .1, .42), f), slerp3(slerp3((.3, .45, -.75), (-.35, .7, .3), c), (.75, .25, .8), f))
        s.feet(p, (.035, 0, 0), (-.035, 0, 0), (0, 0), (10, -10)); return s._x(p, "roar", t)
    def hurt(s, t):
        k = key(t, (0, 0.), (.16, 1.), (1, 0.)); w = math.sin(t * 16) * (1 - t); p = s.base(z=-.02 * k, y=.06 * k, lean=-13 * k + 2, roll=6 * k + 2 * w, yaw=-12 * k, sq=.03 * k); p["head"] = R(-16 * k, 9 * k, 10 * k); s.arm(p, "l", slerp3((.85, .15, -.72), (.9, .5, .3), k), slerp3((.3, .45, -.75), (.5, .6, .6), k)); s.arm(p, "r", slerp3((.85, .15, -.72), (.95, .3, .1), k), slerp3((.3, .45, -.75), (.6, .5, .4), k)); s.feet(p, (.02, .0, 0), (-.02, .07 * k, .02 * math.sin(math.pi * min(1, t * 3))), (0, 0), (7, -7)); return s._x(p, "hurt", t)
    def enter(s, t):
        """Wakes: head down and still, looks up, straightens, two heavy stamps, then the roar pose."""
        up = ease5(np.clip((t - .10) / .30, 0, 1)); lk = ease(np.clip((t - .04) / .14, 0, 1)); s1 = math.sin(math.pi * np.clip((t - .42) / .12, 0, 1)); s2 = math.sin(math.pi * np.clip((t - .56) / .12, 0, 1)); l1 = math.sin(math.pi * np.clip((t - .54) / .06, 0, 1)); l2 = math.sin(math.pi * np.clip((t - .68) / .06, 0, 1)); f = key(t, (.72, 0.), (.82, 1.), (.93, 1.), (1, .25)); sag = 1 - up
        p = s.base(z=-.085 * sag - .02 * (l1 + l2), x=-.03 * s1 + .03 * s2, lean=27 * sag - 13 * f, roll=-6 * s1 + 6 * s2, sq=.05 * sag + .03 * (l1 + l2)); p["head"] = R(30 * (1 - lk) - 22 * sag * lk - 14 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.45, .35, -.9), (.85, .2, -.65), up), (1, .1, .35), f), slerp3(slerp3((.05, .3, -1), (.35, .6, -.5), up), (.75, .3, .8), f))
        s.feet(p, (.025, 0, .075 * s1), (-.025, 0, .075 * s2), (6 * s1, 6 * s2), (8, -8)); return s._x(p, "enter", t)
    def fall(s, t):
        """Staggers, drops to its knees, tips forward and hits the floor. Then nothing."""
        g = key(t, (0, 0.), (.10, 1.), (.26, 0.)); kn = key(t, (.20, 0.), (.40, 1.), e=lambda u: u ** 1.6 if u > 0 else 0); tip = key(t, (.46, 0.), (.74, 1.), e=lambda u: u ** 2.2 if u > 0 else 0); b = math.sin(math.pi * np.clip((t - .74) / .14, 0, 1)); w = S(t * 34) * (1 - kn) * .6; H = s.H; hip = getattr(s, "hip", .22); thick = getattr(s, "thick", .20)
        drop = (hip * .62) * kn; W = R(84 * tip - 4 * b, 5 * tip, 0); pv = np.array([0, 0, 0.])
        p = {"root": (W, np.array([.02 * w, -.02 - .10 * tip + .03 * g, thick * tip ** 1.5 * .95 + .012 * b - drop * (1 - tip) * 1.0]) * H), "body": (R(-12 * g + 13 * kn * (1 - tip) - 4 * tip, 3 * w, 5 * w), np.zeros(3), (1 + .03 * b, 1 + .03 * b, 1)), "head": R(-14 * g + 20 * kn * (1 - tip) - 16 * tip + 8 * b, 0, 24 * tip)}
        for sd, q in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.85, .4, .2 * g - .5), (.55, .5, -.85), kn), (.95, .25, .55), tip), slerp3(slerp3((.4, .7, .3), (.15, .5, -1), kn), (.55, .35, .9), tip))
        for sd, q in (("l", 1), ("r", -1)):
            if "leg_" + sd in s.i:
                st = 1 - .55 * kn; p["leg_" + sd] = (R(62 * kn * (1 - .75 * tip), 0, 6 * q * kn), np.array([.02 * q * kn, .05 * kn, 0]) * H, (1 + .10 * kn, 1 + .10 * kn, st + .35 * tip * kn)) if not s.two else R(-52 * kn * (1 - tip) - 6 * tip, 0, 6 * q * kn)
                if s.two: p["shin_" + sd] = R(112 * kn * (1 - .8 * tip)); p["foot_" + sd] = R(34 * tip)
        return s._x(p, "die", t)
    def all(s, speed=None, rate=1.0):
        v = speed or .25 * s.H; b = lambda fr, fn, loop, beats, fps=30, speed=0: (s.rig.bake(fr, fn, loop, s.sp, speed=speed, fps=fps), beats)
        return {"idle": b(40, s.idle, True, 4, 21), "walk": b(36, s.walk, True, 4, 24, v), "dance": b(48, s.dance, True, 4, 26), "rave": b(48, s.rave, True, 4, 26), "enter": b(72, s.enter, False, 6, 24), "slam": b(40, s.slam, False, 2, 24), "pour": b(40, s.pour, False, 2, 24), "roar": b(36, s.roar, False, 2, 24), "hurt": b(16, s.hurt, False, 1, 30), "stun": b(28, s.stun, True, 2, 30), "die": b(60, s.fall, False, 4, 26)}, {"stride": round(s.D / s.H, 4), "boss": 1}
