"""The rime imp: scuttles with its claws held up, pounces, and goes to pieces when it is hit hard enough."""
from crowdmoves import *
from scipy.spatial.transform import Rotation as Ro
H = 716
MID = {"body": (0, 0, 165), "head": (78, 0, 410), "headr": (-78, 0, 410), "crown": (0, 40, 590), "arm_l": (138, -10, 146), "arm_r": (-138, -10, 146), "leg_l": (58, -14, 40), "leg_r": (-58, -14, 40), "chain": (0, -86, 205)}
#          velocity out, back, up       spin axis            turns       rests at height, bounce
FLY = {"body": ((0, 120, 60), (-1, .1, 0), 84, 84), "head": ((330, -150, 330), (.25, 1, .2), 112, 118), "headr": ((-300, 120, 390), (-.4, -1, .3), 100, 112), "crown": ((40, -400, 470), (1, .25, .2), 104, 66), "arm_l": ((460, 150, 260), (0, 1, .4), 200, 46), "arm_r": ((-420, -210, 300), (.3, -1, 0), 230, 66), "leg_l": ((190, -230, 170), (1, .4, 0), 86, 76), "leg_r": ((-210, 210, 200), (-1, -.3, 0), 95, 64), "chain": ((40, -330, 260), (1, 0, .3), 90, 26)}
class Rime(Two):
    def sway(s, t):
        """Knees wide, claws hooked over its crown, and the whole head thrown down on every beat, once to the left, once to the right."""
        b = t * 4; a = math.pi * b; side = math.tanh(2.0 * C(a)) / math.tanh(2.0); dip = snap(b, .30)
        d = snap(b, .20); p = s.base(z=-.060 - .030 * d, x=.02 * side, lean=-9 + 24 * d, roll=11 * side, yaw=6 * side, sq=.08 * d); p["head"] = R(-13 + 30 * d, 7 * side, 0); j = .10 * S(a * 4)
        aw, s.aw = s.aw, 0
        for sd, g in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3((.55 + j, -.05, 1), (.70, .50, .65), d)); p["arm_" + sd] = (p["arm_" + sd], np.array([26. * g, 10, 62]), (1.7, 1.7, 1.7))      # up beside the crown
        s.aw = aw
        s.feet(p, (.060, -.02, 0), (-.060, -.02, 0), (0, 0), (30, -30)); return s._x(p, "sway", t)
    def world(s, p, want):
        """want = {bone: (world turn, world place of its middle)}, parents first."""
        for n in s.rig.names:
            if n not in want: continue
            G, T, _, _ = s.rig.solve(p); k = s.i[n]; q = s.rig.par[k]; W, M = want[n]; at = np.asarray(M, float) - W @ (np.array(MID[n], float) - s.at[k]); p[n] = (G[q].T @ W, G[q].T @ (at - T[q]) - (s.at[k] - s.at[q]))
    def walk(s, t):
        p = super().walk(t); a = TAU * t
        for sd, g in (("l", 1), ("r", -1)): w = g * C(a); s.arm(p, sd, (.72, .80 + .10 * w, .18 - .34 * w))      # claws up, pawing the air
        p["head"] = R(-3 + 2 * C(2 * a - .9), -5 * S(a), 0); return p
    def lunge(s, t):
        """Down on its haunches with claws thrown back, then a pounce with both claws raking down."""
        c = key(t, (0, 0.), (.36, 1.), (.46, 1.05), (.56, 0.)); f = key(t, (.44, 0.), (.66, 1.), (1, 1.)); air = math.sin(math.pi * np.clip((t - .46) / .30, 0, 1)); k = key(t, (.52, 0.), (.70, 1.), (1, .9))
        p = s.base(z=-.13 * c + .24 * air - .05 * k * (1 - air), y=.10 * c - .42 * f, lean=-22 * c + 10 * air + 40 * k, yaw=-14 * c, sq=.18 * c - .10 * air + .06 * k * (1 - air)); p["head"] = R(14 * c - 26 * f)
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.8, .5, -.2), (.72, -.25, 1.0), min(1, c)) if f < .02 else slerp3((.72, -.25, 1.0), (.45, .55, .95), min(1, f * 1.6)), (.22, .95, -.45), k))
        s.feet(p, (.02, .02 * c - .40 * f, .17 * air), (-.02, .05 * c - .30 * f, .20 * air), (24 * air, 34 * air)); return s._x(p, "lunge", t)
    def die(s, t):
        """One jolt, a crack, and it bursts: every piece flies, turns, bounces and lies where it falls."""
        j = key(t, (0, 0.), (.09, 1.), (.14, 1.)); p = s.base(z=0, y=.05 * j, lean=-16 * j, sq=-.08 * j); p["head"] = R(-14 * j)
        for sd in "lr": s.arm(p, sd, slerp3((.8, .5, -.2), (1, .1, .6), j))
        s.feet(p, (.03 * j, 0, 0), (-.03 * j, 0, 0))
        if t <= .12: return p
        q0 = p; p = {k: (v if not isinstance(v, tuple) else (v[0], v[1])) for k, v in q0.items()}; G, T, _, _ = s.rig.solve(p); u = (t - .12) * .92 * 1.12; want = {}
        for n, (v, ax, turn, rest) in FLY.items():
            k = s.i[n]; m0 = T[k] + G[k] @ (np.array(MID[n], float) - s.at[k]); v = np.array(v, float) * 1.25; g = 2900.; tl = (v[2] + math.sqrt(v[2] ** 2 + 2 * g * max(m0[2] - rest, 1))) / g
            if u < tl: m = m0 + v * u - [0, 0, .5 * g * u * u]; a = u / tl * .82
            else:
                w = u - tl; vb = (g * tl - v[2]) * .26; tb = 2 * vb / g; e = min(1, w / max(tb, 1e-3)); hop = max(0, vb * w - .5 * g * w * w); sl = 1 - math.exp(-w * 7); m = m0 + v * [1, 1, 0] * (tl + sl * .05); m[2] = rest + hop; a = .82 + .18 * ease(e)
            want[n] = (Ro.from_rotvec(unit(np.array(ax, float)) * math.radians(turn * a)).as_matrix() @ G[k], m)
        s.world(p, want); return p
    def all(s, speed=None):
        d, x = super().all(speed); d["die"] = (s.rig.bake(30, s.die, False, (), fps=30), 2); d["lunge"] = (s.rig.bake(16, s.lunge, False, s.sp, fps=22), 2); return d, x
def clips(rig):
    sp = [dict(bone="chain", tip=(0, -4, -60), k=30, c=4, g=700, wind=.3, max=60, stop=(0, -1, 0))]
    m = Rime(rig, H, stride=.62, foot=(56, -10, 0), hand=(.55, -.05, -.62), springs=sp, lift=.05, lean=8, aw=.8, squash=1.0); m.grow = 1.5; m.thick = .15; return m.all()
