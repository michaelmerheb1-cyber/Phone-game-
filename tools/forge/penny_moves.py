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
        """Winds back like a wheel on a ramp, then slams its whole face down in front."""
        c = key(t, (0, 0.), (.40, 1.), (.48, 1.), (.62, 0.)); f = key(t, (.46, 0.), (.68, 1.), (1, .92)); b = math.sin(math.pi * np.clip((t - .68) / .2, 0, 1)); p = s.base(z=-.05 * c - .02 * f + .02 * b, y=.10 * c - .22 * f, lean=-27 * c + 47 * f - 7 * b, yaw=16 * c - 5 * f)
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3(slerp3((.8, .2, -.6), (.75, -.5, .8), c), (.6, .8, .5), f), slerp3(slerp3((.4, .5, -.6), (.3, -.5, 1), c), (.05, 1, .3), f))
        s.feet(p, (.02, -.16 * f + .02 * c, .06 * math.sin(math.pi * np.clip((t - .44) / .22, 0, 1))), (-.02, .06 * f + .03 * c, 0), (-6 * f, 26 * f)); return p
    def die(s, t):
        """Arms and legs pop in and it is only a coin: spins on its edge, wobbles lower and faster, rings flat."""
        u = np.clip((t - .06) / .80, 0, 1); th = 90 * (1 - u ** 1.7) if u < 1 else 0; th = max(th, 0); ph = 360 * (1.15 * u + 1.35 * u ** 2.2) if u < 1 else 360 * 2.5; k = ease(np.clip(t / .20, 0, 1)); hop = math.sin(math.pi * np.clip(t / .26, 0, 1)) * .10
        W = R(z=ph) @ R(x=th) @ R(z=-ph) @ R(x=-90); hgt = (RC + 3) * abs(math.sin(math.radians(th))) + TH * abs(math.cos(math.radians(th))); st = np.array([0, 0, ZC]); W = align(W @ np.array([0, -1., 0]), W @ np.array([0, -1., 0])) @ W; c = np.array([0, .10 * k * s.H, st[2] * (1 - k) + hgt * k + hop * s.H]); sh = c - W @ st
        p = {"root": (W, sh)}; q = 1 - .92 * k
        for sd, g in (("l", 1), ("r", -1)):
            s.arm(p, sd, (.8, .2, .2), (.6, .3, .6)); p["arm_" + sd] = (p["arm_" + sd], np.array([-120 * g * k, 0, 0]), (q, q, q)); p["fore_" + sd] = (p["fore_" + sd], np.array([-60 * g * k, 0, 0]), (q, q, q)); p["leg_" + sd] = (np.eye(3), np.array([-30 * g * k, 0, 190 * k]), (q, q, q))
        return p
def clips(rig):
    m = Penny(rig, 608, stride=.60, foot=(80, -4, 0), hand=(-.12, -.58, -.80), lift=.055, lean=4, aw=.75); m.grow = 1.45; A, x = m.all()
    A["run"] = (rig.bake(16, m.run, True, (), fps=40), 2); A["die"] = (rig.bake(30, m.die, False, (), fps=26), 2); A["lunge"] = (rig.bake(16, m.lunge, False, (), fps=22), 2); return A, x
