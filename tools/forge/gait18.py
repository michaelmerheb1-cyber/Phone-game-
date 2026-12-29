"""Walks with weight: contact, down, passing, up. Hips turn against shoulders, the head stays level, loose things come a beat later.
Also the steps under an attack: the game slides an attacker 2.65 m over the floor while it winds up, so its feet have to walk that."""
import math, numpy as np
from rig import R, ease, ease5, TAU
S, C = math.sin, math.cos
def foot(u, D, duty=.56, lift=.055, heel=-14, toe=22, bend=.8):
    """u = 0: the heel comes down in front. Forward place, height, pitch."""
    u %= 1
    if u < duty: k = u / duty; return D * duty * (.5 - k), 0.0, heel * (1 - ease(k / .20)) + toe * ease((k - .70) / .30)
    k = (u - duty) / (1 - duty); return D * duty * (-.5 + (k * .35 + .65 * ease5(k))), lift * S(math.pi * k ** bend) ** 1.2, toe * (1 - ease(k / .4)) + heel * ease((k - .55) / .45)
def gait(s, t, duty=.56, lift=.055, heel=-14, toe=22, bend=.8, low=.012, dip=.014, shift=.014, hip=(0, 7), sho=(4, 12), lean=6, nod=2, sq=.02, keep=.85, steps=foot):
    """hip, sho = how far they roll and turn. Returns the pose with root, body and head, and the feet to put down when the arms are done."""
    a = TAU * t; D = s.D / s.H; fl, hl, pl = steps(t, D, duty, lift, heel, toe, bend); fr, hr, pr = steps(t + .5, D, duty, lift, heel, toe, bend); w = S(a + .1); c2 = C(2 * a - 1.15); hr_, hy = -hip[0] * w, -hip[1] * C(a); br, by = sho[0] * S(a - .15), sho[1] * C(a - .25); ln = lean + nod * C(2 * a - 1.5)
    p = {"root": (R(0, hr_, hy), np.array([shift * w, 0, -low - dip * c2]) * s.H), "body": (R(ln, br - hr_, by - hy), np.zeros(3), (1 + sq * .5 * c2, 1 + sq * .5 * c2, 1 - sq * c2)), "head": R(-ln * .8 + nod * .8 * C(2 * a - 2.3), -keep * br, -keep * by)}
    return p, ((0, -fl, hl), (0, -fr, hr), (pl, pr))
HIT = .60
def under(s, q, high, stride=None, duty=.56, lift=.05, heel=-12, toe=22, hold=.80, pull=.0):
    """The feet of an attack: they walk the 2.65 m up to the hit, the left one lands with it, then they stand, then one step on.
    pull: how far the back foot is dragged after the blow."""
    D = stride or s.D / s.H; cyc = (q - HIT) * 4.42 / high / D if q < HIT else .5 * ease((q - hold) / (1 - hold)) if q > hold else 0; fl, hl, pl = foot(cyc, D, duty, lift, heel, toe); fr, hr, pr = foot(cyc + .5, D, duty, lift, heel, toe); g = pull * strike(q) * (1 - ease((q - hold) / (1 - hold))); return (0, -fl, hl), (0, -fr - g, hr + .5 * lift * S(math.pi * strike(q)) * (pull > 0)), (pl, pr), cyc
def strike(t, a=.505, b=.605):
    """0 to 1 in five pictures."""
    return float(.5 - .5 * C(math.pi * min(1, max(0, (t - a) / (b - a)))))
def arc3(a, m, b, k):
    """From direction a over m to b, so an arm that comes from behind goes over the top and never flips."""
    v = np.asarray(a, float) * (1 - k) ** 2 + np.asarray(m, float) * 2.4 * k * (1 - k) + np.asarray(b, float) * k * k; return v / np.linalg.norm(v)
