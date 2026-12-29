from carriers3_moves import *
import crankman as m_
from scipy.interpolate import PchipInterpolator
G1 = np.array(m_.G1); N = m_.N; STEP = 360 / N
class Crank(Worker):
    def walk(s, t):
        """A barrel's waddle: he throws his weight from foot to foot, the great arm swings low like a pendulum."""
        p = Porter.walk(s, t); a = TAU * t; g, sh = p["body"][0], p["body"][1]; p["body"] = (R(4 + 2.5 * C(2 * a - .5), 9 * S(a + .15), 13 * C(a)), sh, *p["body"][2:]); p["head"] = R(-4 - 3 * C(2 * a - 1.3), -8 * S(a - .1), -10 * C(a)); p["root"] = (p["root"][0], p["root"][1] * np.array([1.5, 1, 1])); return s._x(p, "walk", t)
    def lunge(s, t):
        """Ducks, grabs the gear behind his back, heaves it over his head and slams it edge first into the floor. It bounces, still turning."""
        c, f, b = beats(t, 1); st = .06 * S(math.pi * np.clip((t - .50) / .17, 0, 1)); p = s.base(z=-.085 * c - .055 * f + .02 * b, y=.05 * c - .16 * f, lean=-15 * c + 38 * f - 6 * b, sq=.09 * c + .05 * f - .06 * b); dk = math.sin(math.pi * np.clip((t - .47) / .18, 0, 1)); p["head"] = (R(10 * c - 26 * f), np.array([0, -10 * dk, -34 * dk]))
        s.feet(p, (.03, -.17 * f + .02 * c, st), (-.03, .08 * f + .02 * c, 0), (-8 * c - 4 * f, 26 * f), (10, -10)); return s._x(p, "lunge", t)
    def die(s, t):
        """The gear breaks loose; the barrel tips forward onto its round belly and rocks. The gear rolls off and drops."""
        g = key(t, (0, 0.), (.12, 1.), (.30, 0.)); k = key(t, (.14, 0.), (.50, 1.), e=lambda u: u ** 1.7 if u > 0 else 0); r = math.sin(math.tau * np.clip((t - .50) / .34, 0, 1)) * (1 - np.clip((t - .5) / .5, 0, 1)); H_ = s.H
        p = {"root": (np.eye(3), np.array([0, .02 * g - .20 * k, 0]) * H_), "body": (R(-14 * g + 80 * k + 9 * r, 10 * k, 12 * k), np.array([0, .03 * g, -.165 * k + .02 * abs(r)]) * H_, (1 + .05 * k, 1 + .05 * k, 1 - .06 * k)), "head": R(-46 * k + 8 * r, 0, 26 * k)}
        f = key(t, (0, 0.), (.14, .8), (.46, 1.)); 
        for sd in "lr": s.arm(p, sd, slerp3(slerp3((.7, .1, -.7), (1., .4, .5), f), (1., .35, .55), k), slerp3(slerp3((.3, .5, -.8), (.7, .5, .7), f), (.5, .4, .9), k))
        for sd, q, o in (("l", 1, 0.), ("r", -1, .06)): u = key(t - o, (.05, 0.), (.40, 1.)); p["leg_" + sd] = (R(58 * u, 0, -10 * q * k), np.array([0, .13 * k, -.215 * k]) * H_); p["shin_" + sd] = R(24 * u + 8 * r); p["foot_" + sd] = R(30 * u)
        return s._x(p, "die", t)
