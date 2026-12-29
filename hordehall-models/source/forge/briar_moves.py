from crowdmoves import *
import gait18 as g8
from scipy.spatial.transform import Rotation as Ro
H = 784; D2 = math.pi / 180; ANG = [90, 171, 9, 234, 306]
class Briar(Two):
    """The flower opens and shuts: o > 0 wide open, o < 0 shut like a bud. Every petal a little after the last."""
    def walk(s, t):
        """Sneaks up on you: bent low, knees high, toes first, both vines curled before it like claws; the pot tilts and the big head bobs a beat late."""
        a = TAU * t; p, f = g8.gait(s, t, duty=.58, lift=.085, heel=12, toe=18, bend=.7, low=.030, dip=.017, shift=.024, hip=(4, 8), sho=(8, 13), lean=13, nod=3, sq=.030, keep=.55)
        p["head"] = R(-15 + 7 * C(2 * a - 2.5), 9 * S(a - 1.1), -8 * C(a - .7))
        for sd, g in (("l", -1), ("r", 1)): q = g * C(a - .45); s.arm(p, sd, (.95, .25 + .45 * q, .10 + .30 * q), (.05 + .15 * q, .75, .55 + .55 * g * C(a - 1.2)))
        s.feet(p, *f, (8, -8)); return s._x(p, "walk", t)
    def sway(s, t):
        """The flower opens wide on the beat and folds between; its head tips further over than the pot, and the two vines snake overhead one bend after the other."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        p = s.base(z=-.045 * dip, x=.045 * side, lean=-2 + 3 * dip, roll=11 * side, yaw=15 * side, sq=.06 * dip); p["head"] = R(-6 + 8 * dip, 20 * side, -8 * side)
        for sd, g in (("l", 1), ("r", -1)): u = C(a - .8) * g; v = C(a - 1.7) * g; s.arm(p, sd, (.75 + .35 * u, .05, 1), (.10 - .95 * v, .05, 1))
        tl, tr = max(0, -C(a)), max(0, C(a)); s.feet(p, (.02, 0, .04 * tr ** 2), (-.02, 0, .04 * tl ** 2), (12 * tr, 12 * tl), (10, -10)); s._x(p, "sway", t); s.reach_(p); return p
    def petals(s, p, o, flut=0.0, t=0.0, each=None):
        import briar as B
        h = p.get('head'); h = h[0] if isinstance(h, tuple) else h; nod = max(0, math.degrees(math.atan2(h[2, 1], h[1, 1])) * -1 if h is not None else 0); nod = max(nod, math.degrees(math.asin(np.clip(-h[1, 2], -1, 1))) if h is not None else 0)
        for i, a in enumerate(ANG):      # the two in front swing out over the rim when it nods
            d = B.XF * math.cos(a * D2) + B.ZF * math.sin(a * D2); k = (- (6 + 1.1 * nod) if i > 2 else 0) + (o if each is None else each[i]) + flut * S(TAU * t + i * 1.9); p[f"pet{i}"] = Ro.from_rotvec(np.cross(d, B.NF) * -k * D2).as_matrix()
    def _x(s, p, n, t):
        b = t * {"sway": 4, "pull": 2, "star": 4, "bang": 2, "stomp": 4}.get(n, 1)
        if n == "walk": s.petals(p, 1 + 6 * C(2 * TAU * t - 3.2), 4, t)
        elif n == "sway": s.petals(p, 28 * snap(b, .20) - 25, 2, t)
        elif n in ("pull", "bang", "stomp"): s.petals(p, 16 * snap(b, .25) - 14, 2, t)
        elif n == "star": o = math.sin(math.pi * (b % 1)) ** .8; s.petals(p, -30 * (1 - o) + 6 * o)
        elif n == "rise": s.petals(p, -62 * (1 - ease((t - .45) / .4)) + 12 * math.sin(math.pi * np.clip((t - .6) / .4, 0, 1)))
        elif n == "stun": s.petals(p, -16, 7, t)
        return p
    def lunge(s, t):
        """Creeps in shutting tight like a bud, rears back and trembles, then the whole flower snaps out wide open and both vines whip round after it."""
        c = key(t, (0, 0.), (.32, .92), (.51, 1.12), (.60, 0.)); f0 = g8.strike(t, .51, .61); f = f0 * key(t, (.82, 1.), (1, .80)); w = math.sin(math.pi * np.clip((t - .605) / .16, 0, 1)); v = g8.strike(t, .53, .64) * key(t, (.82, 1.), (1, .80)); c1 = min(1, c); tr = S(t * 110) * ease((t - .34) / .08) * (t < .51)
        l, r, pt, cyc = g8.under(s, t, 1.99, stride=.52, duty=.58, lift=.075, pull=.17, heel=10, toe=16); a = TAU * cyc; go = 1 - ease((t - .44) / .1)
        p = s.base(z=-.055 * c - .025 * f - .015 * w - .012 * go * C(2 * a - 1.15), y=.055 * c - .12 * f * (1 - .7 * ease((t - .8) / .2)), lean=-21 * c + 34 * f + 6 * w, roll=5 * go * S(a) + 1.2 * tr, yaw=8 * go * C(a), sq=.09 * c - .06 * f + .06 * w); p["head"] = R(-20 * c - 10 * f - 11 * w, 2 * tr, 0)
        fa = g8.strike(t, .50, .64) * key(t, (.82, 1.), (1, .80)); cu = key(t, (0, 0.), (.32, .92), (.50, 1.))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, g8.arc3(slerp3((.85, .1, -.55), (.80, -.75, .45), cu), (1.0, .35, .40), (.28, 1.0, .30 - .2 * w), fa), g8.arc3(slerp3((.4, .4, -.8), (.55, -.5, .85), cu), (.90, .60, .50), (-.25, 1.0, -.10 - .3 * w), fa))
        s.petals(p, -66 * c1 + 8 * f + 8 * w, 3 * f, t * 3); s.feet(p, l, r, pt, (6, -6)); return p
    def die(s, t):
        """The pot drops off its legs, tips over on its side, the flower flops down and its petals come loose one by one."""
        H = s.H; hit = key(t, (0, 0.), (.08, 1.), (.24, 0.)); dn = key(t, (.10, 0.), (.30, 1.), e=lambda u: u ** 2 if u > 0 else 0); tip = key(t, (.30, 0.), (.56, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); b1 = math.sin(math.pi * np.clip((t - .30) / .12, 0, 1)) * (1 - tip); b2 = math.sin(math.pi * np.clip((t - .56) / .14, 0, 1)); roll = 84 * tip - 6 * b2; a = math.radians(roll)
        rz = 118 * (1 - tip) + 138 * tip; body = np.array([0, 0, 130.]); W = R(-14 * hit * (1 - dn) + 10 * tip, roll, 6 * tip)
        # what touches the floor: first the bottom of the pot, then its rim and side
        low = min(float((W @ (np.array([r * math.cos(q), r * math.sin(q), z]) - body))[2]) for r, z in ((62, 118), (130, 220), (139, 357)) for q in np.linspace(0, TAU, 16, endpoint=False)); zz = 130 * (1 - dn) + (-low + 2 + 34 * tip) * dn + 14 * b1 + 10 * b2; x = -.10 * tip * H * -1
        p = {"root": (np.eye(3), np.array([0, .05 * hit * H, 0])), "body": (W, np.array([x, 0, zz - 130]))}
        fl = key(t, (.10, 0.), (.32, 14.), (.46, -10.), (.62, 30.), (.72, 22.), (1, 26.)); p["head"] = R(fl, 20 * tip + 6 * b2, 0)
        for sd, g in (("l", 1), ("r", -1)): lp = tip if g > 0 else tip * .6; s.arm(p, sd, slerp3(slerp3((.85, .2, -.5), (.9, .35, .2), min(1, dn)), (.02, .85, .5) if g > 0 else (.55, .6, .5), tip), slerp3(slerp3((.4, .4, -.8), (.75, .45, -.2), min(1, dn)), (0, .7, .7) if g > 0 else (.1, .9, -.3), tip))
        for sd, g in (("l", 1), ("r", -1)):      # the legs give way sideways and stay under it
            k = s.i["leg_" + sd]; L = R(0, -76 * g * dn, 24 * g * dn); at = np.array([(g * (.107 + .03 * dn) + (.17 if g < 0 else .02) * tip) * H, (-.03 - .10 * dn) * H, 140 * (1 - dn) + 48 * dn]); r = p["root"]; p["leg_" + sd] = (L, at - s.at[k] + s.at[0] - r[1] * 1)
        G, T, _, _ = s.rig.solve(p); hd = s.i["head"]; import briar as B
        for i, a_ in enumerate(ANG):
            t0 = (.40, .50, .46, .60, .55)[i]; u = np.clip((t - t0) / .34, 0, 1); k = s.i[f"pet{i}"]; d = B.XF * math.cos(a_ * D2) + B.ZF * math.sin(a_ * D2); wilt = Ro.from_rotvec(np.cross(d, B.NF) * -D2 * (4 * dn + 6 * tip)).as_matrix(); P0 = T[hd] + G[hd] @ (s.at[k] - s.at[hd]); W0 = G[hd] @ wilt
            if u > 0:
                gx = np.array([(-150, 150, 60, 330, -40)[i], (-250, -130, -330, -120, -400)[i], 40.]); q = ease(u) ; h = (1 - u) ** 1.0 * 1.0; pos = P0 * (1 - q) + gx * q; pos[2] = max(40, P0[2] * (1 - u ** 1.6) + 40 * u ** 1.6 + 40 * math.sin(math.pi * u) * .6); sway = 36 * math.sin(u * 9 + i) * (1 - u); lay = R(-88 + 6 * i, 0, 0); f = Ro.from_matrix(lay @ np.eye(3)) * Ro.from_rotvec([0, 0, 0]); q0, q1 = Ro.from_matrix(W0), Ro.from_matrix(R(0, 0, i * 70.) @ R(-98)); rv = (q0.inv() * q1).as_rotvec(); Wt = (q0 * Ro.from_rotvec(rv * q)).as_matrix() @ R(0, sway, 0)
                p[f"pet{i}"] = (G[hd].T @ Wt, G[hd].T @ (pos - T[hd]) - (s.at[k] - s.at[hd]))
            else: p[f"pet{i}"] = wilt
        return p
def clips(rig):
    m = Briar(rig, H, stride=.52, foot=(88, -8, 0), hand=(.10, -.10, -.85), lift=.05, lean=5, heavy=.35, aw=.5); m.grow = 1.4; c, e = m.all()
    c["lunge"] = (rig.bake(20, m.lunge, False, (), fps=26), 2); c["die"] = (rig.bake(34, m.die, False, (), fps=26), 2); return c, e
