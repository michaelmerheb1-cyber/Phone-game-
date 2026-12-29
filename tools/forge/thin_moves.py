"""The thin gardener: slow, long, bending like a reed. Monster clips, the boss names, and `mend`."""
from crowdmoves import *
from scipy.spatial.transform import Rotation as Ro
H = 982
def eul(m): return Ro.from_matrix(m).as_euler("xyz", degrees=True)
class Thin(Boss):
    lag, bend, _in = .07, .55, False
    LOOP = {"walk", "pull", "sway", "star", "bang", "stomp", "stun", "idle", "dance", "rave", "mend"}
    def _x(s, p, n, t):
        if s._in: return p
        fn = {"die": s.die, "fall": s.fall}.get(n) or getattr(s, n); s._in = True
        q = fn((t - s.lag) % 1 if n in s.LOOP else max(0, t - s.lag)); s._in = False
        e0 = eul(p["body"][0]); e1 = eul(q["body"][0]); k = s.bend * (.5 if n in ("die", "lunge") else 1); rest = p["body"]; b = R(*(e0 * (1 - k * .45))); p["body"] = (b, *rest[1:]); p["chest"] = R(*(e1 * k))
        if n in ("walk", "idle"): a = TAU * t; p["chest"] = p["chest"] @ R(3 + 2 * S(2 * a - 1), 4.5 * S(a - .9), 0); p["head"] = p.get("head", np.eye(3)) @ R(0, -7 * S(a - 1.5), 0)
        if n == "die":      # the arms flop to the floor after it lands
            k = ease((t - .46) / .24); g = .06 * math.sin(math.pi * np.clip((t - .70) / .2, 0, 1))
            for sd, q in (("l", 1), ("r", -1)): s.arm(p, sd, slerp3((.85, .5, .45), (.90, -.02 + g, .30 * q), k), slerp3((.75, .2, .55), (.80, -.06 + g, .45 * q), k)) if k > 0 else None
        G, T, _, _ = s.rig.solve(p); an = {}
        for sd in "lr": f = G[s.i["leg_" + sd]] @ np.array([0, 0, -1.]); f = G[0].T @ f; an[sd] = math.degrees(math.atan2(-f[1], -f[2]))
        fwd, bk = max(an.values()), min(an.values()); w = 1 + min(.35, max(0, fwd - bk - 8) * .010); e = eul(G[0].T @ G[s.i["body"]])
        p["skirt"] = (R(-(fwd + bk) * .5 * .5 - e[0] * .55, -e[1] * .5), np.zeros(3), (1, w, 1)) if n not in ("die", "fall") else R(-(fwd + bk) * .12)
        for sd in "lr": p["m_f" + sd] = R(-max(0, an[sd]) * .50 - e[0] * .5, -e[1] * .45); p["m_b" + sd] = R(-min(0, an[sd]) * .55 - e[0] * .3, -e[1] * .45)
        return p
    def mend(s, t):
        """Four beats: turned to its brother on the left, arms spread like a scarecrow, it nods the can and pours."""
        a = TAU * t; b = t * 4; d = .5 - .5 * C(TAU * b / 2); w = S(a); p = s.base(z=-.012 + .006 * C(2 * a), x=.020 + .012 * w, lean=9 + 4 * d, roll=9 + 4 * w, yaw=24 + 4 * w); p["head"] = R(24 + 16 * d, 5 * S(2 * a), 14 + 9 * w)
        s.arm(p, "l", (.92, .35, .05 + .16 * d), (.80, .45, .45 - .25 * d)); s.arm(p, "r", (.90, -.10, .30 - .12 * w), (.75, .20, .72 + .15 * w)); s.feet(p, (.035, -.03, 0), (-.035, .03, 0), (0, 0), (22, 4)); return s._x(p, "mend", t)
def clips(rig):
    sp = []
    for q in ("fl", "fr", "bl", "br"):
        x, y = (1 if q[1] == "l" else -1), (-1 if q[0] == "f" else 1); o = tuple(unit(np.array([x, y, 0.])))
        sp += [dict(bone="m_" + q, tip=(x * 22, y * 18, -210), k=62, c=4.6, g=160, wind=.10, max=24, stop=o), dict(bone="t_" + q, tip=(x * 14, y * 12, -150), k=44, c=3.6, g=160, wind=.10, max=34, stop=o)]
    m = Thin(rig, H, stride=.46, hand=(.30, -.05, -.92), springs=sp, lift=.060, lean=6, heavy=.35, swing=.42, aw=.55, slide=.5, wide=1.1, squash=.25); m.grow = 1.12; m.thick = .085; m.hip = .36
    c, ex = Two.all(m, .5 * H); b = lambda fr, fn, loop, beats, fps=30: (rig.bake(fr, fn, loop, sp, speed=0, fps=fps), beats)
    c["walk"] = (rig.bake(28, m.walk, True, sp, speed=.4 * H, fps=24), 2)
    c.update({"idle": b(36, m.idle, True, 4, 19), "dance": b(40, m.dance, True, 4, 22), "rave": b(40, m.rave, True, 4, 22), "enter": b(56, m.enter, False, 6, 19), "roar": b(32, m.roar, False, 2, 22), "hurt": b(14, m.hurt, False, 1, 28), "mend": b(48, m.mend, True, 4, 24)})
    return c, ex