def clips(rig):
    i, at = rig.i, rig.at; elbows(rig); GRIP = {sd: G1 + np.array([(1 if sd == "l" else -1) * 172, 0, -96.]) for sd in "lr"}
    def x(p, n, t):
        b = t * 4; spin = 0.; G, T, _, _ = rig.solve({q: v for q, v in p.items() if q in ("root", "body")}); GB, TB = G[1], T[1]
        if n == "die":
            fly = np.clip((t - .06) / .36, 0, 1); hop = 4 * fly * (1 - fly); rl = ease((t - .36) / .40); tip = ease((t - .68) / .20) ** 1.4; bn = math.sin(math.pi * np.clip((t - .42) / .14, 0, 1)); c0 = G1 * (1 - fly) + np.array([-150, 170, 264.]) * fly + np.array([0, 0, 200.]) * hop * .5 + np.array([-250, -110, 0]) * rl + np.array([0, 0, 24.]) * bn; c0[2] = c0[2] * (1 - tip) + 48 * tip; W = R(0, 0, 14 * fly + 12 * rl) @ R(84 * tip, 0, 0); place(rig, p, "thing", G1, c0, W); p["spin"] = R(0, 150 * fly + 150 * rl, 0); return
        if n == "walk":
            spin = 2 * STEP * t; a = C(TAU * t - .15); m.arm(p, "r", (.62, S(.85 * a) - .02, -.92), (.20, S(.85 * a + .7) + .05, -.75)); l = C(TAU * t - .55); m.arm(p, "l", (.78, -.42 * l, -.70), (.18, -.62 * l + .22, -.92)); p["hand_l"] = R(-14 * S(TAU * t - .6))
            if p["body"][0][0, 0] == 0: return
        elif n in ("sway", "star", "stomp"): spin = 4 * STEP * t
        elif n in ("pull", "bang", "stun"): spin = 2 * STEP * t
        elif n == "rise": spin = STEP * t
        if n == "lunge":
            # out from behind him first, then up past the cap with room to spare, over, and down on its edge; a bounce, and it settles
            c, f, hit = beats(t, 1); th = float(PchipInterpolator([0, .16, .34, .45, .53, .58, .64, .70, 1.], [0, 0, -12, -6, 56, 94, 140, 176, 168])(t)); k = key(t, (.44, 0.), (.70, 1.)); base = TB + GB @ (G1 - at[1]); end = np.array([0, -470, 262.]); q = R(th, 0, 0)
            K = [(.0, base), (.30, base + [0, 50, 26]), (.45, base + [0, 74, 60]), (.53, np.array([0, 222, 752.])), (.58, np.array([0, -30, 760.])), (.64, np.array([0, -390, 600.])), (.70, end), (1.01, end)]; n_ = next(j for j in range(len(K) - 2, -1, -1) if t >= K[j][0]); u = (t - K[n_][0]) / (K[n_ + 1][0] - K[n_][0])
            P_ = [K[max(0, min(len(K) - 1, n_ + j))][1] for j in (-1, 0, 1, 2)]; h_ = 0 if n_ in (0, 1, len(K) - 2) else 1; m1, m2 = (P_[2] - P_[0]) / 2 * h_, (P_[3] - P_[1]) / 2 * h_ * (n_ != len(K) - 3); C0 = (2 * u ** 3 - 3 * u * u + 1) * P_[1] + (u ** 3 - 2 * u * u + u) * m1 + (3 * u * u - 2 * u ** 3) * P_[2] + (u ** 3 - u * u) * m2
            C0 = C0 + np.array([0, -10, 40.]) * hit; W = R(Ro_(GB)[0] * (1 - k), 0, 0) @ q @ R(0, 0, 9 * hit); place(rig, p, "thing", G1, C0, W); p["spin"] = R(0, STEP * 6 * ease(t), 0)
            for sd in "lr": g = GRIP[sd]; w = C0 + W @ ((g - G1) * np.array([1, 1, 1 - 2.0 * 0])); a0 = TB + GB @ (at[i["hand_" + sd]] - at[1]); z = ease(t / .26) * (1 - .35 * ease((t - .84) / .16)); m.reach(p, sd, a0 * (1 - z) + w * z); q_ = p['arm_' + sd]; nn = np.linalg.norm(q_[1]); p['arm_' + sd] = (q_[0], q_[1] * min(1, 50 / max(nn, 1e-6)))      # the arm stays in its socket
            return
        e = Ro_(GB); lag = R(e[0] * .85, e[1] * .9, e[2]); place(rig, p, "thing", G1, TB + GB @ (G1 - at[1]), GB @ R(0, 0, 0) if n != "walk" else lag); p["spin"] = R(0, spin, 0)
    m = Crank(rig, H, stride=.66, foot=(80, 0, 0), springs=[], lift=.058, lean=4, extra=x, heavy=.45, squash=.8, slide=.4, wide=.7, aw=.35)
    for sd in "lr": m.fore[sd] = unit(at[i["hand_" + sd]] - at[i["fore_" + sd]])
    m.thick = .22; m.slow = True; return m.all(1.3 / 1.9 * H)
