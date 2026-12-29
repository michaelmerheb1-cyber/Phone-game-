from crowdmoves import *
RC, ZC, TH = 200., 406., 78.
class Penny(Two):
    def base(s, z=0, x=0, y=0, lean=0, roll=0, yaw=0, sq=0): return Two.base(s, z, x, y, lean, roll, yaw, sq * .4)      # metal hardly gives
    def walk(s, t):
        p = Two.walk(s, t); a = TAU * t; p["body"] = (R(4 + 1.5 * C(2 * a), 8 * S(a + .15), 19 * C(a)), np.zeros(3)); return p
    def run(s, t):
        """Off with the money: leaning hard, both arms in the air."""
        D0, l0 = s.D, s.lift; s.D, s.lift, s.duty = D0 * 1.7, l0 * 1.7, .33      # long strides with both feet off the floor between them
        try: p = Two.walk(s, t)
        finally: s.D, s.lift, s.duty = D0, l0, None
        a = TAU * t; p["body"] = (R(17 + 2 * C(2 * a), 9 * S(a + .15), 15 * C(a)), np.zeros(3))
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, (.7, .1 + .2 * S(2 * a) * g, .8), (.25, .1 - .35 * S(2 * a) * g, 1))
        return p
    def lunge(s, t):
        """Winds back like a wheel on a ramp, then comes down the ramp at you, both fists first, glaring."""
        c = key(t, (0, 0.), (.40, 1.), (.48, 1.), (.62, 0.)); f = key(t, (.46, 0.), (.68, 1.), (1, .92)); b = math.sin(math.pi * np.clip((t - .68) / .2, 0, 1)); p = s.base(z=-.05 * c - .02 * f + .02 * b, y=.12 * c - .27 * f, lean=-27 * c + 15 * f + 5 * b, yaw=24 * c - 12 * f, sq=.10 * c - .10 * f + .08 * b)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.8, .2, -.6), (.75, -.5, .8), c), (.55, 1.0, .10 if g > 0 else -.15), f), slerp3(slerp3((.4, .5, -.6), (.3, -.5, 1), c), (-.05, 1, .05 if g > 0 else -.10), f))
        s.feet(p, (.02, -.16 * f + .02 * c, .06 * math.sin(math.pi * np.clip((t - .44) / .22, 0, 1))), (-.02, .06 * f + .03 * c, 0), (-6 * f, 26 * f)); return p
    def die(s, t):
        """A start, then boots and gloves are drawn in one after the other while it hops up on its edge: only a coin is left. It turns once and a half, wobbles lower and faster, and rings flat."""
        u = np.clip((t - .20) / .68, 0, 1); th = max(90 * (1 - u ** 1.7) if u < 1 else 0, 0); ph = 360 * (.55 * u + .95 * u ** 2.2); g0 = key(t, (0, 0.), (.10, 1.), (.24, 0.)); k = ease(np.clip((t - .10) / .26, 0, 1)); hop = math.sin(math.pi * np.clip((t - .10) / .30, 0, 1)) * .13
        W = R(z=ph) @ R(x=th) @ R(z=-ph) @ R(x=-90); hgt = (RC + 3) * abs(math.sin(math.radians(th))) + TH * abs(math.cos(math.radians(th))); st = np.array([0, 0, ZC]); W = align(W @ np.array([0, -1., 0]), W @ np.array([0, -1., 0])) @ W @ R(-12 * g0); c = np.array([0, .12 * k * s.H, st[2] * (1 - k) + hgt * k + hop * s.H]); sh = c - W @ st
        p = {"root": (W, sh)}
        for n, (sd, g) in enumerate((("l", 1), ("r", -1))):
            q = ease(np.clip((t - .08 - .05 * n) / .30, 0, 1)); e = ease(np.clip((t - .04 - .05 * n) / .30, 0, 1)); v = 1 - .55 * q ** 3; w = 1 - .55 * e ** 3      # they slide in behind the face and only shrink once they are inside it
            s.arm(p, sd, slerp3((.8, .2, -.2 + 1.0 * g0), (-.9 * g, .3, .2) if 0 else (.5, .5, -.9), q), slerp3((.6, .3, .4 + .8 * g0), (.2, .7, -.8), q)); p["arm_" + sd] = (p["arm_" + sd], np.array([-118 * g * q, 20 * q, -6 * q]), (v, v, v)); p["fore_" + sd] = (p["fore_" + sd], np.array([-44 * g * q, 70 * q, 40 * q]), (v * .8, v * .55, v * .8))
            p["leg_" + sd] = (R(26 * g0 * (1 - e)), np.array([-34 * g * e, 6 * e, 178 * e]), (w, w * .8, w))
        return p
def clips(rig):
    m = Penny(rig, 608, stride=.60, foot=(80, -4, 0), hand=(-.12, -.58, -.80), lift=.055, lean=4, aw=.75); m.grow = 1.45; A, x = m.all()
    A["run"] = (rig.bake(16, m.run, True, (), fps=40), 2); A["die"] = (rig.bake(34, m.die, False, (), fps=26), 2); A["lunge"] = (rig.bake(16, m.lunge, False, (), fps=22), 2); return A, x
